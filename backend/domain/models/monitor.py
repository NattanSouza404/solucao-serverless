from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

from domain.models.url import Url
from domain.models.check import CheckResult, HttpOutcome


class MonitorState(str, Enum):
    PENDING = "PENDING"
    UP = "UP"
    DOWN = "DOWN"
    PAUSED = "PAUSED"


class IncidentAction(Enum):
    OPEN_OR_KEEP = "open_or_keep"
    RESOLVE = "resolve"


@dataclass
class Monitor:
    name: str
    url: Url
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    interval_seconds: int = 60
    timeout_seconds: int = 5
    expected_status: int = 200
    failure_threshold: int = 2

    state: MonitorState = MonitorState.PENDING
    enabled: bool = True
    consecutive_failures: int = 0
    next_check_at: float = field(default_factory=lambda: 0)

    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        self.name = (self.name or "").strip()
        self._validate()

    def record_check_result(self, result: CheckResult) -> IncidentAction | None:
        if result.success:
            self.state = MonitorState.UP
            self.consecutive_failures = 0
            self.next_check_at = max(self.next_check_at, 0)
            action = IncidentAction.RESOLVE

        else:
            self.state = MonitorState.DOWN
            self.consecutive_failures = min(
                self.consecutive_failures + 1,
                self.failure_threshold,
            )
            action = (
                IncidentAction.OPEN_OR_KEEP
                if self.consecutive_failures >= self.failure_threshold
                else None
            )

        self.updated_at = datetime.now(timezone.utc).isoformat()
        return action

    def pause(self) -> None:
        self.enabled = False
        self.state = MonitorState.PAUSED
        self.next_check_at = 0
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def resume(self) -> None:
        self.enabled = True
        self.state = MonitorState.PENDING
        self.next_check_at = (
            datetime.now(timezone.utc).timestamp() + self.interval_seconds
        )
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def schedule_next_check(self, now_epoch: float) -> None:
        self.next_check_at = now_epoch + self.interval_seconds

    @classmethod
    def create(
        cls,
        name: str,
        url: Url,
        interval_seconds: int | None = None,
        timeout_seconds: int | None = None,
        expected_status: int | None = None,
        failure_threshold: int | None = None,
    ) -> Monitor:
        return cls(
            name=name,
            url=url,
            interval_seconds=interval_seconds if interval_seconds is not None else cls.interval_seconds,
            timeout_seconds=timeout_seconds if timeout_seconds is not None else cls.timeout_seconds,
            expected_status=expected_status if expected_status is not None else cls.expected_status,
            failure_threshold=failure_threshold if failure_threshold is not None else cls.failure_threshold,
        )

    def update(
        self,
        name: str | None = None,
        url: "Url | None" = None,
        interval_seconds: int | None = None,
        timeout_seconds: int | None = None,
        expected_status: int | None = None,
        failure_threshold: int | None = None,
    ) -> None:
        if name is not None:
            self.name = name

        if url is not None:
            self.url = url

        if interval_seconds is not None:
            self.interval_seconds = interval_seconds

        if timeout_seconds is not None:
            self.timeout_seconds = timeout_seconds

        if expected_status is not None:
            self.expected_status = expected_status

        if failure_threshold is not None:
            self.failure_threshold = failure_threshold

        self._validate()

        self.updated_at = datetime.now(timezone.utc).isoformat()

    def matches_expected_outcome(self, outcome: HttpOutcome) -> bool:
        return outcome.status_code == self.expected_status and outcome.failure_reason is None

    def _validate(self) -> None:
        if not self.name:
            raise ValueError("name is required")
        
        if not 10 <= self.interval_seconds <= 86400:
            raise ValueError("interval_seconds must be between 10 and 86400")
        
        if not 1 <= self.timeout_seconds <= 300:
            raise ValueError("timeout_seconds must be between 1 and 300")
        
        if self.failure_threshold < 1:
            raise ValueError("failure_threshold must be >= 1")