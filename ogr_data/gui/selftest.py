# SPDX-License-Identifier: AGPL-3.0-or-later
"""Self-test of an installed or frozen OGR Data (spec 043, RF-6 and RF-7).

    ogr-data --self-test REPORT.json        (or: python -m ogr_data --self-test ...)

Without a screen, it checks what a frozen executable can lose on the way:

* ``ormas``: the generalized Hoek-Brown calculator against ORMAS V2.0
  (sigci = 30 MPa, GSI = 50, mi = 10, D = 0, sig3max = 7.5 MPa; the
  reference values of tests/test_hoek_brown.py, spec 001);
* ``tables``: every bibliographic table, GSI chart, parameter help and
  materials-database source in ``ogr_data/data``;
* ``icons``: the application icon (spec 036) and the theme icons the style
  sheets point at;
* ``window``: Qt's Spanish catalogue loads, and the main window opens and closes.

It writes a JSON report and returns 0 when every check passes, 1 when one
fails. The settings go to a temporary folder, so the user's are not touched.
"""

from __future__ import annotations

import json
import os
import platform
import re
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Callable

#: ORMAS V2.0, defaults of ormas.html (tests/test_hoek_brown.py): (value, relative tolerance)
ORMAS = {
    "mb": (1.6768, 5e-3), "s": (0.0039, 5e-3), "a": (0.5057, 5e-3),
    "sigt": (-0.0692, 5e-3), "sigc": (1.8068, 5e-3), "sigcm": (5.2300, 5e-3),
    "c": (1.4941, 5e-3), "phi": (30.52, 1e-2),
}


def _close(got: float, want: float, tol: float) -> bool:
    return abs(got - want) <= tol * max(1.0, abs(want))


def _check_ormas() -> str:
    from ..core.hoek_brown import HbInput, compute, hoek_brown_constants

    inp = HbInput()
    mb, s, a = hoek_brown_constants(inp)
    result = compute(inp)
    got = {"mb": mb, "s": s, "a": a, "sigt": result.sigt, "sigc": result.sigc, "sigcm": result.sigcm,
           "c": result.mc.cohesion, "phi": result.mc.friction_deg}
    wrong = [f"{k} = {got[k]:.4f} (ORMAS {want})" for k, (want, tol) in ORMAS.items() if not _close(got[k], want, tol)]
    if wrong:
        raise AssertionError("; ".join(wrong))
    return ", ".join(f"{k} = {v:.4f}" for k, v in got.items())


def _check_tables() -> str:
    from ..core import database, db_sources, gsi_charts, parameter_help, tables, uscs

    loaders: list[tuple[str, Callable[[], object]]] = [
        (name, getattr(tables, name)) for name in (
            "rock_strength_grades", "mi_values", "gsi_chart", "gsi_quantified", "modulus_ratio",
            "disturbance_factor", "basic_friction_angle", "soil_field_strength", "uscs_compacted_properties")
    ]
    loaders += [(f"gsi_chart {c}", lambda c=c: gsi_charts.chart(c)) for c in gsi_charts.CHART_IDS]
    loaders += [
        ("parameter_help", parameter_help.entries),
        ("uscs_properties", uscs.uscs_properties_source),
        ("canmet_records", db_sources.canmet_records),
        ("mndot_records", db_sources.mndot_records),
        ("builtin_records", database.builtin_records),
    ]
    failed = []
    for name, load in loaders:
        try:
            if not load():
                failed.append(f"{name}: empty")
        except Exception as exc:  # noqa: BLE001 - the report says which and why
            failed.append(f"{name}: {type(exc).__name__}: {exc}")
    if failed:
        raise AssertionError("; ".join(failed))
    return f"{len(loaders)} tables"


def _check_icons() -> str:
    from . import themes
    from .app_icon import ICON_DIR, SIZES, icon_file

    files = [icon_file(size) for size in SIZES] + [ICON_DIR / "ogr-data.ico"]
    sheets = "".join(themes._spin_rules(t) + themes._section_rules(t) for t in ("light", "dark"))
    files += sorted({Path(url) for url in re.findall(r"url\(([^)]+)\)", sheets)})
    folder = ICON_DIR.parent
    files += [folder / f"pick_table_{t}{d}.svg" for t in ("light", "dark") for d in ("", "_disabled")]
    missing = [str(f) for f in files if not Path(f).is_file()]
    if missing:
        raise AssertionError("missing: " + ", ".join(missing))
    return f"{len(files)} files"


def _check_window() -> str:
    from PySide6.QtCore import QLibraryInfo, QTranslator
    from PySide6.QtWidgets import QApplication

    from .main_window import MainWindow

    # spec 024: Qt's own texts in Spanish come from qtbase_es.qm, a file a freeze can leave out
    folder = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if not QTranslator().load("qtbase_es", folder):
        raise AssertionError(f"Qt's Spanish catalogue qtbase_es is not in {folder}")
    window = MainWindow()
    try:
        window.show()
        QApplication.processEvents()
        title = window.windowTitle()
    finally:
        window.close()
        window.deleteLater()
        QApplication.processEvents()
    return title


CHECKS: tuple[tuple[str, Callable[[], str]], ...] = (
    ("ormas", _check_ormas), ("tables", _check_tables), ("icons", _check_icons), ("window", _check_window),
)


def run_self_test(report_path: str | os.PathLike, isolate_settings: bool = True) -> int:
    """Run every check, write the JSON report to ``report_path`` and return 0 (all pass) or 1."""

    from PySide6.QtWidgets import QApplication

    from .. import __version__
    from .settings import isolate_for_tests

    if isolate_settings:
        isolate_for_tests(tempfile.mkdtemp(prefix="ogr-data-self-test-"))
    _app = QApplication.instance() or QApplication([sys.argv[0]])  # noqa: F841 - kept alive while checking
    checks = []
    for name, check in CHECKS:
        try:
            checks.append({"name": name, "ok": True, "detail": check()})
        except Exception as exc:  # noqa: BLE001 - one failed check must not hide the others
            checks.append({"name": name, "ok": False, "detail": f"{type(exc).__name__}: {exc}",
                           "traceback": traceback.format_exc()})
    report = {
        "ok": all(c["ok"] for c in checks),
        "version": __version__,
        "frozen": bool(getattr(sys, "frozen", False)),
        "executable": sys.executable,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "checks": checks,
    }
    Path(report_path).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if report["ok"] else 1


def self_test_main(report_path: str) -> int:
    """Entry point of ``--self-test``: no screen, isolated settings, one line on stdout when there is one."""

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    code = run_self_test(report_path)
    if sys.stdout is not None:  # a windowed executable has no console
        print(f"OGR Data self-test: {'passed' if code == 0 else 'FAILED'} ({report_path})")
    return code
