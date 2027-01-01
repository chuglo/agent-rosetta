"""Decides what to do with a harness's drift issue. No network access."""

from . import report

LABEL = "upstream-drift"
BOT = "github-actions[bot]"


def find_open(open_issues, harness_id):
    """The marker must be the first line, so quoted release notes cannot imitate it."""
    for issue in open_issues:
        # A deleted account leaves `user` null.
        if "pull_request" in issue or (issue.get("user") or {}).get("login") != BOT:
            continue
        if (issue.get("body") or "").startswith(report.marker(harness_id)):
            return issue
    return None


def plan(harness_report, existing):
    """Return "create", "update", "close" or None."""
    if harness_report["drift"]:
        if existing is None:
            return "create"
        # A partial check knows less than the issue may already say.
        if harness_report["errors"]:
            return None
        current = report.fingerprint_line(harness_report["fingerprint"])
        return None if current in existing["body"].splitlines()[:2] else "update"
    if existing is not None and not harness_report["errors"]:
        return "close"
    return None
