"""Calibration of a strength model against failure states (spec 014).

The Calibration dialog of the reference program (capture 33; options
verified in the private references, 07_estados_y_rutas_verificado.md
section 4) on top of the fitting of spec 006:

- several failure states at once (their non-excluded points), triaxial
  and general states as (sigma3, sigma1), direct shear as (sigma_n, tau);
- Strength type: Mohr Coulomb, Generalized Hoek Brown, Power Curve,
  Barton Bandis; Failure Data Type: Lab Data or Rock Mass Data (GHB only,
  sigci and D fixed, as the earlier reference program's "Use Rock Mass Data");
- Algorithm: Linear Regression (closed forms of spec 006: MC and intact
  HB), Levenberg-Marquardt, Simplex (Nelder-Mead, as in the earlier
  reference program); Error Summation: Vertical (residuals in sigma1 or
  tau, as in the earlier reference program);
  Error Type: Absolute or Relative (residual / observed value);
- the result is a NEW material; the source material is not changed.

Physical bounds (c >= 0, 0 < phi < 90, positive strengths, 1 <= GSI <= 100,
0 <= JRC <= 20): when an unbounded Levenberg-Marquardt solution violates
them, the fit is redone with a bounded trust-region solver and the result
says so. The reference program behaves similarly (it returned c ~ 0 where the unbounded
fit gives c < 0) but its exact value (phi = 40.5662 deg in the verification
case) is not reproducible; the bounded optimum here is phi = 40.09 deg.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Iterable

import numpy as np
from scipy.optimize import least_squares, minimize

from . import fitting
from .hoek_brown import A_MAX, DEFINE_BY, HbInput, hoek_brown_constants
from .states import FailureState
from .units import power_curve_a_to_kpa

STRENGTH_TYPES: dict[str, str] = {
    "mohr_coulomb": "Mohr Coulomb",
    "generalized_hoek_brown": "Generalized Hoek Brown",
    "power_curve": "Power Curve",
    "barton_bandis": "Barton Bandis",
}
ALGORITHMS: dict[str, str] = {
    fitting.LINEAR: "Linear Regression",
    fitting.LEVENBERG_MARQUARDT: "Levenberg-Marquardt",
    fitting.SIMPLEX: "Simplex",
}
ERROR_TYPES = ("Absolute", "Relative")
DATA_TYPES = ("Lab Data", "Rock Mass Data")
#: spec 041 RF-1: what a rock-mass GHB calibration fits (sigci fixed; D only in the first)
ROCK_MASS_FITS: dict[str, str] = {
    "gsi_mi": "GSI and mi",
    "mb_s_a": "mb, s, a",
    "mb_s": "mb and s (a = 0.5)",
}


@dataclass
class CalibrationSettings:
    strength_type: str = "generalized_hoek_brown"
    algorithm: str = fitting.LEVENBERG_MARQUARDT
    error_type: str = "Absolute"
    data_type: str = "Lab Data"
    sigci_kpa: float = 100000.0  # rock mass data (GHB)
    disturbance: float = 0.0  # rock mass data (GHB)
    phi_b_deg: float = 30.0  # Barton-Bandis
    rock_mass_fit: str = "gsi_mi"  # spec 041 RF-1: key of ROCK_MASS_FITS


@dataclass
class CalibrationResult:
    criterion: str  # registry criterion of the new material
    parameters: dict  # registry units (kPa, deg)
    fitted: dict[str, float]  # fitted values as reported (MPa / deg)
    data_kind: str
    n_points: int
    ssr: float  # sum of squared (absolute or relative) vertical residuals
    rms: float  # sqrt(ssr / n)
    method_note: str = ""
    residuals: np.ndarray = field(default_factory=lambda: np.zeros(0))
    # spec 041: the fit (a key of FITS), its fixed values and its statistics (fit_statistics)
    fit: str = ""
    fixed: dict = field(default_factory=dict)
    statistics: dict = field(default_factory=dict)


# ------------------------------------------------------------- data


def _state_points(state: FailureState) -> tuple[str, np.ndarray, np.ndarray]:
    """(data kind, x, y) in kPa of the non-excluded points of one state."""

    if state.test_type == "direct_shear":
        return (fitting.DIRECT, *state.shear_points())
    return (fitting.TRIAXIAL, *state.principal_points())


def has_points(state: FailureState) -> bool:
    """True if the state has a non-excluded point to calibrate against."""

    return len(_state_points(state)[1]) > 0


def collect_points(states: Iterable[FailureState]) -> tuple[str, np.ndarray, np.ndarray]:
    """(data kind, x, y) in MPa from the non-excluded points of the states."""

    kinds, xs, ys = set(), [], []
    for state in states:
        kind, x, y = _state_points(state)
        if len(x):
            kinds.add(kind)
            xs.append(x / 1000.0)
            ys.append(y / 1000.0)
    if not kinds:
        raise ValueError("the selected failure states have no (non-excluded) points")
    if len(kinds) > 1:
        raise ValueError("cannot calibrate triaxial and direct shear states together")
    return kinds.pop(), np.concatenate(xs), np.concatenate(ys)


# ------------------------------------------------------- generic solver


def _solve(
    model: Callable[[np.ndarray, np.ndarray], np.ndarray],
    p0: list[float],
    bounds: tuple[list[float], list[float]],
    x: np.ndarray,
    y: np.ndarray,
    algorithm: str,
    relative: bool,
) -> tuple[np.ndarray, np.ndarray, str]:
    """Best parameters, weighted residuals and a note on the solver used."""

    if relative and np.any(y == 0.0):
        raise ValueError("relative error needs non-zero observed values")
    weight = 1.0 / np.abs(y) if relative else np.ones_like(y)
    residual = lambda p: (model(x, p) - y) * weight
    lo, hi = (np.asarray(b, dtype=float) for b in bounds)

    def inside(p):
        return bool(np.all(p >= lo) and np.all(p <= hi))

    if algorithm == fitting.SIMPLEX:
        sol = minimize(
            lambda p: float(residual(p) @ residual(p)), np.clip(p0, lo, hi), method="Nelder-Mead",
            bounds=list(zip(lo, hi)), options={"maxiter": 40000, "xatol": 1e-12, "fatol": 1e-14},
        )
        return sol.x, residual(sol.x), "Simplex (Nelder-Mead)"
    if algorithm != fitting.LEVENBERG_MARQUARDT:
        raise ValueError(f"unknown algorithm {algorithm!r}")
    sol = least_squares(residual, p0, method="lm")
    if inside(sol.x):
        return sol.x, sol.fun, "Levenberg-Marquardt"
    sol = least_squares(residual, np.clip(p0, lo + 1e-9, hi - 1e-9), method="trf", bounds=(lo, hi), xtol=1e-14, ftol=1e-14, gtol=1e-14)
    return sol.x, sol.fun, "Levenberg-Marquardt hit a physical bound: bounded trust-region solution"


# ------------------------------------------------------------- the models (one per fit)

#: spec 041: why a fit has no statistics for a prediction interval (fixed texts, translated by the window)
TOO_FEW_POINTS = "Not enough points for a prediction interval: there must be more points than fitted parameters."
ILL_CONDITIONED = "The data do not determine the fitted parameters well enough for a prediction interval."


def _mc_principal(x: np.ndarray, p: np.ndarray) -> np.ndarray:
    phi = np.radians(p[1])
    return 2.0 * p[0] * np.cos(phi) / (1.0 - np.sin(phi)) + (1.0 + np.sin(phi)) / (1.0 - np.sin(phi)) * x


def _ghb_direct_model(sigci: float, a_fixed: float | None):
    """Hoek, Carranza-Torres & Corkum (2002), eq. 1: sigma1 = sigma3 + sigci (mb sigma3 / sigci + s) ** a (MPa).

    Parameters [mb, s, a], or [mb, s] with a = ``a_fixed``.
    """

    def model(xx, p):
        a = a_fixed if a_fixed is not None else p[2]
        return xx + sigci * np.maximum(p[0] * xx / sigci + p[1], 0.0) ** a

    return model


def _ghb_gsi_mi_model(sigci: float, d: float):
    """GHB of Hoek et al. (2002), eqs. 1 and 3-5, with GSI and mi free and sigci, D fixed (MPa)."""

    def model(xx, p):
        mb, s_, a = hoek_brown_constants(HbInput(sigci=sigci, gsi=float(np.clip(p[0], 1.0, 100.0)),
                                                 mi=max(float(p[1]), 1e-6), disturbance=d))
        return xx + sigci * np.maximum(mb * xx / sigci + s_, 0.0) ** a

    return model


def _barton_bandis_model(phi_b_deg: float):
    """Barton and Choubey (1977): tau = sigma_n tan(phi_b + JRC log10(JCS / sigma_n)), JRC and JCS free (MPa)."""

    phi_b = math.radians(phi_b_deg)
    return lambda xx, p: xx * np.tan(phi_b + np.radians(p[0] * np.log10(np.maximum(p[1], 1e-12) / xx)))


#: spec 041: every fit, its parameter names (fit space: MPa, deg) and its model from the fixed values
FITS: dict[str, tuple[tuple[str, ...], Callable[[dict], Callable]]] = {
    "mohr_coulomb_triaxial": (("c", "phi"), lambda f: _mc_principal),
    "mohr_coulomb_direct": (("c", "phi"), lambda f: (lambda xx, p: p[0] + xx * np.tan(np.radians(p[1])))),
    "ghb_lab": (("sigci", "mi"), lambda f: (lambda xx, p: xx + p[0] * np.sqrt(np.maximum(p[1] * xx / p[0] + 1.0, 0.0)))),
    "ghb_mass_gsi_mi": (("gsi", "mi"), lambda f: _ghb_gsi_mi_model(f["sigci_mpa"], f["disturbance"])),
    "ghb_mass_mb_s_a": (("mb", "s", "a"), lambda f: _ghb_direct_model(f["sigci_mpa"], None)),
    "ghb_mass_mb_s": (("mb", "s"), lambda f: _ghb_direct_model(f["sigci_mpa"], 0.5)),
    "power_curve": (("a", "b", "d"), lambda f: (lambda xx, p: p[0] * np.maximum(xx + p[2], 0.0) ** p[1])),
    "barton_bandis": (("jrc", "jcs"), lambda f: _barton_bandis_model(f["phi_b_deg"])),
}


def model_for(fit: str, fixed: dict) -> Callable[[np.ndarray, np.ndarray], np.ndarray]:
    """The model of ``fit`` (a key of FITS) with its fixed values: sigma1 or tau from sigma3 or sigma_n (MPa)."""

    return FITS[fit][1](fixed)


def _jacobian(model, x: np.ndarray, p: np.ndarray, free: list[int]) -> np.ndarray:
    """d model / d p over the free parameters, central differences (any algorithm: none gives its own)."""

    out = np.empty((len(x), len(free)))
    for k, i in enumerate(free):
        h = 1e-6 * max(abs(p[i]), 1e-8)
        up, down = p.copy(), p.copy()
        up[i] += h
        down[i] -= h
        out[:, k] = (model(x, up) - model(x, down)) / (2.0 * h)
    return out


def fit_statistics(model, x, y, p, names, bounds=None, relative: bool = False) -> dict:
    """Least-squares statistics of a fit for its prediction interval (spec 041 RF-4, RF-7).

    Seber and Wild (1989), section 5.1; Draper and Smith (1998): s^2 =
    SSR / (n - p) and covariance s^2 (J^T J)^-1, J the Jacobian of the
    (weighted) residuals at the optimum. With relative error the residuals
    are weighted by 1/|y| (as the fit). A parameter at one of its ``bounds``
    is held fixed (the delta method does not hold at a limit). No
    covariance with no more points than fitted parameters, or when J^T J is
    singular for the precision of the numbers; ``reason`` says why.
    """

    x, y, p = (np.asarray(v, dtype=float) for v in (x, y, p))
    weight = 1.0 / np.abs(y) if relative else np.ones_like(y)
    residual = (model(x, p) - y) * weight
    ssr = float(residual @ residual)
    at_bound: list[int] = []
    if bounds is not None:
        lo, hi = (np.asarray(b, dtype=float) for b in bounds)
        for i, value in enumerate(p):
            tol = 1e-9 * max(1.0, abs(value))
            if value - lo[i] <= tol or hi[i] - value <= tol:
                at_bound.append(i)
    free = [i for i in range(len(p)) if i not in at_bound]
    n = len(x)
    dof = n - len(free)
    stats = {"parameters": list(names), "values": [float(v) for v in p], "free": [names[i] for i in free],
             "at_bound": [names[i] for i in at_bound], "n_points": n, "dof": dof,
             "residual_variance": ssr / dof if dof > 0 else None, "relative": bool(relative),
             "covariance": None, "reason": None}
    if n <= len(names):
        stats["reason"] = TOO_FEW_POINTS  # the counts are n_points and parameters
        return stats
    if not free:
        stats["covariance"] = []
        return stats
    jac = _jacobian(model, x, p, free) * weight[:, None]
    jtj = jac.T @ jac
    # conditioning of the scaled columns: parameters of very different size (sigci in MPa
    # and mi, or the 636 and 2e-4 of NIST's Misra1c) are not a singular problem
    norms = np.sqrt(np.diag(jtj)) if np.all(np.isfinite(jtj)) else np.zeros(len(free))
    if not np.all(norms > 0.0) or np.linalg.cond(jtj / np.outer(norms, norms)) > 1e12:
        stats["reason"] = ILL_CONDITIONED
        return stats
    stats["covariance"] = (stats["residual_variance"] * np.linalg.inv(jtj)).tolist()
    return stats


def _result(criterion, parameters, fitted, kind, note, *, fit, fixed, p, bounds, x, y, relative) -> CalibrationResult:
    """The calibration result, with the statistics of the fit (spec 041) and its residuals."""

    names = FITS[fit][0]
    model = model_for(fit, fixed)
    weight = 1.0 / np.abs(y) if relative else np.ones_like(y)
    residual = (model(x, np.asarray(p, dtype=float)) - y) * weight
    ssr = float(residual @ residual)
    result = CalibrationResult(criterion, parameters, fitted, kind, len(residual), ssr, math.sqrt(ssr / len(residual)),
                               note, residual)
    result.fit, result.fixed = fit, dict(fixed)
    result.statistics = fit_statistics(model, x, y, p, names, bounds, relative)
    return result


# ------------------------------------------------------------- fits


def _mohr_coulomb(kind, x, y, s: CalibrationSettings) -> CalibrationResult:
    relative = s.error_type == "Relative"
    fit = "mohr_coulomb_triaxial" if kind == fitting.TRIAXIAL else "mohr_coulomb_direct"
    model = model_for(fit, {})
    bounds = ([0.0, 1e-6], [np.inf, 89.9])
    if s.algorithm == fitting.LINEAR:
        weight = 1.0 / np.abs(y) if relative else None
        if relative and np.any(y == 0.0):
            raise ValueError("relative error needs non-zero observed values")
        slope, intercept = np.polyfit(x, y, 1, w=weight)
        if kind == fitting.TRIAXIAL:
            if intercept <= 0 or slope <= 1.0:
                raise ValueError("data does not define a valid Mohr-Coulomb envelope")
            phi = math.degrees(math.asin((slope - 1.0) / (slope + 1.0)))
            c = intercept / (2.0 * math.sqrt(slope))
        else:
            if slope <= 0.0:
                raise ValueError("data does not define a valid Mohr-Coulomb envelope")
            phi, c = math.degrees(math.atan(slope)), intercept
        p = np.array([c, phi])
        note = "Linear Regression"
    else:
        p, _, note = _solve(model, [max(float(np.min(y)) * 0.1, 1e-3), 30.0], bounds, x, y, s.algorithm, relative)
    c, phi = float(p[0]), float(p[1])
    params = {"peak_cohesion": c * 1000.0, "peak_friction": phi, "residual_cohesion": c * 1000.0, "residual_friction": phi}
    return _result("mohr_coulomb", params, {"cohesion_mpa": c, "friction_deg": phi}, kind, note,
                   fit=fit, fixed={}, p=p, bounds=bounds, x=x, y=y, relative=relative)


def _hoek_brown_lab(x, y, s: CalibrationSettings) -> CalibrationResult:
    """Lab data: intact rock (GSI = 100, D = 0 -> mb = mi, s = 1, a = 0.5)."""

    relative = s.error_type == "Relative"
    model = model_for("ghb_lab", {})
    bounds = ([1e-6, 1e-6], [np.inf, np.inf])
    if s.algorithm == fitting.LINEAR:
        if relative:
            raise ValueError("Linear Regression fits Hoek-Brown in a transformed space; use Levenberg-Marquardt or Simplex for relative error")
        res = fitting.fit_hb_intact_triaxial(x, y, fitting.LINEAR)
        p = np.array([res.parameters["sigci_mpa"], res.parameters["mi"]])
        note = "Linear Regression (Hoek, PRE ch. 11)"
    else:
        try:
            start = fitting.fit_hb_intact_triaxial(x, y, fitting.LINEAR)
            p0 = [start.parameters["sigci_mpa"], start.parameters["mi"]]
        except ValueError:
            p0 = [max(float(np.max(y - x)), 1.0), 10.0]
        p0 = [max(p0[0], 1e-3), max(p0[1], 1e-3)]
        p, _, note = _solve(model, p0, bounds, x, y, s.algorithm, relative)
    sigci, mi = float(p[0]), float(p[1])
    params = {"sigci": sigci * 1000.0, "mi": mi, "gsi": 100.0, "d": 0.0, "mi_residual": mi, "gsi_residual": 100.0, "d_residual": 0.0}
    return _result("generalized_hoek_brown", params, {"sigci_mpa": sigci, "mi": mi}, fitting.TRIAXIAL, note,
                   fit="ghb_lab", fixed={}, p=p, bounds=bounds, x=x, y=y, relative=relative)


def _hoek_brown_mass(x, y, s: CalibrationSettings) -> CalibrationResult:
    """Rock mass data: GSI and mi with sigci and D fixed (GHB 2002 model), or mb, s, a (spec 041)."""

    if s.rock_mass_fit not in ROCK_MASS_FITS:
        raise ValueError(f"unknown rock mass fit {s.rock_mass_fit!r}; expected one of {sorted(ROCK_MASS_FITS)}")
    if s.rock_mass_fit != "gsi_mi":
        return _hoek_brown_mass_direct(x, y, s)
    if s.algorithm == fitting.LINEAR:
        raise ValueError("Linear Regression is not available for rock mass data (as in the earlier reference program)")
    sigci = s.sigci_kpa / 1000.0
    if sigci <= 0:
        raise ValueError("sigci must be positive")
    d = s.disturbance
    fixed = {"sigci_mpa": sigci, "disturbance": d}
    bounds = ([1.0, 1e-3], [100.0, 100.0])
    relative = s.error_type == "Relative"
    p, _, note = _solve(model_for("ghb_mass_gsi_mi", fixed), [50.0, 10.0], bounds, x, y, s.algorithm, relative)
    gsi, mi = float(p[0]), float(p[1])
    params = {"sigci": s.sigci_kpa, "gsi": gsi, "mi": mi, "d": d, "gsi_residual": gsi, "mi_residual": mi, "d_residual": d}
    return _result("generalized_hoek_brown", params, {"gsi": gsi, "mi": mi, "sigci_mpa": sigci, "disturbance": d},
                   fitting.TRIAXIAL, note, fit="ghb_mass_gsi_mi", fixed=fixed, p=p, bounds=bounds, x=x, y=y, relative=relative)


def _hoek_brown_mass_direct(x, y, s: CalibrationSettings) -> CalibrationResult:
    """Rock mass data: mb, s and a (or mb and s with a = 0.5), sigci fixed (spec 041 RF-1 to RF-3).

    The limits are those of the form (hoek_brown.constants_problems, Hoek et
    al. 2002, eqs. 3-5): mb > 0, 0 <= s <= 1, 0.5 <= a <= A_MAX; outside
    them the fit is redone bounded, as every calibration (spec 014). The
    start is the constants of the GSI-and-mi fit of the same points, which
    converges well; if it fails, a plain start. D takes no part: mb, s and
    a are the strength directly.
    """

    if s.algorithm == fitting.LINEAR:
        raise ValueError("Linear Regression is not available for rock mass data (as in the earlier reference program)")
    sigci = s.sigci_kpa / 1000.0
    if sigci <= 0:
        raise ValueError("sigci must be positive")
    fix_a = s.rock_mass_fit == "mb_s"
    try:
        start = _hoek_brown_mass(x, y, CalibrationSettings(
            strength_type=s.strength_type, algorithm=s.algorithm, error_type=s.error_type, data_type=s.data_type,
            sigci_kpa=s.sigci_kpa, disturbance=0.0, rock_mass_fit="gsi_mi"))
        mb0, s0, a0 = hoek_brown_constants(HbInput(sigci=sigci, gsi=start.parameters["gsi"], mi=start.parameters["mi"]))
    except ValueError:
        mb0, s0, a0 = 1.0, 0.01, 0.5
    if fix_a:
        fit, p0, bounds = "ghb_mass_mb_s", [mb0, s0], ([1e-9, 0.0], [np.inf, 1.0])
    else:
        fit, p0, bounds = "ghb_mass_mb_s_a", [mb0, s0, min(max(a0, 0.5), A_MAX)], ([1e-9, 0.0, 0.5], [np.inf, 1.0, A_MAX])
    fixed = {"sigci_mpa": sigci}
    relative = s.error_type == "Relative"
    p, _, note = _solve(model_for(fit, fixed), p0, bounds, x, y, s.algorithm, relative)
    mb, s_ = float(p[0]), float(p[1])
    a = 0.5 if fix_a else float(p[2])
    params = {"sigci": s.sigci_kpa, "define_by": DEFINE_BY[1], "mb": mb, "s": s_, "a": a,
              "mb_residual": mb, "s_residual": s_, "a_residual": a, "erm": 0.0}
    return _result("generalized_hoek_brown", params, {"mb": mb, "s": s_, "a": a, "sigci_mpa": sigci},
                   fitting.TRIAXIAL, note, fit=fit, fixed=fixed, p=p, bounds=bounds, x=x, y=y, relative=relative)


def _power_curve(x, y, s: CalibrationSettings) -> CalibrationResult:
    if s.algorithm == fitting.LINEAR:
        raise ValueError("Linear Regression is only available for Mohr-Coulomb and intact Hoek-Brown (as in the earlier reference program)")
    bounds = ([1e-9, 1e-6, 0.0], [np.inf, 10.0, np.inf])
    relative = s.error_type == "Relative"
    p, _, note = _solve(model_for("power_curve", {}), [0.8, 0.8, 0.01], bounds, x, y, s.algorithm, relative)
    a, b, d = (float(v) for v in p)
    a_kpa = power_curve_a_to_kpa(a, b)  # spec 026: the form holds a with stresses in kPa
    params = {"a": a_kpa, "b": b, "d": d * 1000.0, "residual_a": a_kpa, "residual_b": b, "residual_d": d * 1000.0}
    return _result("power_curve", params, {"a": a, "b": b, "d_mpa": d}, fitting.DIRECT, note,
                   fit="power_curve", fixed={}, p=p, bounds=bounds, x=x, y=y, relative=relative)


def _barton_bandis(x, y, s: CalibrationSettings) -> CalibrationResult:
    if s.algorithm == fitting.LINEAR:
        raise ValueError("Linear Regression is only available for Mohr-Coulomb and intact Hoek-Brown (as in the earlier reference program)")
    if np.any(x <= 0):
        raise ValueError("Barton-Bandis requires positive normal stress")
    fixed = {"phi_b_deg": s.phi_b_deg}
    p0 = [10.0, max(float(np.max(x)) * 10.0, 1.0)]
    bounds = ([0.0, float(np.max(x))], [20.0, np.inf])
    relative = s.error_type == "Relative"
    p, _, note = _solve(model_for("barton_bandis", fixed), p0, bounds, x, y, s.algorithm, relative)
    jrc, jcs = float(p[0]), float(p[1])
    params = {"phi_r": s.phi_b_deg, "jrc": jrc, "jcs": jcs * 1000.0}
    return _result("barton_bandis", params, {"jrc": jrc, "jcs_mpa": jcs, "phi_b_deg": s.phi_b_deg}, fitting.DIRECT, note,
                   fit="barton_bandis", fixed=fixed, p=p, bounds=bounds, x=x, y=y, relative=relative)


COMPATIBLE = {
    "mohr_coulomb": (fitting.TRIAXIAL, fitting.DIRECT),
    "generalized_hoek_brown": (fitting.TRIAXIAL,),
    "power_curve": (fitting.DIRECT,),
    "barton_bandis": (fitting.DIRECT,),
}


def calibrate(states: Iterable[FailureState], settings: CalibrationSettings) -> CalibrationResult:
    kind, x, y = collect_points(states)
    st = settings.strength_type
    if kind not in COMPATIBLE.get(st, ()):
        raise ValueError(f"{STRENGTH_TYPES.get(st, st)} cannot be calibrated against {'direct shear' if kind == fitting.DIRECT else 'triaxial'} data")
    if kind == fitting.TRIAXIAL and np.any(x > y):
        raise ValueError("triaxial data with sigma3 > sigma1 is not valid")
    minimum = {"mohr_coulomb": 2, "generalized_hoek_brown": 2, "power_curve": 3, "barton_bandis": 2}[st]
    if len(x) < minimum:
        raise ValueError(f"at least {minimum} data points are required")
    if st == "mohr_coulomb":
        return _mohr_coulomb(kind, x, y, settings)
    if st == "generalized_hoek_brown":
        if settings.data_type == "Rock Mass Data":
            return _hoek_brown_mass(x, y, settings)
        return _hoek_brown_lab(x, y, settings)
    if st == "power_curve":
        return _power_curve(x, y, settings)
    return _barton_bandis(x, y, settings)

# ------------------------------------------------------------- prediction interval (spec 041)

#: spec 041 RF-8: the level of the prediction interval, in %
LEVEL_RANGE = (50.0, 99.9)
LEVEL_REASON = "The prediction interval level must be between 50 and 99.9 %."


def check_level(level: float) -> float:
    """``level`` if it is a valid prediction interval level (RF-8); else ValueError with the valid range."""

    level = float(level)
    if not (math.isfinite(level) and LEVEL_RANGE[0] <= level <= LEVEL_RANGE[1]):
        raise ValueError(LEVEL_REASON)
    return level


def calibration_record(result: CalibrationResult, level: float | None = None, states: Iterable[str] = (),
                       algorithm: str = "", error_type: str = "") -> dict:
    """What a calibrated material keeps of its fit (spec 041; the "calibration" key of .ogrdata, spec 011).

    Fit-space units (MPa, deg). ``level`` None: calibrated without a
    prediction interval (still read-only).
    """

    stats = result.statistics
    return {
        "fit": result.fit,
        "data_kind": result.data_kind,
        "error_type": error_type or ("Relative" if stats.get("relative") else "Absolute"),
        "algorithm": algorithm,
        "fixed": dict(result.fixed),
        "parameters": list(stats["parameters"]),
        "values": list(stats["values"]),
        "free": list(stats["free"]),
        "at_bound": list(stats["at_bound"]),
        "covariance": stats["covariance"],
        "residual_variance": stats["residual_variance"],
        "dof": stats["dof"],
        "n_points": stats["n_points"],
        "relative": bool(stats.get("relative")),
        "reason": stats["reason"],
        "states": list(states),
        "level": None if level is None else check_level(level),
    }


def band_reason(record: dict) -> str | None:
    """Why a calibration has no prediction band (RF-7), or None when it has one."""

    if record.get("level") is None:
        return "No prediction interval was asked for."
    return record.get("reason")


def prediction_band(record: dict, x) -> tuple[np.ndarray, np.ndarray]:
    """Lower and upper prediction limits at ``x`` (fit space, MPa) at the record's level (spec 041 RF-4).

    Delta method (Seber and Wild 1989, section 5.1; Draper and Smith 1998;
    NIST/SEMATECH e-Handbook, 4.5.1.2): y0 +- t(1 - alpha/2; n - p) * sqrt(s^2
    w0 + g0' C g0), with C the covariance of the free parameters, g0 the
    gradient of the model at x and w0 = 1 (absolute error) or y0^2 (relative
    error: residuals weighted by 1/|y|). Exact for a model linear in its
    parameters (Mohr-Coulomb in direct shear), an approximation otherwise.
    """

    from scipy import stats as st

    reason = band_reason(record)
    if reason is not None:
        raise ValueError(reason)
    x = np.atleast_1d(np.asarray(x, dtype=float))
    model = model_for(record["fit"], record["fixed"])
    p = np.asarray(record["values"], dtype=float)
    names = record["parameters"]
    free = [names.index(n) for n in record["free"]]
    centre = model(x, p)
    variance_f = np.zeros_like(x)
    if free:
        grad = _jacobian(model, x, p, free)
        cov = np.asarray(record["covariance"], dtype=float)
        variance_f = np.einsum("ij,jk,ik->i", grad, cov, grad)
    s2 = float(record["residual_variance"])
    variance_new = s2 * (centre**2 if record.get("relative") else 1.0)
    level = float(record["level"])
    half = st.t.ppf(0.5 + level / 200.0, record["dof"]) * np.sqrt(variance_new + variance_f)
    return centre - half, centre + half


def material_band(material) -> dict | None:
    """The prediction band a calibrated material draws (spec 041 RF-5, RF-6), or None.

    In the space of its data only: "principal" (sigma3, sigma1) for a
    triaxial calibration, "shear" (sigma_n, tau) for direct shear; over the
    abscissae of the material's envelope, MPa. The window and the API's
    graph views draw this same band.
    """

    from . import criteria_envelopes as ce

    record = getattr(material, "calibration", None)
    if record is None or band_reason(record) is not None:
        return None
    try:
        p_curve, s_curve = ce.envelopes(material.criterion, material.parameters, material.sig3max_mpa)
    except (ValueError, ZeroDivisionError, FloatingPointError):
        return None
    triaxial = record.get("data_kind") == fitting.TRIAXIAL
    curve = p_curve if triaxial else s_curve
    if curve is None:
        return None
    x = np.asarray(curve[0], dtype=float)
    try:
        lower, upper = prediction_band(record, x)
    except ValueError:
        return None
    ok = np.isfinite(lower) & np.isfinite(upper)
    return {"space": "principal" if triaxial else "shear", "level": float(record["level"]),
            "x": x[ok], "lower": lower[ok], "upper": upper[ok]}

