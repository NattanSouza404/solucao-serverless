from typing import Protocol

from domain.models.monitor import Monitor
from domain.models.check import HttpOutcome

class HttpChecker(Protocol):
    def check(self, monitor: Monitor) -> HttpOutcome:
        """Perform an HTTP check for the given monitor and return the outcome (successes and failures)."""
        ...