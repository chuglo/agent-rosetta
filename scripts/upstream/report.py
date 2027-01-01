"""Renders the GitHub issue for one harness.

Release notes are written by other people. They only ever appear inside a code fence longer
than any run of backticks they contain, where GitHub does not act on mentions, references or
markup.
"""

import re

# GitHub rejects issue bodies over 65,536 characters.
MAX_BODY = 60_000
MAX_COMMAND_LINES = 12_000
MAX_LISTED_COMMANDS = 200
_COMMAND_MENTION = re.compile(r"(?<![\w/.~:-])/[a-z][a-z0-9-]+(?![\w/.])")
_LONG_BACKTICKS = re.compile(r"`{20,}")
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def marker(harness_id):
    return f"<!-- agent-rosetta:upstream-drift:{harness_id} -->"


def fingerprint_line(fingerprint):
    return f"<!-- fingerprint:{fingerprint} -->"


def fenced(text, limit):
    # The fence has to be longer than any run inside it, so an endless run would fill the issue.
    text = _LONG_BACKTICKS.sub("`" * 20, _CONTROL.sub("", text))
    if len(text) > limit:
        text = text[:limit].rsplit("\n", 1)[0] + "\n[truncated]"
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}text\n{text}\n{fence}"


def _version_lines(entry):
    lines = ["| Product | Reviewed | Latest | Released |", "| --- | --- | --- | --- |"]
    for product in entry["products"]:
        latest = "check failed" if product["error"] else f"[{product['latestVersion']}]({product['url']})"
        lines.append(
            f"| {product['label']} | {product['reviewedVersion']} | {latest} | {product['publishedAt'] or 'unknown'} |"
        )
    return lines


def _command_lines(entry):
    lines = []
    for title, key in (("New commands", "newCommands"), ("No longer listed", "removedCommands")):
        if entry[key]:
            listed = ", ".join(f"`{c}`" for c in entry[key][:MAX_LISTED_COMMANDS])
            more = len(entry[key]) - MAX_LISTED_COMMANDS
            lines += ["", f"**{title}** ([source]({entry['commandsUrl']})): {listed}" + (f" and {more} more" if more > 0 else "")]
    return lines


def _error_lines(entry):
    found = [product["error"] for product in entry["products"]] + [entry["commandsError"]]
    shown = "\n".join(error for error in found if error)
    return ["", "**Some checks failed, so this may be incomplete:**", "", fenced(shown, 2_000)] if shown else []


def _notes_text(notes):
    return "\n\n".join(f"{r['label']} {r['version']} ({r['publishedAt']})\n{r['notes']}" for r in notes)


def render(harness_id, name, entry, notes, notes_errors, fingerprint):
    """`notes` are releases since review, each with the product's `label` added."""
    lines = [
        marker(harness_id),
        fingerprint_line(fingerprint),
        f"Upstream has moved since {name} was last reviewed.",
        "",
        *_version_lines(entry),
        *_command_lines(entry),
        *_error_lines(entry),
        "",
        "### To review",
        "",
        "1. Check the changes below against the official docs and update the files in `data/`.",
        f"2. Run `python3 scripts/mark_reviewed.py {harness_id}`, which records the versions and commands above as reviewed.",
        "3. If something here replaces a habit, changes a default or alters how a power user works, add an entry to "
        "`data/updates.json` with its primary source. Most releases do not need one.",
        "4. Open a pull request. This issue closes on the next check after it is merged.",
    ]
    lines += [f"\nRelease notes unavailable:\n\n{fenced(error, 500)}" for error in notes_errors]
    if notes:
        text = _notes_text(notes)
        mentions = "\n".join(line.strip() for line in text.splitlines() if _COMMAND_MENTION.search(line))
        if mentions:
            lines += ["", "### Release note lines that mention a command", "", fenced(mentions, MAX_COMMAND_LINES)]
        used = len("\n".join(lines))
        lines += ["", "### Release notes since the last review", "", fenced(text, MAX_BODY - used - 1_000)]
    return "\n".join(lines) + "\n"
