from decimal import Decimal

from domain.models.monitor import Monitor, MonitorState, Url
from infrastructure.aws.monitor_repository import MonitorDataModel

def test_monitor_datamodel_round_trip():
    monitor = Monitor(
        id="m1",
        name="API",
        url=Url("https://example.com"),
        interval_seconds=60,
        timeout_seconds=5,
        expected_status=200,
        failure_threshold=2,
        state=MonitorState.DOWN,
        enabled=True,
        consecutive_failures=2,
        next_check_at=1710000000.5,
        created_at="2026-01-01T00:00:00+00:00",
        updated_at="2026-01-01T00:10:00+00:00",
    )

    item = MonitorDataModel.from_domain(monitor).to_item()
    restored = MonitorDataModel.from_item(item).to_domain()

    assert item["url"] == "https://example.com"
    assert item["state"] == "DOWN"
    assert item["next_check_at"] == Decimal("1710000000.5")
    assert restored == monitor
