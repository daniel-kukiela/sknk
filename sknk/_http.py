"""HTTP plumbing shared by the SDK (`sknk.Client`), the CLI and the MCP server.

There is one implementation of retries, error extraction and path quoting, so
the three interfaces behave the same way against the API.
"""

from __future__ import annotations

import ipaddress
import json
import math
import os
import time
import urllib.parse
from collections.abc import Callable
from typing import Any

import httpx

MAX_429_RETRIES = 3
DEFAULT_TIMEOUT = 25.0
RETRYABLE_GET_STATUSES = (502, 503, 504)
IDEMPOTENT_METHODS = ("GET", "HEAD")
CREDENTIAL_HEADERS = ("authorization", "x-skunkworks-session")
ALLOW_INSECURE_ENV = "SKNK_ALLOW_INSECURE_HTTP"


class SkunkworksError(RuntimeError):
    """Structured HTTP / API error raised by `sknk.Client`, the CLI and the MCP server.

    `status_code` is 0 when there is no HTTP status to report: no response was
    received (connection refused, DNS failure, timeout... the httpx exception is
    `__cause__`), or a successful response lacked data the client needs.
    """

    def __init__(self, status_code: int, detail: str, response: httpx.Response | None = None):
        super().__init__(f"HTTP {status_code}: {detail}")
        self.status_code = status_code
        self.detail = detail
        self.response = response


def seg(val: Any) -> str:
    """Quote one URL path segment (IDs may contain `/`, `?`, spaces...).

    An empty ID is a caller error: it would build `/api/nodes//dossier`, which
    reaches a different route or a confusing 404 instead of saying what is wrong.
    """
    text = str(val if val is not None else "").strip()
    if not text:
        raise ValueError(f"Empty identifier in request path (got {val!r})")
    return urllib.parse.quote(text, safe="")


def extract_error_detail(resp: httpx.Response) -> str:
    """Extract FastAPI JSON `detail` / `error` cleanly without dumping raw HTML/JSON blobs."""
    try:
        payload = resp.json()
    except Exception:
        return (resp.text or resp.reason_phrase or "Request failed")[:400]
    if isinstance(payload, dict):
        detail = payload.get("detail") or payload.get("error") or payload.get("message")
        if isinstance(detail, str) and detail.strip():
            return detail.strip()[:500]
        if isinstance(detail, list):
            parts = []
            for item in detail[:5]:
                if isinstance(item, dict):
                    loc = ".".join(str(x) for x in (item.get("loc") or []))
                    msg = str(item.get("msg") or item)
                    parts.append(f"{loc}: {msg}" if loc else msg)
                else:
                    parts.append(str(item))
            if parts:
                return "; ".join(parts)[:500]
        if detail is not None:
            return json.dumps(detail)[:500]
    return (resp.text or resp.reason_phrase or "Request failed")[:400]


def parse_retry_after(resp: httpx.Response, attempt: int) -> float:
    raw = (resp.headers.get("Retry-After") or "").strip()
    if raw:
        try:
            val = float(raw)
            if math.isfinite(val) and val > 0:
                return min(val, 10.0)
        except ValueError:
            pass
    return min(0.5 * (2**attempt), 8.0)


def send(
    client: httpx.Client,
    method: str,
    url: str,
    *,
    headers: dict[str, str],
    params: dict[str, Any] | None = None,
    json_body: dict[str, Any] | None = None,
    max_retries: int = MAX_429_RETRIES,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> httpx.Response:
    """Send one API request with the shared retry policy; raise SkunkworksError on failure.

    - 429 is retried for every method (the request was not processed),
      waiting for Retry-After (capped at 10 s) or an exponential backoff.
    - 502/503/504 are retried only for GET/HEAD, which are safe to repeat.
    - Connection failures (nothing was sent) are retried for every method;
      other transport errors such as read timeouts only for GET/HEAD.
    - A redirect is an error: httpx does not follow it, and silently following
      it would re-send credentials to wherever it points.
    """
    check_transport_security(url, headers)
    upper = method.upper()
    idempotent = upper in IDEMPOTENT_METHODS
    headers = {"User-Agent": user_agent(), **headers}
    resp: httpx.Response | None = None
    for attempt in range(max_retries + 1):
        try:
            resp = client.request(upper, url, headers=headers, params=params, json=json_body)
        except httpx.TransportError as exc:
            not_sent = isinstance(exc, (httpx.ConnectError, httpx.ConnectTimeout))
            retryable = (not_sent or idempotent) and not isinstance(exc, httpx.UnsupportedProtocol)
            if retryable and attempt < max_retries:
                sleep_fn(min(0.4 * (attempt + 1), 2.0))
                continue
            raise SkunkworksError(
                0, f"Request to {url.split('?', 1)[0]} failed: {type(exc).__name__}: {exc}"
            ) from exc
        if resp.status_code == 429 and attempt < max_retries:
            sleep_fn(parse_retry_after(resp, attempt))
            continue
        if idempotent and resp.status_code in RETRYABLE_GET_STATUSES and attempt < max_retries:
            sleep_fn(min(0.4 * (attempt + 1), 2.0))
            continue
        break
    assert resp is not None
    if resp.status_code >= 400:
        raise SkunkworksError(resp.status_code, extract_error_detail(resp), response=resp)
    if 300 <= resp.status_code < 400:
        location = resp.headers.get("Location") or "(no Location header)"
        raise SkunkworksError(
            resp.status_code,
            f"Unexpected redirect to {location}. Point the base URL (--url / SKUNKWORKS_URL) "
            "at the final address, e.g. https://sknk.ai",
            response=resp,
        )
    return resp


def check_transport_security(url: str, headers: dict[str, str]) -> None:
    """Refuse to put an API key or session token on the wire unencrypted.

    Plain http:// is allowed for loopback hosts (local development) and when
    SKNK_ALLOW_INSECURE_HTTP=1 is set; requests without credentials are not
    affected.
    """
    parts = urllib.parse.urlsplit(url)
    if parts.scheme.lower() != "http":
        return
    if not any(v and k.lower() in CREDENTIAL_HEADERS for k, v in headers.items()):
        return
    host = parts.hostname or ""
    if _is_loopback(host) or os.environ.get(ALLOW_INSECURE_ENV, "").strip().lower() in ("1", "true", "yes"):
        return
    raise SkunkworksError(
        0,
        f"Refusing to send credentials over plain http:// to {host}. Use https://, "
        f"or set {ALLOW_INSECURE_ENV}=1 for a trusted development server.",
    )


def _is_loopback(host: str) -> bool:
    host = host.lower()
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def decode(resp: httpx.Response, *, expect_text: bool = False) -> Any:
    """Return the body as text, or as parsed JSON (`{}` for an empty body such as a 204)."""
    if expect_text:
        return resp.text
    if not resp.content.strip():
        return {}
    try:
        return resp.json()
    except ValueError as exc:
        content_type = resp.headers.get("Content-Type") or "no Content-Type"
        raise SkunkworksError(
            resp.status_code,
            f"Expected a JSON response but got {content_type}: {resp.text[:200]!r}",
            response=resp,
        ) from exc


def user_agent() -> str:
    from . import __version__  # imported lazily: sknk/__init__ imports this module

    return f"sknk/{__version__} python-httpx/{httpx.__version__}"
