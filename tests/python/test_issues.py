import re
import unittest

from support import observation, tracked
from upstream import drift, issues, report

GITHUB_LIMIT = 65_536
BOT = {"login": "github-actions[bot]"}


def rendered(notes_text="- Added /c", harness="claude", repeat=1):
    entry = drift.compare_harness(tracked(), ["/a", "/b"], observation("1.0.1", ("/a", "/b", "/c")))
    notes = [{"version": "1.0.1", "publishedAt": "2026-12-01", "label": "CLI", "notes": notes_text}] * repeat
    return report.render(harness, "Claude Code", entry, notes, [], "abc123")


def harness_report(drifted=True, errors=(), fingerprint="abc123"):
    return {"drift": drifted, "errors": list(errors), "fingerprint": fingerprint}


class Rendering(unittest.TestCase):
    def test_upstream_text_cannot_leave_its_fence(self):
        body = rendered("before\n```\n@someone #12 <!-- x -->\n`````\nafter")
        fences = re.findall(r"^(`{3,})text$", body, re.MULTILINE)
        self.assertTrue(fences)
        self.assertGreater(min(map(len, fences[-1:])), 5)
        outside = re.sub(r"^(`{3,})text\n.*?\n\1$", "", body, flags=re.MULTILINE | re.DOTALL)
        self.assertNotIn("@someone", outside)

    def test_fence_opens_on_its_own_line_after_a_failed_fetch(self):
        entry = drift.compare_harness(tracked(), ["/a", "/b"], observation("1.0.1"))
        notes = [{"version": "1.0.1", "publishedAt": "", "label": "CLI", "notes": "```\n@someone"}]
        body = report.render("claude", "Claude Code", entry, notes, ["offline"], "abc123")
        self.assertEqual(re.findall(r"^.*[^`\n]`{3,}text$", body, re.MULTILINE), [])

    def test_failed_checks_are_shown_next_to_the_drift(self):
        entry = drift.compare_harness(tracked("2.0.0"), ["/a"], observation("1.0.1", commands_error="page offline"))
        body = report.render("claude", "Claude Code", entry, [], [], "abc123")
        self.assertIn("1.0.1 is older than the reviewed 2.0.0", body)
        self.assertIn("page offline", body)
        self.assertNotRegex(body, r"\| \[1\.0\.1\]")

    def test_issue_is_refreshed_once_the_checks_work_again(self):
        broken = drift.compare_harness(tracked(), ["/a"], observation("1.0.1", commands_error="offline"))
        working = drift.compare_harness(tracked(), ["/a"], observation("1.0.1"))
        self.assertNotEqual(drift.fingerprint(broken), drift.fingerprint(working))

    def test_many_commands_and_long_backtick_runs_stay_under_the_limit(self):
        names = [f"/command-{i}" for i in range(6000)]
        entry = drift.compare_harness(tracked(), ["/a"], observation("1.0.1", names))
        notes = [{"version": "1.0.1", "publishedAt": "", "label": "CLI", "notes": "/c " + "`" * 50_000}]
        body = report.render("claude", "Claude Code", entry, notes, ["x"] * 3, "abc123")
        self.assertLess(len(body), GITHUB_LIMIT)
        self.assertIn("more", body)

    def test_body_stays_under_the_limit(self):
        body = rendered("- /c is a long line of notes\n" * 3000, repeat=5)
        self.assertLess(len(body), GITHUB_LIMIT)
        self.assertIn("[truncated]", body)

    def test_command_lines_come_first(self):
        body = rendered("- Fixed a crash\n- Added /shiny for things\n- Reads /etc/hosts")
        mentions = body.split("### Release note lines that mention a command")[1].split("### Release notes since")[0]
        self.assertIn("/shiny", mentions)
        self.assertNotIn("/etc/hosts", mentions)


class Finding(unittest.TestCase):
    def test_matches_by_leading_marker(self):
        mine = {"number": 1, "body": rendered(), "user": BOT}
        self.assertIs(issues.find_open([mine], "claude"), mine)
        self.assertIsNone(issues.find_open([mine], "codex"))

    def test_quoted_marker_and_pull_requests_do_not_match(self):
        quoted = {"number": 2, "body": "text\n" + report.marker("codex"), "user": BOT}
        pull = {"number": 3, "body": report.marker("codex"), "pull_request": {}, "user": BOT}
        self.assertIsNone(issues.find_open([quoted, pull], "codex"))

    def test_someone_elses_issue_does_not_match(self):
        theirs = {"number": 4, "body": rendered(), "user": {"login": "someone"}}
        self.assertIsNone(issues.find_open([theirs], "claude"))


class Planning(unittest.TestCase):
    def setUp(self):
        self.existing = {"number": 1, "body": rendered(), "user": BOT}

    def test_drift(self):
        self.assertEqual(issues.plan(harness_report(), None), "create")
        self.assertIsNone(issues.plan(harness_report(), self.existing))
        self.assertEqual(issues.plan(harness_report(fingerprint="other"), self.existing), "update")

    def test_partial_failure_leaves_an_existing_issue_alone(self):
        self.assertIsNone(issues.plan(harness_report(fingerprint="other", errors=["x"]), self.existing))
        self.assertIsNone(issues.plan(harness_report(drifted=False, errors=["x"]), self.existing))

    def test_no_drift(self):
        self.assertEqual(issues.plan(harness_report(drifted=False), self.existing), "close")
        self.assertIsNone(issues.plan(harness_report(drifted=False), None))


if __name__ == "__main__":
    unittest.main()
