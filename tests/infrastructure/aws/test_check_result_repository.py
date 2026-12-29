from decimal import Decimal

from domain.models.check import CheckResult
from infrastructure.aws.check_result_repository import CheckResultDataModel

def test_check_result_datamodel_round_trip():
    result = CheckResult(
        id="c1",
        monitor_id="m1",
        timestamp="2026-01-01T00:00:00+00:00",
        status_code=200,
        response_time_ms=123,
        success=True,
        failure_reason=None,
    )

    item = CheckResultDataModel.from_domain(result).to_item()
    restored = CheckResultDataModel.from_item(item).to_domain()

    assert item == {
        "id": "c1",
        "monitor_id": "m1",
        "timestamp": "2026-01-01T00:00:00+00:00",
        "status_code": 200,
        "response_time_ms": 123,
        "success": True,
        "failure_reason": None,
    }
    assert restored == result


def test_check_result_datamodel_from_item_normalizes_types():
    model = CheckResultDataModel.from_item(
        {
            "id": "c2",
            "monitor_id": "m1",
            "timestamp": "2026-01-01T00:00:00+00:00",
            "status_code": None,
            "response_time_ms": Decimal("98"),
            "success": 0,
            "failure_reason": "timeout",
        }
    )

    assert model.status_code is None
    assert model.response_time_ms == 98
    assert model.success is False
    assert model.failure_reason == "timeout"
