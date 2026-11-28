# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 028: Generalized Hoek-Brown defined by mb, s and a.

References (rule 1):
- Hoek, Carranza-Torres & Corkum (2002), Hoek-Brown failure criterion -
  2002 edition, eqs. 2-7 and 17; example of its section 7 (sigci = 50 MPa,
  mi = 10, GSI = 45, D = 0).
"""

from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np

from ogr_data.core import hoek_brown
from ogr_data.core.models import defaults

# Hoek et al. (2002), section 7 (registry units: kPa)
EXAMPLE = {"sigci": 50000.0, "gsi": 45.0, "mi": 10.0, "d": 0.0}


def _ghb(**changes) -> dict:
    params = defaults("generalized_hoek_brown")
    params.update(EXAMPLE)
    params.update(changes)
    return params


def _published(gsi: float, mi: float, d: float) -> tuple[float, float, float]:
    """Eqs. 3, 4 and 5 of Hoek et al. (2002), written out here."""

    mb = mi * math.exp((gsi - 100.0) / (28.0 - 14.0 * d))
    s = math.exp((gsi - 100.0) / (9.0 - 3.0 * d))
    a = 0.5 + (math.exp(-gsi / 15.0) - math.exp(-20.0 / 3.0)) / 6.0
    return mb, s, a


@contextmanager
def _constants_patched(mb: float, s: float, a: float):
    """Every path must take mb, s and a from the single source; patch it and see."""

    original = hoek_brown.ghb_constants
    hoek_brown.ghb_constants = lambda params, residual=False: hoek_brown.HbConstants(mb, s, a)
    try:
        yield
    finally:
        hoek_brown.ghb_constants = original


# ------------------------------------------------------------------ T2


def test_single_source_gives_the_published_constants() -> None:
    """RF-5, RF-7: GSI mode, peak and residual, against eqs. 3-5."""

    got = hoek_brown.ghb_constants(_ghb())
    for value, expected in zip((got.mb, got.s, got.a), _published(45.0, 10.0, 0.0)):
        assert math.isclose(value, expected, rel_tol=1e-12), (value, expected)
    # residual equal to peak unless "Set Residual to Peak" is off
    params = _ghb(gsi_residual=30.0, mi_residual=8.0, d_residual=0.5)
    assert hoek_brown.ghb_constants(params, residual=True) == hoek_brown.ghb_constants(params)
    params["set_residual_to_peak"] = False
    got = hoek_brown.ghb_constants(params, residual=True)
    for value, expected in zip((got.mb, got.s, got.a), _published(30.0, 8.0, 0.5)):
        assert math.isclose(value, expected, rel_tol=1e-12)


def test_every_path_uses_the_single_source() -> None:
    """RF-9: results, clipboard values, envelope, report and simulation read the same mb, s, a."""

    from ogr_data.core import criteria_envelopes as ce
    from ogr_data.core import material_results as mr
    from ogr_data.core import report
    from ogr_data.core import simulation as sm
    from ogr_data.core.project import Material

    mb, s, a = 2.5, 0.01, 0.55
    params = _ghb()
    sigci = 50.0
    with _constants_patched(mb, s, a):
        assert mr.hb_terms("generalized_hoek_brown", params, 7.5) == (sigci, mb, s, a)
        computed = mr.ghb_computed("generalized_hoek_brown", params, 7.5)
        assert (computed["mb"], computed["s"], computed["a"]) == (mb, s, a)
        assert math.isclose(computed["sigt_mpa"], -s * sigci / mb)
        result = mr.ghb_result(params, 7.5)
        assert (result.mb, result.s, result.a) == (mb, s, a)
        sig3, sig1 = ce.principal_curve("generalized_hoek_brown", params, 7.5)
        assert np.allclose(sig1, sig3 + sigci * (mb * sig3 / sigci + s) ** a)
        rows = dict(report.computed_rows(Material(name="x", criterion="generalized_hoek_brown", parameters=params), "MPa"))
        assert float(rows["mb"]) == mb and float(rows["a"]) == a
        peak, residual = sm.strengths("generalized_hoek_brown", params)
        assert (peak.mb, peak.s, peak.a) == (mb, s, a) == (residual.mb, residual.s, residual.a)


# ------------------------------------------------------------------ T3


def test_limits_upper_a_is_the_gsi_zero_value() -> None:
    """RF-8: a(GSI = 0) of eq. 5 of Hoek et al. (2002), written out here."""

    assert hoek_brown.A_MAX == 0.5 + (1.0 - math.exp(-20.0 / 3.0)) / 6.0
    assert math.isclose(hoek_brown.A_MAX, _published(0.0, 10.0, 0.0)[2], rel_tol=0, abs_tol=1e-15)


def test_limits_inside_have_no_problem() -> None:
    """RF-8: the edges themselves are accepted (s = 0 and 1, a = 0.5 and a(GSI=0))."""

    for mb, s, a in ((1.0, 0.0, 0.5), (1e-6, 1.0, hoek_brown.A_MAX), (25.0, 0.5, 0.55)):
        assert hoek_brown.constants_problems(mb, s, a) == {}, (mb, s, a)


def test_limits_outside_give_one_reason_per_value() -> None:
    """RF-8: each value out of range has its own message; the others none."""

    cases = {
        "mb": [(0.0, 0.1, 0.5), (-1.0, 0.1, 0.5)],
        "s": [(1.0, -1e-9, 0.5), (1.0, 1.0 + 1e-9, 0.5)],
        "a": [(1.0, 0.1, 0.5 - 1e-9), (1.0, 0.1, hoek_brown.A_MAX + 1e-9), (1.0, 0.1, 1.0)],
    }
    for key, triples in cases.items():
        for triple in triples:
            problems = hoek_brown.constants_problems(*triple)
            assert set(problems) == {key}, (triple, problems)
            assert problems[key].strip(), triple
    problems = hoek_brown.constants_problems(0.0, 2.0, 0.9)
    assert set(problems) == {"mb", "s", "a"}
    # non-finite values are out of range too
    assert set(hoek_brown.constants_problems(math.nan, math.inf, math.nan)) == {"mb", "s", "a"}


# ------------------------------------------------------------------ T4

NEW_KEYS = ("mb", "s", "a", "erm", "mb_residual", "s_residual", "a_residual")


def test_fields_by_mode() -> None:
    """RF-1, RF-2, RF-3: the two modes, the new fields and which ones each mode uses."""

    from ogr_data.core.models import CRITERIA, inactive_fields

    fields = {f.key: f for f in CRITERIA["generalized_hoek_brown"].fields}
    assert fields["define_by"].options == ("GSI", "mb, s, a") and fields["define_by"].used
    assert set(NEW_KEYS) <= set(fields)
    assert fields["erm"].unit == "kPa"
    by_gsi = {"gsi", "mi", "d", "ei", "modulus_method", "gsi_residual", "mi_residual", "d_residual"}

    gsi_mode = inactive_fields("generalized_hoek_brown", _ghb())
    assert set(gsi_mode) == set(NEW_KEYS), gsi_mode
    mbsa_mode = inactive_fields("generalized_hoek_brown", _ghb(define_by="mb, s, a"))
    assert set(mbsa_mode) == by_gsi, mbsa_mode
    for reasons in (gsi_mode, mbsa_mode):
        assert all(text.strip() for text in reasons.values())
    # always used in both modes
    assert not {"define_by", "sigci", "set_residual_to_peak"} & (set(gsi_mode) | set(mbsa_mode))
    # other criteria: nothing switched off by a mode
    assert inactive_fields("mohr_coulomb", defaults("mohr_coulomb")) == {}


def test_new_fields_start_as_not_given() -> None:
    """RF-4 (first time) needs to tell 'never given': mb = 0 is not a valid value (RF-8)."""

    params = defaults("generalized_hoek_brown")
    assert params["define_by"] == "GSI"
    assert all(params[key] == 0.0 for key in NEW_KEYS)
    assert "mb" in hoek_brown.constants_problems(params["mb"], 0.5, 0.5)


def test_project_from_before_this_spec_opens_in_gsi_mode() -> None:
    """RF-10: a file without the new keys opens in 'GSI' with the same results."""

    import json
    import tempfile
    from pathlib import Path

    from ogr_data.core import material_results as mr
    from ogr_data.core.project import Project, Material, load_project, save_project

    project = Project.new()
    project.materials[0] = Material(name="Example", criterion="generalized_hoek_brown", parameters=_ghb())
    expected = mr.ghb_computed("generalized_hoek_brown", project.materials[0].parameters, 7.5)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "old.ogrdata"
        save_project(path, project)
        data = json.loads(path.read_text(encoding="utf-8"))
        for material in data["materials"]:
            for key in ("define_by",) + NEW_KEYS:
                material["parameters"].pop(key, None)
        path.write_text(json.dumps(data), encoding="utf-8")
        loaded = load_project(path).materials[0]
    assert loaded.parameters["define_by"] == "GSI"
    assert mr.ghb_computed("generalized_hoek_brown", loaded.parameters, 7.5) == expected
