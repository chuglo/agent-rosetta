#!/usr/bin/env python3
"""Copy the files the site needs, and nothing else, into a folder ready to deploy."""

import argparse
import shutil
from pathlib import Path

import catalog_files

ROOT = Path(__file__).resolve().parent.parent
PAGE_FILES = ("index.html", "favicon.svg", ".nojekyll", "styles.css")


def assemble(out, upstream):
    """`upstream` is the result of this run's check. The site works without it."""
    out, upstream = Path(out), Path(upstream)
    (out / "data").mkdir(parents=True)
    for name in PAGE_FILES:
        shutil.copyfile(ROOT / name, out / name)
    shutil.copytree(ROOT / "js", out / "js")
    for name in catalog_files.FILES:
        shutil.copyfile(catalog_files.DATA_DIR / f"{name}.json", out / "data" / f"{name}.json")
    if upstream.exists():
        shutil.copyfile(upstream, out / "data" / "upstream.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--upstream", required=True, help="the file check_upstream.py wrote")
    args = parser.parse_args()
    assemble(args.out, args.upstream)
