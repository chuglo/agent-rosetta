#!/usr/bin/env python3
"""Validate data/*.json. Checks structure and cross-references, not whether links load."""

import argparse
import datetime
import subprocess
import sys
from pathlib import Path

import catalog_files
from validation import catalog, content, guidance, tables, tracking, updates

UPSTREAM = "upstream.json"
IGNORED = {".DS_Store"}


def _folder_errors(data_dir):
    """Everything in data/ is published, so it may hold only the files this script checks."""
    errors = []
    expected = {f"{name}.json" for name in catalog_files.FILES}
    for path in sorted(Path(data_dir).iterdir()):
        if path.is_symlink() or not path.is_file():
            errors.append(f"{path.name} must be a regular file")
        elif path.name == UPSTREAM:
            tracked = subprocess.run(
                ["git", "-C", data_dir, "ls-files", "--", UPSTREAM], capture_output=True, text=True, check=False
            )
            if tracked.stdout.strip():
                errors.append(f"{UPSTREAM} is generated and must not be committed")
        elif path.name not in expected | IGNORED:
            errors.append(f"{path.name} is not a known data file")
    return errors


def load_all(data_dir):
    data, errors = {}, _folder_errors(data_dir)
    for name in catalog_files.FILES:
        try:
            data[name] = catalog_files.read(f"{name}.json", data_dir)
        except FileNotFoundError:
            errors.append(f"{name}.json is missing")
        except (ValueError, RecursionError) as exc:
            errors.append(f"{name}.json is not valid JSON: {exc}")
    return data, errors


def validate(data, today):
    errors = catalog.check_harnesses(data["harnesses"], today)
    if not isinstance(data["harnesses"], dict):
        return errors
    harness_ids = data["harnesses"].keys()
    matrix = data["matrix"] if isinstance(data["matrix"], dict) else {}
    return [
        *errors,
        *content.check_content(data),
        *catalog.check_commands(data["commands"], harness_ids, matrix.get("categories") or {}),
        *catalog.check_task_shapes(data["task_shapes"], data["commands"], harness_ids),
        *guidance.check_prompting(data["prompting"]),
        *guidance.check_templates(data["templates"], matrix.get("templateCategories") or {}),
        *updates.check_updates(data["updates"], data["commands"], harness_ids, today),
        *tables.check_matrix(data["matrix"], data["commands"], harness_ids),
        *tables.check_nuances(data["nuances"]),
        *tracking.check_tracking(data["tracking"], data["harnesses"]),
        *tracking.check_baseline(data["command-baseline"], harness_ids),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=catalog_files.DATA_DIR)
    args = parser.parse_args()

    # The furthest-ahead time zone, so a reviewer's local date never counts as the future.
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=14))).date()
    data, errors = load_all(args.data_dir)
    if not errors:
        errors = validate(data, today)
    if errors:
        print("Validation failed:")
        for error in errors:
            print(f"  - {error}")
        sys.exit(1)
    print(f"OK: {len(data['harnesses'])} harnesses, {len(data['commands'])} commands")


if __name__ == "__main__":
    main()
