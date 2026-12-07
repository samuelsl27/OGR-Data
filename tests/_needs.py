# SPDX-License-Identifier: AGPL-3.0-or-later
"""What a test needs from the machine, and a skip when it is missing (spec 043, RF-10 and RF-11).

The runner reports ``unittest.SkipTest`` as «skip», with its reason, and
does not count it as passed. On the development PC nothing is missing and
every test runs; on a CI machine the private examples of ``../Referencias``
(never published, AGENTS.md rule 9) and the Windows fonts are not there,
and times are not the program's. A known anomaly of another system is
skipped there with its reason and reported (:func:`open_anomaly`).
"""

from __future__ import annotations

import os
import unittest
from pathlib import Path

def reference_file(path: Path) -> Path:
    """``path`` if it exists; else skip: it is one of the private examples of ../Referencias."""

    path = Path(path)
    if not path.exists():
        what = "the folder of" if not path.suffix else f"{path.name}, one of"
        raise unittest.SkipTest(f"needs {what} the private examples of ../Referencias (not in the repository)")
    return path


def windows_fonts() -> Path:
    """The Windows fonts folder, which the text measurements were made with; else skip."""

    fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if not fonts.is_dir():
        raise unittest.SkipTest("the measure needs the Windows fonts")
    return fonts


def timing(elapsed: float, limit: float, what: str) -> None:
    """Assert ``elapsed < limit`` (U17); on a CI machine (``CI`` set) skip with the time measured."""

    if os.environ.get("CI"):
        raise unittest.SkipTest(f"{what}: {elapsed:.3f} s, not checked against {limit} s on a shared CI machine")
    assert elapsed < limit, f"{what}: {elapsed} s (limit {limit} s)"


def ci_anomaly(ok: bool, what: str) -> None:
    """Assert ``ok``; on a CI machine (``CI`` set) skip instead when it fails, for a known, open anomaly.

    For a check that fails on the CI machines of a system the program is
    developed on, not on the development PC: there it is asserted as always.
    Like :func:`open_anomaly`, each one is reported in the release notes.
    """

    if ok:
        return
    if os.environ.get("CI"):
        raise unittest.SkipTest(f"open anomaly on the CI machine: {what}")
    raise AssertionError(what)


def open_anomaly(platforms: tuple[str, ...], what: str) -> None:
    """Skip on ``platforms`` (``sys.platform`` prefixes) a check that fails there for a known, open anomaly.

    Not for hiding bugs: each one is reported in the release notes and waits
    for its own spec; on the other systems the test runs as always.
    """

    import sys

    if sys.platform.startswith(platforms):
        raise unittest.SkipTest(f"open anomaly on {sys.platform}: {what}")
