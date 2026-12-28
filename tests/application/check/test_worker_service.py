from application.check.worker_service import WorkerService
from domain.models.check import CheckResult
from domain.models.monitor import Monitor
from domain.models.url import Url
from domain.repositories.check_queue import CheckJob

from tests.application.fakes import (
    FakeCheckResultRepository,
    FakeChecker,
    FakeIncidentRepository,
    FakeMonitorRepository,
)

from pytest import fixture

def test_duplicate_job_does_not_duplicate_check(worker_service):
    monitor = Monitor(id="m1", name="API", url=Url("https://example.com"))
    worker_service._monitor_repo.save_monitor(monitor)

    job = CheckJob(
        monitor_id="m1",
        timeout_seconds=5
    )

    worker_service.process(job)
    worker_service.process(job)
    
    assert len(worker_service._check_result_repo.checks) == 1


@fixture
def worker_service():
    return WorkerService(
        FakeMonitorRepository(),
        FakeCheckResultRepository(),
        FakeIncidentRepository(),
        FakeChecker(
            CheckResult(
                monitor_id="ID",
                status_code=200,
                response_time_ms=15,
                failure_reason=None
            )
        )
    )