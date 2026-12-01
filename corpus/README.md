# Corpus

One directory per instrument, one directory per version, one file per language.

```
corpus/<instrument-id>/
  versions/<version-id>/
    text/en.txt      the reference text: the printing's text layer, page by page
    pages.json       which characters came from which page, and the printed page number
    units.jsonl      the citable units, one JSON object per line
```

`text/` and `pages.json` are written by `tools/extract_text.py` from a stored
original; `units.jsonl` is written by `tools/segment.py` and by `tools/build.py`,
which regenerates every unit and refuses a file that differs. None of the three is
edited by hand.

## What the reference text is

The text layer of the official PDF, for the pages the record declares, with the
running header and its page number removed (the number is kept in `pages.json`)
and trailing spaces dropped. Nothing else is changed: no reflowing, no
dehyphenation, no correction of the publisher's own typographical errors. Where
the extraction cannot separate something — a note printed at the foot of a page,
in every version stored here — the instrument record declares it and the note stays
in the text.

## What a unit is

A passage with an address: an article, one of its numbered paragraphs, an annex,
or one entry of an annex. Each unit carries:

* `unit_id` — stable across rebuilds, derived from the structure, not from a sequence;
* `label` — the official number or label, e.g. `Article 4A`, `Annex I, Y10`;
* `kind` and `parent_id` — the place in the hierarchy;
* `text` and `char_start`/`char_end` — the slice of the reference text, exactly;
* `locator` — the official PDF and page (`…pdf#page=34`), the printed page, the span;
* `references` — the other units its own words point at (`Article 1`, `Annex III`).

Tables keep the headers, the row and whether the header row is printed in the
document or is editorial (`table.headers_source`).

## Languages and versions

A version is a directory and a language is a file inside it, so a second version of
the same instrument never overwrites the first and a translation is a new file
under `text/`, declared in the record's `languages.translations`. No translation is
produced by this repository.
