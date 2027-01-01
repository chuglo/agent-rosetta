"""tracking.json and command-baseline.json, and that both cover every harness."""

import re

from upstream.parse_commands import COMMAND_NAME
from upstream.sources import COMMAND_SOURCES, RELEASE_SOURCES
from upstream.versions import normalise

from .allowed import HOW_TO_ALLOW, TRACKED_SOURCES
from .links import GITHUB_HOSTS
from .shapes import is_text, missing_text, records, text_list

REQUIRED_BY_SOURCE = {
    "github-release": ("repo", "tagPrefix"),
    "antigravity-releases": ("feedUrl",),
    "rss": ("feedUrl", "titlePattern"),
}


def _coverage(name, value, harness_ids):
    if not isinstance(value, dict):
        return [f"{name} must be an object"]
    errors = [f"{name}: no entry for harness '{h}'" for h in sorted(harness_ids - value.keys())]
    return errors + [f"{name}: unknown harness '{h}'" for h in sorted(value.keys() - harness_ids)]


def _pin_errors(tracked, harness_id, where):
    """An allowed link is not enough here: one vendor's source must not stand in for another's."""
    pinned = TRACKED_SOURCES.get(harness_id, {"repos": set(), "hosts": set()})
    entries = [tracked, *(e for _, e in records(tracked.get("products"), "")[0] + records(tracked.get("commandSources"), "")[0])]
    errors = []
    for entry in entries:
        if "repo" in entry and entry["repo"] not in pinned["repos"]:
            errors.append(f"{where}: {ascii(entry['repo'])} is not {harness_id}'s repository. {HOW_TO_ALLOW}")
        for field, url in entry.items():
            if not field.lower().endswith("url") or not is_text(url):
                continue
            host, _, path = url.removeprefix("https://").partition("/")
            if host in GITHUB_HOSTS:
                allowed = "/".join(path.split("/")[:2]) in pinned["repos"]
            else:
                allowed = host in pinned["hosts"]
            if not allowed:
                errors.append(f"{where}.{field}: {ascii(url)} is not a source for {harness_id}. {HOW_TO_ALLOW}")
    return errors


def _product_errors(product, displayed_version, where):
    errors = missing_text(product, ("product", "label", "url", "reviewedVersion"), where)
    if product.get("source") not in RELEASE_SOURCES:
        errors.append(f"{where}: unknown source '{product.get('source')}'")
    else:
        errors += missing_text(product, REQUIRED_BY_SOURCE[product["source"]], where)
    if is_text(product.get("titlePattern")):
        try:
            if re.compile(product["titlePattern"]).groups != 1:
                errors.append(f"{where}: titlePattern must have exactly one group, for the version")
        except re.error as exc:
            errors.append(f"{where}: titlePattern is not a valid regular expression ({exc})")
    reviewed = product.get("reviewedVersion")
    if is_text(reviewed):
        try:
            normalise(reviewed)
        except ValueError as exc:
            errors.append(f"{where}.reviewedVersion: {exc}")
        else:
            if not re.search(rf"(?<![\d.]){re.escape(reviewed)}(?![\d.]*\d)", str(displayed_version)):
                errors.append(f"{where}: reviewedVersion {reviewed} is not in harnesses.json version '{displayed_version}'")
    return errors


def _command_source_errors(source, product_names, where):
    errors = missing_text(source, ("url",), where)
    if source.get("type") not in COMMAND_SOURCES:
        errors.append(f"{where}: unknown type '{source.get('type')}'")
    if type(source.get("minimum")) is not int or source["minimum"] < 1:
        errors.append(f"{where}: 'minimum' must be a positive integer")
    if ("{version}" in str(source.get("url"))) != ("versionOf" in source):
        errors.append(f"{where}: '{{version}}' in url and 'versionOf' must be used together")
    elif "versionOf" in source and source["versionOf"] not in product_names:
        errors.append(f"{where}: versionOf names unknown product '{source['versionOf']}'")
    return errors


def check_tracking(tracking, harnesses):
    errors = _coverage("tracking.json", tracking, harnesses.keys())
    for harness_id, tracked in (tracking.items() if isinstance(tracking, dict) else ()):
        where = f"tracking.json[{harness_id}]"
        if harness_id not in harnesses:
            continue
        if not isinstance(tracked, dict):
            errors.append(f"{where} must be an object")
            continue
        errors += missing_text(tracked, ("commandsUrl",), where) + _pin_errors(tracked, harness_id, where)
        displayed = harnesses[harness_id].get("version") if isinstance(harnesses[harness_id], dict) else None
        products, product_errors = records(tracked.get("products"), f"{where}.products")
        errors += product_errors
        for i, product in products:
            errors += _product_errors(product, displayed, f"{where}.products[{i}]")
        sources, source_errors = records(tracked.get("commandSources"), f"{where}.commandSources")
        errors += source_errors
        names = {product.get("product") for _, product in products}
        for i, source in sources:
            errors += _command_source_errors(source, names, f"{where}.commandSources[{i}]")
    return errors


def check_baseline(baseline, harness_ids):
    errors = _coverage("command-baseline.json", baseline, harness_ids)
    for harness_id, names in (baseline.items() if isinstance(baseline, dict) else ()):
        where = f"command-baseline.json[{harness_id}]"
        list_errors = text_list(names, where)
        errors += list_errors
        if not list_errors:
            errors += [f"{where}: {name!r} is not a command name" for name in names if not COMMAND_NAME.fullmatch(name)]
    return errors
