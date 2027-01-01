import copy
import datetime
import unittest

import support  # noqa: F401 (puts scripts/ on the path)
import validate_data

TODAY = datetime.date(2026, 12, 31)
SIGNALS = {"habit-shift": "H", "default-change": "D", "deprecation": "P", "watch-out": "W"}


def catalog():
    return {
        "harnesses": {"claude": {
            "id": "claude", "name": "Claude Code", "short": "Claude", "vendor": "Anthropic", "version": "CLI v2.1.9",
            "surfaces": "CLI", "models": "Opus", "rulesFiles": "CLAUDE.md", "chaining": "No",
            "shortcuts": [{"keys": "Esc", "desc": "Stop"}], "traps": ["One"], "updateCmds": ["claude update"],
            "links": [{"label": "Docs", "url": "https://code.claude.com"}], "lastVerified": "2026-12-31",
        }},
        "commands": [{
            "harness": "claude", "cmd": "/plan [open|desc]", "cat": "planning", "gem": False, "surface": "CLI",
            "tier": "All", "desc": "Plans", "tip": "Use it", "keywords": ["design"],
        }],
        "task_shapes": [{
            "id": "a", "label": "A", "icon": "x", "summary": "S",
            "picks": {"claude": {"cmd": "/plan", "note": "N", "commands": ["/plan [open|desc]"]}},
        }],
        "prompting": {
            "verificationDomains": {"r": {"title": "R", "icon": "x", "bullets": ["b"]}}, "hygieneItems": [{"id": "h"}],
        },
        "templates": [{"id": "t", "title": "T", "cat": "planning", "tag": "x", "when": "now", "body": "b"}],
        "updates": [{
            "id": "u", "date": "2026-12-30", "harness": "claude", "signal": "habit-shift", "signalLabel": "Habit Shift",
            "title": "T", "oldHabit": "O", "newHabit": "N", "evidence": "E", "sourceLabel": "S",
            "sourceUrl": "https://code.claude.com", "jumpCmd": "/plan [open|desc]",
        }],
        "matrix": {
            "categories": {"planning": "Planning"}, "signals": SIGNALS, "templateCategories": {"planning": "Planning"},
            "planContext": {"claude": ["/plan"]},
        },
        "nuances": {"orchestration": {"rows": [1]}, "pillars": [1], "modelFamilies": {"rows": [1]}, "metaPrompting": {"a": [1]}},
        "tracking": {"claude": {
            "products": [{
                "product": "cli", "label": "CLI", "source": "github-release", "repo": "anthropics/claude-code", "tagPrefix": "v",
                "url": "https://code.claude.com", "reviewedVersion": "2.1.9",
            }],
            "commandsUrl": "https://code.claude.com",
            "commandSources": [{"type": "markdown-table", "url": "https://code.claude.com/c.md", "minimum": 1}],
        }},
        "command-baseline": {"claude": ["/plan"]},
    }


class Validation(unittest.TestCase):
    def errors_after(self, change):
        data = copy.deepcopy(catalog())
        change(data)
        return "\n".join(validate_data.validate(data, TODAY))

    def test_valid_catalog(self):
        self.assertEqual(validate_data.validate(catalog(), TODAY), [])

    def test_dates(self):
        for bad in ("last tuesday", "2026-13-45", "2099-01-01", None):
            self.assertIn("lastVerified", self.errors_after(lambda d: d["harnesses"]["claude"].update(lastVerified=bad)))

    def test_rejected_changes(self):
        claude = lambda d: d["harnesses"]["claude"]  # noqa: E731
        pick = lambda d: d["task_shapes"][0]["picks"]  # noqa: E731
        product = lambda d: d["tracking"]["claude"]["products"][0]  # noqa: E731
        cases = {
            "does not match its key": lambda d: claude(d).update(id="codex"),
            "'models' must be": lambda d: claude(d).update(models=["Opus"]),
            "traps must be a list": lambda d: claude(d).update(traps="One"),
            "shortcuts must be a list": lambda d: claude(d).pop("shortcuts"),
            "must start with https://": lambda d: claude(d)["links"][0].update(url="http://x"),
            "keywords": lambda d: d["commands"][0].update(keywords=[]),
            "commands.json must not be empty": lambda d: d.update(commands=[]),
            "commands.json must be a list": lambda d: d.update(commands={"a": 1}),
            "duplicate": lambda d: d["commands"].append(d["commands"][0]),
            "unknown category": lambda d: d["commands"][0].update(cat="misc"),
            "unknown harness 'nope'": lambda d: pick(d).update(nope={}),
            "'/nope' has no claude entry": lambda d: pick(d)["claude"].update(commands=["/nope"]),
            "picks must be a non-empty object": lambda d: d["task_shapes"][0].update(picks={}),
            "matrix.json.signals": lambda d: d["matrix"].pop("signals"),
            "matrix.json.signals must label": lambda d: d["matrix"]["signals"].pop("deprecation"),
            "badgeClass": lambda d: claude(d).update(badgeClass="fixed inset-0 z-50"),
            "nuances.json.pillars": lambda d: d["nuances"].update(pillars="x"),
            "planContext.claude: '/nope'": lambda d: d["matrix"]["planContext"].update(claude=["/nope"]),
            "updates.json[0] (u).date": lambda d: d["updates"][0].update(date="2027-06-01"),
            "'evidence' must be": lambda d: d["updates"][0].pop("evidence"),
            "unknown signal": lambda d: d["updates"][0].update(signal="news"),
            "sourceUrl must start with": lambda d: d["updates"][0].update(sourceUrl="http://x"),
            "jumpCmd '/plan'": lambda d: d["updates"][0].update(jumpCmd="/plan"),
            "updates.json: duplicate": lambda d: d["updates"].append(d["updates"][0]),
            "tracking.json: no entry": lambda d: d.update(tracking={}),
            "command-baseline.json: no entry": lambda d: d.update({"command-baseline": {}}),
            "reviewedVersion 2.1 is not in": lambda d: product(d).update(reviewedVersion="2.1"),
            "unknown source": lambda d: product(d).update(source="guess"),
            "exactly one group": lambda d: product(d).update(titlePattern="x"),
            "must be used together": lambda d: d["tracking"]["claude"]["commandSources"][0].update(versionOf="cli"),
        }
        for expected, change in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, self.errors_after(change))

    def test_wrong_top_level_types_do_not_crash(self):
        for name in catalog():
            for wrong in (None, [], {}, "text", 3, [3], {"claude": 3}):
                with self.subTest(name=name, wrong=wrong):
                    self.assertTrue(self.errors_after(lambda d: d.update({name: wrong})))


if __name__ == "__main__":
    unittest.main()
