# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 031: sigma3max by application (Custom, General, Tunnel, Slope) in view.

Numerical references (rule 1): ORMAS V2.0 captures (sigci 30 MPa, GSI 50,
mi 10, D 0): sig3max 7.5 MPa -> c 1.4941 MPa, phi 30.52 deg; tunnel and
slope with 0.026 MN/m3 (26 kN/m3) and 50 m, already validated in spec 009.
"""

from __future__ import annotations


# ---------------------------------------------------------------- T2: rules


def test_modes_and_availability() -> None:
    from ogr_data.core import application as ap

    assert ap.MODES == ("custom", "general", "tunnel", "slope")  # RF-1: order of the selector
    for criterion in ("generalized_hoek_brown", "hoek_brown"):  # RF-3
        assert all(ap.available(mode, criterion) for mode in ap.MODES)
        assert all(ap.unavailable_reason(mode, criterion) is None for mode in ap.MODES)
    for criterion in ("mohr_coulomb", "power_curve", "barton_bandis", "drucker_prager"):  # RF-2
        assert ap.available("custom", criterion)
        assert ap.unavailable_reason("custom", criterion) is None
        for mode in ("general", "tunnel", "slope"):
            assert not ap.available(mode, criterion)
            reason = ap.unavailable_reason(mode, criterion)
            assert reason and "Hoek-Brown" in reason and "sigcm" in reason and "sigci" in reason
    # one definition of the family, reused by the rest of the core
    from ogr_data.core import material_results as mr
    from ogr_data.core import project

    assert mr.HB_FAMILY == ap.HOEK_BROWN_FAMILY
    assert project.APPLICATION_MODES == ap.MODES


def test_criterion_change_rule() -> None:
    from ogr_data.core import application as ap

    # RF-12: a Hoek-Brown material in General / Tunnel / Slope goes to Custom on a non-HB criterion
    for mode in ("general", "tunnel", "slope"):
        assert ap.mode_after_criterion_change(mode, "mohr_coulomb") == ("custom", True)
        assert ap.mode_after_criterion_change(mode, "hoek_brown") == (mode, False)
    # RF-13: Custom stays Custom, also when coming back to Hoek-Brown
    assert ap.mode_after_criterion_change("custom", "generalized_hoek_brown") == ("custom", False)
    assert ap.mode_after_criterion_change("custom", "mohr_coulomb") == ("custom", False)


def test_unit_weight_and_depth_problems() -> None:
    from ogr_data.core import application as ap

    assert ap.input_problems(26.0, 50.0) == {}
    for gamma, depth, keys in ((0.0, 50.0, {"unit_weight"}), (-1.0, 50.0, {"unit_weight"}),
                               (26.0, 0.0, {"depth"}), (0.0, -5.0, {"unit_weight", "depth"}),
                               (float("nan"), 50.0, {"unit_weight"})):
        problems = ap.input_problems(gamma, depth)
        assert set(problems) == keys, (gamma, depth, problems)
        assert all(problems[k] == ap.INPUT_REASONS[k] for k in keys)
    assert "kN/m3" in ap.INPUT_REASONS["unit_weight"] and " m." in ap.INPUT_REASONS["depth"]


# ---------------------------------------------------------- T3: calculation


def _ormas_params(**changes) -> dict:
    """Generalized Hoek-Brown of the ORMAS V2.0 default case (kPa, as the registry)."""

    from ogr_data.core.models import defaults

    params = defaults("generalized_hoek_brown")
    params.update({"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0})
    params.update(changes)
    return params


def _close(value: float, expected: float, tol: float = 0.005) -> bool:
    return abs(value - expected) <= tol * abs(expected)


def test_general_matches_ormas() -> None:
    from ogr_data.core import application as ap
    from ogr_data.core import material_results as mr

    params = _ormas_params()
    assert ap.sig3max_general(30.0) == 7.5  # RF-4: sigci / 4
    sig3max = mr.application_sig3max("generalized_hoek_brown", params, "general", 0.026, 50.0, 1.0)
    assert sig3max == 7.5
    # ORMAS V2.0 with sig3max 7.5 MPa (capture 01_ormas_default.png): c 1.4941 MPa, phi 30.52 deg
    r = mr.ghb_result(params, sig3max)
    assert _close(r.mc.cohesion, 1.4941) and _close(r.mc.friction_deg, 30.52)
    # classic Hoek-Brown: its sigci is the compressive strength
    from ogr_data.core.models import defaults

    hb = defaults("hoek_brown")
    hb["compressive_strength"] = 50000.0
    assert mr.application_sig3max("hoek_brown", hb, "general", 0.026, 50.0, 1.0) == 12.5
    # GHB given by mb, s, a (spec 028): sigci still sets the range
    direct = _ormas_params(define_by="mb, s, a", mb=1.6768, s=0.0039, a=0.5057)
    assert mr.application_sig3max("generalized_hoek_brown", direct, "general", 0.026, 50.0, 1.0) == 7.5
    # custom and non-HB criteria: nothing from the application
    assert mr.application_sig3max("generalized_hoek_brown", params, "custom", 0.026, 50.0, 1.0) is None
    assert mr.application_sig3max("mohr_coulomb", defaults("mohr_coulomb"), "general", 0.026, 50.0, 1.0) is None


def test_tunnel_slope_with_kn_m3() -> None:
    from ogr_data.core import material_results as mr

    params = _ormas_params()
    gamma = 26.0 / 1000.0  # 26 kN/m3 as typed (RF-8), stored in MN/m3
    # ORMAS V2.0 (spec 009): tunnel 0.6642 MPa, c 0.3669 MPa, phi 49.98 deg
    tunnel = mr.application_sig3max("generalized_hoek_brown", params, "tunnel", gamma, 50.0, 7.5)
    assert _close(tunnel, 0.6642)
    r = mr.ghb_result(params, tunnel)
    assert _close(r.mc.cohesion, 0.3669) and _close(r.mc.friction_deg, 49.98)
    # slope 1.0610 MPa, c 0.4608 MPa, phi 46.50 deg
    slope = mr.application_sig3max("generalized_hoek_brown", params, "slope", gamma, 50.0, 7.5)
    assert _close(slope, 1.0610)
    r = mr.ghb_result(params, slope)
    assert _close(r.mc.cohesion, 0.4608) and _close(r.mc.friction_deg, 46.50)


def test_invalid_inputs_keep_no_sig3max() -> None:
    from ogr_data.core import material_results as mr
    from ogr_data.core import project

    gamma = 0.026
    # RF-16: unit weight or depth not positive
    assert mr.application_sig3max("generalized_hoek_brown", _ormas_params(), "tunnel", 0.0, 50.0, 7.5) is None
    assert mr.application_sig3max("generalized_hoek_brown", _ormas_params(), "slope", gamma, -1.0, 7.5) is None
    # spec 030: inputs out of range give no sigma3max (General would be negative)
    assert mr.application_sig3max("generalized_hoek_brown", _ormas_params(sigci=-4000.0), "general", gamma, 50.0, 7.5) is None
    assert mr.application_sig3max("generalized_hoek_brown", _ormas_params(gsi=0.0), "tunnel", gamma, 50.0, 7.5) is None
    # apply_application (moved from the API): sets the value, or keeps the last one
    m = project.Material(name="Rock", criterion="generalized_hoek_brown", parameters=_ormas_params(), sig3max_mpa=1.0)
    m.application = project.Application("general", gamma, 50.0)
    assert mr.apply_application(m) == 7.5 and m.sig3max_mpa == 7.5
    m.parameters["sigci"] = -1.0
    assert mr.apply_application(m) is None and m.sig3max_mpa == 7.5
    m.application = project.Application("custom", gamma, 50.0)
    m.parameters["sigci"] = 40000.0
    assert mr.apply_application(m) is None and m.sig3max_mpa == 7.5


# ------------------------------------------------ T4: new materials and files


def test_new_hoek_brown_material_starts_general() -> None:
    from ogr_data.core import database as mdb
    from ogr_data.core import material_factory as factory
    from ogr_data.core import project

    # RF-14: the rock template (Generalized Hoek-Brown, sigci 100 MPa by default) starts in General
    p = project.Project.new()
    rock = p.materials[p.add("rock")]
    assert rock.criterion == "generalized_hoek_brown"
    assert rock.application.mode == "general"
    assert rock.sig3max_mpa == float(rock.parameters["sigci"]) / 1000.0 / 4.0 == 25.0
    # RF-15: the defaults shown for Tunnel / Slope, 26 kN/m3 and 50 m (ORMAS V2.0)
    assert abs(rock.application.unit_weight * 1000.0 - 26.0) < 1e-9 and rock.application.depth == 50.0
    # and a database record (Generalized Hoek-Brown with the record's sigci)
    record = next(r for r in mdb.builtin_records() if factory.from_record(r).criterion == "generalized_hoek_brown")
    m = factory.from_record(record, 7.5)
    assert m.application.mode == "general"
    assert abs(m.sig3max_mpa - float(m.parameters["sigci"]) / 4000.0) < 1e-12


def test_other_new_materials_stay_custom() -> None:
    from ogr_data.core import material_factory as factory
    from ogr_data.core import project

    p = project.Project.new()
    assert p.materials[0].application.mode == "custom"  # "Add Material": Mohr-Coulomb
    for template in ("material", "soil"):
        m = p.materials[p.add(template)]
        assert m.application.mode == "custom" and m.sig3max_mpa == project.DEFAULT_SIG3MAX_MPA
    uscs = factory.from_uscs("GW", {}, 3.0)
    assert uscs.application.mode == "custom" and uscs.sig3max_mpa == 3.0

    class _Fit:  # a calibration result (spec 014) of a Hoek-Brown criterion keeps the range it brings
        criterion = "generalized_hoek_brown"
        parameters = project.Material.from_template("rock").parameters

    calibrated = factory.from_calibration("Calibrated", _Fit(), 4.0)
    assert calibrated.application.mode == "custom" and calibrated.sig3max_mpa == 4.0

    class _Roc:
        title, criterion, sig3max_mpa = "Imported", "generalized_hoek_brown", 9.0
        parameters = project.Material.from_template("rock").parameters

    roc = factory.from_roc(_Roc())
    assert roc.application.mode == "custom" and roc.sig3max_mpa == 9.0


def test_general_round_trip_and_old_files() -> None:
    from ogr_data.core import project

    p = project.Project.new()
    p.add("rock")
    p.materials[0].application = project.Application("tunnel", 0.027, 120.0)
    again = project.Project.from_dict(p.to_dict())
    assert [m.application.mode for m in again.materials] == ["tunnel", "general"]  # RF-18
    assert again.materials[1].sig3max_mpa == 25.0
    old = again.materials[0].application
    assert (old.unit_weight, old.depth) == (0.027, 120.0)
    # a file written before spec 031 (no "general") reads exactly as before
    data = p.to_dict()
    data["materials"][1]["application"] = {"mode": "slope", "unit_weight": 0.025, "depth": 30.0}
    data["materials"][1]["sig3max_mpa"] = 1.25
    read = project.Project.from_dict(data).materials[1]
    assert (read.application.mode, read.application.unit_weight, read.application.depth, read.sig3max_mpa) == (
        "slope", 0.025, 30.0, 1.25)


# ------------------------------------------------------------ T5: API and MCP


def test_api_general_mode() -> None:
    import tempfile
    from pathlib import Path

    from ogr_data.api import Conflict, Workspace, call
    from ogr_data.core import material_results as mr

    ws = Workspace(database_path=Path(tempfile.gettempdir()) / "ogr_data_test_no_db.json")
    pid = call(ws, "project_new", title="031")["project_id"]
    ormas = {"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0}
    # RF-17, RF-19: General through the API = the core (ORMAS: 7.5 MPa, c 1.4941 MPa, phi 30.52 deg)
    out = call(ws, "material_set", project_id=pid, criterion="generalized_hoek_brown", parameters=ormas,
               application_mode="general")
    assert out["application"]["mode"] == "general" and abs(out["sig3max_kpa"] - 7500.0) < 1e-9
    computed = call(ws, "material_compute", project_id=pid)["computed"]  # kPa
    assert abs(computed["c_kpa"] / 1000.0 - 1.4941) / 1.4941 < 0.005 and abs(computed["phi_deg"] - 30.52) / 30.52 < 0.005
    # sigci moves General's sigma3max
    out = call(ws, "material_set", project_id=pid, parameters={"sigci": 40000.0})
    assert abs(out["sig3max_kpa"] - 10000.0) < 1e-9
    # a sigma3max given with General is a conflict (it comes from sigci)
    try:
        call(ws, "material_set", project_id=pid, sig3max_kpa=5000.0)
        raise AssertionError("expected Conflict")
    except Conflict as exc:
        assert "general" in str(exc).lower()
    # RF-12 through the API: a non-HB criterion goes to custom, keeps sigma3max and says so
    out = call(ws, "material_set", project_id=pid, criterion="mohr_coulomb")
    assert out["application"]["mode"] == "custom" and abs(out["sig3max_kpa"] - 10000.0) < 1e-9 and out["notes"]
    # RF-14: material_add of a Hoek-Brown material and database_use give sigci / 4
    rock = call(ws, "material_add", project_id=pid, template="rock")
    assert rock["application"]["mode"] == "general" and abs(rock["sig3max_kpa"] - 25000.0) < 1e-9
    typed = call(ws, "material_add", project_id=pid, template="rock", parameters={"sigci": 60000.0})
    assert abs(typed["sig3max_kpa"] - 15000.0) < 1e-9
    ghb = call(ws, "material_add", project_id=pid, template="material", criterion="generalized_hoek_brown")
    assert ghb["application"]["mode"] == "general"
    soil_as_mc = call(ws, "material_add", project_id=pid, template="rock", criterion="mohr_coulomb")
    assert soil_as_mc["application"]["mode"] == "custom"
    record_id = call(ws, "database_search", query="granite")["records"][0]["record_id"]
    used = call(ws, "database_use", project_id=pid, record_id=record_id)["new_material"]
    assert used["application"]["mode"] == "general"
    assert abs(used["sig3max_kpa"] - used["parameters"]["sigci"] / 4.0) < 1e-6
    # the catalog lists the four modes, in the selector's order
    modes = call(ws, "catalog", kind="application_modes")
    assert modes["modes"] == ["custom", "general", "tunnel", "slope"] and "sigci / 4" in modes["note"]
    assert mr.HB_FAMILY == ("generalized_hoek_brown", "hoek_brown")


def test_mcp_offers_general() -> None:
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent / "ogr_data" / "mcp_server"
    server = (root / "server.py").read_text(encoding="utf-8")
    guide = (root / "guide.py").read_text(encoding="utf-8")
    assert 'Literal["custom", "general", "tunnel", "slope"]' in server
    assert "'general'" in guide and "sigci / 4" in guide


# -------------------------------------------------------------- T6: report


def test_report_application_rows() -> None:
    from ogr_data.core import project, report
    from ogr_data.gui.i18n import translator

    rock = project.Material.from_template("rock", "Granite")
    rows = dict(report.range_rows(rock, "MPa"))
    assert rows["Application"] == "General"  # RF-20
    assert "Unit weight" not in rows and rows["sig3max (envelope range)"].startswith("25")
    tunnel = rock.copy()
    tunnel.application = project.Application("tunnel", 0.026, 50.0)
    rows = dict(report.range_rows(tunnel, "MPa"))
    assert rows["Application"] == "Tunnel" and rows["Unit weight"] == "26 kN/m3" and rows["Tunnel depth"] == "50 m"
    slope = rock.copy()
    slope.application = project.Application("slope", 0.0255, 30.0)
    rows = dict(report.range_rows(slope, "kPa"))
    assert rows["Unit weight"] == "25.5 kN/m3" and rows["Slope height"] == "30 m"
    # Spanish (spec 024)
    es = dict(report.range_rows(rock, "MPa", translator("es")))
    assert es["Aplicación"] == "General"
    es = dict(report.range_rows(tunnel, "MPa", translator("es")))
    assert es["Aplicación"] == "Túnel" and es["Peso específico"] == "26 kN/m3" and es["Profundidad del túnel"] == "50 m"
    # the whole document says the same unit, also in its project settings table
    proj = project.Project.new()
    proj.materials[0] = tunnel
    document = report.build_html(proj, report.ReportViews())
    assert "26 kN/m3" in document and "MN/m3" not in document


# --------------------------------------------------------- window helpers


from contextlib import contextmanager  # noqa: E402


@contextmanager
def _window(stress_unit: str = "kPa"):
    from PySide6.QtWidgets import QApplication

    from ogr_data.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    try:
        w._set_stress_unit(stress_unit)
        w.show()
        app.processEvents()
        yield w, app
    finally:
        w.close()
        w.deleteLater()
        app.processEvents()


def _choose(w, combo, data) -> None:
    combo.setCurrentIndex(combo.findData(data))


# ---------------------------------------------------------- T7: the selector


def test_window_selector_availability() -> None:
    from PySide6.QtCore import Qt

    from ogr_data.core import application as ap

    with _window() as (w, app):
        combo = w._application_combo
        assert [combo.itemData(i) for i in range(combo.count())] == list(ap.MODES)  # RF-1
        assert [combo.itemText(i) for i in range(combo.count())] == ["Custom", "General", "Tunnel", "Slope"]
        model = combo.model()

        def enabled(i):
            return bool(model.item(i).flags() & Qt.ItemFlag.ItemIsEnabled)

        # the first material is Mohr-Coulomb: General, Tunnel and Slope are disabled, with the reason (RF-2)
        assert w._criterion_combo.currentData() == "mohr_coulomb"
        assert enabled(0) and not any(enabled(i) for i in (1, 2, 3))
        for i in (1, 2, 3):
            tip = combo.itemData(i, Qt.ItemDataRole.ToolTipRole)
            assert "Hoek-Brown" in tip and "σcm" in tip and "σci" in tip
        assert "Hoek-Brown" in combo.toolTip() and "Hoek-Brown" in combo.accessibleDescription()
        # Hoek-Brown criteria: the four are available, no reason left (RF-3)
        for criterion in ("generalized_hoek_brown", "hoek_brown"):
            _choose(w, w._criterion_combo, criterion)
            app.processEvents()
            assert all(enabled(i) for i in range(4))
            assert not combo.itemData(1, Qt.ItemDataRole.ToolTipRole)
            assert "Hoek-Brown criterion" not in combo.accessibleDescription()
            _choose(w, combo, "general")
            assert combo.currentData() == "general"
            _choose(w, combo, "custom")
        # back to a criterion outside the family: disabled again
        _choose(w, w._criterion_combo, "power_curve")
        app.processEvents()
        assert not enabled(1) and combo.currentData() == "custom"


# ------------------------------------------- T8: computed sigma3max and fields


def test_window_computed_sig3max() -> None:
    import time

    with _window("MPa") as (w, app):
        _choose(w, w._criterion_combo, "generalized_hoek_brown")
        w.set_form_values({"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0})
        app.processEvents()
        combo, spin = w._application_combo, w._sig3max
        # Custom: typed, no origin line
        assert combo.currentData() == "custom" and not spin.isReadOnly() and w._sig3max_source.isHidden()
        # RF-15: 26 kN/m3 and 50 m proposed, the unit weight in kN/m3 (RF-8)
        assert w._unit_weight.value() == 26.0 and w._unit_weight.suffix().strip() == "kN/m3"
        assert w._app_depth.value() == 50.0
        # General: sigci / 4, read only, labelled, its origin said (RF-4, RF-9)
        _choose(w, combo, "general")
        app.processEvents()
        assert abs(spin.value() - 7.5) < 1e-9 and spin.isReadOnly()
        # the value is visible: the text field keeps its width (it shrank to 1 px without buttons)
        assert spin.lineEdit().width() > spin.width() // 2 and spin.lineEdit().text().startswith("7.5")
        assert not w._sig3max_label.isHidden() and not w._sig3max_source.isHidden()
        assert "sigci/4" in w._sig3max_source.text().replace("σci", "sigci").replace(" ", "")
        assert w._app_fields.isHidden()  # General needs no unit weight or depth
        c, phi = (dict(w._results.rows())[k] for k in ("c", "φ"))
        assert c.startswith("1.49") and phi.startswith("30.5")  # ORMAS: 1.4941 MPa, 30.52 deg
        # RF-5: sigci moves it, redrawn in < 400 ms
        start = time.perf_counter()
        w.set_form_values({"sigci": 40000.0})
        app.processEvents()
        redraw = time.perf_counter() - start  # checked at the end (spec 043 RF-11: skipped on CI)
        assert abs(spin.value() - 10.0) < 1e-9
        w.set_form_values({"sigci": 30000.0})
        # Tunnel and Slope: the fields, 26 kN/m3 typed, the ORMAS values (RF-6, RF-7)
        _choose(w, combo, "tunnel")
        app.processEvents()
        assert not w._app_fields.isHidden() and w._depth_label.text() == "Tunnel depth"
        assert abs(spin.value() - 0.6642) / 0.6642 < 0.005 and spin.isReadOnly()
        assert "eq. 18" in w._sig3max_source.text()
        _choose(w, combo, "slope")
        app.processEvents()
        assert w._depth_label.text() == "Slope height" and abs(spin.value() - 1.0610) / 1.0610 < 0.005
        assert "eq. 19" in w._sig3max_source.text()
        w._unit_weight.setValue(30.0)  # 30 kN/m3 = 0.030 MN/m3 in the project
        app.processEvents()
        assert abs(w._current_material().application.unit_weight - 0.030) < 1e-12
        slope = spin.value()
        # RF-10, RF-11: back to Custom, editable, starting from the last computed value
        _choose(w, combo, "custom")
        app.processEvents()
        assert not spin.isReadOnly() and spin.value() == slope and w._sig3max_source.isHidden()
        assert w._app_fields.isHidden()
    from tests._needs import timing

    timing(redraw, 0.4, "redraw after a change of sigci (RF-5)")


def test_window_unit_weight_round_trip_is_exact() -> None:
    """Showing a stored unit weight in kN/m3 and reading it back changes no digit (no phantom undo step)."""

    from ogr_data.core import project

    with _window() as (w, app):
        p = project.Project.new()
        rock = p.materials[p.add("rock")]
        rock.application = project.Application("tunnel", 0.03439, 80.0)  # 0.03439 * 1000 / 1000 != 0.03439
        w._show_project(p)
        app.processEvents()
        w._load_material(1)
        app.processEvents()
        assert w._current_material().application.unit_weight == 0.03439
        assert abs(w._unit_weight.value() - 34.39) < 1e-9


# ------------------------------------- T9: criterion change and input errors


def test_window_criterion_change_to_custom() -> None:
    with _window("MPa") as (w, app):
        _choose(w, w._criterion_combo, "generalized_hoek_brown")
        w.set_form_values({"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0})
        _choose(w, w._application_combo, "tunnel")
        w._unit_weight.setValue(27.0)
        w._app_depth.setValue(120.0)
        app.processEvents()
        w._close_history_group()
        tunnel = w._sig3max.value()
        w.statusBar().clearMessage()
        # RF-12: Mohr-Coulomb -> Custom, sigma3max kept, said in the status bar
        _choose(w, w._criterion_combo, "mohr_coulomb")
        app.processEvents()
        assert w._application_combo.currentData() == "custom" and w._sig3max.value() == tunnel
        message = w.statusBar().currentMessage()
        assert "Custom" in message and "Ctrl+Z" in message and "σcm" in message
        assert w._current_material().application.mode == "custom"
        # one undo step: back to Generalized Hoek-Brown in Tunnel with its unit weight and depth
        w.statusBar().clearMessage()
        w.undo()
        app.processEvents()
        m = w._current_material()
        assert m.criterion == "generalized_hoek_brown" and m.application.mode == "tunnel"
        assert w._application_combo.currentData() == "tunnel"
        assert abs(m.application.unit_weight - 0.027) < 1e-12 and m.application.depth == 120.0
        assert abs(w._sig3max.value() - tunnel) < 1e-9
        assert w.statusBar().currentMessage() == ""  # undo says nothing about the application
        w.redo()
        app.processEvents()
        assert w._application_combo.currentData() == "custom" and w.statusBar().currentMessage() == ""
        # RF-13: back to Hoek-Brown, still Custom, no message
        _choose(w, w._criterion_combo, "hoek_brown")
        app.processEvents()
        assert w._application_combo.currentData() == "custom" and w.statusBar().currentMessage() == ""


def test_window_unit_weight_depth_notes() -> None:
    with _window("MPa") as (w, app):
        _choose(w, w._criterion_combo, "generalized_hoek_brown")
        w.set_form_values({"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0})
        _choose(w, w._application_combo, "slope")
        app.processEvents()
        good = w._sig3max.value()
        assert w._unit_weight_note.isHidden() and w._depth_note.isHidden()
        # RF-16: 0 kN/m3 -> the reason under the field, sigma3max unchanged
        w._unit_weight.setValue(0.0)
        app.processEvents()
        assert w._unit_weight.value() == 0.0
        assert not w._unit_weight_note.isHidden() and "kN/m3" in w._unit_weight_note.text()
        assert w._sig3max.value() == good
        w._unit_weight.setValue(26.0)
        w._app_depth.setValue(0.0)
        app.processEvents()
        assert w._unit_weight_note.isHidden() and not w._depth_note.isHidden() and " m" in w._depth_note.text()
        assert w._sig3max.value() == good
        w._app_depth.setValue(50.0)
        app.processEvents()
        assert w._depth_note.isHidden() and abs(w._sig3max.value() - good) < 1e-12


# ------------------------------------------------- T10: Spanish and tooltips


@contextmanager
def _language(code: str):
    from ogr_data.gui import i18n

    old = i18n.current_language()
    i18n.set_language(code)
    try:
        yield
    finally:
        i18n.set_language(old)


def test_window_in_spanish() -> None:
    with _language("es"), _window("MPa") as (w, app):
        combo = w._application_combo
        assert [combo.itemText(i) for i in range(combo.count())] == ["Personalizada", "General", "Túnel", "Talud"]
        assert "necesitan un criterio de Hoek-Brown" in combo.accessibleDescription()  # RF-2 in Spanish
        _choose(w, w._criterion_combo, "generalized_hoek_brown")
        _choose(w, combo, "general")
        app.processEvents()
        assert w._sig3max_source.text().startswith("Calculado: σci/4")
        _choose(w, combo, "tunnel")
        app.processEvents()
        assert w._sig3max_source.text() == "Calculado: Hoek et al. (2002), ec. 18 (túneles)"
        assert w._depth_label.text() == "Profundidad del túnel"
        labels = {label.text() for label in w._app_fields.findChildren(type(w._depth_label))}
        assert "Peso específico" in labels
        # the help of the fields: definition, unit kN/m3 and source (U11)
        tip = w._unit_weight.toolTip()
        assert "kN/m³" in tip and "Hoek" in tip and "27 kN/m³" in tip
        assert "túnel" in w._app_depth.toolTip()
        _choose(w, combo, "slope")
        app.processEvents()
        assert "talud" in w._app_depth.toolTip().lower() and w._depth_label.text() == "Altura del talud"
        assert "General (σci/4" in combo.toolTip()
        # RF-16 and RF-12 in Spanish
        w._unit_weight.setValue(0.0)
        app.processEvents()
        assert w._unit_weight_note.text() == "Debe ser mayor que 0 kN/m3."
        w._unit_weight.setValue(26.0)
        _choose(w, w._criterion_combo, "mohr_coulomb")
        app.processEvents()
        assert w.statusBar().currentMessage().startswith("Aplicación cambiada a Personalizada:")


# ---------------------------------------------------------- T11: rule 7


def test_every_mode_moves_the_number() -> None:
    """AGENTS.md rule 7: each mode changes sigma3max, c and phi with respect to Custom 1 MPa."""

    from ogr_data.core import material_results as mr

    params = _ormas_params()
    base = mr.ghb_result(params, 1.0).mc
    seen = set()
    for mode in ("general", "tunnel", "slope"):
        sig3max = mr.application_sig3max("generalized_hoek_brown", params, mode, 0.026, 50.0, 1.0)
        mc = mr.ghb_result(params, sig3max).mc
        assert sig3max != 1.0 and mc.cohesion != base.cohesion and mc.friction_deg != base.friction_deg, mode
        seen.add(round(sig3max, 6))
    assert len(seen) == 3  # and the three differ from each other
    # unit weight and depth move tunnel and slope
    for mode in ("tunnel", "slope"):
        ref = mr.application_sig3max("generalized_hoek_brown", params, mode, 0.026, 50.0, 1.0)
        assert mr.application_sig3max("generalized_hoek_brown", params, mode, 0.030, 50.0, 1.0) != ref
        assert mr.application_sig3max("generalized_hoek_brown", params, mode, 0.026, 80.0, 1.0) != ref
