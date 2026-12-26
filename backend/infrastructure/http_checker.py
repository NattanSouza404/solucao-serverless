import time
import socket
import ipaddress

from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from domain.models.check import HttpOutcome, HttpChecker
from domain.models.url import Url


class UrlCheckingHttpChecker(HttpChecker):
    def check(self, url: Url, timeout_seconds: int) -> HttpOutcome:
        if not self._is_safe_target(url):
            return HttpOutcome.unsafe_target()

        request = Request(
            url.value,
            method="GET",
            headers={
                "User-Agent": "Serverless-Monitor/1.0"
            },
        )

        started = time.monotonic()

        try:
            with urlopen(request, timeout=timeout_seconds) as response:
                response.read(64 * 1024)

                return HttpOutcome(
                    status_code=response.status,
                    response_time_ms=self._elapsed_ms(started),
                    failure_reason=None,
                )

        except HTTPError as error:
            return HttpOutcome(
                status_code=error.code,
                response_time_ms=self._elapsed_ms(started),
                failure_reason=f"http_{error.code}",
            )

        except (URLError, TimeoutError, OSError) as error:
            return HttpOutcome(
                status_code=None,
                response_time_ms=self._elapsed_ms(started),
                failure_reason=str(error),
            )

    @staticmethod
    def _is_safe_target(url: Url) -> bool:
        try:
            addresses = {
                item[4][0]
                for item in socket.getaddrinfo(url.hostname, None)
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

    @staticmethod
    def _elapsed_ms(started: float) -> int:
        return int((time.monotonic() - started) * 1000)