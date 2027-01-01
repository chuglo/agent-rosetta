import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def fixture(name):
    return (FIXTURES / name).read_text(encoding="utf-8")


def tracked(reviewed="1.0.0"):
    return {
        "products": [{"product": "cli", "label": "CLI", "url": "https://example.com", "reviewedVersion": reviewed}],
        "commandsUrl": "https://example.com/commands",
        "commandSources": [],
    }


def observation(version="1.0.0", commands=("/a", "/b"), commands_error=None):
    release = {"version": version, "publishedAt": "2026-12-01", "url": "https://example.com/r", "notes": ""}
    return {
        "products": {"cli": release} if version else {},
        "productErrors": {} if version else {"cli": "offline"},
        "commands": set(commands),
        "commandsError": commands_error,
    }
