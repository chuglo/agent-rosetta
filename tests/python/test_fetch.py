import http.client
import io
import json
import threading
import time
import unittest
import urllib.request
from unittest import mock

import support  # noqa: F401 (puts scripts/ on the path)
from upstream import fetch, observe, sources


class Token(unittest.TestCase):
    def test_sent_to_the_github_api_only(self):
        self.assertIn("Authorization", fetch.request_headers("https://api.github.com/repos/a/b", "t"))
        for url in (
            "https://raw.githubusercontent.com/a/b/main/x",
            "https://api.github.com.evil.example/x",
            "https://api.github.com@evil.example/x",
            "http://api.github.com/x",
        ):
            self.assertNotIn("Authorization", fetch.request_headers(url, "t"), url)

    def test_dropped_when_redirected_elsewhere(self):
        request = urllib.request.Request("https://api.github.com/x", headers={"Authorization": "Bearer t"})
        handler = fetch._SafeRedirects()
        moved = handler.redirect_request(request, None, 302, "Found", {}, "https://evil.example/x")
        self.assertFalse(moved.has_header("Authorization"))


    def test_redirects_must_stay_on_https(self):
        request = urllib.request.Request("https://api.github.com/x", headers={"Authorization": "Bearer t"})
        for target in ("http://api.github.com/x", "ftp://example.com/x"):
            with self.assertRaises(fetch.FetchError):
                fetch._SafeRedirects().redirect_request(request, None, 302, "Found", {}, target)


class Response(io.BytesIO):
    """Stands in for http.client.HTTPResponse. `length` is what the server still owes."""

    length = None


class Limits(unittest.TestCase):
    def fetch(self, *responses):
        with mock.patch.object(fetch.opener, "open", side_effect=responses), mock.patch.object(fetch.time, "sleep"):
            return fetch.fetch_text("https://example.com/x")

    def test_normal_response(self):
        self.assertEqual(self.fetch(Response(b"hello")), "hello")

    def test_oversized_response(self):
        with self.assertRaisesRegex(fetch.FetchError, "larger than"):
            self.fetch(Response(b"x" * (fetch.MAX_BYTES + 1)))

    def test_slow_body_hits_the_deadline(self):
        clock = iter(range(0, 10_000, 20))
        with mock.patch.object(fetch.time, "monotonic", side_effect=lambda: next(clock)):
            with mock.patch.object(Response, "read1", return_value=b"x"):
                with self.assertRaisesRegex(fetch.FetchError, "took longer than"):
                    self.fetch(Response())

    def test_slow_headers_hit_the_deadline(self):
        never = threading.Event()
        self.addCleanup(never.set)
        with mock.patch.object(fetch, "DEADLINE_SECONDS", 0.2), mock.patch.object(fetch.opener, "open", side_effect=lambda *a, **k: never.wait(3)):
            started = time.perf_counter()
            with self.assertRaisesRegex(fetch.FetchError, "took longer than"):
                fetch.fetch_text("https://example.com/x")
        self.assertLess(time.perf_counter() - started, 1)

    def test_truncated_body_is_retried_then_reported(self):
        def truncated():
            response = Response(b"half")
            response.length = 10
            return response

        self.assertEqual(self.fetch(truncated(), Response(b"whole")), "whole")
        with self.assertRaises(fetch.FetchError):
            self.fetch(truncated(), truncated(), truncated())

    def test_http_protocol_errors_are_fetch_errors(self):
        for error in (http.client.BadStatusLine("\x1b[2Jx"), http.client.InvalidURL("x"), http.client.IncompleteRead(b"")):
            with self.assertRaises(fetch.FetchError) as caught:
                self.fetch(error, error, error)
            self.assertNotIn("\x1b", str(caught.exception))

    def test_lone_surrogates_do_not_survive_json(self):
        with mock.patch.object(fetch, "fetch_text", return_value='{"date": "\\ud800", "ok": "\\ud83d\\ude00"}'):
            value = fetch.fetch_json("https://example.com/x")
        json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.assertEqual(value["ok"], "\U0001f600")


class Failures(unittest.TestCase):
    TRACKING = {
        "products": [{
            "product": "cli", "label": "CLI", "source": "github-release", "repo": "a/b", "tagPrefix": "v",
            "url": "https://example.com", "reviewedVersion": "1.0.0",
        }],
        "commandSources": [
            {"type": "markdown-table", "url": "https://example.com/commands.md", "minimum": 3},
            {"type": "codex-enum", "url": "https://example.com/{version}", "versionOf": "cli", "minimum": 1},
        ],
    }

    def test_everything_offline(self):
        with mock.patch.object(fetch, "fetch_text", side_effect=fetch.FetchError("offline")):
            seen = observe.observe_harness(self.TRACKING)
        self.assertEqual((seen["products"], seen["commands"]), ({}, set()))
        self.assertEqual(seen["productErrors"], {"cli": "offline"})
        self.assertIn("latest cli version unknown", seen["commandsError"])

    def test_too_few_commands_is_an_error(self):
        source = self.TRACKING["commandSources"][0]
        with mock.patch.object(fetch, "fetch_text", return_value="| `/only` | One |"):
            with self.assertRaisesRegex(sources.SourceError, "parsed 1 commands, expected at least 3"):
                sources.command_names(source, {})

    def test_unexpected_json_shape_is_contained(self):
        with mock.patch.object(fetch, "fetch_text", return_value="[]"):
            seen = observe.observe_harness(self.TRACKING)
        self.assertIn("unexpected format", seen["productErrors"]["cli"])

    def test_hostile_json_is_contained(self):
        deep = "[" * 200_000 + "]" * 200_000
        huge_version = json.dumps({"tag_name": "v1." + "9" * 5000})
        for body in (deep, huge_version):
            with mock.patch.object(fetch, "fetch_text", return_value=body):
                seen = observe.observe_harness(self.TRACKING)
            self.assertEqual(seen["products"], {})
            self.assertLess(len(seen["productErrors"]["cli"]), 400)

    def test_date_overflow_is_contained(self):
        product = {**self.TRACKING["products"][0], "source": "rss", "feedUrl": "x", "titlePattern": r"^X (\S+)$"}
        with mock.patch.object(sources.parse_releases, "parsedate_to_datetime", side_effect=OverflowError("x")):
            feed = "<rss><item><title>X 1.2</title><pubDate>x</pubDate></item></rss>"
            with mock.patch.object(fetch, "fetch_text", return_value=feed):
                seen = observe.observe_harness({"products": [product], "commandSources": []})
        self.assertIn("unexpected format", seen["productErrors"]["cli"])

    def test_far_too_many_commands_is_an_error(self):
        source = self.TRACKING["commandSources"][0]
        table = "\n".join(f"| `/c{i}` | x |" for i in range(6000))
        with mock.patch.object(fetch, "fetch_text", return_value=table):
            with self.assertRaisesRegex(sources.SourceError, "6000 commands"):
                sources.command_names(source, {})


if __name__ == "__main__":
    unittest.main()
