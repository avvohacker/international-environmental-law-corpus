#!/usr/bin/env python3
"""Acquisition step: turn a stored official PDF into a reference text.

This is the only tool that reads a PDF, and it is not part of the offline
build. It writes the two files the build reads:

    corpus/<instrument>/versions/<version>/text/<lang>.txt
    corpus/<instrument>/versions/<version>/pages.json

The reference text is the printing's text layer, page by page, with the
running header and running page number removed (their page numbers are kept
in `pages.json`) and trailing spaces dropped. Nothing else is changed: no
reflowing, no dehyphenation, no repair of the source's own errors. Where the
extraction loses or cannot separate something, the instrument record says so
in `text.extraction.note` and in `gaps`.

Usage:
    python3 tools/extract_text.py <instrument-id> [--version ID] [--check]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import corpuslib as lib  # noqa: E402


def extract(root: Path, instrument: dict, version: dict):
    from pypdf import PdfReader

    source = lib.source_by_id(instrument, version["source_id"])
    pdf_path = root / source["local_path"]
    if not pdf_path.exists():
        raise SystemExit(f"stored original missing: {lib.rel(root, pdf_path)}")

    spec = version["extraction"]
    header = re.compile(spec["strip_header"]) if spec.get("strip_header") else None
    reader = PdfReader(str(pdf_path))
    text = ""
    pages = []

    for page_range in spec["ranges"]:
        for page_number in range(page_range["from"], page_range["to"] + 1):
            raw = reader.pages[page_number - 1].extract_text() or ""
            printed = None
            kept = []
            for line in raw.split("\n"):
                match = header.match(line) if header else None
                if match:
                    printed = next((group for group in match.groups() if group), None)
                    continue
                kept.append(line.rstrip())
            while kept and not kept[0].strip():
                kept.pop(0)
            while kept and not kept[-1].strip():
                kept.pop()
            if not kept:
                continue
            chunk = "\n".join(kept)
            if text:
                text += "\n"
            start = len(text)
            text += chunk
            pages.append({
                "page": page_number,
                "printed": printed,
                "char_start": start,
                "char_end": len(text),
            })

    page_map = {
        "instrument_id": instrument["id"],
        "version_id": version["id"],
        "language": (version.get("languages") or ["en"])[0],
        "page_count": len(reader.pages),
        "pages": pages,
        "source_id": source["id"],
        "source_sha256": source["sha256"],
        "text_sha256": lib.sha256_text(text),
        "tool": spec.get("tool", "pypdf"),
    }
    return text, page_map


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instrument", help="instrument id")
    parser.add_argument("--version", default=None, help="version id (default: the first)")
    parser.add_argument("--root", default=None, help="repository root (default: this checkout)")
    parser.add_argument("--check", action="store_true",
                        help="compare the stored files with a fresh extraction")
    args = parser.parse_args(argv)

    root = lib.corpus_root(args.root)
    instrument = lib.instrument_by_id(root, args.instrument)
    version = lib.version_of(instrument, args.version)
    if "extraction" not in version:
        raise SystemExit(f"{instrument['id']} {version['id']} declares no extraction block")

    text, page_map = extract(root, instrument, version)
    text_file = lib.text_path(root, instrument, version)
    pages_file = lib.pages_path(root, instrument, version)

    if args.check:
        problems = []
        if not text_file.exists() or text_file.read_text(encoding="utf-8") != text:
            problems.append(lib.rel(root, text_file))
        if not pages_file.exists() or lib.read_json(pages_file) != page_map:
            problems.append(lib.rel(root, pages_file))
        if problems:
            print("extraction drift: " + ", ".join(problems))
            return 1
        print(f"extraction matches: {lib.rel(root, text_file)} ({len(text)} characters)")
        return 0

    text_file.parent.mkdir(parents=True, exist_ok=True)
    text_file.write_text(text, encoding="utf-8")
    lib.write_json(pages_file, page_map)
    print(f"wrote {lib.rel(root, text_file)} ({len(text)} characters, {len(page_map['pages'])} pages)")
    print(f"wrote {lib.rel(root, pages_file)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
