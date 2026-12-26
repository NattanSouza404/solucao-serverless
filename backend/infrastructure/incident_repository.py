import os

from domain.models.incident import Incident, IncidentState
from domain.repositories.incident_repository import IncidentRepository
from infrastructure.aws_resources import DynamoTable


class DynamoIncidentRepository(IncidentRepository):
    def __init__(self, table: DynamoTable | None = None):
        self.table = table or DynamoTable(
            os.environ.get("INCIDENT_TABLE", "incidents-local")
        )

    def open_or_keep_incident(self, incident: Incident) -> None:
        key = {"id": f"{incident.monitor_id}#open"}
        existing = self.table.get_item(Key=key).get("Item")
        if existing and existing.get("state") == "OPEN":
            return
        item = {
            "id": f"{incident.monitor_id}#open",
            "monitor_id": incident.monitor_id,
            "state": "OPEN",
            "opened_at": incident.opened_at,
            "resolved_at": None,
            "failure_count": incident.failure_count,
        }
        self.table.put_item(Item=item)

    def resolve_incident(self, monitor_id: str, resolved_at: str) -> None:
        key = {"id": f"{monitor_id}#open"}
        existing = self.table.get_item(Key=key).get("Item")
        if not existing or existing.get("state") != "OPEN":
            return
        self.table.update_item(
            Key=key,
            UpdateExpression="SET #state = :resolved, resolved_at = :resolved_at",
            ExpressionAttributeNames={"#state": "state"},
            ExpressionAttributeValues={
                ":resolved": "RESOLVED",
                ":resolved_at": resolved_at,
            },
        )

    def list_incidents(self, monitor_id: str) -> list[Incident]:
        response = self.table.scan(
            FilterExpression="monitor_id = :mid",
            ExpressionAttributeValues={":mid": monitor_id},
        )
        items = self.table.from_items(response)
        items.sort(key=lambda x: x.get("opened_at", ""), reverse=True)
        return [
            Incident(
                id=item["id"],
                monitor_id=item["monitor_id"],
                state=IncidentState(item["state"]),
                opened_at=item["opened_at"],
                resolved_at=item.get("resolved_at"),
                failure_count=int(item.get("failure_count", 0)),
            )
            for item in items
        ]
