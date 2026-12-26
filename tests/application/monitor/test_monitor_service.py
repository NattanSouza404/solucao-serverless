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
from tests.application.fakes import (
    FakeCheckResultRepository,
    FakeIncidentRepository,
    FakeMonitorRepository,
)

from pytest import fixture

def test_get_monitor(monitor_service, create_monitor_request):
    created = monitor_service.create(create_monitor_request)

    monitor = monitor_service.get(created.id)

    assert monitor.id == created.id
    assert monitor.name == created.name

    assert isinstance(monitor, MonitorResponse)


def test_create_monitor(monitor_service, create_monitor_request):
    created = monitor_service.create(create_monitor_request)

    assert created.id is not None
    assert created.name == "API"
    assert created.url == "https://example.com"

    assert isinstance(created, MonitorResponse)


def test_list_monitors(monitor_service, create_monitor_request):
    created = monitor_service.create(create_monitor_request)

    monitors = monitor_service.list()

    assert len(monitors) == 1
    assert monitors[0].id == created.id
    assert all(isinstance(m, MonitorResponse) for m in monitors)


def test_update_monitor(monitor_service, create_monitor_request):
    created = monitor_service.create(create_monitor_request)

    updated = monitor_service.update(
        created.id,
        UpdateMonitorRequest(name="Updated"),
    )

    assert updated is not None
    assert updated.name == "Updated"
    assert isinstance(updated, MonitorResponse)


def test_delete_monitor(monitor_service, create_monitor_request):
    created = monitor_service.create(create_monitor_request)

    deleted = monitor_service.delete(created.id)

    assert deleted is True
    assert monitor_service.list() == []


def test_delete_monitor_no_monitor_to_delete(monitor_service):
    deleted = monitor_service.delete("non-existent-id")

    assert deleted is False
    assert monitor_service.list() == []


def test_set_enabled_monitor(monitor_service, create_monitor_request):
    monitor = monitor_service.create(create_monitor_request)

    updated = monitor_service.set_enabled(monitor.id, False)

    assert updated.id == monitor.id
    assert updated.enabled is False


def test_list_monitor_incidents(monitor_service, create_monitor_request):
    monitor = monitor_service.create(create_monitor_request)

    monitor_service._incident_repository.open_or_keep_incident(Incident(
        id="i1",
        monitor_id=monitor.id,
        state=IncidentState.OPEN,
        opened_at="2026-01-01T00:00:00+00:00",
    ))

    incidents = monitor_service.incidents(monitor.id)

    assert len(incidents) == 1
    assert isinstance(incidents[0], IncidentResponse)
    assert incidents[0].id == "i1"
    assert incidents[0].state == IncidentState.OPEN


def test_list_monitor_checks(monitor_service, create_monitor_request):
    monitor = monitor_service.create(create_monitor_request)

    monitor_service._check_result_repository.save_check_result_if_new(CheckResult(
        id="c1",
        monitor_id=monitor.id,
        timestamp="2026-01-01T00:00:00+00:00",
        success=True,
        outcome=HttpOutcome(status_code=200, response_time_ms=12),
    ))

    checks = monitor_service.checks(monitor.id)

    assert len(checks) == 1
    assert isinstance(checks[0], CheckResponse)
    assert checks[0].id == "c1"
    assert checks[0].success is True
    assert checks[0].status_code == 200


@fixture
def monitor_service():
    return MonitorService(
        FakeMonitorRepository(),
        FakeCheckResultRepository(),
        FakeIncidentRepository(),
    )

@fixture
def create_monitor_request():
    return CreateMonitorRequest(
        name="API",
        url="https://example.com",
        interval_seconds=30,
    )