# Fidelity specification

What this corpus promises, written so that a command can decide it. Each section
names the rule, the artefact it governs and the check that enforces it.

The governing rule: **a promise that no check enforces is not a promise.** Every
`Check:` line below names a check that runs in `tools/build.py` or a test in
`tests/test_corpus.py`; `build/verification-report.json` records the outcome of
the build's checks, with the count each one saw.

---

## F1 · A unit is a passage of the reference text

**Statement.** For every unit, `text[char_start:char_end]` equals the unit's own
`text`, the span is non-empty, and the page recorded in the locator is the page
the span falls on.

**Why it exists.** Without spans, "is this sentence in the source?" can only be
answered by trusting the extractor. With spans it is answered by reading the
ledger.

**Check:** `units are exact slices with valid locators and anchors`.

---

## F2 · No insertion, no deletion, no repair

**Statement.** The reference text is the printing's text layer, page by page, with
the running header and running page number removed and trailing spaces dropped.
Nothing else is changed: no reflowing, no dehyphenation, no correction of the
source's own typographical errors.

**Why it exists.** A repaired text is a text somebody wrote, and a citation to it
would not be a citation to the printing.

**Check:** `extraction matches` (`tools/extract_text.py --check`), and the
`extraction.note` of every version.

---

## F3 · Apparatus is declared, never silently dropped

**Statement.** What the extraction cannot do is stated with its cause. Where the
text layer exposes no line coordinates or font sizes, footnote blocks printed at
the foot of a page stay in the page's text flow, and the record says so.

**Why it exists.** A silent loss is worse than a declared one: the first cannot be
found by a reader.

**Check:** every version declares `extraction.note`; every instrument declares its
`gaps` (`records are internally consistent`).

---

## F4 · Identity is unique and resolvable

**Statement.** Instrument ids are unique. Unit ids are unique across the corpus.
Labels are unique within a version. Anchors are the slug of the label, are unique
within a version, and are the heading ids of the Markdown view and the atlas.

**Why it exists.** Two units with one address are one citable thing less than the
corpus claims.

**Check:** `units are exact slices with valid locators and anchors`,
`instrument identifiers are unique`.

---

## F5 · Relations are explicit and reciprocal

**Statement.** Every relation names an instrument that exists, and its inverse is
declared by that instrument: a protocol is `protocol_to` a convention, and the
convention declares `has_protocol`; an amendment `amends`, and the amended
instrument declares `amended_by`.

**Why it exists.** A one-way relation is a claim the other record does not
support.

**Check:** `relations resolve and are reciprocal`.

---

## F6 · Provenance of every original

**Statement.** Every acquisition has a URL, an access date, a size, a SHA-256 and
a rights note. Every stored file matches the hash and the size registered for it.
An acquisition that is not stored carries no local path and states why.

**Why it exists.** Of six input PDFs, a register that covers four is a register
that lies by omission.

**Check:** `acquisitions match the files they describe`, and
`tools/acquire.py --check`.

---

## F7 · The two entry-into-force questions are kept apart

**Statement.** `entry_into_force.general` holds the date the instrument entered
into force as a whole and the rule that produced it. `entry_into_force.per_party`
holds the rule for each Party and says whether Party-by-Party dates are captured.
An instrument with `status: in_force` carries a general date; one with
`status: not_in_force` does not.

**Why it exists.** The two dates answer different questions, and a citation that
confuses them is wrong about the law.

**Check:** `records are internally consistent`.

---

## F8 · Nothing is invented

**Statement.** Where a datum is absent, the record says `null`, an empty count
object or an `unknowns` entry with a reason. No count, party list or date is
filled by analogy.

**Why it exists.** A plausible invented value is indistinguishable from a read one
in a JSON browser.

**Check:** `records are internally consistent` (a right-hand side that asserts
nothing) and the declared `gaps`.

---

## F9 · Views are generated, never edited

**Statement.** `build/`, `INDEX.md`, `views/`, `EXAMPLES.md`, `site/` and every
`units.jsonl` are rewritable from the committed records and reference texts, and a
fresh build produces them byte for byte.

**Why it exists.** A view that can disagree with the corpus is a second corpus.

**Check:** `ok: … generated files match a fresh build` (`tools/build.py --check`).

---

## F10 · The citation carries its evidence

**Statement.** A citation names the instrument, the unit label, the version, the
language, the official page, the character span in the reference text, the
SHA-256 of that text and the date of verification. `tools/cite.py` reads all of
it; nothing is typed by hand.

**Why it exists.** A model that quotes a provision must be able to hand a reader
the page that carries it.

**Check:** `tests/test_corpus.py::test_examples_match_the_cli`.

---

## F11 · Rights travel with the bytes

**Statement.** Every instrument records the rights status of its publisher and the
conditions known at acquisition. Every stored original carries the acknowledgement
its publisher requires. The repository's licence does not extend to third-party
texts.

**Why it exists.** A corpus that stores first and asks later teaches its readers to
do the same.

**Check:** `records are internally consistent` (`rights.note` non-empty),
`acquisitions match the files they describe`.

---

## F12 · Determinism

**Statement.** Two builds from the same inputs produce the same bytes, for every
artefact. No artefact records the machine, the clock or an absolute path.

**Why it exists.** "The tree is clean" must mean something.

**Check:** `tests/test_corpus.py::test_the_build_is_byte_identical`.

---

## What is non-negotiable

1. **The source is the only authority.** Where the reference text and the source
   disagree, the reference text is wrong, whatever the reason.
2. **Nothing is silent.** Every loss, every transform, every unclassified item is
   counted and named.
3. **Nothing is shipped unverified.** A claim without a reproducing command is an
   opinion.
4. **The corpus is the product; everything else is a view of it.**
