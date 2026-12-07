# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 042: axis variables of the Stress Path Graphs, graphs that are added and removed.

External references (rule 1): closed-form linear isotropic elasticity
(Timoshenko & Goodier 1951) for a drained and an undrained triaxial test
(constant cell pressure, Wood 1990) and a drained simple shear test; the
reference program's numbers of an undrained triaxial lab path (spec 021,
private analysis 07). Not verified in the reference program (said where
tested): the simulated simple shear lands on the ZY component, and shear
strains are engineering (gamma).
"""

from __future__ import annotations

import os

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from ogr_data.core import path_graphs as pg  # noqa: E402

# ------------------------------------------------------------------ T2: the catalog

REFERENCE_ORDER = (
    "EpsilonXX", "EpsilonYY", "Axial Strain", "EpsilonXY", "EpsilonXZ", "EpsilonZY",
    "SigmaXX", "SigmaYY", "Axial Stress", "SigmaXY", "SigmaXZ", "SigmaZY",
    "Volumetric Strain", "Deviatoric Strain", "p", "q", "Sigma1", "Sigma2", "Sigma3", "Pore Water Pressure",
    "SigmaXX_Total", "SigmaYY_Total", "SigmaZZ_Total", "P_Total", "Sigma1 Total", "Sigma2 Total", "Sigma3 Total",
)


def test_catalog_has_the_27_reference_variables() -> None:
    """The 27 of the Axis Type combo (captures 65-66 of the private analysis), in its order."""

    assert len(pg.VARIABLES) == len(REFERENCE_ORDER) == 27
    keys = [v.key for v in pg.VARIABLES]
    assert len(set(keys)) == 27 and len(set(pg.NAMES)) == 27
    expected = (
        "strain_xx", "strain_yy", "axial_strain", "strain_xy", "strain_xz", "strain_zy",
        "stress_xx", "stress_yy", "axial_stress", "stress_xy", "stress_xz", "stress_zy",
        "volumetric_strain", "deviatoric_strain", "p", "q", "sigma1", "sigma2", "sigma3", "pore_pressure",
        "total_stress_xx", "total_stress_yy", "total_axial_stress", "total_p", "total_sigma1", "total_sigma2",
        "total_sigma3",
    )
    assert tuple(keys) == expected
    strains = {k for k in keys if pg.variable(k).kind == pg.STRAIN}
    assert strains == {"strain_xx", "strain_yy", "axial_strain", "strain_xy", "strain_xz", "strain_zy",
                       "volumetric_strain", "deviatoric_strain"}
    assert all(v.kind in (pg.STRESS, pg.STRAIN) for v in pg.VARIABLES)


def test_variable_names_on_screen() -> None:
    from ogr_data.core.numbers import symbols
    from ogr_data.i18n import translator

    es = translator("es")
    assert symbols("sigma2") == "σ₂" and symbols(es("Total sigma2")) == "σ₂ total"
    assert es("Pore Water Pressure") == "Presión intersticial" and es("Shear Strain ZY") == "Deformación angular ZY"


# ------------------------------------------------------------------ T3: simulated tests, effective variables

E, NU, SIG0 = 20000.0, 0.3, 100.0  # stiffness of the reference program's defaults; initial effective stress, kPa
G = E / (2.0 * (1.0 + NU))


def _elastic(test_type: str, seepage: str = "Drained", max_strain: float = 0.01):
    from ogr_data.core import simulation as sm
    from ogr_data.core.models import defaults

    params = dict(defaults("mohr_coulomb"), material_type="Elastic")
    test = sm.TestSimulation(test_type=test_type, seepage=seepage, confining=SIG0, k0=1.0, max_strain=max_strain, steps=10)
    result = sm.simulate("mohr_coulomb", params, {"young": E, "poisson": NU}, test)
    return result, pg.from_simulation(result)


def _close(actual, expected, what: str) -> None:
    actual, expected = np.asarray(actual, dtype=float), np.broadcast_to(np.asarray(expected, dtype=float), np.shape(actual))
    assert np.allclose(actual, expected, rtol=1e-9, atol=1e-9), f"{what}: {actual} != {expected}"


def test_drained_triaxial_closed_form() -> None:
    """Linear isotropic elasticity (Timoshenko & Goodier 1951), constant lateral stress."""

    result, state = _elastic("triaxial")
    ea = result.axial_strain
    assert ea[-1] > 0.009
    v = state.values
    _close(v("axial_strain"), ea, "ezz")
    _close(v("strain_xx"), -NU * ea, "exx")
    _close(v("strain_yy"), -NU * ea, "eyy")
    for key in ("strain_xy", "strain_xz", "strain_zy", "stress_xy", "stress_xz", "stress_zy"):
        _close(v(key), 0.0, key)
    _close(v("axial_stress"), SIG0 + E * ea, "szz")
    _close(v("stress_xx"), SIG0, "sxx")
    _close(v("stress_yy"), SIG0, "syy")
    _close(v("volumetric_strain"), (1.0 - 2.0 * NU) * ea, "ev")
    _close(v("deviatoric_strain"), 2.0 / 3.0 * (1.0 + NU) * ea, "eq")
    _close(v("p"), SIG0 + E * ea / 3.0, "p")
    _close(v("q"), E * ea, "q")
    _close(v("sigma1"), SIG0 + E * ea, "s1")
    _close(v("sigma2"), SIG0, "s2")
    _close(v("sigma3"), SIG0, "s3")


def test_simple_shear_closed_form() -> None:
    """Drained elastic simple shear: tau = G gamma, normal stresses unchanged, isotropic start.

    The shear lands on ZY, the component of the simple-shear path table (an
    OGR convention, not verified in the reference program); gamma is the
    engineering shear strain.
    """

    result, state = _elastic("simple_shear")
    gamma = result.shear_strain
    assert gamma[-1] > 0.009
    v = state.values
    _close(v("strain_zy"), gamma, "gamma_zy")
    _close(v("stress_zy"), G * gamma, "tau_zy")
    for key in ("strain_xy", "strain_xz", "stress_xy", "stress_xz", "strain_xx", "strain_yy", "axial_strain",
                "volumetric_strain"):
        _close(v(key), 0.0, key)
    for key in ("stress_xx", "stress_yy", "axial_stress", "p", "sigma2"):
        _close(v(key), SIG0, key)
    _close(v("q"), np.sqrt(3.0) * G * gamma, "q")
    _close(v("sigma1"), SIG0 + G * gamma, "s1")
    _close(v("sigma3"), SIG0 - G * gamma, "s3")
    _close(v("deviatoric_strain"), gamma / np.sqrt(3.0), "eq")


# ------------------------------------------------------------------ T4: pore pressure and totals


def test_undrained_triaxial_closed_form() -> None:
    """Elastic undrained triaxial at constant cell pressure (Wood 1990): ev = 0, p' constant, u = q/3."""

    result, state = _elastic("triaxial", seepage="Undrained")
    ea = result.axial_strain
    assert ea[-1] > 0.009
    v = state.values
    q = 3.0 * G * ea
    u = q / 3.0
    _close(v("strain_xx"), -ea / 2.0, "exx")
    _close(v("volumetric_strain"), 0.0, "ev")
    _close(v("q"), q, "q")
    _close(v("p"), SIG0, "p'")
    _close(v("pore_pressure"), u, "u")
    _close(v("stress_xx"), SIG0 - u, "s'r")
    _close(v("axial_stress"), SIG0 - u + q, "s'a")
    _close(v("total_axial_stress"), SIG0 + q, "sa total")
    _close(v("total_stress_xx"), SIG0, "sxx total")
    _close(v("total_stress_yy"), SIG0, "syy total")
    _close(v("total_p"), SIG0 + q / 3.0, "p total")
    _close(v("total_sigma1"), SIG0 + q, "s1 total")
    _close(v("total_sigma2"), SIG0, "s2 total")
    _close(v("total_sigma3"), SIG0, "s3 total")


def test_drained_pore_pressure_is_zero() -> None:
    """RF-5: a drained test has a pore pressure, zero, and its totals are its effective stresses."""

    for test_type in ("triaxial", "simple_shear", "uniaxial", "biaxial"):
        _result, state = _elastic(test_type)
        v = state.values
        assert len(v("pore_pressure")) == state.steps > 0
        _close(v("pore_pressure"), 0.0, test_type)
        for total, effective in (("total_stress_xx", "stress_xx"), ("total_axial_stress", "axial_stress"),
                                 ("total_p", "p"), ("total_sigma1", "sigma1"), ("total_sigma3", "sigma3")):
            _close(v(total), v(effective), f"{test_type} {total}")


# ------------------------------------------------------------------ T5: lab stress paths


def test_lab_path_matches_the_reference_numbers() -> None:
    """Undrained triaxial path, axial loading, sigma'h0 = 100, SigmaZZ 100/200/300, u 0/10/20.

    The reference program plots sigma'a = 100/190/280, p' = 100/123.33/146.67
    and q = 0/100/200 (spec 021, private analysis 07). The pore pressure is
    the table's column and the totals are the table's stresses: axial
    100/200/300, radial (cell) 100; sigma2 = sigma'r = 100 - u.
    """

    from ogr_data.core import states as st

    steps = [[0.0, 100.0, 0.0], [0.01, 200.0, 10.0], [0.02, 300.0, 20.0]]
    path = st.StressPath(test_type="triaxial", loading="Axial", seepage="Undrained", lateral_stress=100.0, steps=steps)
    v = pg.from_stress_path(path).values
    _close(v("axial_stress"), [100, 190, 280], "s'a")
    _close(v("p"), [100, 370 / 3, 440 / 3], "p'")
    _close(v("q"), [0, 100, 200], "q")
    _close(v("pore_pressure"), [0, 10, 20], "u")
    _close(v("total_axial_stress"), [100, 200, 300], "sa total")
    _close(v("total_stress_xx"), 100, "sr total")
    _close(v("total_stress_yy"), 100, "sr total")
    _close(v("stress_xx"), [100, 90, 80], "s'r")
    _close(v("sigma2"), [100, 90, 80], "s2")
    _close(v("sigma3"), [100, 90, 80], "s3")
    _close(v("sigma1"), [100, 190, 280], "s1")
    _close(v("total_p"), [100, 370 / 3 + 10, 440 / 3 + 20], "p total")
    for key in ("stress_xy", "stress_xz", "stress_zy", "strain_xy", "strain_xz", "strain_zy", "volumetric_strain"):
        _close(v(key), 0.0, key)
    _close(v("strain_xx"), [0, -0.005, -0.01], "exx")
    _close(v("deviatoric_strain"), [0, 0.01, 0.02], "eq")


def test_uniaxial_path_pore_pressure_is_zero() -> None:
    from ogr_data.core import states as st

    path = st.StressPath(test_type="uniaxial", strain_type="Volumetric", steps=[[0.0, 0.0, 0.0], [0.01, 100.0, 0.004]])
    v = pg.from_stress_path(path).values
    _close(v("pore_pressure"), 0.0, "u")
    _close(v("stress_xx"), 0.0, "radial")
    _close(v("sigma1"), [0, 100], "s1")
    _close(v("total_sigma1"), [0, 100], "s1 total")
    drained = st.StressPath(test_type="triaxial", loading="Axial", steps=[[0.0, 100.0, 0.0], [0.01, 200.0, 0.002]])
    _close(pg.from_stress_path(drained).values("pore_pressure"), 0.0, "drained u")


def test_unverified_path_and_failed_test_give_a_reason() -> None:
    from ogr_data.core import states as st

    steps = [[0.0, 100.0, 0.0]]
    for path in (st.StressPath(test_type="triaxial", loading="Lateral", steps=steps),
                 st.StressPath(test_type="biaxial", loading="Axial", steps=steps),
                 st.StressPath(test_type="simple_shear", steps=steps)):
        assert pg.from_stress_path(path) is None and pg.path_reason(path) == pg.NOT_VERIFIED
    empty = st.StressPath(test_type="biaxial")
    assert pg.from_stress_path(empty) is None and pg.path_reason(empty) is None  # nothing to draw, nothing to say
    drawn = st.StressPath(test_type="triaxial", loading="Axial", steps=steps)
    assert pg.from_stress_path(drawn) is not None and pg.path_reason(drawn) is None
    assert pg.NOT_SIMULATED.format("the simulation did not converge") == "not simulated: the simulation did not converge"


# ------------------------------------------------------------------ T6: the layout


def test_default_layout_is_today() -> None:
    layout = pg.default_layout()
    assert [(g.id, g.x, g.y) for g in layout] == [
        ("axial", "axial_strain", "axial_stress"), ("volumetric", "axial_strain", "volumetric_strain"),
        ("deviatoric", "deviatoric_strain", "q"), ("pq", "p", "q")]
    assert pg.is_default(layout) and pg.read_layout(None) == layout and pg.read_layout({}) == layout


def test_layout_round_trip() -> None:
    from ogr_data.core.graph_options import PlotOptions

    layout = pg.default_layout()
    extra = pg.new_graph(layout)
    assert (extra.id, extra.x, extra.y) == ("graph5", "axial_strain", "pore_pressure")
    extra.options = PlotOptions(title="u", grid=False, square_axis=True, labels_inside=True, x_range=(0.0, 0.1),
                                y_range=(-0.05, 0.2))
    layout.append(extra)
    raw = pg.write_layout(layout)
    assert "styles" not in raw[-1]["options"]
    again = pg.read_layout(raw)
    assert pg.write_layout(again) == raw and not pg.is_default(again)
    assert again[-1].options.x_range == (0.0, 0.1) and again[-1].options.labels_inside
    # a new variable takes the automatic range; the other axis keeps its own
    again[-1].set_variable("x", "deviatoric_strain")
    assert again[-1].options.x_range is None and again[-1].options.y_range == (-0.05, 0.2)
    again[-1].set_variable("y", "pore_pressure")  # the same: nothing changes
    assert again[-1].options.y_range == (-0.05, 0.2)


def test_invalid_layouts_are_read_safely() -> None:
    good = {"id": "g", "x": "p", "y": "q"}
    assert [g.id for g in pg.read_layout([good, {"id": "h", "x": "nope", "y": "q"}, 7, {"x": "p", "y": "q"}])] == ["g"]
    assert [g.id for g in pg.read_layout([good, dict(good, x="sigma1")])] == ["g"]  # repeated id
    assert pg.is_default(pg.read_layout([]))  # nothing left: the four
    assert pg.is_default(pg.read_layout([{"id": "z", "x": "bad", "y": "bad"}]))
    many = [{"id": f"g{i}", "x": "p", "y": "q"} for i in range(9)]
    assert len(pg.read_layout(many)) == pg.MAX_GRAPHS == 6
    odd = pg.read_layout([{"id": "g", "x": "p", "y": "q", "options": {"x_range": [5, 1], "grid": False}}])
    assert odd[0].options.x_range is None and odd[0].options.grid is False
    assert pg.read_layout([{"id": "g", "x": "p", "y": "q", "options": "junk"}])[0].options.grid is True


def test_add_and_remove_limits_with_reason() -> None:
    layout = pg.default_layout()
    assert pg.add_reason(layout) is None and pg.remove_reason(layout) is None
    while pg.add_reason(layout) is None:
        layout.append(pg.new_graph(layout))
    assert len(layout) == 6 and pg.add_reason(layout) == pg.TOO_MANY_GRAPHS
    assert len({g.id for g in layout}) == 6
    del layout[4]  # graph5 removed: the next is graph5 again, never a repeated id
    assert pg.new_graph(layout).id == "graph5"
    one = layout[:1]
    assert pg.remove_reason(one) == pg.LAST_GRAPH


def test_grid_shape() -> None:
    assert [pg.grid_shape(n) for n in range(1, 7)] == [(1, 1), (1, 2), (2, 2), (2, 2), (2, 3), (2, 3)]


# ------------------------------------------------------------------ T7: project, history and API


def _layout_with_extra():
    layout = pg.default_layout()
    extra = pg.new_graph(layout)
    extra.set_variable("x", "deviatoric_strain")
    return layout + [extra]


def test_project_keeps_the_layout() -> None:
    import tempfile
    from pathlib import Path

    from ogr_data.core import project as projects

    project = projects.Project.new()
    project.graph_options = {"path_graphs": pg.write_layout(_layout_with_extra())}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "graphs.ogrdata"
        projects.save_project(path, project)
        loaded = projects.load_project(path)
    layout = pg.read_layout(loaded.graph_options.get("path_graphs"))
    assert [(g.id, g.x, g.y) for g in layout][-1] == ("graph5", "deviatoric_strain", "pore_pressure")
    assert len(layout) == 5


def test_old_project_opens_with_four_graphs() -> None:
    from ogr_data.core import project as projects

    old = projects.Project.new().to_dict()
    old["graph_options"] = {"principal": {"title": "P"}}  # saved before spec 042: no path_graphs
    loaded = projects.Project.from_dict(old)
    assert pg.is_default(pg.read_layout(loaded.graph_options.get("path_graphs")))
    assert pg.is_default(pg.read_layout(projects.Project.new().graph_options.get("path_graphs")))


def test_history_names_graph_steps() -> None:
    from ogr_data.core import history as hist
    from ogr_data.core import project as projects

    project = projects.Project.new()
    base = hist.snapshot(project)

    def with_layout(layout):
        state = hist.snapshot(project)
        state["graph_options"] = {"path_graphs": pg.write_layout(layout)}
        return state

    five = with_layout(_layout_with_extra())
    three = with_layout(pg.default_layout()[:3])
    four = with_layout(pg.default_layout())
    changed = pg.default_layout()
    changed[0].set_variable("y", "sigma1")
    other = with_layout(changed)
    assert hist.describe(base, five)[0] == "Add Stress Path Graph"
    assert hist.describe(four, three)[0] == "Remove Stress Path Graph"
    assert hist.describe(other, four)[0] == "Restore Default Stress Path Graphs"
    assert hist.describe(four, other)[0] == "Change Graph Options"
    assert hist.describe(base, four)[0] == "Change Graph Options"  # the defaults written down: no visible change


def test_api_keeps_the_layout() -> None:
    import tempfile
    from pathlib import Path

    from ogr_data.api import Workspace, call
    from ogr_data.core import project as projects

    project = projects.Project.new()
    raw = pg.write_layout(_layout_with_extra())
    project.graph_options = {"path_graphs": raw}
    with tempfile.TemporaryDirectory() as tmp:
        projects.save_project(Path(tmp) / "a.ogrdata", project)
        ws = Workspace(database_path=Path(tmp) / "no_db.json")
        ws.workdir = Path(tmp)
        call(ws, "project_open", path="a.ogrdata")
        call(ws, "project_set", title="Edited by an agent")
        call(ws, "project_save", path="b.ogrdata")
        again = projects.load_project(Path(tmp) / "b.ogrdata")
    assert again.title == "Edited by an agent" and again.graph_options["path_graphs"] == raw


# ------------------------------------------------------------------ T8: the canvas of a graph


def _app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


TITLES = {
    "en": ["Axial Stress vs Axial Strain", "Volumetric Strain vs Axial Strain", "q vs Deviatoric Strain", "q vs p"],
    "es": ["Tensión axial frente a deformación axial", "Deformación volumétrica frente a deformación axial",
           "q frente a deformación desviadora", "q frente a p"],
}


def test_axis_labels_name_and_unit() -> None:
    from ogr_data.gui import i18n
    from ogr_data.gui.plots import PathCanvas

    _app()
    spec = pg.GraphSpec("g", "axial_strain", "total_sigma1")
    canvas = PathCanvas.for_graph(spec)
    try:
        for unit in ("kPa", "MPa"):
            canvas.set_display(1.0, unit)
            assert canvas.axes.get_xlabel() == "Axial Strain" and canvas.axes.get_ylabel() == f"Total σ₁ ({unit})"
            assert canvas.export_labels() == ("Axial Strain", f"Total sigma1 ({unit})")
            with i18n.drawing_language("es"):
                canvas.retranslate()
                assert canvas.axes.get_xlabel() == "Deformación axial"
                assert canvas.axes.get_ylabel() == f"σ₁ total ({unit})"
            canvas.retranslate()
        # a strain on Y and a stress on X: the unit moves with the variable
        spec.set_variable("x", "pore_pressure")
        spec.set_variable("y", "strain_zy")
        canvas.set_graph(spec)
        canvas.set_display(1.0, "kPa")
        assert canvas.axes.get_xlabel() == "Pore Water Pressure (kPa)" and canvas.axes.get_ylabel() == "Shear Strain ZY"
        assert canvas.title == "Shear Strain ZY vs Pore Water Pressure"
        with i18n.drawing_language("es"):
            canvas.retranslate()
            assert canvas.axes.get_xlabel() == "Presión intersticial (kPa)"
            assert canvas.title == "Deformación angular ZY frente a presión intersticial" == canvas.axes.get_title()
        canvas.retranslate()
    finally:
        canvas.deleteLater()
        i18n.set_language("en")


def test_default_titles_are_today_in_both_languages() -> None:
    from ogr_data.gui import i18n
    from ogr_data.gui.plots import PathCanvas

    _app()
    canvases = [PathCanvas.for_graph(spec) for spec in pg.default_layout()]
    try:
        for code in ("en", "es"):
            with i18n.drawing_language(code):
                for canvas in canvases:
                    canvas.retranslate()
                assert [c.title for c in canvases] == TITLES[code] == [c.axes.get_title() for c in canvases]
        sigma = PathCanvas.for_graph(pg.GraphSpec("s", "axial_strain", "sigma1"))
        canvases.append(sigma)
        assert sigma.title == "σ₁ vs Axial Strain"
        with i18n.drawing_language("es"):
            assert sigma.title == "σ₁ frente a deformación axial"
            assert i18n.tr("{0} vs {1}") == "{0} frente a {1}"
    finally:
        for canvas in canvases:
            canvas.deleteLater()
        i18n.set_language("en")


# ------------------------------------------------------------------ T9: options of spec 016 on a path graph


def test_each_path_graph_option_moves_the_graph() -> None:
    """Rule 7: title, label position, ranges, square axes and grid each change the drawn graph."""

    from ogr_data.core.graph_options import PlotOptions
    from ogr_data.gui import i18n
    from ogr_data.gui.plots import PathCanvas

    _app()
    spec = pg.GraphSpec("g", "p", "q")
    canvas = PathCanvas.for_graph(spec)
    try:
        canvas.set_series([("Path", np.array([0.0, 0.1, 0.2]), np.array([0.0, 0.3, 0.5]), "#1f77b4")])
        base = PlotOptions()
        canvas.apply_options(base)

        def gridlines_on() -> bool:
            return any(line.get_visible() for line in canvas.axes.xaxis.get_gridlines())

        assert canvas.axes.get_title() == "q vs p" and gridlines_on() and canvas.axes.get_aspect() == "auto"
        assert canvas.axes.xaxis.get_tick_params()["direction"] == "out"

        canvas.apply_options(PlotOptions(title="My path"))
        assert canvas.axes.get_title() == "My path" == canvas.title
        with i18n.drawing_language("es"):
            canvas.retranslate()
            assert canvas.axes.get_title() == "My path"  # a title of the user's own stays as written
        canvas.retranslate()

        canvas.apply_options(PlotOptions(labels_inside=True))
        assert canvas.axes.xaxis.get_tick_params()["direction"] == "in"

        canvas.apply_options(PlotOptions(x_range=(0.05, 0.15), y_range=(0.1, 0.4)))
        assert canvas.axes.get_xlim() == (0.05, 0.15) and canvas.axes.get_ylim() == (0.1, 0.4)
        canvas.set_series([("Path", np.array([0.0, 1.0]), np.array([0.0, 2.0]), "#1f77b4")])  # new data: range kept
        assert canvas.axes.get_xlim() == (0.05, 0.15)

        canvas.apply_options(PlotOptions(square_axis=True))
        assert canvas.axes.get_aspect() == 1.0

        canvas.apply_options(PlotOptions(grid=False))
        assert not gridlines_on()

        canvas.apply_options(PlotOptions())  # back to automatic
        assert canvas.axes.get_xlim() != (0.05, 0.15) and gridlines_on() and spec.options == PlotOptions()
    finally:
        canvas.deleteLater()
        i18n.set_language("en")


# ------------------------------------------------------------------ T10: the window draws the layout

from contextlib import contextmanager  # noqa: E402


@contextmanager
def _window(language: str = "en"):
    from ogr_data.gui import i18n
    from ogr_data.gui.main_window import MainWindow

    app = _app()
    i18n.set_language(language)
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    try:
        yield w, app
    finally:
        w.close()
        w.deleteLater()
        app.processEvents()
        i18n.set_language("en")


def _lab_path():
    from ogr_data.core import states as st

    steps = [[0.0, 100.0, 0.0], [0.01, 200.0, 10.0], [0.02, 300.0, 20.0]]
    return st.StressPath(name="Lab", test_type="triaxial", loading="Axial", seepage="Undrained", lateral_stress=100.0,
                         steps=steps)


def _with_data(w, app):
    """A Mohr-Coulomb material with an undrained lab path and a drained simulated triaxial test."""

    from ogr_data.core import simulation as sm

    w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("mohr_coulomb"))
    w.set_stress_paths([_lab_path()])
    w.set_test_simulations([sm.TestSimulation(name="TX", test_type="triaxial", confining=150.0, max_strain=0.05, steps=40)])
    app.processEvents()
    material = w._current_material()
    return material, w.simulation_result(material, material.test_simulations[0])


def test_window_draws_the_four_default_graphs() -> None:
    """The same data as before spec 042: (ea, sa), (ea, ev), (eq, q), (p, q); stresses in MPa."""

    with _window() as (w, app):
        assert list(w._path_canvases) == ["axial", "volumetric", "deviatoric", "pq"]
        _material, result = _with_data(w, app)
        inv = _lab_path().invariants()
        expected = {
            "axial": [(inv.eps_a, inv.sigma_a / 1000), (result.axial_strain, result.axial_stress / 1000)],
            "volumetric": [(inv.eps_a, inv.eps_v), (result.axial_strain, result.eps_v)],
            "deviatoric": [(inv.eps_q, inv.q / 1000), (result.eps_q, result.q / 1000)],
            "pq": [(inv.p / 1000, inv.q / 1000), (result.p / 1000, result.q / 1000)],
        }
        for gid, pairs in expected.items():
            data = w._path_canvases[gid].series_data()
            assert [label for label, _x, _y in data] == ["Lab", "TX"], gid
            for (label, x, y), (ex, ey) in zip(data, pairs):
                assert np.allclose(x, ex, rtol=1e-12, atol=1e-12) and np.allclose(y, ey, rtol=1e-12, atol=1e-12), (gid, label)
        assert w._path_canvases["axial"]._lines[1].get_marker() == "None"  # tests are plain lines (spec 013)


def test_changing_a_variable_changes_the_data() -> None:
    """Rule 7: another variable on an axis, other data on the graph."""

    with _window() as (w, app):
        _material, result = _with_data(w, app)
        before = w._path_canvases["axial"].series_data()
        layout = [spec.copy() for spec in w.path_layout()]
        layout[0].set_variable("y", "total_axial_stress")
        w.set_path_layout(layout)
        canvas = w._path_canvases["axial"]
        after = canvas.series_data()
        assert not np.allclose(after[0][2], before[0][2])
        assert np.allclose(after[0][2], [0.1, 0.2, 0.3])  # the lab table's total axial stress, MPa
        assert canvas.axes.get_ylabel() == f"Total Axial Stress ({w._stress_unit})"
        # a strain on X instead: the data follow
        layout[0].set_variable("x", "strain_xx")
        w.set_path_layout(layout)
        assert np.allclose(w._path_canvases["axial"].series_data()[0][1], [0.0, -0.005, -0.01])
        # a graph made new, then the defaults again
        w.set_path_layout(layout + [pg.new_graph(layout)])
        assert list(w._path_canvases) == ["axial", "volumetric", "deviatoric", "pq", "graph5"]
        assert np.allclose(w._path_canvases["graph5"].series_data()[1][2], result.pore_pressure / 1000)
        w.set_path_layout(pg.default_layout())
        assert list(w._path_canvases) == ["axial", "volumetric", "deviatoric", "pq"]


# ------------------------------------------------------------------ T11: the note of the series not drawn


def _notes(w) -> list[str]:
    return [note.text() if not note.isHidden() else "" for _cell, note in w._path_cells.values()]


def test_note_names_unverified_path() -> None:
    from ogr_data.core import states as st

    for language, expected in (
        ("en", "Not drawn: Biax (the stress invariants of this configuration are not verified (spec 021))"),
        ("es", "Sin dibujar: Biax (los invariantes de tensión de esta configuración no están verificados (spec 021))"),
    ):
        with _window(language) as (w, app):
            biaxial = st.StressPath(name="Biax", test_type="biaxial", loading="Axial", steps=[[0.0, 100.0, 0.0]])
            w.set_stress_paths([_lab_path(), biaxial])
            app.processEvents()
            assert _notes(w) == [expected] * 4, _notes(w)
            assert all(len(c.series_data()) == 1 for c in w._path_canvases.values())  # the lab path is drawn


def test_note_names_failed_simulation() -> None:
    from ogr_data.core import simulation as sm

    for language, start in (("en", "Not drawn: Gen (not simulated: "), ("es", "Sin dibujar: Gen (sin simular: ")):
        with _window(language) as (w, app):
            w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("mohr_coulomb"))
            w.set_test_simulations([sm.TestSimulation(name="Gen", test_type="triaxial", max_strain=2.0)])  # refused
            app.processEvents()
            notes = _notes(w)
            assert len(notes) == 4 and all(n.startswith(start) for n in notes), notes


def test_no_note_when_everything_is_drawn() -> None:
    from ogr_data.core import states as st

    with _window() as (w, app):
        _with_data(w, app)
        assert _notes(w) == [""] * 4
        # a hidden series is the user's choice, and an empty path has nothing to draw: no note
        hidden = st.StressPath(name="Hidden", test_type="simple_shear", steps=[[1.0, 0.001, 0.0]], visible=False)
        w.set_stress_paths([_lab_path(), hidden, st.StressPath(name="Empty", test_type="biaxial")])
        app.processEvents()
        assert _notes(w) == [""] * 4


# ------------------------------------------------------------------ T12: the animation panel folds


def test_animation_panel_folds_and_is_remembered() -> None:
    from ogr_data.gui.main_window import ANIMATION_SETTING
    from ogr_data.gui.settings import app_settings

    settings = app_settings()
    saved = settings.value(ANIMATION_SETTING)
    try:
        with _window() as (w, app):
            section = w._animation_section
            assert section.is_expanded() and section.body() is w._animation
            section.set_expanded(False)
            assert not w._animation.isVisibleTo(section) and not w._animation_act.isChecked()
        with _window() as (w, app):  # the next window remembers it
            assert not w._animation_section.is_expanded() and not w._animation_act.isChecked()
            w._animation_section.set_expanded(True)
        with _window() as (w, app):
            assert w._animation_section.is_expanded()
    finally:
        if saved is None:
            settings.remove(ANIMATION_SETTING)
        else:
            settings.setValue(ANIMATION_SETTING, saved)


def test_animation_panel_in_view_menu() -> None:
    from ogr_data.gui.main_window import ANIMATION_SETTING
    from ogr_data.gui.settings import app_settings

    settings = app_settings()
    saved = settings.value(ANIMATION_SETTING)
    try:
        with _window() as (w, app):
            view = next(a.menu() for a in w.menuBar().actions() if a.menu() and a.text().replace("&", "") == "View")
            assert w._animation_act in view.actions() and w._animation_act.isCheckable()
            w._animation_act.trigger()
            assert not w._animation_section.is_expanded()
            w._animation_act.trigger()
            assert w._animation_section.is_expanded()
    finally:
        if saved is None:
            settings.remove(ANIMATION_SETTING)
        else:
            settings.setValue(ANIMATION_SETTING, saved)


# ------------------------------------------------------------------ T13: the layout in the window's project


def _five():
    layout = pg.default_layout()
    layout[3].set_variable("y", "sigma1")
    extra = pg.new_graph(layout)
    from ogr_data.core.graph_options import PlotOptions

    extra.options = PlotOptions(title="Pore pressure", grid=False)
    return layout + [extra]


def _ids_axes(w):
    return [(g.id, g.x, g.y, g.options.title) for g in w.path_layout()]


def test_layout_survives_save_and_open() -> None:
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as tmp:
        path = str(Path(tmp) / "graphs.ogrdata")
        with _window() as (w, app):
            w.set_path_layout(_five())
            expected = _ids_axes(w)
            assert w.save_project_to(path)
        with _window() as (w, app):
            w.open_project_file(path)
            assert _ids_axes(w) == expected and list(w._path_canvases) == [g[0] for g in expected]
            assert w._path_canvases["graph5"].axes.get_title() == "Pore pressure"
            assert not any(line.get_visible() for line in w._path_canvases["graph5"].axes.xaxis.get_gridlines())
            assert w._path_canvases["pq"].axes.get_ylabel().startswith("σ₁")


def test_new_project_restores_four_graphs() -> None:
    with _window() as (w, app):
        w.set_path_layout(_five())
        w._new_project(confirm=False)
        assert pg.is_default(w.path_layout()) and list(w._path_canvases) == ["axial", "volumetric", "deviatoric", "pq"]


def test_language_switch_keeps_the_layout() -> None:
    from ogr_data.gui import i18n
    from ogr_data.gui.settings import app_settings

    settings = app_settings()
    saved = settings.value("language", None)
    try:
        with _window() as (w, app):
            w.set_path_layout(_five())
            expected = _ids_axes(w)
            w2 = w.set_language("es")
            app.processEvents()
            try:
                assert _ids_axes(w2) == expected
                assert w2._path_canvases["pq"].title == "σ₁ frente a p"
            finally:
                w2.ask_unsaved = lambda: "discard"
                w2.close()
                w2.deleteLater()
    finally:
        i18n.set_language("en")
        if saved is None:
            settings.remove("language")
        else:
            settings.setValue("language", saved)


# ------------------------------------------------------------------ T14: the editor lists the path graphs


def _editor(w, canvas=None):
    from ogr_data.gui.graph_editor import GraphEditorDialog

    return GraphEditorDialog(w, canvas)


def test_editor_lists_the_active_tab() -> None:
    with _window() as (w, app):
        dlg = _editor(w)
        try:  # the strength tab: its two graphs, no Axis Type, no add / remove
            assert dlg._plot_list.count() == 2 and not dlg._paths and dlg._axis_type_box.isHidden()
            assert dlg._add_button.isHidden() and dlg._tabs.isTabEnabled(2)
        finally:
            dlg.deleteLater()
        w._graph_tabs.setCurrentIndex(1)
        dlg = _editor(w)
        try:
            assert [dlg._plot_list.item(i).text() for i in range(dlg._plot_list.count())] == TITLES["en"]
            assert not dlg._axis_type_box.isHidden() and dlg._axis_type["x"].count() == 27
            assert dlg._axis_type["x"].currentData() == "axial_strain" and dlg._axis_type["y"].currentData() == "axial_stress"
        finally:
            dlg.deleteLater()
        # from the context menu of a graph: that graph selected
        w._graph_tabs.setCurrentIndex(0)
        dlg = _editor(w, w._path_canvases["pq"])
        try:
            assert dlg._paths and dlg._plot_list.currentRow() == 3 and dlg._axis_type["x"].currentData() == "p"
        finally:
            dlg.deleteLater()


def test_axis_type_redraws_the_graph() -> None:
    with _window() as (w, app):
        _material, result = _with_data(w, app)
        dlg = _editor(w, w._path_canvases["deviatoric"])
        try:
            combo = dlg._axis_type["y"]
            combo.setCurrentIndex(combo.findData("pore_pressure"))
            canvas = w._path_canvases["deviatoric"]
            assert w.path_layout()[2].y == "pore_pressure"
            assert np.allclose(canvas.series_data()[0][2], [0.0, 0.01, 0.02])  # the lab path's u, MPa
            assert np.allclose(canvas.series_data()[1][2], result.pore_pressure / 1000)
            assert canvas.axes.get_title() == "Pore Water Pressure vs Deviatoric Strain"
            assert dlg._plot_list.item(2).text() == "Pore Water Pressure vs Deviatoric Strain"
            dlg.accept()
        finally:
            dlg.deleteLater()
        w._checkpoint()
        assert w._history.undo_text_in(lambda t: t) == "Change Graph Options"
        w.undo()
        assert w.path_layout()[2].y == "q" and w._path_canvases["deviatoric"].axes.get_title() == "q vs Deviatoric Strain"


def test_new_variable_resets_its_axis_range() -> None:
    with _window() as (w, app):
        _with_data(w, app)
        dlg = _editor(w, w._path_canvases["pq"])
        try:
            dlg._default_range.setChecked(False)
            for key, text in (("x_lo", "0"), ("x_hi", "400"), ("y_lo", "0"), ("y_hi", "300")):
                dlg._range_edits[key].setText(text)
            spec = w.path_layout()[3]
            k = w._scale()
            assert spec.options.x_range == (0.0, 400 / k) and spec.options.y_range == (0.0, 300 / k)
            combo = dlg._axis_type["x"]
            combo.setCurrentIndex(combo.findData("axial_strain"))
            assert spec.x == "axial_strain" and spec.options.x_range is None and spec.options.y_range == (0.0, 300 / k)
            assert dlg._range_edits["x_lo"].text() == "" and dlg._range_edits["y_hi"].text() == "300"
        finally:
            dlg.deleteLater()


def test_path_graph_menu_opens_the_editor_on_it() -> None:
    from PySide6.QtWidgets import QMenu

    with _window() as (w, app):
        opened = []
        w._open_graph_editor = lambda canvas=None: opened.append(canvas)
        canvas = w._path_canvases["volumetric"]
        w._on_path_canvas_menu(canvas, "editor")
        assert opened == [canvas]
        # the entry heads the graph's context menu (built without showing it: exec would block)
        menu = canvas.context_menu()
        try:
            assert [a.text() for a in menu.actions() if a.text()][0] == "Graph Editor…"
        finally:
            menu.deleteLater()


# ------------------------------------------------------------------ T15: the editor's options on a path graph


def test_editor_ranges_use_each_axis_scale() -> None:
    """A stress axis is typed in the display unit and kept in MPa; a strain axis as it is."""

    with _window() as (w, app):
        _with_data(w, app)
        for unit, k in (("kPa", 1000.0), ("MPa", 1.0)):
            w._set_stress_unit(unit)
            dlg = _editor(w, w._path_canvases["axial"])  # x: Axial Strain, y: Axial Stress
            try:
                dlg._default_range.setChecked(False)
                for key, text in (("x_lo", "0"), ("x_hi", "0.02"), ("y_lo", "0"), ("y_hi", "0.25" if k == 1 else "250")):
                    dlg._range_edits[key].setText(text)
                canvas = w._path_canvases["axial"]
                assert canvas.options.x_range == (0.0, 0.02) and canvas.options.y_range == (0.0, 0.25)
                assert canvas.axes.get_xlim() == (0.0, 0.02) and canvas.axes.get_ylim() == (0.0, 0.25)
                dlg._load_canvas()  # shown again in the display unit
                assert dlg._range_edits["x_hi"].text() == "0.02" and dlg._range_edits["y_hi"].text() == f"{0.25 * k:g}"
                dlg._cancel()
                assert canvas.options.x_range is None
            finally:
                dlg.deleteLater()
        w._set_stress_unit("kPa")


def test_series_tab_disabled_with_reason_for_path_graphs() -> None:
    from ogr_data.gui import i18n
    from ogr_data.gui.graph_editor import SERIES_REASON

    for language in ("en", "es"):
        with _window(language) as (w, app):
            dlg = _editor(w, w._path_canvases["pq"])
            try:
                assert not dlg._tabs.isTabEnabled(2) and dlg._tabs.tabToolTip(2) == i18n.tr(SERIES_REASON)
                assert dlg._tabs.isTabEnabled(0) and dlg._tabs.isTabEnabled(1)
                assert dlg._title_edit.placeholderText() == TITLES[language][3]
            finally:
                dlg.deleteLater()


def test_editor_cancel_restores_path_graph() -> None:
    with _window() as (w, app):
        _with_data(w, app)
        before = pg.write_layout(w.path_layout())
        dlg = _editor(w, w._path_canvases["pq"])
        try:
            dlg._title_edit.setText("Mine")
            dlg._grid.setChecked(False)
            combo = dlg._axis_type["y"]
            combo.setCurrentIndex(combo.findData("sigma1"))
            canvas = w._path_canvases["pq"]
            assert canvas.axes.get_title() == "Mine" and w.path_layout()[3].y == "sigma1"
            dlg._cancel()
        finally:
            dlg.deleteLater()
        assert pg.write_layout(w.path_layout()) == before
        canvas = w._path_canvases["pq"]
        assert canvas.axes.get_title() == "q vs p" and canvas.axes.get_ylabel().startswith("q")
        assert any(line.get_visible() for line in canvas.axes.xaxis.get_gridlines())
        assert len(canvas.series_data()) == 2


# ------------------------------------------------------------------ T16: add, remove and restore in the editor


def test_editor_adds_up_to_six() -> None:
    from ogr_data.gui import i18n

    with _window("es") as (w, app):
        dlg = _editor(w, w._path_canvases["pq"])
        try:
            assert not dlg._add_button.isHidden() and dlg._add_button.isEnabled()
            dlg.add_graph()
            assert list(w._path_canvases) == ["axial", "volumetric", "deviatoric", "pq", "graph5"]
            assert dlg._plot_list.currentRow() == 4 and dlg._axis_type["y"].currentData() == "pore_pressure"
            assert dlg._plot_list.item(4).text() == "Presión intersticial frente a deformación axial"
            dlg.add_graph()
            assert len(w.path_layout()) == 6 and not dlg._add_button.isEnabled()
            assert dlg._add_button.toolTip() == i18n.tr(pg.TOO_MANY_GRAPHS) == "La pestaña admite como mucho seis gráficas."
            dlg.add_graph()  # refused
            assert len(w.path_layout()) == 6
            dlg.accept()
        finally:
            dlg.deleteLater()
        w._checkpoint()
        assert w._history.undo_text_in(lambda t: t) == "Add Stress Path Graph"
        w.undo()
        assert pg.is_default(w.path_layout())


def test_editor_keeps_the_last_graph() -> None:
    with _window() as (w, app):
        dlg = _editor(w, w._path_canvases["volumetric"])
        try:
            dlg.remove_graph()  # the selected one
            assert list(w._path_canvases) == ["axial", "deviatoric", "pq"]
            assert dlg._plot_list.count() == 3 and dlg._plot_list.currentRow() == 1
            while len(w.path_layout()) > 1:
                dlg.remove_graph()
            assert list(w._path_canvases) == ["axial"] and not dlg._remove_button.isEnabled()
            assert dlg._remove_button.toolTip() == pg.LAST_GRAPH
            dlg.remove_graph()  # refused
            assert len(w.path_layout()) == 1
        finally:
            dlg.deleteLater()


def test_editor_restores_default_graphs() -> None:
    with _window() as (w, app):
        w.set_path_layout(_five())
        w._checkpoint()
        dlg = _editor(w, w._path_canvases["graph5"])
        try:
            dlg.restore_graphs()
            assert pg.is_default(w.path_layout()) and dlg._plot_list.count() == 4
            assert dlg._restore_button.text() == "Restore Default Graphs"
            dlg.accept()
        finally:
            dlg.deleteLater()
        w._checkpoint()
        assert w._history.undo_text_in(lambda t: t) == "Restore Default Stress Path Graphs"


def test_editor_cancel_restores_the_layout() -> None:
    with _window() as (w, app):
        _with_data(w, app)
        dlg = _editor(w, w._path_canvases["pq"])
        try:
            dlg.add_graph()
            dlg.remove_graph()
            dlg._plot_list.setCurrentRow(0)
            dlg.remove_graph()
            assert list(w._path_canvases) == ["volumetric", "deviatoric", "pq"]
            dlg._cancel()
        finally:
            dlg.deleteLater()
        assert pg.is_default(w.path_layout()) and list(w._path_canvases) == ["axial", "volumetric", "deviatoric", "pq"]
        assert all(len(c.series_data()) == 2 for c in w._path_canvases.values())


# ------------------------------------------------------------------ T17: menus and undo


def _graphs_menu(w):
    view = next(a.menu() for a in w.menuBar().actions() if a.menu() and a.text().replace("&", "") == "View")
    return next(a.menu() for a in view.actions() if a.menu() and a.text().replace("&", "") == "Stress Path Graphs")


def test_menu_adds_removes_and_restores() -> None:
    with _window() as (w, app):
        menu = _graphs_menu(w)
        texts = [a.text().replace("&", "") for a in menu.actions()]
        assert texts == ["Add Graph…", "Remove Graph", "Restore Default Graphs"]
        edited = []
        w._open_graph_editor = lambda canvas=None: edited.append(canvas)  # the editor is modal: a hook
        w._add_graph_act.trigger()
        assert list(w._path_canvases)[-1] == "graph5" and edited == [w._path_canvases["graph5"]]
        assert w._graph_tabs.currentIndex() == 1
        w._rebuild_remove_graph_menu()
        entries = w._remove_graph_menu.actions()
        assert [a.text() for a in entries][-1] == "Pore Water Pressure vs Axial Strain"
        entries[0].trigger()  # the first graph
        assert list(w._path_canvases) == ["volumetric", "deviatoric", "pq", "graph5"]
        w._update_graph_actions()
        assert w._restore_graphs_act.isEnabled()
        w._restore_graphs_act.trigger()
        assert pg.is_default(w.path_layout())
        w._update_graph_actions()
        assert not w._restore_graphs_act.isEnabled()  # already the default ones
        # the graph's own context menu removes it too
        w._on_path_canvas_menu(w._path_canvases["pq"], "remove")
        assert list(w._path_canvases) == ["axial", "volumetric", "deviatoric"]


def test_menu_limits_disabled_with_reason() -> None:
    from ogr_data.gui import i18n

    with _window("es") as (w, app):
        w._open_graph_editor = lambda canvas=None: None
        while w.add_path_graph() is not None:
            pass
        assert len(w.path_layout()) == 6
        w._update_graph_actions()
        assert not w._add_graph_act.isEnabled() and w._add_graph_act.toolTip() == i18n.tr(pg.TOO_MANY_GRAPHS)
        for gid in list(w._path_canvases)[1:]:
            assert w.remove_path_graph(gid)
        assert not w.remove_path_graph(next(iter(w._path_canvases)))  # the last one stays
        w._update_graph_actions()
        remove = w._remove_graph_menu.menuAction()
        assert not remove.isEnabled() and remove.toolTip() == "La pestaña conserva al menos una gráfica."
        menu = w._path_canvases["axial"].context_menu()
        try:
            entry = next(a for a in menu.actions() if a.text() == "Quitar esta gráfica")
            assert not entry.isEnabled() and entry.toolTip() == "La pestaña conserva al menos una gráfica."
        finally:
            menu.deleteLater()


def test_graph_actions_undo_and_redo() -> None:
    with _window() as (w, app):
        _with_data(w, app)
        w._open_graph_editor = lambda canvas=None: None
        w.add_path_graph()
        assert w._history.undo_text_in(lambda t: t) == "Add Stress Path Graph"
        w.remove_path_graph("axial")
        assert w._history.undo_text_in(lambda t: t) == "Remove Stress Path Graph"
        w.restore_path_graphs()
        assert w._history.undo_text_in(lambda t: t) == "Restore Default Stress Path Graphs"
        w.undo()
        assert list(w._path_canvases) == ["volumetric", "deviatoric", "pq", "graph5"]
        w.undo()
        assert list(w._path_canvases) == ["axial", "volumetric", "deviatoric", "pq", "graph5"]
        w.undo()
        assert pg.is_default(w.path_layout())
        w.redo()
        assert list(w._path_canvases)[-1] == "graph5"
        assert all(len(c.series_data()) == 2 for c in w._path_canvases.values())  # drawn again after undo


# ------------------------------------------------------------------ T18: CSV, image and report


def test_csv_headers_follow_the_variables() -> None:
    import tempfile
    from pathlib import Path

    with _window() as (w, app):
        _with_data(w, app)
        layout = [spec.copy() for spec in w.path_layout()]
        layout[3].set_variable("x", "axial_strain")
        layout[3].set_variable("y", "total_sigma1")
        w.set_path_layout(layout)
        with tempfile.TemporaryDirectory() as tmp:
            for unit, k in (("kPa", 1.0), ("MPa", 1e-3)):
                w._set_stress_unit(unit)
                path = Path(tmp) / f"g_{unit}.csv"
                w.export_path_graph(w._path_canvases["pq"], str(path))
                lines = path.read_text(encoding="utf-8").splitlines()
                assert lines[0] == (f"Lab Axial Strain,Lab Total sigma1 ({unit}),"
                                    f"TX Axial Strain,TX Total sigma1 ({unit})"), lines[0]
                first = [float(v) for v in lines[1].split(",")]
                last_lab = [float(v) for v in lines[3].split(",")[:2]]
                assert first[:2] == [0.0, 100.0 * k] and abs(last_lab[1] - 300.0 * k) < 1e-9  # sa total 100 / 300 kPa
                image = Path(tmp) / f"g_{unit}.png"
                w._path_canvases["pq"].save_image(str(image))
                assert image.stat().st_size > 0
        w._set_stress_unit("kPa")


def test_report_view_uses_the_current_graphs() -> None:
    with _window() as (w, app):
        _with_data(w, app)
        layout = [spec.copy() for spec in w.path_layout()]
        layout[3].set_variable("y", "sigma1")
        w.set_path_layout([*layout, pg.new_graph(layout)])
        w._graph_tabs.setCurrentIndex(1)
        view = w.add_view_to_report()
        captions = [caption for caption, _png in view.images]
        assert captions == ["Axial Stress vs Axial Strain", "Volumetric Strain vs Axial Strain", "q vs Deviatoric Strain",
                            "σ₁ vs p", "Pore Water Pressure vs Axial Strain"]
        assert [c for c, _png in view.images_by_lang["es"]][3:] == ["σ₁ frente a p",
                                                                     "Presión intersticial frente a deformación axial"]
        assert all(png.startswith(b"\x89PNG") for _c, png in view.images)


# ------------------------------------------------------------------ T19: the animation


def _animated(w, app):
    from ogr_data.core import simulation as sm

    w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("modified_cam_clay"))
    w.set_test_simulations([sm.TestSimulation(name="TC", test_type="triaxial", confining=200.0, max_strain=0.1)])
    app.processEvents()
    layout = [spec.copy() for spec in w.path_layout()]
    w.set_path_layout([*layout, pg.GraphSpec("s1", "axial_strain", "sigma1"), pg.GraphSpec("qp", "q", "p")])
    return w._animation


def test_animation_marks_each_graph_variables() -> None:
    with _window() as (w, app):
        anim = _animated(w, app)
        anim.set_step(30)
        result = anim._current()[1]
        state = pg.from_simulation(result)
        (x, y), _surface = w._path_canvases["s1"].animation_data()
        assert abs(x[0] - result.axial_strain[30]) < 1e-12 and abs(y[0] * 1000.0 - state.values("sigma1")[30]) < 1e-9
        (x, y), _surface = w._path_canvases["qp"].animation_data()
        assert abs(x[0] * 1000.0 - result.q[30]) < 1e-9 and abs(y[0] * 1000.0 - result.p[30]) < 1e-9
        (x, y), _surface = w._path_canvases["volumetric"].animation_data()
        assert abs(y[0] - result.eps_v[30]) < 1e-12


def test_yield_surface_only_on_p_q() -> None:
    with _window() as (w, app):
        anim = _animated(w, app)
        anim.set_step(30)
        surfaces = {gid: len(c.animation_data()[1][0]) for gid, c in w._path_canvases.items()}
        assert surfaces["pq"] > 10 and all(n == 0 for gid, n in surfaces.items() if gid != "pq"), surfaces


def test_removing_the_animated_graph() -> None:
    with _window() as (w, app):
        anim = _animated(w, app)
        anim.start()
        try:
            anim._tick()
            assert w.remove_path_graph("pq")
            anim._tick()
            anim.set_step(40)
            result = anim._current()[1]
            (x, y), _ = w._path_canvases["axial"].animation_data()
            assert abs(y[0] * 1000.0 - result.axial_stress[40]) < 1e-9 and "pq" not in w._path_canvases
        finally:
            anim.stop()


# ------------------------------------------------------------------ T20: size (U1) and time (U17)

_MEASURE = r"""
import json, os, sys, tempfile
root = sys.argv[1]
sys.path[:0] = [root, os.path.join(root, "tests")]
from PySide6.QtCore import QRect
from PySide6.QtWidgets import QApplication, QScrollBar
app = QApplication([])
from ogr_data.gui import settings
settings.isolate_for_tests(tempfile.mkdtemp())
from ogr_data.core import path_graphs as pg
from ogr_data.gui import i18n
from ogr_data.gui.main_window import MainWindow
import test_spec_042 as t
out = []
for language in ("en", "es"):
    i18n.set_language(language)
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    w.resize(1366, 728)  # 1366x768 less the taskbar
    w.show()
    app.processEvents()
    t._with_data(w, app)
    layout = pg.default_layout()
    while len(layout) < pg.MAX_GRAPHS:
        layout.append(pg.new_graph(layout))
    w.set_path_layout(layout)
    w._graph_tabs.setCurrentIndex(1)
    for expanded in (True, False):
        w._animation_section.set_expanded(expanded)
        app.processEvents()
        tab = w._graph_tabs.currentWidget()
        inside = all(tab.rect().contains(QRect(c.mapTo(tab, c.rect().topLeft()), c.size()))
                     for c in w._path_canvases.values())
        scrollbars = sum(1 for b in tab.findChildren(QScrollBar) if b.isVisible())
        out.append({"language": language, "expanded": expanded, "inside": inside, "scrollbars": scrollbars,
                    "sizes": [[c.width(), c.height()] for c in w._path_canvases.values()]})
    w._animation_section.set_expanded(True)
    w.close()
print(json.dumps(out))
"""


def test_six_graphs_fit_1366x768() -> None:
    """RF-6, U1: six graphs at 1366x768 (window 1366x728), each at least 240x170 px, nothing to scroll."""

    import json
    import subprocess
    import sys
    from pathlib import Path

    from tests._needs import windows_fonts

    fonts = windows_fonts()  # the measurements were made with the Windows fonts
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QPA_FONTDIR=fonts.as_posix())
    root = Path(__file__).resolve().parents[1]
    done = subprocess.run([sys.executable, "-c", _MEASURE, str(root)], env=env, capture_output=True, text=True,
                          timeout=300)
    assert done.stdout.strip(), done.stderr[-2000:]
    results = json.loads(done.stdout.strip().splitlines()[-1])
    assert len(results) == 4, results
    for r in results:
        assert r["inside"] and r["scrollbars"] == 0 and len(r["sizes"]) == 6, r
    from tests._needs import ci_anomaly

    for r in results:
        # v0.1.1 release (owner's OK, 2026-12-07): on the Windows machine of GitHub Actions, in Spanish with the
        # animation panel open, the graphs were 221-222 px wide (246 here); open, in the release notes
        ci_anomaly(all(wd >= 240 and ht >= 170 for wd, ht in r["sizes"]),
                   f"six graphs smaller than 240x170 px: {r}")
        if not r["expanded"]:
            ci_anomaly(all(ht >= 260 for _wd, ht in r["sizes"]),  # folded: the room goes to the graphs
                       f"folded, six graphs lower than 260 px: {r}")


def test_axis_change_under_400_ms() -> None:
    """U17: a new variable on an axis with six graphs, three paths and three tests of 200 steps."""

    import time

    from ogr_data.core import simulation as sm
    from tests._needs import timing

    with _window() as (w, app):
        w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("mohr_coulomb"))
        w.set_stress_paths([_lab_path() for _ in range(3)])
        w.set_test_simulations([sm.TestSimulation(name=f"T{i}", test_type=kind, confining=150.0, max_strain=0.05,
                                                  steps=200)
                                for i, kind in enumerate(("triaxial", "simple_shear", "biaxial"))])
        layout = pg.default_layout()
        while len(layout) < pg.MAX_GRAPHS:
            layout.append(pg.new_graph(layout))
        w.set_path_layout(layout)
        w._graph_tabs.setCurrentIndex(1)
        w.resize(1366, 728)
        w.show()
        app.processEvents()
        assert all(len(c.series_data()) == 6 for c in w._path_canvases.values())
        dlg = _editor(w, w._path_canvases["pq"])
        app.processEvents()  # whatever was pending before the change
        try:
            start = time.perf_counter()
            combo = dlg._axis_type["y"]
            combo.setCurrentIndex(combo.findData("sigma2"))
            w._path_canvases["pq"].draw()  # the graph that changed, drawn (the others are not touched)
            app.processEvents()
            elapsed = time.perf_counter() - start
        finally:
            dlg.deleteLater()
        assert w.path_layout()[3].y == "sigma2"
        timing(elapsed, 0.4, "axis variable change, six graphs")


def test_animation_follows_a_new_variable() -> None:
    """RF-12 with U17: a graph whose variable changes is marked again at the current step."""

    with _window() as (w, app):
        anim = _animated(w, app)
        anim.set_step(25)
        result = anim._current()[1]
        dlg = _editor(w, w._path_canvases["s1"])
        try:
            combo = dlg._axis_type["y"]
            combo.setCurrentIndex(combo.findData("pore_pressure"))
        finally:
            dlg.deleteLater()
        (_x, y), _ = w._path_canvases["s1"].animation_data()
        assert abs(y[0] * 1000.0 - result.pore_pressure[25]) < 1e-9


# ------------------------------------------------------------------ T21: legible in three columns


def test_narrow_graphs_use_smaller_texts() -> None:
    """Found in the T21 captures: at 1366x768 with three columns the titles were cut; they now wrap, smaller."""

    _app()
    canvas = pg.GraphSpec("g", "axial_strain", "volumetric_strain")
    from ogr_data.gui.plots import PathCanvas

    canvas = PathCanvas.for_graph(canvas)
    try:
        canvas.resize(500, 300)
        canvas.show()
        _app().processEvents()
        assert canvas.axes.title.get_fontsize() > 10 and not canvas.axes.title.get_wrap()
        canvas.resize(246, 175)
        _app().processEvents()
        assert canvas.axes.title.get_fontsize() == 9 and canvas.axes.title.get_wrap()
        assert canvas.axes.xaxis.label.get_fontsize() == 8
        canvas.resize(500, 300)
        _app().processEvents()
        assert canvas.axes.title.get_fontsize() > 10
    finally:
        canvas.close()
        canvas.deleteLater()
