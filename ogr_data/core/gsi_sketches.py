# SPDX-License-Identifier: AGPL-3.0-or-later
"""Sketches of the structures and types of the GSI charts, drawn by the program (spec 034).

The originals (Hoek and Marinos 2000; Marinos and Hoek 2001; V. Marinos
2007/2014) have a small drawing beside each structure or type. They are
not copied: each one is generated here from a *recipe* whose parameters
come from the words of its description (number of joint sets, persistence,
block shape, interlocking, proportion of sandstone, bed thickness, folding,
loose pieces, pockets of clay). The phrase that justifies each recipe is
kept with it (``Recipe.because``) and a test checks it is in the
description.

The generator is deterministic (a fixed seed per chart and key) and gives
strokes in the unit square, x to the right and y downwards; the window
stretches them to the sketch's box and draws them in the theme's text
colour. Beds are horizontal, so the sketch is generated with the real
proportion of its box (width / height) and only then scaled to the square.

No Qt here.
"""

from __future__ import annotations

import math
import random
import zlib
from dataclasses import dataclass, field
from functools import lru_cache

from . import gsi_charts

KINDS: tuple[str, ...] = ("intact", "joints", "folded_joints", "fragments", "laminated", "layered", "chaotic", "fragments_silt")
FOLDINGS: tuple[str, ...] = ("none", "gentle", "strong", "chaotic")
# thickness of a sandstone bed, as a fraction of the sketch height
_BED = {"thick": 0.24, "medium": 0.15, "thin": 0.06, "very_thin": 0.03}


@dataclass(frozen=True)
class Recipe:
    kind: str  # one of KINDS
    because: str  # the phrase of the (English) description that justifies the drawing
    folding: str = "none"  # one of FOLDINGS
    # fractured rock masses (general chart)
    joint_sets: int = 0
    persistence: float = 1.0  # trace length as a fraction of a full trace
    traces: int = 0  # intact: the few discontinuities drawn
    block_shape: str = ""  # "cubic", "angular", "mixed"
    interlock: float = 1.0  # 1 = pieces fitted together, 0 = loose pieces apart
    # layered rock masses (flysch, heterogeneous)
    sandstone: float | None = None  # fraction of the thickness that is sandstone
    beds: str = "medium"  # thickness of the sandstone beds (_BED)
    laminated_siltstone: bool = True  # stratification visible inside the siltstone
    very_blocky_sandstone: bool = False
    wavy_shale: bool = False
    broken_layers: bool = False  # sandstone layers broken into lenses (chaotic)
    fragments: bool = False  # loose rock pieces
    clay_pockets: bool = False
    intensity: float = 1.0  # chaotic: how much the laminae are folded


RECIPES: dict[str, dict[str, Recipe]] = {
    "general_2000": {
        "intact_massive": Recipe("intact", "few widely spaced discontinuities", traces=2),
        "blocky": Recipe("joints", "cubical blocks formed by three intersecting discontinuity sets",
                         joint_sets=3, persistence=1.0, block_shape="cubic", interlock=1.0),
        "very_blocky": Recipe("joints", "multi-faceted angular blocks formed by 4 or more joint sets",
                              joint_sets=5, persistence=0.6, block_shape="angular", interlock=0.8),
        "blocky_disturbed_seamy": Recipe("folded_joints", "folded with angular blocks", folding="gentle",
                                         block_shape="angular", interlock=0.6),
        "disintegrated": Recipe("fragments", "mixture of angular and rounded rock pieces", block_shape="mixed",
                                interlock=0.2, fragments=True),
        "laminated_sheared": Recipe("laminated", "close spacing of weak schistosity or shear planes", interlock=0.0),
    },
    "flysch_2000": {
        "A": Recipe("layered", "Thick bedded, very blocky sandstone", sandstone=0.95, beds="thick",
                    very_blocky_sandstone=True, laminated_siltstone=False),
        "B": Recipe("layered", "Sandstone with thin interlayers of siltstone", sandstone=0.8, beds="thick",
                    laminated_siltstone=False),
        "C": Recipe("layered", "Sandstone and siltstone in similar amounts", sandstone=0.5, beds="medium"),
        "D": Recipe("layered", "Siltstone or silty shale with sandstone layers", sandstone=0.3, beds="medium"),
        "E": Recipe("layered", "Weak siltstone or clayey shale with sandstone layers", sandstone=0.2, beds="thin",
                    wavy_shale=True),
        "F": Recipe("chaotic", "broken and deformed sandstone layers forming an almost chaotic structure",
                    folding="chaotic", broken_layers=True),
        "G": Recipe("layered", "with or without a few very thin sandstone layers", sandstone=0.05, beds="very_thin"),
        "H": Recipe("chaotic", "chaotic structure with pockets of clay", folding="chaotic", fragments=True,
                    clay_pockets=True),
    },
    "heterogeneous_marinos_2007": {
        "I": Recipe("layered", "thick to medium thickness sandstone beds with sporadic thin films of siltstone",
                    sandstone=0.85, beds="thick", laminated_siltstone=False),
        "II": Recipe("layered", "massive siltstone (stratification planes are imperceptible)", sandstone=0.12,
                     beds="thin", laminated_siltstone=False),
        "III": Recipe("layered", "Moderately disturbed sandstones with thin films of interlayers of siltstone",
                      sandstone=0.8, beds="medium", folding="gentle", laminated_siltstone=False),
        "IV": Recipe("layered", "Moderately disturbed rockmass with sandstone and siltstone similar amounts",
                     sandstone=0.5, beds="medium", folding="gentle"),
        "V": Recipe("layered", "Moderately disturbed siltstones with sandstone interlayers", sandstone=0.3,
                    beds="medium", folding="gentle"),
        "VI": Recipe("layered", "Moderately disturbed siltstones with sparse sandstone interlayers", sandstone=0.15,
                     beds="thin", folding="gentle"),
        "VII": Recipe("layered", "Strongly disturbed, folded rockmass that retains its structure", sandstone=0.5,
                      beds="medium", folding="strong"),
        "VIII": Recipe("layered", "siltstones and sandstone interlayers. The structure is retained", sandstone=0.3,
                       beds="thin", folding="strong"),
        "IX": Recipe("fragments_silt", "mainly brittle material is present with some disturbed siltstones between rock pieces",
                     folding="strong", block_shape="angular", interlock=0.4, fragments=True),
        "X": Recipe("chaotic", "broken and deformed sandstone layers forming an almost chaotic stucture",
                    folding="chaotic", broken_layers=True),
        "XI": Recipe("chaotic", "chaotic structure with pockets of clay", folding="chaotic", fragments=True,
                     clay_pockets=True, intensity=1.4),
    },
}


def description(chart_id: str, key: str) -> str:
    """The English description of a structure (general chart) or a type, as the original writes it."""

    t = gsi_charts.texts(chart_id, "en")
    if t.get("type_descriptions"):
        return t["type_descriptions"][key]
    row = t["rows"][key]
    return f'{row["label"]} - {row["description"]}'


# ------------------------------------------------------------------ strokes

Point = tuple[float, float]


@dataclass(frozen=True)
class Stroke:
    points: tuple[Point, ...]
    closed: bool = False
    weight: float = 1.0  # relative pen width: 0.6 fine (laminae), 1 normal, 1.3 bed boundaries


@dataclass(frozen=True)
class Sketch:
    chart_id: str
    key: str
    recipe: Recipe
    aspect: float  # width / height of the box it was generated for
    strokes: tuple[Stroke, ...]
    # layered sketches: the beds crossed by the vertical line through the centre, (lithology, top, bottom),
    # lithology "sandstone" or "siltstone", in the unit square
    column: tuple[tuple[str, float, float], ...] = field(default_factory=tuple)

    def sandstone_fraction(self) -> float:
        total = sum(b - a for _, a, b in self.column)
        sand = sum(b - a for lith, a, b in self.column if lith == "sandstone")
        return sand / total if total else 0.0


class _Pen:
    """Collects strokes in a W × 1 box and returns them in the unit square."""

    def __init__(self, width: float) -> None:
        self.w = width
        self.strokes: list[Stroke] = []
        self.holes: list[list[Point]] = []  # polygons the fine lines do not cross

    def _inside(self, p: Point) -> bool:
        return -1e-9 <= p[0] <= self.w + 1e-9 and -1e-9 <= p[1] <= 1 + 1e-9

    def _in_hole(self, p: Point) -> bool:
        return any(_point_in_polygon(p, h) for h in self.holes)

    def line(self, points: list[Point], weight: float = 1.0, *, cut: bool = True) -> None:
        """A polyline, split where it leaves the box or (``cut``) enters a hole."""

        run: list[Point] = []
        for p in points:
            if self._inside(p) and not (cut and self._in_hole(p)):
                run.append(p)
            else:
                self._flush(run, weight)
                run = []
        self._flush(run, weight)

    def segment(self, a: Point, b: Point, weight: float = 1.0) -> None:
        clipped = _clip_segment(a, b, self.w)
        if clipped is not None:
            self.strokes.append(self._norm(clipped, False, weight))

    def polygon(self, points: list[Point], weight: float = 1.0, *, hole: bool = True) -> None:
        if all(self._inside(p) for p in points):
            self.strokes.append(self._norm(points, True, weight))
            if hole:
                self.holes.append(points)

    def _flush(self, run: list[Point], weight: float) -> None:
        if len(run) >= 2:
            self.strokes.append(self._norm(run, False, weight))

    def _norm(self, points: list[Point], closed: bool, weight: float) -> Stroke:
        pts = tuple((min(max(x / self.w, 0.0), 1.0), min(max(y, 0.0), 1.0)) for x, y in points)
        return Stroke(pts, closed, weight)


def _point_in_polygon(p: Point, poly: list[Point]) -> bool:
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def _clip_segment(a: Point, b: Point, w: float) -> tuple[Point, Point] | None:
    """Liang-Barsky clipping of a segment to [0, w] × [0, 1]."""

    x0, y0 = a
    dx, dy = b[0] - x0, b[1] - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0), (dx, w - x0), (-dy, y0), (dy, 1 - y0)):
        if abs(p) < 1e-12:
            if q < 0:
                return None
            continue
        r = q / p
        if p < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return None
    return (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)


def _rng(chart_id: str, key: str) -> random.Random:
    return random.Random(zlib.crc32(f"{chart_id}:{key}".encode()))


def _blob(cx: float, cy: float, r: float, rng: random.Random, *, angular: bool, stretch: float = 1.0, angle: float = 0.0) -> list[Point]:
    """A rock piece: few vertices and irregular radii if angular, many and smooth if rounded."""

    n = rng.randint(5, 7) if angular else 14
    phase = rng.uniform(0, 2 * math.pi)
    radii = [r * (rng.uniform(0.82, 1.0) if angular else 0.85 + 0.15 * math.sin(3 * i * 2 * math.pi / n + phase)) for i in range(n)]
    # angular: vertices spread round the centre (jittered, not clustered), so the piece is a full polygon
    angles = [2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n for i in range(n)] if angular else [2 * math.pi * i / n for i in range(n)]
    ca, sa = math.cos(angle), math.sin(angle)
    out = []
    for t, rr in zip(angles, radii):
        x, y = rr * math.cos(t) * stretch, rr * math.sin(t)
        out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return out


def _lens(cx: float, cy: float, length: float, thick: float, angle: float, rng: random.Random) -> list[Point]:
    """A lens: a broken piece of a sandstone layer, or a pocket of clay."""

    n = 16
    ca, sa = math.cos(angle), math.sin(angle)
    top, bottom = [], []
    skew = rng.uniform(-0.25, 0.25)
    for i in range(n + 1):
        t = -1 + 2 * i / n
        x = t * length / 2
        h = thick / 2 * (1 - t * t) ** 0.6 * (1 + skew * t)
        top.append((x, -h))
        bottom.append((x, h))
    pts = top + bottom[::-1][1:-1]
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


# ------------------------------------------------------------- fractured


def _intact(pen: _Pen, r: Recipe, rng: random.Random) -> None:
    w = pen.w
    for i in range(r.traces):
        cx = w * (0.38 + 0.3 * i) + rng.uniform(-0.05, 0.05) * w
        cy = 0.33 + 0.36 * i + rng.uniform(-0.04, 0.04)
        angle = math.radians(-32 + rng.uniform(-6, 6))
        half = 0.22 * w
        pen.segment((cx - half * math.cos(angle), cy - half * math.sin(angle)),
                    (cx + half * math.cos(angle), cy + half * math.sin(angle)))


def _joint_set_angles(r: Recipe, rng: random.Random) -> list[float]:
    if r.block_shape == "cubic":
        base = rng.uniform(15, 30)
        return [base, base + 90, base + 50]  # two orthogonal sets (cubes) and a third oblique one
    step = 180 / r.joint_sets
    base = rng.uniform(0, step)
    return [base + i * step + rng.uniform(-6, 6) for i in range(r.joint_sets)]


def _joints(pen: _Pen, r: Recipe, rng: random.Random) -> None:
    if r.persistence < 1.0:
        _joint_network(pen, r, rng)
        return
    w = pen.w
    diag = math.hypot(w, 1)
    for n, deg in enumerate(_joint_set_angles(r, rng)):
        a = math.radians(deg)
        d = (math.cos(a), math.sin(a))
        nrm = (-d[1], d[0])
        spacing = (0.17 if n < 2 else 0.3) if r.block_shape == "cubic" else 0.17
        offset = rng.uniform(0, spacing)
        t = -diag / 2 + offset
        while t < diag / 2:
            cx, cy = w / 2 + nrm[0] * t, 0.5 + nrm[1] * t
            pen.segment((cx - d[0] * diag, cy - d[1] * diag), (cx + d[0] * diag, cy + d[1] * diag))
            t += spacing * rng.uniform(0.8, 1.2)


def _split(poly: list[Point], c: Point, d: Point) -> tuple[list[Point], list[Point], tuple[Point, Point]] | None:
    """Cut a convex polygon by the line through c along d: the two halves and the chord."""

    def side(p: Point) -> float:
        return (p[0] - c[0]) * d[1] - (p[1] - c[1]) * d[0]

    left: list[Point] = []
    right: list[Point] = []
    chord: list[Point] = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        sp, sq = side(p), side(q)
        (left if sp >= 0 else right).append(p)
        if (sp >= 0) != (sq >= 0):
            k = sp / (sp - sq)
            x = (p[0] + k * (q[0] - p[0]), p[1] + k * (q[1] - p[1]))
            left.append(x)
            right.append(x)
            chord.append(x)
    if len(chord) != 2 or len(left) < 3 or len(right) < 3:
        return None
    return left, right, (chord[0], chord[1])


def _area(poly: list[Point]) -> float:
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))) / 2


def _joint_network(pen: _Pen, r: Recipe, rng: random.Random) -> None:
    """Non-persistent joints of several sets: the box is cut again and again, each cut across one block
    only, so every trace ends on another one and the blocks are many-faced and angular."""

    w = pen.w
    angles = [math.radians(a) for a in _joint_set_angles(r, rng)]
    blocks = [[(0.0, 0.0), (w, 0.0), (w, 1.0), (0.0, 1.0)]]
    target = 0.02 * (0.6 + r.persistence)  # block size where the cutting stops
    n = 0
    while n < 200:
        blocks.sort(key=_area)
        big = blocks[-1]
        if _area(big) < target:
            break
        cx = sum(p[0] for p in big) / len(big)
        cy = sum(p[1] for p in big) / len(big)
        size = _area(big) ** 0.5
        a = angles[n % len(angles)] + math.radians(rng.uniform(-4, 4))
        cut = _split(big, (cx + rng.uniform(-0.2, 0.2) * size, cy + rng.uniform(-0.2, 0.2) * size), (math.cos(a), math.sin(a)))
        n += 1
        if cut is None:
            continue
        left, right, (p, q) = cut
        if min(_area(left), _area(right)) < 0.2 * _area(big):
            continue
        blocks[-1:] = [left, right]
        pen.segment(p, q)


def _fold(folding: str, w: float, rng: random.Random):
    """Displacement of the beds, y -> y + D(x); the same for every boundary, so thicknesses are kept."""

    phase = rng.uniform(0, 2 * math.pi)
    if folding == "gentle":
        amp, wave = 0.05, 1.3 * w
    elif folding == "strong":
        amp, wave = 0.16, 0.75 * w
    else:
        return lambda x: 0.0
    return lambda x: amp * math.sin(2 * math.pi * x / wave + phase)


def _xs(w: float, n: int = 48) -> list[float]:
    return [w * i / (n - 1) for i in range(n)]


def _folded_joints(pen: _Pen, r: Recipe, rng: random.Random) -> None:
    w = pen.w
    fold = _fold(r.folding, w, rng)
    spacing = 0.13
    tops = [-0.1 + spacing * i + rng.uniform(-0.02, 0.02) for i in range(11)]
    for y in tops:
        pen.line([(x, y + fold(x)) for x in _xs(w)], 1.3)  # persistent bedding
    for y0, y1 in zip(tops, tops[1:]):
        x = rng.uniform(0, 0.15) * w
        while x < w:
            tilt = rng.uniform(-0.35, 0.35) * (y1 - y0)
            pen.segment((x, y0 + fold(x)), (x + tilt, y1 + fold(x + tilt)))
            x += w * rng.uniform(0.12, 0.28)


def _fragments(pen: _Pen, r: Recipe, rng: random.Random, *, size: float = 0.2) -> None:
    """Loose rock pieces of mixed sizes, packed with gaps that grow as the interlocking falls."""

    w = pen.w
    gap = 0.008 + 0.02 * (1 - r.interlock)
    placed: list[tuple[float, float, float]] = []
    # big pieces first, the small ones fill the gaps between them
    for share, count in ((1.0, 4), (0.8, 8), (0.62, 14), (0.47, 24), (0.33, 40)):
        for _ in range(count):
            radius = size / 2 * share * rng.uniform(0.9, 1.1)
            for _attempt in range(40):
                cx, cy = rng.uniform(radius, w - radius), rng.uniform(radius, 1 - radius)
                if all(math.hypot(cx - x, cy - y) >= radius + rr + gap for x, y, rr in placed):
                    placed.append((cx, cy, radius))
                    break
    for cx, cy, radius in placed:
        angular = r.block_shape == "angular" or (r.block_shape == "mixed" and rng.random() < 0.55)
        stretch = rng.uniform(0.85, 1.2)
        pen.polygon(_blob(cx, cy, radius / stretch, rng, angular=angular, stretch=stretch, angle=rng.uniform(0, math.pi)))


def _laminated(pen: _Pen, r: Recipe, rng: random.Random) -> None:
    w = pen.w
    n = 17
    for i in range(n + 4):
        base = -0.1 + 1.2 * i / (n + 3)
        a1, a2 = rng.uniform(0.03, 0.07), rng.uniform(0.01, 0.03)
        p1, p2 = rng.uniform(0, 2 * math.pi), rng.uniform(0, 2 * math.pi)
        l1, l2 = w * rng.uniform(0.9, 1.4), w * rng.uniform(0.35, 0.5)
        pen.line([(x, base + a1 * math.sin(2 * math.pi * x / l1 + p1 + 2.2 * base) + a2 * math.sin(2 * math.pi * x / l2 + p2)) for x in _xs(w, 60)], 0.8)


# --------------------------------------------------------------- layered


def _bed_sequence(r: Recipe, rng: random.Random, fold, w: float) -> list[tuple[str, float, float]]:
    """Alternating sandstone and siltstone beds; the phase is chosen so the centre column has the recipe's fraction."""

    f = float(r.sandstone or 0.0)
    ts = _BED[r.beds]
    tm = ts * (1 - f) / f if f > 0 else 1.0
    tm = max(tm, 0.012)
    cycle = ts + tm
    shift = fold(w / 2)
    best: tuple[float, list[tuple[str, float, float]]] | None = None
    for _ in range(24):
        y = -0.4 - rng.uniform(0, cycle)
        beds = []
        while y < 1.4:
            s = ts * rng.uniform(0.85, 1.15)
            m = tm * rng.uniform(0.85, 1.15)
            beds.append(("sandstone", y, y + s))
            beds.append(("siltstone", y + s, y + s + m))
            y += s + m
        column = _column(beds, shift)
        sand = sum(b - a for lith, a, b in column if lith == "sandstone")
        error = abs(sand - f)
        if best is None or error < best[0]:
            best = (error, beds)
    assert best is not None
    return best[1]


def _column(beds, shift: float) -> list[tuple[str, float, float]]:
    out = []
    for lith, a, b in beds:
        a, b = max(a + shift, 0.0), min(b + shift, 1.0)
        if b > a:
            out.append((lith, a, b))
    return out


def _layered(pen: _Pen, r: Recipe, rng: random.Random) -> tuple[tuple[str, float, float], ...]:
    w = pen.w
    fold = _fold(r.folding, w, rng)
    beds = _bed_sequence(r, rng, fold, w)
    xs = _xs(w)
    for lith, top, bottom in beds:
        thick = bottom - top
        if lith == "sandstone":
            pen.line([(x, top + fold(x)) for x in xs], 1.3)
            pen.line([(x, bottom + fold(x)) for x in xs], 1.3)
            # joints across the sandstone beds, roughly normal to the bedding
            step = max(thick * (0.7 if r.very_blocky_sandstone else 1.3), 0.06) * w ** 0.5
            x = rng.uniform(0, step)
            while x < w:
                tilt = rng.uniform(-0.25, 0.25) * thick
                pen.segment((x, top + fold(x)), (x + tilt, bottom + fold(x + tilt)), 0.9)
                if r.very_blocky_sandstone and rng.random() < 0.7:
                    # very blocky: oblique joints between the normal ones
                    y0 = top + rng.uniform(0.1, 0.5) * thick
                    dx = rng.choice((-1, 1)) * rng.uniform(0.3, 0.6) * step
                    pen.segment((x, y0 + fold(x)), (x + dx, y0 + rng.uniform(0.3, 0.5) * thick + fold(x + dx)), 0.9)
                x += step * rng.uniform(0.7, 1.3)
        elif r.laminated_siltstone and thick > 0.03:
            # laminae of the siltstone or shale, parallel to the bedding (wavy in a weak shale)
            n = max(1, int(thick / 0.022))
            for k in range(1, n + 1):
                y = top + thick * k / (n + 1)
                if r.wavy_shale:
                    a, p, l = rng.uniform(0.004, 0.01), rng.uniform(0, 6.3), w * rng.uniform(0.3, 0.6)
                    pen.line([(x, y + fold(x) + a * math.sin(2 * math.pi * x / l + p)) for x in xs], 0.6)
                else:
                    x0 = rng.uniform(0, 0.25) * w
                    x1 = w - rng.uniform(0, 0.25) * w
                    pen.line([(x, y + fold(x)) for x in xs if x0 <= x <= x1], 0.6)
    return tuple(_column(beds, fold(w / 2)))


def _chaotic(pen: _Pen, r: Recipe, rng: random.Random) -> None:
    w = pen.w
    k = r.intensity
    # 1) the hard pieces first, so the laminae flow round them
    if r.broken_layers:
        # broken and deformed sandstone layers: lenses strung along three folded levels
        for level in (0.22, 0.52, 0.8):
            level += rng.uniform(-0.04, 0.04)
            x = rng.uniform(0.0, 0.15) * w
            while x < w:
                length = w * rng.uniform(0.18, 0.32)
                cx = x + length / 2
                cy = level + 0.1 * math.sin(2 * math.pi * cx / (0.8 * w) + 3 * level)
                slope = 0.1 * 2 * math.pi / (0.8 * w) * math.cos(2 * math.pi * cx / (0.8 * w) + 3 * level)
                angle = math.atan(slope) + rng.uniform(-0.35, 0.35)
                lens = _lens(cx, cy, length, rng.uniform(0.045, 0.07), angle, rng)
                pen.polygon(lens, 1.2)
                x += length + w * rng.uniform(0.06, 0.14)
    if r.clay_pockets:
        for _ in range(3 if k <= 1 else 4):
            for _attempt in range(20):
                cx, cy = rng.uniform(0.2, 0.8) * w, rng.uniform(0.15, 0.85)
                lens = _lens(cx, cy, w * rng.uniform(0.25, 0.38), rng.uniform(0.08, 0.13), rng.uniform(-0.5, 0.5), rng)
                if all(not _point_in_polygon(p, h) for h in pen.holes for p in lens) and all(
                    -0.0 <= x <= w and 0 <= y <= 1 for x, y in lens
                ):
                    pen.polygon(lens, 1.0)
                    break
    if r.fragments:
        # thin layers of sandstone transformed into small rock pieces
        placed = 0
        for _attempt in range(200):
            if placed >= (9 if k <= 1 else 12):
                break
            cx, cy = rng.uniform(0.08, 0.92) * w, rng.uniform(0.08, 0.92)
            piece = _blob(cx, cy, rng.uniform(0.025, 0.045), rng, angular=True, angle=rng.uniform(0, math.pi))
            if not any(_point_in_polygon(p, h) for h in pen.holes for p in piece) and not any(
                _point_in_polygon(p, piece) for h in pen.holes for p in h
            ):
                pen.polygon(piece, 1.1)
                placed += 1
    # 2) the sheared siltstone or shale: laminae folded more and more out of step with depth
    n = 26
    for i in range(n):
        base = -0.15 + 1.3 * i / (n - 1)
        amp = 0.09 * k * rng.uniform(0.7, 1.2)
        wave = w * rng.uniform(0.55, 0.8) / k
        phase = 2.6 * k * base + rng.uniform(-0.3, 0.3)
        pen.line([(x, base + amp * math.sin(2 * math.pi * x / wave + phase) + 0.03 * k * math.sin(5.3 * x / w + 7 * base)) for x in _xs(w, 70)], 0.6)


def _fragments_silt(pen: _Pen, r: Recipe, rng: random.Random) -> None:
    _fragments(pen, r, rng, size=0.24)
    w = pen.w
    # some disturbed siltstone between the rock pieces
    for i in range(9):
        base = 0.05 + 0.9 * i / 8 + rng.uniform(-0.03, 0.03)
        amp, wave, phase = rng.uniform(0.02, 0.05), w * rng.uniform(0.4, 0.7), rng.uniform(0, 6.3)
        pen.line([(x, base + amp * math.sin(2 * math.pi * x / wave + phase)) for x in _xs(w, 60)], 0.6)


_GENERATORS = {
    "intact": _intact,
    "joints": _joints,
    "folded_joints": _folded_joints,
    "fragments": _fragments,
    "laminated": _laminated,
    "chaotic": _chaotic,
    "fragments_silt": _fragments_silt,
}


def box_aspect(chart_id: str, key: str) -> float:
    """Width / height of the sketch's box in the chart (spec 034 layout)."""

    from . import gsi_chart_sheet

    s = gsi_chart_sheet.sheet(chart_id)
    box = s.boxes["sketch." + key]
    return box.width / box.height * s.grid_aspect


@lru_cache(maxsize=None)
def sketch(chart_id: str, key: str, aspect: float | None = None) -> Sketch:
    """The strokes of one sketch, in the unit square (x right, y down); the same every time."""

    recipe = RECIPES[chart_id][key]
    a = aspect if aspect is not None else box_aspect(chart_id, key)
    rng = _rng(chart_id, key)
    pen = _Pen(a)
    column: tuple[tuple[str, float, float], ...] = ()
    if recipe.kind == "layered":
        column = _layered(pen, recipe, rng)
    else:
        _GENERATORS[recipe.kind](pen, recipe, rng)
    return Sketch(chart_id, key, recipe, a, tuple(pen.strokes), column)
