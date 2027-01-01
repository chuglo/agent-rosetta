"""Collects upstream state for one harness, recording failures instead of raising them."""

from xml.etree.ElementTree import ParseError

from . import sources
from .fetch import FetchError

# Upstream can change shape as well as go offline; both must stay local to one source.
SOURCE_FAILURES = (
    FetchError, sources.SourceError, ParseError, ValueError, KeyError, TypeError, AttributeError,
    OverflowError, RecursionError,
)
MAX_ERROR = 300


def describe(exc):
    if isinstance(exc, (FetchError, sources.SourceError)):
        return str(exc)[:MAX_ERROR]
    return f"unexpected format ({type(exc).__name__}: {exc})"[:MAX_ERROR]


def observe_harness(tracking):
    releases, release_errors = {}, {}
    for product in tracking["products"]:
        try:
            releases[product["product"]] = sources.latest_release(product)
        except SOURCE_FAILURES as exc:
            release_errors[product["product"]] = describe(exc)

    latest_versions = {name: release["version"] for name, release in releases.items()}
    commands, command_errors = set(), []
    for source in tracking["commandSources"]:
        try:
            commands |= sources.command_names(source, latest_versions)
        except SOURCE_FAILURES as exc:
            command_errors.append(describe(exc))
    return {
        "products": releases,
        "productErrors": release_errors,
        "commands": commands,
        "commandsError": "; ".join(command_errors) or None,
    }
