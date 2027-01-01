"""Version strings: normalising and ordering."""

import re

_VERSION = re.compile(r"\d{1,9}(?:\.\d{1,9}){1,5}", re.ASCII)


def normalise(text, tag_prefix=""):
    """Return the bare dotted version, or raise ValueError if `text` is anything else."""
    bare = text.strip().removeprefix(tag_prefix)
    if not _VERSION.fullmatch(bare):
        raise ValueError(f"unrecognised version {text!r}")
    return bare


def sort_key(version):
    return tuple(int(part) for part in version.split("."))


def is_newer(candidate, reference):
    return sort_key(candidate) > sort_key(reference)
