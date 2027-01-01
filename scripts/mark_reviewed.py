#!/usr/bin/env python3
"""Record that a person has reviewed one harness against upstream as it is right now.

Run this after updating the catalog, never from automation. It sets reviewedVersion in
data/tracking.json, the harness's list in data/command-baseline.json, and lastVerified in
data/harnesses.json.
"""

import argparse
import datetime
import sys

import catalog_files
from upstream import drift, observe


def show(entry):
    for product in entry["products"]:
        print(f"  {product['label']}: {product['reviewedVersion']} -> {product['latestVersion']}")
    print(f"  New commands: {', '.join(entry['newCommands']) or 'none'}")
    print(f"  No longer listed: {', '.join(entry['removedCommands']) or 'none'}")


def main():
    tracking = catalog_files.read("tracking.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("harness", choices=sorted(tracking))
    parser.add_argument("--yes", action="store_true", help="skip the confirmation prompt")
    args = parser.parse_args()

    baseline = catalog_files.read("command-baseline.json")
    harnesses = catalog_files.read("harnesses.json")
    observation = observe.observe_harness(tracking[args.harness])
    entry = drift.compare_harness(tracking[args.harness], baseline[args.harness], observation)
    failures = drift.errors(entry)
    if failures:
        sys.exit("Not recorded, because upstream could not be read in full:\n  " + "\n  ".join(failures))

    print(f"Upstream now, for {harnesses[args.harness]['name']}:")
    show(entry)
    if not args.yes and input("Have you reviewed the catalog against all of this? [y/N] ").strip().lower() != "y":
        sys.exit("Nothing changed.")

    for product, compared in zip(tracking[args.harness]["products"], entry["products"]):
        product["reviewedVersion"] = compared["latestVersion"]
    baseline[args.harness] = sorted(observation["commands"])
    harnesses[args.harness]["lastVerified"] = datetime.date.today().isoformat()
    catalog_files.write(catalog_files.DATA_DIR / "tracking.json", tracking)
    catalog_files.write(catalog_files.DATA_DIR / "command-baseline.json", baseline)
    catalog_files.write(catalog_files.DATA_DIR / "harnesses.json", harnesses)
    print("Recorded. If the version changed, update the `version` text in data/harnesses.json too.")


if __name__ == "__main__":
    main()
