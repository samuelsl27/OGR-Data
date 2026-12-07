# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 043: the self-test the executables run before they are published (RF-6, RF-7).

The reference values are ORMAS V2.0's (as tests/test_hoek_brown.py), not
what the program prints today (rule 1).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parents[1]


def _app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def _report(folder: str) -> Path:
    return Path(folder) / "self-test.json"


def test_self_test_passes_from_source() -> None:
    """RF-6: ORMAS case, every table, icons and the window, exit code 0 and a report."""

    import ogr_data
    from ogr_data.gui import selftest

    _app()
    with tempfile.TemporaryDirectory() as folder:
        # the runner already isolates the settings; isolating again would leak into later tests
        assert selftest.run_self_test(_report(folder), isolate_settings=False) == 0
        report = json.loads(_report(folder).read_text(encoding="utf-8"))
    assert report["ok"] is True and report["version"] == ogr_data.__version__ and report["frozen"] is False
    checks = {c["name"]: c for c in report["checks"]}
    assert set(checks) == {"ormas", "tables", "icons", "window"}, checks
    assert all(c["ok"] for c in checks.values()), checks
    assert "sigcm" in checks["ormas"]["detail"]


def test_self_test_fails_when_a_table_is_missing() -> None:
    """RF-6: a data file left out of the executable gives exit code 1 and says which."""

    from ogr_data.core import tables
    from ogr_data.gui import selftest

    _app()
    original = tables._load

    def broken(name: str):
        if name == "mi_values.json":
            raise FileNotFoundError(name)
        return original(name)

    tables._load = broken
    try:
        with tempfile.TemporaryDirectory() as folder:
            assert selftest.run_self_test(_report(folder), isolate_settings=False) == 1
            report = json.loads(_report(folder).read_text(encoding="utf-8"))
    finally:
        tables._load = original
    checks = {c["name"]: c for c in report["checks"]}
    assert report["ok"] is False and checks["tables"]["ok"] is False
    assert "mi_values" in checks["tables"]["detail"], checks["tables"]
    assert checks["ormas"]["ok"] and checks["icons"]["ok"]


def test_command_line_self_test() -> None:
    """RF-6: `python -m ogr_data --self-test REPORT` from the sources; without REPORT, exit code 2."""

    env = {**os.environ, "QT_QPA_PLATFORM": "offscreen"}
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run([sys.executable, "-m", "ogr_data", "--self-test", str(_report(folder))],
                              cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stdout + done.stderr
        assert json.loads(_report(folder).read_text(encoding="utf-8"))["ok"] is True
    done = subprocess.run([sys.executable, "-m", "ogr_data", "--self-test"],
                          cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert done.returncode == 2 and "--self-test" in done.stderr, done.stderr


# ------------------------------------------------------------------ T2: the freeze


def _build_module():
    """packaging/build.py, which is a script and not part of the package."""

    import importlib.util

    spec = importlib.util.spec_from_file_location("ogr_data_build", ROOT / "packaging" / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_every_data_file_goes_into_the_package_and_the_executable() -> None:
    """RF-5: every versioned file of ogr_data that is not code is in package-data, and the freeze takes them all."""

    build = _build_module()
    tracked = subprocess.run(["git", "ls-files", "ogr_data"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    data = {line for line in tracked.splitlines() if not line.endswith(".py")}
    frozen = {path.relative_to(ROOT).as_posix() for path, _ in build.package_data_files()}
    assert data, "no data files found"
    assert not data - frozen, f"left out of package-data and of the executable: {sorted(data - frozen)}"
    for path, folder in build.package_data_files():  # each file lands in its own folder of the package
        assert Path(folder) == path.parent.relative_to(ROOT), (path, folder)


def test_archive_names_per_system() -> None:
    """RF-4: one archive per system, with the version in its name."""

    build = _build_module()
    assert build.archive_name("0.1.0", "win32") == "OGR-Data-0.1.0-windows-x64.zip"
    assert build.archive_name("0.1.0", "darwin") == "OGR-Data-0.1.0-macos-arm64.dmg"
    assert build.archive_name("0.1.0", "linux") == "OGR-Data-0.1.0-linux-x86_64.tar.gz"


# ------------------------------------------------------------------ T4: the release workflow


def test_tag_must_be_the_package_version() -> None:
    """RF-2: the release is made only from the tag v + the version every file declares."""

    import ogr_data

    build = _build_module()
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert build.version() == ogr_data.__version__ and f'version: "{ogr_data.__version__}"' in citation
    assert build.check_tag(f"v{ogr_data.__version__}") is None
    assert "not v" in build.check_tag("v9.9.9") and build.check_tag(ogr_data.__version__) is not None
    done = subprocess.run([sys.executable, str(ROOT / "packaging" / "build.py"), "--check-tag", "v9.9.9"],
                          cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert done.returncode == 1 and "v9.9.9" in done.stdout, done.stdout + done.stderr


def test_release_workflow_gates() -> None:
    """RF-1, RF-3, RF-7: tag trigger; the release needs the freeze (self-test inside), which needs the suite on the three systems."""

    text = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert 'tags: ["v*"]' in text and "workflow_dispatch" in text
    for system in ("windows-latest", "macos-15", "ubuntu-latest"):
        assert text.count(system) >= 2, system  # in the tests and in the freeze
    assert "--check-tag" in text and "python packaging/build.py" in text and "tests/_runner.py" in text
    jobs = text.split("\njobs:\n", 1)[1]
    assert "needs: check" in jobs.split("\n  freeze:")[0]  # test after the tag check
    assert "needs: test" in jobs.split("\n  freeze:")[1].split("\n  release:")[0]
    release = jobs.split("\n  release:")[1]
    assert "needs: freeze" in release and "github.ref_type == 'tag'" in release
    assert "docs/changelog/CHANGELOG_" in release


# ------------------------------------------------------------------ T4b: skipped tests (RF-10, RF-11)


SKIPPING = '''
import unittest

def test_runs():
    assert True

def test_needs_something():
    raise unittest.SkipTest("needs a thing this machine has not")
'''


def _runner(*args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, str(ROOT / "tests" / "_runner.py"), *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", env=env, timeout=300)


def test_skipped_tests_are_listed_not_passed() -> None:
    """RF-10: a skipped test is neither passed nor failed; it is counted and listed with its reason."""

    with tempfile.TemporaryDirectory() as folder:
        tests = Path(folder) / "tests"
        tests.mkdir()
        (tests / "test_skipping.py").write_text(SKIPPING, encoding="utf-8")
        for mode in (["--serial"], ["-j", "2"]):
            done = _runner("--tests", str(tests), *mode)
            out = done.stdout
            assert done.returncode == 0, out
            assert "Passed: 1  Failed: 0  Skipped: 1" in out, out
            assert "skip test_skipping.py::test_needs_something" in out, out
            assert "skipped: test_skipping.py::test_needs_something: needs a thing this machine has not" in out, out


def test_needs_helpers() -> None:
    """RF-10, RF-11: the helpers skip only when the thing is missing, or the time on a CI machine."""

    import unittest

    from tests import _needs

    def skips(call) -> str | None:
        try:
            call()
        except unittest.SkipTest as exc:
            return str(exc)
        return None

    assert skips(lambda: _needs.reference_file(Path(__file__))) is None
    assert "Referencias" in skips(lambda: _needs.reference_file(ROOT / "no-such-example.roc"))
    old = os.environ.pop("CI", None)
    try:
        _needs.timing(0.1, 0.4, "redraw")  # within the limit: nothing
        try:
            _needs.timing(0.5, 0.4, "redraw")
        except AssertionError as exc:
            assert "0.5" in str(exc) and "redraw" in str(exc)
        else:
            raise AssertionError("a slow redraw must fail off CI")
        os.environ["CI"] = "true"
        reason = skips(lambda: _needs.timing(0.5, 0.4, "redraw"))
        assert reason and "CI" in reason and "0.500" in reason, reason
        # a known anomaly of the CI machines (v0.1.1): skipped there only when it shows, checked here
        assert skips(lambda: _needs.ci_anomaly(True, "graphs 221 px wide")) is None
        reason = skips(lambda: _needs.ci_anomaly(False, "graphs 221 px wide"))
        assert reason and "CI" in reason and "221 px" in reason, reason
        os.environ.pop("CI")
        try:
            _needs.ci_anomaly(False, "graphs 221 px wide")
        except AssertionError as exc:
            assert "221 px" in str(exc)
        else:
            raise AssertionError("off CI the check must fail")
    finally:
        os.environ.pop("CI", None)
        if old is not None:
            os.environ["CI"] = old
