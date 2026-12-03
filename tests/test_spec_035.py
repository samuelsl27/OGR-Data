# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 035: the suite in parallel, windows cleaned after each test, a serial run every 100 commits.

None of these runs the real suite: the runner is tried on fake test files
written to a temporary folder (and, for the record of the serial run, in a
temporary git repository: local, no network).
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _suite():
    module = sys.modules.get("_suite")
    if module is None:
        spec = importlib.util.spec_from_file_location("_suite", HERE / "_suite.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules["_suite"] = module
        spec.loader.exec_module(module)
    return module


def _tmp() -> Path:
    return Path(tempfile.mkdtemp(prefix="ogr-data-035-"))


def _git(where: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(where), "-c", "user.name=t", "-c", "user.email=t@t", "-c",
                           "commit.gpgsign=false", *args], capture_output=True, text=True, check=True)
    return done.stdout.strip()


def _repo() -> Path:
    where = _tmp()
    _git(where, "init", "-q")
    (where / ".gitignore").write_text("__pycache__/\n")  # as in the real repository
    _git(where, "add", ".")
    _git(where, "commit", "-q", "-m", "first")
    return where


#: fake test files: one green, one with a failure, one that ends badly after its tests, one that dies
FAKE = {
    "test_a_green.py": """
        def test_one():
            assert 1 + 1 == 2

        def test_two():
            print("printed by a test")
        """,
    "test_b_fails.py": """
        def test_good():
            pass

        def test_bad():
            raise ValueError("año malo")
        """,
    "test_c_aborts_at_exit.py": """
        import atexit, os

        def test_fine():
            atexit.register(lambda: os._exit(3))
        """,
    "test_d_dies.py": """
        import os

        def test_1_before():
            pass

        def test_2_dies():
            os._exit(5)

        def test_3_never():
            pass
        """,
}


def _fake(where: Path, names=None) -> Path:
    tests = where / "tests"
    tests.mkdir(parents=True, exist_ok=True)
    for name, text in FAKE.items():
        if names is None or name in names:
            (tests / name).write_text(textwrap.dedent(text), encoding="utf-8")
    return tests


def _run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, str(HERE / "_runner.py"), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, cwd=cwd, timeout=300)


# ------------------------------------------------------------ T1: how many processes


def test_worker_count() -> None:
    """RF-1, RF-2, RF-3: half the logical processors times the free share; at least 1, at most the files."""

    count = _suite().worker_count
    assert count(32, 1.0, 46) == 16
    assert count(32, 0.5, 46) == 8
    assert count(32, 0.0, 46) == 1
    assert count(32, None, 46) == 16  # not measurable: taken as free
    assert count(32, 1.0, 3) == 3
    assert count(1, 1.0, 46) == 1
    assert count(32, 0.1, 46, requested=4) == 4
    assert count(32, 1.0, 2, requested=4) == 2


# ------------------------------------------------------------ T2: the free share of the processor


def test_cpu_free_share() -> None:
    """RF-2: measured here, between 0 and 1; the text says processes, logical processors and the busy part."""

    suite = _suite()
    share = suite.cpu_free_share(0.2)
    if sys.platform in ("win32", "linux"):
        assert share is not None
    if share is not None:
        assert 0.0 <= share <= 1.0
    text = suite.workers_text(8, 32, 0.5, None)
    assert "8 processes" in text and "32 logical" in text and "50 % busy" in text
    assert "unknown" in suite.workers_text(16, 32, None, None)
    assert "asked" in suite.workers_text(4, 32, None, 4)


# ------------------------------------------------------------ T3: serial or parallel


def test_mode_decision() -> None:
    """RF-4, RF-12, RF-13, RF-14."""

    decide = _suite().decide_mode
    m = decide(None, True, None)
    assert m.serial and "no serial run recorded" in m.reason
    m = decide(None, True, 99)
    assert not m.serial and "99 commits" in m.reason
    m = decide(None, True, 100)
    assert m.serial and "100 commits" in m.reason
    m = decide(None, False, None)
    assert not m.serial and "git" in m.reason
    assert decide("serial", True, 3).serial
    assert decide("serial", False, None).serial
    m = decide("parallel", True, 150)
    assert not m.serial and "due" in m.reason
    m = decide("parallel", True, 5)
    assert not m.serial and "due" not in m.reason


# ------------------------------------------------------------ T4: the record of the serial run


def test_serial_record() -> None:
    """RF-11, RF-12: in the clone's git folder; commits counted only along the current history."""

    suite = _suite()
    where = _repo()
    try:
        assert suite.commits_since(where) == (True, None)
        suite.write_record(where, {"test_x.py": 1.5})
        assert suite.commits_since(where) == (True, 0)
        assert suite.read_record(where)["durations"] == {"test_x.py": 1.5}
        assert _git(where, "status", "--porcelain") == ""  # never versioned
        for n in range(3):
            _git(where, "commit", "-q", "--allow-empty", "-m", f"c{n}")
        assert suite.commits_since(where) == (True, 3)
        # the history rewritten under the recorded commit: as if there were none
        suite.write_record(where, {})
        _git(where, "commit", "-q", "--amend", "--allow-empty", "-m", "amended")
        assert suite.commits_since(where) == (True, None)
        # the durations of a parallel run keep the serial commit
        suite.write_record(where, {})
        suite.save_durations(where, {"test_y.py": 2.0})
        assert suite.commits_since(where) == (True, 0)
        assert suite.read_record(where)["durations"]["test_y.py"] == 2.0
        # a broken record: none
        suite.record_path(where).write_text("{not json", encoding="utf-8")
        assert suite.commits_since(where) == (True, None)
        # not a repository: git not usable here
        outside = _tmp()
        assert suite.commits_since(outside) == (False, None)
        shutil.rmtree(outside, ignore_errors=True)
    finally:
        shutil.rmtree(where, ignore_errors=True)


# ------------------------------------------------------------ T5: cleaning


def test_cleanup_closes_windows() -> None:
    """RF-5: the windows a test left open are gone before the next one; the application stays."""

    import shiboken6
    from PySide6.QtWidgets import QApplication, QDialog, QMainWindow

    app = QApplication.instance() or QApplication([])
    window, dialog = QMainWindow(), QDialog()
    window.show()
    dialog.show()
    _suite().cleanup_windows()
    assert not shiboken6.isValid(window) and not shiboken6.isValid(dialog)
    assert QApplication.instance() is app
    assert not QApplication.topLevelWidgets()


def test_cleanup_without_qt() -> None:
    """RF-5: in a process that never loaded Qt, cleaning does not load it."""

    code = ("import importlib.util, sys\n"
            f"spec = importlib.util.spec_from_file_location('_suite', r'{HERE / '_suite.py'}')\n"
            "m = importlib.util.module_from_spec(spec); sys.modules['_suite'] = m; spec.loader.exec_module(m)\n"
            "m.cleanup_windows()\n"
            "print('qt' if any(k.startswith('PySide6') for k in sys.modules) else 'no qt')\n")
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    assert done.stdout.strip() == "no qt", (done.stdout, done.stderr)


# ------------------------------------------------------------ T6: the worker


def test_worker_protocol() -> None:
    """RF-5, RF-6, RNF isolation: the worker's lines in order, the whole trace, «done» at the end."""

    suite = _suite()
    where = _tmp()
    try:
        tests = _fake(where, ["test_b_fails.py"])
        (tests / "test_e_settings.py").write_text(textwrap.dedent("""
            def test_where():
                from ogr_data.gui.settings import app_settings
                print("SETTINGS", app_settings().fileName())
            """), encoding="utf-8")
        done = _run("--worker", str(tests / "test_b_fails.py"))
        lines = [line for line in done.stdout.splitlines() if line.startswith(suite.MARK)]
        words = [line[len(suite.MARK):].split(" ")[0] for line in lines]
        assert words[0] == "start" and words[-1] == "done", words
        assert f"{suite.MARK}FAIL test_b_fails.py::test_bad" in lines
        assert f"{suite.MARK}ok test_b_fails.py::test_good" in lines
        trace = [line for line in lines if line.startswith(f"{suite.MARK}| ")]
        assert trace[0].endswith("Traceback (most recent call last):") and "año malo" in trace[-1]
        assert done.returncode == 1
        # its own settings file, in a temporary folder removed at the end
        done = _run("--worker", str(tests / "test_e_settings.py"))
        path = next(line.split(" ", 1)[1] for line in done.stdout.splitlines() if line.startswith("SETTINGS"))
        assert "ogr-data-settings-" in path and not Path(path).parent.exists(), path
        assert done.returncode == 0
    finally:
        shutil.rmtree(where, ignore_errors=True)


# ------------------------------------------------------------ T7: the parallel run


def _totals(text: str) -> tuple[int, int]:
    line = next(line for line in text.splitlines() if line.startswith("Passed:"))
    parts = line.split()
    return int(parts[1]), int(parts[3])


def test_parallel_run_on_a_fake_suite() -> None:
    """RF-1, RF-6, RF-7, RF-8, RF-9."""

    where = _tmp()
    try:
        tests = _fake(where)
        done = _run("--tests", str(tests), "-j", "3")
        out = done.stdout
        # a, b (1 of 2), c and the first test of d pass; b's failure and d's death fail
        assert _totals(out) == (5, 2), out
        assert done.returncode == 1
        assert "ok   test_a_green.py::test_one" in out and "printed by a test" in out
        assert "FAIL test_b_fails.py::test_bad" in out and "año malo" in out
        assert "warning: test_c_aborts_at_exit.py: the process exited with code 3" in out, out
        assert "FAIL test_d_dies.py::<process>" in out
        assert "last test started: test_d_dies.py::test_2_dies" in out
        assert "test_3_never" not in out
        assert "parallel: 3 processes (asked)" in out
        assert out.rstrip().splitlines()[-1].startswith("parallel: 3 processes") and " min " in out
        # without the failure and the death: green, even with the bad exit of c (a warning)
        for name in ("test_b_fails.py", "test_d_dies.py"):
            (tests / name).unlink()
        done = _run("--tests", str(tests), "-j", "2")
        assert _totals(done.stdout) == (3, 0) and done.returncode == 0, done.stdout
    finally:
        shutil.rmtree(where, ignore_errors=True)


def test_longest_files_start_first() -> None:
    """RF-1: by the last times, longest first; files with no time first of all."""

    order = _suite()._order
    files = [Path(n) for n in ("test_a.py", "test_b.py", "test_c.py", "test_new.py")]
    got = [p.name for p in order(files, {"test_a.py": 1.0, "test_b.py": 70.0, "test_c.py": 9.0})]
    assert got == ["test_new.py", "test_b.py", "test_c.py", "test_a.py"]


# ------------------------------------------------------------ T8: the serial run and the options


def test_serial_run_on_a_fake_suite() -> None:
    """RF-4, RF-6, RF-11: the same totals as in parallel; the record only after a green serial run."""

    suite = _suite()
    where = _repo()
    try:
        tests = _fake(where, ["test_a_green.py", "test_b_fails.py"])
        _git(where, "add", ".")
        _git(where, "commit", "-q", "-m", "fake tests")
        done = _run("--tests", str(tests), "--serial")
        assert _totals(done.stdout) == (3, 1) and done.returncode == 1, done.stdout
        assert done.stdout.splitlines()[0] == "serial (asked)"
        assert "FAIL test_b_fails.py::test_bad" in done.stdout and "año malo" in done.stdout
        assert suite.commits_since(tests) == (True, None)  # failures: not recorded
        parallel = _run("--tests", str(tests), "-j", "2")
        assert _totals(parallel.stdout) == (3, 1)
        (tests / "test_b_fails.py").unlink()
        _git(where, "commit", "-q", "-am", "no failure")
        done = _run("--tests", str(tests), "--serial")
        assert _totals(done.stdout) == (2, 0) and done.returncode == 0, done.stdout
        assert done.stdout.rstrip().splitlines()[-1].startswith("serial;")
        assert suite.commits_since(tests) == (True, 0)
        assert _git(where, "status", "--porcelain") == ""
    finally:
        shutil.rmtree(where, ignore_errors=True)


def test_runner_options() -> None:
    """RF-3, RF-4, RF-12, RF-13, RF-14: the automatic choice, and what is asked wins."""

    where = _repo()
    try:
        tests = _fake(where, ["test_a_green.py"])
        _git(where, "add", ".")
        _git(where, "commit", "-q", "-m", "fake tests")
        # nothing recorded on this machine: serial, and it says why
        done = _run("--tests", str(tests))
        assert done.stdout.splitlines()[0].startswith("serial: no serial run recorded"), done.stdout
        # recorded just now: parallel
        done = _run("--tests", str(tests))
        assert done.stdout.splitlines()[0].startswith("parallel: 0 commits since"), done.stdout
        assert done.stdout.splitlines()[1].startswith("parallel: 1 processes")
        # a number of processes is a parallel run
        done = _run("--tests", str(tests), "--serial", "-j", "2")
        assert done.returncode == 2  # the options exclude each other
        done = _run("--tests", str(tests), "-j", "0")
        assert done.returncode == 2
        # a serial run due, parallel asked: parallel, and it says the serial one is due
        _git(where, "commit", "-q", "--amend", "--allow-empty", "-m", "rewritten")
        done = _run("--tests", str(tests), "--parallel")
        assert "a serial run is due" in done.stdout.splitlines()[0], done.stdout
        # no repository: parallel, and it says why
        outside = _tmp()
        try:
            loose = _fake(outside, ["test_a_green.py"])
            done = _run("--tests", str(loose))
            assert done.stdout.splitlines()[0].startswith("parallel: git is not available"), done.stdout
            assert done.returncode == 0
        finally:
            shutil.rmtree(outside, ignore_errors=True)
    finally:
        shutil.rmtree(where, ignore_errors=True)


# ------------------------------------------------------------ T9: interruption


def test_interrupt_stops_workers() -> None:
    """RF-10: every process stopped, the run not valid, nothing recorded."""

    import io

    suite = _suite()
    where = _repo()
    try:
        tests = where / "tests"
        tests.mkdir()
        for n in range(3):
            (tests / f"test_wait_{n}.py").write_text("import time\n\ndef test_wait():\n    time.sleep(120)\n")
        run = suite.ParallelRun(suite.suite_files(tests), 3, io.StringIO())
        seen = {}
        real_wait = run._wait

        def wait_then_ctrl_c(pending):
            # Ctrl+C once the three processes are running
            if run.alive() == 3:
                seen["alive"] = 3
                raise KeyboardInterrupt
            return real_wait(pending)

        run._wait = wait_then_ctrl_c
        began = time.perf_counter()
        result = run.run()
        assert seen.get("alive") == 3
        assert result.interrupted and run.alive() == 0
        assert time.perf_counter() - began < 60
        assert result.summary(io.StringIO(), "parallel", 1.0) == suite.INTERRUPTED
        assert suite.commits_since(tests) == (True, None)
    finally:
        shutil.rmtree(where, ignore_errors=True)


def test_interrupt_of_the_runner_process() -> None:
    """RF-10 through the runner itself: Ctrl+Break to its process group stops it and its workers."""

    if sys.platform != "win32":
        return
    import signal

    where = _tmp()
    try:
        tests = where / "tests"
        tests.mkdir()
        (tests / "test_wait.py").write_text("import time\n\ndef test_wait():\n    time.sleep(120)\n")
        proc = subprocess.Popen([sys.executable, str(HERE / "_runner.py"), "--tests", str(tests), "-j", "1"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        time.sleep(3)
        proc.send_signal(signal.CTRL_BREAK_EVENT)
        try:
            out, _ = proc.communicate(timeout=60)
        except subprocess.TimeoutExpired:
            proc.kill()
            raise AssertionError("the runner did not stop")
        assert proc.returncode == _suite().INTERRUPTED, (proc.returncode, out)
        assert b"interrupted" in out
    finally:
        shutil.rmtree(where, ignore_errors=True)
