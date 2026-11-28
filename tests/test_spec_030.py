# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 030: precision of typed values and validation of sigci, GSI, mi and D.

References (rule 1): Hoek, Carranza-Torres & Corkum (2002), eq. 4
(s = exp((GSI - 100)/(9 - 3D)); GSI = 10, D = 1 gives s = e^-15) and
eq. 7 (sigt = -s sigci / mb). The ranges are those the calculation has
always applied (sigci > 0, 1 <= GSI <= 100, mi > 0, 0 <= D <= 1).
"""

from __future__ import annotations

import math
from contextlib import contextmanager

from ogr_data.core import hoek_brown
from ogr_data.core.models import defaults

EXAMPLE = {"sigci": 50000.0, "gsi": 45.0, "mi": 10.0, "d": 0.0}


def _ghb(**changes) -> dict:
    return {**defaults("generalized_hoek_brown"), **EXAMPLE, **changes}


# ------------------------------------------------------------------ T1


def test_input_ranges_inside_and_edges() -> None:
    """RF-7: the edges are valid."""

    for changes in ({"gsi": 1.0}, {"gsi": 100.0}, {"d": 0.0}, {"d": 1.0}, {"mi": 1e-6}, {"sigci": 1e-6}):
        assert hoek_brown.ghb_problems(_ghb(**changes)) == {}, changes


def test_input_ranges_outside_have_their_reason() -> None:
    """RF-4, RF-7: one reason per field, peak and residual."""

    cases = {"sigci": 0.0, "gsi": 0.0, "mi": 0.0, "d": 1.5}
    for key, value in cases.items():
        problems = hoek_brown.ghb_problems(_ghb(**{key: value}))
        assert set(problems) == {key}, (key, problems)
        assert problems[key] == hoek_brown.INPUT_REASONS[key]
    for key, value in (("gsi", 101.0), ("d", -0.1), ("mi", -1.0)):
        assert set(hoek_brown.ghb_problems(_ghb(**{key: value}))) == {key}
    # residual ones only while they are not equal to peak
    assert hoek_brown.ghb_problems(_ghb(gsi_residual=0.0)) == {}
    problems = hoek_brown.ghb_problems(_ghb(gsi_residual=0.0, set_residual_to_peak=False))
    assert problems == {"gsi_residual": hoek_brown.INPUT_REASONS["gsi"]}


def test_input_ranges_by_mode() -> None:
    """RF-4: with 'mb, s, a' GSI, mi and D are not used, sigci always is."""

    direct = _ghb(define_by="mb, s, a", mb=1.2, s=0.004, a=0.56, gsi=0.0, mi=0.0, d=7.0)
    assert hoek_brown.ghb_problems(direct) == {}
    assert set(hoek_brown.ghb_problems({**direct, "sigci": 0.0})) == {"sigci"}


def test_input_ranges_through_the_api() -> None:
    """RF-4: the API refuses them with the reason (in English, as the whole API)."""

    import tempfile
    from pathlib import Path

    from ogr_data.api import InvalidArgument, Workspace, call

    ws = Workspace(database_path=Path(tempfile.gettempdir()) / "ogr_data_test_no_db.json")
    pid = call(ws, "project_new", title="030")["project_id"]
    call(ws, "material_set", project_id=pid, criterion="generalized_hoek_brown", parameters=dict(EXAMPLE))
    try:
        call(ws, "material_set", project_id=pid, parameters={"gsi": 0.0})
    except InvalidArgument as exc:
        assert hoek_brown.INPUT_REASONS["gsi"] in str(exc)
    else:
        raise AssertionError("GSI = 0 accepted")
    assert call(ws, "material_get", project_id=pid)["parameters"]["gsi"] == 45.0


# ------------------------------------------------------------------ T2

S_POOR = math.exp(-15.0)  # Hoek et al. (2002) eq. 4 with GSI = 10, D = 1


@contextmanager
def _language(code: str):
    from ogr_data.gui import i18n

    old = i18n.current_language()
    i18n.set_language(code)
    try:
        yield
    finally:
        i18n.set_language(old)


def _type(spin, text: str) -> None:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    spin.lineEdit().selectAll()
    QTest.keyClicks(spin.lineEdit(), text)
    QTest.keyClick(spin.lineEdit(), Qt.Key.Key_Return)


def test_typed_value_is_kept_exact() -> None:
    """RF-1, RF-2: what is typed is the value, at any magnitude; the display is spec 025e's."""

    from PySide6.QtWidgets import QApplication

    from ogr_data.gui.number_spin import NumberSpinBox

    QApplication.instance() or QApplication([])
    typed = repr(S_POOR)  # '3.059023205018258e-07'
    for code, texts, shown in (
        ("en", (typed, "0.0000003059023205018258"), "3.05902e-07"),
        ("es", (typed.replace(".", ","), "0,0000003059023205018258"), "3,05902e-07"),
    ):
        with _language(code):
            for text in texts:
                spin = NumberSpinBox()
                spin.setRange(-1e9, 1e12)
                spin.show()
                _type(spin, text)
                assert spin.value() == S_POOR, (code, text, repr(spin.value()))
                assert spin.text() == shown, (code, spin.text())
                spin.setValue(123456.789012345)
                assert spin.value() == 123456.789012345
                spin.setValue(0.0)
                assert spin.text() == "0"
                spin.deleteLater()


def test_typed_value_reaches_project_clipboard_and_results() -> None:
    """RF-1, RF-3: the exact s is used (sigt, eq. 7), saved and copied."""

    import json
    import tempfile
    from pathlib import Path

    from PySide6.QtWidgets import QApplication

    from ogr_data.core import clipboard
    from ogr_data.core import material_results as mr
    from ogr_data.core.project import load_project
    from ogr_data.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    try:
        w._set_stress_unit("kPa")
        w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("generalized_hoek_brown"))
        w.set_form_values(EXAMPLE)
        combo = w._widgets["define_by"]
        combo.setCurrentIndex(combo.findData("mb, s, a"))
        w.show()
        app.processEvents()
        _type(w._widgets["s"], repr(S_POOR))
        app.processEvents()
        params = w._params()
        assert params["s"] == S_POOR
        sigt = mr.ghb_computed("generalized_hoek_brown", params, 7.5)["sigt_mpa"]
        assert math.isclose(sigt, -S_POOR * 50.0 / params["mb"], rel_tol=1e-12)
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "p.ogrdata")
            assert w.save_project_to(path)
            assert load_project(path).materials[0].parameters["s"] == S_POOR
        text = clipboard.material_text("x", "generalized_hoek_brown", params, mr.ghb_computed("generalized_hoek_brown", params, 7.5))
        assert json.loads(text[len(clipboard.PREFIX):])["parameters"]["s"] == S_POOR
    finally:
        w.close()
        w.deleteLater()
        app.processEvents()


# ------------------------------------------------------------------ T3


def test_window_explains_inputs_out_of_range() -> None:
    """RF-4, RF-5: the reason under GSI, no envelope and no old results; corrected, all comes back."""

    from PySide6.QtWidgets import QApplication

    from ogr_data.gui.i18n import tr
    from ogr_data.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    for code in ("en", "es"):
        with _language(code):
            w = MainWindow()
            w.ask_unsaved = lambda: "discard"
            try:
                w._set_stress_unit("kPa")
                w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("generalized_hoek_brown"))
                w.set_form_values(EXAMPLE)
                w.show()
                app.processEvents()
                assert w._results.rows()
                w.set_form_values({"gsi": 0.0})
                app.processEvents()
                note = w._field_notes["gsi"]
                assert note.isVisible() and note.text() == tr(hoek_brown.INPUT_REASONS["gsi"]), note.text()
                assert w._curves["principal"] is None and not w._results.rows()
                assert w._results.results_text() == tr("Not computed: correct the values marked in the parameters.")
                w.set_form_values({"gsi": 45.0, "d": 2.0, "sigci": 0.0})
                app.processEvents()
                assert not note.isVisible()
                assert w._field_notes["d"].isVisible() and w._field_notes["sigci"].isVisible()
                w.set_form_values({"d": 0.0, "sigci": 50000.0})
                app.processEvents()
                assert not any(n.isVisible() for n in w._field_notes.values())
                assert w._curves["principal"] is not None and w._results.rows()
                # residual ones, once they are not equal to peak
                w._widgets["set_residual_to_peak"].setChecked(False)
                w.set_form_values({"mi_residual": 0.0})
                app.processEvents()
                assert w._field_notes["mi_residual"].text() == tr(hoek_brown.INPUT_REASONS["mi"])
            finally:
                w.close()
                w.deleteLater()
                app.processEvents()


# ------------------------------------------------------------------ T4


def test_define_by_refused_in_the_interface_language() -> None:
    """RF-6: with D = 2 the mode does not change and the status bar says why, in Spanish."""

    from PySide6.QtWidgets import QApplication

    from ogr_data.gui.i18n import tr
    from ogr_data.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    with _language("es"):
        w = MainWindow()
        w.ask_unsaved = lambda: "discard"
        try:
            w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("generalized_hoek_brown"))
            w.set_form_values({**EXAMPLE, "d": 2.0})
            w.show()
            app.processEvents()
            combo = w._widgets["define_by"]
            combo.setCurrentIndex(combo.findData("mb, s, a"))
            app.processEvents()
            assert combo.currentData() == "GSI" and w._params()["define_by"] == "GSI"
            message = w.statusBar().currentMessage()
            assert tr(hoek_brown.INPUT_REASONS["d"]) in message and "must" not in message, message
            assert message.startswith(tr("Define by not changed: {0}").split("{0}")[0])
        finally:
            w.close()
            w.deleteLater()
            app.processEvents()
