# international-environmental-law-corpus
Citable corpus of international environmental law, designed to organise treaties, protocols and other instruments on climate, biodiversity, pollution and environmental protection. It aims to link legal texts to official sources and support research with structured citations, participation and entry-into-force data, and documented coverage gaps.

---

## Scope today

Today the corpus covers one family: the **Basel Convention** on the control of
transboundary movements of hazardous wastes and their disposal — the Convention
and its annexes, the Liability and Compensation Protocol, the Ban Amendment and
two decisions of the Conference of the Parties. It is a complete pathway through
the four steps below, not a coverage of international environmental law.

[`ROADMAP.md`](ROADMAP.md) says what comes next and in what order: the rest of the
chemicals and waste cluster (Rotterdam, Stockholm, Minamata), the Rio conventions
(UNFCCC and Paris, CBD with its protocols, UNCCD), species and sites (CITES,
Ramsar, CMS, World Heritage), the regional layer (UNECE and the regional seas), the
new instruments (BBNJ, plastics), and the decision layer — each with the method
that decides when an instrument counts as covered.

## What is here

One record per instrument, one unit per addressable passage, one locator per unit back to the official
page. The first complete pathway is the Basel Convention family: the Convention and its nine annexes,
the Liability and Compensation Protocol, the Ban Amendment, and two decisions of the Conference of the
Parties (plastic waste, 2019; Annex IV, 2025).

The atlas also carries [world maps of the Parties](site/map.html) to the three conventions of the
chemicals and waste cluster, drawn from the Secretariat's own party table (`UNEP/CHW.17/INF/5`, as at
20 January 2025) and from Natural Earth boundaries: Basel 191 Parties and 2 signatories, Rotterdam 166,
Stockholm 186 — with every entry the map cannot draw at 1:110m listed beside it rather than dropped.
For Rotterdam and Stockholm the corpus holds the party table, not the text: that distinction is stated
on the page and in [`ROADMAP.md`](ROADMAP.md).

Everything below is generated or checked from committed inputs. The corpus is the product; the index,
the views and the atlas are views of it.

## Read it in four steps

1. **[`INDEX.md`](INDEX.md)** — every instrument by title, alias, subject and identifier, with the
   declared gaps collected in one place.
2. **[`views/<instrument>.md`](views/)** — the record: legal form, status, general and per-Party entry
   into force, relations to protocols, amendments and decisions, languages, rights, verification.
3. **A unit** — the view's contents list links to `#article-25`, `#annex-i-y10`, `#article-4a` and so
   on. Every heading is the anchor of one citable unit. The same units are one JSON object per line in
   [`build/units.jsonl`](build/units.jsonl) and per instrument in
   `corpus/<instrument>/versions/<version>/units.jsonl`.
4. **The source** — each unit states the official PDF, the page in that PDF, the printed page, the
   character span in the committed reference text and the SHA-256 of that text:
   `...English.pdf#page=34` opens the official page in a browser.

`python3 tools/cite.py <instrument> --label "<label>"` prints that block for any unit.

## Two reproducible citations

Full commands and their exact output are in **[`EXAMPLES.md`](EXAMPLES.md)**, regenerated and checked
by the build:

```bash
python3 tools/cite.py basel-convention-1989 --label "Article 25"
python3 tools/cite.py basel-convention-1989 --label "Annex I, Y10"
```

The first finds an article (entry into force, with the general rule and the per-Party rule in the same
words), the second one point of an annex (a waste category, with the table's headers and the note that
the headers are editorial). Both print the instrument, the label, the version, the language, the
official page, the character span, the hash of the reference text and the date of verification.

## Layout

```
catalog/instruments/*.json   one record per instrument: the source of truth
catalog/acquisitions.json    every original acquired: URL, date, bytes, SHA-256, reuse conditions
data/parties/                one party table per instrument, extracted from the note and checked
                             against that note's own totals
data/natural-earth/          country polygons for the map (public domain)
schema/                      JSON Schema for records, acquisitions and units
corpus/<id>/manifest.json    the files of one instrument, with roles, sizes and hashes
corpus/<id>/versions/<v>/    text/<lang>.txt, pages.json, units.jsonl
sources/<acquisition>/       the stored originals, when the rights allow storing them
build/                       generated: catalogue, all units, checksums, verification report, examples
views/                       generated: one navigable Markdown view per instrument
INDEX.md                     generated: the index described above
site/                        generated: the GitHub Pages atlas
tools/                       acquisition, extraction, segmentation, build, citation
tests/                       the checks the corpus promises
```

Instruments are organised by instrument, version and language: a version is a directory, a language a
file inside it, and a unit names both. A second version of the same instrument is a second directory,
not a replacement.

## Commands

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-tools.txt

make check      # schema, hashes, unit spans, anchors, relations, and every generated file
make build      # regenerate build/, INDEX.md, views/ and site/
make test       # the checks in tests/, including determinism and the two examples
make cite ID=basel-convention-1989 LABEL="Annex I, Y10"
make verify     # the acquisition side: stored originals, extraction, segmentation, build
```

The build reads no network and no clock: it opens the committed records and reference texts and writes
the same bytes for the same input. `make check` re-runs the whole build in memory and fails if any
committed generated file differs by one byte.

`make verify` adds the two steps that do touch the originals:

```bash
python3 tools/acquire.py --check        # every stored original against its registered SHA-256
python3 tools/extract_text.py <id> --check   # the reference text against a fresh extraction
python3 tools/segment.py <id> --check        # the units against a fresh segmentation
python3 tools/extract_parties.py --check     # the party table against a fresh extraction
```

## Acquisition and generation are separate

Acquisition (network) downloads an original, records its address, date, size and SHA-256 in
`catalog/acquisitions.json`, stores it under `sources/` when the rights allow, and extracts a reference
text with `tools/extract_text.py` (pypdf, pinned). Extraction is the only step that reads a PDF.

Generation (offline) turns the reference text into units with `tools/segment.py`, and everything else
with `tools/build.py`. A unit is a byte-exact slice of the reference text: the build checks
`text[start:end] == unit.text` for every unit, and regenerates the whole file to compare.

## Fidelity rules

* **A gap is an answer.** Where a datum is absent — a party-by-party entry into force the Secretariat's
  client-side table did not expose, an annex printed without its list, a footnote the text layer cannot
  separate from the body — it is declared with the reason, in the instrument's `gaps` and in `INDEX.md`.
* **A unit is an exact slice.** No reflowing, no dehyphenation, no repair of the source's own errors.
  Tables keep the headers, the row and whether the header is printed or editorial.
* **The two entry-into-force rules stay apart.** `entry_into_force.general` is the date the instrument
  entered into force as a whole; `entry_into_force.per_party` is the rule for each Party, marked
  `captured: false` where no Party-by-Party date is stored.
* **Authentic text, translation and editorial note are distinct.** A version records its
  `authenticity` (a publication for information, an official issue, an authentic text); translations are
  declared, never silently produced; editorial structure is labelled `editorial` where it is ours.
* **Generated files are not edited by hand.** `build/`, `views/`, `INDEX.md`, `EXAMPLES.md`, `site/` and
  every `units.jsonl` are written by `tools/build.py`, and `make check` proves they match a fresh build.

## Akoma Ntoso

The units carry what an Akoma Ntoso representation needs — a stable `eId`-like identifier, the
hierarchy (instrument → article → paragraph; instrument → annex → entry), the official label, the
language and the source — and the corpus keeps that option open for documents whose structure is richer
than this model. See [`docs/akoma-ntoso.md`](docs/akoma-ntoso.md) for the mapping and for what an export
would still need. JSON Lines is the authoritative form in this repository; AKN is an export, not a
second corpus.

## Rights

The repository's own contents are published for reading only: **all rights reserved**, including text
and data mining and model training, to the extent the law allows. Public visibility of this repository
grants no licence to reuse it. The documents and materials of third parties reproduced or cited here
remain under their own rights and conditions; each instrument records what its publisher allows, and the
stored originals carry that acknowledgement. See [`LICENSE`](LICENSE).

## Status

The corpus states its own coverage: [`INDEX.md`](INDEX.md) lists every instrument and every declared gap,
and [`build/verification-report.json`](build/verification-report.json) records what the build checked.
Nothing on those pages is typed by hand; `make check` is what keeps them true.
