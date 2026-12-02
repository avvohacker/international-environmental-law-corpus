"""The static atlas published on GitHub Pages.

Rendered from the same units the JSON Lines file holds: no separate reading of
the sources, no network, no clock. Two builds produce the same bytes.
"""

from __future__ import annotations

import hashlib
import html
import re

import corpuslib as lib  # noqa: E402
import map_builder  # noqa: E402

REPO = "https://github.com/avvohacker/international-environmental-law-corpus"

STYLE = """\
:root {
  --ink: #16211c;
  --ink-soft: #4a5a52;
  --paper: #fbfaf6;
  --paper-deep: #f2efe6;
  --line: #d9d4c5;
  --accent: #14563c;
  --accent-soft: #e3ece5;
  --flag: #8a4b12;
  --flag-soft: #f6ecdd;
  --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --serif: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
  --sans: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: var(--sans);
  line-height: 1.55;
  font-size: 16px;
}
a { color: var(--accent); text-decoration-thickness: 1px; text-underline-offset: 2px; }
a:hover { text-decoration-thickness: 2px; }
header.site {
  border-bottom: 1px solid var(--line);
  background: linear-gradient(180deg, #ffffff 0%, var(--paper) 100%);
}
.wrap { max-width: 1080px; margin: 0 auto; padding: 0 24px; }
header.site .wrap { display: flex; flex-wrap: wrap; gap: 12px 28px; align-items: baseline; justify-content: space-between; padding-top: 22px; padding-bottom: 18px; }
.brand { font-family: var(--serif); font-size: 1.35rem; letter-spacing: -0.01em; margin: 0; }
.brand a { color: var(--ink); text-decoration: none; }
nav.site { display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 0.9rem; }
nav.site a { text-decoration: none; color: var(--ink-soft); }
nav.site a:hover, nav.site a[aria-current="page"] { color: var(--accent); }
main { overflow-wrap: anywhere; padding: 40px 0 72px; }
h1 { font-family: var(--serif); font-size: clamp(1.9rem, 4vw, 2.8rem); line-height: 1.15; margin: 0 0 12px; letter-spacing: -0.015em; }
h2 { font-family: var(--serif); font-size: 1.5rem; margin: 44px 0 14px; padding-bottom: 8px; border-bottom: 1px solid var(--line); }
h3 { font-size: 1.05rem; margin: 26px 0 8px; }
p.lede { font-size: 1.12rem; color: var(--ink-soft); max-width: 68ch; }
.crumbs { font-size: 0.85rem; color: var(--ink-soft); margin-bottom: 18px; }
.crumbs a { text-decoration: none; }
.scope { border-left: 3px solid var(--accent); background: var(--accent-soft); padding: 12px 16px; margin: 18px 0 4px; max-width: 78ch; font-size: 0.92rem; color: var(--ink-soft); }
.scope strong { color: var(--ink); }
.stats { display: flex; flex-wrap: wrap; gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 28px 0 8px; }
.stat { background: #fff; padding: 16px 18px; flex: 1 1 150px; }
.stat b { display: block; font-family: var(--serif); font-size: 1.8rem; line-height: 1.1; }
.stat span { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--ink-soft); }
.cards { display: grid; gap: 16px; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); }
.card { background: #fff; border: 1px solid var(--line); border-radius: 4px; padding: 20px 22px; display: flex; flex-direction: column; gap: 10px; }
.card h3 { margin: 0; font-family: var(--serif); font-size: 1.18rem; line-height: 1.3; }
.card h3 a { text-decoration: none; color: var(--ink); }
.card h3 a:hover { color: var(--accent); }
.meta { font-size: 0.82rem; color: var(--ink-soft); display: flex; flex-wrap: wrap; gap: 6px 14px; }
.chip { display: inline-block; font-size: 0.72rem; letter-spacing: 0.06em; text-transform: uppercase; padding: 3px 8px; border-radius: 999px; background: var(--accent-soft); color: var(--accent); }
.chip.flag { background: var(--flag-soft); color: var(--flag); }
.chip.muted { background: var(--paper-deep); color: var(--ink-soft); }
.path { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; counter-reset: step; margin: 20px 0 0; padding: 0; list-style: none; }
.path li { background: #fff; border: 1px solid var(--line); padding: 16px; border-radius: 4px; font-size: 0.92rem; }
.path li::before { counter-increment: step; content: counter(step); display: block; font-family: var(--serif); font-size: 1.3rem; color: var(--accent); margin-bottom: 6px; }
table.record { width: 100%; border-collapse: collapse; font-size: 0.9rem; table-layout: fixed; }
table.record th, table.record td { text-align: left; vertical-align: top; padding: 9px 12px; border-bottom: 1px solid var(--line); overflow-wrap: anywhere; }
table.record th { width: 30%; color: var(--ink-soft); font-weight: 600; }
.toc { columns: 2; column-gap: 32px; font-size: 0.9rem; padding-left: 18px; }
.toc li { break-inside: avoid; margin: 0 0 5px; }
.toc .annex { margin-top: 8px; font-weight: 600; }
article.unit { padding: 16px 0 14px; border-bottom: 1px solid var(--line); scroll-margin-top: 20px; }
article.unit h3 { margin: 0 0 4px; font-family: var(--serif); font-size: 1.3rem; }
article.unit h4 { margin: 18px 0 6px; font-size: 1rem; color: var(--accent); }
article.unit .heading { font-style: italic; color: var(--ink-soft); margin: 0 0 10px; }
article.unit .body { font-family: var(--serif); font-size: 1.02rem; max-width: 74ch; }
article.unit .body p { margin: 0 0 10px; }
article.unit .row { font-size: 0.86rem; color: var(--ink-soft); margin: 0 0 8px; }
article.unit .row code { background: var(--paper-deep); padding: 1px 5px; border-radius: 3px; }
.locator { font-size: 0.8rem; color: var(--ink-soft); }
details.cite { margin-top: 8px; }
details.cite summary { cursor: pointer; font-size: 0.82rem; color: var(--accent); }
details.cite pre { background: var(--paper-deep); border: 1px solid var(--line); padding: 12px; overflow-x: auto; font-size: 0.76rem; line-height: 1.45; white-space: pre-wrap; overflow-wrap: anywhere; }
ul.gaps li { margin-bottom: 8px; max-width: 80ch; }
footer.site { border-top: 1px solid var(--line); padding: 26px 0 40px; font-size: 0.82rem; color: var(--ink-soft); }
footer.site p { max-width: 80ch; }
.world { width: 100%; height: auto; border: 1px solid var(--line); background: #f4f1e7; margin: 18px 0 10px; }
.world path { stroke: #fbfaf6; stroke-width: 0.6; }
.legend { display: flex; flex-wrap: wrap; gap: 8px 22px; font-size: 0.86rem; color: var(--ink-soft); margin: 6px 0 0; }
.legend i { display: inline-block; width: 12px; height: 12px; border-radius: 2px; margin-right: 6px; vertical-align: -1px; }
.search-box { display: flex; gap: 10px; margin: 24px 0; }
.search-box input { flex: 1; padding: 12px 14px; border: 1px solid var(--line); border-radius: 4px; font: inherit; background: #fff; }
.search-box input:focus { outline: 2px solid var(--accent-soft); border-color: var(--accent); }
#results { list-style: none; padding: 0; margin: 0; }
#results li { border-bottom: 1px solid var(--line); padding: 14px 0; }
#results .rl { font-size: 0.78rem; color: var(--ink-soft); text-transform: uppercase; letter-spacing: 0.05em; }
#results .rt { font-family: var(--serif); font-size: 1.08rem; }
#results .rx { font-size: 0.88rem; color: var(--ink-soft); }
#count { font-size: 0.85rem; color: var(--ink-soft); }
@media (max-width: 640px) { .toc { columns: 1; } .wrap { padding: 0 18px; } }
"""

SEARCH_JS = """\
const input = document.getElementById("q");
const results = document.getElementById("results");
const count = document.getElementById("count");
let index = [];

function fold(value) {
  return value.normalize("NFKD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase();
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function search(query) {
  const terms = fold(query).split(/\\s+/).filter(Boolean);
  if (!terms.length) return [];
  const scored = [];
  for (const row of index) {
    let score = 0;
    const label = fold(row.l);
    const body = fold(row.x);
    const title = fold(row.t);
    for (const term of terms) {
      if (label.includes(term)) score += 6;
      if (title.includes(term)) score += 3;
      if (body.includes(term)) score += 1;
      if (!label.includes(term) && !title.includes(term) && !body.includes(term)) { score = -1; break; }
    }
    if (score > 0) scored.push([score, row]);
  }
  scored.sort((a, b) => b[0] - a[0] || a[1].l.localeCompare(b[1].l));
  return scored.slice(0, 40).map((pair) => pair[1]);
}

function render() {
  const query = input.value.trim();
  if (!query) { results.innerHTML = ""; count.textContent = "Type an article, an annex code or a subject."; return; }
  const rows = search(query);
  const url = new URL(location.href);
  url.searchParams.set("q", query);
  history.replaceState(null, "", url);
  count.textContent = rows.length ? rows.length + (rows.length === 1 ? " unit" : " units") : "No unit matches.";
  results.innerHTML = rows.map((row) =>
    '<li><div class="rl">' + escapeHtml(row.t) + ' · ' + escapeHtml(row.k) + '</div>' +
    '<div class="rt"><a href="' + row.u + '">' + escapeHtml(row.l) + '</a></div>' +
    '<div class="rx">' + escapeHtml(row.x) + '</div></li>'
  ).join("");
}

fetch("search-index.json")
  .then((response) => response.json())
  .then((rows) => { index = rows; render(); })
  .catch(() => { count.textContent = "The search index could not be loaded."; });

const requested = new URLSearchParams(location.search).get("q");
if (requested) { input.value = requested; }

input.addEventListener("input", render);
"""


def render_map(entries, geo, geo_sha: str, source) -> str:
    """One section per convention: its map, its counts, its undrawn entries."""

    def table(rows, columns):
        head = "".join(f"<th>{label}</th>" for label in columns.values())
        body = "".join(
            "<tr>" + "".join(f"<td>{esc(row[key] or '—')}</td>" for key in columns) + "</tr>"
            for row in rows)
        return f'<table class="record"><tr>{head}</tr>{body}</table>'

    sections = []
    for entry in entries:
        layout, counts = entry["layout"], entry["counts"]
        rows = list(layout["drawn"].values()) + layout["undrawn"]
        undrawn = sorted(layout["undrawn"], key=lambda row: row["name"])
        drawn_block = f"""<p class="locator">{len(undrawn)} entries have no polygon at this scale and are
not drawn; they are Parties (or signatories) all the same: {', '.join(esc(r['name']) for r in undrawn)}.</p>""" if undrawn else ""
        sections.append(f"""<h2 id="{esc(entry['instrument'])}">{esc(entry['label'])}</h2>
<p>{counts['parties']} Parties and {counts['signatories']} signatories. Hover a country for its status
and the date of the depositary notification.</p>

<div class="legend">
  <span><i style="background:{map_builder.PARTY_FILL}"></i> Party — {counts['parties']}</span>
  <span><i style="background:{map_builder.SIGNATORY_FILL}"></i> Signed, never ratified — {counts['signatories']}</span>
  <span><i style="background:{map_builder.BLANK_FILL}"></i> No recorded act</span>
</div>

{map_builder.svg(layout, geo)}
{drawn_block}
<details class="cite"><summary>Every entry in the note ({len(rows)})</summary>
{table(sorted(rows, key=lambda row: row["name"]),
       {"name": "Name", "status": "Status", "act": "Act", "date": "Date"})}
</details>""")

    body = f"""<div class="wrap">
<p class="crumbs"><a href="index.html">Corpus</a> / Map</p>
<h1>Parties to the three conventions</h1>
<p class="lede">The depositary table behind the chemicals and waste cluster, as the Secretariat published
it: {sum(entry['counts']['parties'] for entry in entries)} party entries across the Basel, Rotterdam and
Stockholm conventions, each with the date of its depositary notification, as at 20 January 2025.</p>

<p class="scope">The corpus holds the <strong>text</strong> of the Basel Convention; for Rotterdam and
Stockholm this is the party table only, and their texts are the next entries in the
<a href="{REPO}/blob/main/ROADMAP.md">roadmap</a>.</p>

{''.join(sections)}

<p class="locator">Source: {esc(source['publisher'])} — <a href="{esc(source['url'])}">UNEP/CHW.17/INF/5</a>,
annex, as at 20 January 2025 (SHA-256 <code>{esc(source['sha256'])}</code>).
Boundaries: Natural Earth 1:110m countries, public domain (SHA-256 <code>{esc(geo_sha)}</code>).
The date is the depositary notification, not the date the convention entered into force for that Party.</p>
</div>"""
    return page("Map — International environmental law corpus", body)


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def paragraphs(text: str) -> str:
    blocks = re.split(r"\n\s*\n", text.strip())
    out = []
    for block in blocks:
        joined = " ".join(line.strip() for line in block.split("\n") if line.strip())
        if joined:
            out.append(f"<p>{esc(joined)}</p>")
    return "\n".join(out)


ASSET_VERSION = hashlib.sha256((STYLE + SEARCH_JS).encode("utf-8")).hexdigest()[:10]


def page(title: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="A citable corpus of international environmental law: instruments, articles, annex points and the official page each was read from.">
<link rel="stylesheet" href="assets/style.css?v={ASSET_VERSION}">
</head>
<body>
<header class="site">
  <div class="wrap">
    <p class="brand"><a href="index.html">International Environmental Law Corpus</a></p>
    <nav class="site">
      <a href="index.html">Corpus</a>
      <a href="search.html">Search</a>
      <a href="map.html">Map</a>
      <a href="{REPO}/blob/main/INDEX.md">Index (Markdown)</a>
      <a href="{REPO}/blob/main/build/units.jsonl">Units (JSONL)</a>
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site">
  <div class="wrap">
    <p><strong>All rights reserved.</strong> The texts reproduced here remain under the rights of their
    publishers; see the instrument record for the conditions recorded at acquisition. This atlas is a
    view of the corpus, generated by <code>tools/build.py</code> from the committed records and reference
    texts. It states no legal opinion.</p>
  </div>
</footer>
</body>
</html>
"""


def render_index(instruments, versions_units, stats) -> str:
    cards = []
    for record in instruments:
        versions = versions_units.get(record["id"], [])
        units = sum(len(units) for _, units, _ in versions)
        eif = record["entry_into_force"]["general"]["date"]
        status_class = "chip" if record["status"] == "in_force" else "chip flag"
        chips = [f'<span class="{status_class}">{esc(record["status"].replace("_", " "))}</span>',
                 f'<span class="chip muted">{esc(record["instrument_type"])}</span>']
        if not versions:
            chips.append('<span class="chip flag">no text stored</span>')
        cards.append(f"""<div class="card">
  <h3><a href="instrument-{esc(record['id'])}.html">{esc(record['title']['official'])}</a></h3>
  <div class="meta">{''.join(chips)}</div>
  <div class="meta"><span>Adopted {esc(record['dates'].get('adopted') or '—')}</span>
  <span>In force {esc(eif or '—')}</span>
  <span>{units} units</span><span>{esc(', '.join(record['languages']['stored']) or '—')}</span></div>
  <p class="meta">{esc(record['title']['short'])} — {esc(record['subjects'][0].replace('-', ' '))}. {len(record['gaps'])} declared gap{'s' if len(record['gaps']) != 1 else ''}.</p>
</div>""")

    body = f"""<div class="wrap">
<h1>International environmental law, cited to the page it came from</h1>
<p class="lede">A corpus of treaties, protocols, amendments and decisions of the conferences of the
parties, cut into addressable units: an article, a paragraph, an annex point. Every unit is an exact
slice of a committed reference text, and every unit carries the official page it was read from.</p>

<p class="scope">Today the corpus covers one family, the <strong>Basel Convention</strong> on hazardous
wastes: the Convention and its annexes, the Liability and Compensation Protocol, the Ban Amendment and
two decisions of the Conference of the Parties. That is a complete pathway, not the whole field.
The <a href="{REPO}/blob/main/ROADMAP.md">roadmap</a> says which instruments come next, in what order,
and what documenting each of them requires.</p>

<div class="stats">
  <div class="stat"><b>{stats['instruments']}</b><span>instruments</span></div>
  <div class="stat"><b>{stats['units']}</b><span>citable units</span></div>
  <div class="stat"><b>{stats['versions']}</b><span>versions with text</span></div>
  <div class="stat"><b>{stats['stored_originals']}</b><span>stored originals</span></div>
</div>

<h2>How to read it</h2>
<ol class="path">
  <li><strong>Index.</strong> Every instrument by title, alias, subject and identifier: <a href="{REPO}/blob/main/INDEX.md">INDEX.md</a>.</li>
  <li><strong>Instrument.</strong> The record, its status, its relations and its gaps.</li>
  <li><strong>Unit.</strong> An article, a paragraph or an annex point, with its own address.</li>
  <li><strong>Source.</strong> The official page, the printed page, the hash of the text it was read from.</li>
</ol>

<h2>Instruments</h2>
<div class="cards">{''.join(cards)}</div>

<h2>Search</h2>
<p>The <a href="search.html">search page</a> queries every unit of every stored version by label and
text. The same index is committed as <a href="{REPO}/blob/main/build/units.jsonl">JSON Lines</a>, one unit per line.</p>

<h2>What this corpus does not hold</h2>
<p>Each record publishes its own gaps with the reason. They are collected in the
<a href="{REPO}/blob/main/INDEX.md">index</a>; they are not failures of the build but answers of the corpus:
a party-by-party entry into force that the Secretariat's client-side table did not expose, a note
that the text layer could not separate from the body, an annex printed without its list.</p>
</div>"""
    return page("International environmental law corpus", body)


def render_instrument(record, versions, titles, map_note: str = "") -> str:
    has_text = bool(versions)

    rows = [
        ("Official title", record["title"]["official"]),
        ("Aliases", ", ".join(record["aliases"])),
        ("Subjects", ", ".join(record["subjects"])),
        ("Legal form", f"{record['legal_form']['qualification']} — {record['legal_form']['rationale']}"),
        ("Binding status", record["binding_status"]),
        ("Status", f"{record['status'].replace('_', ' ')} — {record.get('status_note', '')}"),
        ("Adopted", record["dates"].get("adopted") or "—"),
        ("Opened for signature", record["dates"].get("opened_for_signature") or "—"),
        ("Entered into force (general)", record["entry_into_force"]["general"]["date"] or "—"),
        ("General rule", record["entry_into_force"]["general"]["rule"]),
        ("Per-Party rule", record["entry_into_force"]["per_party"]["rule"]
         + ("" if record["entry_into_force"]["per_party"]["captured"] else " (not captured)")),
        ("Authentic languages", ", ".join(record["languages"]["authentic"]) or "—"),
        ("Stored languages", ", ".join(record["languages"]["stored"]) or "—"),
        ("Rights", f"{record['rights']['status']} — {record['rights']['note']}"),
        ("Verification", record["verification"]["level"]),
        ("Verified on", record["dates"]["verified_on"]),
    ]
    record_table = "\n".join(
        f"<tr><th>{esc(label)}</th><td>{esc(value)}</td></tr>" for label, value in rows)

    relations = ""
    if record["relations"]:
        items = "".join(
            f'<li><code>{esc(relation["relation"])}</code> → '
            f'<a href="instrument-{esc(relation["id"])}.html">{esc(titles.get(relation["id"], relation["id"]))}</a>'
            + (f' — {esc(relation["note"])}' if relation.get("note") else "") + "</li>"
            for relation in record["relations"])
        relations = f'<h2>Relations</h2><ul>{items}</ul>'

    sections = []
    tab = []
    for version, units, text in versions:
        text_sha = lib.sha256_text(text)
        toc = []
        unit_html = []
        for unit in units:
            if unit["kind"] in {"preamble", "article", "annex"}:
                css = ' class="annex"' if unit["kind"] == "annex" else ""
                toc.append(f'<li{css}><a href="#{esc(unit["anchor"])}">{esc(unit["label"])}</a></li>')
        for unit in units:
            tag = "h3" if unit["kind"] in {"preamble", "article", "annex"} else "h4"
            heading = f'<p class="heading">{esc(unit["heading"])}</p>' if unit.get("heading") else ""
            table_html = ""
            if unit.get("table"):
                table = unit["table"]
                table_html = (f'<p class="row">Table — {esc(" | ".join(table["headers"]))} '
                              f'<span class="meta">(headers: {esc(table["headers_source"])})</span><br>'
                              f'row: {esc(" | ".join(table["row"]))}</p>')
            children = any(child["parent_id"] == unit["unit_id"] for child in units)
            if unit["kind"] in {"article", "annex"} and children:
                body_html = ('<p class="row">Rendered through the units below; this unit\'s own text is the '
                             'whole ' + esc(unit["kind"]) + ' and is carried in the JSON Lines file.</p>')
            else:
                body_html = f'<div class="body">{paragraphs(unit["text"])}</div>'
            references = ""
            if unit["references"]:
                links = ", ".join(
                    f'<a href="#{esc(next(u["anchor"] for u in units if u["unit_id"] == ref))}">'
                    f'{esc(ref.split("--")[-1])}</a>'
                    for ref in unit["references"] if any(u["unit_id"] == ref for u in units))
                references = f'<p class="locator">Refers to: {links}</p>' if links else ""
            locator = unit["locator"]
            printed = locator.get("printed_page")
            cite = lib.format_citation(lib.citation_path_free(record, version, unit, text_sha))
            unit_html.append(f"""<article class="unit" id="{esc(unit['anchor'])}">
<{tag}>{esc(unit['label'])}</{tag}>
{heading}
{table_html}
{body_html}
{references}
<p class="locator"><a href="{esc(locator['url'])}">Official source, page {locator['pdf_page']}</a>
{('· printed page ' + esc(printed)) if printed else ''}
· <code>{esc(unit['unit_id'])}</code></p>
<details class="cite"><summary>Cite this unit</summary><pre>{esc(cite)}</pre></details>
</article>""")
        tab.append(f'<li><a href="#version-{esc(version["id"])}">{esc(version["id"])}</a></li>')
        sections.append(f"""<section id="version-{esc(version['id'])}">
<h2>Text — {esc(version['label'])}</h2>
<p class="meta"><span>Version <code>{esc(version['id'])}</code></span>
<span>{esc(version.get('publication', ''))}</span>
<span>Authenticity: {esc(version.get('authenticity', {}).get('status', 'not stated'))}</span></p>
<p class="locator">{esc(version.get('extraction', {}).get('note', ''))}</p>
<ul class="toc">{''.join(toc)}</ul>
{''.join(unit_html)}
</section>""")

    if not has_text:
        sections.append("""<section><h2>Text</h2><p>No text is stored for this instrument. The record
below states what is missing and why.</p></section>""")

    gaps = "".join(f"<li>{esc(gap)}</li>" for gap in record["gaps"])
    sources = "".join(
        f'<tr><td><code>{esc(source["id"])}</code></td><td>{esc(source["publisher"])}</td>'
        f'<td><a href="{esc(source["url"])}">{esc(source["url"])}</a></td>'
        f'<td>{esc(source["accessed"])}</td><td><code>{esc(source["sha256"] or "—")}</code></td></tr>'
        for source in record["sources"])
    checks = "".join(f"<li><strong>{esc(check['check'])}</strong> — {esc(check['result'])} "
                     f"<span class='meta'>{esc(check.get('date', ''))}</span></li>"
                     for check in record["verification"]["checks"])

    body = f"""<div class="wrap">
<p class="crumbs"><a href="index.html">Corpus</a> / {esc(record['title']['short'])}</p>
<h1>{esc(record['title']['official'])}</h1>
<p class="lede">{esc(record['title']['short'])} · {esc(record['instrument_type'])} ·
{esc(record['status'].replace('_', ' '))} · verified {esc(record['dates']['verified_on'])}</p>

<h2>Record</h2>
<table class="record">{record_table}</table>
{map_note}
{relations}

<h2>Checks recorded at verification</h2>
<ul>{checks}</ul>

{''.join(sections)}

<h2>Gaps</h2>
<p>These are answers, not defects: what the corpus does not hold, and why.</p>
<ul class="gaps">{gaps}</ul>

<h2>Sources</h2>
<table class="record">
<tr><th>Source</th><th>Publisher</th><th>Address</th><th>Accessed</th><th>SHA-256</th></tr>
{sources}
</table>
</div>"""
    return page(record["title"]["official"] + " — International environmental law corpus", body)


def render_search() -> str:
    body = f"""<div class="wrap">
<h1>Search every unit</h1>
<p class="lede">Type an article number, an annex code, a word of a provision or a subject.
Results are units, and each one links to the instrument page at that unit's anchor.</p>
<div class="search-box"><input id="q" type="search" placeholder="Article 25, Annex I Y10, hazardous wastes…" autofocus aria-label="Search units"></div>
<p id="count">Loading the index…</p>
<ul id="results"></ul>
</div>
<script src="assets/search.js?v={ASSET_VERSION}"></script>"""
    return page("Search — International environmental law corpus", body)


def render_site(root, instruments, versions_units, stats, titles, map_target=None) -> dict:
    outputs = {}
    outputs[root / "site" / "index.html"] = render_index(instruments, versions_units, stats)
    outputs[root / "site" / "search.html"] = render_search()
    outputs[root / "site" / "assets" / "style.css"] = STYLE
    outputs[root / "site" / "assets" / "search.js"] = SEARCH_JS

    rows = []
    for record in instruments:
        outputs[root / "site" / f"instrument-{record['id']}.html"] = \
            render_instrument(record, versions_units.get(record["id"], []), titles,
                              map_target[1] if map_target and map_target[0] == record["id"] else "")
        for version, units, text in versions_units.get(record["id"], []):
            for unit in units:
                excerpt = re.sub(r"\s+", " ", unit["text"]).strip()
                if len(excerpt) > 220:
                    excerpt = excerpt[:217].rstrip() + "…"
                rows.append({
                    "i": record["id"],
                    "t": record["title"]["short"],
                    "l": unit["label"],
                    "k": unit["kind"],
                    "u": f"instrument-{record['id']}.html#{unit['anchor']}",
                    "x": excerpt,
                })
    rows.sort(key=lambda row: (row["i"], row["u"]))
    outputs[root / "site" / "search-index.json"] = lib.json_text(rows)
    return outputs
