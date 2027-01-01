import unittest

from support import fixture
from upstream import parse_commands


class MarkdownTables(unittest.TestCase):
    def test_claude_table_skips_removed_commands(self):
        names = parse_commands.from_markdown_tables(fixture("claude-commands.md"))
        self.assertIn("/access", names)
        self.assertIn("/advisor", names)
        self.assertIn("/design", names, "/design survives although `/design consent` was removed")
        self.assertNotIn("/design-login", names)
        self.assertNotIn("/vim", names)

    def test_antigravity_table_with_links_and_pipes_in_code(self):
        names = parse_commands.from_markdown_tables(fixture("antigravity-reference.md"))
        self.assertLessEqual({"/btw", "/compact", "/credentials", "/swarm"}, names)
        self.assertFalse([name for name in names if not name.startswith("/")])

    def test_several_names_in_one_cell(self):
        row = "| `/quit` (alias `/exit`), `/login` | Leave |"
        self.assertEqual(parse_commands.from_markdown_tables(row), {"/quit", "/exit", "/login"})

    def test_paths_are_not_commands(self):
        self.assertEqual(parse_commands.from_markdown_tables("| `/etc/codex/config.toml` | Config |"), set())

    def test_escaped_pipe_stays_in_its_cell(self):
        self.assertEqual(parse_commands.split_row(r"| `/voice [on\|off]` | Talk |"), [r"`/voice [on\|off]`", "Talk"])


class Source(unittest.TestCase):
    def test_codex_enum(self):
        names = parse_commands.from_codex_enum(fixture("codex-slash_command.rs"))
        self.assertLessEqual(
            {"/model", "/debug-config", "/approve", "/setup-default-sandbox", "/subagents", "/rc", "/remote"}, names
        )
        self.assertFalse(names & {"/auto-review", "/debug-m-drop", "/test-approval", "/rollout"})

    def test_codex_names_with_markup_are_rejected(self):
        for name in ("a` @someone", "a\x1b[2K", "a b"):
            source = f'pub enum SlashCommand {{\n    #[strum(to_string = "{name}")]\n    Model,\n}}'
            with self.assertRaises(ValueError):
                parse_commands.from_codex_enum(source)

    def test_gemini_loader(self):
        names = parse_commands.from_gemini_loader(fixture("gemini-loader.ts"), {"gemma-status": "gemma"})
        self.assertLessEqual({"/about", "/gemma", "/setup-github", "/chat", "/mcp"}, names)
        self.assertFalse(names & {"/oncall", "/profile", "/debug", "/gemma-status"})

    def test_unrecognised_source_yields_nothing(self):
        self.assertEqual(parse_commands.from_codex_enum("<html>"), set())
        self.assertEqual(parse_commands.from_gemini_loader("<html>", {}), set())


if __name__ == "__main__":
    unittest.main()
