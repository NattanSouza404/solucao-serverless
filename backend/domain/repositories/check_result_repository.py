from typing import Protocol

from domain.models.check import CheckResult


class CheckResultRepository(Protocol):
    def save_check_result_if_new(self, result: CheckResult) -> bool:
        """Saves the result if it doesn't already exist.

        Returns False if the same result already exists.
        """
        ...

    def list_check_results(self, monitor_id: str, limit: int = 100) -> list[CheckResult]:
        ...