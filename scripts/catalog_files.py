"""Paths and JSON access for the files in data/."""

import json
import math
import os
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
FILES = (
    "harnesses", "commands", "task_shapes", "prompting", "templates", "updates",
    "matrix", "nuances", "tracking", "command-baseline",
)


def _no_duplicates(pairs):
    """A repeated key would show a reviewer one value and the site another."""
    record = dict(pairs)
    if len(record) != len(pairs):
        keys = [key for key, _ in pairs]
        raise ValueError(f"duplicate key {next(key for key in keys if keys.count(key) > 1)!r}")
    return record


def _finite(text):
    number = float(text)
    if not math.isfinite(number):
        raise ValueError(f"{text} is not a valid JSON number")
    return number


def read(name, data_dir=DATA_DIR):
    text = (Path(data_dir) / name).read_text(encoding="utf-8")
    # Python also accepts NaN and Infinity, which browsers reject.
    return json.loads(text, object_pairs_hook=_no_duplicates, parse_float=_finite, parse_constant=_finite)


def write(path, value):
    """Replace the file in one step, so that a process killed here cannot leave half of it."""
    content = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    partial = Path(f"{path}.tmp")
    partial.write_bytes(content)
    os.replace(partial, path)
