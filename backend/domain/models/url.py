from urllib.parse import urlparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Url:
    value: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", self._validate_and_format(self.value))

    @staticmethod
    def _validate_and_format(url: str) -> str:
        url = (url or "").strip()

        if not url:
            raise ValueError("url must not be empty")

        if any(char.isspace() or ord(char) < 32 for char in url):
            raise ValueError("url must not contain whitespace or control characters")

        try:
            parsed = urlparse(url)

            if parsed.scheme not in ("http", "https") or not parsed.hostname:
                raise ValueError("url must be an http or https URL")

            if parsed.username is not None or parsed.password is not None:
                raise ValueError("url must not contain credentials")

            port = parsed.port

            if port == 0:
                raise ValueError("url must contain a valid port")

        except ValueError as error:
            raise ValueError("invalid URL") from error

        return url

    @property
    def hostname(self) -> str:
        return urlparse(self.value).hostname or ""
