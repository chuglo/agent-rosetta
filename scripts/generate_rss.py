#!/usr/bin/env python3
"""Write feed.xml (RSS 2.0) from data/updates.json.

SITE_URL overrides the address used in links.
"""

import argparse
import datetime
import os
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote

import catalog_files

DEFAULT_SITE_URL = "https://chuglo.github.io/agent-rosetta/"
DEFAULT_OUT = Path(__file__).resolve().parent.parent / "feed.xml"
ATOM = "http://www.w3.org/2005/Atom"


def rfc2822(date):
    moment = datetime.datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
    return format_datetime(moment)


def add_text(parent, tag, text, **attributes):
    ET.SubElement(parent, tag, attributes).text = text


def describe(update):
    return "\n\n".join([
        f"Used to do: {update['oldHabit']}",
        f"Do this instead: {update['newHabit']}",
        f"Evidence: {update['evidence']}",
        f"Source: {update['sourceLabel']}, {update['sourceUrl']}",
    ])


def render(updates, site_url):
    """Depends only on its arguments, so an unchanged feed stays identical between deploys."""
    site = site_url.rstrip("/") + "/"
    newest_first = sorted(sorted(updates, key=lambda u: u["id"]), key=lambda u: u["date"], reverse=True)

    ET.register_namespace("atom", ATOM)
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    add_text(channel, "title", "Agent Rosetta: What Changed")
    add_text(channel, "link", site)
    add_text(channel, "description", "Verified changes to AI coding agents that replace a habit, a default or a command.")
    add_text(channel, "language", "en")
    ET.SubElement(channel, f"{{{ATOM}}}link", href=f"{site}feed.xml", rel="self", type="application/rss+xml")
    if newest_first:
        add_text(channel, "lastBuildDate", rfc2822(newest_first[0]["date"]))
    for update in newest_first:
        item = ET.SubElement(channel, "item")
        add_text(item, "title", f"[{update['signalLabel']}] {update['title']}")
        add_text(item, "link", f"{site}#tab=changes&change={quote(update['id'], safe='')}")
        # Not the link: readers would show every item as new if the site address changed.
        add_text(item, "guid", f"agent-rosetta:{update['id']}", isPermaLink="false")
        add_text(item, "pubDate", rfc2822(update["date"]))
        add_text(item, "description", describe(update))
    ET.indent(rss)
    return ET.tostring(rss, encoding="unicode", xml_declaration=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    updates = catalog_files.read("updates.json")
    feed = render(updates, os.environ.get("SITE_URL") or DEFAULT_SITE_URL)
    args.out.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n{feed}\n', encoding="utf-8")
    print(f"Wrote {args.out} with {len(updates)} items")


if __name__ == "__main__":
    main()
