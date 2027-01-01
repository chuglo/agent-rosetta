"""Pure comparison of an upstream observation with what was last reviewed.

An observation is what `observe.observe_harness` returns:
    {"products": {name: release or None}, "productErrors": {name: str},
     "commands": set of names, "commandsError": str or None}
"""

import hashlib
import json

from .versions import is_newer


def compare_harness(tracking, baseline, observation):
    """Build the harness entry for data/upstream.json."""
    products = []
    for product in tracking["products"]:
        name, reviewed = product["product"], product["reviewedVersion"]
        latest = observation["products"].get(name)
        error = observation["productErrors"].get(name)
        withdrawn = bool(latest) and is_newer(reviewed, latest["version"])
        if withdrawn:
            error = (
                f"{product['label']} {latest['version']} is older than the reviewed {reviewed}. If the vendor "
                "withdrew a release, set reviewedVersion back in data/tracking.json and review again."
            )
        products.append({
            "product": name,
            "label": product["label"],
            "latestVersion": latest["version"] if latest else None,
            "publishedAt": latest["publishedAt"] if latest else None,
            "url": latest["url"] if latest else product["url"],
            "reviewedVersion": reviewed,
            "behind": is_newer(latest["version"], reviewed) if latest and not withdrawn else None,
            "error": error,
        })
    known, found = set(baseline), observation["commands"]
    error = observation["commandsError"]
    return {
        "products": products,
        "newCommands": sorted(found - known),
        # With a source missing, absence says nothing about removal.
        "removedCommands": [] if error else sorted(known - found),
        "commandsUrl": tracking["commandsUrl"],
        "commandsError": error,
    }


def has_drift(entry):
    return bool(entry["newCommands"] or entry["removedCommands"] or any(p["behind"] for p in entry["products"]))


def errors(entry):
    found = [p["error"] for p in entry["products"] if p["error"]]
    if entry["commandsError"]:
        found.append(entry["commandsError"])
    return found


def fingerprint(entry):
    """Changes only when the drift itself does, so an unchanged issue is left alone."""
    facts = {
        "versions": {p["product"]: [p["reviewedVersion"], p["latestVersion"]] for p in entry["products"] if p["behind"]},
        "new": entry["newCommands"],
        "removed": entry["removedCommands"],
        # An issue opened during a partial failure says so, and needs a refresh afterwards.
        "incomplete": bool(errors(entry)),
    }
    return hashlib.sha256(json.dumps(facts, sort_keys=True).encode()).hexdigest()[:16]
