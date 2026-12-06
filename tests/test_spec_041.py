# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 041: calibration by mb, s, a, prediction interval and read-only calibrated materials.

External references (rule 1): NIST StRD nonlinear regression datasets
(Misra1a, Misra1c) and the prediction limits of the NIST/SEMATECH
e-Handbook (Pressure/Temperature example), in tests/data/ with their
sources; closed-form data from Hoek, Carranza-Torres & Corkum (2002), eq. 1.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

DATA = Path(__file__).resolve().parent / "data"


def _data(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


MODELS = {
    "nist_strd_misra1a.json": lambda x, b: b[0] * (1.0 - np.exp(-b[1] * x)),
    "nist_strd_misra1c.json": lambda x, b: b[0] * (1.0 - (1.0 + 2.0 * b[1] * x) ** -0.5),
}


# ------------------------------------------------------------------ T2: the reference data


def test_reference_data_reproduce_their_certified_values() -> None:
    """The NIST data with the certified parameters give the certified residual standard deviation (1e-6)."""

    for name, model in MODELS.items():
        d = _data(name)
        assert d["source"].startswith("NIST Statistical Reference Datasets")
        x, y = np.array(d["x"]), np.array(d["y"])
        cert = d["certified"]
        r = y - model(x, np.array(cert["parameters"]))
        assert len(x) == 14 and cert["degrees_of_freedom"] == len(x) - 2
        assert abs(r @ r / cert["residual_sum_of_squares"] - 1.0) < 1e-6, name
        assert abs(math.sqrt(r @ r / cert["degrees_of_freedom"]) / cert["residual_standard_deviation"] - 1.0) < 1e-6
    pt = _data("nist_handbook_pressure_temperature.json")
    assert "e-Handbook" in pt["source"] and len(pt["temperature"]) == len(pt["pressure"]) == 40
    x, y = np.array(pt["temperature"]), np.array(pt["pressure"])
    slope, intercept = np.polyfit(x, y, 1)
    for row in pt["published_95"]:
        assert abs(intercept + slope * row["x"] - row["y_hat"]) < 5e-5, row


# ------------------------------------------------------------------ T3: fitting mb, s, a


SIGCI_MPA = 50.0


def _ghb_sigma1(s3: np.ndarray, mb: float, s: float, a: float, sigci: float = SIGCI_MPA) -> np.ndarray:
    """Hoek, Carranza-Torres & Corkum (2002), eq. 1 (MPa)."""

    return s3 + sigci * (mb * s3 / sigci + s) ** a


def _state(s3_mpa: np.ndarray, s1_mpa: np.ndarray, name: str = "Triaxial"):
    from ogr_data.core.states import FailureState, TestPoint

    return FailureState(name=name, points=[TestPoint(float(a) * 1000.0, float(b) * 1000.0) for a, b in zip(s3_mpa, s1_mpa)])


def _settings(fit: str, **kw):
    from ogr_data.core import calibration as cal

    return cal.CalibrationSettings(strength_type="generalized_hoek_brown", data_type="Rock Mass Data",
                                   sigci_kpa=SIGCI_MPA * 1000.0, rock_mass_fit=fit, **kw)


def test_mb_s_a_recovers_closed_form() -> None:
    """RF-1, RF-2: noiseless points of eq. 1 give back their mb, s and a (1e-6), as a GHB defined by mb, s, a."""

    from ogr_data.core import calibration as cal

    s3 = np.linspace(0.0, 10.0, 12)
    for fit, (mb, s, a) in (("mb_s_a", (2.5, 0.004, 0.51)), ("mb_s", (2.5, 0.004, 0.5))):
        r = cal.calibrate([_state(s3, _ghb_sigma1(s3, mb, s, a))], _settings(fit))
        p = r.parameters
        assert r.criterion == "generalized_hoek_brown" and p["define_by"] == "mb, s, a", p
        for key, want in (("mb", mb), ("s", s), ("a", a)):
            assert abs(p[key] / want - 1.0) < 1e-6, (fit, key, p[key], want)
            assert p[f"{key}_residual"] == p[key]  # residual = peak, as the GSI-and-mi fit
        assert p["a"] == 0.5 if fit == "mb_s" else True
        assert p["sigci"] == SIGCI_MPA * 1000.0 and r.ssr < 1e-16


def test_mb_s_a_bounded() -> None:
    """RF-3: a free optimum with s < 0 is redone inside the limits of Hoek et al. (2002), and the note says so."""

    from ogr_data.core import calibration as cal

    s3 = np.linspace(0.5, 8.0, 10)
    s1 = _ghb_sigma1(s3, 2.0, 0.0, 0.5) - np.where(s3 < 2.0, 2.0, 0.0)  # weak at low confinement: s wants to be < 0
    assert np.all(s1 > s3)
    r = cal.calibrate([_state(s3, s1)], _settings("mb_s_a"))
    p = r.parameters
    assert p["s"] >= 0.0 and p["s"] < 1e-9 and 0.5 <= p["a"] and p["mb"] > 0.0, p
    assert "bound" in r.method_note, r.method_note


def test_each_fit_moves_the_result() -> None:
    """Rule 7: GSI and mi, mb s a, and mb s (a = 0.5) give three different materials on the same noisy data."""

    from ogr_data.core import calibration as cal

    rng = np.random.default_rng(41)
    s3 = np.linspace(0.0, 10.0, 12)
    s1 = _ghb_sigma1(s3, 3.0, 0.01, 0.53) + rng.normal(0.0, 0.4, s3.size)
    results = {fit: cal.calibrate([_state(s3, s1)], _settings(fit)) for fit in ("gsi_mi", "mb_s_a", "mb_s")}
    assert results["gsi_mi"].parameters.get("define_by", "GSI") == "GSI"
    assert results["mb_s"].parameters["a"] == 0.5 and results["mb_s_a"].parameters["a"] != 0.5
    ssr = [r.ssr for r in results.values()]
    assert len({round(v, 9) for v in ssr}) == 3, ssr
    assert results["mb_s_a"].ssr <= results["mb_s"].ssr  # one more free parameter never fits worse


# ------------------------------------------------------------------ T4: statistics of the fit


NIST_START = {"nist_strd_misra1a.json": [500.0, 1e-4], "nist_strd_misra1c.json": [500.0, 1e-4]}


def test_covariance_matches_nist() -> None:
    """RF-4: the fit and its covariance reproduce the certified NIST StRD values (parameters 1e-6, sd 1e-4)."""

    from ogr_data.core import calibration as cal

    for name, model in MODELS.items():
        d = _data(name)
        x, y = np.array(d["x"]), np.array(d["y"])
        cert = d["certified"]
        p, _, _ = cal._solve(model, NIST_START[name], ([0.0, 0.0], [np.inf, np.inf]), x, y, "levenberg_marquardt", False)
        for got, want in zip(p, cert["parameters"]):
            assert abs(got / want - 1.0) < 1e-6, (name, got, want)
        stats = cal.fit_statistics(model, x, y, p, ["b1", "b2"])
        assert stats["reason"] is None and stats["dof"] == cert["degrees_of_freedom"] and stats["free"] == ["b1", "b2"]
        assert abs(math.sqrt(stats["residual_variance"]) / cert["residual_standard_deviation"] - 1.0) < 1e-6
        sds = np.sqrt(np.diag(np.array(stats["covariance"])))
        for got, want in zip(sds, cert["standard_deviations"]):
            assert abs(got / want - 1.0) < 1e-4, (name, got, want)


def test_parameter_at_bound_is_fixed() -> None:
    """RF-4: a parameter that ends at its limit (c = 0 in the 4-point reference case of spec 014) is held fixed."""

    from ogr_data.core import calibration as cal
    from ogr_data.core.states import FailureState, TestPoint

    state = FailureState(points=[TestPoint(0, 40.3), TestPoint(100, 409), TestPoint(200, 778), TestPoint(300, 1500)])
    r = cal.calibrate([state], cal.CalibrationSettings(strength_type="mohr_coulomb"))
    stats = r.statistics
    assert r.parameters["peak_cohesion"] < 1e-6 and stats["at_bound"] == ["c"] and stats["free"] == ["phi"], stats
    assert stats["dof"] == 3 and stats["reason"] is None and len(stats["covariance"]) == 1


def test_too_few_points_no_interval() -> None:
    """RF-7: no more points than fitted parameters: no statistics for an interval, and the reason."""

    from ogr_data.core import calibration as cal

    s3 = np.array([0.0, 4.0, 8.0])
    r = cal.calibrate([_state(s3, _ghb_sigma1(s3, 2.5, 0.004, 0.51) + np.array([0.1, -0.2, 0.1]))], _settings("mb_s_a"))
    stats = r.statistics
    assert stats["covariance"] is None and stats["dof"] <= 0, stats
    assert "points" in stats["reason"] and "parameters" in stats["reason"], stats["reason"]


# ------------------------------------------------------------------ T5: the prediction band


def _direct_state(x, y, name: str = "Shear"):
    from ogr_data.core.states import FailureState, TestPoint

    return FailureState(name=name, test_type="direct_shear",
                        points=[TestPoint(float(a) * 1000.0, float(b) * 1000.0) for a, b in zip(x, y)])


def _mc_direct_record(x, y, level: float = 95.0):
    from ogr_data.core import calibration as cal

    r = cal.calibrate([_direct_state(x, y)], cal.CalibrationSettings(strength_type="mohr_coulomb"))
    return cal.calibration_record(r, level)


def test_band_is_the_linear_regression_interval() -> None:
    """RF-4, closed form: Mohr-Coulomb in direct shear is linear in (c, tan phi), so the delta method in (c, phi)
    is exactly the classical interval y0 +- t s sqrt(1 + x0' (X'X)^-1 x0) (1e-9)."""

    from scipy import stats as st

    from ogr_data.core import calibration as cal

    rng = np.random.default_rng(7)
    x = np.linspace(0.2, 3.0, 9)
    y = 0.15 + x * math.tan(math.radians(33.0)) + rng.normal(0.0, 0.05, x.size)
    record = _mc_direct_record(x, y, 90.0)
    x0 = np.array([0.0, 0.7, 1.9, 4.0])
    lower, upper = cal.prediction_band(record, x0)
    design = np.c_[np.ones_like(x), x]
    beta, *_ = np.linalg.lstsq(design, y, rcond=None)
    s = math.sqrt(np.sum((y - design @ beta) ** 2) / (x.size - 2))
    inv = np.linalg.inv(design.T @ design)
    t = st.t.ppf(0.95, x.size - 2)
    for i, xi in enumerate(x0):
        g = np.array([1.0, xi])
        half = t * s * math.sqrt(1.0 + g @ inv @ g)
        centre = g @ beta
        assert abs(lower[i] - (centre - half)) < 1e-9 * max(1.0, abs(centre)), (xi, lower[i], centre - half)
        assert abs(upper[i] - (centre + half)) < 1e-9 * max(1.0, abs(centre)), (xi, upper[i], centre + half)


def test_band_matches_published_example() -> None:
    """RF-4: the 95 % prediction limits of the NIST/SEMATECH e-Handbook (Pressure/Temperature, 4.5.1.2)."""

    from ogr_data.core import calibration as cal

    pt = _data("nist_handbook_pressure_temperature.json")
    record = _mc_direct_record(np.array(pt["temperature"]), np.array(pt["pressure"]), 95.0)
    for row in pt["published_95"]:
        lower, upper = cal.prediction_band(record, np.array([float(row["x"])]))
        centre, half = (lower[0] + upper[0]) / 2.0, (upper[0] - lower[0]) / 2.0
        assert abs(centre - row["y_hat"]) < 5e-5, (row, centre)
        assert abs(half - row["half_width"]) < 5e-6, (row, half)
        assert abs(lower[0] - row["lower"]) <= 0.05 + 1e-9 and abs(upper[0] - row["upper"]) <= 0.1, (row, lower, upper)


def test_level_moves_the_band() -> None:
    """Rule 7: a higher level widens the band."""

    from ogr_data.core import calibration as cal

    x = np.linspace(0.2, 3.0, 9)
    y = 0.15 + x * 0.65 + np.array([0.03, -0.02, 0.05, -0.04, 0.0, 0.02, -0.03, 0.04, -0.01])
    widths = []
    for level in (80.0, 95.0, 99.9):
        lower, upper = cal.prediction_band(_mc_direct_record(x, y, level), np.array([1.0]))
        widths.append(float(upper[0] - lower[0]))
    assert widths[0] < widths[1] < widths[2], widths


def test_level_out_of_range() -> None:
    """RF-8: the level is between 50 and 99.9 %."""

    from ogr_data.core import calibration as cal

    for good in (50.0, 95.0, 99.9):
        cal.check_level(good)
    for bad in (49.9, 99.95, 100.0, 0.0, float("nan")):
        try:
            cal.check_level(bad)
        except ValueError as exc:
            assert "50" in str(exc) and "99.9" in str(exc)
        else:
            raise AssertionError(f"level {bad} accepted")


# ------------------------------------------------------------------ T6: the calibrated material


def _calibrated_project(level: float | None = 95.0):
    """A project with a source material and a material calibrated (mb, s, a) from its noisy rock-mass state."""

    from ogr_data.core import calibration as cal
    from ogr_data.core import material_factory as factory
    from ogr_data.core.project import Project

    rng = np.random.default_rng(3)
    s3 = np.linspace(0.0, 10.0, 12)
    state = _state(s3, _ghb_sigma1(s3, 2.5, 0.004, 0.51) + rng.normal(0.0, 0.3, s3.size))
    p = Project.new()
    p.materials[0].failure_states = [state]
    result = cal.calibrate([state], _settings("mb_s_a"))
    record = cal.calibration_record(result, level, [state.name], "levenberg_marquardt", "Absolute")
    index = p.append(factory.from_calibration("Calibrated Material", result, 2.5, record))
    return p, index


def test_calibration_round_trip() -> None:
    """RF-4, RF-9: the calibration (with its level) goes into .ogrdata and comes back."""

    from ogr_data.core.project import Project

    p, i = _calibrated_project()
    m = p.materials[i]
    assert m.read_only and m.calibration["level"] == 95.0 and m.calibration["fit"] == "ghb_mass_mb_s_a"
    data = json.loads(json.dumps(p.to_dict()))  # through JSON, as the file
    back = Project.from_dict(data).materials[i]
    assert back.calibration == m.calibration and back.read_only
    assert "calibration" not in data["materials"][0]  # an ordinary material writes no key
    assert Project.from_dict(data).materials[0].calibration is None


def test_old_file_is_editable() -> None:
    """RF-12: a file saved before spec 041 (no calibration key) opens with every material editable."""

    from ogr_data.core.project import Project

    p, i = _calibrated_project()
    data = p.to_dict()
    for material in data["materials"]:
        material.pop("calibration", None)
    loaded = Project.from_dict(data)
    assert all(m.calibration is None and not m.read_only for m in loaded.materials)


def test_duplicate_as_editable() -> None:
    """RF-11: the copy of a calibrated material is an ordinary, editable one; copy() keeps the calibration."""

    p, i = _calibrated_project()
    assert p.materials[i].copy().calibration == p.materials[i].calibration
    j = p.duplicate(i)
    assert j == i + 1 and p.materials[j].calibration is None and not p.materials[j].read_only
    assert p.materials[j].parameters == p.materials[i].parameters and p.materials[i].read_only


def test_read_only_rule() -> None:
    """RF-9, RF-10: a calibrated material refuses a change of criterion or parameters, with the reason; the rest is free."""

    from ogr_data.core import project as pr

    p, i = _calibrated_project(None)  # calibrated without an interval: read-only all the same
    m = p.materials[i]
    assert m.read_only and m.calibration["level"] is None
    assert pr.strength_edit_refused(m, criterion="mohr_coulomb") == pr.READ_ONLY_REASON
    assert pr.strength_edit_refused(m, parameters={"mb": 3.0}) == pr.READ_ONLY_REASON
    assert pr.strength_edit_refused(m, parameters=dict(m.parameters)) is None  # the same values: no change
    assert pr.strength_edit_refused(m) is None  # name, colour, range, stiffness, states, paths, tests
    assert pr.strength_edit_refused(p.materials[0], criterion="mohr_coulomb") is None  # ordinary material
    p.rename(i, "My fit")
    assert p.materials[i].name == "My fit" and p.materials[i].read_only


def test_undo_removes_the_whole_calibration() -> None:
    """Spec 023: undoing the calibration takes the calibrated material away whole, interval included."""

    from ogr_data.core import history
    from ogr_data.core import material_factory as factory
    from ogr_data.core.project import Project

    p, i = _calibrated_project()
    calibrated = p.materials.pop(i)
    h = history.History(history.snapshot(p))
    p.append(calibrated)
    h.record(history.snapshot(p))
    before = Project.from_dict(h.undo())
    assert len(before.materials) == 1 and before.materials[0].calibration is None
    after = Project.from_dict(h.redo())
    assert after.materials[-1].calibration == calibrated.calibration


# ------------------------------------------------------------------ T7: the API and the MCP


def _api_ws():
    import tempfile

    from ogr_data.api import Workspace, call

    ws = Workspace(database_path=Path(tempfile.gettempdir()) / "ogr_data_test_no_db.json")
    call(ws, "project_new")
    rng = np.random.default_rng(5)
    s3 = np.linspace(0.0, 10.0, 12)
    s1 = _ghb_sigma1(s3, 2.5, 0.004, 0.51) + rng.normal(0.0, 0.3, s3.size)
    call(ws, "failure_state_set", name="Rock mass", points=[[a * 1000.0, b * 1000.0] for a, b in zip(s3, s1)])
    ws.source = call(ws, "material_get")["name"]  # the calibrations below always start from it
    return ws


def _calibrate(ws, **kw):
    from ogr_data.api import call

    args = dict(material=ws.source, strength_type="generalized_hoek_brown", data_type="Rock Mass Data",
                sigci_kpa=SIGCI_MPA * 1000.0, new_material_name="Calibrated Material")
    args.update(kw)
    return call(ws, "calibrate", **args)


def test_api_calibrate_rock_mass_fits() -> None:
    """RF-1, RF-2, RF-13: rock_mass_fit by the API; unknown values refused with the choices."""

    from ogr_data.api import InvalidArgument

    ws = _api_ws()
    out = _calibrate(ws, rock_mass_fit="mb_s_a")
    params = out["new_material"]["parameters"]
    assert params["define_by"] == "mb, s, a" and 0.5 <= params["a"] and out["new_material"]["calibrated"] is True
    out = _calibrate(ws, rock_mass_fit="mb_s", new_material_name="Calibrated a 0.5")
    assert out["new_material"]["parameters"]["a"] == 0.5
    try:
        _calibrate(ws, rock_mass_fit="mb")
    except InvalidArgument as exc:
        assert "mb_s_a" in str(exc)
    else:
        raise AssertionError("unknown rock_mass_fit accepted")


def test_api_prediction_interval() -> None:
    """RF-4, RF-7, RF-8, RF-13: the level goes with the material; a bad level is refused; material_get says it."""

    from ogr_data.api import InvalidArgument, call

    ws = _api_ws()
    out = _calibrate(ws, rock_mass_fit="mb_s_a", prediction_interval=90.0)
    cal = out["new_material"]["calibration"]
    assert cal["level"] == 90.0 and cal["interval_reason"] is None and out["prediction_interval"]["level"] == 90.0
    got = call(ws, "material_get", material="Calibrated Material")
    assert got["calibrated"] and got["calibration"]["level"] == 90.0
    try:
        _calibrate(ws, rock_mass_fit="mb_s_a", prediction_interval=99.95, new_material_name="Bad")
    except InvalidArgument as exc:
        assert "50" in str(exc) and "99.9" in str(exc)
    else:
        raise AssertionError("level 99.95 accepted")
    plain = _calibrate(ws, rock_mass_fit="mb_s_a", new_material_name="No interval")
    assert plain["new_material"]["calibration"]["level"] is None and plain["new_material"]["calibrated"]


def test_api_read_only_refusals() -> None:
    """RF-9, RF-13: every API route of the inventory (plan 041) refuses a calibrated material, with a hint."""

    from ogr_data.api import Conflict, call

    ws = _api_ws()
    _calibrate(ws, rock_mass_fit="mb_s_a")
    before = call(ws, "material_get", material="Calibrated Material")["parameters"]
    attempts = [
        lambda: call(ws, "material_set", material="Calibrated Material", parameters={"mb": 3.0}),
        lambda: call(ws, "material_set", material="Calibrated Material", criterion="mohr_coulomb"),
        lambda: call(ws, "material_equivalent_gsi", material="Calibrated Material"),
        lambda: call(ws, "fit_data", criterion="mohr_coulomb", data_kind="triaxial",
                     x=[0.0, 1000.0, 2000.0], y=[1000.0, 4000.0, 7000.0], apply_to="Calibrated Material"),
    ]
    for attempt in attempts:
        try:
            attempt()
        except Conflict as exc:
            assert "read only" in str(exc) and "material_duplicate" in (exc.hint or ""), (str(exc), exc.hint)
        else:
            raise AssertionError("a calibrated material was edited")
    assert call(ws, "material_get", material="Calibrated Material")["parameters"] == before


def test_api_name_and_color_allowed() -> None:
    """RF-10: name, colour, visibility and range change on a calibrated material."""

    from ogr_data.api import call

    ws = _api_ws()
    _calibrate(ws, rock_mass_fit="mb_s_a")
    out = call(ws, "material_set", material="Calibrated Material", name="Fit A", color="#aa0000", visible=False)
    assert out["name"] == "Fit A" and out["color"] == "#aa0000" and out["visible"] is False and out["calibrated"]
    # the same parameters written back are not a change
    same = call(ws, "material_set", material="Fit A", parameters={"mb": out["parameters"]["mb"]})
    assert same["calibrated"]


def test_api_duplicate_editable() -> None:
    """RF-11, RF-13: material_duplicate of a calibrated material is ordinary and editable."""

    from ogr_data.api import call

    ws = _api_ws()
    _calibrate(ws, rock_mass_fit="mb_s_a")
    copy = call(ws, "material_duplicate", material="Calibrated Material")
    assert copy["calibrated"] is False and copy["calibration"] is None
    edited = call(ws, "material_set", material=copy["name"], parameters={"mb": 3.0})
    assert edited["parameters"]["mb"] == 3.0


# ------------------------------------------------------------------ T8: the calibration dialog


def _app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def _dialog_window():
    """A window with a noisy rock-mass failure state and the calibration dialog on it (kPa)."""

    from ogr_data.gui.calibration_dialog import CalibrationDialog
    from ogr_data.gui.main_window import MainWindow

    _app()
    w = MainWindow()
    w._set_stress_unit("kPa")
    rng = np.random.default_rng(8)
    s3 = np.linspace(0.0, 10.0, 12)
    w.set_failure_states([_state(s3, _ghb_sigma1(s3, 2.5, 0.004, 0.51) + rng.normal(0.0, 0.3, s3.size))])
    dlg = CalibrationDialog(w, w._project, w._current, "kPa")
    return w, dlg


def _choose(combo, value) -> None:
    combo.setCurrentIndex(combo.findData(value))


def test_dialog_fit_row_visibility() -> None:
    """RF-1, U10: the «Fit» row shows only with rock mass data and generalized Hoek-Brown."""

    w, dlg = _dialog_window()
    try:
        form = dlg._states_form
        _choose(dlg.strength, "generalized_hoek_brown")
        _choose(dlg.data_type, "Lab Data")
        assert not form.isRowVisible(dlg.fit)
        _choose(dlg.data_type, "Rock Mass Data")
        assert form.isRowVisible(dlg.fit) and dlg.fit.currentData() == "gsi_mi"
        assert [dlg.fit.itemData(i) for i in range(dlg.fit.count())] == ["gsi_mi", "mb_s_a", "mb_s"]
        _choose(dlg.fit, "mb_s_a")
        assert dlg.result is not None and dlg.result.parameters["define_by"] == "mb, s, a"
        _choose(dlg.strength, "mohr_coulomb")
        assert not form.isRowVisible(dlg.fit)
    finally:
        dlg.deleteLater()
        w.deleteLater()


def test_dialog_d_disabled_with_reason() -> None:
    """RF-1, rule 7: D does nothing when mb, s and a are fitted: disabled, with the reason."""

    w, dlg = _dialog_window()
    try:
        _choose(dlg.strength, "generalized_hoek_brown")
        _choose(dlg.data_type, "Rock Mass Data")
        assert dlg.disturbance.isEnabled() and not dlg.disturbance.toolTip()
        for fit in ("mb_s_a", "mb_s"):
            _choose(dlg.fit, fit)
            assert not dlg.disturbance.isEnabled() and "D is not used" in dlg.disturbance.toolTip()
        _choose(dlg.fit, "gsi_mi")
        assert dlg.disturbance.isEnabled()
    finally:
        dlg.deleteLater()
        w.deleteLater()


def test_dialog_interval_and_reason() -> None:
    """RF-4, RF-7: the interval checkbox and its level go into the record; the preview says it, or why not."""

    w, dlg = _dialog_window()
    try:
        _choose(dlg.strength, "generalized_hoek_brown")
        _choose(dlg.data_type, "Rock Mass Data")
        _choose(dlg.fit, "mb_s_a")
        assert not dlg.interval.isChecked() and not dlg.level.isEnabled() and dlg.level.value() == 95.0
        assert dlg.record()["level"] is None
        dlg.interval.setChecked(True)
        dlg.level.setValue(90.0)
        record = dlg.record()
        assert dlg.level.isEnabled() and record["level"] == 90.0 and record["fit"] == "ghb_mass_mb_s_a"
        assert "Prediction interval 90" in dlg.output.text()
        # too few points: the calibration goes on, the preview says why there is no interval
        w.set_failure_states([_state(np.array([0.0, 4.0, 8.0]), np.array([3.2, 21.0, 31.5]))])
        dlg2 = type(dlg)(w, w._project, w._current, "kPa")
        try:
            _choose(dlg2.strength, "generalized_hoek_brown")
            _choose(dlg2.data_type, "Rock Mass Data")
            _choose(dlg2.fit, "mb_s_a")
            dlg2.interval.setChecked(True)
            assert dlg2.result is not None and "Not enough points" in dlg2.output.text()
        finally:
            dlg2.deleteLater()
    finally:
        dlg.deleteLater()
        w.deleteLater()


def test_dialog_level_range() -> None:
    """RF-8: the level field takes 50 to 99.9 %."""

    w, dlg = _dialog_window()
    try:
        assert dlg.level.minimum() == 50.0 and dlg.level.maximum() == 99.9
        dlg.level.setValue(20.0)
        assert dlg.level.value() == 50.0
    finally:
        dlg.deleteLater()
        w.deleteLater()


# ------------------------------------------------------------------ T9: the calibrated material in the window


def _window_with_calibrated(level: float | None = 95.0):
    """A window whose second material is calibrated (mb, s, a) from the first one's rock-mass state."""

    from ogr_data.core import calibration as cal
    from ogr_data.gui.main_window import MainWindow

    app = _app()
    w = MainWindow()
    w._set_stress_unit("kPa")
    rng = np.random.default_rng(9)
    s3 = np.linspace(0.0, 10.0, 12)
    state = _state(s3, _ghb_sigma1(s3, 2.5, 0.004, 0.51) + rng.normal(0.0, 0.3, s3.size))
    w.set_failure_states([state])
    result = cal.calibrate([state], _settings("mb_s_a"))
    index = w.add_calibrated_material("Calibrated Material", result, cal.calibration_record(result, level, [state.name]))
    app.processEvents()
    return app, w, index


def test_window_read_only_notice() -> None:
    """RF-9, U15, U11: the notice says why, every strength field and the criterion are disabled with the reason."""

    from ogr_data.core.project import READ_ONLY_REASON

    app, w, index = _window_with_calibrated()
    try:
        assert w._current == index and w._current_material().read_only
        assert not w._read_only_notice.isHidden() and READ_ONLY_REASON.split(":")[0] in w._read_only_text.text()
        assert w._read_only_duplicate.text() == "Duplicate as Editable"
        assert not w._criterion_combo.isEnabled() and "read only" in w._criterion_combo.toolTip()
        for key in ("mb", "s", "a", "sigci", "define_by"):
            assert not w._editors[key].isEnabled(), key
            assert "read only" in w._widgets[key].toolTip(), key
        assert all(not b.isEnabled() for b in w._pick_buttons.values())
        assert not w._fit_button.isEnabled()
        assert w._name_edit.isEnabled()
        # an ordinary material: no notice, everything as before
        w._load_material(0)
        app.processEvents()
        assert w._read_only_notice.isHidden() and w._criterion_combo.isEnabled() and w._fit_button.isEnabled()
        assert any(e.isEnabled() for e in w._editors.values())
    finally:
        w.deleteLater()


def test_window_every_path_refused() -> None:
    """RF-9: each route of the inventory (plan 041) leaves the calibrated material's strength unchanged."""

    from ogr_data.core import fitting
    from ogr_data.core.models import CRITERIA

    app, w, index = _window_with_calibrated()
    try:
        m = w._current_material()
        before = (m.criterion, dict(m.parameters))
        # 1. a field of the form (set by code: the user cannot, it is disabled)
        w._widgets["mb"].setValue(9.0)
        w._store_current()
        # 2. the criterion combo
        w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("mohr_coulomb"))
        w._store_current()
        assert w._criterion_combo.currentData() == "generalized_hoek_brown"
        # 3. a Pick button
        field = next(f for f in CRITERIA["generalized_hoek_brown"].fields if f.pick)
        w.pick_value = lambda key: 5.0
        w._pick(field, w._widgets[field.key])
        # 4. applying a fit (spec 006)
        result = fitting.fit("mohr_coulomb", fitting.TRIAXIAL, np.array([0.0, 1.0, 2.0]), np.array([1.0, 4.0, 7.0]),
                             fitting.LINEAR, {})
        w.apply_fit_parameters(result)
        # 5. Deduce Equivalent GSI
        w.deduce_equivalent_gsi()
        w._store_current()
        m = w._project.materials[index]
        assert (m.criterion, dict(m.parameters)) == before
        assert w._criterion_combo.currentData() == "generalized_hoek_brown"
    finally:
        w.deleteLater()


def test_window_rename_and_color() -> None:
    """RF-10: name and colour of a calibrated material change."""

    app, w, index = _window_with_calibrated()
    try:
        w._name_edit.setText("Fit A")
        w._name_edit.editingFinished.emit()
        w._set_material_color("#aa0000")
        m = w._project.materials[index]
        assert m.name == "Fit A" and m.color == "#aa0000" and m.read_only
    finally:
        w.deleteLater()


def test_window_duplicate_as_editable() -> None:
    """RF-11, U5: «Duplicate as Editable» gives a selected, editable copy, and undo takes it away."""

    app, w, index = _window_with_calibrated()
    try:
        assert w._duplicate_button.text() == "Duplicate as Editable"
        assert w._duplicate_act.text().replace("&", "") == "Duplicate as Editable"
        count = len(w._project.materials)
        w._read_only_duplicate.click()
        app.processEvents()
        copy = w._current_material()
        assert len(w._project.materials) == count + 1 and w._current == index + 1
        assert not copy.read_only and w._editors["mb"].isEnabled() and w._read_only_notice.isHidden()
        assert w._duplicate_button.text() == "Duplicate" and w._duplicate_act.text().replace("&", "") == "Duplicate Material"
        w.undo()
        app.processEvents()
        assert len(w._project.materials) == count
    finally:
        w.deleteLater()


# ------------------------------------------------------------------ T10: the band on the graphs


def _band_labels(canvas) -> list[str]:
    legend = canvas.axes.get_legend()
    return [t.get_text() for t in legend.get_texts()] if legend is not None else []


def test_window_band_drawn_in_data_space() -> None:
    """RF-5: triaxial calibration -> band in sigma1-sigma3 only; direct shear -> in tau-sigma_n only; dashed, material colour."""

    from ogr_data.core import calibration as cal

    app, w, index = _window_with_calibrated(95.0)
    try:
        bands = w._principal._bands
        assert len(bands) == 2 and not w._shear._bands
        colour = w._material_color(w._project.materials[index])
        assert all(line.get_linestyle() == "--" and line.get_color() == colour for line in bands)
        lower, upper = bands[0].get_ydata(), bands[1].get_ydata()
        assert np.all(lower < upper)
        # the centre of the band is the calibrated envelope
        record = w._project.materials[index].calibration
        x = bands[0].get_xdata()
        centre = cal.model_for(record["fit"], record["fixed"])(x, np.array(record["values"]))
        assert np.allclose((lower + upper) / 2.0, centre, rtol=1e-9)
        # direct shear: a Mohr-Coulomb calibration of a direct shear state
        rng = np.random.default_rng(2)
        xs = np.linspace(0.2, 3.0, 9)
        state = _direct_state(xs, 0.15 + 0.65 * xs + rng.normal(0.0, 0.05, xs.size))
        w.set_failure_states([state])
        result = cal.calibrate([state], cal.CalibrationSettings(strength_type="mohr_coulomb"))
        w.add_calibrated_material("Shear fit", result, cal.calibration_record(result, 90.0))
        w.refresh()
        app.processEvents()
        assert len(w._shear._bands) == 2 and len(w._principal._bands) == 2  # each in its own space
        # no level, or hidden: no band
        w._project.materials[index].visible = False
        w.refresh()
        assert len(w._principal._bands) == 0
    finally:
        w.deleteLater()


def test_window_band_follows_unit() -> None:
    """RF-5, spec 017: the band is drawn in MPa and shown in the display unit like the envelope."""

    app, w, index = _window_with_calibrated(95.0)
    try:
        before = w._principal._bands[0].get_ydata().copy()
        w._set_stress_unit("MPa")
        app.processEvents()
        assert np.allclose(w._principal._bands[0].get_ydata(), before) and w._principal.display_scale == 1.0
        w._set_stress_unit("kPa")
        assert w._principal.display_scale == 1000.0
    finally:
        w.deleteLater()


def test_window_band_legend_both_languages() -> None:
    """RF-5, U14: the legend names the level, in English and in Spanish."""

    from ogr_data.gui import i18n

    app, w, index = _window_with_calibrated(95.0)
    try:
        assert any("prediction interval 95 %" in t for t in _band_labels(w._principal)), _band_labels(w._principal)
    finally:
        w.deleteLater()
    try:
        i18n.set_language("es")
        app, w, index = _window_with_calibrated(95.0)
        try:
            assert any("intervalo de predicción del 95 %" in t for t in _band_labels(w._principal)), _band_labels(w._principal)
        finally:
            w.deleteLater()
    finally:
        i18n.set_language("en")


# ------------------------------------------------------------------ T11: the report


def test_report_calibration_rows() -> None:
    """RF-6: the report says a material is calibrated, from which states, and the level of its interval (EN/ES)."""

    from ogr_data.core import report
    from ogr_data.i18n import translator

    p, i = _calibrated_project(95.0)
    for lang, words in (("en", ("Calibrated", "Prediction interval", "95 %")),
                        ("es", ("Calibrado", "Intervalo de predicción", "95 %"))):
        document = report.build_html(p, [], translate=translator(lang), lang=lang)
        part = document.split('id="material_models"')[1]
        for word in words:
            assert word in part, (lang, word)
    p, i = _calibrated_project(None)
    part = report.build_html(p, []).split('id="material_models"')[1]
    assert "Calibrated" in part and "Not kept" in part
    # an ordinary material: no calibration rows
    from ogr_data.core.project import Project

    plain = report.build_html(Project.new(), []).split('id="material_models"')[1]
    assert "Calibrated" not in plain


def test_report_view_has_band() -> None:
    """RF-6: the band is in the graph views: the window's (its canvas) and the API's (api/render.py), EN and ES."""

    from ogr_data.api import render
    from ogr_data.core import calibration as cal

    p, i = _calibrated_project(95.0)
    band = cal.material_band(p.materials[i])
    assert band is not None and band["space"] == "principal" and band["level"] == 95.0
    for lang, text in (("en", "prediction interval 95 %"), ("es", "intervalo de predicción del 95 %")):
        fig = render.envelope_figure([p.materials[i]], "principal", "MPa", language=lang)
        ax = fig.axes[0]
        dashed = [line for line in ax.get_lines() if line.get_linestyle() == "--"]
        assert len(dashed) == 2, [line.get_linestyle() for line in ax.get_lines()]
        labels = [t.get_text() for t in ax.get_legend().get_texts()]
        assert any(text in label for label in labels), labels
        shear = render.envelope_figure([p.materials[i]], "shear", "MPa", language=lang)
        assert not [line for line in shear.axes[0].get_lines() if line.get_linestyle() == "--"]
    app, w, index = _window_with_calibrated(95.0)
    try:
        assert len(w._principal._bands) == 2  # the canvas a window view captures
    finally:
        w.deleteLater()
