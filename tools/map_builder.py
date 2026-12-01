"""The atlas map: parties to the Basel Convention, drawn from Natural Earth.

Two committed inputs, no network: the party table extracted from
`UNEP/CHW.17/INF/5` (`data/parties/`) and the Natural Earth 1:110m country
polygons (`data/natural-earth/`, public domain). The projection is
equirectangular and the shapes are rounded to a tenth of a degree: enough to
read a status, not a survey.

A country with no polygon in the 110m dataset (a small island State, the
European Union) is not drawn. It is not dropped: the page lists every such
party, so the map and the table cannot disagree about who is a Party.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import unicodedata

from pathlib import Path

WIDTH, HEIGHT = 1000, 470
LAT_TOP, LAT_BOTTOM = 84.0, -58.0

# The note names States as the depositary does; Natural Earth shortens them.
ALIASES = {
    "bolivia plurinational state of": "bolivia",
    "democratic peoples republic of korea": "north korea",
    "micronesia federated states of": "micronesia",
    "saint kitts and nevis": "st kitts and nevis",
    "saint lucia": "st lucia",
    "saint vincent and the grenadines": "st vincent and the grenadines",
    "united kingdom of great britain and northern ireland": "united kingdom",
    "cabo verde": "cape verde",
    "iran islamic republic of": "iran",
    "lao peoples democratic republic": "laos",
    "republic of moldova": "moldova",
    "state of palestine": "palestine",
    "syrian arab republic": "syria",
    "turkiye": "turkey",
    "united republic of tanzania": "tanzania",
    "venezuela bolivarian republic of": "venezuela",
    "viet nam": "vietnam",
}
NOT_DRAWN = {"european union"}


def normalise(name: str) -> str:
    """Fold a country name to the form both sources can share."""
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    text = text.replace("\u2019", " ").replace("'", " ").lower().replace("&", "and")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def load_parties(root: Path):
    path = root / "data" / "parties" / "basel-convention-1989.csv"
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_geo(root: Path):
    path = root / "data" / "natural-earth" / "ne_110m_admin_0_countries.geojson"
    data = path.read_bytes()
    return json.loads(data), hashlib.sha256(data).hexdigest()


def _index(features):
    """normalised name -> feature, for the names Natural Earth carries."""
    index = {}
    for feature in features:
        properties = feature["properties"]
        for key in ("ADMIN", "NAME", "NAME_LONG"):
            value = properties.get(key)
            if value:
                index.setdefault(normalise(value), feature)
    return index


def _project(lon: float, lat: float):
    x = (lon + 180.0) * WIDTH / 360.0
    y = (LAT_TOP - lat) * HEIGHT / (LAT_TOP - LAT_BOTTOM)
    return x, y


def _path(geometry) -> str:
    polygons = (geometry["coordinates"] if geometry["type"] == "MultiPolygon"
                else [geometry["coordinates"]])
    parts = []
    for polygon in polygons:
        for ring in polygon:
            points = [_project(lon, lat) for lon, lat in ring]
            if len(points) < 3:
                continue
            parts.append("M" + " ".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z")
    return "".join(parts)


def state(parties, geo):
    """What the map draws, what it cannot, and the counts both agree on."""
    index = _index(geo["features"])
    by_name = {}
    for row in parties:
        key = normalise(row["name"])
        by_name[ALIASES.get(key, key)] = row

    drawn, undrawn = {}, []
    for key, row in by_name.items():
        if key in index:
            drawn[row["name"]] = (index[key], row)
        else:
            undrawn.append(row)
    return {"drawn": drawn, "undrawn": undrawn, "index": index}


def svg(parties, geo) -> str:
    layout = state(parties, geo)
    drawn = layout["drawn"]
    labels = {}
    for feature in geo["features"]:
        name = feature["properties"].get("ADMIN") or feature["properties"].get("NAME")
        labels[id(feature)] = name

    shapes = []
    for feature in geo["features"]:
        name = labels[id(feature)]
        row = next((r for r in drawn.values() if r[0] is feature), None)
        if row:
            fill = "#14563c" if row[1]["status"] == "party" else "#8a4b12"
            detail = "Party" if row[1]["status"] == "party" else "Signatory"
            if row[1]["date"]:
                detail += f", {row[1]['date']}"
            title = f"{row[1]['name']} — {detail}"
        else:
            fill = "#e6e2d6"
            title = f"{name} — no recorded act in the note"
        path = _path(feature["geometry"])
        if path:
            shapes.append(f'<path d="{path}" fill="{fill}" data-name="{name}">'
                          f"<title>{title}</title></path>")
    return (f'<svg class="world" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
            f'aria-label="Parties to the Basel Convention, as at 20 January 2025">'
            + "".join(shapes) + "</svg>")


def counts(parties) -> dict:
    parties_only = [row for row in parties if row["status"] == "party"]
    signatories = [row for row in parties if row["status"] == "signatory"]
    return {"rows": len(parties), "parties": len(parties_only),
            "signatories": len(signatories)}
