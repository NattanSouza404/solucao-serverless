from __future__ import annotations

from dataclasses import dataclass

from domain.models.check import CheckResult
from domain.ports.check_result_repository import CheckResultRepository

class CheckService:

    def __init__(self, repo: CheckResultRepository):
        self._repo = repo

    
    def list_by_monitor(self, monitor_id: str, limit: int = 100) -> list[CheckResponse]:
        return [CheckResponse.from_result(item) for item in self._repo.list_check_results(monitor_id, limit)]


@dataclass(frozen=True)
class CheckResponse:
    id: str
    monitor_id: str
    timestamp: str
    status_code: int | None
    response_time_ms: int
    success: bool
    failure_reason: str | None

    @classmethod
    def from_result(cls, result: "CheckResult") -> CheckResponse:
        return cls(
            id=result.id,
            monitor_id=result.monitor_id,
            timestamp=result.timestamp,
            status_code=result.status_code,
            response_time_ms=result.response_time_ms,
            success=result.success,
            failure_reason=result.failure_reason,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "monitor_id": self.monitor_id,
            "timestamp": self.timestamp,
            "status_code": self.status_code,
            "response_time_ms": self.response_time_ms,
            "success": self.success,
            "failure_reason": self.failure_reason,
        }