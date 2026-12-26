from application.check.worker_service import WorkerService
from domain.models.check import HttpOutcome
from domain.models.monitor import Monitor
from domain.models.url import Url
from domain.repositories.job_queue import CheckJob

from tests.application.fakes import (
    FakeCheckResultRepository,
    FakeChecker,
    FakeIncidentRepository,
    FakeMonitorRepository,
)

from pytest import fixture

def test_duplicate_job_does_not_duplicate_check(worker_service):
    monitor = Monitor(id="m1", name="API", url=Url("https://example.com"))
    worker_service._monitor_repository.save_monitor(monitor)

    job = CheckJob(
        job_id="job-1",
        monitor_id="m1",
        timeout_seconds=5
    )

    worker_service.process(job)
    worker_service.process(job)
    
    assert len(worker_service._check_result_repository.checks) == 1


@fixture
def worker_service():
    return WorkerService(
        FakeMonitorRepository(),
        FakeCheckResultRepository(),
        FakeIncidentRepository(),
        FakeChecker(HttpOutcome(200, 15, None))
    )