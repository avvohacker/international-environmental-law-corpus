"""Shared model for the international environmental law corpus.

Everything the build needs to turn the committed records and reference texts
into units, indices, views and the static atlas lives here, so that the
generator and the checker read one implementation rather than two.

The rules this module implements are the project's fidelity rules:

* a unit is a byte-exact slice of the committed reference text;
* a unit carries the instrument, version, language, source and locator that
  let a reader reach the official page it came from;
* nothing is invented: a missing datum is a declared gap, never a guess.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[1]


def corpus_root(root=None) -> Path:
    """The repository root, overridable for tests against a copied tree."""
    if root is not None:
        return Path(root)
    return Path(os.environ.get("CORPUS_ROOT") or DEFAULT_ROOT)


# --------------------------------------------------------------------------
# Deterministic file helpers
# --------------------------------------------------------------------------

def read_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def json_text(obj) -> str:
    """The one serialisation used for every JSON artefact in this project."""
    return json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json_text(obj), encoding="utf-8")


def jsonl_text(rows) -> str:
    return "".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(", ", ": ")) + "\n"
        for row in rows
    )


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


# --------------------------------------------------------------------------
# Catalogue
# --------------------------------------------------------------------------

def load_instruments(root=None):
    base = corpus_root(root) / "catalog" / "instruments"
    records = [read_json(path) for path in sorted(base.glob("*.json"))]
    return sorted(records, key=lambda record: record["id"])


def load_acquisitions(root=None):
    path = corpus_root(root) / "catalog" / "acquisitions.json"
    if not path.exists():
        return []
    return read_json(path)


def instrument_by_id(root=None, instrument_id: str | None = None):
    instruments = load_instruments(root)
    if instrument_id is None:
        return instruments
    for record in instruments:
        if record["id"] == instrument_id:
            return record
    raise KeyError(f"unknown instrument: {instrument_id}")


def version_of(instrument: dict, version_id: str | None = None) -> dict:
    versions = instrument.get("versions") or []
    if not versions:
        raise KeyError(f"{instrument['id']} declares no version")
    if version_id is None:
        return versions[0]
    for version in versions:
        if version["id"] == version_id:
            return version
    raise KeyError(f"{instrument['id']} has no version {version_id}")


def source_by_id(instrument: dict, source_id: str) -> dict:
    for source in instrument.get("sources", []):
        if source["id"] == source_id:
            return source
    raise KeyError(f"{instrument['id']} has no source {source_id}")


# --------------------------------------------------------------------------
# Paths for one version of one instrument
# --------------------------------------------------------------------------

def version_dir(root, instrument: dict, version: dict) -> Path:
    return corpus_root(root) / "corpus" / instrument["id"] / "versions" / version["id"]


def text_path(root, instrument: dict, version: dict, language: str = "en") -> Path:
    return version_dir(root, instrument, version) / "text" / f"{language}.txt"


def pages_path(root, instrument: dict, version: dict) -> Path:
    return version_dir(root, instrument, version) / "pages.json"


def units_path(root, instrument: dict, version: dict) -> Path:
    return version_dir(root, instrument, version) / "units.jsonl"


def read_version(root, instrument: dict, version: dict):
    """Return (text, pages) for a version, where pages maps offsets to source pages."""
    language = (version.get("languages") or ["en"])[0]
    path = text_path(root, instrument, version, language)
    text = path.read_text(encoding="utf-8")
    page_map = read_json(pages_path(root, instrument, version))
    return text, page_map


# --------------------------------------------------------------------------
# Labels, anchors and identifiers
# --------------------------------------------------------------------------

def slugify(label: str) -> str:
    """The anchor GitHub derives from a Markdown heading, applied on purpose.

    Unit headings are written so that this slug *is* the unit's anchor in the
    Markdown view and its element id in the atlas: one address, two renderings.
    """
    text = unicodedata.normalize("NFKD", label)
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"\s+", "-", text.strip())
    return re.sub(r"-{2,}", "-", text)


def unit_id_for(instrument_id: str, version_id: str, suffix: str) -> str:
    return f"{instrument_id}--{version_id}--{suffix}"


# --------------------------------------------------------------------------
# Segmentation
# --------------------------------------------------------------------------

PARAGRAPH_RE = re.compile(r"^(?P<number>\d{1,2})\.(?!\d)")


def _line_starts(text: str, start: int, end: int):
    """Yield (offset, line) for every line beginning inside [start, end)."""
    offset = start
    while offset < end:
        newline = text.find("\n", offset, end)
        stop = end if newline == -1 else newline
        yield offset, text[offset:stop]
        if newline == -1:
            break
        offset = newline + 1


def _heading_matches(text: str, pattern: str, start: int, end: int):
    """Find heading lines matching a compiled pattern inside a region."""
    regex = re.compile(pattern, re.MULTILINE)
    matches = []
    for offset, line in _line_starts(text, start, end):
        match = regex.match(line)
        if match:
            matches.append((offset, match))
    return matches


def _page_lookup(page_map: dict):
    spans = page_map.get("pages") or []

    def page_at(offset: int):
        for span in spans:
            if span["char_start"] <= offset < span["char_end"]:
                return span
        if spans and offset >= spans[-1]["char_end"]:
            return spans[-1]
        return spans[0] if spans else None

    return page_at


def _trim_span(text: str, start: int, end: int):
    """Shrink a span to the first and last non-blank characters it contains."""
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    return start, end


def _reference_suffixes(text: str):
    """The Article/Annex addresses a unit's own words point at."""
    found = []
    for match in re.finditer(r"\bArticle\s+(\d+[A-Z]?)\b", text):
        found.append(f"a{match.group(1).lower()}")
    for match in re.finditer(r"\bAnnex\s+([IVX]+(?:\s+[AB])?|[AB])\b", text):
        found.append("annex-" + re.sub(r"\s+", "", match.group(1)).lower())
    return found


def _resolve_references(units):
    """Keep only the cross-references that land on a unit of the same version."""
    by_suffix = {}
    for unit in units:
        by_suffix[unit["unit_id"].split("--", 2)[2]] = unit["unit_id"]
    for unit in units:
        own = unit["unit_id"].split("--", 2)[2]
        resolved = []
        for suffix in _reference_suffixes(unit["text"]):
            target = by_suffix.get(suffix)
            if target and target != unit["unit_id"] and target not in resolved:
                resolved.append(target)
        unit["references"] = resolved


def entry_match_groups(match, code: str):
    """The named groups of an entry match, with the code normalised."""
    groups = {name: (value or "") for name, value in match.groupdict().items()}
    groups["code"] = code
    return groups


def segment(text: str, page_map: dict, instrument: dict, version: dict):
    """Turn a reference text into units, deterministically and without judgement.

    Returns (units, report). Every unit's text is taken with a slice of the
    reference text, so exactness is true by construction rather than by check.
    """
    spec = version.get("segmentation") or {}
    mode = spec.get("mode")
    if mode not in {"treaty", "numbered"}:
        raise ValueError(f"unknown segmentation mode: {mode!r}")

    page_at = _page_lookup(page_map)
    source_id = version.get("source_id")
    sources = {source["id"]: source for source in instrument.get("sources", [])}
    source = sources[source_id]
    base_url = source.get("url", "").split("#")[0]
    version_id = version["id"]
    language = (version.get("languages") or ["en"])[0]
    report = {"mode": mode, "articles": 0, "annexes": 0, "paragraphs": 0,
              "annex_entries": 0, "warnings": []}
    units = []

    def emit(suffix, kind, label, start, end, parent_id=None, table=None,
             heading=None, references=None):
        start, end = _trim_span(text, start, end)
        if start >= end:
            return None
        span_text = text[start:end]
        page_start = page_at(start)
        page_end = page_at(end - 1)
        unit_id = unit_id_for(instrument["id"], version_id, suffix)
        anchor = slugify(label)
        locator = {
            "anchor": anchor,
            "char_end": end,
            "char_start": start,
            "pdf_page": page_start["page"],
            "pdf_page_end": page_end["page"],
            "printed_page": page_start.get("printed"),
            "printed_page_end": page_end.get("printed"),
            "url": f"{base_url}#page={page_start['page']}",
        }
        unit = {
            "anchor": anchor,
            "char_end": end,
            "char_start": start,
            "instrument_id": instrument["id"],
            "instrument_title": instrument["title"]["official"],
            "kind": kind,
            "label": label,
            "language": language,
            "locator": locator,
            "parent_id": parent_id,
            "references": references or [],
            "source_id": source_id,
            "source_url": base_url,
            "text": span_text,
            "unit_id": unit_id,
            "version_id": version_id,
        }
        if heading:
            unit["heading"] = heading
        if table:
            unit["table"] = table
        units.append(unit)
        return unit

    if mode == "numbered":
        prefix = spec.get("prefix", instrument["id"])
        matches = _heading_matches(text, spec["paragraph_heading"], 0, len(text))
        if matches:
            emit("preamble", "preamble", f"{prefix}, preamble", 0, matches[0][0])
        for index, (offset, match) in enumerate(matches):
            end = matches[index + 1][0] if index + 1 < len(matches) else len(text)
            number = match.group("number")
            emit(f"p{number}", "paragraph", f"{prefix}, paragraph {number}",
                 offset, end, heading=None)
            report["paragraphs"] += 1
        report["articles"] = report["paragraphs"]
        _resolve_references(units)
        return units, report

    article_heading = spec["article_heading"]
    annex_heading = spec["annex_heading"]

    first_annex = None
    for offset, match in _heading_matches(text, annex_heading, 0, len(text)):
        first_annex = offset
        break
    article_region_end = first_annex if first_annex is not None else len(text)

    article_matches = _heading_matches(text, article_heading, 0, article_region_end)
    if not article_matches:
        raise ValueError(f"{instrument['id']}: no article headings found")

    if article_matches[0][0] > 0:
        emit("preamble", "preamble", "Preamble", 0, article_matches[0][0])

    def article_suffix(number: str) -> str:
        return f"a{number.lower()}"

    for index, (offset, match) in enumerate(article_matches):
        end = (article_matches[index + 1][0]
               if index + 1 < len(article_matches) else article_region_end)
        number = match.group("number")
        heading_line_end = text.find("\n", offset)
        heading_line_end = end if heading_line_end == -1 else min(heading_line_end, end)
        heading = text[offset:heading_line_end]
        heading = re.sub(r"^ARTICLE\s+\S+\s*", "", heading).strip()
        suffix = article_suffix(number)
        article = emit(suffix, "article", f"Article {number}", offset, end,
                       heading=heading)
        report["articles"] += 1
        if article is None:
            continue
        # Paragraph units: a line that opens with its own sequential number.
        body_start = heading_line_end
        expected = 1
        para_offsets = []
        for line_offset, line in _line_starts(text, body_start, end):
            match_para = PARAGRAPH_RE.match(line)
            if not match_para:
                continue
            if int(match_para.group("number")) == expected:
                para_offsets.append((line_offset, int(match_para.group("number"))))
                expected += 1
        for p_index, (p_offset, number_int) in enumerate(para_offsets):
            p_end = (para_offsets[p_index + 1][0]
                     if p_index + 1 < len(para_offsets) else end)
            emit(f"{suffix}-p{number_int}", "paragraph",
                 f"Article {number}, paragraph {number_int}",
                 p_offset, p_end, parent_id=article["unit_id"])
            report["paragraphs"] += 1
        if len(para_offsets) == 0:
            continue

    annex_matches = _heading_matches(text, annex_heading, first_annex, len(text)) \
        if first_annex is not None else []
    entry_specs = spec.get("annex_entries") or {}

    for index, (offset, match) in enumerate(annex_matches):
        end = (annex_matches[index + 1][0]
               if index + 1 < len(annex_matches) else len(text))
        printed = re.sub(r"\s+", " ", match.group("label")).strip()
        roman = printed.replace(" ", "")
        label = f"Annex {printed}"
        annex = emit(f"annex-{roman.lower()}", "annex", label, offset, end)
        report["annexes"] += 1
        if annex is None:
            continue
        entry_spec = entry_specs.get(roman)
        if not entry_spec:
            continue
        region_end = end
        if entry_spec.get("stop_at"):
            stop = re.compile(entry_spec["stop_at"], re.MULTILINE)
            for line_offset, line in _line_starts(text, offset, end):
                if stop.match(line):
                    region_end = line_offset
                    break
        pattern = re.compile(entry_spec["pattern"], re.MULTILINE)
        entries = []
        expected = 1
        for line_offset, line in _line_starts(text, offset, region_end):
            entry_match = pattern.match(line)
            if not entry_match:
                continue
            code = re.sub(r"\s+", "", entry_match.group("code"))
            if entry_spec.get("sequence"):
                if not code.isdigit() or int(code) != expected:
                    continue
                expected += 1
            entries.append((line_offset, entry_match, code))
        for e_index, (e_offset, e_match, code) in enumerate(entries):
            e_end = (entries[e_index + 1][0]
                     if e_index + 1 < len(entries) else region_end)
            groups = entry_match_groups(e_match, code)
            row = [template.format(**groups)
                   for template in entry_spec.get("row", ["{code}"])]
            table = {
                "headers": entry_spec.get("headers", []),
                "headers_source": entry_spec.get("headers_source", "editorial"),
                "row": row,
            }
            section = entry_spec.get("section")
            if section:
                table["section"] = section
            emit(f"annex-{roman.lower()}-{slugify(code)}",
                 entry_spec.get("kind", "annex-entry"),
                 f"{label}, {code}", e_offset, e_end,
                 parent_id=annex["unit_id"], table=table)
            report["annex_entries"] += 1

    _resolve_references(units)
    return units, report


# --------------------------------------------------------------------------
# Citations
# --------------------------------------------------------------------------

def citation(root, instrument_id: str, unit_id: str) -> dict:
    """Assemble everything a verifiable citation of one unit must state."""
    instrument = instrument_by_id(root, instrument_id)
    unit = None
    version = None
    for candidate in instrument.get("versions", []):
        path = units_path(root, instrument, candidate)
        if not path.exists():
            continue
        for row in path.read_text(encoding="utf-8").splitlines():
            if not row.strip():
                continue
            record = json.loads(row)
            if record["unit_id"] == unit_id:
                unit, version = record, candidate
                break
        if unit:
            break
    if unit is None:
        raise KeyError(f"unknown unit: {unit_id}")
    text = text_path(root, instrument, version, unit["language"]).read_text(encoding="utf-8")
    return {
        "instrument_id": instrument["id"],
        "instrument_title": instrument["title"]["official"],
        "instrument_short": instrument["title"].get("short", instrument["title"]["official"]),
        "version_id": version["id"],
        "version_label": version.get("label", version["id"]),
        "language": unit["language"],
        "label": unit["label"],
        "unit_id": unit["unit_id"],
        "text": unit["text"],
        "locator": unit["locator"],
        "source_url": unit["source_url"],
        "source_publisher": source_by_id(instrument, unit["source_id"]).get("publisher", ""),
        "text_sha256": sha256_text(text),
        "verified_on": instrument["dates"]["verified_on"],
    }


def citation_path_free(instrument: dict, version: dict, unit: dict, text_sha256: str = "") -> dict:
    """A citation payload assembled from objects already in memory."""
    source = source_by_id(instrument, unit["source_id"])
    return {
        "instrument_id": instrument["id"],
        "instrument_title": instrument["title"]["official"],
        "instrument_short": instrument["title"].get("short", instrument["title"]["official"]),
        "version_id": version["id"],
        "version_label": version.get("label", version["id"]),
        "language": unit["language"],
        "label": unit["label"],
        "unit_id": unit["unit_id"],
        "text": unit["text"],
        "locator": unit["locator"],
        "source_url": unit["source_url"],
        "source_publisher": source.get("publisher", ""),
        "text_sha256": text_sha256,
        "verified_on": instrument["dates"]["verified_on"],
    }


def format_citation(payload: dict) -> str:
    """The plain-text citation a reader or a model can quote verbatim."""
    locator = payload["locator"]
    printed = locator.get("printed_page")
    page_note = f" (printed page {printed})" if printed else ""
    lines = [
        f"{payload['instrument_title']} — {payload['label']}",
        f"Version: {payload['version_label']} ({payload['version_id']}); language: {payload['language']}",
        f"Source: {payload['source_publisher']} — {locator['url']}{page_note}",
        f"Reference text: corpus/{payload['instrument_id']}/versions/{payload['version_id']}"
        f"/text/{payload['language']}.txt, characters {locator['char_start']}-{locator['char_end']}"
        f" (SHA-256 {payload['text_sha256']})",
        f"Unit: {payload['unit_id']}",
        f"Checked on: {payload['verified_on']}",
    ]
    return "\n".join(lines)


def find_units(root, instrument_id: str, query: str = "", label: str = "",
               unit_id: str = "", version_id: str | None = None):
    """Locate units by identifier, official label or free text."""
    instrument = instrument_by_id(root, instrument_id)
    versions = [version_of(instrument, version_id)] if version_id else instrument["versions"]
    rows = []
    for version in versions:
        path = units_path(root, instrument, version)
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    if unit_id:
        return [row for row in rows if row["unit_id"] == unit_id]
    if label:
        wanted = slugify(label)
        exact = [row for row in rows if slugify(row["label"]) == wanted]
        if exact:
            return exact
        return [row for row in rows if wanted in slugify(row["label"])]
    if query:
        needle = query.lower()
        scored = []
        for row in rows:
            haystack = f"{row['label']}\n{row['text']}".lower()
            if needle in haystack:
                scored.append((0 if needle in row["label"].lower() else 1,
                               row["char_start"], row))
        return [row for _, _, row in sorted(scored, key=lambda item: (item[0], item[1]))]
    return rows
