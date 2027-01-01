"""Turns upstream release data into release dicts, newest first.

A release is {"version", "publishedAt", "url", "notes"}. `publishedAt` is YYYY-MM-DD or "".
"""

import html
import re
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

from .versions import normalise, sort_key


_DATE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)
_URL = re.compile(r"https://[\w./#?=&%-]+", re.ASCII)


def _date(text):
    return text if _DATE.fullmatch(text) else ""


def _url(text, prefix):
    """These end up as Markdown links, so anything unusual is replaced by the page it belongs under."""
    return text if text.startswith(prefix) and _URL.fullmatch(text) else prefix


def _newest_first(releases):
    return sorted(releases, key=lambda release: sort_key(release["version"]), reverse=True)


def from_github(release, repo, tag_prefix):
    tag = release.get("tag_name") or ""
    return {
        "version": normalise(tag, tag_prefix),
        "publishedAt": _date((release.get("published_at") or "")[:10]),
        "url": f"https://github.com/{repo}/releases/tag/{tag.strip()}",
        "notes": release.get("body") or "",
    }


def stable_from_github(releases, repo, tag_prefix):
    stable = [r for r in releases if not r.get("prerelease") and not r.get("draft")]
    parsed = []
    for release in stable:
        try:
            parsed.append(from_github(release, repo, tag_prefix))
        except ValueError:
            continue  # Repos also tag SDKs and other packages.
    return _newest_first(parsed)


def from_antigravity(data, product, site):
    entries = [entry for entry in data.get("releases", []) if entry.get("product") == product]
    latest = data.get("latest", {}).get(product)
    if latest and latest.get("version") not in {entry["version"] for entry in entries}:
        entries.append(latest)
    return _newest_first([
        {
            "version": normalise(entry["version"]),
            "publishedAt": _date(entry.get("date", "")),
            "url": _url(site + entry.get("url", ""), f"{site}/"),
            "notes": entry.get("description", ""),
        }
        for entry in entries
    ])


def _html_to_text(markup):
    text = re.sub(r"<li[^<>]*>", "\n- ", markup)
    text = re.sub(r"</(?:p|ul|ol|h\d)>|<br\s*/?>", "\n", text)
    text = html.unescape(re.sub(r"<[^<>]+>", "", text))
    return re.sub(r"\n{2,}", "\n", text).strip()


def from_rss(xml_text, title_pattern, link_prefix):
    """Items whose title matches `title_pattern`, which must capture the version."""
    releases = []
    for item in ET.fromstring(xml_text).iterfind(".//item"):
        match = re.search(title_pattern, (item.findtext("title") or "").strip())
        if not match:
            continue
        link = (item.findtext("link") or "").strip()
        published = item.findtext("pubDate")
        releases.append({
            "version": normalise(match.group(1)),
            "publishedAt": parsedate_to_datetime(published).date().isoformat() if published else "",
            "url": _url(link, link_prefix),
            "notes": _html_to_text(item.findtext("description") or ""),
        })
    return _newest_first(releases)


def sections_from_changelog(text):
    """Map version to notes for a Markdown changelog with `## 1.2.3` headings."""
    parts = re.split(r"^## \[?v?(\d+(?:\.\d+)+)\]?[^\n]*\n?", text, flags=re.MULTILINE)
    return {version: notes.strip() for version, notes in zip(parts[1::2], parts[2::2])}
