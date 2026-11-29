# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 032: the results in titled groups and the equivalent Mohr-Coulomb material.

Numerical reference (rule 1): ORMAS V2.0, capture 01_ormas_default.png
(sigci 30 MPa, GSI 50, mi 10, D 0, Ei 12000 MPa, sig3max 7.5 MPa,
Generalized Hoek & Diederichs): mb 1.6768, s 0.0039, a 0.5057, sigt
-0.0692 MPa, sigc 1.8068 MPa, sigcm 5.2300 MPa, c 1.4941 MPa, phi 30.52
deg, Erm 3686.23 MPa. No new formula: the groups, the report and the
equivalent material must give the numbers already validated (specs 001, 009).

The least-squares fit of Power Curve and Barton-Bandis has no external
reference: the tests check that every output gives the same fit.
"""

from __future__ import annotations

ORMAS_SIG3MAX = 7.5  # MPa


def _ormas_params(**changes) -> dict:
    """Generalized Hoek-Brown of the ORMAS V2.0 default case (kPa, as the registry)."""

    from ogr_data.core.models import defaults

    params = defaults("generalized_hoek_brown")
    params.update({"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0, "ei": 12000000.0})
    params.update(changes)
    return params


def _close(value: float, expected: float, tol: float = 0.005) -> bool:
    return abs(value - expected) <= tol * abs(expected)


# ------------------------------------------------------------- T3: one fit


def test_mc_fit_matches_ormas() -> None:
    """RF-5: c and phi of the Hoek-Brown family over sigt < sigma3 < sig3max (Hoek et al. 2002, eqs. 12-13)."""

    from ogr_data.core import material_results as mr
    from ogr_data.core.models import defaults

    fit = mr.mc_fit("generalized_hoek_brown", _ormas_params(), ORMAS_SIG3MAX)
    assert _close(fit.cohesion_mpa, 1.4941) and _close(fit.friction_deg, 30.52)
    assert fit.kind == mr.EQUIVALENT and fit.variable == "sigma3"
    # the range the closed form covers: from sigt (ORMAS -0.0692 MPa) to sig3max
    assert _close(fit.low_mpa, -0.0692) and fit.high_mpa == ORMAS_SIG3MAX
    # the same numbers as every other output (RF-18): results, clipboard values, overlay, API dictionary
    result = mr.ghb_result(_ormas_params(), ORMAS_SIG3MAX)
    assert (fit.cohesion_mpa, fit.friction_deg) == (result.mc.cohesion, result.mc.friction_deg)
    clip = mr.ghb_computed("generalized_hoek_brown", _ormas_params(), ORMAS_SIG3MAX)
    assert (fit.cohesion_mpa, fit.friction_deg) == (clip["c_mpa"], clip["phi_deg"])
    overlay = mr.overlay_mc("generalized_hoek_brown", _ormas_params(), ORMAS_SIG3MAX)
    assert (fit.cohesion_mpa, fit.friction_deg) == (overlay.cohesion_mpa, overlay.friction_deg)
    # classic Hoek-Brown (a = 0.5): the same closed form, range from its sigt = -s sigci / mb
    hb = defaults("hoek_brown")
    fit = mr.mc_fit("hoek_brown", hb, ORMAS_SIG3MAX)
    computed = mr.computed("hoek_brown", hb, ORMAS_SIG3MAX)
    assert (fit.cohesion_mpa, fit.friction_deg) == (computed["c_mpa"], computed["phi_deg"])
    sigci = float(hb["compressive_strength"]) / 1000.0
    assert abs(fit.low_mpa - (-float(hb["s"]) * sigci / float(hb["mb"]))) < 1e-12 and fit.kind == mr.EQUIVALENT


def test_residual_fit_matches_ormas() -> None:
    """RF-14: the residual constants over the same range; here they are those of the ORMAS case."""

    from ogr_data.core import material_results as mr
    from ogr_data.core.models import defaults

    params = _ormas_params(gsi=60.0, set_residual_to_peak=False, gsi_residual=50.0, mi_residual=10.0, d_residual=0.0)
    peak = mr.mc_fit("generalized_hoek_brown", params, ORMAS_SIG3MAX)
    residual = mr.mc_fit("generalized_hoek_brown", params, ORMAS_SIG3MAX, residual=True)
    assert _close(residual.cohesion_mpa, 1.4941) and _close(residual.friction_deg, 30.52)
    assert peak.cohesion_mpa > residual.cohesion_mpa and residual.high_mpa == ORMAS_SIG3MAX
    # residual set to peak: the residual fit is the peak one
    same = _ormas_params(gsi=60.0, gsi_residual=20.0)  # set_residual_to_peak stays True
    assert mr.mc_fit("generalized_hoek_brown", same, ORMAS_SIG3MAX, residual=True) == mr.mc_fit(
        "generalized_hoek_brown", same, ORMAS_SIG3MAX)
    # classic Hoek-Brown: residual mb and s, a = 0.5
    hb = defaults("hoek_brown")
    hb.update({"compressive_strength": 30000.0, "mb": 3.0, "s": 0.01, "set_residual_to_peak": False,
               "residual_mb": 1.5, "residual_s": 0.002})
    low = dict(hb, mb=1.5, s=0.002, set_residual_to_peak=True)
    assert mr.mc_fit("hoek_brown", hb, ORMAS_SIG3MAX, residual=True) == mr.mc_fit("hoek_brown", low, ORMAS_SIG3MAX)
    assert mr.hb_terms("hoek_brown", hb, ORMAS_SIG3MAX, residual=True) == (30.0, 1.5, 0.002, 0.5)
    assert mr.hb_terms("hoek_brown", hb, ORMAS_SIG3MAX) == (30.0, 3.0, 0.01, 0.5)


def test_best_fit_criteria_use_one_fit() -> None:
    """RF-6: Power Curve and Barton-Bandis, the least-squares line over the curve of the range (no external reference)."""

    from ogr_data.core import criteria_envelopes as ce
    from ogr_data.core import material_results as mr
    from ogr_data.core import samplers
    from ogr_data.core.models import defaults

    for criterion in ("power_curve", "barton_bandis"):
        params = defaults(criterion)
        normal, shear = ce.shear_curve(criterion, params, ORMAS_SIG3MAX)
        direct = samplers.best_fit_mc(normal, shear)
        fit = mr.mc_fit(criterion, params, ORMAS_SIG3MAX)
        assert (fit.cohesion_mpa, fit.friction_deg) == (direct.cohesion_mpa, direct.friction_deg)
        assert fit.kind == mr.BEST_FIT and fit.variable == "sigma_n"
        assert (fit.low_mpa, fit.high_mpa) == (float(normal[0]), float(normal[-1]))  # the range the fit used
        computed = mr.computed(criterion, params, ORMAS_SIG3MAX)
        overlay = mr.overlay_mc(criterion, params, ORMAS_SIG3MAX)
        assert (fit.cohesion_mpa, fit.friction_deg) == (computed["c_mpa"], computed["phi_deg"])
        assert (fit.cohesion_mpa, fit.friction_deg) == (overlay.cohesion_mpa, overlay.friction_deg)
        # their residual fields enter no calculation (spec 026): no residual fit
        assert mr.mc_fit(criterion, params, ORMAS_SIG3MAX, residual=True) is None
    # Barton-Bandis is fitted up to JCS when sig3max is beyond it
    bb = defaults("barton_bandis")
    bb["jcs"] = 2000.0  # 2 MPa
    assert mr.mc_fit("barton_bandis", bb, ORMAS_SIG3MAX).high_mpa == 2.0


def test_no_fit_says_why() -> None:
    """RF-12: a criterion without a fit, or inputs that give none, with a fixed reason."""

    from ogr_data.core import material_results as mr
    from ogr_data.core.models import CRITERIA, defaults

    for criterion in CRITERIA:
        params = defaults(criterion)
        reason = mr.no_fit_reason(criterion, params, ORMAS_SIG3MAX)
        if criterion in mr.FIT_CRITERIA:
            assert reason is None and mr.mc_fit(criterion, params, ORMAS_SIG3MAX) is not None, criterion
        else:
            assert reason == mr.NO_FIT_REASONS["criterion"] and mr.mc_fit(criterion, params, ORMAS_SIG3MAX) is None
    assert mr.FIT_CRITERIA == ("generalized_hoek_brown", "hoek_brown", "power_curve", "barton_bandis")
    # spec 030: a Generalized Hoek-Brown input out of range
    assert mr.no_fit_reason("generalized_hoek_brown", _ormas_params(gsi=0.0), ORMAS_SIG3MAX) == mr.NO_FIT_REASONS["inputs"]
    assert mr.no_fit_reason("generalized_hoek_brown", _ormas_params(sigci=-1.0), ORMAS_SIG3MAX) == mr.NO_FIT_REASONS["inputs"]
    # parameters that give no envelope (classic Hoek-Brown without strength)
    hb = defaults("hoek_brown")
    hb["compressive_strength"] = 0.0
    assert mr.no_fit_reason("hoek_brown", hb, ORMAS_SIG3MAX) == mr.NO_FIT_REASONS["envelope"]
    assert len(set(mr.NO_FIT_REASONS.values())) == 3 and all("Mohr-Coulomb" in r for r in mr.NO_FIT_REASONS.values())
