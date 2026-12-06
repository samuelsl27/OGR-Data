# SPDX-License-Identifier: AGPL-3.0-or-later
"""The logic of the test runner (spec 035): serial or parallel, cleaning, report.

``tests/_runner.py`` is the entry point and reads the options; everything
else is here so that ``tests/test_spec_035.py`` can test it without running
the real suite. Standard library only (no new dependency, spec 035 RNF);
Qt is touched only by :func:`cleanup_windows`, and only when the process
has already loaded it.

Measured on the development PC (spec 035): a test grew slower the more
widgets earlier tests had left alive (0.18 s with 20, 10.3 s with 4 868),
which took the serial suite from 2–3 to about 50 minutes.
"""

from __future__ import annotations

import datetime as _dt
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import unittest
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, TextIO

#: a serial run is due after this many commits since the last green one (spec 035, RF-12)
SERIAL_EVERY = 100
#: the record of the last green serial run, inside the clone's git folder (RF-11)
RECORD_NAME = "ogr-data-serial-run.json"
#: exit code of an interrupted run (RF-10): neither 0 (green) nor 1 (failures)
INTERRUPTED = 130
#: marks the worker's own lines among whatever the tests print (RF-6, RF-8, RF-9)
MARK = "@@ogr-suite "

RUNNER = Path(__file__).with_name("_runner.py")
REPO = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------ how many processes (RF-1, RF-2, RF-3)


def worker_count(logical: int, free_share: float | None, files: int, requested: int | None = None) -> int:
    """Processes at a time: half the logical processors, times the free share of the CPU (RF-1, RF-2).

    Half the logical processors is one per physical core on a machine with two per core, which is
    what the operating system fills first. ``requested`` wins (RF-3). At least one, and never more
    than there are files."""

    if requested is not None:
        n = requested
    else:
        n = round(max(1, logical // 2) * (1.0 if free_share is None else free_share))
    return max(1, min(n, max(1, files)))


def _cpu_times() -> tuple[float, float] | None:
    """(idle, total) processor time since boot, or None where it cannot be read."""

    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        idle, kernel, user = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
        if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            return None

        def value(t) -> float:
            return float((t.dwHighDateTime << 32) | t.dwLowDateTime)

        # the kernel time includes the idle time
        return value(idle), value(kernel) + value(user)
    try:
        fields = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
    except (OSError, IndexError):
        return None
    numbers = [float(x) for x in fields]
    return numbers[3] + (numbers[4] if len(numbers) > 4 else 0.0), sum(numbers)


def cpu_free_share(interval: float = 0.5) -> float | None:
    """The share of the processor that is free, measured over ``interval`` seconds (RF-2).

    Through the operating system's own idle time (no new dependency): on Windows the performance
    counters were no option, their names are translated and ``Get-Counter`` did not find them on
    the development PC. None where it cannot be measured."""

    first = _cpu_times()
    if first is None:
        return None
    time.sleep(interval)
    second = _cpu_times()
    if second is None:
        return None
    total = second[1] - first[1]
    if total <= 0:
        return None
    return min(1.0, max(0.0, (second[0] - first[0]) / total))


def workers_text(n: int, logical: int, free_share: float | None, requested: int | None) -> str:
    if requested is not None:
        return f"parallel: {n} processes (asked)"
    if free_share is None:
        busy = "CPU load unknown, taken as free"
    else:
        busy = f"CPU {round(100 * (1 - free_share))} % busy"
    return f"parallel: {n} processes (half of {logical} logical processors; {busy})"


# ------------------------------------------------------------ serial or parallel (RF-4, RF-12..14)


@dataclass(frozen=True)
class Mode:
    serial: bool
    reason: str


def decide_mode(asked: str | None, git_ok: bool, commits: int | None, every: int = SERIAL_EVERY) -> Mode:
    """``asked`` is "serial", "parallel" or None; ``commits`` since the last green serial run on this
    machine, None when there is none (or it is not in the current history)."""

    due = git_ok and (commits is None or commits >= every)
    since = "no serial run recorded on this machine" if commits is None else (
        f"{commits} commits since the last serial run")
    if asked == "serial":
        return Mode(True, "serial (asked)")
    if asked == "parallel":
        if due:
            return Mode(False, f"parallel (asked); a serial run is due: {since} (one every {every})")
        return Mode(False, "parallel (asked)")
    if not git_ok:
        return Mode(False, "parallel: git is not available here, so the serial run every "
                           f"{every} commits cannot be checked")
    if due:
        return Mode(True, f"serial: {since} (one every {every})")
    return Mode(False, f"parallel: {since} (serial every {every})")


# ------------------------------------------------------------ the record of the serial run (RF-11, RF-12)


def _git(where: Path, *args: str) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(["git", "-C", str(where), *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    except OSError:  # no git
        return None


def record_path(where: Path) -> Path | None:
    """Where the record lives: inside the git folder of the clone, so it is never versioned."""

    done = _git(where, "rev-parse", "--git-path", RECORD_NAME)
    if done is None or done.returncode != 0 or not done.stdout.strip():
        return None
    path = Path(done.stdout.strip())
    return path if path.is_absolute() else (where / path).resolve()


def read_record(where: Path) -> dict:
    path = record_path(where)
    if path is None or not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _write(where: Path, data: dict) -> None:
    path = record_path(where)
    if path is not None:
        path.write_text(json.dumps(data, indent=1, sort_keys=True), encoding="utf-8")


def write_record(where: Path, durations: dict[str, float]) -> None:
    """After a whole serial run without failures (RF-11)."""

    head = _git(where, "rev-parse", "HEAD")
    if head is None or head.returncode != 0:
        return
    data = read_record(where)
    data.update(commit=head.stdout.strip(), date=_dt.date.today().isoformat())
    data["durations"] = {**data.get("durations", {}), **durations}
    _write(where, data)


def save_durations(where: Path, durations: dict[str, float]) -> None:
    """The times of a parallel run, for the order of the next one; the serial commit is kept."""

    data = read_record(where)
    data["durations"] = {**data.get("durations", {}), **durations}
    _write(where, data)


def commits_since(where: Path) -> tuple[bool, int | None]:
    """(git usable, commits since the recorded serial run or None)."""

    head = _git(where, "rev-parse", "HEAD")
    if head is None or head.returncode != 0:
        return False, None
    commit = read_record(where).get("commit")
    if not isinstance(commit, str) or not commit:
        return True, None
    # a rewritten history (amend, rebase) may have dropped it: then there is none
    ancestor = _git(where, "merge-base", "--is-ancestor", commit, "HEAD")
    if ancestor is None or ancestor.returncode != 0:
        return True, None
    count = _git(where, "rev-list", "--count", f"{commit}..HEAD")
    if count is None or count.returncode != 0:
        return True, None
    return True, int(count.stdout.strip())


# ------------------------------------------------------------ cleaning after each test (RF-5)


def cleanup_windows() -> None:
    """Destroy the windows a test left open, before the next one (RF-5).

    They are hidden and deleted, never closed: closing the main window may ask about unsaved
    changes, and a modal dialog would block a run with no screen. A process that has not loaded
    Qt does not load it here."""

    if "PySide6.QtWidgets" not in sys.modules:
        return
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    if app is None:
        return
    for widget in QApplication.topLevelWidgets():
        widget.hide()
        widget.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    app.processEvents()


# ------------------------------------------------------------ running the tests of a file


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_file(path: Path, report: Callable[[str, str, str], None], start: Callable[[str], None] = lambda _: None) -> None:
    """Run the tests of one file in this process, in the order of today's runner, cleaning after
    each. ``report(status, label, trace)`` gets "ok", "FAIL" or "skip" (spec 043 RF-10: the test
    raised ``unittest.SkipTest``; the trace is its reason); a file that cannot be loaded is one
    failure."""

    try:
        module = _load(path)
    except Exception:
        report("FAIL", f"{path.name}::<load>", traceback.format_exc())
        return
    for name in sorted(dir(module)):
        if not name.startswith("test_"):
            continue
        fn = getattr(module, name)
        if not callable(fn):
            continue
        label = f"{path.name}::{name}"
        start(label)
        try:
            fn()
        except unittest.SkipTest as exc:  # spec 043 RF-10: neither passed nor failed
            report("skip", label, str(exc))
        except Exception:
            report("FAIL", label, traceback.format_exc())
        else:
            report("ok", label, "")
        finally:
            cleanup_windows()


def isolated_settings() -> str:
    """Every process writes the program's settings to its own temporary INI file (rule 5)."""

    sys.path.insert(0, str(REPO))
    from ogr_data.gui.settings import isolate_for_tests

    folder = tempfile.mkdtemp(prefix="ogr-data-settings-")
    isolate_for_tests(folder)
    return folder


def worker(path: Path) -> int:
    """Run one file and say how it goes on stdout, line by line, for the parallel runner (RF-6)."""

    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    folder = isolated_settings()
    failed = 0

    def start(label: str) -> None:
        print(f"{MARK}start {label}", flush=True)

    def report(status: str, label: str, trace: str) -> None:
        nonlocal failed
        failed += status == "FAIL"
        lines = [f"{MARK}{status} {label}"] + [f"{MARK}| {line}" for line in trace.splitlines()]
        print("\n".join(lines), flush=True)

    try:
        run_file(path, report, start)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    print(f"{MARK}done", flush=True)
    return 1 if failed else 0


# ------------------------------------------------------------ the report


@dataclass
class Result:
    passed: int = 0
    failed: int = 0
    failures: list[str] = field(default_factory=list)  # label + trace, as today's runner prints them
    skipped: list[str] = field(default_factory=list)  # spec 043 RF-10: "label: reason"
    warnings: list[str] = field(default_factory=list)
    durations: dict[str, float] = field(default_factory=dict)
    interrupted: bool = False

    def add(self, status: str, label: str, trace: str, out: TextIO) -> None:
        if status == "ok":
            self.passed += 1
            print(f"ok   {label}", file=out)
        elif status == "skip":
            self.skipped.append(f"{label}: {trace.strip()}")
            print(f"skip {label}", file=out)
        else:
            self.failed += 1
            self.failures.append(f"{label}\n{trace}")
            print(f"FAIL {label}", file=out)

    def summary(self, out: TextIO, mode: str, seconds: float) -> int:
        skipped = f"  Skipped: {len(self.skipped)}" if self.skipped else ""
        if self.interrupted:
            print(f"\ninterrupted: Passed: {self.passed}  Failed: {self.failed}{skipped} so far; not a valid run",
                  file=out)
        else:
            print(f"\nPassed: {self.passed}  Failed: {self.failed}{skipped}", file=out)
        if self.failures:
            print("\n".join(self.failures), file=out)
        for skip in self.skipped:
            print(f"skipped: {skip}", file=out)
        for warning in self.warnings:
            print(f"warning: {warning}", file=out)
        minutes, rest = divmod(round(seconds), 60)
        print(f"{mode}; {minutes} min {rest:02d} s", file=out)
        out.flush()
        if self.interrupted:
            return INTERRUPTED
        return 1 if self.failed else 0


def suite_files(tests: Path) -> list[Path]:
    return sorted(tests.glob("test_*.py"))


# ------------------------------------------------------------ serial (RF-4)


def run_serial(files: list[Path], out: TextIO) -> Result:
    """All the tests in this process, one after another, in today's order (RF-4)."""

    result = Result()
    try:
        for path in files:
            began = time.perf_counter()
            run_file(path, lambda status, label, trace: (result.add(status, label, trace, out), out.flush()))
            result.durations[path.name] = round(time.perf_counter() - began, 1)
    except KeyboardInterrupt:  # RF-10
        result.interrupted = True
    return result


# ------------------------------------------------------------ parallel (RF-1, RF-6..RF-10)


def _order(files: list[Path], durations: dict[str, float]) -> list[Path]:
    """Longest first by the last times; files without one go first (they may be long)."""

    return sorted(files, key=lambda p: (p.name in durations, -durations.get(p.name, 0.0), p.name))


def _hex(code: int) -> str:
    return f"{code} (0x{code & 0xFFFFFFFF:08X})" if code < 0 or code > 255 else str(code)


class ParallelRun:
    """One process per test file, ``workers`` at a time (RF-1); each file printed when it ends."""

    def __init__(self, files: list[Path], workers: int, out: TextIO, durations: dict[str, float] | None = None) -> None:
        self.files = _order(files, durations or {})
        self.workers = workers
        self.out = out
        self.result = Result()
        self._procs: set[subprocess.Popen] = set()
        self._lock = threading.Lock()
        self._stopping = threading.Event()

    def _command(self, path: Path) -> list[str]:
        return [sys.executable, str(RUNNER), "--worker", str(path)]

    def _one(self, path: Path):
        if self._stopping.is_set():
            return path, None, b"", b"", 0.0
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
        began = time.perf_counter()
        proc = subprocess.Popen(self._command(path), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        with self._lock:
            self._procs.add(proc)
        try:
            out, err = proc.communicate()
        finally:
            with self._lock:
                self._procs.discard(proc)
        return path, proc.returncode, out, err, time.perf_counter() - began

    def _take(self, path: Path, code: int | None, out: bytes, err: bytes, seconds: float) -> None:
        if code is None or self._stopping.is_set():
            return
        self.result.durations[path.name] = round(seconds, 1)
        status = label = None
        trace: list[str] = []
        last_start = None
        done = False

        def flush() -> None:
            if status is not None:
                self.result.add(status, label, "\n".join(trace) + "\n" if trace else "", self.out)

        for line in out.decode("utf-8", errors="replace").splitlines():
            if not line.startswith(MARK):
                print(line, file=self.out)  # what the tests print, as today
                continue
            word, _, rest = line[len(MARK):].partition(" ")
            if word == "|":
                trace.append(rest)
                continue
            flush()
            status = label = None
            trace = []
            if word == "start":
                last_start = rest
            elif word in ("ok", "FAIL", "skip"):
                status, label = word, rest
            elif word == "done":
                done = True
        flush()
        if code in (0, 1):
            pass
        elif done:  # RF-8: it ended badly after finishing its tests
            self.result.warnings.append(f"{path.name}: the process exited with code {_hex(code)} after "
                                        "finishing its tests; their results count")
        else:  # RF-9: it died before finishing
            tail = "\n".join(err.decode("utf-8", errors="replace").splitlines()[-40:])
            started = last_start or "none (while loading the file)"
            self.result.add("FAIL", f"{path.name}::<process>",
                            f"the process ended with code {_hex(code)} before finishing its tests; "
                            f"last test started: {started}\n{tail}\n", self.out)
        self.out.flush()

    def _wait(self, pending):
        return wait(pending, timeout=0.2, return_when=FIRST_COMPLETED)

    def stop(self) -> None:
        """Stop every process (RF-10)."""

        self._stopping.set()
        with self._lock:
            procs = list(self._procs)
        for proc in procs:
            try:
                proc.kill()
            except OSError:
                pass

    def alive(self) -> int:
        with self._lock:
            return sum(proc.poll() is None for proc in self._procs)

    def run(self) -> Result:
        pool = ThreadPoolExecutor(self.workers)
        try:
            pending = {pool.submit(self._one, path) for path in self.files}
            while pending:
                if self._stopping.is_set():
                    raise KeyboardInterrupt
                finished, pending = self._wait(pending)
                for future in finished:
                    self._take(*future.result())
        except KeyboardInterrupt:  # RF-10
            self.stop()
            self.result.interrupted = True
        finally:
            pool.shutdown(wait=True, cancel_futures=True)
        return self.result
