from pytest import mark, raises

from domain.models.monitor import Monitor, Url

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


@mark.parametrize("url", [
    "https://example.com",
    "http://example.com",
    "https://subdomain.example.com/path",
])
def test_url_accepts_valid_urls(url):
    assert Url(url)


@mark.parametrize("url", [
    "ftp://example.com",
    "javascript:alert('XSS')",
    "data:text/plain;base64,SGVsbG8sIFdvcmxkIQ==",
    "file:///etc/passwd",
    "mailto:example@example.com",
])
def test_url_rejects_unsupported_schemes(url):
    with raises(ValueError):
        Url(url)


@mark.parametrize("url", [
    "http://",
    "https://",
    "http://example.com:invalid_port",
    "http://example.com:99999",
    "http://example.com:-1",
    "http://example.com:65536",
    "http://example.com:abc",
    "http://example.com:123abc",
])
def test_url_rejects_malformed_urls(url):
    with raises(ValueError):
        Url(url)
