#!/usr/bin/env python3
"""Create, update or close one drift issue per harness, from the reports check_upstream.py wrote."""

import argparse
import http.client
import json
import os
import sys
import urllib.request

from upstream import issues
from upstream.fetch import GITHUB_API, TIMEOUT_SECONDS, opener, request_headers


def call(method, path, payload=None):
    url = GITHUB_API + path
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(
        url, data=data, method=method, headers=request_headers(url, os.environ["GITHUB_TOKEN"])
    )
    with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read())


def apply(action, repo, harness_report, existing):
    issue_path = f"/repos/{repo}/issues"
    if action == "create":
        call("POST", issue_path, {
            "title": harness_report["title"], "body": harness_report["body"], "labels": [issues.LABEL],
        })
    elif action == "update":
        call("PATCH", f"{issue_path}/{existing['number']}", {
            "title": harness_report["title"], "body": harness_report["body"],
        })
    elif action == "close":
        call("POST", f"{issue_path}/{existing['number']}/comments", {
            "body": "The reviewed versions and commands match upstream again.",
        })
        call("PATCH", f"{issue_path}/{existing['number']}", {"state": "closed", "state_reason": "completed"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports")
    parser.add_argument("--dry-run", action="store_true", help="read issues and print the plan only")
    args = parser.parse_args()

    repo = os.environ["GITHUB_REPOSITORY"]
    with open(args.reports, encoding="utf-8") as handle:
        reports = json.load(handle)
    open_issues = call("GET", f"/repos/{repo}/issues?state=open&labels={issues.LABEL}&per_page=100")
    failed = []
    for harness_id, harness_report in reports.items():
        existing = issues.find_open(open_issues, harness_id)
        action = issues.plan(harness_report, existing)
        print(f"{harness_id}: {action or 'no change'}")
        if action and not args.dry_run:
            try:
                apply(action, repo, harness_report, existing)
            except (OSError, http.client.HTTPException, ValueError) as exc:
                print(f"::error::Could not {action} the issue for {harness_id}: {type(exc).__name__} {getattr(exc, 'code', '')}")
                failed.append(harness_id)
    if failed:
        sys.exit(f"Issue sync failed for: {', '.join(failed)}")


if __name__ == "__main__":
    main()
