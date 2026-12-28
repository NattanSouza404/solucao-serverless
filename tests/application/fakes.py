from domain.repositories.check_result_repository import CheckResultRepository
from domain.repositories.incident_repository import IncidentRepository
from domain.repositories.monitor_repository import MonitorRepository
from domain.repositories.http_checker import HttpChecker
from domain.repositories.check_queue import CheckQueue

class FakeMonitorRepository(MonitorRepository):
    def __init__(self):
        self.monitors = {}

    def list_monitors(self):
        return list(self.monitors.values())

    def get_monitor(self, monitor_id):
        return self.monitors.get(monitor_id)

    def save_monitor(self, monitor):
        self.monitors[monitor.id] = monitor

    def delete_monitor(self, monitor_id):
        self.monitors.pop(monitor_id, None)

    def due_monitors(self, now_epoch):
        return [m for m in self.monitors.values() if m.enabled and m.next_check_at <= now_epoch]


class FakeCheckResultRepository(CheckResultRepository):
    def __init__(self):
        self.checks = {}

    def save_check_result_if_new(self, result):
        if result.id in self.checks:
            return False
        self.checks[result.id] = result
        return True

    def list_check_results(self, monitor_id, limit=100):
        return [r for r in self.checks.values() if r.monitor_id == monitor_id][:limit]


class FakeIncidentRepository(IncidentRepository):
    def __init__(self):
        self.incidents = {}

    def open_or_keep_incident(self, incident):
        self.incidents.setdefault(incident.monitor_id, incident)

    def resolve_incident(self, monitor_id, resolved_at):
        incident = self.incidents.get(monitor_id)
        if incident:
            incident.resolved_at = resolved_at

    def list_incidents(self, monitor_id):
        return [i for i in self.incidents.values() if i.monitor_id == monitor_id]


class FakeQueue(CheckQueue):
    def __init__(self):
        self.jobs = []

    def publish(self, job):
        self.jobs.append(job)


class FakeChecker(HttpChecker):
    def __init__(self, check_result):
        self.check_result = check_result

    def check(self, monitor):
        return self.check_result
