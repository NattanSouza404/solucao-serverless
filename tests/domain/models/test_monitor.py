from domain.models.monitor import Monitor
from domain.models.url import Url

def test_create_uses_domain_defaults():
    monitor = Monitor(
        id="m1",
        name="API",
        url=Url("https://example.com"),
    )

    assert monitor.interval_seconds == 60
    assert monitor.timeout_seconds == 5
    assert monitor.expected_status == 200
    assert monitor.failure_threshold == 2