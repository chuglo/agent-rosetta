"""Extracts slash command names from the formats upstream publishes them in."""

import re

_CODE_SPAN = re.compile(r"`([^`]+)`")
COMMAND_NAME = re.compile(r"/[a-z][a-z0-9:_-]{0,49}")
_COMMAND = re.compile(rf"({COMMAND_NAME.pattern})(?=$|[\s\[<])")
_REMOVED = re.compile(r"\W*removed\b", re.IGNORECASE)


def split_row(line):
    """Split a Markdown table row, ignoring pipes that are escaped or inside code spans."""
    cells, current, in_code, escaped = [], "", False, False
    for char in line.strip().removeprefix("|"):
        if char == "|" and not in_code and not escaped:
            cells.append(current.strip())
            current = ""
        else:
            current += char
            if char == "`":
                in_code = not in_code
        escaped = char == "\\" and not escaped
    if current.strip():
        cells.append(current.strip())
    return cells


def from_markdown_tables(text):
    """Commands in the first column of any table, without rows described as removed."""
    names = set()
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = split_row(line)
        if not cells or any(_REMOVED.match(cell) for cell in cells[1:]):
            continue
        for span in _CODE_SPAN.findall(cells[0]):
            match = _COMMAND.match(span)
            if match:
                names.add(match.group(1))
    return names


def _kebab(identifier):
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "-", identifier).lower()


def _slash(name):
    """A name taken from source code, where the table parser's pattern has not been applied."""
    command = f"/{name}"
    if not COMMAND_NAME.fullmatch(command):
        raise ValueError(f"unexpected command name {command[:60]!r}")
    return command


def _hidden_codex_variants(source):
    """Variants on the left of a match arm that marks them as internal or debug-only."""
    hidden = set()
    arms = source.split("=>")
    for before, result in zip(arms, arms[1:]):
        if result.lstrip().startswith(('"DO NOT USE"', "cfg!(debug_assertions)")):
            pattern = re.split(r"[^\w\s:|]", before)[-1]
            hidden.update(re.findall(r"SlashCommand::(\w+)", pattern))
    return hidden


def from_codex_enum(source):
    """Variants of Codex's SlashCommand enum, without debug-only and internal ones."""
    _, found, rest = source.partition("pub enum SlashCommand {")
    body, closed, _ = rest.partition("\n}")
    if not found or not closed:
        return set()
    hidden = _hidden_codex_variants(source)
    names, attributes = set(), ""
    for line in map(str.strip, body.splitlines()):
        variant = re.match(r"([A-Z]\w*),", line)
        if variant and variant.group(1) not in hidden:
            explicit = re.findall(r'(?:to_string|serialize) = "([^"]+)"', attributes)
            names.update(_slash(name) for name in explicit or [_kebab(variant.group(1))])
        attributes = line if line.startswith("#[strum(") else ""
    return names


def from_gemini_loader(source, renames):
    """Commands Gemini CLI's loader imports, without nightly-only and development-only ones.

    Names come from the imported identifiers. `renames` covers identifiers that do not match
    the command they define.
    """
    hidden = set(re.findall(r"(?:isNightlyBuild|isDevelopment) \? \[(\w+)Command\]", source))
    names = set()
    for imported in re.findall(r"import \{([^{}]+)\} from '\.\./ui/commands/\w+Command\.js'", source):
        for identifier in re.findall(r"\b(\w+)Command\b", imported):
            if identifier not in hidden and identifier != "debug":
                name = _kebab(identifier)
                names.add(_slash(renames.get(name, name)))
    return names
