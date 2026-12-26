from __future__ import annotations

import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from domain.models.check import HttpOutcome, HttpChecker
from domain.models.url import Url


class UrlCheckingHttpChecker(HttpChecker):
    def check(self, url: Url, timeout_seconds: int) -> HttpOutcome:
        if not url.is_safe_target():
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
    def _elapsed_ms(started: float) -> int:
        return int((time.monotonic() - started) * 1000)