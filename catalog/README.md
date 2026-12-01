# Catalogue

Two kinds of file live here, and they answer two different questions.

## `instruments/*.json` — what an instrument is

One record per instrument, validated by `schema/instrument.schema.json`. The
record is the source of truth: the views, the index, the atlas and the units all
read it, and nothing derived from it is edited by hand.

| Field | What it holds |
|---|---|
| `title`, `aliases`, `subjects` | the official title, the names a reader may search for, the subject terms the index groups by |
| `category`, `instrument_type`, `binding_status`, `status` | what kind of instrument it is and where it stands |
| `legal_form` | the qualification and the rationale, with the sources it rests on |
| `dates` | adoption, signature, entry into force, and the date the record was verified |
| `entry_into_force.general` | the date the instrument entered into force as a whole, the rule that produced it, and the unit that states the rule |
| `entry_into_force.per_party` | the rule for each Party and whether Party-by-Party dates are captured |
| `parties` | counts, entries, unknowns — `null` and `unknowns` where nothing was verified |
| `languages` | the authentic languages, the stored ones, the declared translations |
| `versions` | one entry per acquired version: source, extraction ranges, segmentation rules, authenticity |
| `sources` | every address a fact was read from, with the access date and the hash |
| `rights` | what the publisher allows and what this repository does with it |
| `verification` | the level reached and the checks performed, one per line |
| `relations` | protocols, amendments, annexes and decisions, with the reciprocal relation declared on the other record |
| `gaps` | what the record does not hold, and why |

An instrument with no stored text has `versions: []`. That is a statement, not an
omission: the Ban Amendment is in force and its text is read through the
consolidated Convention, so its record points there and says why.

## `acquisitions.json` — where the bytes came from

One entry per original acquired, validated by `schema/acquisition.schema.json`:
address, publisher, access date, HTTP status, byte count, SHA-256, media type,
local path, whether it is stored, the rights status known at acquisition, and the
reason it is not stored when it is not.

`sources/` holds the originals whose rights allow storing them. An entry with
`stored: false` carries no local path and a reason in `note`; the corpus never
pretends to hold a file it does not.

## Adding an instrument

1. Acquire the original, record it in `acquisitions.json` with its hash and rights
   note, and store it under `sources/` if the rights allow.
2. Write `instruments/<id>.json` with its `versions[].extraction` ranges and
   `versions[].segmentation` rules.
3. Run `python3 tools/extract_text.py <id>`, then `python3 tools/segment.py <id>`.
4. Run `python3 tools/build.py` and read the counts it prints.
5. Add the relations on both records, and the gaps you found.
6. `make check`, then read the new view and the new instrument page.
