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


# ------------------------------------------------------------------ T5


def _direct(mb: float, s: float, a: float, sigci_kpa: float = 50000.0, **changes) -> dict:
    return _ghb(define_by="mb, s, a", sigci=sigci_kpa, mb=mb, s=s, a=a, **changes)


def test_direct_closed_forms() -> None:
    """RF-5: sigc (eq. 6), sigt (eq. 7) and sigcm (eq. 17) of Hoek et al. (2002), with a != 0.5."""

    from ogr_data.core import material_results as mr

    sigci, mb, s, a = 50.0, 1.2, 0.004, 0.56
    r = mr.ghb_result(_direct(mb, s, a), 7.5)
    assert (r.mb, r.s, r.a) == (mb, s, a)
    assert math.isclose(r.sigc, sigci * s**a, rel_tol=1e-9)
    assert math.isclose(r.sigt, -s * sigci / mb, rel_tol=1e-9)
    sigcm = sigci * (mb + 4 * s - a * (mb - 8 * s)) * (mb / 4 + s) ** (a - 1) / (2 * (1 + a) * (2 + a))
    assert math.isclose(r.sigcm, sigcm, rel_tol=1e-9)


def test_direct_jaeger_triaxial_tests() -> None:
    """RF-5, external case: Jaeger's triaxial tests on closely jointed andesite
    (Bougainville), FHWA (1989) Rock Slopes, FHWA-TS-89-045, p. 5.27:
    sigci = 265.5 MPa, m = 0.277, s = 0.0002 (a = 0.5), regression r = 0.99.

    Within 10 % of each measured sigma1 for sigma3 >= 0.35 MPa (the published
    fit itself is off by up to 9.7 %). The test at sigma3 = 0 (sigma1 = 1.24 MPa)
    is left out: the published regression gives 3.75 MPa there.
    """

    from ogr_data.core import criteria_envelopes as ce

    measured = [(0.35, 6.07), (0.69, 8.96), (1.24, 12.07), (1.38, 12.82), (3.45, 19.31), (3.45, 20.00)]
    sig3, sig1 = ce.principal_curve("generalized_hoek_brown", _direct(0.277, 0.0002, 0.5, 265500.0), 4.0, points=2001)
    for s3, s1 in measured:
        predicted = float(np.interp(s3, sig3, sig1))
        assert abs(predicted - s1) / s1 <= 0.10, (s3, s1, predicted)


def test_direct_matches_the_gsi_path() -> None:
    """RF-5, RF-9: mb, s, a of Hoek et al. (2002) section 7 typed by hand give the same results."""

    from ogr_data.core import criteria_envelopes as ce
    from ogr_data.core import material_results as mr

    by_gsi = _ghb()
    k = hoek_brown.ghb_constants(by_gsi)
    direct = _direct(k.mb, k.s, k.a)
    for sig3max in (7.5, 12.5):
        a, b = mr.ghb_computed("generalized_hoek_brown", by_gsi, sig3max), mr.ghb_computed("generalized_hoek_brown", direct, sig3max)
        for key in ("mb", "s", "a", "sigt_mpa", "sigc_mpa", "sigcm_mpa", "c_mpa", "phi_deg"):
            assert math.isclose(a[key], b[key], rel_tol=1e-9), (key, a[key], b[key])
        assert np.allclose(ce.principal_curve("generalized_hoek_brown", by_gsi, sig3max)[1],
                           ce.principal_curve("generalized_hoek_brown", direct, sig3max)[1], rtol=1e-12)


def test_direct_residuals_and_limits() -> None:
    """RF-7, RF-8: residual mb, s, a typed by hand; out-of-range values are not computed."""

    from ogr_data.core import simulation as sm

    params = _direct(1.2, 0.004, 0.56, set_residual_to_peak=False, mb_residual=0.6, s_residual=0.0, a_residual=0.6)
    assert hoek_brown.ghb_constants(params, residual=True) == hoek_brown.HbConstants(0.6, 0.0, 0.6)
    peak, residual = sm.strengths("generalized_hoek_brown", params)
    assert (peak.mb, peak.s, peak.a) == (1.2, 0.004, 0.56)
    assert (residual.mb, residual.s, residual.a) == (0.6, 0.0, 0.6)
    for bad in (_direct(0.0, 0.004, 0.56), _direct(1.2, 0.004, 0.7)):
        try:
            hoek_brown.ghb_constants(bad)
        except ValueError as exc:
            assert any(reason in str(exc) for reason in hoek_brown.LIMIT_REASONS.values()), exc
        else:
            raise AssertionError("out-of-range constants were computed")


def test_direct_erm_given_or_absent() -> None:
    """RF-6: with 'mb, s, a' Erm is the typed value, or absent (and not in the clipboard values)."""

    from ogr_data.core import material_results as mr

    given = _direct(1.2, 0.004, 0.56, erm=5000000.0)
    assert mr.ghb_result(given, 7.5).erm == 5000.0
    assert mr.ghb_computed("generalized_hoek_brown", given, 7.5)["erm_mpa"] == 5000.0
    absent = _direct(1.2, 0.004, 0.56)
    assert mr.ghb_result(absent, 7.5).erm is None
    assert "erm_mpa" not in mr.ghb_computed("generalized_hoek_brown", absent, 7.5)
    # in GSI mode the typed Erm is ignored: the Erm method decides
    by_gsi = _ghb(erm=5000000.0)
    assert mr.ghb_result(by_gsi, 7.5).erm == mr.ghb_result(_ghb(), 7.5).erm != 5000.0


# ------------------------------------------------------------------ T6


def test_equivalent_gsi_returns_the_original_values() -> None:
    """RF-6b: inverting eqs. 3-5 of Hoek et al. (2002) gives GSI, mi and D back."""

    for gsi, mi, d in ((45.0, 10.0, 0.0), (60.0, 15.0, 0.7), (25.0, 7.0, 1.0)):
        got = hoek_brown.equivalent_gsi(*_published(gsi, mi, d))
        assert all(math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-9) for x, y in zip(got, (gsi, mi, d))), (gsi, mi, d, got)


def test_equivalent_gsi_refuses_with_reason() -> None:
    """RF-6c: a = 0.5, s = 0, s = 1 with GSI < 100, D out of 0-1 and GSI < 1."""

    a_gsi_half = _published(0.5, 10.0, 0.0)[2]  # a for GSI = 0.5 (< 1)
    cases = {
        "a_half": (1.0, 0.5, 0.5),
        "s_zero": (1.0, 0.0, 0.55),
        "s_one": (1.0, 1.0, 0.55),
        "d_range": (1.0, 0.9, 0.55),  # GSI ~ 21 with s = 0.9 needs D far above 1
        "gsi_low": (1.0, 0.01, a_gsi_half),
    }
    for name, triple in cases.items():
        try:
            hoek_brown.equivalent_gsi(*triple)
        except ValueError as exc:
            assert str(exc) == hoek_brown.EQUIVALENT_REASONS[name], (name, exc)
        else:
            raise AssertionError(f"{name}: deduced {triple}")


def test_equivalent_gsi_of_a_material_with_residuals() -> None:
    """RF-6b: peak and, unless equal to peak, residual; the envelope does not change."""

    from ogr_data.core import material_results as mr

    pk, rs = _published(45.0, 10.0, 0.0), _published(30.0, 8.0, 0.5)
    params = _direct(*pk, set_residual_to_peak=False, mb_residual=rs[0], s_residual=rs[1], a_residual=rs[2])
    values = hoek_brown.ghb_equivalent_gsi(params)
    expected = {"gsi": 45.0, "mi": 10.0, "d": 0.0, "gsi_residual": 30.0, "mi_residual": 8.0, "d_residual": 0.5}
    assert set(values) == set(expected)
    assert all(math.isclose(values[k], v, rel_tol=1e-9, abs_tol=1e-9) for k, v in expected.items()), values
    applied = {**params, **values, "define_by": "GSI"}
    for residual in (False, True):
        a, b = hoek_brown.ghb_constants(params, residual), hoek_brown.ghb_constants(applied, residual)
        assert all(math.isclose(x, y, rel_tol=1e-9) for x, y in zip((a.mb, a.s, a.a), (b.mb, b.s, b.a)))
    assert set(hoek_brown.ghb_equivalent_gsi(_direct(*pk))) == {"gsi", "mi", "d"}  # residual = peak
    # a residual that cannot be deduced stops the whole deduction
    bad = dict(params, s_residual=0.0)
    try:
        hoek_brown.ghb_equivalent_gsi(bad)
    except ValueError as exc:
        assert hoek_brown.EQUIVALENT_REASONS["s_zero"] in str(exc)
    else:
        raise AssertionError("residual s = 0 deduced")
    assert mr.ghb_result(applied, 7.5).erm is not None  # with GSI and D the Erm methods work again


# ------------------------------------------------------------------ T7


def test_same_numbers_everywhere() -> None:
    """RF-9: with 'mb, s, a' the results, report, clipboard, simulation and sigma3max by
    application give what the GSI path gives for the same constants (Hoek et al. 2002, § 7)."""

    from ogr_data.core import clipboard
    from ogr_data.core import material_results as mr
    from ogr_data.core import report
    from ogr_data.core import simulation as sm
    from ogr_data.core.project import Material

    by_gsi = _ghb(set_residual_to_peak=False, gsi_residual=30.0, mi_residual=8.0, d_residual=0.5)
    pk, rs = hoek_brown.ghb_constants(by_gsi), hoek_brown.ghb_constants(by_gsi, residual=True)
    erm_kpa = mr.ghb_result(by_gsi, 7.5).erm * 1000.0
    for erm in (erm_kpa, 0.0):
        direct = _direct(pk.mb, pk.s, pk.a, set_residual_to_peak=False, erm=erm,
                         mb_residual=rs.mb, s_residual=rs.s, a_residual=rs.a)
        a = mr.ghb_computed("generalized_hoek_brown", by_gsi, 7.5)
        b = mr.ghb_computed("generalized_hoek_brown", direct, 7.5)
        if erm == 0.0:
            assert "erm_mpa" not in b
            a.pop("erm_mpa")
        assert a.keys() == b.keys() and all(math.isclose(a[k], b[k], rel_tol=1e-9) for k in a), (a, b)
        # clipboard: what is copied is those values
        payload = clipboard.parse_material(clipboard.material_text("x", "generalized_hoek_brown", direct, b))
        assert payload.computed == b and payload.parameters["define_by"] == "mb, s, a"
        # report: same computed rows except Erm, which says why it is missing
        rows_a = dict(report.computed_rows(Material("x", "generalized_hoek_brown", by_gsi), "MPa"))
        rows_b = dict(report.computed_rows(Material("x", "generalized_hoek_brown", direct), "MPa"))
        erm_label = "Rock mass modulus Erm"
        assert {k: v for k, v in rows_a.items() if k != erm_label} == {k: v for k, v in rows_b.items() if k != erm_label}
        assert rows_b[erm_label] == (rows_a[erm_label] if erm else report.ERM_NOT_COMPUTED)
        # report parameters: only the fields of the mode
        labels = {label for label, _ in report.parameter_rows(Material("x", "generalized_hoek_brown", direct), "MPa")}
        assert {"mb", "s", "a"} <= labels and not {"GSI", "mi", "D"} & labels, labels
        # test simulation: same peak and residual strength
        for x, y in zip(sm.strengths("generalized_hoek_brown", by_gsi), sm.strengths("generalized_hoek_brown", direct)):
            assert all(math.isclose(getattr(x, k), getattr(y, k), rel_tol=1e-12) for k in ("sigci", "mb", "s", "a"))
        # sigma3max by application (spec 009), from sigcm
        for mode in ("tunnel", "slope"):
            t_a = mr.application_sig3max("generalized_hoek_brown", by_gsi, mode, 0.026, 100.0, 7.5)
            t_b = mr.application_sig3max("generalized_hoek_brown", direct, mode, 0.026, 100.0, 7.5)
            assert math.isclose(t_a, t_b, rel_tol=1e-9), (mode, t_a, t_b)
    labels = {label for label, _ in report.parameter_rows(Material("x", "generalized_hoek_brown", by_gsi), "MPa")}
    assert {"GSI", "mi", "D"} <= labels and not {"mb", "s", "a"} & labels, labels


# ------------------------------------------------------------------ T8


def _api_material():
    import tempfile
    from pathlib import Path

    from ogr_data.api import Workspace, call

    ws = Workspace(database_path=Path(tempfile.gettempdir()) / "ogr_data_test_no_db.json")
    pid = call(ws, "project_new", title="028")["project_id"]
    call(ws, "material_set", project_id=pid, criterion="generalized_hoek_brown", parameters=dict(EXAMPLE))
    return ws, pid, call


def test_api_mode_change_limits_and_unused_fields() -> None:
    """RF-4 (first time), RF-8, RF-2/RF-3 through the API."""

    from ogr_data.api import InvalidArgument

    ws, pid, call = _api_material()
    before = call(ws, "material_compute", project_id=pid)["computed"]
    detail = call(ws, "material_set", project_id=pid, parameters={"define_by": "mb, s, a"})
    pk = _published(45.0, 10.0, 0.0)
    assert all(math.isclose(detail["parameters"][k], v, rel_tol=1e-12) for k, v in zip(("mb", "s", "a"), pk))
    assert set(detail["unused_parameters"]) >= {"gsi", "mi", "d"} and "mb" not in detail["unused_parameters"]
    after = call(ws, "material_compute", project_id=pid)["computed"]
    assert all(math.isclose(before[k], after[k], rel_tol=1e-9) for k in ("mb", "s", "a", "c_kpa", "phi_deg"))
    # out of range: refused with the reason, nothing changed
    try:
        call(ws, "material_set", project_id=pid, parameters={"a": 0.7})
    except InvalidArgument as exc:
        assert hoek_brown.LIMIT_REASONS["a"] in str(exc)
    else:
        raise AssertionError("a = 0.7 accepted")
    assert math.isclose(call(ws, "material_get", project_id=pid)["parameters"]["a"], pk[2])
    # back to GSI keeps the typed values (RF-11), and again to mb, s, a brings them back
    call(ws, "material_set", project_id=pid, parameters={"a": 0.6})
    call(ws, "material_set", project_id=pid, parameters={"define_by": "GSI"})
    assert call(ws, "material_get", project_id=pid)["parameters"]["a"] == 0.6
    assert call(ws, "material_set", project_id=pid, parameters={"define_by": "mb, s, a"})["parameters"]["a"] == 0.6


def test_api_equivalent_gsi() -> None:
    """RF-6b, RF-6c through the API (and its MCP tool, registered with every operation)."""

    from ogr_data.api import InvalidArgument
    from ogr_data.api import OPERATIONS

    assert "material_equivalent_gsi" in OPERATIONS
    ws, pid, call = _api_material()
    pk = _published(60.0, 15.0, 0.7)
    call(ws, "material_set", project_id=pid, parameters={"define_by": "mb, s, a", "mb": pk[0], "s": pk[1], "a": pk[2]})
    before = call(ws, "material_compute", project_id=pid)["computed"]
    out = call(ws, "material_equivalent_gsi", project_id=pid)
    assert out["parameters"]["define_by"] == "GSI"
    assert all(math.isclose(out["deduced"][k], v, rel_tol=1e-9) for k, v in (("gsi", 60.0), ("mi", 15.0), ("d", 0.7)))
    after = call(ws, "material_compute", project_id=pid)["computed"]
    assert all(math.isclose(before[k], after[k], rel_tol=1e-9) for k in ("mb", "s", "a", "c_kpa", "phi_deg"))
    assert "erm_kpa" in after and "erm_kpa" not in before
    # refused: s = 0
    call(ws, "material_set", project_id=pid, parameters={"define_by": "mb, s, a", "s": 0.0})
    try:
        call(ws, "material_equivalent_gsi", project_id=pid)
    except InvalidArgument as exc:
        assert hoek_brown.EQUIVALENT_REASONS["s_zero"] in str(exc)
    else:
        raise AssertionError("s = 0 deduced")
    assert call(ws, "material_get", project_id=pid)["parameters"]["define_by"] == "mb, s, a"


# ------------------------------------------------------------------ window (T9-T13)

TYPED = ("mb", "s", "a", "erm", "mb_residual", "s_residual", "a_residual")


@contextmanager
def _ghb_window(language: str = "en"):
    """A main window showing the section 7 example; language and unit restored after."""

    from PySide6.QtWidgets import QApplication

    from ogr_data.gui import i18n
    from ogr_data.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    old_language = i18n.current_language()
    i18n.set_language(language)
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    try:
        w._set_stress_unit("kPa")
        w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("generalized_hoek_brown"))
        w.set_form_values(EXAMPLE)
        w.resize(1366, 768)
        w.show()
        app.processEvents()
        yield app, w
    finally:
        w.close()
        w.deleteLater()
        app.processEvents()
        i18n.set_language(old_language)


def _set_mode(w, mode: str) -> None:
    combo = w._widgets["define_by"]
    combo.setCurrentIndex(combo.findData(mode))
    from PySide6.QtWidgets import QApplication

    QApplication.instance().processEvents()


def test_window_fields_by_mode() -> None:
    """RF-2, RF-3: enabled fields and their values follow the core, in English and Spanish."""

    from ogr_data.core.models import CRITERIA, inactive_fields

    for language in ("en", "es"):
        with _ghb_window(language) as (app, w):
            for mode in ("GSI", "mb, s, a", "GSI"):
                _set_mode(w, mode)
                params = w._params()
                inactive = inactive_fields("generalized_hoek_brown", params)
                for field in CRITERIA["generalized_hoek_brown"].fields:
                    enabled = w._widgets[field.key].isEnabled()
                    assert enabled == (field.used and field.key not in inactive), (language, mode, field.key)
                    if field.key in inactive:
                        assert w._widgets[field.key].toolTip().count("Define by") + w._widgets[field.key].toolTip().count("Definir por"), field.key
            # in GSI mode mb, s and a show the computed values (RF-3) ...
            pk = _published(45.0, 10.0, 0.0)
            for key, value in zip(("mb", "s", "a"), pk):
                # shown values: the spin box holds what it was given (spec 030)
                assert math.isclose(w._widgets[key].value(), value, rel_tol=1e-9, abs_tol=1e-10), (key, w._widgets[key].value())
            assert w._widgets["erm"].value() > 0.0


def test_window_keeps_typed_values_while_in_gsi() -> None:
    """RF-3, RF-11: what the spin boxes show in GSI mode never overwrites the typed values."""

    with _ghb_window() as (app, w):
        _set_mode(w, "mb, s, a")
        w.set_form_values({"mb": 2.0, "s": 0.01, "a": 0.55})
        app.processEvents()
        _set_mode(w, "GSI")
        params = w._params()
        assert (params["mb"], params["s"], params["a"]) == (2.0, 0.01, 0.55)
        assert not math.isclose(w._widgets["mb"].value(), 2.0)  # shows the computed one
        assert w._current_material().parameters["mb"] == 2.0  # and the material keeps the typed one


def test_window_mode_change_first_time_and_back() -> None:
    """RF-4 (the envelope does not move the first time), RF-11 (typed values come back), one undo step each."""

    with _ghb_window() as (app, w):
        before = w._curves["principal"][1].copy()
        _set_mode(w, "mb, s, a")
        assert np.allclose(w._curves["principal"][1], before, rtol=1e-9)
        params = w._params()
        for key, value in zip(("mb", "s", "a"), _published(45.0, 10.0, 0.0)):
            assert math.isclose(params[key], value, rel_tol=1e-12), key
        # type, go back to GSI, come again: the typed values are back
        w.set_form_values({"a": 0.6})
        w._close_history_group()  # what editingFinished does after typing
        app.processEvents()
        _set_mode(w, "GSI")
        assert np.allclose(w._curves["principal"][1], before, rtol=1e-9)
        _set_mode(w, "mb, s, a")
        assert w._params()["a"] == 0.6 and w._widgets["a"].value() == 0.6
        # undo: back to GSI with the same envelope
        w.undo()
        app.processEvents()
        assert w._params()["define_by"] == "GSI"
        assert np.allclose(w._curves["principal"][1], before, rtol=1e-9)
        assert w._params()["a"] == 0.6  # the typed value is still kept


def test_window_erm_by_hand() -> None:
    """RF-6: 'not given' in the field, 'not computed' with its reason in the results, Erm button off."""

    from ogr_data.core import report
    from ogr_data.gui.i18n import tr

    for language in ("en", "es"):
        with _ghb_window(language) as (app, w):
            assert w._use_erm.isEnabled()
            _set_mode(w, "mb, s, a")
            erm = w._widgets["erm"]
            assert erm.value() == 0.0 and erm.text() == tr("not given")
            assert dict(w._results.rows())["Erm"] == tr("not computed")
            # spec 032: the reason is the line under the title of the rock mass group
            assert "Erm" in w._results.origin("rock_mass") and w._results._sections["rock_mass"].origin.isVisibleTo(w._results)
            assert report.ERM_NOT_COMPUTED == "not computed"  # spec 032 RF-10: the panel's text, also in the report
            assert not w._use_erm.isEnabled() and w._use_erm.toolTip()
            w.set_form_values({"erm": 4000000.0})  # kPa
            app.processEvents()
            assert w._use_erm.isEnabled()
            w.use_erm_as_young()
            assert math.isclose(w._young.value(), 4000000.0)  # display unit kPa


def test_window_typed_values_move_the_numbers_only_in_their_mode() -> None:
    """Rule 7: mb, s, a and Erm move the results with 'mb, s, a', and not with GSI."""

    with _ghb_window() as (app, w):
        def results():
            app.processEvents()
            return dict(w._results.rows())

        _set_mode(w, "mb, s, a")
        w.set_form_values({"erm": 4000000.0})
        base = results()
        for key, value in (("mb", 2.0), ("s", 0.01), ("a", 0.55), ("erm", 5000000.0)):
            w.set_form_values({key: value})
            now = results()
            assert now != base, key
            base = now
        _set_mode(w, "GSI")
        base = results()
        w._typed.update({"mb": 3.0, "s": 0.02, "a": 0.6, "erm": 6000000.0})  # as if typed earlier
        w.refresh()
        assert results() == base


def test_window_deduce_equivalent_gsi() -> None:
    """RF-6b, RF-6c: the button and its menu entry; envelope unchanged; Ctrl+Z; refusal said beside it."""

    from ogr_data.gui.i18n import tr

    for language in ("en", "es"):
        with _ghb_window(language) as (app, w):
            menu_texts = [a.text().replace("&", "") for m in w.menuBar().actions() if m.menu() for a in m.menu().actions()]
            assert tr("Deduce Equivalent GSI") in menu_texts
            assert not w._deduce_button.isEnabled() and not w._deduce_act.isEnabled()  # GSI mode
            _set_mode(w, "mb, s, a")
            pk = _published(60.0, 15.0, 0.7)
            w.set_form_values(dict(zip(("mb", "s", "a"), pk)))
            w._close_history_group()
            app.processEvents()
            before = w._curves["principal"][1].copy()
            assert w._deduce_button.isEnabled() and w._deduce_act.isEnabled()
            w._deduce_button.click()
            app.processEvents()
            params = w._params()
            assert params["define_by"] == "GSI"
            for key, value in (("gsi", 60.0), ("mi", 15.0), ("d", 0.7)):
                assert math.isclose(params[key], value, rel_tol=1e-6), (key, params[key])
            assert np.allclose(w._curves["principal"][1], before, rtol=1e-6)
            assert w.statusBar().currentMessage()
            w.undo()
            app.processEvents()
            assert w._params()["define_by"] == "mb, s, a"
            # refused: s = 0, nothing changes and the reason is beside the button
            w.set_form_values({"s": 0.0})
            w._close_history_group()
            app.processEvents()
            w._deduce_act.trigger()
            app.processEvents()
            assert w._params()["define_by"] == "mb, s, a"
            assert w._deduce_note.isVisible() and w._deduce_note.text() == tr(hoek_brown.EQUIVALENT_REASONS["s_zero"])


def test_window_limits_beside_the_field() -> None:
    """RF-8: the reason under the field once edited; nothing computed until it is fixed."""

    from ogr_data.gui.i18n import tr

    for language in ("en", "es"):
        with _ghb_window(language) as (app, w):
            _set_mode(w, "mb, s, a")
            assert not any(note.isVisible() for note in w._field_notes.values())
            w.set_form_values({"a": 0.7})
            app.processEvents()
            note = w._field_notes["a"]
            assert note.isVisible() and note.text() == tr(hoek_brown.LIMIT_REASONS["a"]), note.text()
            assert w._curves["principal"] is None and not w._results.rows()
            w.set_form_values({"a": 0.55})
            app.processEvents()
            assert not note.isVisible() and w._curves["principal"] is not None
            # residual values, once they are not set to peak
            w._widgets["set_residual_to_peak"].setChecked(False)
            w.set_form_values({"s_residual": 2.0})
            app.processEvents()
            # spec 033 RF-17: the Residual block starts folded; unfolded, the note is beside its field
            w._residual_section.set_expanded(True)
            try:
                assert w._field_notes["s_residual"].isVisible()
                assert w._field_notes["s_residual"].text() == tr(hoek_brown.LIMIT_REASONS["s"])
            finally:
                w._residual_section.set_expanded(False)  # the setting as it was (rule 5)


# ------------------------------------------------------------------ T15: edge cases of the spec


def test_edge_cases() -> None:
    """s = 0 gives no tensile strength; a = 0.5 with s = 1 is the classic Hoek-Brown of intact rock
    (Hoek et al. 2002, eqs. 1 and 2: sigma1 = sigma3 + sigci (m sigma3/sigci + s)^0.5)."""

    from ogr_data.core import criteria_envelopes as ce
    from ogr_data.core import material_results as mr

    assert mr.ghb_result(_direct(1.2, 0.0, 0.6), 7.5).sigt == 0.0
    direct = ce.principal_curve("generalized_hoek_brown", _direct(10.0, 1.0, 0.5), 7.5)[1]
    classic = ce.principal_curve("hoek_brown", {**defaults("hoek_brown"), "compressive_strength": 50000.0, "mb": 10.0, "s": 1.0}, 7.5)[1]
    assert np.allclose(direct, classic, rtol=1e-12)
