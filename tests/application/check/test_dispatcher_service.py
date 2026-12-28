from pytest import fixture

from application.check.dispatcher_service import DispatcherService
from domain.models.monitor import Monitor
from domain.models.url import Url
from tests.application.fakes import FakeMonitorRepository, FakeQueue


def test_dispatcher_schedules_due_monitor(dispatcher_service):
    monitor = Monitor(id="m1", name="API", url=Url("https://example.com"))

    dispatcher_service._monitor_repository.save_monitor(monitor)

    dispatched = dispatcher_service.dispatch(20)

    assert dispatched == 1
    assert len(dispatcher_service._check_queue.jobs) == 1
    assert dispatcher_service._check_queue.jobs[0].monitor_id == monitor.id


@fixture
def dispatcher_service():
    return DispatcherService(FakeMonitorRepository(), FakeQueue())