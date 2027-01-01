"""Type checks shared by the file-specific validators."""


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


def missing_text(record, fields, where):
    return [f"{where}: '{field}' must be a non-empty string" for field in fields if not is_text(record.get(field))]


def text_list(value, where, allow_empty=False):
    if not isinstance(value, list) or not all(is_text(item) for item in value):
        return [f"{where} must be a list of non-empty strings"]
    if not value and not allow_empty:
        return [f"{where} must not be empty"]
    return []


def records(value, where, allow_empty=False):
    """Split a list into (index, dict) pairs and errors for anything else."""
    if not isinstance(value, list):
        return [], [f"{where} must be a list"]
    errors = [f"{where}[{i}] must be an object" for i, item in enumerate(value) if not isinstance(item, dict)]
    if not value and not allow_empty:
        errors.append(f"{where} must not be empty")
    return [(i, item) for i, item in enumerate(value) if isinstance(item, dict)], errors


def unique(values, where):
    seen, errors = set(), []
    for value in values:
        if value in seen:
            errors.append(f"{where}: duplicate '{value}'")
        seen.add(value)
    return errors
