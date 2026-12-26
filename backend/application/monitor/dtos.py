from __future__ import annotations

from dataclasses import dataclass

from domain.models.incident import Incident
from domain.models.check import CheckResult
from domain.models.monitor import Monitor


@dataclass(frozen=True)
class CreateMonitorRequest:
    name: str
    url: str
    interval_seconds: int | None = None
    timeout_seconds: int | None = None
    expected_status: int | None = None
    failure_threshold: int | None = None


@dataclass(frozen=True)
class UpdateMonitorRequest:
    name: str | None = None
    url: str | None = None
    interval_seconds: int | None = None
    timeout_seconds: int | None = None
    expected_status: int | None = None
    failure_threshold: int | None = None


@dataclass(frozen=True)
class MonitorResponse:
    id: str
    name: str
    url: str
    interval_seconds: int
    timeout_seconds: int
    expected_status: int
    failure_threshold: int
    state: str
    enabled: bool
    consecutive_failures: int
    next_check_at: float
    created_at: str
    updated_at: str

    @classmethod
    def from_monitor(cls, monitor: Monitor) -> MonitorResponse:
        return cls(
            id=monitor.id,
            name=monitor.name,
            url=monitor.url.value,
            interval_seconds=monitor.interval_seconds,
            timeout_seconds=monitor.timeout_seconds,
            expected_status=monitor.expected_status,
            failure_threshold=monitor.failure_threshold,
            state=monitor.state.value,
            enabled=monitor.enabled,
            consecutive_failures=monitor.consecutive_failures,
            next_check_at=monitor.next_check_at,
            created_at=monitor.created_at,
            updated_at=monitor.updated_at,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "url": self.url,
            "interval_seconds": self.interval_seconds,
            "timeout_seconds": self.timeout_seconds,
            "expected_status": self.expected_status,
            "failure_threshold": self.failure_threshold,
            "state": self.state,
            "enabled": self.enabled,
            "consecutive_failures": self.consecutive_failures,
            "next_check_at": self.next_check_at,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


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
            status_code=result.outcome.status_code,
            response_time_ms=result.outcome.response_time_ms,
            success=result.success,
            failure_reason=result.outcome.failure_reason,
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


@dataclass(frozen=True)
class IncidentResponse:
    id: str
    monitor_id: str
    state: str
    opened_at: str
    resolved_at: str | None
    failure_count: int

    @classmethod
    def from_incident(cls, incident: "Incident") -> IncidentResponse:
        return cls(
            id=incident.id,
            monitor_id=incident.monitor_id,
            state=incident.state.value,
            opened_at=incident.opened_at,
            resolved_at=incident.resolved_at,
            failure_count=incident.failure_count,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "monitor_id": self.monitor_id,
            "state": self.state,
            "opened_at": self.opened_at,
            "resolved_at": self.resolved_at,
            "failure_count": self.failure_count,
        }