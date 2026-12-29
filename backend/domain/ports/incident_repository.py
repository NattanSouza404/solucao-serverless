from typing import Protocol

from domain.models.incident import Incident


class IncidentRepository(Protocol):
    def open_or_keep_incident(self, incident: Incident) -> None:
        """
        If there's already a opened incident for that monitor, updates the existing one.
        If not, opens a new incident.
        """
        ...

    def resolve_incident(self, monitor_id: str, resolved_at: str) -> None:
        ...

    def list_incidents(self, monitor_id: str) -> list[Incident]:
        ...