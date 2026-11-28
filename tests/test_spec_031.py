# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 031: sigma3max by application (Custom, General, Tunnel, Slope) in view.

Numerical references (rule 1): ORMAS V2.0 captures (sigci 30 MPa, GSI 50,
mi 10, D 0): sig3max 7.5 MPa -> c 1.4941 MPa, phi 30.52 deg; tunnel and
slope with 0.026 MN/m3 (26 kN/m3) and 50 m, already validated in spec 009.
"""

from __future__ import annotations


# ---------------------------------------------------------------- T2: rules


def test_modes_and_availability() -> None:
    from ogr_data.core import application as ap

    assert ap.MODES == ("custom", "general", "tunnel", "slope")  # RF-1: order of the selector
    for criterion in ("generalized_hoek_brown", "hoek_brown"):  # RF-3
        assert all(ap.available(mode, criterion) for mode in ap.MODES)
        assert all(ap.unavailable_reason(mode, criterion) is None for mode in ap.MODES)
    for criterion in ("mohr_coulomb", "power_curve", "barton_bandis", "drucker_prager"):  # RF-2
        assert ap.available("custom", criterion)
        assert ap.unavailable_reason("custom", criterion) is None
        for mode in ("general", "tunnel", "slope"):
            assert not ap.available(mode, criterion)
            reason = ap.unavailable_reason(mode, criterion)
            assert reason and "Hoek-Brown" in reason and "sigcm" in reason and "sigci" in reason
    # one definition of the family, reused by the rest of the core
    from ogr_data.core import material_results as mr
    from ogr_data.core import project

    assert mr.HB_FAMILY == ap.HOEK_BROWN_FAMILY
    assert project.APPLICATION_MODES == ap.MODES


def test_criterion_change_rule() -> None:
    from ogr_data.core import application as ap

    # RF-12: a Hoek-Brown material in General / Tunnel / Slope goes to Custom on a non-HB criterion
    for mode in ("general", "tunnel", "slope"):
        assert ap.mode_after_criterion_change(mode, "mohr_coulomb") == ("custom", True)
        assert ap.mode_after_criterion_change(mode, "hoek_brown") == (mode, False)
    # RF-13: Custom stays Custom, also when coming back to Hoek-Brown
    assert ap.mode_after_criterion_change("custom", "generalized_hoek_brown") == ("custom", False)
    assert ap.mode_after_criterion_change("custom", "mohr_coulomb") == ("custom", False)


def test_unit_weight_and_depth_problems() -> None:
    from ogr_data.core import application as ap

    assert ap.input_problems(26.0, 50.0) == {}
    for gamma, depth, keys in ((0.0, 50.0, {"unit_weight"}), (-1.0, 50.0, {"unit_weight"}),
                               (26.0, 0.0, {"depth"}), (0.0, -5.0, {"unit_weight", "depth"}),
                               (float("nan"), 50.0, {"unit_weight"})):
        problems = ap.input_problems(gamma, depth)
        assert set(problems) == keys, (gamma, depth, problems)
        assert all(problems[k] == ap.INPUT_REASONS[k] for k in keys)
    assert "kN/m3" in ap.INPUT_REASONS["unit_weight"] and " m." in ap.INPUT_REASONS["depth"]


# ---------------------------------------------------------- T3: calculation


def _ormas_params(**changes) -> dict:
    """Generalized Hoek-Brown of the ORMAS V2.0 default case (kPa, as the registry)."""

    from ogr_data.core.models import defaults

    params = defaults("generalized_hoek_brown")
    params.update({"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0})
    params.update(changes)
    return params


def _close(value: float, expected: float, tol: float = 0.005) -> bool:
    return abs(value - expected) <= tol * abs(expected)


def test_general_matches_ormas() -> None:
    from ogr_data.core import application as ap
    from ogr_data.core import material_results as mr

    params = _ormas_params()
    assert ap.sig3max_general(30.0) == 7.5  # RF-4: sigci / 4
    sig3max = mr.application_sig3max("generalized_hoek_brown", params, "general", 0.026, 50.0, 1.0)
    assert sig3max == 7.5
    # ORMAS V2.0 with sig3max 7.5 MPa (capture 01_ormas_default.png): c 1.4941 MPa, phi 30.52 deg
    r = mr.ghb_result(params, sig3max)
    assert _close(r.mc.cohesion, 1.4941) and _close(r.mc.friction_deg, 30.52)
    # classic Hoek-Brown: its sigci is the compressive strength
    from ogr_data.core.models import defaults

    hb = defaults("hoek_brown")
    hb["compressive_strength"] = 50000.0
    assert mr.application_sig3max("hoek_brown", hb, "general", 0.026, 50.0, 1.0) == 12.5
    # GHB given by mb, s, a (spec 028): sigci still sets the range
    direct = _ormas_params(define_by="mb, s, a", mb=1.6768, s=0.0039, a=0.5057)
    assert mr.application_sig3max("generalized_hoek_brown", direct, "general", 0.026, 50.0, 1.0) == 7.5
    # custom and non-HB criteria: nothing from the application
    assert mr.application_sig3max("generalized_hoek_brown", params, "custom", 0.026, 50.0, 1.0) is None
    assert mr.application_sig3max("mohr_coulomb", defaults("mohr_coulomb"), "general", 0.026, 50.0, 1.0) is None


def test_tunnel_slope_with_kn_m3() -> None:
    from ogr_data.core import material_results as mr

    params = _ormas_params()
    gamma = 26.0 / 1000.0  # 26 kN/m3 as typed (RF-8), stored in MN/m3
    # ORMAS V2.0 (spec 009): tunnel 0.6642 MPa, c 0.3669 MPa, phi 49.98 deg
    tunnel = mr.application_sig3max("generalized_hoek_brown", params, "tunnel", gamma, 50.0, 7.5)
    assert _close(tunnel, 0.6642)
    r = mr.ghb_result(params, tunnel)
    assert _close(r.mc.cohesion, 0.3669) and _close(r.mc.friction_deg, 49.98)
    # slope 1.0610 MPa, c 0.4608 MPa, phi 46.50 deg
    slope = mr.application_sig3max("generalized_hoek_brown", params, "slope", gamma, 50.0, 7.5)
    assert _close(slope, 1.0610)
    r = mr.ghb_result(params, slope)
    assert _close(r.mc.cohesion, 0.4608) and _close(r.mc.friction_deg, 46.50)


def test_invalid_inputs_keep_no_sig3max() -> None:
    from ogr_data.core import material_results as mr
    from ogr_data.core import project

    gamma = 0.026
    # RF-16: unit weight or depth not positive
    assert mr.application_sig3max("generalized_hoek_brown", _ormas_params(), "tunnel", 0.0, 50.0, 7.5) is None
    assert mr.application_sig3max("generalized_hoek_brown", _ormas_params(), "slope", gamma, -1.0, 7.5) is None
    # spec 030: inputs out of range give no sigma3max (General would be negative)
    assert mr.application_sig3max("generalized_hoek_brown", _ormas_params(sigci=-4000.0), "general", gamma, 50.0, 7.5) is None
    assert mr.application_sig3max("generalized_hoek_brown", _ormas_params(gsi=0.0), "tunnel", gamma, 50.0, 7.5) is None
    # apply_application (moved from the API): sets the value, or keeps the last one
    m = project.Material(name="Rock", criterion="generalized_hoek_brown", parameters=_ormas_params(), sig3max_mpa=1.0)
    m.application = project.Application("general", gamma, 50.0)
    assert mr.apply_application(m) == 7.5 and m.sig3max_mpa == 7.5
    m.parameters["sigci"] = -1.0
    assert mr.apply_application(m) is None and m.sig3max_mpa == 7.5
    m.application = project.Application("custom", gamma, 50.0)
    m.parameters["sigci"] = 40000.0
    assert mr.apply_application(m) is None and m.sig3max_mpa == 7.5
