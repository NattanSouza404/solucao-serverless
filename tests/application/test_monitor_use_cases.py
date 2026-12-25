from application.check.check_service import CheckJob, DispatcherService, WorkerService
from application.monitor.monitor_service import (
    CheckResponse,
    CreateMonitorRequest,
    IncidentResponse,
    MonitorResponse,
    MonitorService,
    UpdateMonitorRequest,
)
from domain.models.check import CheckResult, HttpOutcome
from domain.models.incident import Incident, IncidentState
from domain.models.monitor import Monitor
from domain.models.url import Url


class FakeMonitorRepository:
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


class FakeCheckResultRepository:
    def __init__(self):
        self.checks = {}

    def save_check_result(self, result):
        if result.id in self.checks:
            return False
        self.checks[result.id] = result
        return True

    def list_check_results(self, monitor_id, limit=100):
        return [r for r in self.checks.values() if r.monitor_id == monitor_id][:limit]


class FakeIncidentRepository:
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


class FakeQueue:
    def __init__(self):
        self.jobs = []

    def publish(self, job):
        self.jobs.append(job)


class FakeChecker:
    def __init__(self, outcome):
        self.outcome = outcome

    def check(self, url, timeout_seconds):
        return self.outcome


def test_create_list_update_and_delete():
    monitor_repo = FakeMonitorRepository()
    use_cases = MonitorService(monitor_repo, FakeCheckResultRepository(), FakeIncidentRepository())
    monitor = use_cases.create(CreateMonitorRequest(
        name="API",
        url="https://example.com",
        interval_seconds=30,
    ))
    assert use_cases.list()[0].id == monitor.id
    updated = use_cases.update(monitor.id, UpdateMonitorRequest(name="Updated"))
    assert updated is not None
    assert updated.name == "Updated"
    assert use_cases.delete(monitor.id)


def test_create_uses_domain_defaults():
    created = MonitorService(
        FakeMonitorRepository(),
        FakeCheckResultRepository(),
        FakeIncidentRepository(),
    ).create(
        CreateMonitorRequest(name="API", url="https://example.com")
    )
    assert created.interval_seconds == 60
    assert created.timeout_seconds == 5
    assert created.expected_status == 200
    assert created.failure_threshold == 2


def test_use_cases_return_dtos():
    monitor_repo = FakeMonitorRepository()
    check_repo = FakeCheckResultRepository()
    incident_repo = FakeIncidentRepository()
    use_cases = MonitorService(monitor_repo, check_repo, incident_repo)
    created = use_cases.create(CreateMonitorRequest(name="API", url="https://example.com"))
    check_repo.save_check_result(CheckResult(
        id="c1",
        monitor_id=created.id,
        timestamp="2026-01-01T00:00:00+00:00",
        status_code=200,
        response_time_ms=12,
        success=True,
    ))
    incident_repo.open_or_keep_incident(Incident(
        id="open",
        monitor_id=created.id,
        state=IncidentState.OPEN,
        opened_at="2026-01-01T00:00:00+00:00",
    ))
    assert isinstance(created, MonitorResponse)
    assert isinstance(use_cases.list()[0], MonitorResponse)
    assert isinstance(use_cases.get(created.id), MonitorResponse)
    assert isinstance(use_cases.update(created.id, UpdateMonitorRequest(name="New")), MonitorResponse)
    assert isinstance(use_cases.set_enabled(created.id, False), MonitorResponse)
    assert isinstance(use_cases.checks(created.id)[0], CheckResponse)
    assert isinstance(use_cases.incidents(created.id)[0], IncidentResponse)


def test_dispatcher_schedules_due_monitor():
    repo = FakeMonitorRepository()
    monitor = Monitor(id="m1", name="API", url=Url("https://example.com"), next_check_at=10)
    repo.save_monitor(monitor)
    queue = FakeQueue()
    dispatched = DispatcherService(repo, queue).dispatch(20)
    assert dispatched == 1
    assert len(queue.jobs) == 1
    assert isinstance(queue.jobs[0], CheckJob)


def test_duplicate_job_does_not_duplicate_check():
    monitor_repo = FakeMonitorRepository()
    check_repo = FakeCheckResultRepository()
    incident_repo = FakeIncidentRepository()
    monitor_repo.save_monitor(Monitor(id="m1", name="API", url=Url("https://example.com")))
    use_cases = WorkerService(monitor_repo, check_repo, incident_repo, FakeChecker(HttpOutcome(200, 15, None)))
    job = CheckJob(job_id="job-1", monitor_id="m1", timeout_seconds=5)
    use_cases.process(job)
    use_cases.process(job)
    assert len(check_repo.checks) == 1