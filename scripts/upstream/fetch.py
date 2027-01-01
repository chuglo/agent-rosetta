"""HTTP access. The only module in this package that reads from the network."""

import http.client
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "agent-rosetta-upstream-check"
GITHUB_API = "https://api.github.com"
TIMEOUT_SECONDS = 30
DEADLINE_SECONDS = 60
MAX_BYTES = 5_000_000
ATTEMPTS = 3
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class FetchError(Exception):
    pass


def request_headers(url, token):
    headers = {"User-Agent": USER_AGENT}
    parts = urllib.parse.urlsplit(url)
    if parts.scheme == "https" and parts.netloc == "api.github.com":
        headers["Accept"] = "application/vnd.github+json"
        if token:
            headers["Authorization"] = f"Bearer {token}"
    return headers


class _SafeRedirects(urllib.request.HTTPRedirectHandler):
    """urllib follows redirects to http and ftp, and forwards Authorization to any host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urlsplit(newurl)
        if target.scheme != "https":
            raise FetchError(f"{req.full_url}: redirected to a non-https address")
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected and target.netloc != "api.github.com":
            redirected.remove_header("Authorization")
        return redirected


opener = urllib.request.build_opener(_SafeRedirects)


def _read(response, url, deadline):
    chunks, size = [], 0
    while chunk := response.read1(65_536):
        chunks.append(chunk)
        size += len(chunk)
        if size > MAX_BYTES:
            raise FetchError(f"{url}: larger than {MAX_BYTES} bytes")
        if time.monotonic() > deadline:
            raise FetchError(f"{url}: took longer than {DEADLINE_SECONDS} seconds")
    if response.length:
        raise http.client.IncompleteRead(b"", response.length)
    return b"".join(chunks)


def _request(url, deadline):
    request = urllib.request.Request(url, headers=request_headers(url, os.environ.get("GITHUB_TOKEN")))
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
                return _read(response, url, deadline).decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            reason, retry = f"HTTP {exc.code}", exc.code in RETRYABLE_STATUS
        except http.client.HTTPException as exc:
            # Its message can quote the response.
            reason, retry = type(exc).__name__, True
        except OSError as exc:
            reason, retry = str(getattr(exc, "reason", exc)), True
        if not retry or attempt == ATTEMPTS or time.monotonic() > deadline:
            raise FetchError(f"{url}: {reason}")
        time.sleep(2 ** attempt)


def fetch_text(url):
    """The socket timeout restarts with every byte, in the headers too, so the whole request runs
    in a thread that is abandoned at the deadline."""
    outcome = []

    def work():
        try:
            outcome.append((_request(url, deadline), None))
        except Exception as exc:  # Raised again below, in the caller's thread.
            outcome.append((None, exc))

    deadline = time.monotonic() + DEADLINE_SECONDS
    worker = threading.Thread(target=work, daemon=True)
    worker.start()
    worker.join(DEADLINE_SECONDS)
    if not outcome:
        raise FetchError(f"{url}: took longer than {DEADLINE_SECONDS} seconds")
    text, error = outcome[0]
    if error:
        raise error
    return text


def fetch_json(url):
    try:
        value = json.loads(fetch_text(url))
    except json.JSONDecodeError as exc:
        raise FetchError(f"{url}: not valid JSON ({exc})") from exc
    # JSON can escape half of a surrogate pair, which Python accepts but cannot write as UTF-8.
    return json.loads(json.dumps(value, ensure_ascii=False).encode("utf-8", "replace"))
