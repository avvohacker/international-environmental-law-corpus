#!/usr/bin/env python3
"""Acquisition: verify the registered originals, and fetch them again on demand.

`--check` is offline and belongs in every run: it compares each stored original
with the SHA-256 and the byte count registered for it in `catalog/acquisitions.json`.

`--fetch` is the network step. It downloads each registered address into a
temporary file, hashes it, and only then decides: a match replaces the stored
copy, a mismatch is reported and the stored copy is left untouched. A register
that silently accepted a changed document would defeat the point of registering
the hash.

    python3 tools/acquire.py --check
    python3 tools/acquire.py --fetch --only unep-chw-convtext-2025-en
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import corpuslib as lib  # noqa: E402

USER_AGENT = "international-environmental-law-corpus/1.0 (acquisition; contact avvohacker@gmail.com)"


def check(root: Path) -> int:
    entries = lib.load_acquisitions(root)
    problems = []
    checked = 0
    for entry in entries:
        if not entry["stored"]:
            if entry["local_path"]:
                problems.append(f"{entry['id']}: not stored but names a path")
            print(f"skip  {entry['id']} (not stored: {entry['note'][:70]}…)")
            continue
        path = root / entry["local_path"]
        if not path.exists():
            problems.append(f"{entry['id']}: missing {entry['local_path']}")
            continue
        digest = lib.sha256_file(path)
        size = path.stat().st_size
        if digest != entry["sha256"]:
            problems.append(f"{entry['id']}: SHA-256 {digest} does not match the register")
        elif size != entry["bytes"]:
            problems.append(f"{entry['id']}: {size} bytes, register says {entry['bytes']}")
        else:
            checked += 1
            print(f"ok    {entry['id']}  {digest[:16]}…  {size} bytes")
    for problem in problems:
        print("FAIL  " + problem)
    print(f"{checked} stored originals verified, {len(problems)} problem(s)")
    return 1 if problems else 0


def fetch(root: Path, only: str | None) -> int:
    entries = lib.load_acquisitions(root)
    problems = []
    for entry in entries:
        if only and entry["id"] != only:
            continue
        if not entry["stored"]:
            print(f"skip  {entry['id']} (not stored)")
            continue
        destination = root / entry["local_path"]
        request = urllib.request.Request(entry["url"], headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=60) as response:
            with tempfile.NamedTemporaryFile(delete=False) as handle:
                shutil.copyfileobj(response, handle)
                temporary = Path(handle.name)
        digest = lib.sha256_file(temporary)
        size = temporary.stat().st_size
        if digest != entry["sha256"] or size != entry["bytes"]:
            temporary.unlink(missing_ok=True)
            problems.append(f"{entry['id']}: fetched bytes differ from the register "
                            f"({digest[:16]}…, {size} bytes); stored copy left untouched")
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(temporary), destination)
        print(f"ok    {entry['id']}  {digest[:16]}…  {size} bytes")
    for problem in problems:
        print("FAIL  " + problem)
    return 1 if problems else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="verify stored originals against the register")
    parser.add_argument("--fetch", action="store_true", help="download and verify the registered originals")
    parser.add_argument("--only", default=None, help="restrict --fetch to one acquisition id")
    parser.add_argument("--root", default=None)
    args = parser.parse_args(argv)
    root = lib.corpus_root(args.root)
    if args.fetch:
        return fetch(root, args.only)
    return check(root)


if __name__ == "__main__":
    raise SystemExit(main())
