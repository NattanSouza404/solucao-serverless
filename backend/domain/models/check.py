from dataclasses import dataclass

from typing import Optional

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

