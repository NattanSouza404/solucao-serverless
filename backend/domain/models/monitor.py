from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

from urllib.parse import urlparse
from dataclasses import dataclass


class MonitorState(str, Enum):
    PENDING = "PENDING"
    UP = "UP"
    DOWN = "DOWN"


class IncidentAction(Enum):
    OPEN_OR_KEEP = "OPEN_OR_KEEP"
    RESOLVE = "RESOLVE"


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

    def resume(self) -> None:
        self.enabled = True
        self.state = MonitorState.PENDING
        self.next_check_at = (
            datetime.now(timezone.utc).timestamp() + self.interval_seconds
        )
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def pause(self) -> None:
        self.enabled = False
        self.next_check_at = 0
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def schedule_next_check(self, now_epoch: float) -> None:
        self.next_check_at = now_epoch + self.interval_seconds

    def record_check_result(self, success: bool) -> IncidentAction | None:
        self.updated_at = datetime.now(timezone.utc).isoformat()
        
        if success:
            self.state = MonitorState.UP
            self.consecutive_failures = 0
            self.next_check_at = max(self.next_check_at, 0)

            return IncidentAction.RESOLVE

        else:
            self.state = MonitorState.DOWN
            self.consecutive_failures = min(
                self.consecutive_failures + 1,
                self.failure_threshold,
            )

            if self.consecutive_failures >= self.failure_threshold:
                return IncidentAction.OPEN_OR_KEEP

            return None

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

    def _validate(self) -> None:
        if not self.name:
            raise ValueError("name is required")
        
        if not 10 <= self.interval_seconds <= 86400:
            raise ValueError("interval_seconds must be between 10 and 86400")
        
        if not 1 <= self.timeout_seconds <= 300:
            raise ValueError("timeout_seconds must be between 1 and 300")
        
        if self.failure_threshold < 1:
            raise ValueError("failure_threshold must be >= 1")


@dataclass(frozen=True)
class Url:
    value: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", self._validate_and_format(self.value))

    @staticmethod
    def _validate_and_format(url: str) -> str:
        url = (url or "").strip()

        if not url:
            raise ValueError("url must not be empty")

        if any(char.isspace() or ord(char) < 32 for char in url):
            raise ValueError("url must not contain whitespace or control characters")

        try:
            parsed = urlparse(url)

            if parsed.scheme not in ("http", "https") or not parsed.hostname:
                raise ValueError("url must be an http or https URL")

            if parsed.username is not None or parsed.password is not None:
                raise ValueError("url must not contain credentials")

            port = parsed.port

            if port == 0:
                raise ValueError("url must contain a valid port")

        except ValueError as error:
            raise ValueError("invalid URL") from error

        return url

    @property
    def hostname(self) -> str:
        return urlparse(self.value).hostname or ""