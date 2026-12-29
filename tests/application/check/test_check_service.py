from domain.models.check import CheckResult
from tests.application.fakes import FakeCheckResultRepository

from pytest import fixture

from application.check import CheckService, CheckResponse

def test_list_monitor_checks(check_service):
    check_service._repo.save_check_result_if_new(CheckResult(
        id="c1",
        monitor_id="MONITOR-ID",
        timestamp="2026-01-01T00:00:00+00:00",
        success=True,
        status_code=200,
        response_time_ms=12
    ))

    checks = check_service.list_by_monitor("MONITOR-ID")

    assert len(checks) == 1
    assert isinstance(checks[0], CheckResponse)
    assert checks[0].id == "c1"
    assert checks[0].success is True
    assert checks[0].status_code == 200

@fixture
def check_service():
    return CheckService(
        FakeCheckResultRepository()
    )