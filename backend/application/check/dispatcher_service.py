import uuid

from domain.repositories.job_queue import JobQueue, CheckJob
from domain.repositories.monitor_repository import MonitorRepository


class DispatcherService:
    def __init__(self, repository: MonitorRepository, queue: JobQueue):
        self._monitor_repository = repository
        self._job_queue = queue

    def dispatch(self, now_epoch: float) -> int:
        dispatched = 0
        for monitor in self._monitor_repository.due_monitors(now_epoch):
            monitor.next_check_at = now_epoch + monitor.interval_seconds
            self._monitor_repository.save_monitor(monitor)

            job = CheckJob(
                job_id=str(uuid.uuid4()),
                monitor_id=monitor.id,
                timeout_seconds=monitor.timeout_seconds,
            )
            self._job_queue.publish(job)
            dispatched += 1
        return dispatched
