import os
from decimal import Decimal

from domain.models.monitor import Monitor, MonitorState
from domain.models.url import Url
from domain.repositories.monitor_repository import MonitorRepository
from infrastructure.aws_resources import DynamoTable


class DynamoMonitorRepository(MonitorRepository):
    def __init__(self, table=None):
        self.table = table or DynamoTable(
            os.environ.get("MONITOR_TABLE", "monitors-local")
        )

    def list_monitors(self) -> list[Monitor]:
        response = self.table.scan()
        return [self._monitor(item) for item in self.table.from_items(response)]

    def get_monitor(self, monitor_id: str) -> Monitor | None:
        item = self.table.get_item(Key={"id": monitor_id}).get("Item")
        return self._monitor(item) if item else None

    def save_monitor(self, monitor: Monitor) -> None:
        item = {
            "id": monitor.id,
            "name": monitor.name,
            "url": monitor.url.value,
            "interval_seconds": monitor.interval_seconds,
            "timeout_seconds": monitor.timeout_seconds,
            "expected_status": monitor.expected_status,
            "failure_threshold": monitor.failure_threshold,
            "state": monitor.state.value,
            "enabled": monitor.enabled,
            "consecutive_failures": monitor.consecutive_failures,
            "next_check_at": Decimal(str(monitor.next_check_at)),
            "created_at": monitor.created_at,
            "updated_at": monitor.updated_at,
        }
        self.table.put_item(Item=item)

    def delete_monitor(self, monitor_id: str) -> None:
        self.table.delete_item(Key={"id": monitor_id})

    def due_monitors(self, now_epoch: float) -> list[Monitor]:
        return [
            m for m in self.list_monitors()
            if m.enabled and m.next_check_at <= now_epoch
        ]

    def _monitor(self, item: dict) -> Monitor:
        return Monitor(
            id=item["id"],
            name=item["name"],
            url=Url(item["url"]),
            interval_seconds=int(item["interval_seconds"]),
            timeout_seconds=int(item["timeout_seconds"]),
            expected_status=int(item["expected_status"]),
            failure_threshold=int(item["failure_threshold"]),
            state=MonitorState(item["state"]),
            enabled=bool(item["enabled"]),
            consecutive_failures=int(item["consecutive_failures"]),
            next_check_at=float(item["next_check_at"]),
            created_at=item["created_at"],
            updated_at=item["updated_at"],
        )
