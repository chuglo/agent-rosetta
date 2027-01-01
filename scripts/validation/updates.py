"""updates.json, the What Changed feed."""

from .catalog import date_errors
from .shapes import is_text, missing_text, records, unique

SIGNALS = {"habit-shift", "default-change", "deprecation", "watch-out"}
TEXT = ("id", "signalLabel", "title", "oldHabit", "newHabit", "evidence", "sourceLabel", "sourceUrl")


def check_updates(updates, commands, harness_ids, today):
    known = {(c.get("harness"), c.get("cmd")) for _, c in records(commands, "")[0]}
    entries, errors = records(updates, "updates.json")
    for i, update in entries:
        where = f"updates.json[{i}] ({update.get('id')})"
        errors += missing_text(update, TEXT, where)
        errors += date_errors(update.get("date"), f"{where}.date", today)
        harness = update.get("harness")
        if harness not in harness_ids:
            errors.append(f"{where}: unknown harness '{harness}'")
        if update.get("signal") not in SIGNALS:
            errors.append(f"{where}: unknown signal '{update.get('signal')}'")
        if is_text(update.get("sourceUrl")) and not update["sourceUrl"].startswith("https://"):
            errors.append(f"{where}: sourceUrl must start with https://")
        if "jumpCmd" in update and (harness, update["jumpCmd"]) not in known:
            errors.append(f"{where}: jumpCmd '{update['jumpCmd']}' has no {harness} entry in commands.json")
    return errors + unique([str(u.get("id")) for _, u in entries], "updates.json")
