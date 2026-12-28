import time
import uuid

from datetime import datetime, timezone
from dataclasses import dataclass, field

@dataclass
class CheckResult:
    monitor_id: str
    success: bool = False
    status_code: int | None = None
    response_time_ms: int = 0
    failure_reason: str | None = None

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    _started_at: float | None = field(default=None, init=False, repr=False)

    def start_check(self) -> None:
        self._started_at = time.monotonic()

    def finish_check(
        self,
        status_code: int | None,
        expected_status: int,
        failure_reason: str | None                     
    ) -> None:
        if self._started_at is None:
            raise RuntimeError("check was not started")

        self.response_time_ms = int(
            (time.monotonic() - self._started_at) * 1000
        )
        self._started_at = None

        self.status_code = status_code
        self.failure_reason = failure_reason
        
        self.success = status_code == expected_status and failure_reason is None
