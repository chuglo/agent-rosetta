"""Resolves the source entries in data/tracking.json to releases and command names."""

from . import fetch, parse_commands, parse_releases
from .versions import is_newer

GITHUB_PAGES_OF_RELEASES = 3
# The longest real list has about 130.
MAX_COMMANDS = 500


class SourceError(Exception):
    pass


def _github_releases_since(product):
    collected = []
    for page in range(1, GITHUB_PAGES_OF_RELEASES + 1):
        batch = fetch.fetch_json(f"{fetch.GITHUB_API}/repos/{product['repo']}/releases?per_page=30&page={page}")
        stable = parse_releases.stable_from_github(batch, product["repo"], product["tagPrefix"])
        collected.extend(stable)
        if not batch or any(not is_newer(r["version"], product["reviewedVersion"]) for r in stable):
            break
    return collected


def latest_release(product):
    releases = _RELEASES[product["source"]](product)
    if not releases:
        raise SourceError(f"{product['url']}: no {product['label']} release found")
    return releases[0]


def releases_since_review(product):
    """Releases newer than the reviewed version, with the fullest notes available."""
    fetcher = _github_releases_since if product["source"] == "github-release" else _RELEASES[product["source"]]
    newer = [r for r in fetcher(product) if is_newer(r["version"], product["reviewedVersion"])]
    if "changelogUrl" in product:
        sections = parse_releases.sections_from_changelog(fetch.fetch_text(product["changelogUrl"]))
        newer = [{**r, "notes": sections.get(r["version"]) or r["notes"]} for r in newer]
    return newer


def _github_latest(product):
    release = fetch.fetch_json(f"{fetch.GITHUB_API}/repos/{product['repo']}/releases/latest")
    return [parse_releases.from_github(release, product["repo"], product["tagPrefix"])]


def _antigravity(product):
    return parse_releases.from_antigravity(
        fetch.fetch_json(product["feedUrl"]), product["product"], "https://antigravity.google"
    )


def _rss(product):
    return parse_releases.from_rss(fetch.fetch_text(product["feedUrl"]), product["titlePattern"], product["url"])


_RELEASES = {"github-release": _github_latest, "antigravity-releases": _antigravity, "rss": _rss}


def command_names(source, latest_versions):
    """Command names from one source. `{version}` in its URL means that product's latest release."""
    url = source["url"]
    if "versionOf" in source:
        version = latest_versions.get(source["versionOf"])
        if version is None:
            raise SourceError(f"{url}: latest {source['versionOf']} version unknown")
        url = url.replace("{version}", version)
    text = fetch.fetch_text(url)
    names = _COMMANDS[source["type"]](text, source)
    if len(names) < source["minimum"]:
        raise SourceError(f"{url}: parsed {len(names)} commands, expected at least {source['minimum']}")
    if len(names) > MAX_COMMANDS:
        raise SourceError(f"{url}: parsed {len(names)} commands, expected at most {MAX_COMMANDS}")
    return names


_COMMANDS = {
    "markdown-table": lambda text, source: parse_commands.from_markdown_tables(text),
    "codex-enum": lambda text, source: parse_commands.from_codex_enum(text),
    "gemini-loader": lambda text, source: parse_commands.from_gemini_loader(text, source.get("renames", {})),
}

RELEASE_SOURCES = frozenset(_RELEASES)
COMMAND_SOURCES = frozenset(_COMMANDS)
