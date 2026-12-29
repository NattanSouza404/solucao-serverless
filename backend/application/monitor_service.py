from __future__ import annotations

from dataclasses import dataclass

from domain.models.monitor import Monitor, Url
from domain.ports.monitor_repository import MonitorRepository


class MonitorService:
    """
    Exposes monitor CRUD operations and queries checks and incidents.
    """

    def __init__(
        self,
        monitor_repository: MonitorRepository,
    ):
        self._monitor_repository = monitor_repository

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


@dataclass(frozen=True)
class CreateMonitorRequest:
    name: str
    url: str
    interval_seconds: int | None = None
    timeout_seconds: int | None = None
    expected_status: int | None = None
    failure_threshold: int | None = None


@dataclass(frozen=True)
class UpdateMonitorRequest:
    name: str | None = None
    url: str | None = None
    interval_seconds: int | None = None
    timeout_seconds: int | None = None
    expected_status: int | None = None
    failure_threshold: int | None = None


@dataclass(frozen=True)
class MonitorResponse:
    id: str
    name: str
    url: str
    interval_seconds: int
    timeout_seconds: int
    expected_status: int
    failure_threshold: int
    state: str
    enabled: bool
    consecutive_failures: int
    next_check_at: float
    created_at: str
    updated_at: str

    @classmethod
    def from_monitor(cls, monitor: Monitor) -> MonitorResponse:
        return cls(
            id=monitor.id,
            name=monitor.name,
            url=monitor.url.value,
            interval_seconds=monitor.interval_seconds,
            timeout_seconds=monitor.timeout_seconds,
            expected_status=monitor.expected_status,
            failure_threshold=monitor.failure_threshold,
            state=monitor.state.value,
            enabled=monitor.enabled,
            consecutive_failures=monitor.consecutive_failures,
            next_check_at=monitor.next_check_at,
            created_at=monitor.created_at,
            updated_at=monitor.updated_at,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "url": self.url,
            "interval_seconds": self.interval_seconds,
            "timeout_seconds": self.timeout_seconds,
            "expected_status": self.expected_status,
            "failure_threshold": self.failure_threshold,
            "state": self.state,
            "enabled": self.enabled,
            "consecutive_failures": self.consecutive_failures,
            "next_check_at": self.next_check_at,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }