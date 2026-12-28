from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class CheckJob:
    monitor_id: str
    timeout_seconds: int


class CheckQueue(Protocol):
    def publish(self, job: CheckJob) -> None:
        ...