from __future__ import annotations

from urllib.parse import urlparse
import ipaddress
import socket
from dataclasses import dataclass


@dataclass(frozen=True)
class Url:
    value: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", self._validate_and_format(self.value))

    @staticmethod
    def _validate_and_format(url: str) -> str:
        url = (url or "").strip()
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError("url must be an http or https URL")
        if parsed.username or parsed.password:
            raise ValueError("url must not contain credentials")
        return url

    @property
    def hostname(self) -> str:
        return urlparse(self.value).hostname or ""

    def is_safe_target(self) -> bool:
        try:
            addresses = {
                item[4][0]
                for item in socket.getaddrinfo(self.hostname, None)
            }
            if not addresses:
                return False
            for address in addresses:
                ip = ipaddress.ip_address(address)
                if (
                    ip.is_private
                    or ip.is_loopback
                    or ip.is_link_local
                    or ip.is_reserved
                    or ip.is_unspecified
                ):
                    return False
            return True
        except (socket.gaierror, ValueError):
            return False