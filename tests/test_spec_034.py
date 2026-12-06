# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 034: the digitized GSI charts drawn whole (texts, headers and sketches).

No new formula: the GSI reading is still validated against the published
charts by the tests of spec 022 (``test_gsi_charts.py``), which are not
touched. What is new is checked here: every text of the original has its
place and comes from the chart data, the sketches say what their
descriptions say, and the view keeps the reading of the click.
"""

from __future__ import annotations

from ogr_data.core import gsi_charts

# The notes as they were before spec 034 (with the transcription marks
# that are not in the original), so the legend can be checked letter by
# letter against them.
_OLD_NOTES = {
    "general_2000": {"en": [], "es": []},
    "flysch_2000": {
        "en": [": Means deformation after tectonic disturbance (leyenda de la flecha)"],
        "es": ["(flecha): indica deformación tras una perturbación tectónica"],
    },
    "heterogeneous_marinos_2007": {
        "en": [
            "N/A Means geologically impossible combination. In the non - shadowed areas, such rockmasses "
            "are not impossible to find but it is very unusual",
            "(flecha) Direction of tectonic disturbance and deformation of equivalent rockmass lithology",
        ],
        "es": [
            "N/A: combinación geológicamente imposible. En las zonas no sombreadas estos macizos rocosos "
            "no son imposibles, pero sí muy poco frecuentes",
            "(flecha): dirección de la perturbación tectónica y de la deformación de macizos rocosos de "
            "litología equivalente",
        ],
    },
}
_MARKS = ("(leyenda de la flecha)", "(flecha)", "(arrow)")


def _app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


# ------------------------------------------------------------ T2: data


def test_legend_without_transcription_marks() -> None:
    """RF-4, cambio 5a: the notes become a legend (symbol + text) without the marks of the transcription."""

    for chart_id in gsi_charts.CHART_IDS:
        data = gsi_charts.chart(chart_id)
        assert "footnotes" not in data["texts"], chart_id
        for lang in gsi_charts.LANGUAGES:
            tx = gsi_charts.texts(chart_id, lang)["texts"]
            assert "footnotes" not in tx, (chart_id, lang)
            legend = tx["legend"]
            old = _OLD_NOTES[chart_id][lang]
            assert len(legend) == len(old), (chart_id, lang)
            for entry, note in zip(legend, old):
                assert set(entry) == {"symbol", "text"}, entry
                assert entry["symbol"] in ("arrow", "na"), entry
                assert not any(m in entry["text"] for m in _MARKS), entry
                # the symbol takes the place of the mark (or of the N/A label); the rest, letter by letter
                rest = note
                for mark in _MARKS + ("N/A",):
                    rest = rest.replace(mark, "")
                assert entry["text"].lstrip(": ") == rest.strip().lstrip(": "), (entry, note)
                assert entry["symbol"] == ("na" if note.startswith("N/A") else "arrow")
            if lang == "es":
                # the separator after the symbol is the one of the original (in English)
                en = gsi_charts.texts(chart_id, "en")["texts"]["legend"]
                for a, b in zip(en, legend):
                    assert a["symbol"] == b["symbol"]
                    assert a["text"].startswith(":") == b["text"].startswith(":"), (a, b)
        # the top-level literal transcription carries the same legend as i18n.en
        assert data["texts"]["legend"] == gsi_charts.texts(chart_id, "en")["texts"]["legend"]
    # the legend of the original: flysch, the arrow; heterogeneous, N/A and the arrow; general, none
    symbols = {c: [e["symbol"] for e in gsi_charts.texts(c, "en")["texts"]["legend"]] for c in gsi_charts.CHART_IDS}
    assert symbols == {"general_2000": [], "flysch_2000": ["arrow"], "heterogeneous_marinos_2007": ["na", "arrow"]}


def test_source_per_language() -> None:
    """RF-5, cambio 5b: a readable source per language; the translation notice only in Spanish."""

    notice = "Traducción al español propia, no oficial"
    for chart_id in gsi_charts.CHART_IDS:
        en, es = gsi_charts.texts(chart_id, "en"), gsi_charts.texts(chart_id, "es")
        assert en["source"].startswith("Source: "), chart_id
        assert es["source"].startswith("Fuente: "), chart_id
        assert notice not in en["source"] and "no oficial" not in en["source"]
        assert es["source"].rstrip(".").endswith(notice), es["source"]
        # the same reference in both languages (the year and the authors are not translated)
        year = en["source"].split("(", 1)[1][:4]
        assert year.isdigit() and f"({year})" in es["source"], chart_id
        # citation (read by the API) is not touched
        assert gsi_charts.chart(chart_id)["citation"]
    assert "Marinos, P." in gsi_charts.texts("general_2000", "en")["source"]
    assert "(2001)" in gsi_charts.texts("flysch_2000", "en")["source"]
    assert "Marinos, V." in gsi_charts.texts("heterogeneous_marinos_2007", "en")["source"]


def test_notes_read_the_legend() -> None:
    """RF-4: the notes window shows the legend with its symbol and no transcription mark."""

    from ogr_data.gui.gsi_chart_view import DigitizedGsiPage

    _app()
    for lang in ("en", "es"):
        page = DigitizedGsiPage("heterogeneous_marinos_2007", lang=lang)
        html = page.notes_html()
        assert "(flecha)" not in html and "(leyenda" not in html
        assert "→" in html
        legend = gsi_charts.texts("heterogeneous_marinos_2007", lang)["texts"]["legend"]
        assert legend[1]["text"].lstrip(": ")[:30] in html
        page.deleteLater()


# ------------------------------------------------------- T3–T5: layout


def test_sheet_boxes() -> None:
    """RF-1 a RF-4: each chart's layout, measured on its original, has every element in its place."""

    from ogr_data.core import gsi_chart_sheet as gs

    sketches = {"general_2000": 6, "flysch_2000": 8, "heterogeneous_marinos_2007": 11}
    for chart_id in gs.SHEET_CHARTS:
        sheet = gs.sheet(chart_id)
        # nothing outside the sheet, nothing on the grid, no two boxes on each other
        assert gs.problems(chart_id) == [], (chart_id, gs.problems(chart_id))
        assert 0.3 < sheet.grid_aspect < 3.0
        boxes = sheet.boxes
        # one sketch per structure (general) or per type, each with its text beside it
        keys = [k for k in boxes if k.startswith("sketch.")]
        assert len(keys) == sketches[chart_id], (chart_id, keys)
        data = gsi_charts.chart(chart_id)
        expected = [r["key"] for r in data["rows"]] if chart_id == "general_2000" else gsi_charts.chart_types(chart_id)
        assert sorted(k.split(".", 1)[1] for k in keys) == sorted(expected), chart_id
        prefix = "row." if chart_id == "general_2000" else "type."
        for key in expected:
            assert prefix + key in boxes, (chart_id, key)
        # one header per column, over its own column of the grid
        for col in data["columns"]:
            box = boxes["column." + col["key"]]
            assert col["u0"] - 0.02 <= box.u0 < box.u1 <= col["u1"] + 0.02 and box.v1 <= 0, (chart_id, col["key"])
        for key in ("title", "instructions", "columns_header", "rows_header", "source"):
            assert key in boxes, (chart_id, key)
        # the source goes under the chart
        assert boxes["source"].v0 >= 1.0
        # every arrow between types joins two sketches of the chart
        for a in sheet.arrows:
            assert a["from"] in boxes and a["to"] in boxes, a
    general = gs.sheet("general_2000")
    # RF-2: both axis arrows of the original; the left column holds the structures, in order
    assert {"columns_arrow", "rows_arrow"} <= set(general.boxes)
    assert not general.arrows
    tops = [general.boxes["row." + r["key"]].v0 for r in gsi_charts.chart("general_2000")["rows"]]
    assert tops == sorted(tops)
    for r in gsi_charts.chart("general_2000")["rows"]:
        sketch, text = general.boxes["sketch." + r["key"]], general.boxes["row." + r["key"]]
        assert r["v0"] <= sketch.v0 < sketch.v1 <= r["v1"] and sketch.u1 <= text.u0 and text.u1 <= 0
    # the general chart is upright (taller than wide), as the original
    assert 0.55 < general.grid_aspect < 0.65
    assert {"column." + c["key"] for c in gsi_charts.chart("general_2000")["columns"]} <= general.vertical
    assert "columns_header" in general.vertical and "rows_arrow" in general.vertical


def test_sheet_boxes_with_types() -> None:
    """RF-2, RF-4: flysch and heterogeneous, their notes, legends and the arrows between types."""

    from ogr_data.core import gsi_chart_sheet as gs

    assert gs.SHEET_CHARTS == gsi_charts.CHART_IDS
    for chart_id in ("flysch_2000", "heterogeneous_marinos_2007"):
        sheet = gs.sheet(chart_id)
        # the arrows of the original, type to type, each along a measured path that starts and
        # ends next to its type (sketch or text; not on the grid: spec 034 moved them off it)
        pairs = {(a["from"], a["to"]) for a in gsi_charts.chart(chart_id)["arrows"]}
        assert {(a["from"].removeprefix("sketch."), a["to"].removeprefix("sketch.")) for a in sheet.arrows} == pairs
        for a in sheet.arrows:
            path = a["path"]
            assert len(path) >= 2 and all(u < 0 for u, _ in path), a
            for end, (u, v) in ((a["from"], path[0]), (a["to"], path[-1])):
                gap = min(
                    max(b.u0 - u, u - b.u1, b.v0 - v, v - b.v1, 0.0)
                    for b in (sheet.boxes[end], sheet.boxes[end.replace("sketch.", "type.")])
                )
                assert gap < 0.06, (chart_id, a, end, gap)
        assert "legend" in sheet.boxes and sheet.boxes["legend"].v0 >= 1.0
        assert sheet.boxes["source"].v0 >= sheet.boxes["legend"].v1
    flysch = gs.sheet("flysch_2000")
    # RF-2: flysch has no surface-quality arrow in its original; its note goes in a framed box beside F
    assert "columns_arrow" not in flysch.boxes and "rows_arrow" not in flysch.boxes
    assert "box_note" in flysch.framed and flysch.boxes["box_note"].u1 <= flysch.boxes["sketch.F"].u0
    hetero = gs.sheet("heterogeneous_marinos_2007")
    assert "columns_arrow" in hetero.boxes and "rows_arrow" not in hetero.boxes
    # the side note, upright, between the column of types and the grid, in the row III-VI
    note = hetero.boxes["side_note"]
    row = gsi_charts.chart("heterogeneous_marinos_2007")["rows"][1]
    assert "side_note" in hetero.vertical and row["v0"] <= note.v0 < note.v1 <= row["v1"] and note.u1 <= 0
    assert note.u0 >= hetero.boxes["type.VI"].u1


# ------------------------------------------------------------ T6: texts


def _chart_strings(chart_id: str, lang: str) -> list[str]:
    """Every text of the original that the chart data holds, in ``lang`` (what RF-1 to RF-5 ask to draw)."""

    t = gsi_charts.texts(chart_id, lang)
    tx = t["texts"]
    out = [t["title"], tx["instructions"], t["source"]]
    if t.get("caption"):
        out.append(t["caption"])
    out += [v for v in tx["axis_labels"].values() if v]
    for col in t["columns"].values():
        out += [col["label"], col["description"]]
    if chart_id == "general_2000":
        for row in t["rows"].values():
            out += [row["label"], row["description"]]
    else:
        for row in t["rows"].values():
            out += row["description"].split(" | ")
    out += [tx[k] for k in ("box_note", "side_note") if tx.get(k)]
    out += [e["text"] for e in tx["legend"]]
    return out


def test_sheet_texts_come_from_the_data() -> None:
    """RF-1 a RF-6, fidelity: every text of the chart is drawn once, and nothing drawn comes from outside the data."""

    import re

    from ogr_data.core import gsi_chart_sheet as gs

    for chart_id in gsi_charts.CHART_IDS:
        sheet = gs.sheet(chart_id)
        for lang in gsi_charts.LANGUAGES:
            items = gs.sheet_texts(chart_id, lang)
            # longest first, so «GOOD» is not found inside «VERY GOOD» once that one is taken
            drawn = [item.text for item in items]
            for s in sorted(_chart_strings(chart_id, lang), key=len, reverse=True):
                hits = sum(d.count(s) for d in drawn)
                assert hits == 1, (chart_id, lang, s[:60], hits)
                drawn = [d.replace(s, "|") for d in drawn]
            # what is left once the data strings are taken out is only the separators of the original
            strings = sorted(_chart_strings(chart_id, lang), key=len, reverse=True)
            for item in items:
                rest = item.text
                for s in strings:
                    rest = rest.replace(s, "")
                assert re.fullmatch(r"[\s\-]*", rest), (chart_id, lang, item.key, rest)
                # each text in a box of the layout, with its role, its runs spelling it whole
                assert item.box == sheet.boxes[item.key.split("#")[0]], item.key
                assert item.role in gs.ROLES, item.role
                assert "".join(r.text for r in item.runs) == item.text
                assert item.vertical == (item.key.split("#")[0] in sheet.vertical)
            # the types: each piece in the box of its own type, its prefix in bold
            for label in gsi_charts.chart_types(chart_id):
                (item,) = [i for i in items if i.key == "type." + label]
                prefix = item.runs[0]
                assert prefix.style == "bold" and prefix.text.rstrip().rstrip(".").split()[-1] == label, item.runs[:2]
            # the legend: one line per entry, with its symbol
            legend = [i for i in items if i.role == "legend"]
            assert [i.symbol for i in legend] == [e["symbol"] for e in gsi_charts.texts(chart_id, lang)["texts"]["legend"]]
            # the axis arrows of the original, and only them
            arrows = {i.key: i.arrow for i in items if i.arrow}
            expected = {"general_2000": {"columns_arrow": "right", "rows_arrow": "down"},
                        "flysch_2000": {},
                        "heterogeneous_marinos_2007": {"columns_arrow": "right", "side_note": "up"}}[chart_id]
            assert arrows == expected, (chart_id, arrows)


def test_sheet_emphasis() -> None:
    """RF-1: the emphasis of the original, underlined in the general chart and in bold in the heterogeneous one."""

    from ogr_data.core import gsi_chart_sheet as gs

    for chart_id, style in (("general_2000", "underline"), ("heterogeneous_marinos_2007", "bold"), ("flysch_2000", None)):
        for lang in gsi_charts.LANGUAGES:
            (item,) = [i for i in gs.sheet_texts(chart_id, lang) if i.key == "instructions"]
            emphasis = gsi_charts.texts(chart_id, lang)["texts"]["emphasis"]
            styled = [r for r in item.runs if r.style]
            if style is None:
                assert not styled
                continue
            assert [r.text for r in styled] == [emphasis] and styled[0].style == style, (chart_id, lang)
    # the columns: label over the description in the general and heterogeneous charts (in bold in the
    # heterogeneous one), «LABEL - description» on one line in flysch, as in each original
    for chart_id, sep, bold in (("general_2000", "\n", False), ("heterogeneous_marinos_2007", "\n", True), ("flysch_2000", " - ", False)):
        items = {i.key: i for i in gs.sheet_texts(chart_id, "en")}
        col = gsi_charts.texts(chart_id, "en")["columns"]["very_good"]
        item = items["column.very_good"]
        assert item.text == col["label"] + sep + col["description"]
        assert (item.runs[0].style == "bold") == bold
    general = {i.key: i for i in gs.sheet_texts("general_2000", "en")}
    assert general["row.blocky"].text.startswith("BLOCKY - well interlocked")
    # T25: the title of the column of types reads from the left in flysch and the heterogeneous chart, and the
    # heterogeneous chart sets its axis labels in bold, as each original does; the general one centres it
    for lang in gsi_charts.LANGUAGES:
        for chart_id, align, bold in (("general_2000", "", ()), ("flysch_2000", "left", ()),
                                      ("heterogeneous_marinos_2007", "left", ("columns_header", "columns_arrow", "rows_header"))):
            items = {i.key: i for i in gs.sheet_texts(chart_id, lang)}
            assert items["rows_header"].align == align, (chart_id, lang)
            for key, item in items.items():
                if item.role == "axis":
                    assert all(r.style == ("bold" if key in bold else "") for r in item.runs), (chart_id, lang, key)


# ------------------------------------------------------- T7–T9: sketches


def test_sketch_recipes() -> None:
    """RF-7: one recipe per structure (general) or type (flysch, heterogeneous): 25."""

    from ogr_data.core import gsi_sketches as sk

    keys = [(c, k) for c in gsi_charts.CHART_IDS for k in sk.RECIPES[c]]
    assert len(keys) == 25
    for chart_id in gsi_charts.CHART_IDS:
        data = gsi_charts.chart(chart_id)
        expected = gsi_charts.chart_types(chart_id) or [r["key"] for r in data["rows"]]
        assert list(sk.RECIPES[chart_id]) == expected, chart_id
        for key, recipe in sk.RECIPES[chart_id].items():
            assert recipe.kind in sk.KINDS and recipe.folding in sk.FOLDINGS, (chart_id, key)
            # the phrase of the description that justifies the drawing is in the description (English)
            assert recipe.because and recipe.because.lower() in sk.description(chart_id, key).lower(), (chart_id, key)


def test_recipes_follow_descriptions() -> None:
    """RF-7: what each sketch draws follows its description (joint sets, sandstone, folding, loose pieces)."""

    from ogr_data.core import gsi_sketches as sk

    g = sk.RECIPES["general_2000"]
    f = sk.RECIPES["flysch_2000"]
    h = sk.RECIPES["heterogeneous_marinos_2007"]
    # «three intersecting discontinuity sets», «4 or more joint sets», «few widely spaced discontinuities»
    assert g["blocky"].joint_sets == 3 and g["blocky"].block_shape == "cubic"
    assert g["very_blocky"].joint_sets >= 4 and g["very_blocky"].block_shape == "angular"
    assert g["very_blocky"].persistence < g["blocky"].persistence
    assert g["intact_massive"].traces <= 2
    assert g["disintegrated"].interlock < g["very_blocky"].interlock
    # sandstone, from more to less
    sand = {k: r.sandstone for k, r in {**f, **{"h" + k: r for k, r in h.items()}}.items()}
    assert sand["B"] > sand["C"] > sand["D"] > sand["E"] > sand["G"]
    assert abs(sand["C"] - 0.5) <= 0.05 and abs(sand["hIV"] - 0.5) <= 0.05
    assert sand["hI"] > sand["hIII"]
    assert sand["A"] >= sand["B"]
    # folding: none, gentle («moderately disturbed»), strong («strongly disturbed, folded»), chaotic
    folding = {"none": "ABCDEG", "gentle": "", "strong": "", "chaotic": "FH"}
    for fold, labels in folding.items():
        for label in labels:
            assert f[label].folding == fold, (label, f[label].folding)
    for fold, labels in {"none": ["I", "II"], "gentle": ["III", "IV", "V", "VI"], "strong": ["VII", "VIII"], "chaotic": ["X", "XI"]}.items():
        for label in labels:
            assert h[label].folding == fold, (label, h[label].folding)
    assert g["blocky_disturbed_seamy"].folding == "gentle"
    # loose pieces where the description has them
    with_fragments = {("general_2000", "disintegrated"), ("flysch_2000", "H"), ("heterogeneous_marinos_2007", "IX"),
                      ("heterogeneous_marinos_2007", "XI")}
    for chart_id, key in with_fragments:
        assert sk.RECIPES[chart_id][key].fragments, (chart_id, key)
    assert f["H"].clay_pockets and h["XI"].clay_pockets and not f["F"].clay_pockets
    # «stratification planes are imperceptible» in II; perceptible from IV on
    assert not h["II"].laminated_siltstone and h["IV"].laminated_siltstone
    # X has the same description as F, and the same drawing
    assert h["X"].kind == f["F"].kind and h["X"].folding == f["F"].folding


def _orientations(strokes) -> list[float]:
    """Distinct directions (degrees, mod 180) of straight two-point strokes, grouped within 12°."""

    import math

    angles = sorted(math.degrees(math.atan2(s.points[1][1] - s.points[0][1], s.points[1][0] - s.points[0][0])) % 180
                    for s in strokes if len(s.points) == 2)
    groups: list[list[float]] = []
    for a in angles:
        if groups and a - groups[-1][-1] <= 12:
            groups[-1].append(a)
        else:
            groups.append([a])
    if len(groups) > 1 and groups[0][0] + 180 - groups[-1][-1] <= 12:
        groups[0] += groups.pop()
    return [sum(g) / len(g) for g in groups]


def test_sketch_primitives() -> None:
    """RF-7: the 25 sketches are drawn in their unit square, the same every time, with the joints of their recipe."""

    from ogr_data.core import gsi_sketches as sk

    for chart_id in gsi_charts.CHART_IDS:
        for key, recipe in sk.RECIPES[chart_id].items():
            a = sk.sketch(chart_id, key)
            sk.sketch.cache_clear()
            b = sk.sketch(chart_id, key)
            assert a.strokes == b.strokes and a.strokes, (chart_id, key)
            for s in a.strokes:
                assert len(s.points) >= 2 and s.weight > 0
                assert all(0 <= x <= 1 and 0 <= y <= 1 for x, y in s.points), (chart_id, key)
            assert 0.2 < a.aspect < 2.5, (chart_id, key, a.aspect)
            if recipe.kind == "joints":
                assert len(_orientations(a.strokes)) == recipe.joint_sets, (key, _orientations(a.strokes))
            if recipe.kind == "intact":
                assert len(a.strokes) <= 2
            closed = [s for s in a.strokes if s.closed]
            if recipe.fragments:
                assert len(closed) >= 6, (chart_id, key, len(closed))
            if recipe.kind in ("joints", "intact", "laminated", "layered", "folded_joints"):
                assert not closed, (chart_id, key)
    # the strokes are drawn for the box's own proportion: a different proportion gives a different drawing
    assert sk.sketch("flysch_2000", "C", 0.5).strokes != sk.sketch("flysch_2000", "C", 1.0).strokes


def test_layered_sandstone_fraction() -> None:
    """RF-7: the sandstone drawn in each layered sketch is that of its recipe, ±0.1."""

    from ogr_data.core import gsi_sketches as sk

    n = 0
    for chart_id in gsi_charts.CHART_IDS:
        for key, recipe in sk.RECIPES[chart_id].items():
            if recipe.kind != "layered":
                continue
            drawn = sk.sketch(chart_id, key).sandstone_fraction()
            assert abs(drawn - recipe.sandstone) <= 0.1, (chart_id, key, drawn, recipe.sandstone)
            n += 1
    assert n == 14  # A-E and G; I-VIII


# ------------------------------------------------------------ T11–T16: the view


def _view(chart_id: str, lang: str = "en", theme: str = "light", size=(1200, 900)):
    from ogr_data.gui.gsi_chart_view import DigitizedGsiChart

    app = _app()
    picks = []
    view = DigitizedGsiChart(chart_id, theme, lang, on_pick=picks.append)
    view.resize(*size)
    view.show()
    app.processEvents()
    return view, picks, app


def _click(view, u: float, v: float):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    pos = view.mapFromScene(view.to_scene(u, v))
    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, pos)
    return pos


def test_click_reads_the_control_points() -> None:
    """RF-9: a click on each control point reads the GSI of the digitization, fitted and at the largest zoom.

    The click falls on a whole pixel: the GSI read is exactly ``gsi_at`` of that pixel's point, and that
    point is within a pixel of the control point (±0.5 GSI fitted, ±0.1 at the largest zoom, where a
    pixel is six times smaller).
    """

    from ogr_data.gui.gsi_chart_view import MAX_ZOOM

    for chart_id in gsi_charts.CHART_IDS:
        view, picks, app = _view(chart_id)
        try:
            for zoom, tol in ((1.0, 0.5), (MAX_ZOOM, 0.1)):
                view.fit()
                view.zoom_by(zoom)
                for cp in gsi_charts.chart(chart_id)["quality"]["control_points"]:
                    view.centerOn(view.to_scene(cp["u"], cp["v"]))
                    app.processEvents()
                    pos = _click(view, cp["u"], cp["v"])
                    u, v = view.from_scene(view.mapToScene(pos))
                    pick = picks[-1]
                    assert pick.gsi == gsi_charts.gsi_at(chart_id, u, v), (chart_id, cp)
                    assert abs(pick.gsi - gsi_charts.gsi_at(chart_id, cp["u"], cp["v"])) <= tol, (chart_id, zoom, cp, pick.gsi)
                    assert view.point == (u, v)
        finally:
            view.deleteLater()


def test_chart_has_no_images() -> None:
    """RF-6: the chart is drawn, never an image of the original; Matplotlib is gone from this view."""

    import inspect

    from PySide6.QtWidgets import QGraphicsPixmapItem

    from ogr_data.gui import gsi_chart_view

    assert "matplotlib" not in inspect.getsource(gsi_chart_view)
    for chart_id in gsi_charts.CHART_IDS:
        view, _, _ = _view(chart_id)
        assert not [i for i in view.scene().items() if isinstance(i, QGraphicsPixmapItem)]
        view.deleteLater()


def _tagged(view, prefix: str):
    return [i for i in view.scene().items() if isinstance(i.data(0), str) and i.data(0).startswith(prefix)]


def test_no_arrows_on_the_grid() -> None:
    """Change of RF-4: the arrows between types are in the column of types, as in the original, not on the grid."""

    for chart_id in gsi_charts.CHART_IDS:
        view, _, _ = _view(chart_id)
        arrows = _tagged(view, "arrow:")
        assert len(arrows) == 2 * len(gsi_charts.chart(chart_id)["arrows"]), chart_id  # a line and a head each
        for item in arrows:
            assert item.sceneBoundingRect().right() <= 1.0, (chart_id, item.data(0))
        view.deleteLater()


_FIT_MEASURE = """
import json, sys
sys.path.insert(0, sys.argv[1])
from PySide6.QtWidgets import QApplication
app = QApplication([])
from ogr_data.core import gsi_charts
from ogr_data.gui.gsi_chart_view import DigitizedGsiChart, FONT_MAX, FONT_FLOOR
out = []
for chart_id in gsi_charts.CHART_IDS:
    for lang in gsi_charts.LANGUAGES:
        view = DigitizedGsiChart(chart_id, "light", lang)
        out.append({"chart": chart_id, "lang": lang, "family": view.chart_font().family(),
                    "outside": [k for k in view.text_items if not view.text_fits(k)],
                    "sizes": view.role_sizes, "floor": {r: FONT_MAX[chart_id][r] * FONT_FLOOR for r in view.role_sizes}})
print(json.dumps(out))
"""


def test_texts_fit_their_boxes() -> None:
    """RF-1 a RF-6, the Spanish edge case: every text inside its box, no role under the size floor.

    Measured in a process of its own with the Windows fonts, as RF-18 of spec 033: the suite's
    offscreen fonts are wider than any a user sees, and the font folder can only be given before
    the application starts. In the suite itself: one text item per text of the sheet, in its box.
    """

    import json
    import os
    import subprocess
    import sys
    from pathlib import Path

    from ogr_data.core import gsi_chart_sheet as gs

    for chart_id in gsi_charts.CHART_IDS:
        for lang in gsi_charts.LANGUAGES:
            view, _, _ = _view(chart_id, lang)
            keys = [i.key for i in gs.sheet_texts(chart_id, lang)]
            assert sorted(view.text_items) == sorted(keys)
            for key, item in view.text_items.items():
                box = view.box_rect(gs.sheet(chart_id).boxes[key.split("#")[0]])
                assert box.adjusted(-1, -1, 1, 1).contains(item.scenePos()), (chart_id, key)
                # the side of the first letter of a line is painted too (it was cut with the chart whole)
                assert item.boundingRect().left() < 0, (chart_id, key)
            view.deleteLater()
    from tests._needs import windows_fonts

    fonts = windows_fonts()  # spec 043 RF-10: skipped where they are missing
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QPA_FONTDIR=fonts.as_posix())
    root = Path(__file__).resolve().parents[1]
    done = subprocess.run([sys.executable, "-c", _FIT_MEASURE, str(root)], env=env, capture_output=True, text=True,
                          timeout=300)
    assert done.stdout.strip(), done.stderr[-2000:]
    results = json.loads(done.stdout.strip().splitlines()[-1])
    assert len(results) == 6
    for r in results:
        assert r["outside"] == [], r
        for role, size in r["sizes"].items():
            assert size >= r["floor"][role] - 1, (r["chart"], r["lang"], role, size)


def test_sketches_in_the_chart() -> None:
    """RF-4, RF-7: 6, 8 and 11 sketches, each drawn inside its box; the arrows of flysch and the heterogeneous chart."""

    from ogr_data.core import gsi_chart_sheet as gs

    for chart_id, n in (("general_2000", 6), ("flysch_2000", 8), ("heterogeneous_marinos_2007", 11)):
        view, _, _ = _view(chart_id)
        frames = _tagged(view, "frame:")
        assert len(frames) == n, chart_id
        drawn = _tagged(view, "sketch.")
        assert {i.data(0) for i in drawn} == {f.data(0).replace("frame:", "sketch.") for f in frames}
        for item in drawn:
            box = view.box_rect(gs.sheet(chart_id).boxes[item.data(0)])
            assert box.adjusted(-1, -1, 1, 1).contains(item.sceneBoundingRect()), (chart_id, item.data(0))
        view.deleteLater()
    view, _, _ = _view("heterogeneous_marinos_2007")
    # the side note's arrow points up, the axis arrow to the right; the legend has its arrow
    assert {i.data(0) for i in _tagged(view, "axis_arrow:")} == {"axis_arrow:right", "axis_arrow:up"}
    assert len(_tagged(view, "legend_arrow")) == 2
    view.deleteLater()


def _contrast(a, b) -> float:
    def lum(c):
        def ch(x):
            x = x / 255
            return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
        return 0.2126 * ch(c.red()) + 0.7152 * ch(c.green()) + 0.0722 * ch(c.blue())

    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_chart_ink_follows_theme() -> None:
    """RF-8, U13: texts and sketches in the theme's text colour, ≥ 4.5:1 on its background, light and dark."""

    inks = []
    for theme in ("light", "dark"):
        view, _, _ = _view("flysch_2000", theme=theme)
        colors = view.colors()
        ink, paper = colors["ink"], colors["paper"]
        inks.append(ink)
        assert _contrast(ink, paper) >= 4.5, theme
        assert view.backgroundBrush().color() == paper
        for item in view.text_items.values():
            assert item.defaultTextColor() == ink
        for item in _tagged(view, "sketch.") + _tagged(view, "frame:") + _tagged(view, "arrow:"):
            assert item.pen().color() == ink, (theme, item.data(0))
        view.deleteLater()
    assert inks[0] != inks[1]


def test_hover_highlights_row_and_column() -> None:
    """RF-10: hovering a cell shows its row and column (and the type, in flysch); nothing outside the grid."""

    hovered = []
    view, _, _ = _view("general_2000")
    view.on_hover = hovered.append
    data = gsi_charts.chart("general_2000")
    row, col = data["rows"][2], data["columns"][3]
    view.hover_at((col["u0"] + col["u1"]) / 2, (row["v0"] + row["v1"]) / 2)
    band_r, band_c = view._row_band, view._col_band
    assert band_r.isVisible() and band_c.isVisible() and not view._type_outline.isVisible()
    r = band_r.rect()
    assert abs(r.top() - row["v0"] * view.sy) < 1e-6 and abs(r.bottom() - row["v1"] * view.sy) < 1e-6
    assert r.left() < view.box_rect(view.sheet.boxes["row." + row["key"]]).left()  # the structure is in the band
    c = band_c.rect()
    assert abs(c.left() - col["u0"] * view.sx) < 1e-6
    assert c.top() < view.box_rect(view.sheet.boxes["column." + col["key"]]).top()
    assert hovered[-1] is not None and hovered[-1].row == row["key"]
    view.hover_at(1.3, 0.5)
    assert not band_r.isVisible() and not band_c.isVisible() and hovered[-1] is None
    view.hover_at(-0.5, 0.5)  # on the structures, outside the grid
    assert not band_r.isVisible()
    view.deleteLater()
    view, _, _ = _view("flysch_2000")
    u, v = gsi_charts.type_center("flysch_2000", "F")
    items_before = len(view.scene().items())
    view.hover_at(u, v)
    assert view._type_outline.isVisible()
    assert view._type_outline.rect().contains(view.box_rect(view.sheet.boxes["type.F"]))
    assert view._type_outline.rect().contains(view.box_rect(view.sheet.boxes["sketch.F"]))
    assert len(view.scene().items()) == items_before  # only the bands move, nothing is drawn again
    view.deleteLater()


def _label_px(view) -> float:
    """Size on screen of the texts of the rows and columns (the smaller of the two roles)."""

    return min(view.role_sizes[r] for r in ("column", "type")) * view.scale_now()


def _opens_readable(view) -> None:
    from ogr_data.gui.gsi_chart_view import MAX_ZOOM

    chart_id = view.chart_id
    shown = view.mapFromScene(view.sceneRect()).boundingRect()
    room = view.viewport().rect()
    assert 1.0 <= view.zoom <= MAX_ZOOM, chart_id
    # as wide as the view at most: no sideways scrolling
    assert shown.width() <= room.width() + 1, (chart_id, shown, room)
    bar = view.horizontalScrollBar()
    assert bar.maximum() - bar.minimum() <= 1, chart_id
    # at its grid (option A, 2026-11-29): the whole grid if it fits, with as much of the sheet above it as
    # fits (the foot of the column headings, where their names start); if not, from the grid's top edge
    from PySide6.QtCore import QPointF

    top_px = view.mapFromScene(QPointF(0, 0)).y()
    bottom_px = view.mapFromScene(QPointF(0, view.sy)).y()
    if bottom_px - top_px <= room.height():
        assert top_px >= room.top() - 1 and bottom_px <= room.bottom() + 1, (chart_id, top_px, bottom_px)
        assert abs(shown.top() - room.top()) <= 1 or abs(bottom_px - room.bottom()) <= 1, (chart_id, shown.top())
    else:
        assert abs(top_px - room.top()) <= 1, (chart_id, top_px)
    # never larger than the letter of the interface, unless the whole chart is already larger
    ui = view.interface_letter()
    assert _label_px(view) <= ui + 0.5 or view.zoom == 1.0, (chart_id, _label_px(view), ui)
    # and either it reaches that letter, or it fills the width, or it is at the largest zoom
    assert (_label_px(view) >= ui - 0.5 or shown.width() >= room.width() - 2 or view.zoom == MAX_ZOOM), chart_id


def test_chart_opens_readable() -> None:
    """RF-11 (change after T19): the chart opens at its grid, as wide as the view at most and no larger than the
    letter of the interface, never smaller than the whole chart; «Fit» shows it whole, and it stays so."""

    from tests._needs import open_anomaly

    # spec 043: on macOS the chart opens 3-4 px wider than its view (GitHub Actions, 2026-12-06: 952 > 948)
    open_anomaly(("darwin",), "the GSI chart opens 3-4 px wider than its view")
    for chart_id in gsi_charts.CHART_IDS:
        # the 966 × 469 px of the view in a 1000 × 728 dialog (a 1366 × 768 screen); the Spanish texts are longer
        view, _, app = _view(chart_id, "es", size=(966, 469))
        _opens_readable(view)
        view.deleteLater()
        view, _, app = _view(chart_id, size=(966, 469))
        _opens_readable(view)
        whole = view.fit_scale()
        assert view.zoom > 1.0, chart_id  # whole, its texts were smaller than the interface's letter
        assert _label_px(view) > min(view.role_sizes[r] for r in ("column", "type")) * whole
        # until the user zooms, a new size opens it again in the same way
        view.resize(700, 600)
        app.processEvents()
        _opens_readable(view)
        # «Fit»: the whole chart, which stays whole when the size changes
        view.fit()
        view.resize(800, 500)
        app.processEvents()
        shown = view.mapFromScene(view.sceneRect()).boundingRect()
        assert view.zoom == 1.0 and view.viewport().rect().adjusted(-1, -1, 1, 1).contains(shown), chart_id
        view.deleteLater()
    # a view so big that the whole chart is already readable opens whole
    view, _, app = _view("flysch_2000", size=(3000, 2400))
    ui = view.interface_letter()
    if min(view.role_sizes[r] for r in ("column", "type")) * view.fit_scale() >= ui:
        assert view.zoom == 1.0
    _opens_readable(view)
    view.deleteLater()


def test_zoom_keys_wheel_and_fit() -> None:
    """RF-12, U4: Ctrl + wheel, ZoomIn / ZoomOut, Ctrl+0 and «Fit»; from the whole chart to six times it."""

    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication

    from ogr_data.gui.gsi_chart_view import MAX_ZOOM, DigitizedGsiPage
    from ogr_data.gui.i18n import tr

    view, _, app = _view("flysch_2000", size=(966, 429))
    view.fit()
    fitted = view.scale_now()
    ctrl = Qt.KeyboardModifier.ControlModifier
    QTest.keyClick(view, Qt.Key.Key_Plus, ctrl)
    assert abs(view.zoom - 1.25) < 1e-9 and abs(view.scale_now() / fitted - 1.25) < 1e-6
    app.processEvents()
    bars = (view.horizontalScrollBar(), view.verticalScrollBar())
    assert max(b.maximum() - b.minimum() for b in bars) > 0 and any(b.isVisible() for b in bars)  # scroll bars
    QTest.keyClick(view, Qt.Key.Key_Minus, ctrl)
    assert abs(view.zoom - 1.0) < 1e-9
    centre = QPointF(view.viewport().rect().center())
    wheel = QWheelEvent(centre, QPointF(view.viewport().mapToGlobal(centre.toPoint())), QPoint(), QPoint(0, 120),
                        Qt.MouseButton.NoButton, ctrl, Qt.ScrollPhase.NoScrollPhase, False)
    QApplication.sendEvent(view.viewport(), wheel)
    assert view.zoom > 1.1
    for _ in range(30):
        view.zoom_by(1.25)
    assert view.zoom == MAX_ZOOM and abs(view.scale_now() / fitted - MAX_ZOOM) < 1e-6
    QTest.keyClick(view, Qt.Key.Key_0, ctrl)
    assert view.zoom == 1.0 and abs(view.scale_now() - fitted) < 1e-6
    for _ in range(5):
        view.zoom_by(0.5)
    assert view.zoom == 1.0
    view.deleteLater()
    # the page's «Fit» button, with its shortcuts in the tooltip
    page = DigitizedGsiPage("general_2000")
    page.resize(1000, 700)
    page.show()
    app.processEvents()
    page.chart.zoom_by(3)
    assert page.fit_button.text() == tr("Fit") and "Ctrl+0" in page.fit_button.toolTip()
    page.fit_button.click()
    assert page.chart.zoom == 1.0
    page.deleteLater()


def test_language_switch_keeps_pick_and_zoom() -> None:
    """RF-13: switching the chart language changes every text and keeps the GSI, the point and the zoom."""

    from ogr_data.gui.gsi_chart_view import DigitizedGsiPage

    app = _app()
    page = DigitizedGsiPage("flysch_2000", lang="en")
    page.resize(1100, 800)
    page.show()
    app.processEvents()
    u, v = gsi_charts.type_center("flysch_2000", "F")
    page.chart.set_point(u, v)
    page.chart.zoom_by(2.0)
    before = {k: i.toPlainText() for k, i in page.chart.text_items.items()}
    scale, value, point = page.chart.scale_now(), page.value, page.chart.point
    page.set_language("es")
    after = {k: i.toPlainText() for k, i in page.chart.text_items.items()}
    assert set(after) == set(before)
    same = [k for k in before if before[k] == after[k]]
    assert same == [], same
    assert page.chart.scale_now() == scale and page.value == value and page.chart.point == point
    assert page.chart._marker.isVisible()
    page.deleteLater()


def test_open_and_switch_under_400_ms() -> None:
    """RF-13, U17: opening a chart and switching its language take less than 400 ms (sizes not yet known)."""

    import time

    from ogr_data.gui import gsi_chart_view as gv

    app = _app()
    saved = dict(gv._SIZES)
    try:
        for chart_id in gsi_charts.CHART_IDS:
            gv._SIZES.clear()
            t0 = time.perf_counter()
            page = gv.DigitizedGsiPage(chart_id, lang="en")
            page.show()
            app.processEvents()
            opened = time.perf_counter() - t0
            t0 = time.perf_counter()
            page.set_language("es")
            app.processEvents()
            switched = time.perf_counter() - t0
            assert opened < 0.4 and switched < 0.4, (chart_id, opened, switched)
            page.deleteLater()
    finally:
        gv._SIZES.clear()
        gv._SIZES.update(saved)


# ------------------------------------------------------------ T17–T18: the dialog


def test_gsi_dialog_fits_the_screen() -> None:
    """RF-11, U1: the GSI dialog opens inside the available screen area, and its charts open readable from the top."""

    from PySide6.QtCore import QSize

    from ogr_data.gui.estimation import GsiDialog, gsi_dialog_size
    from tests._needs import open_anomaly

    # a 1366 × 768 screen with its task bar: the dialog is no taller than the 728 px left
    assert gsi_dialog_size(QSize(1366, 728)) == QSize(1000, 728)
    assert gsi_dialog_size(QSize(1920, 1040)) == QSize(1000, 860)  # a big screen keeps today's size
    assert gsi_dialog_size(QSize(900, 600)) == QSize(900, 600)
    open_anomaly(("darwin",), "the GSI chart opens 3-4 px wider than its view (spec 043)")
    app = _app()
    dlg = GsiDialog(None, lang="en")
    try:
        available = dlg.screen().availableGeometry().size()
        assert dlg.width() <= available.width() and dlg.height() <= available.height()
        dlg.resize(gsi_dialog_size(QSize(1366, 728)))
        dlg.show()
        for chart_id, page in dlg._digitized.items():
            dlg._tabs.setCurrentWidget(page)
            app.processEvents()
            _opens_readable(page.chart)
    finally:
        dlg.deleteLater()


def test_selector_names_match_the_chart() -> None:
    """U14: the 2000 selector names structures and surfaces as the general chart does, in the charts' language."""

    from ogr_data.gui.estimation import GsiDialog
    from ogr_data.gui.pickers import GsiPickerDialog

    _app()
    for lang in gsi_charts.LANGUAGES:
        t = gsi_charts.texts("general_2000", lang)
        dlg = GsiPickerDialog(lang=lang)
        for combo, names in ((dlg._structure, t["rows"]), (dlg._surface, t["columns"])):
            assert combo.count() == len(names)
            for i in range(combo.count()):
                key = combo.itemData(i)
                assert combo.itemText(i) == names[key]["label"], (lang, key)
        for i in range(dlg._structure.count()):
            dlg._structure.setCurrentIndex(i)
            key = dlg._structure.currentData()
            assert dlg._structure_desc.text().lower() == t["rows"][key]["description"].lower(), (lang, key)
            assert dlg._structure_desc.text()[0].isupper()
        dlg.deleteLater()
    # the selector follows the language of the charts in the GSI dialog, and keeps its choice
    dlg = GsiDialog(None, lang="en")
    try:
        sel = dlg._chart2000
        sel._structure.setCurrentIndex(sel._structure.findData("blocky"))
        sel._surface.setCurrentIndex(sel._surface.findData("good"))
        value = sel.gsi()
        dlg.set_language("es")
        assert sel._structure.currentText() == gsi_charts.texts("general_2000", "es")["rows"]["blocky"]["label"]
        assert sel._surface.currentText() == "BUENA" and sel.gsi() == value
    finally:
        dlg.deleteLater()


# ------------------------------------------------------------ T23–T25: after the UX review of T19


def test_page_controls_follow_the_interface() -> None:
    """U14 (change after T19): the controls of a chart page speak the interface's language, like the rest of the
    dialog; the chart language changes only the chart's own texts."""

    from ogr_data.gui import i18n
    from ogr_data.gui.gsi_chart_view import DigitizedGsiPage

    app = _app()
    try:
        for ui, chart in (("en", "es"), ("es", "en")):
            i18n.set_language(ui)
            page = DigitizedGsiPage("flysch_2000", lang=chart)
            page.show()
            app.processEvents()
            assert page._type_label.text() == i18n.tr("Type:")
            assert page._type.itemText(0) == i18n.tr("(click on the chart)")
            assert page._notes_button.text() == i18n.tr("Chart notes…")
            assert page._hover.text() == i18n.tr("Click on the chart to read GSI.")
            assert page.fit_button.text() == i18n.tr("Fit")
            # the chart's own texts follow the chart language
            title = gsi_charts.texts("flysch_2000", chart)["title"]
            assert page.chart.text_items["title"].toPlainText() == title
            # switching the chart language leaves the controls as they are
            page.set_language(ui)
            assert page._notes_button.text() == i18n.tr("Chart notes…")
            page.deleteLater()
        assert i18n.tr("Chart notes…") == "Notas de la carta…"
    finally:
        i18n.set_language("en")


def test_view_menu_of_the_gsi_dialog() -> None:
    """Rule 3, U3, U4 (change after T19): zoom in, zoom out, fit and the chart notes are in the dialog's View menu,
    with the platform shortcuts, and only on the drawn charts."""

    from PySide6.QtGui import QKeySequence

    from ogr_data.gui.estimation import GsiDialog
    from ogr_data.gui.i18n import tr

    app = _app()
    dlg = GsiDialog(None, lang="en")
    try:
        dlg.show()
        app.processEvents()
        bar = dlg.menu_bar
        menus = [a.menu() for a in bar.actions() if a.menu() is not None]
        assert [m.title().replace("&", "") for m in menus] == [tr("View")]
        actions = dlg.view_actions
        assert [actions[k].text().replace("&", "") for k in ("zoom_in", "zoom_out", "fit", "notes")] == [
            tr("Zoom In"), tr("Zoom Out"), tr("Fit"), tr("Chart notes…")]
        assert actions["zoom_in"].shortcut() == QKeySequence(QKeySequence.StandardKey.ZoomIn)
        assert actions["zoom_out"].shortcut() == QKeySequence(QKeySequence.StandardKey.ZoomOut)
        assert actions["fit"].shortcut() == QKeySequence("Ctrl+0")
        dlg._tabs.setCurrentIndex(0)  # the 2000 selector: nothing to zoom
        app.processEvents()
        assert not any(a.isEnabled() for a in actions.values())
        page = dlg._digitized["general_2000"]
        dlg._tabs.setCurrentWidget(page)
        app.processEvents()
        assert all(a.isEnabled() for a in actions.values())
        before = page.chart.zoom
        actions["zoom_in"].trigger()
        assert page.chart.zoom > before
        actions["zoom_out"].trigger()
        actions["zoom_in"].trigger()
        actions["fit"].trigger()
        assert page.chart.zoom == 1.0
    finally:
        dlg.deleteLater()


def test_isoline_values_clear_of_the_letters() -> None:
    """RF-9 (change after T19): each isoline's value sits on its line, in the grid, clear of the type letters, the
    N/A labels and the other values (a short line in a corner may stand over the edge, centred in the grid)."""

    from PySide6.QtCore import QRectF

    for chart_id in gsi_charts.CHART_IDS:
        for lang in gsi_charts.LANGUAGES:
            view, _, _ = _view(chart_id, lang)
            values = _tagged(view, "isoline_value:")
            assert len(values) == len(gsi_charts.chart(chart_id)["isolines"]), chart_id
            letters = _tagged(view, "type_letter:") + _tagged(view, "na_label")
            if chart_id != "general_2000":
                assert _tagged(view, "type_letter:"), chart_id
            grid = QRectF(0, 0, view.sx, view.sy).adjusted(-1, -1, 1, 1)
            rects = [(i.data(0), i.sceneBoundingRect()) for i in values]
            for n, (tag, rect) in enumerate(rects):
                assert grid.contains(rect.center()), (chart_id, tag)
                for other in letters:
                    assert not rect.intersects(other.sceneBoundingRect()), (chart_id, lang, tag, other.data(0))
                for tag2, rect2 in rects[n + 1:]:
                    assert not rect.intersects(rect2), (chart_id, tag, tag2)
            view.deleteLater()
