from domain.models.check import CheckResult
from domain.models.monitor import Monitor, IncidentAction
from domain.models.incident import Incident
from domain.ports.check_result_repository import CheckResultRepository
from domain.ports.incident_repository import IncidentRepository
from domain.ports.check_queue import CheckJob
from domain.ports.monitor_repository import MonitorRepository
from domain.ports.http_checker import HttpChecker


class WorkerService:
    """Responsible for checking monitors and handling incidents"""

    def __init__(
        self,
        monitor_repository: MonitorRepository,
        check_result_repository: CheckResultRepository,
        incident_repository: IncidentRepository,
        checker: HttpChecker,
    ):
        self._monitor_repo = monitor_repository
        self._check_result_repo = check_result_repository
        self._incident_repo = incident_repository
        self._checker = checker

    def process(self, job: CheckJob) -> None:
        monitor: Monitor | None = self._monitor_repo.get_monitor(job.monitor_id)
        if not monitor or not monitor.enabled:
            return

        result: CheckResult = self._checker.check(monitor)

        if not self._check_result_repo.save_check_result_if_new(result):
            return

        incident_action = monitor.record_check_result(result.success)

        self._monitor_repo.save_monitor(monitor)

        match(incident_action):
            case IncidentAction.OPEN_OR_KEEP:
                self._incident_repo.open_or_keep_incident(
                    Incident(
                        monitor_id=job.monitor_id,
                        opened_at=result.timestamp,
                        failure_count=monitor.consecutive_failures
                    )
                )

            case IncidentAction.RESOLVE:
                self._incident_repo.resolve_incident(job.monitor_id, result.timestamp)

            case None:
                pass
