from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from enum import Enum


class IncidentState(str, Enum):
    OPEN = "OPEN"
    RESOLVED = "RESOLVED"


@dataclass
class Incident:
    id: str
    monitor_id: str
    state: IncidentState
    opened_at: str
    resolved_at: Optional[str] = None
    failure_count: int = 0