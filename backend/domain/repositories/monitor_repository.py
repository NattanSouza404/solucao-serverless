from typing import Protocol

from domain.models.monitor import Monitor


class MonitorRepository(Protocol):
    def list_monitors(self) -> list[Monitor]:
        ...

    def get_monitor(self, monitor_id: str) -> Monitor | None:
        ...

    def save_monitor(self, monitor: Monitor) -> None:
        ...

    def delete_monitor(self, monitor_id: str) -> None:
        ...

    def due_monitors(self, now_epoch: float) -> list[Monitor]:
        ...