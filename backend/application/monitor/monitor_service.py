from __future__ import annotations

from domain.models.monitor import Monitor
from domain.models.url import Url
from domain.repositories.check_result_repository import CheckResultRepository
from domain.repositories.incident_repository import IncidentRepository
from domain.repositories.monitor_repository import MonitorRepository

from .dtos import (
    CreateMonitorRequest,
    CheckResponse,
    MonitorResponse,
    UpdateMonitorRequest,
    IncidentResponse
)


class MonitorService:
    def __init__(
        self,
        monitor_repository: MonitorRepository,
        check_result_repository: CheckResultRepository,
        incident_repository: IncidentRepository,
    ):
        self._monitor_repository = monitor_repository
        self._check_result_repository = check_result_repository
        self._incident_repository = incident_repository

    def create(self, data: CreateMonitorRequest) -> MonitorResponse:
        monitor = Monitor.create(
            name=data.name,
            url=Url(data.url),
            interval_seconds=data.interval_seconds,
            timeout_seconds=data.timeout_seconds,
            expected_status=data.expected_status,
            failure_threshold=data.failure_threshold,
        )

        self._monitor_repository.save_monitor(monitor)
        return MonitorResponse.from_monitor(monitor)

    def list(self) -> list[MonitorResponse]:
        return [MonitorResponse.from_monitor(item) for item in self._monitor_repository.list_monitors()]

    def get(self, monitor_id: str) -> MonitorResponse | None:
        monitor = self._monitor_repository.get_monitor(monitor_id)
        return MonitorResponse.from_monitor(monitor) if monitor else None

    def update(self, monitor_id: str, dto: UpdateMonitorRequest) -> MonitorResponse | None:
        monitor = self._monitor_repository.get_monitor(monitor_id)
        if not monitor:
            return None

        monitor.update(
            name=dto.name,
            url=Url(dto.url) if dto.url is not None else None,
            interval_seconds=dto.interval_seconds,
            timeout_seconds=dto.timeout_seconds,
            expected_status=dto.expected_status,
            failure_threshold=dto.failure_threshold,
        )

        self._monitor_repository.save_monitor(monitor)
        return MonitorResponse.from_monitor(monitor)

    def set_enabled(self, monitor_id: str, enabled: bool) -> MonitorResponse | None:
        monitor = self._monitor_repository.get_monitor(monitor_id)
        if not monitor:
            return None
        if enabled:
            monitor.resume()
        else:
            monitor.pause()

        self._monitor_repository.save_monitor(monitor)
        return MonitorResponse.from_monitor(monitor)

    def delete(self, monitor_id: str) -> bool:
        if not self._monitor_repository.get_monitor(monitor_id):
            return False

        self._monitor_repository.delete_monitor(monitor_id)
        return True

    def checks(self, monitor_id: str, limit: int = 100) -> list[CheckResponse]:
        return [CheckResponse.from_result(item) for item in self._check_result_repository.list_check_results(monitor_id, limit)]

    def incidents(self, monitor_id: str) -> list[IncidentResponse]:
        return [IncidentResponse.from_incident(item) for item in self._incident_repository.list_incidents(monitor_id)]