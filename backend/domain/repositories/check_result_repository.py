from typing import Protocol

from domain.models.check import CheckResult


class CheckResultRepository(Protocol):
    def save_check_result(self, result: CheckResult) -> bool:
        ...

    def list_check_results(self, monitor_id: str, limit: int = 100) -> list[CheckResult]:
        ...