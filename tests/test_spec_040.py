# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 040: NorSand "Cap Softening" (the Boolean S of the hardening rule).

Source of the term: Jefferies, Shuttle & Been (2015), Table 1 (p. 77):
d ln p_i = T_H de_q^p + S (eta / eta_L) d ln p_i,max, with
p_i,max = p exp(-chi_i psi_i / M_i,tc) and eta_L = M_i (1 - chi_i psi_i / M_i,tc).

There is NO external numerical reference for S = 1 (spec 040, decision of the
owner, 2026-12-07): the reference program's NorSand tutorial does not use it,
Itasca's undrained triaxial example gives no numbers (and its data files do not
set S). The checks are: S = 0 identical to before, the published equation
evaluated on the simulated states (independent of the integrator), and the
trend Itasca (2025) describes (a loose sand softens faster in undrained shear).
"""

from __future__ import annotations

import math

import numpy as np

from ogr_data.core import simulation as sm
from ogr_data.core.models import defaults

# Fraser River sand of the reference program's NorSand tutorial (as tests/test_simulation_13c.py)
FRS = dict(defaults("norsand"), m_tc=1.47, h0=75.0, chi_tc=3.2, n=0.5, hy=400.0, psi0=-0.025, gamma=1.2, ocr=1.1,
           **{"lambda": 0.06})
FRS_STIFF = {"g_ref": 40000.0, "p_ref": 395.0, "g_exp": 0.47, "ns_poisson": 0.15, "g_min": 1.0}
LOOSE = dict(FRS, psi0=0.08, ocr=1.0)


def _run(params, stiffness=FRS_STIFF, **test):
    return sm.simulate("norsand", params, stiffness, sm.TestSimulation(**test))


def _undrained(params, confining, **extra):
    return _run(params, test_type="triaxial", seepage="Undrained", confining=confining, max_strain=0.2, steps=200, **extra)


# ------------------------------------------------------------------ T1


def test_off_is_identical() -> None:
    """RF-2: with the box off (or the field absent) the curves are those of before, bit for bit.

    The reference values are the published tutorial checks of spec 013 (tests/test_simulation_13c.py,
    untouched); here, off / absent / the old model path must agree exactly.
    """

    for params, confining in ((FRS, 395.0), (LOOSE, 200.0)):
        off = _undrained(dict(params, cap_softening=False), confining)
        absent = _undrained({k: v for k, v in params.items() if k != "cap_softening"}, confining)
        assert np.array_equal(off.stress, absent.stress) and np.array_equal(off.strain, absent.strain)
        on = _undrained(dict(params, cap_softening=True), confining)
        assert not np.array_equal(off.stress, on.stress)
    model = sm.NorSandModel(dict(FRS, cap_softening=False), FRS_STIFF)
    assert model.S == 0.0
    assert sm.NorSandModel(dict(FRS, cap_softening=True), FRS_STIFF).S == 1.0


def _law_residual(r, S: float, params: dict) -> np.ndarray:
    """Relative residual of Table 1's hardening rule on each plastic driver step.

    Computed only from the simulated states (e, p_i, p, q, e_q), not with the integrator:
    d ln p_i = T_H de_q^p + S (eta / eta_L) d ln p_i,max, midpoint coefficients,
    de_q^p = de_q - dq / (3 G) (triaxial compression: g(theta) = 1).
    """

    Mtc, lam, chi_tc, Nc = params["m_tc"], params["lambda"], params["chi_tc"], params["n"]
    gamma, H0, Hy = params["gamma"], params["h0"], params["hy"]
    chi = chi_tc / (1.0 - lam * chi_tc / Mtc)  # Jefferies & Shuttle 2002; Itasca 2025, eq. 15
    st = sm.stiffness_from(FRS_STIFF)

    def shear(p):
        return max(st["g_ref"] * (p / st["p_ref"]) ** st["g_exp"], st["g_min"])

    e = np.array([s["e"] for s in r.states])
    pi = np.array([s["p_i"] for s in r.states])
    p, q = r.p, r.q
    psi_i = e - (gamma - lam * np.log(pi))
    mitc = Mtc - Nc * chi * np.abs(psi_i)
    ln_max = np.log(p) - chi * psi_i / mitc
    out = []
    for k in range(len(p) - 1):
        if not (r.yielded[k] and r.yielded[k + 1]):
            continue  # the step where yielding starts is partly elastic

        def mid(a):
            return 0.5 * (a[k] + a[k + 1])

        deqp = (r.eps_q[k + 1] - r.eps_q[k]) - (q[k + 1] - q[k]) / (3.0 * shear(mid(p)))
        ratio = mid(p) / mid(pi)
        H = H0 - Hy * (mid(e) - (gamma - lam * math.log(mid(p))))
        t_h = H * ratio**2 * (math.exp(-chi * mid(psi_i) / mid(mitc)) - 1.0 / ratio) * deqp
        eta_l = mid(mitc) * (1.0 - chi * mid(psi_i) / mid(mitc))
        t_s = S * (mid(q) / mid(p)) / eta_l * (ln_max[k + 1] - ln_max[k])
        lhs = math.log(pi[k + 1] / pi[k])
        out.append(abs(lhs - t_h - t_s) / (abs(lhs) + abs(t_h) + abs(t_s)))
    return np.array(out)


def test_hardening_rule_of_table_1() -> None:
    """RF-1: every plastic step obeys Table 1 with the S of the box, and not with the other S."""

    for params, confining in ((LOOSE, 200.0), (FRS, 395.0)):
        for on in (False, True):
            r = _undrained(dict(params, cap_softening=on), confining)
            right = _law_residual(r, 1.0 if on else 0.0, params)
            wrong = _law_residual(r, 0.0 if on else 1.0, params)
            assert len(right) > 150, len(right)
            assert np.median(right) < 1e-3 and np.percentile(right, 95) < 1e-2, (params["psi0"], on, np.median(right))
            assert np.median(wrong) > 0.1, (params["psi0"], on, np.median(wrong))


def test_loose_undrained_softens_earlier() -> None:
    """RF-1, rule 7: a loose sand in undrained shear softens earlier and more (Itasca 2025's description)."""

    off = _undrained(dict(LOOSE, cap_softening=False), 200.0)
    on = _undrained(dict(LOOSE, cap_softening=True), 200.0)
    assert on.peak_q < 0.8 * off.peak_q  # measured 2026-12-07: 105 against 149 kPa
    assert on.axial_strain[np.argmax(on.q)] <= off.axial_strain[np.argmax(off.q)]
    assert np.interp(0.05, on.axial_strain, on.q) < np.interp(0.05, off.axial_strain, off.q)
    assert np.allclose(on.eps_v, 0.0, atol=1e-14)  # still undrained


def test_other_tests_converge() -> None:
    """RF-1, edge cases: drained (applied as well, no warning), simple shear and cyclic loading."""

    for seepage in ("Drained", "Undrained"):
        for test_type, confining in (("triaxial", 200.0), ("simple_shear", 200.0)):
            off = _run(dict(LOOSE, cap_softening=False), test_type=test_type, seepage=seepage, confining=confining, max_strain=0.1)
            on = _run(dict(LOOSE, cap_softening=True), test_type=test_type, seepage=seepage, confining=confining, max_strain=0.1)
            assert np.all(np.isfinite(on.stress)) and not np.allclose(on.q, off.q), (test_type, seepage)
    cyclic = _run(dict(FRS, cap_softening=True), test_type="triaxial", seepage="Undrained", confining=395.0,
                  max_strain=0.01, steps=20, cyclic=True, cycles=2)
    assert np.all(np.isfinite(cyclic.stress)) and len(cyclic.q) == 1 + 2 * 40


def test_docstring_cites_source() -> None:
    """RF-4: the function that applies the term cites its source."""

    for doc in (sm.NorSandModel.__doc__, sm.NorSandModel._plastic.__doc__):
        assert "Jefferies, Shuttle & Been 2015" in doc and "Table 1" in doc


# ------------------------------------------------------------------ T2


def _error(params, stiffness=FRS_STIFF) -> str:
    try:
        _run(params, stiffness, test_type="triaxial", seepage="Undrained", confining=200.0, max_strain=0.2)
    except sm.SimulationError as exc:
        return str(exc)
    return ""


def test_eta_l_not_positive_is_reported() -> None:
    """RF-5: chi_i psi_i >= M_i,tc (eta_L <= 0) is an error with its reason, not a curve.

    psi0 = 0.32: psi_i ~ 0.28 at the first yield, above M_i,tc / (chi_i (1 + N)) ~ 0.27 for this sand.
    """

    message = _error(dict(LOOSE, psi0=0.32, cap_softening=True))
    assert "eta_L <= 0" in message and message.startswith("the simulation did not converge"), message


def test_no_consistent_state_is_reported() -> None:
    """RF-5: a consistency denominator <= 0 while loading (softening faster than the elastic
    stiffness; the term grows with K, here nu = 0.49) is an error with its reason."""

    message = _error(dict(LOOSE, psi0=0.05, cap_softening=True), dict(FRS_STIFF, ns_poisson=0.49))
    assert "no consistent plastic state" in message, message


def test_off_keeps_old_path() -> None:
    """RF-2: the checks of RF-5 act only with the box on; off, the same states run as before.

    Pre-existing anomaly (spec 040 validation, rule 6), not changed here: off, psi0 = 0.25-0.32
    hardens without limit in undrained shear (q of several MPa at 20 %).
    """

    assert _error(dict(LOOSE, psi0=0.32, cap_softening=False)) == ""
    assert _error(dict(LOOSE, psi0=0.05, cap_softening=False), dict(FRS_STIFF, ns_poisson=0.49)) == ""
    model = sm.NorSandModel(LOOSE, FRS_STIFF)
    assert model.failure_reason is None


# ------------------------------------------------------------------ T3

from contextlib import contextmanager  # noqa: E402


@contextmanager
def _window(language: str = "en"):
    """A main window with a NorSand material (loose Fraser River sand); language restored after."""

    from PySide6.QtWidgets import QApplication

    from ogr_data.gui import i18n
    from ogr_data.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    old = i18n.current_language()
    i18n.set_language(language)
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    try:
        w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("norsand"))
        w.set_form_values(LOOSE)
        app.processEvents()
        yield w, app
    finally:
        w.close()
        w.deleteLater()
        app.processEvents()
        i18n.set_language(old)


def test_form_checkbox_enabled_with_source() -> None:
    """RF-3, RF-4, UX: the box is a used field, with its help and source, in English and Spanish."""

    for language, words in (("en", ("hardening rule", "drained loading")), ("es", ("ley de endurecimiento", "carga drenada"))):
        with _window(language) as (w, app):
            box = w._widgets["cap_softening"]
            tip = box.toolTip()
            assert box.isEnabled(), language
            assert "does not use" not in tip and "no usa" not in tip, tip
            assert "Jefferies" in tip and "2015" in tip and "Itasca" in tip, tip
            assert all(word in tip for word in words), (language, tip)
            assert "η/η_L" in tip


def _drawn_q(w) -> np.ndarray:
    data = w._path_canvases["pq"].series_data()
    assert [label for label, _x, _y in data] == ["UTC"], data
    return np.asarray(data[0][2])


def test_checkbox_moves_the_drawn_curve() -> None:
    """RF-1, rule 7: ticking the box in the form changes the curve drawn (and the simulation)."""

    with _window() as (w, app):
        w.set_test_simulations([sm.TestSimulation(name="UTC", test_type="triaxial", seepage="Undrained", confining=200.0,
                                                  max_strain=0.1, steps=100)])
        app.processEvents()
        off = _drawn_q(w)
        w._widgets["cap_softening"].setChecked(True)
        app.processEvents()
        material = w._current_material()
        assert material.parameters["cap_softening"] is True
        on = _drawn_q(w)
        assert on.max() < 0.8 * off.max(), (on.max(), off.max())
        expected = sm.simulate_material(material, material.test_simulations[0])
        assert np.allclose(on, expected.q / 1000.0, rtol=1e-12)  # MPa on the graph


def test_window_says_not_drawn() -> None:
    """RF-5: an unphysical state is a visible note in both languages, not a curve."""

    for language, start in (("en", "Not drawn: UTC (not simulated: "), ("es", "Sin dibujar: UTC (sin simular: ")):
        with _window(language) as (w, app):
            w.set_form_values({"psi0": 0.32})  # spin boxes only: the box is ticked by hand
            w._widgets["cap_softening"].setChecked(True)
            w.set_test_simulations([sm.TestSimulation(name="UTC", test_type="triaxial", seepage="Undrained",
                                                      confining=200.0, max_strain=0.1)])
            app.processEvents()
            notes = [note.text() for _cell, note in w._path_cells.values() if not note.isHidden()]
            assert len(notes) == 4 and all(n.startswith(start) and "eta_L <= 0" in n for n in notes), notes
            assert all(len(c.series_data()) == 0 for c in w._path_canvases.values())


def test_report_writes_cap_softening() -> None:
    """RF-3: the report writes the row again (spec 037 RF-7), Yes / No as the other switches."""

    from ogr_data.core import report
    from ogr_data.core.project import Material

    for on, text in ((True, "Yes"), (False, "No")):
        rows = dict(report.parameter_rows(Material(name="M", criterion="norsand", parameters=dict(LOOSE, cap_softening=on)), "kPa"))
        assert rows["Cap Softening"] == text


def _api_sand(ws, **params):
    from ogr_data.api import call

    call(ws, "project_new")
    call(ws, "material_add", name="Sand", criterion="norsand", parameters=dict(LOOSE, **params))
    call(ws, "test_simulation_set", name="UTC", test_type="triaxial", seepage="Undrained", confining_kpa=200.0,
         max_strain=0.1)


def test_api_simulation_uses_cap_softening() -> None:
    """RF-3: through the API the field is not listed as unused and moves the simulation."""

    import tempfile
    from pathlib import Path

    from ogr_data.api import Workspace, call

    ws = Workspace(database_path=Path(tempfile.gettempdir()) / "ogr_data_test_no_db.json")
    _api_sand(ws)
    assert "cap_softening" not in call(ws, "material_get")["unused_parameters"]
    off = call(ws, "test_simulation_run", name="UTC")
    call(ws, "material_set", parameters={"cap_softening": True})
    on = call(ws, "test_simulation_run", name="UTC")
    assert on["peak"]["q_kpa"] < 0.8 * off["peak"]["q_kpa"], (on["peak"], off["peak"])


def test_api_unphysical_state_error() -> None:
    """RF-5: the API refuses with the reason instead of giving curves."""

    import tempfile
    from pathlib import Path

    from ogr_data.api import InvalidArgument, Workspace, call

    ws = Workspace(database_path=Path(tempfile.gettempdir()) / "ogr_data_test_no_db.json")
    _api_sand(ws, psi0=0.32, cap_softening=True)
    try:
        call(ws, "test_simulation_run", name="UTC")
    except InvalidArgument as exc:
        assert "eta_L <= 0" in str(exc), str(exc)
    else:
        raise AssertionError("no error")
