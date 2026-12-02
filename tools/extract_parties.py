#!/usr/bin/env python3
"""Extraction step: the party table of UNEP/CHW.17/INF/5 into a CSV.

The Secretariat's status page is client-side and returns no names, but its note
to the Conference of the Parties carries the same table as a PDF with a text
layer: `UNEP/CHW.17/INF/5`, "Status of Parties … as at 20 January 2025", annex,
columns Party / Basel / Rotterdam / Stockholm.

The table is read by coordinates, not by whitespace: the header puts the three
convention columns at fixed x positions, and every cell sits under its own
header. That is what makes a row like "5. Angola 06 Feb 2017 a Signatory …"
readable without guessing where one column ends and the next begins.

    python3 tools/extract_parties.py            # write data/parties/<instrument>.csv
    python3 tools/extract_parties.py --check    # compare with a fresh extraction

The CSV is an input of the offline build, which reads it and never the PDF. The
date recorded for a Party is the date of the depositary notification (deposit of
the instrument), not the date the Convention entered into force for it: the note
does not carry that second date, and this tool does not derive it.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import corpuslib as lib  # noqa: E402

SOURCE_ID = "unep-chw-cop17-inf5-2025-en"
INSTRUMENT = "basel-convention-1989"
OUTPUT = Path("data") / "parties" / "basel-convention-1989.csv"
FIELDS = ("name", "status", "act", "date")

# The three convention columns of the annex, as x positions (points) of their
# header cells. Country names sit left of the first one.
COLUMN_EDGES = (250.0, 350.0, 455.0)
NAME_LEFT = 100.0


def _chunks(page):
    """(x, y, text) for every text chunk of a page, in reading order."""
    collected = []

    def visit(text, cm, tm, font_dict, font_size):
        if text.strip():
            collected.append((tm[4], tm[5], text.strip()))

    page.extract_text(visitor_text=visit)
    return collected


def _lines(chunks):
    """(y, cells) for every visual line of a page, top to bottom."""
    rows = {}
    for x, y, text in chunks:
        rows.setdefault(round(y / 5), []).append((y, x, text))
    lines = []
    for key in sorted(rows, reverse=True):
        entries = sorted(rows[key])
        y = entries[0][0]
        lines.append((y, [(x, text) for _, x, text in entries]))
    return lines


def _join(parts):
    """Join chunks of one cell, keeping hyphenated names whole."""
    out = ""
    for text in parts:
        if not out:
            out = text
        elif out.endswith("-") or text.startswith("-"):
            out += text
        else:
            out += " " + text
    return out.replace(" - ", "-").replace("- ", "-")


def _cells(line):
    """Split one line into (number, name, basel) by the column edges."""
    number = _join([text for x, text in line if x < NAME_LEFT])
    name = _join([text for x, text in line if NAME_LEFT <= x < COLUMN_EDGES[0]])
    basel = _join([text for x, text in line if COLUMN_EDGES[0] <= x < COLUMN_EDGES[1]])
    return number, name, basel


def _page_rows(lines):
    """Rows of one page: numbered lines, plus the name fragments around them.

    A country name long enough to wrap is printed around the row's number and
    dates, not above them (the United Kingdom is the case here): the fragments
    are attached to the nearest numbered line, within twelve points.
    """
    numbered, fragments = [], []
    for y, line in lines:
        number, name, basel = _cells(line)
        if number.rstrip(".").isdigit():
            numbered.append({"y": y, "name": name, "basel": basel})
        elif name and not basel and "UNEP" not in name:
            fragments.append({"y": y, "name": name})
    for fragment in fragments:
        owner = min(numbered, key=lambda row: abs(row["y"] - fragment["y"]), default=None)
        if owner and abs(owner["y"] - fragment["y"]) <= 12:
            owner["name"] = _join([owner["name"], fragment["name"]])
    return [row for row in numbered if row["name"]]


def _party_cell(value: str):
    """(status, act, date) for one Basel cell."""
    text = " ".join(value.split())
    if not text:
        return None
    if text.lower().startswith("signatory"):
        return ("signatory", "", "")
    parts = text.split()
    date = " ".join(parts[:3])
    act = parts[3] if len(parts) > 3 and parts[3] in {"a", "r", "A", "AA", "c", "d"} else ""
    return ("party", act, date)


def extract(root: Path):
    entries = {entry["id"]: entry for entry in lib.load_acquisitions(root)}
    entry = entries[SOURCE_ID]
    path = root / entry["local_path"]

    from pypdf import PdfReader

    reader = PdfReader(str(path))
    rows = []
    for page in reader.pages:
        body_lines, body = [], False
        for y, line in _lines(_chunks(page)):
            if not body:
                body = "Convention" in _cells(line)[2]
                continue
            if "Total number" in _cells(line)[1]:
                break
            body_lines.append((y, line))
        for row in _page_rows(body_lines):
            cell = _party_cell(row["basel"])
            rows.append({
                "name": row["name"],
                "status": cell[0] if cell else "not recorded",
                "act": cell[1] if cell else "",
                "date": cell[2] if cell else "",
            })
    recorded = [row for row in rows if row["status"] != "not recorded"]
    parties = sum(1 for row in recorded if row["status"] == "party")
    # The table's own total line reads 191 for the Basel column: that is the
    # count of Parties, and the two signatories are listed beside them.
    if parties != 191:
        raise ValueError(f"the note's own total says 191 parties, parsed {parties}")
    return recorded


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", default=None)
    args = parser.parse_args(argv)
    root = lib.corpus_root(args.root)
    rows = extract(root)
    path = root / OUTPUT

    if args.check:
        current = list(csv.DictReader(path.open(encoding="utf-8"))) if path.exists() else []
        if current != rows:
            print(f"party table drift: {lib.rel(root, path)} ({len(current)} rows on disk, "
                  f"{len(rows)} from the note)")
            return 1
        print(f"party table matches: {lib.rel(root, path)} ({len(rows)} rows)")
        return 0

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    parties = sum(1 for row in rows if row["status"] == "party")
    print(f"wrote {lib.rel(root, path)}: {len(rows)} rows, {parties} parties, "
          f"{len(rows) - parties} signatories")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
