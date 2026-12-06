# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 037: the report without parameters nothing uses, nor internal keys."""

from __future__ import annotations

from ogr_data.core.models import CRITERIA, defaults

#: The residual fields of each criterion with "Set Residual to Peak", read
#: from the registry (core.models) by hand: written here, not taken from the
#: function under test, so that a field missing from its block shows up.
RESIDUALS = {
    "mohr_coulomb": {"residual_tensile", "residual_cohesion", "residual_friction"},
    "hoek_brown": {"residual_mb", "residual_s"},
    "generalized_hoek_brown": {"gsi_residual", "mi_residual", "d_residual", "mb_residual", "s_residual", "a_residual"},
    "drucker_prager": {"residual_tensile", "residual_q", "residual_k"},
}


def _params(criterion: str, **changes) -> dict:
    params = defaults(criterion)
    params.update(changes)
    return params


# ------------------------------------------------------------------ T1


def test_residual_fields_unused() -> None:
    """RF-1, RF-3: the residual fields nothing reads while "Set Residual to Peak" is Yes."""

    from ogr_data.core.parameter_blocks import unused_residual_fields

    # RF-3: the criteria with the option are exactly these four
    with_option = {k for k, c in CRITERIA.items() if any(f.key == "set_residual_to_peak" for f in c.fields)}
    assert with_option == set(RESIDUALS), with_option
    for criterion, expected in RESIDUALS.items():
        keys = {f.key for f in CRITERIA[criterion].fields}
        assert expected <= keys, (criterion, expected - keys)  # the hand-written list is the registry's
        assert set(unused_residual_fields(criterion, _params(criterion, set_residual_to_peak=True))) == expected
        assert unused_residual_fields(criterion, _params(criterion, set_residual_to_peak=False)) == ()
        # a project without the key: the registry default (Yes), the value the calculation takes
        missing = _params(criterion)
        missing.pop("set_residual_to_peak")
        assert set(unused_residual_fields(criterion, missing)) == expected
    # Generalized Hoek-Brown by "mb, s, a": the same residual fields (spec 028 removes the others)
    by_constants = _params("generalized_hoek_brown", define_by="mb, s, a", set_residual_to_peak=True)
    assert set(unused_residual_fields("generalized_hoek_brown", by_constants)) == RESIDUALS["generalized_hoek_brown"]
    # a "Residual" block without the option (Power Curve, Barton-Bandis) and criteria without one
    for criterion in ("power_curve", "barton_bandis", "cam_clay", "modified_cam_clay", "norsand", "softening_hardening"):
        assert unused_residual_fields(criterion, _params(criterion)) == (), criterion


# ------------------------------------------------------------------ T2


def _material(criterion: str, name: str = "M", **changes):
    from ogr_data.core.project import Material

    return Material(name=name, criterion=criterion, parameters=_params(criterion, **changes))


def _labels(criterion: str, keys) -> set[str]:
    by_key = {f.key: f.label for f in CRITERIA[criterion].fields}
    return {by_key[k] for k in keys}


def test_rows_without_unused_residuals() -> None:
    """RF-1, RF-2, RF-3: with Yes no residual row (the checkbox row stays); with No all, with their values."""

    from ogr_data.core import report

    for criterion, residuals in RESIDUALS.items():
        names = _labels(criterion, residuals)
        yes = dict(report.parameter_rows(_material(criterion, set_residual_to_peak=True), "kPa"))
        no = dict(report.parameter_rows(_material(criterion, set_residual_to_peak=False), "kPa"))
        assert not names & set(yes), (criterion, names & set(yes))
        assert yes["Set Residual to Peak"] == "Yes" and no["Set Residual to Peak"] == "No"
        # RF-2: with No, every residual row that the mode of the material uses (spec 028 keeps its rule)
        from ogr_data.core.models import inactive_fields

        active = residuals - set(inactive_fields(criterion, _params(criterion, set_residual_to_peak=False)))
        assert _labels(criterion, active) <= set(no), (criterion, _labels(criterion, active) - set(no))
        # the checkbox moves the report (rule 7): the only difference is the residual rows
        assert set(no) - set(yes) == _labels(criterion, active)
        assert {k: v for k, v in no.items() if k in yes and k != "Set Residual to Peak"} == {
            k: v for k, v in yes.items() if k != "Set Residual to Peak"
        }
    # RF-2 with values: a Mohr-Coulomb residual set of its own is written as it is
    mc = dict(report.parameter_rows(_material("mohr_coulomb", set_residual_to_peak=False, residual_cohesion=4.0,
                                              residual_friction=28.0), "kPa"))
    assert mc["Residual Cohesion"] == "4 kPa" and mc["Residual Friction Angle"] == "28°"


def test_ghb_mb_s_a_residuals() -> None:
    """Edge case: GHB by "mb, s, a" with Yes shows neither GSI/mi/D residuals (spec 028) nor mb/s/a residuals (RF-1)."""

    from ogr_data.core import report

    m = _material("generalized_hoek_brown", define_by="mb, s, a", set_residual_to_peak=True)
    labels = set(dict(report.parameter_rows(m, "MPa")))
    assert not _labels("generalized_hoek_brown", RESIDUALS["generalized_hoek_brown"]) & labels
    assert "Set Residual to Peak" in labels and "mb" in labels


# ------------------------------------------------------------------ T3


def _expected_labels(material) -> list[str]:
    """The rows the report must write, in the registry's order: used, active, not an unused residual."""

    from ogr_data.core.models import inactive_fields
    from ogr_data.core.parameter_blocks import unused_residual_fields

    skipped = set(inactive_fields(material.criterion, material.parameters))
    skipped |= set(unused_residual_fields(material.criterion, material.parameters))
    return [f.label for f in CRITERIA[material.criterion].fields if f.used and f.key not in skipped]


def test_rows_without_unused_fields() -> None:
    """RF-6: no field the registry marks unused is written; every used and active one is."""

    from ogr_data.core import report

    unused_total = 0
    for criterion, c in CRITERIA.items():
        unused_total += sum(not f.used for f in c.fields)
        for residual_to_peak in (True, False):
            changes = {"set_residual_to_peak": residual_to_peak} if criterion in RESIDUALS else {}
            m = _material(criterion, **changes)
            labels = [label for label, _ in report.parameter_rows(m, "kPa")]
            assert labels == _expected_labels(m), (criterion, residual_to_peak)
    # the twelve fields of spec 026 that no calculation reads (spec 037, context 3), less
    # Cap Softening, which the NorSand simulations read since spec 040
    assert unused_total == 11
    # the measured example: a default Power Curve loses its six unused rows
    pc = report.parameter_rows(_material("power_curve"), "kPa")
    assert [label for label, _ in pc] == ["a Parameter", "b Parameter", "c Parameter", "d Parameter", "Waviness"]


def test_unused_field_with_other_value() -> None:
    """Edge case: an unused field with a value of its own (an imported .roc) is not written either."""

    from ogr_data.core import report

    m = _material("power_curve", residual_a=0.9, dilation_ratio=0.2)
    labels = {label for label, _ in report.parameter_rows(m, "kPa")}
    assert "Residual a Parameter" not in labels and "Dilation Ratio" not in labels
    assert m.parameters["residual_a"] == 0.9  # still in the project


def test_field_marked_used_comes_back() -> None:
    """RF-7: the day a calculation reads a field (its mark changes), the report writes it again."""

    from ogr_data.core import report

    field = next(f for f in CRITERIA["power_curve"].fields if f.key == "dilation_ratio")
    assert not field.used
    object.__setattr__(field, "used", True)  # Field is frozen: the registry is shared, so restore it below
    try:
        labels = {label for label, _ in report.parameter_rows(_material("power_curve"), "kPa")}
        assert "Dilation Ratio" in labels
    finally:
        object.__setattr__(field, "used", False)
    labels = {label for label, _ in report.parameter_rows(_material("power_curve"), "kPa")}
    assert "Dilation Ratio" not in labels


# ------------------------------------------------------------------ T4


def test_kept_rows_and_results_unchanged() -> None:
    """Non-functional: no number changes; only which rows are written."""

    from ogr_data.core import report

    # every row that stays has the text it had before RF-6: rows written with the
    # unused fields marked used (the behaviour before), less those fields
    unused = [f for c in CRITERIA.values() for f in c.fields if not f.used]
    for criterion, c in CRITERIA.items():
        m = _material(criterion)
        now = report.parameter_rows(m, "MPa")
        for f in unused:
            object.__setattr__(f, "used", True)
        try:
            before = report.parameter_rows(m, "MPa")
        finally:
            for f in unused:
                object.__setattr__(f, "used", False)
        hidden = {f.label for f in c.fields if not f.used}
        assert now == [row for row in before if row[0] not in hidden], criterion
    # the results do not depend on the rows: Yes, or No with the residual set equal to the peak one
    same_as_peak = {
        "mohr_coulomb": {"residual_tensile": 0.0, "residual_cohesion": 10.5, "residual_friction": 35.0},
        "generalized_hoek_brown": {"gsi_residual": 50.0, "mi_residual": 10.0, "d_residual": 0.0},
    }
    for criterion, residual in same_as_peak.items():
        base = _params(criterion)
        peak = {k.replace("residual_", "peak_") if criterion == "mohr_coulomb" else k.replace("_residual", ""): v
                for k, v in residual.items()}
        assert {k: base[k] for k in peak} == peak, criterion  # the defaults are equal, as the comparison needs
        yes = report.result_snapshot(_material(criterion, set_residual_to_peak=True), "MPa")
        no = report.result_snapshot(_material(criterion, set_residual_to_peak=False, **residual), "MPa")
        assert yes == no, criterion


# ------------------------------------------------------------------ T5


def _view_html(criterion_text: str, lang: str) -> str:
    """The "Graph Views" section of a report with one view whose criterion is ``criterion_text``."""

    from ogr_data.core import report
    from ogr_data.core.project import Project
    from ogr_data.gui.i18n import translator

    view = report.ReportView(title="Rock", material="Rock", criterion=criterion_text, parameters=[("GSI", "55")])
    document = report.build_html(Project.new(), [view], translate=translator(lang), lang=lang)
    start = document.index('id="view-1"')
    return document[start:document.index("</div>", start)]


def test_view_with_criterion_key() -> None:
    """RF-5: a view holding the registry key is written with the criterion's name, in the report's language."""

    for text in ("generalized_hoek_brown", "Generalized Hoek Brown"):  # the key (old API views) and the name
        english, spanish = _view_html(text, "en"), _view_html(text, "es")
        assert "Rock · Generalized Hoek Brown · " in english, english
        assert "Rock · Hoek Brown generalizado · " in spanish, spanish
        assert "generalized_hoek_brown" not in english + spanish
    # a text that is no key of the registry is left as it is (a view title, a free text)
    assert "Rock · My own model · " in _view_html("My own model", "en")


# ------------------------------------------------------------------ T6


def test_api_report_names_and_rows() -> None:
    """RF-4, RF-1, RF-6: the API's views carry the criterion's name, and no unused row is written anywhere."""

    import tempfile
    from pathlib import Path

    from ogr_data.api import Workspace, call

    folder = Path(tempfile.mkdtemp(prefix="ogr-data-037-"))
    ws = Workspace(workdir=str(folder))
    call(ws, "project_new", title="Spec 037")
    call(ws, "material_set", name="Rock", criterion="generalized_hoek_brown",
         parameters={"sigci": 120000, "gsi": 55, "mi": 29, "d": 0, "set_residual_to_peak": True})
    call(ws, "material_add", name="Joint", criterion="power_curve")
    # RF-4: the views the API builds hold the name, as the window's do (RF-5 alone would hide a key in the HTML)
    from ogr_data.core import report

    captured: list = []
    original = report.build_html

    def spy(project, views=(), *args, **kwargs):
        captured.extend(views)
        return original(project, views, *args, **kwargs)

    report.build_html = spy
    try:
        call(ws, "report_generate", path="report.html", views=["Rock", "Joint"])
    finally:
        report.build_html = original
    assert [v.criterion for v in captured] == ["Generalized Hoek Brown", "Power Curve"]
    document = (folder / "report.html").read_text(encoding="utf-8")
    assert "generalized_hoek_brown" not in document and "power_curve" not in document
    assert "Rock · Generalized Hoek Brown · " in document and "Joint · Power Curve · " in document
    for label in ("GSI Residual", "mi Residual", "D Residual", "Tensile Cutoff Type",
                  "Residual a Parameter", "Residual Waviness", "Dilation Ratio"):
        assert label not in document, label
    # the checkbox row stays: once in the view, once in "Defined Material Models"
    assert document.count("Set Residual to Peak") == 2


# ------------------------------------------------------------------ T7


def _section(document: str, anchor: str) -> str:
    """The part of the report from the heading that holds ``anchor`` to the next section."""

    start = document.index(anchor)
    end = document.find("</section>", start)
    return document[start:] if end < 0 else document[start:end]


def test_window_view_and_snapshot() -> None:
    """RF-1, RF-4, RF-6 and the snapshot edge case, through the window (offscreen), in both languages."""

    import os

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    from ogr_data.core import report
    from ogr_data.gui.i18n import translator
    from ogr_data.gui.main_window import MainWindow

    QApplication.instance() or QApplication([])
    w = MainWindow()
    try:
        w._add_material("rock")  # Generalized Hoek-Brown, "Set Residual to Peak" = Yes by default
        assert w._widgets["set_residual_to_peak"].isChecked()
        view = w.add_view_to_report()
        labels = {label for label, _ in view.parameters}
        assert view.criterion == "Generalized Hoek Brown"  # RF-4
        assert ("Set Residual to Peak", "Yes") in view.parameters
        assert not labels & {"GSI Residual", "mi Residual", "D Residual", "Tensile Cutoff Type"}  # RF-1, RF-6
        # the view is a snapshot; "Defined Material Models" follows the material as it is now
        w._widgets["set_residual_to_peak"].setChecked(False)
        assert {label for label, _ in view.parameters} == labels
        for lang, residual, criterion in (("en", "GSI Residual", "Generalized Hoek Brown"),
                                          ("es", "GSI residual", "Hoek Brown generalizado")):
            document = report.build_html(w.report_project(), w.report_views, translate=translator(lang), lang=lang)
            in_view = _section(document, 'id="view-1"')  # the only view: up to the end of its section
            assert f"Rock · {criterion} · " in in_view, lang
            assert residual not in in_view, lang
            models = _section(document, 'id="material_models"')
            assert residual in models, lang  # the material now has its own residual set
            assert "generalized_hoek_brown" not in document
            assert translator(lang)("Tensile Cutoff Type") not in document, lang
    finally:
        w.hide()
        w.deleteLater()
