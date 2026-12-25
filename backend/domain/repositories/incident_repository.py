from typing import Protocol

from domain.models.incident import Incident, IncidentState


class IncidentRepository(Protocol):
    def open_or_keep_incident(self, incident: Incident) -> None:
        ...

    def resolve_incident(self, monitor_id: str, resolved_at: str) -> None:
        ...

    def list_incidents(self, monitor_id: str) -> list[Incident]:
        ...