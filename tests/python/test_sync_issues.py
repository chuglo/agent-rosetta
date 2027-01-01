import json
import os
import tempfile
import unittest
import urllib.error
from unittest import mock

import support  # noqa: F401 (puts scripts/ on the path)
import sync_issues
from upstream import report

BOT = {"login": "github-actions[bot]"}


class Sync(unittest.TestCase):
    def sync(self, reports, open_issues, *flags, calls=None):
        calls = [] if calls is None else calls

        def call(method, path, payload=None):
            calls.append((method, path, payload))
            if payload and payload.get("title") == "rejected":
                raise urllib.error.URLError("rejected")
            return open_issues if method == "GET" else {}

        with tempfile.NamedTemporaryFile("w", suffix=".json") as handle:
            json.dump(reports, handle)
            handle.flush()
            with (
                mock.patch.object(sync_issues, "call", call),
                mock.patch.dict(os.environ, {"GITHUB_REPOSITORY": "o/r"}),
                mock.patch("sys.argv", ["sync_issues.py", handle.name, *flags]),
                mock.patch("builtins.print"),
            ):
                sync_issues.main()
        return calls[1:]

    def test_create_and_close(self):
        reports = {
            "claude": {"drift": True, "errors": [], "fingerprint": "f", "title": "T", "body": "B"},
            "codex": {"drift": False, "errors": [], "fingerprint": "g"},
        }
        open_issues = [{"number": 7, "body": report.marker("codex"), "user": BOT}]
        create, comment, close = self.sync(reports, open_issues)
        self.assertEqual(create, ("POST", "/repos/o/r/issues", {"title": "T", "body": "B", "labels": ["upstream-drift"]}))
        self.assertEqual(comment[:2], ("POST", "/repos/o/r/issues/7/comments"))
        self.assertEqual((close[0], close[1], close[2]["state"]), ("PATCH", "/repos/o/r/issues/7", "closed"))

    def test_update_and_dry_run(self):
        reports = {"claude": {"drift": True, "errors": [], "fingerprint": "new", "title": "T", "body": "B"}}
        open_issues = [{"number": 3, "body": report.marker("claude") + "\n" + report.fingerprint_line("old"), "user": BOT}]
        self.assertEqual(
            self.sync(reports, open_issues), [("PATCH", "/repos/o/r/issues/3", {"title": "T", "body": "B"})]
        )
        self.assertEqual(self.sync(reports, open_issues, "--dry-run"), [])

    def test_one_rejected_issue_does_not_stop_the_rest(self):
        report_for = lambda title: {"drift": True, "errors": [], "fingerprint": "f", "title": title, "body": "B"}  # noqa: E731
        calls = []
        with self.assertRaisesRegex(SystemExit, "claude"):
            self.sync({"claude": report_for("rejected"), "codex": report_for("T")}, [], calls=calls)
        self.assertEqual([payload["title"] for _, _, payload in calls[1:]], ["rejected", "T"])


if __name__ == "__main__":
    unittest.main()
