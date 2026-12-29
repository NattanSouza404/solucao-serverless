from application.monitor_service import (
    CreateMonitorRequest,
    MonitorResponse,
    MonitorService,
    UpdateMonitorRequest,
)
from domain.models.check import CheckResult
from tests.application.fakes import (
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


@fixture
def monitor_service():
    return MonitorService(
        FakeMonitorRepository()
    )

@fixture
def create_monitor_request():
    return CreateMonitorRequest(
        name="API",
        url="https://example.com",
        interval_seconds=30,
    )