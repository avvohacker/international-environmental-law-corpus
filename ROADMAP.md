# Roadmap

How this corpus gets from one treaty family to the whole of international
environmental law, in what order, and what "covered" means at each step.

The order is not alphabetical and not by subject taste: it follows what makes the
next instrument cheap and checkable, and it starts from the treaties whose
official text and depositary table are already in the same publishing system as
the ones here.

## Where the corpus stands

| | |
|---|---|
| Instruments recorded | 5 (Basel Convention, Liability Protocol, Ban Amendment, two Conference decisions) |
| With a committed reference text | 4, all English |
| Citable units | 410 |
| Party tables | 3 — Basel (191 Parties), Rotterdam (166), Stockholm (186), as at 20 January 2025 |
| Stored originals | 3, each with URL, date, bytes, SHA-256 and a rights note |
| Declared gaps | published per record, not summarised away |

One family, one language, one Secretariat. That is a complete pathway through the
four steps — index, instrument, unit, source — and it is not a coverage of
international environmental law. The instruments below are what it would take to
call it one.

## What "covered" means here

An instrument is covered when all of the following exist, and not before:

1. **A record** in `catalog/instruments/`, validated against the schema, with its
   legal form, status, relation to the other instruments, rights and gaps.
2. **A committed reference text** in `corpus/<id>/versions/<version>/text/`, with
   the hash of the original and the page of every unit.
3. **Units**: every article, paragraph and annex point addressable, each a
   byte-exact slice of that text, with its label, anchor and locator.
4. **A party table**, read from the depositary's own table, checked against that
   table's own total, published as a map and as a CSV.
5. **Declared gaps** for whatever the sources do not give — a scan without a text
   layer, an annex printed without its list, a per-Party date the depositary did
   not publish.

An instrument whose text is a scan, or whose parties are only on a client-side
page, can still be recorded: it is covered as far as the bytes allow, and the rest
is a gap with a reason. What is never done is filling the gap by analogy.

## Phase 1 — the rest of the chemicals and waste cluster

The three conventions now on the map share one Secretariat, one site and one
status note, which is why the party tables for Rotterdam and Stockholm were
already available. Their texts are the next entries.

- **Rotterdam Convention** (1998) — prior informed consent for hazardous
  chemicals and pesticides in international trade.
- **Stockholm Convention** (2001) — persistent organic pollutants, with its
  annexes listing substances and exemptions.
- **Minamata Convention** (2013) — mercury, with its annexes.
- The **Basel Protocol** and **Ban Amendment** already recorded get their own
  party tables once the depositary publishes them in a form that can be read.

Why first: three treaties in force, one regime, the same publishers, and a party
table already extracted for two of them. It closes the cluster the atlas already
half-draws.

## Phase 2 — the Rio conventions

- **UNFCCC** (1992) and the **Paris Agreement** (2015), with the **Kyoto
  Protocol** recorded as a separate instrument with its own status.
- **Convention on Biological Diversity** (1992), with the **Cartagena Protocol**
  (2000) and the **Nagoya Protocol** (2010).
- **UNCCD** (1994) — desertification.

Why second: these are the treaties with near-universal membership and the largest
citation load; their COP decisions are the reason the corpus already treats
decisions as instruments.

## Phase 3 — species, sites and habitat

- **CITES** (1973), with its three appendices as the annex lists.
- **Ramsar** (1971) and its list of wetlands.
- **Convention on Migratory Species** (1979) and its memoranda.
- **World Heritage Convention** (1972), for the natural-criteria provisions.

These are cheap in text and expensive in annexes: the appendices and lists change
at every meeting, so each version is its own record version.

## Phase 4 — the regional layer

- **UNECE**: Aarhus (1998), Espoo (1991) and its protocol, Helsinki water (1992),
  industrial accidents (1992).
- **UNEP regional seas**: Barcelona, OSPAR, Abidjan, Cartagena — conventions and
  their protocols, one region at a time.
- **EU law** is a separate legal order with its own citation practice; it gets its
  own track after the treaty layer, not mixed into it.

## Phase 5 — the ocean and the new instruments

- **BBNJ** (2023) — marine biodiversity beyond national jurisdiction.
- The **plastics treaty** once adopted, and the **ISA** mining regulations as
  instruments rather than treaties.
- Advisory opinions and ITLOS findings as documents, cited as documents.

## Phase 6 — decisions, guidelines and standards

The corpus already holds two Conference decisions. The rest of the layer —
guidelines, technical annexes, standards adopted by the parties — enters as
instruments of type `decision`, with the same rule: a committed text and a
locator, or a declared gap.

## Cross-cutting work, in parallel with every phase

- **Authentic languages.** Arabic, Chinese, French, Russian and Spanish for the
  core treaties. Translations stay in their own field: `authenticity` says which
  is authentic, and a translation is never quoted as the treaty.
- **Depositary data.** Reservations, objections and declarations, and per-Party
  entry-into-force dates. The status note gives the deposit date; the
  entry-into-force date needs the depositary notifications, which is a separate
  acquisition.
- **A map for every instrument with a party table**, on the same 1:110m base, with
  the same rule: an entry without a polygon is listed beside the map, never
  dropped.
- **Consolidated versus as-adopted texts.** A consolidated text answers "what does
  it say now"; the as-adopted text answers "what was agreed". Both are versions of
  the same instrument, never one presented as the other.

## Out of scope

- Case law, national transposition and administrative practice: linked where
  useful, never asserted as part of the corpus.
- Commentary, summaries and restatements: if there is no official text with a
  hash, there is no unit.

## How progress is reported

Every phase ends the same way: `make check`, `make test`, the build report, the
updated `INDEX.md` and site counts, and each new record's own declared gaps. A
phase that adds instruments without those is not done.
