#!/usr/bin/env python3
"""Compare upstream with the last review. Writes data/upstream.json and, with --reports, issue reports.

Exits 0 even when sources fail: the failures are recorded in the output, shown as workflow
warnings, and passed on through the `failed` step output.
"""

import argparse
import datetime
import os

import catalog_files
from upstream import drift, observe, report, sources


def collect_notes(tracking, entry):
    notes, errors = [], []
    behind = {p["product"] for p in entry["products"] if p["behind"]}
    for product in tracking["products"]:
        if product["product"] not in behind:
            continue
        try:
            notes += [{**r, "label": product["label"]} for r in sources.releases_since_review(product)]
        except observe.SOURCE_FAILURES as exc:
            errors.append(observe.describe(exc))
    return notes, errors


def build_report(harness_id, name, tracking, entry):
    result = {"drift": drift.has_drift(entry), "errors": drift.errors(entry), "fingerprint": drift.fingerprint(entry)}
    if result["drift"]:
        notes, notes_errors = collect_notes(tracking, entry)
        result["title"] = f"{name}: upstream changed since last review"
        result["body"] = report.render(harness_id, name, entry, notes, notes_errors, result["fingerprint"])
    return result


def summarise(harness_id, entry):
    versions = ", ".join(
        f"{p['label']} {p['reviewedVersion']} -> {p['latestVersion'] or 'unknown'}" for p in entry["products"]
    )
    print(f"{harness_id}: {versions}; {len(entry['newCommands'])} new, {len(entry['removedCommands'])} removed commands")
    for error in drift.errors(entry):
        # Newlines in a workflow command would let upstream text start another one.
        flat = " ".join(error.split()).replace("%", "%25")
        print(f"::warning title=Upstream check failed ({harness_id})::{flat}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=catalog_files.DATA_DIR / "upstream.json")
    parser.add_argument("--reports", help="also write per-harness issue reports to this file")
    args = parser.parse_args()

    harnesses = catalog_files.read("harnesses.json")
    tracking = catalog_files.read("tracking.json")
    baseline = catalog_files.read("command-baseline.json")
    checked_at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Saved after each agent, so a source that hangs until the step is stopped costs only the rest.
    entries, reports = {}, {}
    for harness_id, tracked in tracking.items():
        entry = drift.compare_harness(tracked, baseline[harness_id], observe.observe_harness(tracked))
        entries[harness_id] = entry
        summarise(harness_id, entry)
        catalog_files.write(args.out, {"checkedAt": checked_at, "harnesses": entries})
        if args.reports:
            reports[harness_id] = build_report(harness_id, harnesses[harness_id]["name"], tracked, entry)
            catalog_files.write(args.reports, reports)

    if "GITHUB_OUTPUT" in os.environ:
        failed = any(drift.errors(entry) for entry in entries.values())
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            output.write(f"failed={str(failed).lower()}\n")


if __name__ == "__main__":
    main()
