import time
import socket
import ipaddress

from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from domain.models.check import CheckResult
from domain.models.url import Url
from domain.models.monitor import Monitor
from domain.repositories.http_checker import HttpChecker


class UrlCheckingHttpChecker(HttpChecker):

    def check(self, monitor: Monitor) -> CheckResult:
        if not self._is_safe_target(monitor.url):
            return CheckResult(
                monitor_id=monitor.id,
                failure_reason="unsafe_target"
            )

        result = CheckResult(monitor.id)
        result.start_check()

        request = Request(
            monitor.url.value,
            method="GET",
            headers={"User-Agent": "Serverless-Monitor/1.0"},
        )

        status_code: int | None = None
        failure_reason: str | None = None

        try:
            with urlopen(request, timeout=monitor.timeout_seconds) as response:
                response.read(64 * 1024)
                status_code = response.status

        except HTTPError as error:
            status_code = error.code
            failure_reason = f"http_{error.code}"

        except (URLError, TimeoutError, OSError) as error:
            failure_reason = str(error)

        finally:
            result.finish_check(
                status_code=status_code,
                expected_status=monitor.expected_status,
                failure_reason=failure_reason
            )

        return result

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