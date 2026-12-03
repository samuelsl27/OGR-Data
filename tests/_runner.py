"""Test runner: discovers tests/test_*.py, runs them, reports.

No pytest dependency (the suite convention is its own runner; OGR Data is
standalone and keeps the same spirit).

Spec 035: in parallel by default, one process per test file; in series
(one process, today's order) every 100 commits, or when asked. The logic
lives in ``tests/_suite.py``.

    python tests/_runner.py              # serial or parallel, as due
    python tests/_runner.py --serial     # one process, one test after another
    python tests/_runner.py --parallel   # parallel even if a serial run is due
    python tests/_runner.py -j 8         # parallel with 8 processes
"""

from __future__ import annotations

import argparse
import os
import shutil
import signal
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _suite  # noqa: E402  (beside this file)


def _options(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the OGR Data test suite (spec 035).")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--serial", action="store_true", help="one process, one test after another")
    mode.add_argument("--parallel", action="store_true", help="parallel even if a serial run is due")
    mode.add_argument("-j", "--jobs", type=int, metavar="N", help="parallel with N processes")
    parser.add_argument("--tests", type=Path, default=Path(__file__).resolve().parent,
                        help="the folder of the test files (the tests of spec 035 use a fake one)")
    parser.add_argument("--worker", type=Path, help=argparse.SUPPRESS)  # one file, for the parallel run
    options = parser.parse_args(argv)
    if options.jobs is not None and options.jobs < 1:
        parser.error("-j needs at least 1")
    return options


def main(argv: list[str] | None = None) -> int:
    options = _options(argv)
    if options.worker is not None:
        return _suite.worker(options.worker.resolve())
    if sys.platform == "win32":
        # Ctrl+Break stops the run like Ctrl+C (RF-10), instead of killing the runner and leaving
        # its workers behind
        signal.signal(signal.SIGBREAK, signal.default_int_handler)
    out = sys.stdout
    tests = options.tests.resolve()
    files = _suite.suite_files(tests)
    asked = "serial" if options.serial else "parallel" if (options.parallel or options.jobs) else None
    git_ok, commits = _suite.commits_since(tests)
    mode = _suite.decide_mode(asked, git_ok, commits)
    print(mode.reason, file=out, flush=True)
    began = time.perf_counter()
    if mode.serial:
        folder = _suite.isolated_settings()
        try:
            result = _suite.run_serial(files, out)
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        label = "serial"
        if not result.interrupted and not result.failed:  # RF-11: only a whole green serial run counts
            _suite.write_record(tests, result.durations)
    else:
        logical = os.cpu_count() or 1
        free = None if options.jobs else _suite.cpu_free_share()
        workers = _suite.worker_count(logical, free, len(files), options.jobs)
        label = _suite.workers_text(workers, logical, free, options.jobs)
        print(label, file=out, flush=True)
        run = _suite.ParallelRun(files, workers, out, _suite.read_record(tests).get("durations", {}))
        result = run.run()
        if not result.interrupted:
            _suite.save_durations(tests, result.durations)
    return result.summary(out, label, time.perf_counter() - began)


if __name__ == "__main__":
    raise SystemExit(main())
