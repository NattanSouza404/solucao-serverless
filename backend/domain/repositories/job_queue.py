from typing import Protocol


class JobQueue(Protocol):
    def publish(self, job) -> None:
        ...