const input = document.getElementById("q");
const results = document.getElementById("results");
const count = document.getElementById("count");
let index = [];

function fold(value) {
  return value.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function search(query) {
  const terms = fold(query).split(/\s+/).filter(Boolean);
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
