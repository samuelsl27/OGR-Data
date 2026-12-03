# SPDX-License-Identifier: AGPL-3.0-or-later
"""Digitized GSI charts, drawn whole and clickable (specs 022 and 034).

The general chart (Hoek & Marinos 2000), the flysch chart (Marinos & Hoek
2000) and the heterogeneous chart (V. Marinos 2007) are drawn from the
chart data only, no image of the original is used: the grid, isolines,
type bands and N/A cells digitized by spec 022 (``core.gsi_charts``), and
around them the rest of the sheet laid out as in the original (spec 034,
``core.gsi_chart_sheet``): title, instructions, axis labels, column
headers, the structures or types with their sketches (``core.gsi_sketches``),
notes, legend and source. Click -> GSI; the chart texts switch between
English (literal) and Spanish.

Spec 034 moved the drawing from Matplotlib to ``QGraphicsView``: the text
is wrapped by words at its measured width, the view zooms and scrolls, and
the hover highlight moves two bands without redrawing the chart.
"""

from __future__ import annotations

import html
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontInfo,
    QFontMetricsF,
    QKeySequence,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QTextDocument,
    QTextOption,
)
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QGraphicsItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsTextItem,
    QGraphicsView,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStyle,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ..core import gsi_chart_sheet, gsi_charts, gsi_sketches
from .i18n import localize, tr
from .themes import mpl_colors

SHORT_NAMES = {
    "general_2000": "Hoek & Marinos (2000)",
    "flysch_2000": "Marinos & Hoek (2000), flysch",
    "heterogeneous_marinos_2007": "V. Marinos (2007), heterogeneous",
}
# the notes window follows the chart language (its own selector), like the chart texts
SHORT_NAMES_ES = {
    "general_2000": "Hoek & Marinos (2000)",
    "flysch_2000": "Marinos & Hoek (2000), flysch",
    "heterogeneous_marinos_2007": "V. Marinos (2007), heterogénea",
}

#: scene units in the height of the grid; the grid width is this times ``grid_aspect``
SCALE = 1000.0
#: the zoom goes from the whole chart (1) to this many times it (spec 034, RF-12)
MAX_ZOOM = 6.0
#: the smallest size a role of text may take, as a fraction of its largest (plan: «Tamaño de letra»)
FONT_FLOOR = 0.7
#: largest letter size of each role, in scene units (thousandths of the grid height), measured on
#: each original; the fitting looks for the largest size between FONT_FLOOR of it and it
FONT_MAX: dict[str, dict[str, float]] = {
    "general_2000": {"title": 32, "body": 27, "axis": 28, "column": 25, "type": 27, "note": 24, "legend": 22, "source": 20},
    "flysch_2000": {"title": 44, "body": 36, "axis": 33, "column": 32, "type": 32, "note": 31, "legend": 30, "source": 25},
    "heterogeneous_marinos_2007": {
        "title": 27, "body": 22, "axis": 24, "column": 23, "type": 23, "note": 15, "legend": 24, "source": 20,
    },
}
#: letter size of the N/A labels on the grid, in scene units
NA_SIZE = 0.04 * SCALE
# letter sizes found for a chart, a language and a font: switching back is instant (spec 034, RF-13)
_SIZES: dict[tuple[str, str, str], dict[str, float]] = {}


def _html(runs) -> str:
    tags = {"bold": "b", "underline": "u", "italic": "i"}
    out = []
    for run in runs:
        text = html.escape(run.text).replace("\n", "<br>")
        tag = tags.get(run.style)
        out.append(f"<{tag}>{text}</{tag}>" if tag else text)
    return "".join(out)


class _Layout:
    """Where one text of the sheet goes in the scene: the rectangle its lines fill and how they read."""

    def __init__(self, item: gsi_chart_sheet.SheetText, rect: QRectF, align: Qt.AlignmentFlag, vcenter: bool) -> None:
        self.item = item
        self.rect = rect  # in the scene, before turning
        self.align = align
        self.vcenter = vcenter

    @property
    def line_width(self) -> float:
        return self.rect.height() if self.item.vertical else self.rect.width()

    @property
    def room(self) -> float:
        """How deep the lines may stack: the box height, or its width when the text reads upwards."""

        return self.rect.width() if self.item.vertical else self.rect.height()


class _SheetTextItem(QGraphicsTextItem):
    """A text of the sheet whose first and last letters are not cut.

    The item paints only inside its bounding rectangle, and with no document margin the side of a
    letter that starts a line (and its antialiasing) falls just outside it: «A partir» showed as
    «ʌ partir» with the chart whole. The rectangle is widened a little; the text stays where it was."""

    PAD = 0.006 * SCALE

    def boundingRect(self) -> QRectF:
        return super().boundingRect().adjusted(-self.PAD, -self.PAD, self.PAD, self.PAD)


class DigitizedGsiChart(QGraphicsView):
    """One digitized chart, the whole sheet, in the (u, v) frame of its grid (u right, v down)."""

    def __init__(self, chart_id: str, theme: str = "light", lang: str = "en", on_pick=None, on_hover=None) -> None:
        super().__init__()
        self.chart_id = chart_id
        self.theme = theme
        self.lang = lang
        self.on_pick = on_pick
        self.on_hover = on_hover
        self.point: tuple[float, float] | None = None
        self.zoom = 1.0  # relative to the whole chart fitted in the view
        # until the user zooms or fits, the chart is shown as it opens (RF-11), at any size of the view
        self.opening = True
        self.sheet = gsi_chart_sheet.sheet(chart_id)
        self.sx = SCALE * self.sheet.grid_aspect
        self.sy = SCALE
        self.text_items: dict[str, QGraphicsTextItem] = {}
        self.role_sizes: dict[str, float] = {}
        self._layouts: dict[str, _Layout] = {}
        self._language_items: list[QGraphicsItem] = []
        self.setScene(QGraphicsScene(self))
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setFrameShape(QGraphicsView.Shape.NoFrame)
        # a chart smaller than the view sits at its top, as a page does (RF-11: it opens from the top)
        self.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._build()

    # ------------------------------------------------------------ colours

    def colors(self) -> dict[str, QColor]:
        c = mpl_colors(self.theme)
        band = QColor(c["envelope"])
        band.setAlpha(55)
        return {"ink": QColor(c["axes"]), "paper": QColor(c["figure"]), "mark": QColor(c["point"]),
                "label": QColor(c["mc"]), "band": band, "outline": QColor(c["envelope"])}

    def chart_font(self) -> QFont:
        """The letter of the originals (Arial / Helvetica), or the closest one installed."""

        font = QFont(self.font())
        font.setFamilies(["Arial", "Helvetica", "Liberation Sans", "Nimbus Sans", "DejaVu Sans", self.font().family()])
        return font

    def _pen(self, color: QColor, width: float = 1.0, style: Qt.PenStyle = Qt.PenStyle.SolidLine) -> QPen:
        pen = QPen(color, width, style)
        pen.setCosmetic(True)  # the same width in pixels at any zoom
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        return pen

    # ------------------------------------------------------------ geometry

    def to_scene(self, u: float, v: float) -> QPointF:
        return QPointF(u * self.sx, v * self.sy)

    def from_scene(self, p: QPointF) -> tuple[float, float]:
        return p.x() / self.sx, p.y() / self.sy

    def box_rect(self, box: gsi_chart_sheet.Box) -> QRectF:
        return QRectF(box.u0 * self.sx, box.v0 * self.sy, box.width * self.sx, box.height * self.sy)

    def _polygon(self, points) -> QPolygonF:
        return QPolygonF([self.to_scene(u, v) for u, v in points])

    # ------------------------------------------------------------ drawing

    def _build(self) -> None:
        scene = self.scene()
        scene.clear()
        self.text_items = {}
        self._language_items = []
        col = self.colors()
        ink, paper = col["ink"], col["paper"]
        scene.setBackgroundBrush(QBrush(paper))
        self.setBackgroundBrush(QBrush(paper))
        ext = self.box_rect(self.sheet.extent)
        pad = 0.012 * SCALE
        scene.setSceneRect(ext.adjusted(-pad, -pad, pad, pad))
        data = gsi_charts.chart(self.chart_id)
        none = QBrush(Qt.BrushStyle.NoBrush)

        # hover bands, under everything (RF-10)
        self._row_band = scene.addRect(QRectF(), QPen(Qt.PenStyle.NoPen), QBrush(col["band"]))
        self._col_band = scene.addRect(QRectF(), QPen(Qt.PenStyle.NoPen), QBrush(col["band"]))
        self._type_outline = scene.addRect(QRectF(), self._pen(col["outline"], 2.0), none)
        for item in (self._row_band, self._col_band, self._type_outline):
            item.setZValue(-1)
            item.setVisible(False)
        self._type_outline.setZValue(9)

        # type bands: faded fringe, then core (whole or combined bands; the split is not drawn)
        for region in sorted(data.get("regions", []), key=lambda r: r["shading"] != "fringe"):
            if region.get("split_inferred"):
                continue
            fill = QColor(ink)
            fill.setAlphaF(0.10 if region["shading"] == "fringe" else 0.22)
            scene.addPolygon(self._polygon(region["polygon"]), QPen(Qt.PenStyle.NoPen), QBrush(fill)).setZValue(1)
        letters: list[QRectF] = []  # what the isoline values must not cover
        for region in data.get("regions", []):
            if region["shading"] == "core" and region.get("label_at") and not region.get("combined"):
                letter = self._label(region["label"], self.to_scene(*region["label_at"]), 0.06 * SCALE, col["label"],
                                     bold=True, z=6)
                letter.setData(0, "type_letter:" + region["label"])
                letters.append(letter.sceneBoundingRect())
        # not applicable cells, hatched; their label follows the chart language (see _build_texts)
        self._na_cells: list[tuple[bool, float, float]] = []
        for zone in data.get("not_applicable", []):
            blank = zone.get("kind") == "blank_no_contours"
            hatch = QColor(ink)
            hatch.setAlphaF(0.45)
            brush = QBrush(hatch, Qt.BrushStyle.Dense7Pattern if blank else Qt.BrushStyle.BDiagPattern)
            scene.addPolygon(self._polygon(zone["polygon"]), QPen(Qt.PenStyle.NoPen), brush).setZValue(2)
            us = [p[0] for p in zone["polygon"]]
            vs = [p[1] for p in zone["polygon"]]
            self._na_cells.append((blank, sum(us) / len(us), sum(vs) / len(vs)))
            letters.append(self._na_room(blank, self.to_scene(sum(us) / len(us), sum(vs) / len(vs))))
        # isolines with their value on the line, clear of the type letters, the N/A labels and each other
        for line in data["isolines"]:
            path = QPainterPath()
            path.addPolygon(self._polygon(line["points"]))
            color = QColor(ink)
            if line.get("style") == "grey":
                color.setAlphaF(0.5)
            scene.addPath(path, self._pen(color, 1.0), none).setZValue(3)
            value = self._label(f'{line["gsi"]:g}', QPointF(), 0.032 * SCALE, col["mark"], z=7, backdrop=paper)
            value.setData(0, f'isoline_value:{line["gsi"]:g}')
            self._place_value(value, [self.to_scene(u, v) for u, v in line["points"]], letters)
            letters.append(value.sceneBoundingRect())
        # dashed boundary of the 'possible' zone (heterogeneous chart)
        parts = data.get("dashed_boundary_parts") or (
            [data["dashed_boundary"] + data["dashed_boundary"][:1]] if data.get("dashed_boundary") else []
        )
        for part in parts:
            path = QPainterPath()
            path.addPolygon(self._polygon(part))
            scene.addPath(path, self._pen(ink, 2.0, Qt.PenStyle.DashLine), none).setZValue(4)
        # grid (spec 034: no arrows on it; the arrows between types are drawn in the column of types)
        grid_pen = self._pen(ink, 1.0)
        for c in data["columns"][1:]:
            scene.addLine(c["u0"] * self.sx, 0, c["u0"] * self.sx, self.sy, grid_pen).setZValue(4)
        for r in data["rows"][1:]:
            scene.addLine(0, r["v0"] * self.sy, self.sx, r["v0"] * self.sy, grid_pen).setZValue(4)
        scene.addRect(QRectF(0, 0, self.sx, self.sy), self._pen(ink, 1.3), none).setZValue(4)

        # the frame of the sheet, as in the original
        rule_pen = self._pen(ink, 1.3)
        for u0, v0, u1, v1 in self.sheet.rules:
            scene.addLine(u0 * self.sx, v0 * self.sy, u1 * self.sx, v1 * self.sy, rule_pen).setZValue(4)
        for key in self.sheet.framed:
            scene.addRect(self.box_rect(self.sheet.boxes[key]), rule_pen, none).setZValue(4)
        # sketches (RF-7, RF-8: in the theme's text colour)
        for key, box in self.sheet.boxes.items():
            if key.startswith("sketch."):
                self._sketch(key.split(".", 1)[1], box, ink)
        # arrows between types (RF-4), along the path measured on the original
        for arrow in self.sheet.arrows:
            self._arrow([self.to_scene(u, v) for u, v in arrow["path"]], ink, hollow=self.chart_id == "flysch_2000",
                        tag="arrow:" + arrow["from"] + ">" + arrow["to"])

        # marker of the picked point: the same size on screen at any zoom
        self._marker = scene.addEllipse(QRectF(-7, -7, 14, 14), self._pen(col["mark"], 2.4), none)
        self._marker.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
        self._marker.setZValue(20)
        self._marker.setVisible(self.point is not None)
        if self.point is not None:
            self._marker.setPos(self.to_scene(*self.point))
        self._build_texts()

    def _label(self, text: str, at: QPointF, size: float, color: QColor, *, bold: bool = False, z: float = 6,
               backdrop: QColor | None = None) -> QGraphicsTextItem:
        item = QGraphicsTextItem()
        item.document().setDocumentMargin(0)
        font = self.chart_font()
        font.setPixelSize(max(1, round(size)))
        font.setBold(bold)
        item.setFont(font)
        item.setPlainText(text)
        item.setDefaultTextColor(color)
        r = item.boundingRect()
        item.setPos(at.x() - r.width() / 2, at.y() - r.height() / 2)
        item.setZValue(z)
        self.scene().addItem(item)
        if backdrop is not None:
            back = QColor(backdrop)
            back.setAlphaF(0.85)
            # the backdrop is the label's child: it goes with it when the label is removed
            rect = QGraphicsRectItem(QRectF(0, 0, r.width(), r.height()), item)
            rect.setPen(QPen(Qt.PenStyle.NoPen))
            rect.setBrush(QBrush(back))
            rect.setFlag(QGraphicsItem.GraphicsItemFlag.ItemStacksBehindParent, True)
        return item

    def _na_labels(self, blank: bool) -> list[str]:
        """The label of a not-applicable cell in every chart language (the widest one is kept clear)."""

        if blank:
            return ["(no contours)", "(sin isolíneas)"]  # i18n: ignore (chart language)
        return [gsi_charts.texts(self.chart_id, lang).get("na_label", "N/A") for lang in gsi_charts.LANGUAGES]

    def _na_room(self, blank: bool, at: QPointF) -> QRectF:
        font = self.chart_font()
        font.setPixelSize(max(1, round(NA_SIZE)))
        metrics = QFontMetricsF(font)
        w = max(metrics.horizontalAdvance(text) for text in self._na_labels(blank))
        h = metrics.height()
        return QRectF(at.x() - w / 2, at.y() - h / 2, w, h)

    def _place_value(self, item: QGraphicsTextItem, pts: list[QPointF], avoid: list[QRectF]) -> None:
        """Put an isoline's value on its line, as near its middle as it can go clear of ``avoid`` and inside the grid.

        Spec 034 (change after T19): at the middle of every line, some values covered the type letters."""

        r = item.boundingRect()
        w, h = r.width(), r.height()
        steps = [math.dist((a.x(), a.y()), (b.x(), b.y())) for a, b in zip(pts, pts[1:])]
        total = sum(steps)

        def at(t: float) -> QPointF:
            left = t * total
            for (a, b), step in zip(zip(pts, pts[1:]), steps):
                if left <= step and step > 0:
                    f = left / step
                    return QPointF(a.x() + f * (b.x() - a.x()), a.y() + f * (b.y() - a.y()))
                left -= step
            return pts[-1]

        grid = QRectF(0, 0, self.sx, self.sy)
        tries = sorted((k / 60 for k in range(3, 58)), key=lambda t: abs(t - 0.5))
        chosen = None
        # wholly inside the grid if it can; a short line in a corner lets it stand over the edge
        for whole in (True, False):
            for t in tries:
                p = at(t)
                rect = QRectF(p.x() - w / 2, p.y() - h / 2, w, h)
                if (grid.contains(rect) if whole else grid.contains(p)) and not any(rect.intersects(a) for a in avoid):
                    chosen = rect
                    break
            if chosen is not None:
                break
        if chosen is None:  # nowhere clear: the middle, as before
            p = at(0.5)
            chosen = QRectF(p.x() - w / 2, p.y() - h / 2, w, h)
        item.setPos(chosen.topLeft())

    def _sketch(self, key: str, box: gsi_chart_sheet.Box, ink: QColor) -> None:
        scene = self.scene()
        rect = self.box_rect(box)
        frame = scene.addRect(rect, self._pen(ink, 1.2), QBrush(Qt.BrushStyle.NoBrush))
        frame.setZValue(5)
        frame.setData(0, "frame:" + key)
        sketch = gsi_sketches.sketch(self.chart_id, key)
        paths: dict[float, QPainterPath] = {}
        for stroke in sketch.strokes:
            path = paths.setdefault(stroke.weight, QPainterPath())
            pts = [QPointF(rect.x() + x * rect.width(), rect.y() + y * rect.height()) for x, y in stroke.points]
            path.moveTo(pts[0])
            for p in pts[1:]:
                path.lineTo(p)
            if stroke.closed:
                path.closeSubpath()
        for weight, path in paths.items():
            item = scene.addPath(path, self._pen(ink, 0.9 * weight), QBrush(Qt.BrushStyle.NoBrush))
            item.setZValue(5)
            item.setData(0, "sketch." + key)

    def _arrow(self, pts: list[QPointF], ink: QColor, *, hollow: bool, head: float = 0.022 * SCALE,
               tag: str = "arrow") -> list[QGraphicsItem]:
        scene = self.scene()
        a, b = pts[-2], pts[-1]
        angle = math.atan2(b.y() - a.y(), b.x() - a.x())
        tip = b
        back = QPointF(tip.x() - head * math.cos(angle), tip.y() - head * math.sin(angle))
        side = QPointF(-math.sin(angle) * head * 0.42, math.cos(angle) * head * 0.42)
        path = QPainterPath(pts[0])
        for p in pts[1:-1]:
            path.lineTo(p)
        path.lineTo(back if hollow else tip)
        line = scene.addPath(path, self._pen(ink, 1.3), QBrush(Qt.BrushStyle.NoBrush))
        triangle = QPolygonF([tip, back + side, back - side])
        brush = QBrush(self.colors()["paper"]) if hollow else QBrush(ink)
        head_item = scene.addPolygon(triangle, self._pen(ink, 1.3), brush)
        for item in (line, head_item):
            item.setZValue(5)
            item.setData(0, tag)
        return [line, head_item]

    def _block_arrow(self, rect: QRectF, direction: str, ink: QColor) -> None:
        """The hollow arrow of an axis label (⇒, ⇓ or the side note's ⇑), filling ``rect``."""

        if rect.width() <= 0 or rect.height() <= 0:
            return
        if direction == "right":
            w, h = rect.width(), rect.height() * 0.55
            x0, cy = rect.left(), rect.center().y()
            head = min(w * 0.4, h * 1.2)
            pts = [(x0, cy - h / 4), (x0 + w - head, cy - h / 4), (x0 + w - head, cy - h / 2), (x0 + w, cy),
                   (x0 + w - head, cy + h / 2), (x0 + w - head, cy + h / 4), (x0, cy + h / 4)]
        else:  # "down" or "up", along y
            w, h = rect.width() * 0.55, rect.height()
            cx = rect.center().x()
            head = min(h * 0.4, w * 1.2)
            y0, y1, s = (rect.top(), rect.bottom(), 1) if direction == "down" else (rect.bottom(), rect.top(), -1)
            pts = [(cx - w / 4, y0), (cx - w / 4, y1 - s * head), (cx - w / 2, y1 - s * head), (cx, y1),
                   (cx + w / 2, y1 - s * head), (cx + w / 4, y1 - s * head), (cx + w / 4, y0)]
        item = self.scene().addPolygon(QPolygonF([QPointF(x, y) for x, y in pts]), self._pen(ink, 1.1),
                                       QBrush(Qt.BrushStyle.NoBrush))
        item.setZValue(5)
        item.setData(0, "axis_arrow:" + direction)
        self._language_items.append(item)

    # ------------------------------------------------------------ texts

    def _layout(self, item: gsi_chart_sheet.SheetText, n_legend: int) -> _Layout:
        inset = 0.004 * SCALE
        rect = self.box_rect(item.box).adjusted(inset, inset, -inset, -inset)
        if item.role == "legend":
            n = int(item.key.split("#")[1])
            h = rect.height() / max(n_legend, 1)
            row = QRectF(rect.x(), rect.y() + n * h, rect.width(), h)
            symbol = min(0.09 * rect.width(), 3.2 * h)
            return _Layout(item, row.adjusted(symbol, 0, 0, 0), Qt.AlignmentFlag.AlignLeft, True)
        if item.arrow == "right":
            rect = rect.adjusted(0, 0, -min(0.14 * rect.width(), 2.5 * rect.height()), 0)
        elif item.arrow in ("down", "up"):
            room = min(0.14 * rect.height(), 3 * rect.width())
            rect = rect.adjusted(0, 0, 0, -room) if item.arrow == "down" else rect.adjusted(0, room, 0, 0)
        if item.role == "body":
            return _Layout(item, rect, Qt.AlignmentFlag.AlignJustify, False)
        if item.role == "axis" or (item.role == "note" and item.vertical):
            # centred, but for the title of the column of types in flysch and the heterogeneous chart
            align = Qt.AlignmentFlag.AlignLeft if item.align == "left" else Qt.AlignmentFlag.AlignHCenter
            return _Layout(item, rect, align, True)
        # the structures of the general chart sit in the middle of their row, as in the original
        return _Layout(item, rect, Qt.AlignmentFlag.AlignLeft, item.key.startswith("row."))

    def _document(self, layout: _Layout, size: float) -> QTextDocument:
        doc = QTextDocument()
        doc.setDocumentMargin(0)
        font = self.chart_font()
        font.setPixelSize(max(1, round(size)))
        doc.setDefaultFont(font)
        option = QTextOption(layout.align)
        option.setWrapMode(QTextOption.WrapMode.WordWrap)
        doc.setDefaultTextOption(option)
        doc.setTextWidth(layout.line_width)
        doc.setHtml(_html(layout.item.runs))
        return doc

    @staticmethod
    def _fits_doc(doc: QTextDocument, layout: _Layout) -> bool:
        return doc.size().height() <= layout.room + 0.5 and doc.idealWidth() <= layout.line_width + 0.5

    def _fits(self, layout: _Layout, size: float) -> bool:
        return self._fits_doc(self._document(layout, size), layout)

    def _fit_sizes(self, layouts: list[_Layout]) -> dict[str, float]:
        """For each role, the largest whole size (scene units) at which every text of the role fits its box."""

        key = (self.chart_id, self.lang, QFontInfo(self.chart_font()).family())
        if key in _SIZES:
            return _SIZES[key]
        sizes: dict[str, float] = {}
        maxima = FONT_MAX[self.chart_id]
        for role in gsi_chart_sheet.ROLES:
            group = [lay for lay in layouts if lay.item.role == role]
            if not group:
                continue
            hi, lo = int(maxima[role]), int(math.ceil(maxima[role] * FONT_FLOOR))
            if all(self._fits(lay, hi) for lay in group):
                sizes[role] = hi
                continue
            best = lo  # never below the floor: if even that does not fit, the layout test fails
            a, b = lo, hi - 1
            while a <= b:
                mid = (a + b) // 2
                if all(self._fits(lay, mid) for lay in group):
                    best, a = mid, mid + 1
                else:
                    b = mid - 1
            sizes[role] = best
        _SIZES[key] = sizes
        return sizes

    def text_fits(self, key: str) -> bool:
        """Whether the drawn text ``key`` is inside its box (tests of spec 034)."""

        layout = self._layouts[key]
        return self._fits_doc(self.text_items[key].document(), layout)

    def _build_texts(self) -> None:
        scene = self.scene()
        for item in self._language_items:
            scene.removeItem(item)
        self._language_items = []
        self.text_items = {}
        col = self.colors()
        ink = col["ink"]
        items = gsi_chart_sheet.sheet_texts(self.chart_id, self.lang)
        n_legend = sum(1 for i in items if i.role == "legend")
        layouts = [self._layout(i, n_legend) for i in items]
        self._layouts = {lay.item.key: lay for lay in layouts}
        self.role_sizes = self._fit_sizes(layouts)
        for lay in layouts:
            size = self.role_sizes[lay.item.role]
            doc = self._document(lay, size)
            text = _SheetTextItem()
            text.setDocument(doc)
            doc.setParent(text)  # the item does not own a document it is given
            text.setDefaultTextColor(ink)
            text.setZValue(8)
            text.setData(0, lay.item.key)
            r = lay.rect
            shift = (lay.room - doc.size().height()) / 2 if lay.vcenter else 0.0
            if lay.item.vertical:
                # reads bottom to top: the text's x axis goes up the box, its lines stack to the right
                text.setRotation(-90)
                text.setPos(r.left() + max(shift, 0.0), r.bottom())
            else:
                text.setPos(r.left(), r.top() + max(shift, 0.0))
            scene.addItem(text)
            self._language_items.append(text)
            self.text_items[lay.item.key] = text
            box = self.box_rect(lay.item.box)
            gap = 0.01 * SCALE
            if lay.item.arrow == "right":
                self._block_arrow(QRectF(r.right() + gap, box.top(), box.right() - r.right() - 1.5 * gap, box.height()), "right", ink)
            elif lay.item.arrow == "down":
                self._block_arrow(QRectF(box.left(), r.bottom() + gap, box.width(), box.bottom() - r.bottom() - 1.2 * gap), "down", ink)
            elif lay.item.arrow == "up":
                self._block_arrow(QRectF(box.left(), box.top() + 0.4 * gap, box.width(), r.top() - box.top() - gap), "up", ink)
            if lay.item.symbol is not None:
                self._legend_symbol(lay, size, ink)
        # the N/A labels of the grid follow the chart language too
        for blank, u, v in self._na_cells:
            label = self._na_labels(blank)[gsi_charts.LANGUAGES.index(self.lang)]
            na = self._label(label, self.to_scene(u, v), NA_SIZE, ink, z=6, backdrop=col["paper"])
            na.setData(0, "na_label")
            self._language_items.append(na)

    def _legend_symbol(self, lay: _Layout, size: float, ink: QColor) -> None:
        box = self.box_rect(lay.item.box).adjusted(0.004 * SCALE, 0, 0, 0)
        r = lay.rect
        area = QRectF(box.left(), r.top(), r.left() - box.left() - 0.012 * SCALE, r.height())
        line_height = min(r.height(), size * 1.25)
        if lay.item.symbol == "na":
            t = gsi_charts.texts(self.chart_id, self.lang)
            at = QPointF(area.center().x(), r.top() + line_height / 2)
            self._language_items.append(self._label(t.get("na_label", "N/A"), at, size, ink, bold=True, z=8))
            return
        y = r.top() + line_height / 2
        self._language_items.extend(
            self._arrow([QPointF(area.left(), y), QPointF(area.right(), y)], ink, hollow=self.chart_id == "flysch_2000",
                        head=min(0.02 * SCALE, area.width() * 0.3), tag="legend_arrow")
        )

    # ------------------------------------------------------------ language

    def set_language(self, lang: str) -> None:
        """Only the texts are redrawn: the grid, the sketches, the picked point and the zoom stay (RF-13)."""

        if lang != self.lang:
            self.lang = lang
            self._build_texts()

    # ------------------------------------------------------------ zoom

    def fit_scale(self) -> float:
        """The scale that shows the whole chart (the room of the view without scroll bars)."""

        rect = self.sceneRect()
        view = self.maximumViewportSize()
        if rect.isEmpty() or view.width() <= 0 or view.height() <= 0:
            return 1.0
        return 0.998 * min(view.width() / rect.width(), view.height() / rect.height())

    def interface_letter(self) -> float:
        """Height in pixels of the interface's letter (the size the chart's texts are made readable to)."""

        font = self.font()  # the size asked for: the one the interface is laid out with
        if font.pixelSize() > 0:
            return float(font.pixelSize())
        return font.pointSizeF() * self.logicalDpiY() / 72.0

    def open_zoom(self) -> float:
        """The zoom a chart opens at (spec 034, RF-11, changed after T19); ``_open`` puts it at its grid.

        As wide as the view at most, and no larger than the size at which the texts of the rows and
        columns reach the letter of the interface; never smaller than the whole chart. Whole, at
        1366 × 768 those texts were 5–7 px and could not be read."""

        rect = self.sceneRect()
        room = self.maximumViewportSize()
        whole = self.fit_scale()
        labels = [self.role_sizes[r] for r in ("column", "type") if r in self.role_sizes]
        if rect.isEmpty() or room.width() <= 0 or not labels:
            return 1.0
        readable = self.interface_letter() / (min(labels) * whole)
        wide = 0.998 * room.width() / (rect.width() * whole)
        if rect.height() * whole * min(readable, wide) > room.height():
            # it will scroll up and down: the vertical scroll bar takes some of the width
            bar = self.style().pixelMetric(QStyle.PixelMetric.PM_ScrollBarExtent, None, self)
            wide = 0.998 * (room.width() - bar) / (rect.width() * whole)
        return min(max(min(readable, wide), 1.0), MAX_ZOOM)

    def _open(self) -> None:
        self.zoom = self.open_zoom()
        anchor = self.transformationAnchor()
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.NoAnchor)
        self._set_scale(self.fit_scale() * self.zoom)
        self.setTransformationAnchor(anchor)
        # at the grid, where the clicks go (option A of the owner, 2026-11-29): the whole grid if it fits, with
        # as much above it as fits (the foot of the column headings, where their names start); if not, from
        # the grid's top edge. From the title, the portrait general chart showed no grid at all.
        room = self.viewport().height() / self.scale_now()
        top = min(max(self.sy - room, self.sceneRect().top()), 0.0)
        self.centerOn(QPointF(self.sceneRect().center().x(), top + room / 2))

    def scale_now(self) -> float:
        return self.transform().m11()

    def _set_scale(self, s: float) -> None:
        self.resetTransform()
        self.scale(s, s)

    def fit(self) -> None:
        """The whole chart in the view («Fit» and Ctrl+0; RF-12)."""

        self.opening = False
        self.zoom = 1.0
        anchor = self.transformationAnchor()
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.NoAnchor)
        self._set_scale(self.fit_scale())
        self.setTransformationAnchor(anchor)
        self.centerOn(self.sceneRect().center())

    def zoom_by(self, factor: float, *, under_mouse: bool = False) -> None:
        """Zoom between the whole chart and MAX_ZOOM times it, under the cursor or at the centre (RF-12)."""

        new = min(max(self.zoom * factor, 1.0), MAX_ZOOM)
        self.opening = False
        if abs(new - self.zoom) < 1e-9:
            return
        if new == 1.0:
            self.fit()
            return
        anchor = self.transformationAnchor()
        if not under_mouse:
            self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        step = new / self.zoom
        self.zoom = new
        self.scale(step, step)
        self.setTransformationAnchor(anchor)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        # the zoom is kept relative to the whole chart: fitted stays fitted; not yet chosen, it opens again
        if self.opening:
            self._open()
        elif self.zoom == 1.0:
            self.fit()
        else:
            self._set_scale(self.fit_scale() * self.zoom)

    def showEvent(self, event) -> None:
        super().showEvent(event)
        if self.opening:
            self._open()
        elif self.zoom == 1.0:
            self.fit()

    def wheelEvent(self, event) -> None:
        mods = event.modifiers()
        delta = event.angleDelta().y() or event.angleDelta().x()
        if mods & Qt.KeyboardModifier.ControlModifier:
            self.zoom_by(1.15 ** (delta / 120.0), under_mouse=True)
            event.accept()
            return
        if mods & Qt.KeyboardModifier.ShiftModifier:
            bar = self.horizontalScrollBar()
            bar.setValue(bar.value() - delta)
            event.accept()
            return
        super().wheelEvent(event)

    def keyPressEvent(self, event) -> None:
        ctrl = bool(event.modifiers() & Qt.KeyboardModifier.ControlModifier)
        if event.matches(QKeySequence.StandardKey.ZoomIn) or (ctrl and event.key() in (Qt.Key.Key_Plus, Qt.Key.Key_Equal)):
            self.zoom_by(1.25)
        elif event.matches(QKeySequence.StandardKey.ZoomOut) or (ctrl and event.key() == Qt.Key.Key_Minus):
            self.zoom_by(1 / 1.25)
        elif ctrl and event.key() == Qt.Key.Key_0:
            self.fit()
        else:
            super().keyPressEvent(event)
            return
        event.accept()

    # ------------------------------------------------------------ picking

    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return
        self.setFocus(Qt.FocusReason.MouseFocusReason)
        self.set_point(*self.from_scene(self.mapToScene(event.position().toPoint())))
        event.accept()

    def mouseMoveEvent(self, event) -> None:
        self.hover_at(*self.from_scene(self.mapToScene(event.position().toPoint())))
        super().mouseMoveEvent(event)

    def leaveEvent(self, event) -> None:
        self.hover_at(None, None)
        super().leaveEvent(event)

    def hover_at(self, u: float | None, v: float | None) -> gsi_charts.ChartPick | None:
        """Highlight the row and the column under (u, v) and the type (RF-10); nothing outside the grid.

        Only the bands move: the chart is not drawn again (U17)."""

        result = None if u is None or v is None else gsi_charts.pick(self.chart_id, u, v)
        inside = result is not None and result.how != "outside"
        for item in (self._row_band, self._col_band, self._type_outline):
            item.setVisible(False)
        if inside:
            data = gsi_charts.chart(self.chart_id)
            ext = self.sheet.extent
            row = next((r for r in data["rows"] if r["key"] == result.row), None)
            col = next((c for c in data["columns"] if c["key"] == result.column), None)
            if row is not None:
                self._row_band.setRect(QRectF(ext.u0 * self.sx, row["v0"] * self.sy, (1 - ext.u0) * self.sx,
                                              (row["v1"] - row["v0"]) * self.sy))
                self._row_band.setVisible(True)
            if col is not None:
                self._col_band.setRect(QRectF(col["u0"] * self.sx, ext.v0 * self.sy, (col["u1"] - col["u0"]) * self.sx,
                                              (1 - ext.v0) * self.sy))
                self._col_band.setVisible(True)
            if result.types:
                label = result.types[0]
                boxes = [self.sheet.boxes[k] for k in ("sketch." + label, "type." + label) if k in self.sheet.boxes]
                if boxes:
                    rect = self.box_rect(boxes[0])
                    for b in boxes[1:]:
                        rect = rect.united(self.box_rect(b))
                    pad = 0.006 * SCALE
                    self._type_outline.setRect(rect.adjusted(-pad, -pad, pad, pad))
                    self._type_outline.setVisible(True)
        if self.on_hover is not None:
            self.on_hover(result if inside else None)
        return result

    def set_point(self, u: float, v: float) -> gsi_charts.ChartPick:
        result = gsi_charts.pick(self.chart_id, u, v)
        if result.how != "outside":
            self.point = (u, v)
            self._marker.setPos(self.to_scene(u, v))
            self._marker.setVisible(True)
            if self.on_pick is not None:
                self.on_pick(result)
        return result


class DigitizedGsiPage(QWidget):
    """Chart + quick pick by type + description of the picked cell."""

    def __init__(self, chart_id: str, theme: str = "light", lang: str = "en", on_change=None, parent=None) -> None:
        super().__init__(parent)
        self.chart_id = chart_id
        self.lang = lang
        self.on_change = on_change
        self.result: gsi_charts.ChartPick | None = None
        self.chart = DigitizedGsiChart(chart_id, theme, lang, on_pick=self._picked, on_hover=self._hovered)

        top = QHBoxLayout()
        self._hover = QLabel()
        self._hover.setMinimumWidth(260)
        top.addWidget(self._hover, stretch=1)
        self._type = QComboBox()
        types = gsi_charts.chart_types(chart_id)
        if types:
            self._type.addItem("", None)
            for label in types:
                self._type.addItem(label, label)
            self._type.activated.connect(self._type_chosen)
            self._type_label = QLabel()
            top.addWidget(self._type_label)
            top.addWidget(self._type)
        self._notes_button = QPushButton()
        self._notes_button.clicked.connect(self.show_notes)
        top.addWidget(self._notes_button)
        # spec 034, RF-12: back to the whole chart; the zoom shortcuts are told in its tooltip (U4)
        self.fit_button = QPushButton(tr("Fit"))
        self.fit_button.setToolTip(tr("Show the whole chart (Ctrl+0). Zoom with Ctrl + wheel or Ctrl + + / Ctrl + −."))
        self.fit_button.clicked.connect(self.chart.fit)
        top.addWidget(self.fit_button)

        self._details = QLabel()
        self._details.setWordWrap(True)
        self._details.setTextFormat(Qt.TextFormat.RichText)
        self._details.setMinimumHeight(64)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.addLayout(top)
        layout.addWidget(self.chart, stretch=1)
        layout.addWidget(self._details)
        self._retranslate()

    @property
    def value(self) -> float | None:
        return None if self.result is None or self.result.gsi is None else round(self.result.gsi, 1)

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.chart.set_language(lang)
        self._retranslate()

    def _retranslate(self) -> None:
        # spec 034, U14 (change after T19): the controls speak the interface's language, like the rest of the
        # dialog; the chart language is that of the chart's own texts (the drawing, the cell, the notes)
        if hasattr(self, "_type_label"):
            self._type_label.setText(tr("Type:"))
            self._type.setItemText(0, tr("(click on the chart)"))
        self._notes_button.setText(tr("Chart notes…"))
        self._reset_hover()
        self._show_details()

    def _type_chosen(self) -> None:
        label = self._type.currentData()
        if label is not None:
            center = gsi_charts.type_center(self.chart_id, label)
            if center is not None:
                self.chart.set_point(*center)

    def _hovered(self, result: gsi_charts.ChartPick | None) -> None:
        if result is None or result.how == "outside":
            self._reset_hover()
            return
        value = "N/A" if result.gsi is None else f"{result.gsi:.1f}"
        self._hover.setText(localize(f"GSI ≈ {value}") + f"  ·  {result.summary(self.lang)}")

    def _reset_hover(self) -> None:
        self._hover.setText(tr("Click on the chart to read GSI."))

    def _picked(self, result: gsi_charts.ChartPick) -> None:
        self.result = result
        if hasattr(self, "_type_label"):
            self._type.setCurrentIndex(max(0, self._type.findData(result.types[0])) if result.types else 0)
        self._show_details()
        if self.on_change is not None:
            self.on_change()

    def _show_details(self) -> None:
        r = self.result
        if r is None:
            self._details.setText("")
            return
        t = gsi_charts.texts(self.chart_id, self.lang)
        es = self.lang == "es"
        lines = [f"<b>{html.escape(r.summary(self.lang))}</b>"]
        if r.column is not None:
            col = t["columns"][r.column]
            lines.append(f'<i>{html.escape(col["label"])}</i>: {html.escape(col["description"])}')
        if r.types:
            desc = t.get("type_descriptions", {}).get(r.types[0], "")
            if desc:
                lines.append(f'<i>{"Tipo" if es else "Type"} {html.escape(r.types[0])}</i>: {html.escape(desc).replace(chr(10), " ")}')
        elif r.row is not None:
            row = t["rows"][r.row]
            if row.get("description"):
                lines.append(f'<i>{html.escape(row["label"])}</i>: {html.escape(row["description"])}')
        self._details.setText("<br>".join(lines))

    # ------------------------------------------------------------ notes

    def notes_html(self) -> str:
        data = gsi_charts.chart(self.chart_id)
        t = gsi_charts.texts(self.chart_id, self.lang)
        es = self.lang == "es"
        tx = t.get("texts", {})
        out = [f'<h3>{html.escape(t["title"])}</h3>']
        if t.get("caption"):
            out.append(f'<p><i>{html.escape(t["caption"])}</i></p>')
        instructions = html.escape(tx.get("instructions", ""))
        emphasis = html.escape(tx.get("emphasis", "") or "")
        if emphasis and emphasis in instructions:
            tag = "u" if tx.get("emphasis_style") == "underline" else "b"
            instructions = instructions.replace(emphasis, f"<{tag}>{emphasis}</{tag}>")
        if instructions:
            out.append(f"<p>{instructions}</p>")
        for key in ("box_note", "side_note"):
            if tx.get(key):
                out.append(f"<p>{html.escape(tx[key])}</p>")
        if data.get("arrows") and t.get("arrow_meaning"):
            arrows = ", ".join(f'{a["from"]}→{a["to"]}' for a in data["arrows"])
            out.append(f'<p>{"Flechas" if es else "Arrows"} ({arrows}): {html.escape(t["arrow_meaning"])}</p>')
        # spec 034: the legend of the original, symbol and meaning (the arrow is drawn, not written)
        for entry in tx.get("legend", []) or []:
            symbol = "→" if entry["symbol"] == "arrow" else html.escape(t.get("na_label", "N/A"))
            text = html.escape(entry["text"])
            out.append(f"<p><small>{symbol}{'' if text.startswith(':') else ' '}{text}</small></p>")
        q = data.get("quality", {})
        source = (
            f'<b>{"Fuente" if es else "Source"}:</b> {html.escape(data["citation"])}<br>'
            + (
                f'<b>Digitalización:</b> isolíneas digitalizadas de la fuente; error máximo en los puntos de control {q.get("max_abs_error_gsi", "?")} GSI. '
                "Carta redibujada a partir de los datos numéricos (no se reproduce la imagen original)."
                if es
                else f'<b>Digitization:</b> isolines digitized from the source; max. error at the control points {q.get("max_abs_error_gsi", "?")} GSI. '
                "Chart redrawn from the numeric data (the original image is not reproduced)."
            )
        )
        if self.lang == "es" and data["i18n"].get("note"):
            source += f'<br><small>{html.escape(data["i18n"]["note"])}</small>'
        out.append(f"<hr><p><small>{source}</small></p>")
        return "".join(out)

    def show_notes(self) -> None:
        dlg = QDialog(self)
        dlg.setWindowTitle((SHORT_NAMES_ES if self.lang == "es" else SHORT_NAMES).get(self.chart_id, self.chart_id))
        dlg.resize(720, 560)
        browser = QTextBrowser()
        browser.setHtml(self.notes_html())
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dlg.reject)
        layout = QVBoxLayout(dlg)
        layout.addWidget(browser)
        layout.addWidget(buttons)
        dlg.exec()
