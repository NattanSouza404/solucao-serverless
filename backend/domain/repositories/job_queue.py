from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class CheckJob:
    job_id: str
    monitor_id: str
    timeout_seconds: int
    

class JobQueue(Protocol):
    def publish(self, job: CheckJob) -> None:
        ...