import uuid
from datetime import datetime, timezone

from domain.models.check import CheckResult, HttpChecker
from domain.models.monitor import Monitor
from domain.models.incident import Incident, IncidentState
from domain.repositories.check_result_repository import CheckResultRepository
from domain.repositories.incident_repository import IncidentRepository
from domain.repositories.job_queue import JobQueue, CheckJob
from domain.repositories.monitor_repository import MonitorRepository


class DispatcherService:
    def __init__(self, repository: MonitorRepository, queue: JobQueue):
        self._monitor_repository = repository
        self._job_queue = queue

    def dispatch(self, now_epoch: float) -> int:
        dispatched = 0
        for monitor in self._monitor_repository.due_monitors(now_epoch):
            monitor.next_check_at = now_epoch + monitor.interval_seconds
            self._monitor_repository.save_monitor(monitor)

            job = CheckJob(
                job_id=str(uuid.uuid4()),
                monitor_id=monitor.id,
                timeout_seconds=monitor.timeout_seconds,
            )
            self._job_queue.publish(job)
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
        self._monitor_repository = monitor_repository
        self._check_result_repository = check_result_repository
        self._incident_repository = incident_repository
        self._checker = checker

    def process(self, job: CheckJob) -> None:
        monitor: Monitor | None = self._monitor_repository.get_monitor(job.monitor_id)
        if not monitor or not monitor.enabled:
            return

        outcome = self._checker.check(monitor.url, monitor.timeout_seconds)
        now = datetime.now(timezone.utc).isoformat()

        result = CheckResult(
            id=job.job_id,
            monitor_id=job.monitor_id,
            timestamp=now,
            success=monitor.is_successful(outcome),
            outcome=outcome,
        )

        if not self._check_result_repository.save_check_result(result):
            return

        should_open = monitor.apply_check(result.success)

        self._monitor_repository.save_monitor(monitor)

        if should_open:
            incident = Incident(
                monitor_id=job.monitor_id,
                state=IncidentState.OPEN,
                opened_at=now,
                failure_count=monitor.consecutive_failures,
            )
            self._incident_repository.open_or_keep_incident(incident)
        
        elif result.success:
            self._incident_repository.resolve_incident(job.monitor_id, now)