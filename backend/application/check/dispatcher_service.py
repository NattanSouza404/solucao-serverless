from domain.repositories.check_queue import CheckQueue, CheckJob
from domain.repositories.monitor_repository import MonitorRepository

class DispatcherService:
    def __init__(self, repo: MonitorRepository, queue: CheckQueue):
        self._monitor_repository = repo
        self._check_queue = queue

    def dispatch(self, now_epoch: float) -> int:
        dispatched = 0

        for monitor in self._monitor_repository.due_monitors(now_epoch):
            monitor.schedule_next_check(now_epoch)

            self._monitor_repository.save_monitor(monitor)

            job = CheckJob(
                monitor_id=monitor.id,
                timeout_seconds=monitor.timeout_seconds,
            )

            self._check_queue.publish(job)

            dispatched += 1
            
        return dispatched
