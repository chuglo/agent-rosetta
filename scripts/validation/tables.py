"""matrix.json and nuances.json."""

from .shapes import is_text, records, text_list
from .updates import SIGNALS


def _label_maps(matrix):
    return [
        f"matrix.json.{field} must be a non-empty object of labels"
        for field in ("categories", "templateCategories", "signals")
        if not isinstance(matrix.get(field), dict) or not matrix[field] or not all(map(is_text, matrix[field].values()))
    ]


def check_matrix(matrix, commands, harness_ids):
    if not isinstance(matrix, dict):
        return ["matrix.json must be an object"]
    errors = _label_maps(matrix)
    if not errors and matrix["signals"].keys() != SIGNALS:
        errors.append(f"matrix.json.signals must label exactly: {', '.join(sorted(SIGNALS))}")
    context = matrix.get("planContext")
    if not isinstance(context, dict):
        return errors + ["matrix.json.planContext must be an object"]
    errors += [f"matrix.json.planContext: no entry for harness '{h}'" for h in sorted(harness_ids - context.keys())]
    known = {(c.get("harness"), str(c.get("cmd")).split()[0]) for _, c in records(commands, "")[0] if is_text(c.get("cmd"))}
    for harness_id, listed in context.items():
        where = f"matrix.json.planContext.{harness_id}"
        if harness_id not in harness_ids:
            errors.append(f"{where}: unknown harness")
            continue
        list_errors = text_list(listed, where)
        errors += list_errors or [
            f"{where}: '{cmd}' has no {harness_id} entry in commands.json"
            for cmd in listed
            if (harness_id, cmd) not in known
        ]
    return errors


def check_nuances(nuances):
    if not isinstance(nuances, dict):
        return ["nuances.json must be an object"]
    return [
        f"nuances.json.{section} must be a non-empty object or list"
        for section in ("orchestration", "pillars", "modelFamilies", "metaPrompting")
        if not nuances.get(section) or not isinstance(nuances[section], (dict, list))
    ]
