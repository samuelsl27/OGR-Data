# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 039: the report of the API and the MCP, also in Spanish.

The expected Spanish texts are those of the dictionaries
(``ogr_data/i18n/es_*.py``, which ``test_i18n`` checks), written here by
hand so that a text taken from the wrong place shows up.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------------ T1


def test_i18n_package_without_qt() -> None:
    """RF-1, RF-2: the dictionaries can be read without Qt and without the window."""

    code = (
        "import sys; from ogr_data.i18n import LANGUAGES, translator;"
        "assert translator('es')('Undo') == 'Deshacer', translator('es')('Undo');"
        "assert list(LANGUAGES) == ['en', 'es'];"
        "bad = [m for m in sys.modules if m.startswith(('PySide6', 'ogr_data.gui'))]; print(bad)"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == "[]", out.stdout + out.stderr


def test_translator_ignores_window_language() -> None:
    """RF-4: a translator for a language does not follow the window's active language."""

    from ogr_data import i18n as base
    from ogr_data.gui import i18n

    try:
        i18n.set_language("es")
        assert base.translator("en")("Undo") == "Undo"
        assert base.translator("es")("Undo") == "Deshacer"
        i18n.set_language("en")
        assert base.translator("es")("Undo") == "Deshacer"
        assert base.translator("en")("Undo") == "Undo"
    finally:
        i18n.set_language("en")
    # the window's module gives the same objects (one dictionary, not two)
    assert i18n.spanish() is base.spanish() and i18n.LANGUAGES is base.LANGUAGES
    assert i18n.DECIMAL_POINT is base.DECIMAL_POINT


def test_localize_by_code() -> None:
    from ogr_data.i18n import localize

    assert localize("c = 1.5 MPa, phi 30.52 (eq. 7, 2026)", "es") == "c = 1,5 MPa, phi 30,52 (eq. 7, 2026)"
    assert localize("c = 1.5 MPa", "en") == "c = 1.5 MPa"


# ------------------------------------------------------------------ T3


def _small_rock():
    """A weak rock in a short range: the ticks of its envelopes have decimals."""

    from ogr_data.core.models import defaults
    from ogr_data.core.project import Material

    params = defaults("generalized_hoek_brown")
    params.update(sigci=1000.0, gsi=50.0, mi=10.0, d=0.0)
    return Material(name="Rock", criterion="generalized_hoek_brown", parameters=params, sig3max_mpa=0.25)


def _ticks(fig) -> list[str]:
    fig.canvas.draw()
    ax = fig.axes[0]
    return [t.get_text() for t in ax.get_xticklabels() + ax.get_yticklabels()]


def test_render_axes_in_spanish() -> None:
    """RF-6: axis labels in the report's language, with the window's words, and a decimal comma in the ticks."""

    from ogr_data.api.render import envelope_figure

    rock = _small_rock()
    principal = envelope_figure([rock], "principal", "MPa", language="es").axes[0]
    assert (principal.get_xlabel(), principal.get_ylabel()) == ("sigma3 (MPa)", "sigma1 (MPa)")
    shear_es = envelope_figure([rock], "shear", "MPa", language="es")
    assert (shear_es.axes[0].get_xlabel(), shear_es.axes[0].get_ylabel()) == ("tensión normal (MPa)", "tensión tangencial (MPa)")
    shear_en = envelope_figure([rock], "shear", "MPa", language="en")
    english, spanish = _ticks(shear_en), _ticks(shear_es)
    assert any("." in t for t in english), english  # the case does test a decimal separator
    assert not any("." in t for t in spanish), spanish
    assert spanish == [t.replace(".", ",") for t in english]


def test_render_empty_notice_in_spanish() -> None:
    """RF-6: the notice of a graph with nothing to draw, in the report's language."""

    from ogr_data.api.render import envelope_figure

    texts = lambda fig: [t.get_text() for t in fig.axes[0].texts]  # noqa: E731
    assert texts(envelope_figure([], "principal", "MPa", language="es")) == ["sin envolvente que dibujar en este espacio"]
    assert texts(envelope_figure([], "principal", "MPa")) == ["no envelope to draw in this space"]


def test_render_english_unchanged() -> None:
    """RF-6, RF-4: in English the picture is today's: the same bytes with "en" and without a language."""

    from ogr_data.api.render import envelope_figure, envelope_png

    rock = _small_rock()
    for plot in ("principal", "shear"):
        assert envelope_png([rock], plot, "MPa") == envelope_png([rock], plot, "MPa", language="en"), plot
    shear = envelope_figure([rock], "shear", "kPa").axes[0]
    assert (shear.get_xlabel(), shear.get_ylabel()) == ("normal stress (kPa)", "shear stress (kPa)")
    principal = envelope_figure([rock], "principal", "kPa").axes[0]
    assert (principal.get_xlabel(), principal.get_ylabel()) == ("sigma3 (kPa)", "sigma1 (kPa)")
    # the default tick formatter is left as it is in English
    from matplotlib.ticker import ScalarFormatter

    assert type(principal.xaxis.get_major_formatter()) is ScalarFormatter


# ------------------------------------------------------------------ T4


def _api(folder: Path):
    """A workspace in ``folder`` with a rock (Generalized Hoek-Brown) and a soil (Mohr-Coulomb)."""

    from ogr_data.api import Workspace, call

    ws = Workspace(workdir=str(folder), database_path=Path(folder) / "no_db.json")
    call(ws, "project_new", title="Spec 039")
    call(ws, "material_set", name="Rock", criterion="generalized_hoek_brown",
         parameters={"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0, "set_residual_to_peak": True},
         application_mode="custom", sig3max_kpa=7500.0)
    call(ws, "material_add", name="Soil", criterion="mohr_coulomb")
    return ws


def _folder() -> Path:
    import tempfile

    return Path(tempfile.mkdtemp(prefix="ogr-data-039-"))


def test_language_forms_accepted() -> None:
    """RF-2, RF-8: the two-letter code, whatever its case; the answer gives it in lower case."""

    from ogr_data.api import call

    folder = _folder()
    ws = _api(folder)
    for i, (asked, code) in enumerate((("es", "es"), ("ES", "es"), ("Es", "es"), ("en", "en"), ("EN", "en"))):
        out = call(ws, "report_generate", path=f"r{i}", language=asked)
        assert out["language"] == code, (asked, out)
        assert Path(out["saved_to"]).is_file()


def test_language_rejected_without_writing() -> None:
    """RF-3: any other form is refused with the languages there are, and no file is written or replaced."""

    from ogr_data.api import InvalidArgument, call

    folder = _folder()
    ws = _api(folder)
    existing = folder / "kept.html"
    existing.write_bytes(b"<p>the user's file</p>")
    for bad in ("es-ES", "es_MX", "spanish", "español", "fr", "", 5):
        try:
            call(ws, "report_generate", path="new/report", language=bad)
        except InvalidArgument as exc:
            message = str(exc)
            assert "'en'" in message and "'es'" in message, message
        else:
            raise AssertionError(f"{bad!r} accepted")
        assert not (folder / "new").exists(), bad
        try:
            call(ws, "report_generate", path="kept", language=bad, overwrite=True)
        except InvalidArgument:
            pass
        else:
            raise AssertionError(f"{bad!r} accepted")
        assert existing.read_bytes() == b"<p>the user's file</p>", bad


def test_no_language_is_english() -> None:
    """RF-4, RF-8: without a language the report is in English, and the answer says so."""

    from ogr_data.api import call

    folder = _folder()
    ws = _api(folder)
    out = call(ws, "report_generate", path="report")
    assert out["language"] == "en"
    document = Path(out["saved_to"]).read_text(encoding="utf-8")
    assert '<html lang="en">' in document and "Defined Material Models" in document


# ------------------------------------------------------------------ T5


def _cells(document: str) -> list[str]:
    import re

    return re.findall(r"<td>(.*?)</td>", document)


def _numbers(cells) -> list[str]:
    import re

    return [n.replace(",", ".") for c in cells for n in re.findall(r"-?\d+(?:[.,]\d+)?(?:e[-+]?\d+)?", c)]


def _report(ws, path: str, **kwargs) -> tuple[dict, str]:
    from ogr_data.api import call

    out = call(ws, "report_generate", path=path, views=["Rock"], unit="MPa", **kwargs)
    return out, Path(out["saved_to"]).read_text(encoding="utf-8")


def _part(document: str, start: str, end: str) -> str:
    return document[document.index(start):document.index(end)]


def test_api_report_in_spanish() -> None:
    """RF-1, RF-6, RF-8: the API writes the whole report in Spanish, its graph views included."""

    ws = _api(_folder())
    out, document = _report(ws, "report", language="es")
    assert out["language"] == "es" and out["views"] == ["Rock - Gráficas de resistencia"]
    assert '<html lang="es">' in document
    # sections, criteria and parameters
    for text in ("Vistas de gráfica", "Modelos de material definidos", "Resumen del proyecto",
                 "Hoek Brown generalizado", "Tipo de material", "Cohesión de pico", "Ángulo de rozamiento de pico",
                 "Residual igual a pico"):
        assert text in document, text
    for text in ("Graph Views", "Defined Material Models", "Project Summary", "Generalized Hoek Brown",
                 "Peak Cohesion", "Set Residual to Peak", "Strength Graphs"):
        assert text not in document, text
    # the view: its title, its tables (from the copy of the material) and its graphs, in Spanish
    views = _part(document, 'id="views"', 'id="material_models"')
    assert "Rock - Gráficas de resistencia" in views
    assert "<td>Sí</td>" in views and "<td>Yes</td>" not in views
    for title in ("Clasificación de Hoek-Brown", "Criterio de Hoek-Brown", "Parámetros del macizo rocoso"):
        assert f"<h4>{title}</h4>" in views, title
    assert "<figcaption>Tensiones principales</figcaption>" in views
    assert "<figcaption>Tensión tangencial - tensión normal</figcaption>" in views
    # the decimal comma in every cell, as the window writes them
    assert any("," in c for c in _cells(views)) and not any(re.search(r"\d\.\d", c) for c in _cells(document))


def test_api_report_numbers_same_in_both_languages() -> None:
    """Non-functional: no number changes, only the decimal separator."""

    ws = _api(_folder())
    _, english = _report(ws, "en", language="en")
    _, spanish = _report(ws, "es", language="es")
    assert _numbers(_cells(english)) == _numbers(_cells(spanish))
    assert any("," in c for c in _cells(spanish))


def test_api_view_title_and_captions_english() -> None:
    """RF-5, U14: in English the API's view says what the window's says (spec 039 changes it)."""

    ws = _api(_folder())
    out, document = _report(ws, "report")
    assert out["views"] == ["Rock - Strength Graphs"]
    views = _part(document, 'id="views"', 'id="material_models"')
    assert "Rock - Strength Graphs" in views
    assert "<figcaption>Principal Stresses</figcaption>" in views
    assert "<figcaption>Shear - Normal Stresses</figcaption>" in views


# ------------------------------------------------------------------ T6


def _without_date(document: str) -> str:
    """The report without the line that says when it was generated (and its time)."""

    return re.sub(r"<footer>.*?</footer>", "", re.sub(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", "", document), flags=re.S)


def test_no_language_ignores_window_language() -> None:
    """RF-4: without a language the report is in English even with the window in Spanish in the same process."""

    from ogr_data.gui import i18n

    ws = _api(_folder())
    try:
        i18n.set_language("es")
        out, document = _report(ws, "report")
    finally:
        i18n.set_language("en")
    assert out["language"] == "en" and '<html lang="en">' in document
    assert "Defined Material Models" in document and "Modelos de material definidos" not in document
    assert "Rock - Strength Graphs" in document
    assert not any("," in n for n in re.findall(r"\d+[.,]\d+", " ".join(_cells(document)))), "a decimal comma"


def test_explicit_english_equals_default() -> None:
    """RF-4, edge case: "en" gives the same document as no language, but for the date."""

    ws = _api(_folder())
    _, default = _report(ws, "default")
    _, english = _report(ws, "english", language="en")
    assert _without_date(default) == _without_date(english)


# ------------------------------------------------------------------ T7


def _have_mcp() -> bool:
    import os

    try:
        import mcp  # noqa: F401
    except ImportError:
        if os.environ.get("GITHUB_ACTIONS") == "true":
            raise AssertionError("the mcp SDK must be installed in CI (pip install -e .[mcp])")
        return False
    return True


def test_catalog_report_languages() -> None:
    """RF-7: the API's catalog lists the report's languages next to its sections."""

    from ogr_data.api import Workspace, call

    out = call(Workspace(), "catalog", kind="report_sections")
    assert out["languages"] == ["en", "es"] and "views" in out["sections"]


def test_mcp_report_language() -> None:
    """RF-2, RF-3, RF-8 through the protocol: "ES" writes Spanish; "es-ES" is refused with the languages, nothing written."""

    if not _have_mcp():
        return
    import asyncio
    import json

    from mcp import Client

    from ogr_data.api import Workspace
    from ogr_data.mcp_server.server import build_server

    import logging

    folder = _folder()
    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    srv = build_server(Workspace(workdir=str(folder), database_path=folder / "no_db.json"))
    root.handlers[:], root.level = handlers, level

    async def scenario():
        async with Client(srv) as c:
            await c.call_tool("project_new", {"title": "MCP 039"})
            await c.call_tool("material_set", {"name": "Rock", "criterion": "generalized_hoek_brown",
                                               "parameters": {"sigci": 30000, "gsi": 50, "mi": 10, "d": 0}})
            r = await c.call_tool("report_generate", {"path": "es", "views": ["Rock"], "language": "ES"})
            assert not r.is_error, r.content
            out = json.loads(r.content[0].text)
            assert out["language"] == "es" and out["views"] == ["Rock - Gráficas de resistencia"]
            assert "Modelos de material definidos" in Path(out["saved_to"]).read_text(encoding="utf-8")
            r = await c.call_tool("report_generate", {"path": "bad", "language": "es-ES"})
            assert r.is_error and "[E_INVALID_ARGUMENT]" in r.content[0].text, r.content
            assert "'en'" in r.content[0].text and "'es'" in r.content[0].text
            assert not (folder / "bad.html").exists()

    asyncio.run(scenario())


def test_mcp_describes_languages() -> None:
    """RF-7: the tool's description of its argument and the agent's guide name both codes."""

    from ogr_data.mcp_server.guide import GUIDE

    outputs = GUIDE[GUIDE.index("## Outputs"):]
    assert "language" in outputs and "'en'" in outputs and "'es'" in outputs
    if not _have_mcp():
        return
    import asyncio

    from mcp import Client

    from ogr_data.api import Workspace
    from ogr_data.mcp_server.server import build_server

    import logging

    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    srv = build_server(Workspace(database_path=_folder() / "no_db.json"))
    root.handlers[:], root.level = handlers, level

    async def tools():
        async with Client(srv) as c:
            return (await c.list_tools()).tools

    tool = next(t for t in asyncio.run(tools()) if t.name == "report_generate")
    described = tool.input_schema["properties"]["language"]["description"]
    assert "'en'" in described and "'es'" in described and "report_sections" in described


# ------------------------------------------------------------------ T8


def _comparable(document: str) -> str:
    """The report without its pictures and without when it was generated (RF-5)."""

    document = re.sub(r'<img [^>]*src="data:image/png;base64,[^"]*"[^>]*>', "<img>", document)
    return _without_date(document)


def _first_difference(a: str, b: str) -> str:
    i = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return f"at {i}:\nwindow: {a[max(0, i - 200):i + 200]!r}\napi:    {b[max(0, i - 200):i + 200]!r}"


def test_api_report_matches_window() -> None:
    """RF-5, U14: the same project, view and sections give the same report from the window and from the API."""

    import os

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    from ogr_data.api import Workspace, call
    from ogr_data.gui import i18n
    from ogr_data.gui.main_window import MainWindow
    from ogr_data.gui.report_dialog import ReportGeneratorDialog

    app = QApplication.instance() or QApplication([])
    for language in ("en", "es"):
        folder = _folder()
        i18n.set_language(language)
        w = MainWindow()
        w.ask_unsaved = lambda: "discard"
        try:
            w._set_stress_unit("MPa")
            w._add_material("rock")  # Generalized Hoek-Brown
            rock = w._current_material().name
            w._graph_tabs.setCurrentIndex(0)  # the strength tab: the view the API adds
            w.add_view_to_report()
            app.processEvents()
            assert w.save_project_to(str(folder / "project.ogrdata"))
            dialog = ReportGeneratorDialog(w)
            try:
                window = dialog.html()
            finally:
                dialog.deleteLater()
        finally:
            w._set_stress_unit("kPa")
            w.close()
            w.deleteLater()
            app.processEvents()
            i18n.set_language("en")
        ws = Workspace(workdir=str(folder), database_path=folder / "no_db.json")
        call(ws, "project_open", path="project.ogrdata")
        out = call(ws, "report_generate", path="api", views=[rock], unit="MPa", language=language)
        api = Path(out["saved_to"]).read_text(encoding="utf-8")
        assert api.count("<img") == window.count("<img") == 2, language
        a, b = _comparable(window), _comparable(api)
        assert a == b, f"{language}: " + _first_difference(a, b)
        # the comparison does cover the view, its tables and its graphs' captions, in the language
        kind, caption = ("Gráficas de resistencia", "Tensiones principales") if language == "es" else             ("Strength Graphs", "Principal Stresses")
        views = _part(b, 'id="views"', 'id="material_models"')
        assert f"{rock} - {kind}" in views and f"<figcaption>{caption}</figcaption>" in views, language
        assert len(_cells(views)) > 20 and f'<html lang="{language}">' in b
