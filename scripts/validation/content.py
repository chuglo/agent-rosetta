"""What text, links and copyable commands in data/ may contain.

Visitors paste these commands into terminals and agents, and a reviewer cannot see an
invisible character or easily spot a look-alike address, so both are checked here.
"""

import re

from .allowed import HOW_TO_ALLOW, SYMBOLS, UPDATE_COMMANDS
from .links import link_problem, prose_problems
from .shapes import is_text, records

_PLACEHOLDER = r"<[\w#./-]+(?:[ |][\w#./-]+)*>"
_VALUE = rf"(?:[\w.=/:-]+(?:\[\w+\]|{_PLACEHOLDER})?|{_PLACEHOLDER})"
_VALUES = rf"{_VALUE}(?:\|{_VALUE})*"
_OPTION = rf"\[{_VALUES}(?: {_VALUES})*\]"
_CHOICE = r"[\w-]+(?:\|[\w-]+)+"
# Only placeholders may follow a choice. In a shell, `/x a|rm -rf build` would run rm.
_SLASH_COMMAND = re.compile(
    rf"/[a-z][a-z0-9:_-]*(?: (?:{_VALUE}|{_OPTION}))*(?: {_CHOICE}(?: (?:{_PLACEHOLDER}|{_OPTION}))*)?", re.ASCII
)
_COMMAND_RULES = (
    "Use /name, then words, flags or paths (letters, digits and . = / : _ -), <placeholders>, [options], "
    "or one choice such as save|resume, separated by single spaces"
)
_LINK_FIELD = re.compile(r"\.(?:\w*U|u)rl")
_MULTILINE = re.compile(r"templates\.json\[\d+\]\.body")


def _strings(value, where):
    if isinstance(value, dict):
        for key, item in value.items():
            yield f"{where} key", key
            yield from _strings(item, f"{where}.{key}")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from _strings(item, f"{where}[{i}]")
    elif isinstance(value, str):
        yield where, value


def _character_errors(text, where):
    multiline = _MULTILINE.fullmatch(where)
    bad = {c for c in text if not (" " <= c <= "~" or c in SYMBOLS or (c == "\n" and multiline))}
    return [f"{where}: character U+{ord(c):04X} is not allowed" for c in sorted(bad)]


def _link_errors(text, where):
    if _LINK_FIELD.fullmatch(where[where.rfind("."):]):
        # tracking.json fills in a version that is digits and dots.
        if where.startswith("tracking.json") and ".commandSources[" in where:
            text = text.replace("{version}", "1.0")
        problem = link_problem(text)
        return [f"{where}: {ascii(text)} {problem}"] if problem else []
    return [f"{where}: {ascii(address)} {problem}" for address, problem in prose_problems(text)]


def _slash_command_errors(commands):
    return [
        f"commands.json[{i}].cmd: {ascii(command['cmd'])} is not an accepted command. {_COMMAND_RULES}"
        for i, command in records(commands, "")[0]
        if is_text(command.get("cmd")) and not _SLASH_COMMAND.fullmatch(command["cmd"])
    ]


def _update_command_errors(harnesses):
    errors = []
    for harness_id, harness in harnesses.items() if isinstance(harnesses, dict) else ():
        listed = harness.get("updateCmds") if isinstance(harness, dict) else None
        for command in listed if isinstance(listed, list) else ():
            if is_text(command) and command not in UPDATE_COMMANDS.get(harness_id, ()):
                errors.append(f"harnesses.json[{harness_id}].updateCmds: {ascii(command)} is not listed. {HOW_TO_ALLOW}")
    return errors


def check_content(data):
    errors = _slash_command_errors(data["commands"]) + _update_command_errors(data["harnesses"])
    for name, value in data.items():
        for where, text in _strings(value, f"{name}.json"):
            errors += _character_errors(text, where) + _link_errors(text, where)
    return errors
