# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 038: the report's graph views, wholly in the report's language.

The expected Spanish texts are those of the dictionaries (``ogr_data/i18n/es_*.py``,
which ``test_i18n`` checks), written here by hand so that a text taken from
the wrong place shows up.
"""

from __future__ import annotations

from ogr_data.core.models import defaults


def _material(criterion: str, name: str = "Rock", **changes):
    from ogr_data.core.project import Material

    params = defaults(criterion)
    params.update(changes)
    return Material(name=name, criterion=criterion, parameters=params)


def _project(*materials, unit: str = "MPa"):
    from ogr_data.core.project import Project

    proj = Project.new()
    proj.materials[:] = list(materials)
    proj.stress_unit = unit
    return proj


def _html(views, lang: str, *materials, unit: str = "MPa") -> str:
    from ogr_data.core import report
    from ogr_data.gui.i18n import DECIMAL_POINT, translator

    return report.build_html(_project(*materials, unit=unit), views, translate=translator(lang), lang=lang,
                             decimal=DECIMAL_POINT[lang])


def _section(document: str, anchor: str) -> str:
    start = document.index(anchor)
    end = document.find("</section>", start)
    return document[start:] if end < 0 else document[start:end]


def _views(document: str) -> str:
    return _section(document, 'id="views"')


def _ghb():
    """Generalized Hoek-Brown with "Set Residual to Peak" = Yes and the generalized Erm method (the defaults)."""

    rock = _material("generalized_hoek_brown", set_residual_to_peak=True,
                     modulus_method="Generalized Hoek & Diederichs (2006)")
    return rock


def _view(material, unit: str = "MPa", kind: str = "Strength Graphs", **extra):
    from ogr_data.core import report

    return report.material_view(material, unit, kind, **extra)


# ------------------------------------------------------------------ T1


def test_view_parameters_in_report_language() -> None:
    """RF-1: the values of the view's parameter table (yes/no, list options) in the report's language."""

    rock = _ghb()
    view = _view(rock)
    english, spanish = _views(_html([view], "en", rock)), _views(_html([view], "es", rock))
    assert "<th>Set Residual to Peak</th><td>Yes</td>" in english, english
    assert "<td>Generalized Hoek &amp; Diederichs (2006)</td>" in english
    assert "<th>Residual igual a pico</th><td>Sí</td>" in spanish, spanish
    assert "<td>Hoek &amp; Diederichs generalizado (2006)</td>" in spanish
    assert "<td>Yes</td>" not in spanish and "<td>Generalized Hoek &amp; Diederichs (2006)</td>" not in spanish
    assert "<td>Sí</td>" not in english
    # "No" too
    rock_no = _material("generalized_hoek_brown", set_residual_to_peak=False)
    assert "<th>Residual igual a pico</th><td>No</td>" in _views(_html([_view(rock_no)], "es", rock_no))


def test_view_without_snapshot_unchanged() -> None:
    """A view made as before (the API's, old tests'): its stored rows, the labels translated, as today."""

    from ogr_data.core import report

    legacy = report.ReportView(title="Old view", material="Granite", criterion="Generalized Hoek Brown",
                               parameters=[("GSI", "60"), ("Set Residual to Peak", "Yes")], results=[("mb", "7.6")])
    assert legacy.snapshot is None and legacy.title_kind == "" and legacy.images_by_lang == {}
    spanish = _views(_html([legacy], "es"))
    assert "<h3>1. Old view</h3>" in spanish
    assert "<th>GSI</th><td>60</td>" in spanish and "<th>Residual igual a pico</th><td>Yes</td>" in spanish
    assert "<th>mb</th><td>7,6</td>" in spanish


# ------------------------------------------------------------------ T2


def test_view_table_field_in_report_language() -> None:
    """RF-1: a table field ("{0} rows: ") in the report's language."""

    soil = _material("softening_hardening", "Sand", cone_hardening_type="Tabular", cap_type="Vertical",
                     cap_hardening_type="Tabular")
    view = _view(soil, "kPa")
    english, spanish = _views(_html([view], "en", soil, unit="kPa")), _views(_html([view], "es", soil, unit="kPa"))
    assert "<th>Cone Hardening Table</th><td>2 rows: (0, 0, 0) (0.01, 35, 10.5)</td>" in english, english
    assert "<td>2 filas: (0, 0, 0) (0,01, 35, 10,5)</td>" in spanish and "rows" not in spanish, spanish
    assert "<th>Cone Hardening Type</th><td>Tabular</td>" in english  # a list option, too
    assert "<td>Tabulado</td>" in spanish and "<td>Tabular</td>" not in spanish


def test_view_results_list_in_report_language() -> None:
    """RF-1: the list of results of a view without groups (no result computable) in the report's language."""

    rock = _material("generalized_hoek_brown", gsi=-50.0)  # outside [1, 100]: no groups, a line saying why
    view = _view(rock)
    assert view.result_groups == []
    english, spanish = _views(_html([view], "en", rock)), _views(_html([view], "es", rock))
    assert "<h4>Computed</h4>" in english and "<th>Computation</th><td>not available (" in english, english
    assert "<h4>Resultados</h4>" in spanish and "Computed" not in spanish
    assert "<th>Cálculo</th><td>no disponible (" in spanish and "not available" not in spanish, spanish


def _cells(document: str) -> list[str]:
    import re

    return re.findall(r"<td>(.*?)</td>", document)


def _numbers(cells) -> list[str]:
    import re

    return [n.replace(",", ".") for c in cells for n in re.findall(r"-?\d+(?:[.,]\d+)?(?:e[-+]?\d+)?", c)]


def test_view_numbers_same_in_both_languages() -> None:
    """RF-2 and the non-functional requirement: no number changes; only the decimal separator."""

    from ogr_data.core import report

    rock = _ghb()
    view = _view(rock)
    english, spanish = _views(_html([view], "en", rock)), _views(_html([view], "es", rock))
    assert _numbers(_cells(english)) == _numbers(_cells(spanish))
    assert any("," in c for c in _cells(spanish))  # the Spanish separator in the cells
    # the same numbers as "Defined Material Models" and as the rows stored when the view was added
    models = _section(_html([view], "en", rock), 'id="material_models"')
    params = _numbers(v for _, v in report.parameter_rows(rock, "MPa"))
    assert params == _numbers(v for _, v in view.parameters)
    assert set(params) <= set(_numbers(_cells(models))) and set(params) <= set(_numbers(_cells(english)))


def test_view_material_name_not_translated() -> None:
    """RF-2, edge case: a material called like a text of the interface keeps its name."""

    for name in ("Material", "Rock"):
        rock = _material("generalized_hoek_brown", name)
        view = _view(rock)
        spanish = _views(_html([view], "es", rock))
        assert f'<p class="muted">{name} · Hoek Brown generalizado · ' in spanish, spanish


def test_view_snapshot_independent_of_material() -> None:
    """Non-functional: the view is a snapshot (spec 015); editing the material later does not change it."""

    rock = _ghb()
    view = _view(rock)
    before = _views(_html([view], "es", rock))
    rock.parameters["gsi"] = 70.0
    rock.parameters["set_residual_to_peak"] = False
    rock.parameters["modulus_method"] = "Simplified Hoek & Diederichs (2006)"
    rock.name = "Changed"
    assert view.snapshot is not rock and view.snapshot.parameters["gsi"] != 70.0
    assert _views(_html([view], "es", rock)) == before


# ------------------------------------------------------------------ T3


def test_auto_view_title_in_report_language() -> None:
    """RF-3: the automatic title of a view is written in the report's language."""

    from ogr_data.core import report

    rock = _ghb()
    strength, paths = _view(rock), _view(rock, kind="Stress Path Graphs")
    english, spanish = _views(_html([strength, paths], "en", rock)), _views(_html([strength, paths], "es", rock))
    assert "<h3>1. Rock - Strength Graphs</h3>" in english and "<h3>2. Rock - Stress Path Graphs</h3>" in english
    assert "<h3>1. Rock - Gráficas de resistencia</h3>" in spanish
    assert "<h3>2. Rock - Gráficas de trayectorias de tensiones</h3>" in spanish
    views = report.ReportViews([strength, paths])
    from ogr_data.gui.i18n import translator

    assert views.titles() == ["Rock - Strength Graphs", "Rock - Stress Path Graphs"]
    assert views.titles(translator("es")) == ["Rock - Gráficas de resistencia",
                                              "Rock - Gráficas de trayectorias de tensiones"]


def test_renamed_view_title_kept() -> None:
    """RF-4: a title the user wrote stays as written, in the view and in the Samples table."""

    from ogr_data.core import report
    from ogr_data.gui.i18n import translator

    rock = _ghb()
    views = report.ReportViews([_view(rock, sample="sigma3 = 1 MPa")])
    assert views.rename(0, "  Mi vista de roca ") == "Mi vista de roca"
    for lang in ("en", "es"):
        document = _html(list(views), lang, rock)
        assert "<h3>1. Mi vista de roca</h3>" in _views(document), lang
        assert "<td>Mi vista de roca</td><td>sigma3 = 1 MPa</td>" in _section(document, 'id="samples"'), lang
    assert views.titles(translator("es")) == ["Mi vista de roca"] == views.titles()


def test_rename_with_auto_title_keeps_it_automatic() -> None:
    """RF-4: confirming the automatic title unchanged (in the window's language) leaves it automatic."""

    from ogr_data.core import report
    from ogr_data.gui.i18n import translator

    rock = _ghb()
    views = report.ReportViews([_view(rock)])
    es = translator("es")
    assert views.rename(0, "Rock - Gráficas de resistencia", es) == "Rock - Gráficas de resistencia"
    assert views.titles() == ["Rock - Strength Graphs"]  # still automatic: English in an English report
    assert views.rename(0, "Rock - Strength Graphs") == "Rock - Strength Graphs"
    assert views.titles(es) == ["Rock - Gráficas de resistencia"]
    # an empty title is refused, as before
    try:
        views.rename(0, "   ", es)
    except ValueError:
        pass
    else:
        raise AssertionError("empty title accepted")


# ------------------------------------------------------------------ T4

PNG_EN = b"\x89PNG\r\n\x1a\nEN"
PNG_ES = b"\x89PNG\r\n\x1a\nES"


def test_view_images_by_report_language() -> None:
    """RF-3: each report takes the images and captions of its language."""

    import base64

    rock = _ghb()
    view = _view(rock, images=[("Principal Stresses", PNG_EN)],
                 images_by_lang={"en": [("Principal Stresses", PNG_EN)], "es": [("Tensiones principales", PNG_ES)]})
    english, spanish = _views(_html([view], "en", rock)), _views(_html([view], "es", rock))
    en64, es64 = base64.b64encode(PNG_EN).decode(), base64.b64encode(PNG_ES).decode()
    assert "<figcaption>Principal Stresses</figcaption>" in english and en64 in english and es64 not in english
    assert "<figcaption>Tensiones principales</figcaption>" in spanish and es64 in spanish and en64 not in spanish
    assert "Principal Stresses" not in spanish


def test_view_images_fallback() -> None:
    """Without images by language, the images of the view, as today."""

    from ogr_data.core import report

    legacy = report.ReportView(title="Old view", images=[("sigma1 - sigma3", PNG_EN)])
    for lang in ("en", "es"):
        assert "<figcaption>sigma1 - sigma3</figcaption>" in _views(_html([legacy], lang)), lang
    # a language the view lacks falls back to its images too
    partial = report.ReportView(title="Partial", images=[("A", PNG_EN)], images_by_lang={"en": [("A", PNG_EN)]})
    assert "<figcaption>A</figcaption>" in _views(_html([partial], "es"))


# ------------------------------------------------------------------ T5


def test_drawing_language_context() -> None:
    """RF-3: drawing in another language for a moment; everything else as it was, also after an error."""

    import os

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QLocale

    from ogr_data.gui import i18n
    from ogr_data.gui.settings import app_settings

    settings = app_settings()
    saved = settings.value("language", None)
    i18n.set_language("en")
    try:
        locale = QLocale().name()
        with i18n.drawing_language("es"):
            assert i18n.current_language() == "es"
            assert i18n.tr("Principal Stresses") == "Tensiones principales"
            assert i18n.localize("1.5 MPa") == "1,5 MPa"
            assert QLocale().name() == locale  # Qt's default locale is not touched
        assert i18n.current_language() == "en" and i18n.tr("Principal Stresses") == "Principal Stresses"
        assert i18n.localize("1.5 MPa") == "1.5 MPa"
        try:
            with i18n.drawing_language("es"):
                raise RuntimeError("drawing failed")
        except RuntimeError:
            pass
        assert i18n.current_language() == "en"
        # the other way round, from a Spanish window
        i18n.set_language("es")
        es_locale = QLocale().name()
        with i18n.drawing_language("en"):
            assert i18n.tr("Principal Stresses") == "Principal Stresses" and i18n.localize("1.5") == "1.5"
        assert i18n.current_language() == "es" and QLocale().name() == es_locale
        assert settings.value("language", None) == saved  # the saved choice is not touched
        try:
            with i18n.drawing_language("fr"):
                pass
        except ValueError:
            pass
        else:
            raise AssertionError("unknown language accepted")
    finally:
        i18n.set_language("en")


# ------------------------------------------------------------------ T6


def _app():
    import os

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def _texts(canvas) -> tuple[str, str, str]:
    return canvas.axes.get_title(), canvas.axes.get_xlabel(), canvas.axes.get_ylabel()


def _legend(canvas) -> list[str]:
    legend = canvas.axes.get_legend()
    return [t.get_text() for t in legend.get_texts()] if legend is not None else []


def test_envelope_canvas_retranslate() -> None:
    """RF-3, RF-4, RF-5: the strength graph writes its title and axes again in the active language."""

    import numpy as np

    from ogr_data.core.graph_options import PlotOptions
    from ogr_data.gui import i18n
    from ogr_data.gui.plots import EnvelopeCanvas

    _app()
    i18n.set_language("en")
    canvas = EnvelopeCanvas("Principal Stresses", "sigma3 ({0})", "sigma1 ({0})", unit="MPa")
    try:
        english = _texts(canvas)
        assert english == ("Principal Stresses", "σ₃ (MPa)", "σ₁ (MPa)"), english
        # two materials drawn: a legend of names
        canvas.primary_label = "Rock"
        canvas.set_others([("Material", np.array([0.0, 1.0]), np.array([0.0, 2.0]), "")])
        canvas.redraw(np.array([0.0, 1.0]), np.array([1.0, 3.0]))
        legend = _legend(canvas)
        assert legend == ["Rock", "Material"], legend
        with i18n.drawing_language("es"):
            canvas.retranslate()
            spanish = _texts(canvas)
            assert spanish == ("Tensiones principales", "σ₃ (MPa)", "σ₁ (MPa)"), spanish
            assert _legend(canvas) == legend  # names of data, untouched (RF-5)
        canvas.retranslate()
        assert _texts(canvas) == english
        # the unit changes: labels in the active language with the new unit
        canvas.set_axes_labels("normal stress ({0})", "shear stress ({0})", "kPa")
        with i18n.drawing_language("es"):
            canvas.retranslate()
            assert canvas.axes.get_xlabel() != "normal stress (kPa)" and "(kPa)" in canvas.axes.get_xlabel()
        canvas.retranslate()
        assert canvas.axes.get_xlabel() == "normal stress (kPa)"
        # a title of the user's own (spec 016) is kept in both languages (RF-4)
        options = PlotOptions()
        options.title = "Granito de la cantera"
        canvas.apply_options(options)
        with i18n.drawing_language("es"):
            canvas.retranslate()
            assert canvas.axes.get_title() == "Granito de la cantera"
        canvas.retranslate()
        assert canvas.axes.get_title() == "Granito de la cantera"
    finally:
        canvas.deleteLater()
        i18n.set_language("en")


def test_window_canvases_follow_window_language() -> None:
    """RF-3: the window makes its strength graphs with English keys; on screen, its language, as before."""

    from ogr_data.gui import i18n
    from ogr_data.gui.main_window import MainWindow

    app = _app()
    for lang, title, shear in (("en", "Principal Stresses", "Shear - Normal Stresses"),
                               ("es", "Tensiones principales", None)):
        i18n.set_language(lang)
        w = MainWindow()
        w.ask_unsaved = lambda: "discard"
        try:
            assert w._principal.axes.get_title() == title, lang
            if shear:
                assert w._shear.axes.get_title() == shear
            assert "(kPa)" in w._principal.axes.get_xlabel() or "(MPa)" in w._principal.axes.get_xlabel()
            w._set_stress_unit("MPa")
            assert w._principal.axes.get_xlabel().endswith("(MPa)")
            assert w._path_canvases["axial"].title == i18n.tr("Axial Stress vs Axial Strain")
        finally:
            w._set_stress_unit("kPa")
            w.close()
            w.deleteLater()
            app.processEvents()
            i18n.set_language("en")


# ------------------------------------------------------------------ T7


def test_path_canvas_retranslate() -> None:
    """RF-3, RF-5: a stress path graph writes its title, axes and empty notice again; the legend stays."""

    import numpy as np

    from ogr_data.gui import i18n
    from ogr_data.gui.plots import PathCanvas

    _app()
    i18n.set_language("en")
    canvas = PathCanvas("Axial Stress vs Axial Strain", "Axial Strain", "Axial Stress", False, True)
    try:
        canvas.set_display(1.0, "MPa")
        canvas.set_series([])  # as the window draws it with nothing to show
        assert canvas.title == "Axial Stress vs Axial Strain" == canvas.axes.get_title()
        assert canvas.axes.get_xlabel() == "Axial Strain" and canvas.axes.get_ylabel() == "Axial Stress (MPa)"
        assert canvas.empty_message() == "No stress paths or computed test simulations"
        with i18n.drawing_language("es"):
            canvas.retranslate()
            assert canvas.title == "Tensión axial frente a deformación axial" == canvas.axes.get_title()
            assert canvas.axes.get_xlabel() == "Deformación axial", canvas.axes.get_xlabel()
            assert canvas.axes.get_ylabel() == "Tensión axial (MPa)", canvas.axes.get_ylabel()
            assert canvas.empty_message() == "Sin trayectorias ni simulaciones calculadas"
        canvas.retranslate()
        assert canvas.axes.get_title() == "Axial Stress vs Axial Strain" and canvas.axes.get_xlabel() == "Axial Strain"
        assert canvas.empty_message() == "No stress paths or computed test simulations"
        # with data: no notice, a legend of names that no language changes (RF-5)
        canvas.set_series([("Path 1", np.array([0.0, 0.01]), np.array([0.0, 5.0]), "#1f77b4"),
                           ("Test 1", np.array([0.0, 0.02]), np.array([0.0, 4.0]), "#d62728")])
        with i18n.drawing_language("es"):
            canvas.retranslate()
            assert canvas.empty_message() == "" and _legend(canvas) == ["Path 1", "Test 1"]
        canvas.retranslate()
        assert _legend(canvas) == ["Path 1", "Test 1"]
        # the CSV export keeps the English labels (spec 024)
        assert canvas.export_labels() == ("Axial Strain", "Axial Stress (MPa)")
    finally:
        canvas.deleteLater()
        i18n.set_language("en")


# ------------------------------------------------------------------ T8

from contextlib import contextmanager  # noqa: E402

CAPTIONS = {
    "en": {
        0: ["Principal Stresses", "Shear - Normal Stresses"],
        1: ["Axial Stress vs Axial Strain", "Volumetric Strain vs Axial Strain", "q vs Deviatoric Strain", "q vs p"],
    },
    "es": {
        0: ["Tensiones principales", "Tensión tangencial - tensión normal"],
        1: ["Tensión axial frente a deformación axial", "Deformación volumétrica frente a deformación axial",
            "q frente a deformación desviadora", "q frente a p"],
    },
}


@contextmanager
def _window(language: str = "en", theme: str | None = None):
    from ogr_data.gui import i18n
    from ogr_data.gui.main_window import MainWindow

    app = _app()
    i18n.set_language(language)
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    old_theme = w._theme
    try:
        if theme is not None:
            w._set_theme(theme)
        w._set_stress_unit("MPa")
        app.processEvents()
        yield w, app
    finally:
        if theme is not None:
            w._set_theme(old_theme)
        w._set_stress_unit("kPa")
        w.close()
        w.deleteLater()
        app.processEvents()
        i18n.set_language("en")


def _canvases(w, tab: int):
    return [w._principal, w._shear] if tab == 0 else list(w._path_canvases.values())


def _canvas_state(w, tab: int):
    return [(c.axes.get_title(), c.axes.get_xlabel(), c.axes.get_ylabel(), c.figure.get_facecolor(),
             getattr(c, "empty_message", lambda: "")()) for c in _canvases(w, tab)]


def test_add_view_captures_both_languages() -> None:
    """RF-1, RF-3: Add View To Report keeps the material's copy and draws each graph in both languages."""

    import time

    from ogr_data.gui import i18n

    timings = []
    for window_lang in ("en", "es"):
        with _window(window_lang) as (w, app):
            w._add_material("rock")
            for tab in (0, 1):
                w._graph_tabs.setCurrentIndex(tab)
                app.processEvents()
                start = time.perf_counter()
                view = w.add_view_to_report()
                timings.append((window_lang, tab, time.perf_counter() - start))
                assert set(view.images_by_lang) == {"en", "es"}, window_lang
                for lang in ("en", "es"):
                    captions = [caption for caption, _ in view.images_by_lang[lang]]
                    assert captions == CAPTIONS[lang][tab], (window_lang, lang, captions)
                    assert all(png[:8] == b"\x89PNG\r\n\x1a\n" for _, png in view.images_by_lang[lang])
                # each language its own drawing; the plain list is the window's (as before)
                assert [p for _, p in view.images_by_lang["en"]] != [p for _, p in view.images_by_lang["es"]]
                assert view.images == view.images_by_lang[window_lang]
                assert view.snapshot is not None and view.snapshot is not w._current_material()
                assert view.title_kind == ("Strength Graphs", "Stress Path Graphs")[tab]
                assert i18n.current_language() == window_lang
    for window_lang, tab, seconds in timings:
        print(f"  add view ({window_lang}, tab {tab}): {seconds:.2f} s")


def test_add_view_restores_window() -> None:
    """RF-3: after the drawings, the canvases are again in the window's language and theme."""

    from ogr_data.gui import i18n

    for window_lang in ("en", "es"):
        with _window(window_lang, theme="dark") as (w, app):
            w._add_material("rock")
            for tab in (0, 1):
                w._graph_tabs.setCurrentIndex(tab)
                app.processEvents()
                before = _canvas_state(w, tab)
                w.add_view_to_report()
                assert _canvas_state(w, tab) == before, (window_lang, tab)
                assert i18n.current_language() == window_lang
                assert w._theme == "dark"


def test_add_view_custom_graph_title() -> None:
    """RF-4: a graph with a title of the user's own is captioned with it in both languages."""

    import copy

    with _window("en") as (w, app):
        options = copy.deepcopy(w._principal.options)
        options.title = "Granito de la cantera"
        w._principal.apply_options(options)
        view = w.add_view_to_report()
        for lang in ("en", "es"):
            assert view.images_by_lang[lang][0][0] == "Granito de la cantera", lang
        assert view.images_by_lang["es"][1][0] == "Tensión tangencial - tensión normal"
        assert w._principal.axes.get_title() == "Granito de la cantera"


# ------------------------------------------------------------------ T9


def test_manage_views_titles_and_rename() -> None:
    """RF-4: Manage Report View lists the titles in the window's language and renames by the rule of T3."""

    from ogr_data.gui.i18n import translator
    from ogr_data.gui.report_dialog import ManageReportViewsDialog

    with _window("es") as (w, app):
        w._add_material("rock")
        name = w._current_material().name
        w.add_view_to_report()
        w._graph_tabs.setCurrentIndex(1)
        w.add_view_to_report()
        manage = ManageReportViewsDialog(w.report_views, w)  # not exec(): no modal dialog in a test
        try:
            auto = [f"{name} - Gráficas de resistencia", f"{name} - Gráficas de trayectorias de tensiones"]
            assert [manage.list.item(i).text() for i in range(manage.list.count())] == auto
            # the cell confirmed unchanged: still automatic, English in an English report
            manage.list.item(0).setText(manage.list.item(0).text())
            assert w.report_views.titles() == [f"{name} - Strength Graphs", f"{name} - Stress Path Graphs"]
            # a title of the user's own: kept in both languages
            manage.list.item(1).setText("  Trayectorias de la roca ")
            assert manage.list.item(1).text() == "Trayectorias de la roca"
            assert w.report_views.titles() == [f"{name} - Strength Graphs", "Trayectorias de la roca"]
            assert w.report_views.titles(translator("es"))[1] == "Trayectorias de la roca"
            # an empty title is refused: the cell shows the title again, in the window's language
            manage.list.item(0).setText("   ")
            assert manage.list.item(0).text() == auto[0]
        finally:
            manage.deleteLater()


# ------------------------------------------------------------------ T10

ENGLISH_ONLY = ["<td>Yes</td>", "rows: ", "Strength Graphs", "Stress Path Graphs", "Principal Stresses",
                "Shear - Normal Stresses", "Axial Stress vs Axial Strain", "q vs p",
                "Generalized Hoek &amp; Diederichs (2006)", "Set Residual to Peak", "Tabular<"]
SPANISH_ONLY = ["<td>Sí</td>", "filas: ", "Gráficas de resistencia", "Gráficas de trayectorias de tensiones",
                "Tensiones principales", "Tensión tangencial - tensión normal",
                "Tensión axial frente a deformación axial", "q frente a p",
                "Hoek &amp; Diederichs generalizado (2006)", "Residual igual a pico", "Tabulado<"]


def test_report_views_end_to_end() -> None:
    """RF-1, RF-3, RF-5, U14: views added in one language, the report generated after switching to the other."""

    from ogr_data.gui import i18n
    from ogr_data.gui.main_window import _OPEN_WINDOWS
    from ogr_data.gui.report_dialog import ReportGeneratorDialog

    for first, second in (("en", "es"), ("es", "en")):
        with _window(first) as (w, app):
            w._add_material("rock")  # Generalized Hoek-Brown, "Set Residual to Peak" = Yes
            rock = w._current_material().name
            w.add_view_to_report()
            w._graph_tabs.setCurrentIndex(1)  # its stress paths: data, or an empty graph with its notice
            w.add_view_to_report()
            w._add_material("soil")
            w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("softening_hardening"))
            combo = w._widgets["cone_hardening_type"]
            combo.setCurrentIndex(combo.findData("Tabular"))
            soil = w._current_material()
            w._graph_tabs.setCurrentIndex(0)
            w.add_view_to_report()
            other = w.set_language(second)  # a new window in the other language takes the views over
            other.ask_unsaved = lambda: "discard"  # no modal dialog when it closes
            try:
                assert other is not w and len(other.report_views) == 3
                dialog = ReportGeneratorDialog(other)
                try:
                    document = dialog.html()
                finally:
                    dialog.deleteLater()
                views = _views(document)
                wrong, right = (ENGLISH_ONLY, SPANISH_ONLY) if second == "es" else (SPANISH_ONLY, ENGLISH_ONLY)
                left = [text for text in wrong if text in views]
                assert not left, (first, second, left)
                missing = [text for text in right if text not in views]
                assert not missing, (first, second, missing)
                # names of data as they are, in any language (RF-2, RF-5)
                assert f"<h3>1. {rock} - " in views and f"{soil.name} - " in views
            finally:
                other.close()
                other.deleteLater()
                if other in _OPEN_WINDOWS:
                    _OPEN_WINDOWS.remove(other)
                app.processEvents()
                i18n.set_language("en")
