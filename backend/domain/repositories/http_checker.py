from typing import Protocol

from domain.models.monitor import Monitor
from domain.models.check import CheckResult

class HttpChecker(Protocol):
    def check(self, monitor: Monitor) -> CheckResult:
        """Perform an HTTP check for the given monitor and return the outcome (successes and failures)."""
        ...