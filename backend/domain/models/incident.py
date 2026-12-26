from __future__ import annotations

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
    state: IncidentState
    opened_at: str
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    resolved_at: Optional[str] = None
    failure_count: int = 0