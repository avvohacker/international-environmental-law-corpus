# Akoma Ntoso as an option

Akoma Ntoso (AKN) is the OASIS legal-document standard that gives a provision a
stable `eId`, a typed place in a hierarchy, and a metadata block that names the
work, the expression, the manifestation and the source. It is the right shape for a
document whose structure is richer than "article → paragraph": alternative
branches, nested lists, tables with merged cells, two editions of one act.

It is an **option** here, not the storage format. This note says what the corpus
already carries for it, what an export would still need, and why the repository
does not ship one yet.

## What the units already carry

| AKN needs | The corpus has |
|---|---|
| A stable identifier per provision | `unit_id`, e.g. `basel-convention-1989--2025-revised--a25-p1`, and `anchor`, e.g. `article-25-paragraph-1` |
| A hierarchy | `kind` (`preamble`, `article`, `paragraph`, `annex`, `annex-entry`, `annex-section`) and `parent_id` |
| The official number or label | `label`, e.g. `Article 4A`, `Annex I, Y10` |
| The heading | `heading`, taken from the printing |
| The text, exactly | `text`, a byte-exact slice of the reference text |
| The language | `language`, with `languages.authentic` and `languages.stored` on the record |
| The source and the page | `source_id`, `source_url`, `locator.url` with `#page=N`, `locator.printed_page` |
| Provenance of the bytes | the SHA-256 of the reference text in every citation and in `pages.json` |
| Editorial versus printed structure | `table.headers_source` is `printed` or `editorial`; `authenticity.status` marks a publication for information |

A mapping that would follow from this, for the Convention:

```xml
<act xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0" name="basel-convention-1989">
  <meta>
    <identification source="#sbc">
      <FRBRWork>
        <FRBRthis value="/akn/eu/un/act/1989-03-22/basel-convention/!main"/>
        <FRBRuri value="/akn/eu/un/act/1989-03-22/basel-convention"/>
        <FRBRdate date="1989-03-22" name="adoption"/>
      </FRBRWork>
      <FRBRExpression>
        <FRBRthis value="/akn/eu/un/act/1989-03-22/basel-convention/eng@2025-revised/!main"/>
        <FRBRlanguage language="eng"/>
        <FRBRdate date="2026-10" name="manifestation"/>
      </FRBRExpression>
    </identification>
  </meta>
  <body>
    <article eId="art_25">
      <num>Article 25</num>
      <heading>Entry into Force</heading>
      <paragraph eId="art_25__para_1">
        <num>1.</num>
        <content><p>This Convention shall enter into force on the ninetieth day …</p></content>
      </paragraph>
    </article>
  </body>
  <attachments>
    <attachment eId="annex_I">
      <num>Annex I</num>
      <heading>Categories of wastes to be controlled</heading>
      <content>
        <table>
          <tr><th>Code</th><th>Category</th></tr>
          <tr><td>Y10</td><td>Waste substances and articles …</td></tr>
        </table>
      </content>
    </attachment>
  </attachments>
</act>
```

The `eId` values above are a proposal, not a claim: `art_25__para_1` follows the
AKN4UN convention this family uses elsewhere, and the FRBR URI would have to be
decided once for the whole corpus rather than per document.

## What an export would still need

1. **The AKN 3.0 schema, vendored and pinned.** Validating against whatever a URL
   serves that day is not a check. The tax corpus vendors the XSD under
   `vendor/akn/` and validates every committed document against it; the same
   would be needed here before an export could be called conformant.
2. **A FRBR decision.** The work/expression URIs must be stable, unique and
   documented. They are not derivable from the present record without a choice
   that belongs to the owner.
3. **A projection, not a second reading.** The export must be generated from
   `units.jsonl`, with one unit mapping to one element, and a test that reads the
   XML back and compares it with the units — the same rule that governs `views/`
   and `site/`.
4. **A decision about apparatus.** Footnotes that the text layer could not
   separate (see every version's `extraction.note`) would need `authorialNote`
   anchors that the current extraction cannot provide. An export that quietly
   dropped them would be less faithful than the JSON Lines it came from.

## Why it is not emitted yet

An AKN file that no schema has validated would be a claim without the bytes, which
is the failure mode this repository exists to prevent. The option is kept open by
the data model — identifiers, hierarchy, labels, language, source and hash are all
present — and by this note, which states what is missing. When the schema is
vendored and the FRBR decision is taken, the export belongs in `tools/export_akn.py`
and its conformance check in `make check`, beside the checks that already hold the
JSON Lines to its text.
