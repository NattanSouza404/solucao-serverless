import os
from decimal import Decimal

from boto3.dynamodb.conditions import Key

from domain.models.monitor import Monitor, MonitorState
from domain.models.url import Url
from domain.repositories.monitor_repository import MonitorRepository
from infrastructure.dynamodb_utils import items_from, table_from_env


class DynamoMonitorRepository(MonitorRepository):
    def __init__(self, table=None):
        if table is not None:
            self.table = table
        else:
            self.table = table_from_env(os.environ.get("MONITOR_TABLE", "monitors-local"))

    def list_monitors(self) -> list[Monitor]:
        response = self.table.scan(
            FilterExpression="begins_with(PK, :pk) AND SK = :sk",
            ExpressionAttributeValues={":pk": "MONITOR#", ":sk": "METADATA"},
        )
        return [self._monitor(item) for item in items_from(response)]

    def get_monitor(self, monitor_id: str) -> Monitor | None:
        item = self.table.get_item(
            Key={"PK": f"MONITOR#{monitor_id}", "SK": "METADATA"}
        ).get("Item")
        return self._monitor(item) if item else None

    def save_monitor(self, monitor: Monitor) -> None:
        item = {
            "PK": f"MONITOR#{monitor.id}",
            "SK": "METADATA",
            "GSI1PK": "ENABLED" if monitor.enabled else "DISABLED",
            "GSI1SK": Decimal(str(monitor.next_check_at)),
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
        pk = f"MONITOR#{monitor_id}"
        self.table.delete_item(Key={"PK": pk, "SK": "METADATA"})
        response = self.table.query(KeyConditionExpression=Key("PK").eq(pk))
        for item in items_from(response):
            if item["SK"] != "METADATA":
                self.table.delete_item(Key={"PK": pk, "SK": item["SK"]})

    def due_monitors(self, now_epoch: float) -> list[Monitor]:
        response = self.table.query(
            IndexName="EnabledNextCheckIndex",
            KeyConditionExpression=Key("GSI1PK").eq("ENABLED") & Key("GSI1SK").lte(Decimal(str(now_epoch))),
        )
        return [self._monitor(item) for item in items_from(response)]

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