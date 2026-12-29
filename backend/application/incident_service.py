from __future__ import annotations

from dataclasses import dataclass

from domain.models.incident import Incident
from domain.ports.incident_repository import IncidentRepository

class IncidentService:
    def __init__(self, repo: IncidentRepository):
        self._repo = repo

    def list_by_monitor(self, monitor_id: str) -> list[IncidentResponse]:
        return [IncidentResponse.from_incident(item) for item in self._repo.list_incidents(monitor_id)]


@dataclass(frozen=True)
class IncidentResponse:
    id: str
    monitor_id: str
    state: str
    opened_at: str
    resolved_at: str | None
    failure_count: int

    @classmethod
    def from_incident(cls, incident: Incident) -> IncidentResponse:
        return cls(
            id=incident.id,
            monitor_id=incident.monitor_id,
            state=incident.state,
            opened_at=incident.opened_at,
            resolved_at=incident.resolved_at,
            failure_count=incident.failure_count,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "monitor_id": self.monitor_id,
            "state": self.state,
            "opened_at": self.opened_at,
            "resolved_at": self.resolved_at,
            "failure_count": self.failure_count,
        }