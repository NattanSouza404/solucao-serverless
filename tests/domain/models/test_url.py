import pytest

from domain.models.url import Url


@pytest.mark.parametrize("url", [
    "https://example.com",
    "http://example.com",
    "https://subdomain.example.com/path",
])
def test_url_accepts_valid_urls(url):
    assert Url(url)


@pytest.mark.parametrize("url", [
    "ftp://example.com",
    "javascript:alert('XSS')",
    "data:text/plain;base64,SGVsbG8sIFdvcmxkIQ==",
    "file:///etc/passwd",
    "mailto:example@example.com",
])
def test_url_rejects_unsupported_schemes(url):
    with pytest.raises(ValueError):
        Url(url)


@pytest.mark.parametrize("url", [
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
    with pytest.raises(ValueError):
        Url(url)
