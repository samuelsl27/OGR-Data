# SPDX-License-Identifier: AGPL-3.0-or-later
"""Variables and layout of the Stress Path Graphs (spec 042).

The reference program lets each axis of a Stress Path Graph show one of
27 variables (Axis Type of its Graph Editor, private captures of
2026-11-23), in this order: the six strain components (ZZ is the axial
strain), the six effective stress components (ZZ is the axial stress),
volumetric and deviatoric strain, p, q, sigma1, sigma2, sigma3, the pore
water pressure and seven totals (XX, YY, ZZ, p, sigma1, sigma2, sigma3;
the total shear components are the effective ones).

Every series (a lab stress path, spec 021, or a simulated test, spec 013)
becomes one common state: six effective stresses, six strains and the
pore pressure per step. Each variable is defined from that state, so all
the graphs read the same numbers. Compression positive, stresses in kPa,
shear strains engineering (gamma = 2 epsilon), as the simulation keeps
them and the simple-shear path table holds them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

import numpy as np

from .graph_options import PlotOptions

STRESS = "stress"
STRAIN = "strain"


@dataclass(frozen=True)
class Variable:
    key: str  # stored in the project
    name: str  # English: the translation key, the CSV text and the axis label
    kind: str  # STRESS (kPa, shown in the display unit) or STRAIN (no unit)


#: The 27 variables in the order of the reference program's Axis Type combo.
VARIABLES: tuple[Variable, ...] = (
    Variable("strain_xx", "Strain XX", STRAIN),
    Variable("strain_yy", "Strain YY", STRAIN),
    Variable("axial_strain", "Axial Strain", STRAIN),
    Variable("strain_xy", "Shear Strain XY", STRAIN),
    Variable("strain_xz", "Shear Strain XZ", STRAIN),
    Variable("strain_zy", "Shear Strain ZY", STRAIN),
    Variable("stress_xx", "Stress XX", STRESS),
    Variable("stress_yy", "Stress YY", STRESS),
    Variable("axial_stress", "Axial Stress", STRESS),
    Variable("stress_xy", "Shear Stress XY", STRESS),
    Variable("stress_xz", "Shear Stress XZ", STRESS),
    Variable("stress_zy", "Shear Stress ZY", STRESS),
    Variable("volumetric_strain", "Volumetric Strain", STRAIN),
    Variable("deviatoric_strain", "Deviatoric Strain", STRAIN),
    Variable("p", "p", STRESS),
    Variable("q", "q", STRESS),
    Variable("sigma1", "sigma1", STRESS),
    Variable("sigma2", "sigma2", STRESS),
    Variable("sigma3", "sigma3", STRESS),
    Variable("pore_pressure", "Pore Water Pressure", STRESS),
    Variable("total_stress_xx", "Total Stress XX", STRESS),
    Variable("total_stress_yy", "Total Stress YY", STRESS),
    Variable("total_axial_stress", "Total Axial Stress", STRESS),
    Variable("total_p", "Total p", STRESS),
    Variable("total_sigma1", "Total sigma1", STRESS),
    Variable("total_sigma2", "Total sigma2", STRESS),
    Variable("total_sigma3", "Total sigma3", STRESS),
)
BY_KEY: dict[str, Variable] = {v.key: v for v in VARIABLES}
#: English names, for the interface's dictionaries (spec 024).
NAMES: tuple[str, ...] = tuple(v.name for v in VARIABLES)


def variable(key: str) -> Variable:
    return BY_KEY[key]


# ------------------------------------------------------------ the state of a series

#: Order of the components of the common state.
COMPONENTS = ("xx", "yy", "zz", "xy", "xz", "zy")

# A simulation keeps (a, x, y, a-x, x-y, a-y), a the axial (vertical)
# direction; the General Test names them EpsilonZZ, EpsilonXX, EpsilonYY,
# GammaZX, GammaXY, GammaZY. Indices of the simulation's columns for
# (xx, yy, zz, xy, xz, zy): the biaxial test loads in X, as the SigmaXX
# column of its path table. Simple shear swaps x and y so that its shear
# lands on ZY, the component its path table names (SigmaZY, EpsilonZY): an
# OGR convention, not verified in the reference program.
_ORIENTATION = (1, 2, 0, 4, 3, 5)
_SIMPLE_SHEAR_ORIENTATION = (2, 1, 0, 4, 5, 3)


@dataclass
class SeriesState:
    """Per-step effective stresses (kPa), engineering strains and pore pressure (kPa).

    ``stress`` and ``strain`` are (n, 6) in the order of :data:`COMPONENTS`.
    ``deviatoric_strain`` is the source's own definition (the one the
    graphs have drawn since specs 013 and 021): sqrt(2/3 e:e) signed with
    the loading for a simulation, 2/3 (ea - er) for a lab path.
    """

    stress: np.ndarray
    strain: np.ndarray
    pore_pressure: np.ndarray
    deviatoric_strain: np.ndarray

    def __post_init__(self) -> None:
        self._principal: np.ndarray | None = None

    @property
    def steps(self) -> int:
        return len(self.pore_pressure)

    def principal(self) -> np.ndarray:
        """(n, 3) eigenvalues of the effective stress tensor, ascending (sigma3, sigma2, sigma1)."""

        if self._principal is None:
            s = self.stress
            tensors = np.empty((len(s), 3, 3))
            tensors[:, 0, 0], tensors[:, 1, 1], tensors[:, 2, 2] = s[:, 0], s[:, 1], s[:, 2]
            tensors[:, 0, 1] = tensors[:, 1, 0] = s[:, 3]
            tensors[:, 0, 2] = tensors[:, 2, 0] = s[:, 4]
            tensors[:, 1, 2] = tensors[:, 2, 1] = s[:, 5]
            self._principal = np.linalg.eigvalsh(tensors) if len(s) else np.zeros((0, 3))
        return self._principal

    def values(self, key: str) -> np.ndarray:
        """The variable ``key`` at every step: kPa for stresses, as given for strains.

        p' = (sxx + syy + szz)/3; q = sqrt(3 J2), unsigned (the reference
        program plots q unsigned, spec 021); ev = exx + eyy + ezz; totals
        add the pore pressure to the normal and principal stresses.
        """

        s, e, u = self.stress, self.strain, self.pore_pressure
        component = {
            "strain_xx": e[:, 0], "strain_yy": e[:, 1], "axial_strain": e[:, 2],
            "strain_xy": e[:, 3], "strain_xz": e[:, 4], "strain_zy": e[:, 5],
            "stress_xx": s[:, 0], "stress_yy": s[:, 1], "axial_stress": s[:, 2],
            "stress_xy": s[:, 3], "stress_xz": s[:, 4], "stress_zy": s[:, 5],
        }
        if key in component:
            return np.array(component[key], dtype=float)
        if key == "volumetric_strain":
            return e[:, :3].sum(axis=1)
        if key == "deviatoric_strain":
            return np.array(self.deviatoric_strain, dtype=float)
        if key == "p":
            return s[:, :3].mean(axis=1)
        if key == "q":
            normal = 0.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2 + (s[:, 2] - s[:, 0]) ** 2)
            return np.sqrt(normal + 3.0 * (s[:, 3] ** 2 + s[:, 4] ** 2 + s[:, 5] ** 2))
        principal = {"sigma3": 0, "sigma2": 1, "sigma1": 2}
        if key in principal:
            return self.principal()[:, principal[key]].copy()
        if key == "pore_pressure":
            return np.array(u, dtype=float)
        if key.startswith("total_"):
            effective = {"total_stress_xx": "stress_xx", "total_stress_yy": "stress_yy",
                         "total_axial_stress": "axial_stress"}.get(key, key[len("total_"):])
            return self.values(effective) + u
        raise KeyError(key)


#: Why a series is not drawn on the Stress Path Graphs (English; shown translated, RF-4).
NOT_VERIFIED = "the stress invariants of this configuration are not verified (spec 021)"
NOT_SIMULATED = "not simulated: {0}"  # {0}: the simulation's message


def from_stress_path(path) -> SeriesState | None:
    """The state of a lab stress path (core.states.StressPath), or None if it is not drawn.

    Drawn paths (uniaxial, triaxial with axial loading, spec 021) are
    axisymmetric: XX = YY = the radial stress and strain, ZZ the axial
    ones, no shear; sigma2 is then the radial stress. The pore pressure is
    the table's column of an undrained path, 0 otherwise (RF-13, RF-5).
    """

    inv = path.invariants()
    if inv is None:
        return None
    n = len(inv.sigma_a)
    zero = np.zeros(n)
    stress = np.column_stack([inv.sigma_r, inv.sigma_r, inv.sigma_a, zero, zero, zero])
    strain = np.column_stack([inv.eps_r, inv.eps_r, inv.eps_a, zero, zero, zero])
    return SeriesState(stress, strain, np.asarray(inv.pore_pressure, dtype=float), np.asarray(inv.eps_q, dtype=float))


def path_reason(path) -> str | None:
    """Why a lab path with data is not drawn (:data:`NOT_VERIFIED`), or None.

    A path without steps has nothing to draw and nothing to say.
    """

    if not path.steps or path.drawable:
        return None
    return NOT_VERIFIED


def from_simulation(result) -> SeriesState:
    """The state of a simulated test (core.simulation.SimulationResult)."""

    order = _SIMPLE_SHEAR_ORIENTATION if result.test.test_type == "simple_shear" else _ORIENTATION
    index = list(order)
    return SeriesState(
        np.asarray(result.stress, dtype=float)[:, index],
        np.asarray(result.strain, dtype=float)[:, index],
        np.asarray(result.pore_pressure, dtype=float),
        np.asarray(result.eps_q, dtype=float),
    )


# ------------------------------------------------------------------ the layout

#: The four graphs of the reference program (and of OGR before spec 042): (id, x, y).
DEFAULT_GRAPHS = (
    ("axial", "axial_strain", "axial_stress"),
    ("volumetric", "axial_strain", "volumetric_strain"),
    ("deviatoric", "deviatoric_strain", "q"),
    ("pq", "p", "q"),
)
MAX_GRAPHS = 6  # six fit at 1366x768 (RF-6, U1)
#: Axes of an added graph: the usual triaxial graph that is not among the four.
NEW_GRAPH_AXES = ("axial_strain", "pore_pressure")
#: Why a graph cannot be added or removed (English; shown translated).
TOO_MANY_GRAPHS = "The tab holds at most six graphs."
LAST_GRAPH = "The tab keeps at least one graph."


def _options_dict(options: PlotOptions) -> dict:
    data = options.to_dict()
    data.pop("styles", None)  # the series of a path graph keep their path's or test's colour
    return data


@dataclass
class GraphSpec:
    """One Stress Path Graph: its id, the variables of its axes and its options (spec 016)."""

    id: str
    x: str
    y: str
    options: PlotOptions = field(default_factory=PlotOptions)

    @property
    def x_variable(self) -> Variable:
        return BY_KEY[self.x]

    @property
    def y_variable(self) -> Variable:
        return BY_KEY[self.y]

    def set_variable(self, axis: str, key: str) -> None:
        """Change the variable of ``axis`` ("x" or "y"); a new variable takes the automatic range."""

        if key not in BY_KEY:
            raise KeyError(key)
        if getattr(self, axis) == key:
            return
        setattr(self, axis, key)
        setattr(self.options, f"{axis}_range", None)  # the range was of another magnitude

    def copy(self) -> "GraphSpec":
        return GraphSpec.from_dict(self.to_dict())

    def to_dict(self) -> dict:
        return {"id": self.id, "x": self.x, "y": self.y, "options": _options_dict(self.options)}

    @classmethod
    def from_dict(cls, data) -> "GraphSpec | None":
        """The graph of a file, or None if it is not one (unknown variable, no id)."""

        if not isinstance(data, Mapping):
            return None
        gid, x, y = data.get("id"), data.get("x"), data.get("y")
        if not isinstance(gid, str) or not gid or x not in BY_KEY or y not in BY_KEY:
            return None
        raw = data.get("options")
        try:
            options = PlotOptions.from_dict(raw) if isinstance(raw, Mapping) else PlotOptions()
        except (TypeError, ValueError, IndexError):
            options = PlotOptions()
        return cls(gid, x, y, options)


def default_layout() -> list[GraphSpec]:
    return [GraphSpec(gid, x, y) for gid, x, y in DEFAULT_GRAPHS]


def read_layout(raw) -> list[GraphSpec]:
    """The graphs stored in a project (``graph_options["path_graphs"]``), read safely.

    No key (a new project, or one saved before spec 042): the four default
    graphs (RF-10). Invalid entries and repeated ids are skipped; at most
    :data:`MAX_GRAPHS`; if none is left, the four default graphs.
    """

    if not isinstance(raw, (list, tuple)):
        return default_layout()
    layout: list[GraphSpec] = []
    for entry in raw:
        spec = GraphSpec.from_dict(entry)
        if spec is not None and spec.id not in {g.id for g in layout}:
            layout.append(spec)
        if len(layout) == MAX_GRAPHS:
            break
    return layout or default_layout()


def write_layout(layout: list[GraphSpec]) -> list[dict]:
    return [spec.to_dict() for spec in layout]


def is_default(layout: list[GraphSpec]) -> bool:
    return write_layout(layout) == write_layout(default_layout())


def add_reason(layout: list[GraphSpec]) -> str | None:
    """Why no graph can be added (:data:`TOO_MANY_GRAPHS`), or None."""

    return TOO_MANY_GRAPHS if len(layout) >= MAX_GRAPHS else None


def remove_reason(layout: list[GraphSpec]) -> str | None:
    """Why no graph can be removed (:data:`LAST_GRAPH`), or None."""

    return LAST_GRAPH if len(layout) <= 1 else None


def new_graph(layout: list[GraphSpec]) -> GraphSpec:
    """A graph to add: :data:`NEW_GRAPH_AXES`, with an id no graph of ``layout`` has."""

    taken = {g.id for g in layout}
    n = len(DEFAULT_GRAPHS) + 1
    while f"graph{n}" in taken:
        n += 1
    return GraphSpec(f"graph{n}", *NEW_GRAPH_AXES)


def grid_shape(count: int) -> tuple[int, int]:
    """(rows, columns) of the tab's grid: one column for one graph, two up to four, three for five and six."""

    columns = 1 if count <= 1 else 2 if count <= 4 else 3
    return max(1, -(-count // columns)), columns
