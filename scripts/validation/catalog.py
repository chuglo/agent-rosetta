"""harnesses.json, commands.json and task_shapes.json."""

import datetime
import re

from .shapes import is_text, missing_text, records, text_list, unique

HARNESS_TEXT = ("name", "short", "vendor", "version", "surfaces", "models", "rulesFiles", "chaining")
_COLOURS = re.compile(r"(?:(?:dark:)?(?:bg|text|border)-[a-z]+-\d+(?:/\d+)?(?: |$))+")
COMMAND_TEXT = ("cmd", "surface", "tier", "desc", "tip")


def date_errors(value, where, today):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return [f"{where}: '{value}' is not a YYYY-MM-DD date"]
    try:
        date = datetime.date.fromisoformat(value)
    except ValueError:
        return [f"{where}: '{value}' is not a real date"]
    return [f"{where}: {value} is in the future"] if date > today else []


def _linked_items(items, fields, where):
    entries, errors = records(items, where)
    for i, entry in entries:
        errors += missing_text(entry, fields, f"{where}[{i}]")
    return errors


def check_harnesses(harnesses, today):
    if not isinstance(harnesses, dict) or not harnesses:
        return ["harnesses.json must be a non-empty object"]
    errors = []
    for harness_id, harness in harnesses.items():
        where = f"harnesses.json[{harness_id}]"
        if not isinstance(harness, dict):
            errors.append(f"{where} must be an object")
            continue
        if harness.get("id") != harness_id:
            errors.append(f"{where}: id '{harness.get('id')}' does not match its key")
        errors += missing_text(harness, HARNESS_TEXT, where)
        errors += date_errors(harness.get("lastVerified"), f"{where}.lastVerified", today)
        for field in ("badgeClass", "dotClass"):
            if field in harness and not _COLOURS.fullmatch(str(harness[field])):
                errors.append(f"{where}.{field} may only hold background, text and border colours")
        errors += _linked_items(harness.get("shortcuts"), ("keys", "desc"), f"{where}.shortcuts")
        errors += _linked_items(harness.get("links"), ("label", "url"), f"{where}.links")
        errors += text_list(harness.get("traps"), f"{where}.traps")
        errors += text_list(harness.get("updateCmds"), f"{where}.updateCmds")
        for _, link in records(harness.get("links"), where)[0]:
            if is_text(link.get("url")) and not link["url"].startswith("https://"):
                errors.append(f"{where}.links: {link['url']} must start with https://")
    return errors


def check_commands(commands, harness_ids, categories):
    entries, errors = records(commands, "commands.json")
    keys = []
    for i, command in entries:
        where = f"commands.json[{i}] ({command.get('cmd')})"
        errors += missing_text(command, COMMAND_TEXT, where)
        errors += text_list(command.get("keywords"), f"{where}.keywords")
        if command.get("harness") not in harness_ids:
            errors.append(f"{where}: unknown harness '{command.get('harness')}'")
        if command.get("cat") not in categories:
            errors.append(f"{where}: unknown category '{command.get('cat')}'")
        if not isinstance(command.get("gem"), bool):
            errors.append(f"{where}: 'gem' must be true or false")
        keys.append(f"{command.get('harness')} {command.get('cmd')}")
    return errors + unique(keys, "commands.json")


def _pick_errors(harness_id, pick, known, where):
    if not isinstance(pick, dict):
        return [f"{where} must be an object"]
    errors = missing_text(pick, ("cmd", "note"), where)
    listed = pick.get("commands")
    list_errors = text_list(listed, f"{where}.commands", allow_empty=True)
    if list_errors:
        return errors + list_errors
    return errors + [
        f"{where}.commands: '{cmd}' has no {harness_id} entry in commands.json"
        for cmd in listed
        if (harness_id, cmd) not in known
    ]


def check_task_shapes(task_shapes, commands, harness_ids):
    known = {(c.get("harness"), c.get("cmd")) for _, c in records(commands, "")[0]}
    entries, errors = records(task_shapes, "task_shapes.json")
    for i, shape in entries:
        where = f"task_shapes.json[{i}] ({shape.get('id')})"
        errors += missing_text(shape, ("id", "label", "icon", "summary"), where)
        picks = shape.get("picks")
        if not isinstance(picks, dict) or not picks:
            errors.append(f"{where}.picks must be a non-empty object")
            continue
        for harness_id, pick in picks.items():
            if harness_id not in harness_ids:
                errors.append(f"{where}.picks: unknown harness '{harness_id}'")
                continue
            errors += _pick_errors(harness_id, pick, known, f"{where}.picks.{harness_id}")
    return errors + unique([str(s.get("id")) for _, s in entries], "task_shapes.json")
