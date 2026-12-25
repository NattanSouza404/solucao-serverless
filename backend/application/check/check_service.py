import uuid
from dataclasses import dataclass
from datetime import datetime, timezone

from domain.models.check import CheckResult, HttpChecker
from domain.models.incident import Incident, IncidentState
from domain.repositories.check_result_repository import CheckResultRepository
from domain.repositories.incident_repository import IncidentRepository
from domain.repositories.job_queue import JobQueue
from domain.repositories.monitor_repository import MonitorRepository


@dataclass(frozen=True)
class CheckJob:
    job_id: str
    monitor_id: str
    timeout_seconds: int


class DispatcherService:
    def __init__(self, repository: MonitorRepository, queue: JobQueue):
        self.repository = repository
        self.queue = queue

    def dispatch(self, now_epoch: float) -> int:
        dispatched = 0
        for monitor in self.repository.due_monitors(now_epoch):
            job = CheckJob(
                job_id=str(uuid.uuid4()),
                monitor_id=monitor.id,
                timeout_seconds=monitor.timeout_seconds,
            )

            self.queue.publish(job)

            monitor.next_check_at = now_epoch + monitor.interval_seconds
            dispatched += 1
        return dispatched


class WorkerService:
    def __init__(
        self,
        monitor_repository: MonitorRepository,
        check_result_repository: CheckResultRepository,
        incident_repository: IncidentRepository,
        checker: HttpChecker,
    ):
        self.monitor_repository = monitor_repository
        self.check_result_repository = check_result_repository
        self.incident_repository = incident_repository
        self.checker = checker

    def process(self, job: CheckJob) -> None:
        monitor = self.monitor_repository.get_monitor(job.monitor_id)
        if not monitor or not monitor.enabled:
            return

        outcome = self.checker.check(monitor.url, monitor.timeout_seconds)
        now = datetime.now(timezone.utc).isoformat()
        success = outcome.status_code == monitor.expected_status and outcome.failure_reason is None
        result = CheckResult(
            id=job.job_id,
            monitor_id=job.monitor_id,
            timestamp=now,
            status_code=outcome.status_code,
            response_time_ms=outcome.response_time_ms,
            success=success,
            failure_reason=outcome.failure_reason,
        )
        if not self.check_result_repository.save_check_result(result):
            return

        should_open = monitor.apply_check(success)
        self.monitor_repository.save_monitor(monitor)

        if should_open:
            incident = Incident(
                id="open",
                monitor_id=job.monitor_id,
                state=IncidentState.OPEN,
                opened_at=now,
                failure_count=monitor.consecutive_failures,
            )
            self.incident_repository.open_or_keep_incident(incident)
        elif success:
            self.incident_repository.resolve_incident(job.monitor_id, now)