import os

from domain.models.incident import Incident
from domain.repositories.incident_repository import IncidentRepository
from infrastructure.aws_resources import DynamoTable


class DynamoIncidentRepository(IncidentRepository):
    def __init__(self, table: DynamoTable | None = None):
        self.table = table if table is not None else DynamoTable(
            os.environ.get("INCIDENT_TABLE", "incidents-local")
        )

    def open_or_keep_incident(self, incident: Incident) -> None:
        if self._find_open(incident.monitor_id):
            return
        
        self.table.put_item(
            Item={
                "id": incident.id,
                "monitor_id": incident.monitor_id,
                "opened_at": incident.opened_at,
                "failure_count": incident.failure_count,
            }
        )

    def resolve_incident(self, monitor_id: str, resolved_at: str) -> None:
        existing = self._find_open(monitor_id)

        if not existing:
            return
        
        self.table.update_item(
            Key={"id": existing["id"]},
            UpdateExpression="SET resolved_at = :resolved_at",
            ExpressionAttributeValues={
                ":resolved_at": resolved_at,
            },
        )

    def list_incidents(self, monitor_id: str) -> list[Incident]:
        response = self.table.scan(
            FilterExpression="monitor_id = :mid",
            ExpressionAttributeValues={
                ":mid": monitor_id,
            },
        )

        items = self.table.from_items(response)
        items.sort(
            key=lambda item: item.get("opened_at", ""),
            reverse=True,
        )

        return [
            Incident(
                id=item["id"],
                monitor_id=item["monitor_id"],
                opened_at=item["opened_at"],
                resolved_at=item.get("resolved_at"),
                failure_count=int(item.get("failure_count", 0)),
            )
            for item in items
        ]

    def _find_open(self, monitor_id: str) -> dict | None:
        response = self.table.scan(
            FilterExpression=(
                "monitor_id = :mid AND attribute_not_exists(resolved_at)"
            ),
            ExpressionAttributeValues={
                ":mid": monitor_id,
            },
        )
        
        items = self.table.from_items(response)
        return items[0] if items else None
