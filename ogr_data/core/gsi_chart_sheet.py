# SPDX-License-Identifier: AGPL-3.0-or-later
"""The whole sheet of a digitized GSI chart: where each element of the original goes (spec 034).

Spec 022 digitized the grid of each chart (columns, rows, isolines) in a
frame (u, v) = [0, 1]². Spec 034 draws the rest of the original around
it: title, instructions, axis labels, column headers, the structures or
types with their sketches, notes, legend and source. Their places were
measured on the same originals as the grid and are kept as data, in the
``sheet`` section of each ``gsi_digitized_<chart>.json``, in the same
frame: u < 0 is left of the grid, v < 0 above it, and one unit of u is the
grid width, one unit of v its height (``grid_aspect`` = width / height).

No Qt here: the window asks this module what to draw and where.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from . import gsi_charts

# a box may touch another one, never overlap it by more than this (u, v units)
_TOLERANCE = 1e-6


@dataclass(frozen=True)
class Box:
    """A rectangle in the chart frame: u to the right, v downwards."""

    u0: float
    v0: float
    u1: float
    v1: float

    @property
    def width(self) -> float:
        return self.u1 - self.u0

    @property
    def height(self) -> float:
        return self.v1 - self.v0

    def overlaps(self, other: Box) -> bool:
        return (
            min(self.u1, other.u1) - max(self.u0, other.u0) > _TOLERANCE
            and min(self.v1, other.v1) - max(self.v0, other.v0) > _TOLERANCE
        )

    def inside(self, other: Box) -> bool:
        return (
            self.u0 >= other.u0 - _TOLERANCE
            and self.v0 >= other.v0 - _TOLERANCE
            and self.u1 <= other.u1 + _TOLERANCE
            and self.v1 <= other.v1 + _TOLERANCE
        )


GRID = Box(0.0, 0.0, 1.0, 1.0)


@dataclass(frozen=True)
class Sheet:
    """The layout of one chart, as measured on its original."""

    chart_id: str
    grid_aspect: float  # grid width / grid height in the original
    extent: Box  # the whole sheet
    boxes: dict[str, Box]
    vertical: frozenset[str]  # boxes whose text reads bottom to top (rotated 90°)
    framed: frozenset[str]  # boxes drawn with a frame round them (the note of flysch)
    left: frozenset[str]  # texts that read from the left where others of their role are centred
    bold: frozenset[str]  # texts set wholly in bold in the original (the axis labels of the heterogeneous chart)
    rules: tuple[tuple[float, float, float, float], ...]  # straight lines of the original's frame
    # between types: {"from": "sketch.C", "to": "sketch.F", "path": [[u, v], ...]}, the path measured
    # on the original (spec 034: in the column of types, not on the grid)
    arrows: tuple[dict[str, Any], ...] = field(default_factory=tuple)


def _box(values: list[float]) -> Box:
    u0, v0, u1, v1 = (float(x) for x in values)
    return Box(u0, v0, u1, v1)


@lru_cache(maxsize=None)
def sheet(chart_id: str) -> Sheet:
    data: dict[str, Any] = gsi_charts.chart(chart_id)["sheet"]
    return Sheet(
        chart_id=chart_id,
        grid_aspect=float(data["grid_aspect"]),
        extent=_box(data["extent"]),
        boxes={key: _box(value) for key, value in data["boxes"].items()},
        vertical=frozenset(data.get("vertical", [])),
        framed=frozenset(data.get("framed", [])),
        left=frozenset(data.get("left", [])),
        bold=frozenset(data.get("bold", [])),
        rules=tuple(tuple(float(x) for x in r) for r in data.get("rules", [])),  # type: ignore[misc]
        arrows=tuple(dict(a) for a in data.get("arrows", [])),
    )


SHEET_CHARTS: tuple[str, ...] = tuple(c for c in gsi_charts.CHART_IDS if "sheet" in gsi_charts.chart(c))


def problems(chart_id: str) -> list[str]:
    """What is wrong with a layout: boxes outside the sheet, on the grid, or on each other."""

    s = sheet(chart_id)
    out: list[str] = []
    if not GRID.inside(s.extent):
        out.append("the grid is not inside the sheet")
    keys = list(s.boxes)
    for key in keys:
        box = s.boxes[key]
        if box.width <= 0 or box.height <= 0:
            out.append(f"{key}: empty box")
        if not box.inside(s.extent):
            out.append(f"{key}: outside the sheet")
        if box.overlaps(GRID):
            out.append(f"{key}: on the grid")
    for i, a in enumerate(keys):
        for b in keys[i + 1 :]:
            if s.boxes[a].overlaps(s.boxes[b]):
                out.append(f"{a} overlaps {b}")
    for key in s.vertical | s.framed | s.left | s.bold:
        if key not in s.boxes:
            out.append(f"{key}: vertical, framed, left or bold but no box")
    for arrow in s.arrows:
        for end in (arrow.get("from"), arrow.get("to")):
            if end not in s.boxes:
                out.append(f"arrow end {end}: no box")
    return out


# ------------------------------------------------------------------ texts

# Each text of the chart has a role; the window gives every text of a role
# the same size, as the original does (spec 034, plan: «Tamaño de letra»).
ROLES: tuple[str, ...] = ("title", "body", "axis", "column", "type", "note", "legend", "source")
STYLES: tuple[str, ...] = ("", "bold", "underline", "italic")

_ROLE_OF = {
    "title": "title",
    "instructions": "body",
    "columns_header": "axis",
    "rows_header": "axis",
    "columns_arrow": "axis",
    "rows_arrow": "axis",
    "box_note": "note",
    "side_note": "note",
    "legend": "legend",
    "source": "source",
}
# the arrows drawn beside an axis label in the original, and where they point
_ARROW_OF = {"columns_arrow": "right", "rows_arrow": "down", "side_note": "up"}
# «A.», «TYPE I.», «TIPO IX.»: the prefix of each type in the descriptions of flysch and the heterogeneous chart
_TYPE_PREFIX = re.compile(r"^((?:TYPE|TIPO)\s+)?([IVX]+|[A-H])\.")


@dataclass(frozen=True)
class Run:
    text: str
    style: str = ""  # one of STYLES


@dataclass(frozen=True)
class SheetText:
    """One text of the chart, in its box of the layout."""

    key: str  # the box (``legend#n`` for the n-th line of the legend)
    role: str  # one of ROLES
    runs: tuple[Run, ...]
    box: Box
    vertical: bool  # reads bottom to top
    arrow: str | None = None  # "right", "down" or "up": the arrow drawn after the text
    symbol: str | None = None  # legend only: "arrow" or "na"
    align: str = ""  # "left" where the role is otherwise centred (spec 034, change after T19)

    @property
    def text(self) -> str:
        return "".join(r.text for r in self.runs)


def _emphasized(text: str, emphasis: str, style: str) -> tuple[Run, ...]:
    if not emphasis or emphasis not in text or style not in STYLES:
        return (Run(text),)
    before, after = text.split(emphasis, 1)
    return tuple(r for r in (Run(before), Run(emphasis, style), Run(after)) if r.text)


def _type_pieces(description: str) -> dict[str, tuple[Run, ...]]:
    """«A. Thick bedded… | B. Sandstone…» -> {"A": (Run("A.", bold), Run(" Thick bedded…")), …}."""

    out: dict[str, tuple[Run, ...]] = {}
    for piece in description.split(" | "):
        match = _TYPE_PREFIX.match(piece)
        if match is None:
            raise ValueError(f"type description without its prefix: {piece[:40]!r}")
        out[match.group(2)] = (Run(match.group(0), "bold"), Run(piece[match.end() :]))
    return out


def sheet_texts(chart_id: str, lang: str = "en") -> list[SheetText]:
    """Every text of the chart in ``lang``, each in its box, taken only from the chart data.

    The texts are those of the original chart (Hoek and Marinos 2000; Marinos
    and Hoek 2001; V. Marinos 2007/2014): title, instructions with their
    emphasis, axis labels, columns, structures or types, notes, legend and
    source. The window draws them; nothing is written here that is not in
    ``i18n.<lang>`` of the chart (spec 034, fidelity requirement).
    """

    s = sheet(chart_id)
    t = gsi_charts.texts(chart_id, lang)
    tx = t["texts"]
    boxes = s.boxes
    out: list[SheetText] = []

    def add(key: str, runs: tuple[Run, ...], role: str | None = None, *, box: str | None = None, symbol: str | None = None) -> None:
        name = box or key
        if name not in boxes or not "".join(r.text for r in runs):
            return
        if name in s.bold:
            runs = tuple(Run(r.text, r.style or "bold") for r in runs)
        out.append(
            SheetText(
                key=key,
                role=role or _ROLE_OF[name],
                runs=runs,
                box=boxes[name],
                vertical=name in s.vertical,
                arrow=_ARROW_OF.get(name) if role != "legend" else None,
                symbol=symbol,
                align="left" if name in s.left else "",
            )
        )

    add("title", (Run(t["title"]),))
    add("instructions", _emphasized(tx.get("instructions", ""), tx.get("emphasis") or "", tx.get("emphasis_style") or ""))
    for key, value in (tx.get("axis_labels") or {}).items():
        if value:
            add(key, (Run(value),))
    data = gsi_charts.chart(chart_id)
    has_types = bool(gsi_charts.chart_types(chart_id))
    for col in data["columns"]:
        c = t["columns"][col["key"]]
        if chart_id == "flysch_2000":
            # flysch writes «VERY GOOD - Very rough, …» on one line
            runs: tuple[Run, ...] = (Run(c["label"]), Run(" - " + c["description"]))
        else:
            # the general and heterogeneous charts: the label over its description (bold in the heterogeneous one)
            runs = (Run(c["label"], "bold" if has_types else ""), Run("\n" + c["description"]))
        add("column." + col["key"], runs, "column")
    if has_types:
        for row in data["rows"]:
            for label, runs in _type_pieces(t["rows"][row["key"]]["description"]).items():
                add("type." + label, runs, "type")
    else:
        for row in data["rows"]:
            r = t["rows"][row["key"]]
            add("row." + row["key"], (Run(r["label"]), Run(" - " + r["description"])), "type")
    for key in ("box_note", "side_note"):
        if tx.get(key):
            add(key, (Run(tx[key]),))
    for n, entry in enumerate(tx.get("legend") or []):
        add(f"legend#{n}", (Run(entry["text"]),), "legend", box="legend", symbol=entry["symbol"])
    source: tuple[Run, ...] = (Run(t.get("source", "")),)
    if t.get("caption"):
        source = (Run(t["caption"], "italic"), Run("\n" + t.get("source", "")))
    add("source", source)
    return out
