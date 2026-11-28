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
