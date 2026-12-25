from __future__ import annotations

from urllib.error import URLError
from urllib.request import Request, urlopen, HTTPError

from dataclasses import dataclass

from domain.models.check import HttpOutcome, HttpChecker
from domain.models.url import Url


class UrlCheckingHttpChecker(HttpChecker):
    def check(self, url: Url, timeout_seconds: int) -> HttpOutcome:
        allow_local = False
        if not allow_local and not url.is_safe_target():
            return HttpOutcome(None, 0, "unsafe_target")

        started = __import__("time").monotonic()
        request = Request(url.value, method="GET", headers={"User-Agent": "Serverless-Monitor/1.0"})

        try:
            with urlopen(request, timeout=timeout_seconds) as response:
                status = response.status
                response.read(64 * 1024)
                elapsed = int((__import__("time").monotonic() - started) * 1000)
                return HttpOutcome(status, elapsed, None)
        except Exception as error:
            code = getattr(error, "code", None)
            return HttpOutcome(code, int(__import__("time").monotonic() * 1000), f"http_{code}")