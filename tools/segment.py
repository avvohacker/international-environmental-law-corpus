#!/usr/bin/env python3
"""Generation step: turn a stored reference text into the units of one version.

The units are derived, never authored. `tools/build.py` regenerates them from
the same inputs and refuses a committed `units.jsonl` that differs by one byte,
so an edit to a unit is an edit to the text or to the segmentation rule, and
never a hand-written citation.

Usage:
    python3 tools/segment.py <instrument-id> [--version ID] [--check]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import corpuslib as lib  # noqa: E402


def build_units(root: Path, instrument: dict, version: dict):
    text, page_map = lib.read_version(root, instrument, version)
    units, report = lib.segment(text, page_map, instrument, version)
    return units, report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instrument")
    parser.add_argument("--version", default=None)
    parser.add_argument("--root", default=None)
    parser.add_argument("--check", action="store_true",
                        help="compare the committed units with a fresh segmentation")
    args = parser.parse_args(argv)

    root = lib.corpus_root(args.root)
    instrument = lib.instrument_by_id(root, args.instrument)
    version = lib.version_of(instrument, args.version)
    units, report = build_units(root, instrument, version)
    payload = lib.jsonl_text(units)
    path = lib.units_path(root, instrument, version)

    if args.check:
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if current != payload:
            print(f"segmentation drift: {lib.rel(root, path)}")
            return 1
        print(f"units match: {lib.rel(root, path)} ({len(units)} units)")
        return 0

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload, encoding="utf-8")
    print(f"wrote {lib.rel(root, path)}: {len(units)} units "
          f"({report['articles']} articles, {report['paragraphs']} paragraphs, "
          f"{report['annexes']} annexes, {report['annex_entries']} annex points)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
