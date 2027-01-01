import copy
import unittest
import xml.etree.ElementTree as ET

import support  # noqa: F401 (puts scripts/ on the path)
import generate_rss

SITE = "https://example.com/rosetta"


def update(entry_id, date, **changes):
    return {
        "id": entry_id, "date": date, "harness": "claude", "signal": "habit-shift", "signalLabel": "Habit Shift",
        "title": "Use A & B <now>", "oldHabit": "\"Old\"", "newHabit": "New", "evidence": "Changelog",
        "sourceLabel": "Docs", "sourceUrl": "https://example.com/?a=1&b=2", **changes,
    }


class Feed(unittest.TestCase):
    def setUp(self):
        self.updates = [update("old", "2026-01-05"), update("b", "2026-12-01"), update("a", "2026-12-01")]
        self.xml = generate_rss.render(self.updates, SITE)
        self.channel = ET.fromstring(self.xml).find("channel")

    def test_newest_first_with_stable_ties(self):
        guids = [guid.text for guid in self.channel.iterfind("item/guid")]
        self.assertEqual(guids, ["agent-rosetta:a", "agent-rosetta:b", "agent-rosetta:old"])

    def test_special_characters_survive(self):
        item = self.channel.find("item")
        self.assertEqual(item.findtext("title"), "[Habit Shift] Use A & B <now>")
        self.assertIn("https://example.com/?a=1&b=2", item.findtext("description"))
        self.assertEqual(item.findtext("link"), f"{SITE}/#tab=changes&change=a")
        self.assertIn("#tab=changes&amp;change=a", self.xml)

    def test_unchanged_updates_give_an_identical_feed(self):
        shuffled = list(reversed(copy.deepcopy(self.updates)))
        self.assertEqual(self.xml, generate_rss.render(shuffled, SITE + "/"))
        self.assertEqual(self.channel.findtext("lastBuildDate"), "Tue, 01 Dec 2026 00:00:00 +0000")

    def test_guid_does_not_depend_on_the_site(self):
        moved = ET.fromstring(generate_rss.render(self.updates, "https://other.example"))
        self.assertEqual(moved.findtext("channel/item/guid"), "agent-rosetta:a")

    def test_links_to_itself(self):
        self.assertEqual(self.channel.find(f"{{{generate_rss.ATOM}}}link").get("href"), f"{SITE}/feed.xml")


if __name__ == "__main__":
    unittest.main()
