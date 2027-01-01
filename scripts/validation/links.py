"""Which addresses data/ may contain.

Python and browsers disagree about unusual addresses, so instead of interpreting one, this
accepts a single plain form and rejects everything else.
"""

import re

from .allowed import GITHUB_OWNERS, HOW_TO_ALLOW, LINK_HOSTS, LINK_PAGES

GITHUB_HOSTS = {"github.com", "raw.githubusercontent.com"}

_PLAIN = re.compile(r"https://([a-z0-9.-]+)((?:/[\w.~=+-]*)*)(?:#[\w./=-]+)?", re.ASCII)

# Pull requests, issues, wikis and bare commits under a vendor's repository can hold anyone's
# text or code. These forms cannot.
_TAG = r"(?:rust-)?v\d+(?:\.\d+)+"
_GITHUB_PATHS = {
    "github.com": re.compile(rf"/([\w.-]+)/[\w.-]+(?:/(?:releases(?:/latest|/tag/{_TAG})?|(?:blob|tree)/main/.+)?)?", re.ASCII),
    "raw.githubusercontent.com": re.compile(rf"/([\w.-]+)/[\w.-]+/(?:main|{_TAG})/.+", re.ASCII),
}

_IN_PROSE = re.compile(r"[a-z][\w.+-]*:(?://|\\\\)\S*|https?:\S+|(?:javascript|vbscript):\S+|data:\w+/\S+", re.ASCII | re.IGNORECASE)
_WITHOUT_SCHEME = re.compile(r"(?<![\w.@~-])(?<![\w.~*]/)((?:[a-z0-9-]+\.)+([a-z]{2,}))(/\S*)?", re.ASCII | re.IGNORECASE)
_FILE_ENDINGS = {"js", "json", "md", "mdc", "toml", "ts", "txt", "yaml", "yml"}
_CLOSING_PUNCTUATION = ".,;:!?\"'`)]>*"


def link_problem(url):
    """Why `url` may not be linked, or None."""
    if url in LINK_PAGES:
        return None
    plain = _PLAIN.fullmatch(url)
    if not plain:
        return "is not a plain https address (no login, port, query string, percent-encoding or quotes)"
    host, path = plain.groups()
    if host not in LINK_HOSTS:
        return f"is not on an allowed host. {HOW_TO_ALLOW}"
    segments = path.split("/")[1:]
    if {".", ".."} & set(segments) or "" in segments[:-1]:
        return "has empty or dot segments in its path"
    if host in GITHUB_HOSTS:
        match = _GITHUB_PATHS[host].fullmatch(path)
        if not match:
            return "must be a GitHub repository, its releases, or a file on main or at a release tag"
        if match.group(1) not in GITHUB_OWNERS:
            return f"belongs to a GitHub owner that is not allowed. {HOW_TO_ALLOW}"
    return None


def prose_problems(text):
    """(address, problem) for each address in running text."""
    found = [match.group() for match in _IN_PROSE.finditer(text)]
    for match in _WITHOUT_SCHEME.finditer(text):
        host, ending, path = match.groups()
        if host.lower().startswith("www.") or (path and ending.lower() not in _FILE_ENDINGS):
            found.append(f"https://{host}{path or ''}")
    addresses = [address.rstrip(_CLOSING_PUNCTUATION) for address in found]
    return [(address, problem) for address in addresses if (problem := link_problem(address))]
