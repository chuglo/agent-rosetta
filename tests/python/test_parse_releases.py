import json
import unittest

from support import ROOT, fixture
from upstream import parse_releases
from upstream.versions import is_newer, normalise

TRACKING = json.loads((ROOT / "data" / "tracking.json").read_text(encoding="utf-8"))


class Versions(unittest.TestCase):
    def test_order_is_numeric(self):
        self.assertTrue(is_newer("2.1.100", "2.1.99"))
        self.assertFalse(is_newer("3.36", "3.36"))

    def test_only_a_whole_version_is_accepted(self):
        self.assertEqual(normalise("rust-v0.180.0", "rust-v"), "0.180.0")
        for bad in ("", "latest", "1.2.3-alpha.1", "1.2](https://evil.example)"):
            with self.assertRaises(ValueError):
                normalise(bad)


class Feeds(unittest.TestCase):
    def test_grok_products_are_separated_by_title(self):
        patterns = {p["product"]: p["titlePattern"] for p in TRACKING["cursor"]["products"]}
        feed = fixture("grok-changelog.xml")
        prefix = "https://grok.com/product/build/changelog"
        tui = parse_releases.from_rss(feed, patterns["tui"], prefix)
        desktop = parse_releases.from_rss(feed, patterns["desktop"], prefix)
        self.assertEqual([r["version"] for r in tui], ["2.0.31", "2.0.30"])
        self.assertEqual([r["version"] for r in desktop], ["3.36", "3.35"])
        self.assertEqual(tui[0]["publishedAt"], "2026-12-29")
        self.assertNotIn("<li>", tui[0]["notes"])

    def test_link_outside_the_feed_site_is_replaced(self):
        feed = "<rss><channel><item><title>X 1.2</title><link>javascript:alert(1)</link></item></channel></rss>"
        self.assertEqual(parse_releases.from_rss(feed, r"^X (\S+)$", "https://x.example")[0]["url"], "https://x.example")

    def test_markup_in_dates_and_links_is_dropped(self):
        link = "https://x.example/log) @victim [x](https://evil.example"
        feed = f"<rss><item><title>X 1.2</title><link>{link}</link></item></rss>"
        self.assertEqual(parse_releases.from_rss(feed, r"^X (\S+)$", "https://x.example")[0]["url"], "https://x.example")
        hostile = {"product": "cli", "version": "1.2", "date": "2026 |\n\n@someone", "url": "/a) @someone"}
        release = parse_releases.from_antigravity({"releases": [hostile]}, "cli", "https://x.example")[0]
        self.assertEqual((release["publishedAt"], release["url"]), ("", "https://x.example/"))

    def test_antigravity_cli_and_app_are_separate(self):
        data = json.loads(fixture("antigravity-releases.json"))
        cli = parse_releases.from_antigravity(data, "cli", "https://antigravity.google")
        app = parse_releases.from_antigravity(data, "hub", "https://antigravity.google")
        self.assertEqual((cli[0]["version"], app[0]["version"]), ("1.6.7", "2.43.1"))
        self.assertTrue(cli[0]["url"].startswith("https://antigravity.google/docs/changelog/"))

    def test_github_prereleases_and_other_packages_are_skipped(self):
        releases = [
            {"tag_name": "rust-v0.181.0-alpha.2", "prerelease": True},
            {"tag_name": "sdk-v9.0.0"},
            {"tag_name": "rust-v0.180.0", "published_at": "2026-12-23T01:47:07Z"},
        ]
        parsed = parse_releases.stable_from_github(releases, "openai/codex", "rust-v")
        self.assertEqual([r["version"] for r in parsed], ["0.180.0"])

    def test_changelog_sections(self):
        sections = parse_releases.sections_from_changelog(fixture("claude-changelog.md"))
        self.assertIn("2.1.358", sections)
        self.assertTrue(sections["2.1.358"].startswith("-"))


if __name__ == "__main__":
    unittest.main()
