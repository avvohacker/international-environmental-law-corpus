#!/usr/bin/env python3
"""Extraction step: the party table of UNEP/CHW.17/INF/5 into three CSVs.

The Secretariat's status page is client-side and returns no names, but its note
to the Conference of the Parties carries the same table as a PDF with a text
layer: `UNEP/CHW.17/INF/5`, "Status of Parties … as at 20 January 2025", annex,
columns Party / Basel / Rotterdam / Stockholm.

The table is read by coordinates, not by whitespace: the header puts the three
convention columns at fixed x positions, and every cell sits under its own
header. That is what makes a row like "5. Angola 06 Feb 2017 a Signatory …"
readable without guessing where one column ends and the next begins.

Each convention gets its own CSV, because a party table belongs to an
instrument: a State can be a Party to Basel and not to Stockholm, and the three
lists must be citable separately.

    python3 tools/extract_parties.py            # write data/parties/*.csv
    python3 tools/extract_parties.py --check    # compare with a fresh extraction

The CSVs are inputs of the offline build, which reads them and never the PDF.
The date recorded for a Party is the date of the depositary notification
(deposit of the instrument), not the date the convention entered into force for
it: the note does not carry that second date, and this tool does not derive it.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import corpuslib as lib  # noqa: E402

SOURCE_ID = "unep-chw-cop17-inf5-2025-en"
FIELDS = ("name", "status", "act", "date")

# instrument id, column label, left edge, right edge, the total the note prints.
# The name sits left of the first edge. The totals are the note's own, used to
# catch a misread before it reaches the corpus.
INSTRUMENTS = (
    ("basel-convention-1989", "Basel", 250.0, 350.0, 191),
    ("rotterdam-convention-1998", "Rotterdam", 350.0, 455.0, 166),
    ("stockholm-convention-2001", "Stockholm", 455.0, float("inf"), 186),
)
NAME_LEFT = 100.0
ACTS = {"a", "r", "A", "AA", "c", "d"}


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
        lines.append((entries[0][0], [(x, text) for _, x, text in entries]))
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
    """Split one line into (number, name) and the three convention cells."""
    number = _join([text for x, text in line if x < NAME_LEFT])
    name = _join([text for x, text in line if NAME_LEFT <= x < INSTRUMENTS[0][2]])
    convention = {
        label: _join([text for x, text in line if left <= x < right])
        for _, label, left, right, _ in INSTRUMENTS
    }
    return number, name, convention


def _page_rows(lines):
    """Rows of one page: numbered lines, plus the name fragments around them.

    A country name long enough to wrap is printed around the row's number and
    dates, not above them (the United Kingdom is the case here): the fragments
    are attached to the nearest numbered line, within twelve points.
    """
    numbered, fragments = [], []
    for y, line in lines:
        number, name, convention = _cells(line)
        if number.rstrip(".").isdigit():
            numbered.append({"y": y, "name": name, "convention": convention})
        elif name and not any(convention.values()) and "UNEP" not in name:
            fragments.append({"y": y, "name": name})
    for fragment in fragments:
        owner = min(numbered, key=lambda row: abs(row["y"] - fragment["y"]), default=None)
        if owner and abs(owner["y"] - fragment["y"]) <= 12:
            owner["name"] = _join([owner["name"], fragment["name"]])
    return [row for row in numbered if row["name"]]


def _date_groups(value: str):
    """The date runs of a cell, each as "DD Mon YYYY [act]".

    The note prints a single text run for a row whose country name wraps
    (Democratic People's Republic of Korea, United Kingdom): the three
    conventions' dates arrive glued in the first column, in column order.
    """
    tokens = " ".join(value.split()).split()
    groups, index = [], 0
    while index + 2 < len(tokens):
        day, month, year = tokens[index:index + 3]
        if day.isdigit() and year.isdigit() and month[:3].istitle() and month.isalpha():
            group = f"{day} {month} {year}"
            index += 3
            if index < len(tokens) and tokens[index] in ACTS:
                group += f" {tokens[index]}"
                index += 1
            groups.append(group)
        else:
            break
    return groups


def _partition(cells):
    """Spread a glued run over the columns it belongs to."""
    groups = _date_groups(cells["Basel"])
    later = [label for _, label, *_ in INSTRUMENTS if label != "Basel" and not cells[label]]
    if len(groups) > 1 and len(groups) - 1 == len(later):
        cells["Basel"] = groups[0]
        for label, group in zip(later, groups[1:]):
            cells[label] = group
    return cells


def _party_cell(value: str):
    """(status, act, date) for one convention cell, or None when it is empty."""
    text = " ".join(value.split())
    if not text:
        return None
    if text.lower().startswith("signatory"):
        return ("signatory", "", "")
    parts = text.split()
    date = " ".join(parts[:3])
    act = parts[3] if len(parts) > 3 and parts[3] in ACTS else ""
    return ("party", act, date)


def extract(root: Path):
    """{instrument id: rows} for the three conventions in the note's table."""
    entry = {item["id"]: item for item in lib.load_acquisitions(root)}[SOURCE_ID]

    from pypdf import PdfReader

    reader = PdfReader(str(root / entry["local_path"]))
    tables = {instrument: [] for instrument, *_ in INSTRUMENTS}
    for page in reader.pages:
        body_lines, body = [], False
        for y, line in _lines(_chunks(page)):
            if not body:
                body = "Convention" in _cells(line)[2]["Basel"]
                continue
            if "Total number" in _cells(line)[1]:
                break
            body_lines.append((y, line))
        for row in _page_rows(body_lines):
            cells = _partition(row["convention"])
            for instrument, label, *_ in INSTRUMENTS:
                cell = _party_cell(cells[label])
                tables[instrument].append({
                    "name": row["name"],
                    "status": cell[0] if cell else "not recorded",
                    "act": cell[1] if cell else "",
                    "date": cell[2] if cell else "",
                })

    for instrument, label, _, _, total in INSTRUMENTS:
        rows = [row for row in tables[instrument] if row["status"] != "not recorded"]
        parties = sum(1 for row in rows if row["status"] == "party")
        if parties != total:
            raise ValueError(f"the note's own {label} total says {total} parties, parsed {parties}")
        tables[instrument] = rows
    return tables


def _path(root: Path, instrument: str) -> Path:
    return root / "data" / "parties" / f"{instrument}.csv"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", default=None)
    args = parser.parse_args(argv)
    root = lib.corpus_root(args.root)
    tables = extract(root)

    if args.check:
        drift = 0
        for instrument, rows in tables.items():
            path = _path(root, instrument)
            current = list(csv.DictReader(path.open(encoding="utf-8"))) if path.exists() else []
            if current != rows:
                print(f"party table drift: {lib.rel(root, path)} ({len(current)} rows on disk, "
                      f"{len(rows)} from the note)")
                drift = 1
        if not drift:
            print(f"party tables match: {len(tables)} files "
                  f"({', '.join(f'{len(rows)} {name}' for (name, rows) in zip(('basel', 'rotterdam', 'stockholm'), tables.values()))})")
        return drift

    for instrument, rows in tables.items():
        path = _path(root, instrument)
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
