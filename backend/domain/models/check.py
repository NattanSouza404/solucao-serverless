from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol

from domain.models.url import Url


@dataclass
class CheckResult:
    id: str
    monitor_id: str
    timestamp: str
    status_code: Optional[int]
    response_time_ms: int
    success: bool
    failure_reason: Optional[str] = None


@dataclass
class HttpOutcome:
    status_code: Optional[int]
    response_time_ms: int
    failure_reason: Optional[str] = None


class HttpChecker(Protocol):
    def check(self, url: Url, timeout_seconds: int) -> HttpOutcome:
        ... 