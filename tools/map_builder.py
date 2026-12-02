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
import html
import json
import re
import unicodedata

from pathlib import Path

# The three conventions of UNEP/CHW.17/INF/5, in the note's own column order.
INSTRUMENTS = (
    ("basel-convention-1989", "Basel Convention (1989)"),
    ("rotterdam-convention-1998", "Rotterdam Convention (1998)"),
    ("stockholm-convention-2001", "Stockholm Convention (2001)"),
)

WIDTH, HEIGHT = 1000, 470
LAT_TOP, LAT_BOTTOM = 84.0, -58.0

PARTY_FILL = "#14563c"      # in force for that State
SIGNATORY_FILL = "#8aa891"  # signed, never ratified: between Party and nothing
BLANK_FILL = "#e6e2d6"      # no recorded act in the note

# The note names States as the depositary does; Natural Earth shortens them.
# Only for names that have a polygon: a small State without one is listed on the
# page, not aliased here (the build fails on an alias that names no polygon).
ALIASES = {
    "bolivia plurinational state of": "bolivia",
    "democratic peoples republic of korea": "north korea",
    "iran islamic republic of": "iran",
    "lao peoples democratic republic": "laos",
    "republic of moldova": "moldova",
    "state of palestine": "palestine",
    "syrian arab republic": "syria",
    "turkiye": "turkey",
    "united kingdom of great britain and northern ireland": "united kingdom",
    "united republic of tanzania": "tanzania",
    "venezuela bolivarian republic of": "venezuela",
    "viet nam": "vietnam",
}


def normalise(name: str) -> str:
    """Fold a country name to the form both sources can share."""
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    text = text.replace("\u2019", " ").replace("'", " ").lower().replace("&", "and")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def load_parties(root: Path, instrument: str):
    path = root / "data" / "parties" / f"{instrument}.csv"
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_geo(root: Path):
    path = root / "data" / "natural-earth" / "ne_110m_admin_0_countries.geojson"
    data = path.read_bytes()
    return json.loads(data), hashlib.sha256(data).hexdigest()


def index(geo) -> dict:
    """normalised name -> feature, for the names Natural Earth carries."""
    by_name = {}
    for feature in geo["features"]:
        properties = feature["properties"]
        # ADMIN is the short name; NAME_LONG carries the formal one the note
        # uses for Russia, the Republic of Korea and Brunei Darussalam.
        for key in ("ADMIN", "NAME", "NAME_LONG"):
            value = properties.get(key)
            if value:
                by_name.setdefault(normalise(value), feature)
    return by_name


def state(parties, geo) -> dict:
    """The polygons this table draws, and the entries that have none.

    `drawn` is keyed by the polygon's identity, so two rows claiming the same
    country cannot quietly collapse into one: the build counts them.
    """
    by_name = index(geo)
    drawn, undrawn = {}, []
    for row in parties:
        key = normalise(row["name"])
        feature = by_name.get(ALIASES.get(key, key))
        if feature is None:
            undrawn.append(row)
        else:
            drawn[id(feature)] = row
    return {"drawn": drawn, "undrawn": undrawn}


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


def svg(layout, geo) -> str:
    drawn = layout["drawn"]
    shapes = []
    for feature in geo["features"]:
        name = feature["properties"].get("ADMIN") or feature["properties"].get("NAME")
        row = drawn.get(id(feature))
        if row is None:
            fill = BLANK_FILL
            title = f"{name} — no recorded act in the note"
        elif row["status"] == "party":
            fill = PARTY_FILL
            title = f"{row['name']} — Party" + (f", {row['date']}" if row["date"] else "")
        else:
            fill = SIGNATORY_FILL
            title = f"{row['name']} — signed, not yet a Party"
        path = _path(feature["geometry"])
        if path:
            shapes.append(f'<path d="{path}" fill="{fill}" data-name="{html.escape(name)}">'
                          f"<title>{html.escape(title)}</title></path>")
    return (f'<svg class="world" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
            f'aria-label="Parties to the Basel Convention, as at 20 January 2025">'
            + "".join(shapes) + "</svg>")


def counts(parties) -> dict:
    parties_only = [row for row in parties if row["status"] == "party"]
    signatories = [row for row in parties if row["status"] == "signatory"]
    return {"rows": len(parties), "parties": len(parties_only),
            "signatories": len(signatories)}
