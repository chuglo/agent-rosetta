"""Parsers run on text nobody here controls, so their time must not grow with its square."""

import time
import unittest

import support  # noqa: F401 (puts scripts/ on the path)
from upstream import parse_commands, parse_releases

SIZE = 60_000


class LinearTime(unittest.TestCase):
    def test_parsers(self):
        enum = "pub enum SlashCommand {\n"
        imported = "import {{ {} }} from '../ui/commands/xCommand.js'"
        cases = {
            "html tags": lambda: parse_releases._html_to_text("<" * SIZE),
            "changelog heading": lambda: parse_releases.sections_from_changelog("## 1" + ".1" * SIZE),
            "enum body": lambda: parse_commands.from_codex_enum(enum + "\n" * SIZE + "\n}"),
            "enum never closed": lambda: parse_commands.from_codex_enum("pub enum SlashCommand {" * SIZE),
            "match arms": lambda: parse_commands.from_codex_enum(enum + "\n}" + "\nSlashCommand::A" * SIZE),
            "long identifier": lambda: parse_commands.from_gemini_loader(imported.format("a" * SIZE), {}),
            "imports never closed": lambda: parse_commands.from_gemini_loader("import {" * SIZE, {}),
        }
        for name, parse in cases.items():
            with self.subTest(name):
                started = time.perf_counter()
                parse()
                self.assertLess(time.perf_counter() - started, 1)


if __name__ == "__main__":
    unittest.main()
