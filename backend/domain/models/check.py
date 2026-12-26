from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol

from domain.models.url import Url


@dataclass
class HttpOutcome:
    status_code: Optional[int]
    response_time_ms: int
    failure_reason: Optional[str] = None

    @staticmethod
    def unsafe_target():
        return HttpOutcome(
            status_code=None,
            response_time_ms=0,
            failure_reason="unsafe_target"
        )

@dataclass
class CheckResult:
    id: str
    monitor_id: str
    timestamp: str
    success: bool
    outcome: HttpOutcome


class HttpChecker(Protocol):
    def check(self, url: Url, timeout_seconds: int) -> HttpOutcome:
        ...
