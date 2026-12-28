import uuid

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class IncidentState(str, Enum):
    OPEN = "OPEN"
    RESOLVED = "RESOLVED"


@dataclass
class Incident:
    monitor_id: str
    opened_at: str
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    resolved_at: Optional[str] = None
    failure_count: int = 0

    @property
    def state(self) -> IncidentState:
        return (
            IncidentState.RESOLVED
            if self.resolved_at is not None
            else IncidentState.OPEN
        )