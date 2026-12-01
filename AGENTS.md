# AGENTS.md — how to work in this repository

Repo-level instructions for any coding agent working here. They are the rules
that are easy to break by being helpful; `README.md` says what the project is,
`SPECIFICATION.md` says what it promises.

## What this is

A citable corpus of international environmental law: one record per instrument,
one unit per addressable passage, one locator per unit back to the official page,
and a static atlas generated from them. One repository, one contract of fidelity:
every unit is an exact slice of a committed reference text and names the page it
was read from; every gap is published with its reason.

## The two rules that decide almost everything

**A gap is an answer.** Where the data does not hold something — a Party-by-Party
entry into force that the Secretariat's client-side table did not expose, an annex
printed without its list, a note the text layer cannot separate from the body —
the answer *is* the gap, named, with the reader's own reason. Do not fill it by
analogy with a document that does hold it, do not read a `null` as a "no", and do
not report a table that could not be read as a finding about the treaty.

**No claim without the bytes.** Every answer that cites a provision must name the
instrument, the version, the unit, the official page and the hash of the reference
text it was verified against. A citation to a page that does not carry the fact is
worse than no citation: it is the failure mode this repository exists to make
impossible.

## Repository invariants

* `catalog/instruments/*.json` is the source of truth. `units.jsonl` is generated
  from the reference text; never hand-edit a unit, a view, an index or the atlas.
* Every acquired original has a URL, an access date, a byte count, a SHA-256 and a
  dated rights note in `catalog/acquisitions.json`. An original is stored only
  where its rights allow, and an acquisition that is not stored says why.
* Every unit is a byte-exact slice of `text/<language>.txt`; labels and anchors are
  unique; every relation resolves to a record and is reciprocal.
* The general entry into force and the per-Party rule are separate fields and are
  never merged. Where no Party-by-Party date is stored, `captured` is `false` and
  the gap says why.
* Authentic text, translation and editorial structure are kept apart: a version
  records its `authenticity`; a table header that is ours says `editorial`.
* Never fabricate a source, a date, a party, a quotation or a hash.
* Preserve third-party rights: the repository's licence does not extend to the
  documents it reproduces or cites.

## Commands

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-tools.txt

make check                                  # schema, hashes, units, anchors, generated files
make build                                  # regenerate build/, INDEX.md, views/ and site/
make test                                   # the promises in tests/
python3 tools/acquire.py --check            # stored originals against their registered hashes
python3 tools/extract_text.py <id> --check  # reference text against a fresh extraction
python3 tools/segment.py <id> --check       # units against a fresh segmentation
python3 tools/cite.py <id> --label "<label>"
```

## House rules

The attribution rule below is quoted verbatim from the `AGENTS.md` of
`avvohacker/international-tax-law-corpus` (section "House rules"), because it is
the family's rule and a paraphrase would be a weaker one:

> **A commit message ends with what changed, not with the tool that changed it.**
> No footer naming a tool, an assistant or a persona: no `Generated with …`
> line, and no co-author trailer carrying a tool's name, a `noreply@` address,
> or one of the names this family's agents have worn — `freebuff`, `codebuff`,
> `zio paperone` included. A `Co-authored-by` trailer is not a signature: it
> declares a second author, so a tool that appends one by default has added a
> name nobody chose to the commit and to the repository's contributor list.
> This is a
> request to the agent, not a test, deliberately — the family rebuilt both of
> its histories once to take these out, and the cheapest place not to have one
> is the moment of writing.

The quotation stops there. The source bullet continues with a sentence about
amending or rebasing an existing branch; that sentence is not carried over,
because this repository does not authorise history rewriting (see below).

* **Generated files are not edited by hand.** `build/`, `views/`, `INDEX.md`,
  `EXAMPLES.md`, `site/` and every `units.jsonl` are written by commands, and
  `make check` compares each with a fresh build. Editing one turns a check into a
  copy of itself.
* **No machine traces.** No absolute path of the machine that built anything, no
  user name, no host name, in code, documents, generated files or fixtures. The
  build writes relative paths only.
* **Prose here is dense on purpose.** It states what is known, by what check, and
  what is not: do not soften a limitation into a promise, and do not delete a
  stated defect. `SPECIFICATION.md` holds the invariants, one per section.

## Git and publication

* The sole author for every commit is `Avvohacker <avvohacker@gmail.com>`.
* Do not add tool, assistant or co-author attribution to commits, source,
  documentation, generated files or GitHub metadata. No agent, tool or persona
  as author or co-author — `freebuff`, `codebuff`, `zio paperone` included: the
  trailer adds a contributor, not a signature.
* Check before every commit: `git log -1 --format='%an <%ae>%n%b'` must name that
  author and carry no footer and no `Co-authored-by` trailer.
* **Do not rewrite history.** No amend, no rebase, no force-push, no history
  rewriting to remove an attribution: if one is found in an existing commit, say
  so and let the owner decide.
* **On automatic pushes.** In the other repositories of this family a request to
  edit authorises both the commit and the push to `main`; that convention is
  recorded here so an agent moving between them does not assume it travels. This
  repository is the exception: work is left as local changes, and publishing
  requires the owner's explicit authorisation. Nothing is pushed on the strength
  of an edit request alone.
* Do not commit caches, virtual environments, secrets or files outside the
  repository. `sources/` is committed only where the rights note allows it, and
  every stored file is registered with its hash.
* Every commit message says what changed and why, in the repository's own voice.

## Keep the work moving

These are the family's working conventions, kept here because this repository is
one of several an agent moves between.

* **Batch independent work.** Every independent read, search, edit and command
  belongs in the same response. A round trip that waits on nothing decides
  nothing and costs the time it takes.
* **Do not idle on a long-running process.** A rebuild, a full suite, a deploy or
  a CI run reports later and has nothing to say now: start it (a persistent
  process in the background with its output in a log and its PID recorded), say
  plainly that the result is pending, and continue with the work that does not
  depend on it. Do not poll CI or a deploy unless the owner asks for that result.
* **Delegate the wait.** If the next step genuinely needs the result — a check the
  owner asked to see, a build whose output decides the next edit — hand the wait
  to a subagent and keep working on independent steps. Collect the result at the
  checkpoint before the step that needs it.
* **Never skip the check.** The rule is about idle round trips, not about
  coverage: a validator, a build or a test whose output decides the next edit
  still runs, and a slow one runs in a subagent rather than not at all.
* **Verify once, narrowly.** Run the smallest check that covers the change and
  rerun only what failed. Do not repeat a passing suite, or widen validation,
  without a concrete reason.

## Output

* Keep responses concise and sectioned: what changed, what was checked, and what
  remains.
* State assumptions and unresolved gaps plainly. Never present an unverified
  claim as verified.
