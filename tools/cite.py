#!/usr/bin/env python3
"""Find a unit and print a citation that a reader can check against the source.

    python3 tools/cite.py basel-convention-1989 --label "Article 25"
    python3 tools/cite.py basel-convention-1989 --label "Annex I, Y10"
    python3 tools/cite.py basel-convention-1989 --query "ninetieth day"
    python3 tools/cite.py basel-convention-1989 --unit-id basel-convention-1989--2025-revised--a25-p1
    python3 tools/cite.py --list

The citation names the instrument, the unit, the version, the language, the
official page and the SHA-256 of the reference text it was read from. Nothing
in it is typed by hand: all of it is read from the generated units and the
committed text.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import corpuslib as lib  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("instrument", nargs="?", help="instrument id")
    parser.add_argument("--label", default="", help="official label, e.g. 'Article 25' or 'Annex I, Y10'")
    parser.add_argument("--unit-id", default="", help="unit identifier")
    parser.add_argument("--query", default="", help="free text to search in units")
    parser.add_argument("--version", default=None, help="version id (default: every version)")
    parser.add_argument("--limit", type=int, default=1, help="how many matches to print (default 1)")
    parser.add_argument("--json", action="store_true", help="print the citation payload as JSON")
    parser.add_argument("--list", action="store_true", help="list the instruments in the corpus")
    parser.add_argument("--root", default=None, help="repository root (default: this checkout)")
    args = parser.parse_args(argv)

    root = lib.corpus_root(args.root)

    if args.list:
        for record in lib.load_instruments(root):
            versions = ", ".join(version["id"] for version in record["versions"]) or "no text"
            print(f"{record['id']:<34} {record['title']['short']:<45} [{versions}]")
        return 0

    if not args.instrument:
        parser.error("an instrument id is required (or --list)")

    instrument = lib.instrument_by_id(root, args.instrument)
    matches = lib.find_units(root, args.instrument, query=args.query,
                             label=args.label, unit_id=args.unit_id, version_id=args.version)
    if not matches:
        print(f"no unit matches in {args.instrument}", file=sys.stderr)
        return 2

    for unit in matches[: max(1, args.limit)]:
        version = lib.version_of(instrument, unit["version_id"])
        text = lib.text_path(root, instrument, version, unit["language"]).read_text(encoding="utf-8")
        payload = lib.citation_path_free(instrument, version, unit, lib.sha256_text(text))
        if args.json:
            print(lib.json_text(payload), end="")
        else:
            print(lib.format_citation(payload))
            print()
            print(unit["text"])
            print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
