from typing import Protocol

class SqsJob(Protocol):
    job_id: str
    

class JobQueue(Protocol):
    def publish(self, job: SqsJob) -> None:
        ...