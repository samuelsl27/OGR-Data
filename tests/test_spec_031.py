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
