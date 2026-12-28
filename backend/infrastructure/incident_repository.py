from __future__ import annotations

import os
from dataclasses import dataclass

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

        self.table.put_item(Item=IncidentDataModel.from_domain(incident).to_item())

    def resolve_incident(self, monitor_id: str, resolved_at: str) -> None:
        existing = self._find_open(monitor_id)

        if not existing:
            return

        self.table.update_item(
            Key={"id": existing.id},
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

        return [IncidentDataModel.from_item(item).to_domain() for item in items]

    def _find_open(self, monitor_id: str) -> IncidentDataModel | None:
        response = self.table.scan(
            FilterExpression=(
                "monitor_id = :mid AND attribute_not_exists(resolved_at)"
            ),
            ExpressionAttributeValues={
                ":mid": monitor_id,
            },
        )

        items = self.table.from_items(response)
        return IncidentDataModel.from_item(items[0]) if items else None


@dataclass
class IncidentDataModel:
    id: str
    monitor_id: str
    opened_at: str
    resolved_at: str | None = None
    failure_count: int = 0

    @classmethod
    def from_domain(cls, incident: Incident) -> "IncidentDataModel":
        return cls(
            id=incident.id,
            monitor_id=incident.monitor_id,
            opened_at=incident.opened_at,
            resolved_at=incident.resolved_at,
            failure_count=incident.failure_count,
        )

    @classmethod
    def from_item(cls, item: dict) -> "IncidentDataModel":
        return cls(
            id=item["id"],
            monitor_id=item["monitor_id"],
            opened_at=item["opened_at"],
            resolved_at=item.get("resolved_at"),
            failure_count=int(item.get("failure_count", 0)),
        )

    def to_item(self) -> dict:
        item = {
            "id": self.id,
            "monitor_id": self.monitor_id,
            "opened_at": self.opened_at,
            "failure_count": self.failure_count,
        }
        if self.resolved_at is not None:
            item["resolved_at"] = self.resolved_at
        return item

    def to_domain(self) -> Incident:
        return Incident(
            id=self.id,
            monitor_id=self.monitor_id,
            opened_at=self.opened_at,
            resolved_at=self.resolved_at,
            failure_count=self.failure_count,
        )