import os
from dataclasses import dataclass
from decimal import Decimal

from domain.models.monitor import Monitor, MonitorState, Url
from domain.ports.monitor_repository import MonitorRepository
from infrastructure.aws.aws_resources import DynamoTable


class DynamoMonitorRepository(MonitorRepository):
    def __init__(self, table=None):
        self.table = table or DynamoTable(
            os.environ.get("MONITOR_TABLE", "monitors-local")
        )

    def list_monitors(self) -> list[Monitor]:
        response = self.table.scan()
        return [MonitorDataModel.from_item(item).to_domain() for item in self.table.from_items(response)]

    def get_monitor(self, monitor_id: str) -> Monitor | None:
        item = self.table.get_item(Key={"id": monitor_id}).get("Item")
        return MonitorDataModel.from_item(item).to_domain() if item else None

    def save_monitor(self, monitor: Monitor) -> None:
        self.table.put_item(Item=MonitorDataModel.from_domain(monitor).to_item())

    def delete_monitor(self, monitor_id: str) -> None:
        self.table.delete_item(Key={"id": monitor_id})

    def list_monitors_due_for_check(self, now_epoch: float) -> list[Monitor]:
        return [
            m for m in self.list_monitors()
            if m.enabled and m.next_check_at <= now_epoch
        ]


@dataclass
class MonitorDataModel:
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
    def from_domain(cls, monitor: Monitor) -> "MonitorDataModel":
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

    @classmethod
    def from_item(cls, item: dict) -> "MonitorDataModel":
        return cls(
            id=item["id"],
            name=item["name"],
            url=item["url"],
            interval_seconds=int(item["interval_seconds"]),
            timeout_seconds=int(item["timeout_seconds"]),
            expected_status=int(item["expected_status"]),
            failure_threshold=int(item["failure_threshold"]),
            state=item["state"],
            enabled=bool(item["enabled"]),
            consecutive_failures=int(item["consecutive_failures"]),
            next_check_at=float(item["next_check_at"]),
            created_at=item["created_at"],
            updated_at=item["updated_at"],
        )

    def to_item(self) -> dict:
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
            "next_check_at": Decimal(str(self.next_check_at)),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def to_domain(self) -> Monitor:
        return Monitor(
            id=self.id,
            name=self.name,
            url=Url(self.url),
            interval_seconds=self.interval_seconds,
            timeout_seconds=self.timeout_seconds,
            expected_status=self.expected_status,
            failure_threshold=self.failure_threshold,
            state=MonitorState(self.state),
            enabled=self.enabled,
            consecutive_failures=self.consecutive_failures,
            next_check_at=self.next_check_at,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )