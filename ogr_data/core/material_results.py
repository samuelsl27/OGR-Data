"""Derived results of a material, shared by the window and the API (spec 019).

These lived in the main window (spec 009 sigma3max by application, the
Generalized Hoek-Brown "Computed" values copied to the clipboard, the
equivalent / best-fit MC overlay, applying a fit to the form). They are
moved here so that the window, the operations layer (``ogr_data.api``)
and the MCP server compute them with the SAME functions (spec 019:
"mismas funciones de núcleo, sin duplicar lógica").

Units: registry parameters in kPa and degrees; results in MPa (core
convention); unit weight in MN/m3, depth in m.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping, Union

from . import application
from . import hoek_brown
from . import criteria_envelopes as ce
from . import samplers
from .hoek_brown import HbInput, HbResult, ModulusMethod, compute, equivalent_mc, global_strength, tensile_strength
from .models import MODULUS_METHODS
from .units import power_curve_a_to_kpa

Params = Mapping[str, Union[float, bool, str, list]]

HB_FAMILY = application.HOEK_BROWN_FAMILY  # spec 031: defined once, in core.application
DEFAULT_EI_KPA = 12000000.0

# spec 032: the two kinds of Mohr-Coulomb fit and the criteria that have one
EQUIVALENT = "equivalent"  # Hoek, Carranza-Torres & Corkum (2002), eqs. 12-13
BEST_FIT = "best_fit"  # least squares over the shear curve of the range
BEST_FIT_CRITERIA = ("power_curve", "barton_bandis")
FIT_CRITERIA = HB_FAMILY + BEST_FIT_CRITERIA

#: spec 032 RF-12: why a material has no Mohr-Coulomb fit (fixed texts, so the window can translate them)
NO_FIT_REASONS = {
    "criterion": "No Mohr-Coulomb fit for this criterion: only Hoek-Brown, Generalized Hoek-Brown, Power Curve and "
                 "Barton-Bandis have one.",
    "inputs": "No Mohr-Coulomb fit: correct the values marked in the parameters.",
    "envelope": "No Mohr-Coulomb fit: these parameters give no envelope.",
}


@dataclass(frozen=True)
class McFit:
    """Mohr-Coulomb fit of a curved criterion over its stress range (MPa, degrees; spec 032).

    ``kind`` is EQUIVALENT or BEST_FIT. ``variable`` is the stress the range
    is given in: "sigma3" (Hoek-Brown family, from sigt to sig3max) or
    "sigma_n" (the ends of the shear curve the line was fitted to).
    """

    cohesion_mpa: float
    friction_deg: float
    kind: str
    variable: str
    low_mpa: float
    high_mpa: float


def modulus_method(params: Params) -> ModulusMethod:
    """Erm method chosen in the GHB form (ORMAS labels, spec 022)."""

    label = params.get("modulus_method", MODULUS_METHODS[0])
    index = MODULUS_METHODS.index(label) if label in MODULUS_METHODS else 0
    return list(ModulusMethod)[index]


def ghb_input(params: Params, sig3max_mpa: float) -> HbInput:
    """Generalized Hoek-Brown input (MPa) from the registry parameters (kPa).

    With "mb, s, a" (spec 028) only sigci and sig3max of it are used: GSI,
    mi and D take neutral values, whatever the unused fields hold.
    """

    if hoek_brown.is_direct(params):
        return HbInput(sigci=float(params["sigci"]) / 1000.0, gsi=50.0, mi=10.0, disturbance=0.0, sig3max=sig3max_mpa)
    return HbInput(
        sigci=float(params["sigci"]) / 1000.0,
        gsi=float(params["gsi"]),
        mi=float(params["mi"]),
        disturbance=float(params["d"]),
        ei=float(params.get("ei", DEFAULT_EI_KPA)) / 1000.0,
        sig3max=sig3max_mpa,
    )


def ghb_result(params: Params, sig3max_mpa: float) -> HbResult:
    """Every GHB result of a material, from the single source of mb, s and a (spec 028)."""

    constants = hoek_brown.ghb_constants(params)
    inp = ghb_input(params, sig3max_mpa)
    if hoek_brown.is_direct(params):
        # spec 028 RF-6: the Erm methods need GSI and D; Erm is the value typed (0 = not given)
        erm_kpa = float(params.get("erm", 0.0))
        return compute(inp, modulus_method(params), constants, erm_kpa / 1000.0 if erm_kpa > 0.0 else None)
    return compute(inp, modulus_method(params), constants)


def hb_terms(criterion: str, params: Params, sig3max_mpa: float, residual: bool = False) -> tuple[float, float, float, float]:
    """(sigci_mpa, mb, s, a) of a Hoek-Brown criterion; classic HB is a = 0.5.

    ``residual`` gives the residual constants (the peak ones while "Set
    Residual to Peak" is on), for the residual fit of spec 032.
    """

    if criterion == "generalized_hoek_brown":
        k = hoek_brown.ghb_constants(params, residual=residual)  # spec 028: single source
        return float(params["sigci"]) / 1000.0, k.mb, k.s, k.a
    if criterion == "hoek_brown":
        own = residual and not bool(params.get("set_residual_to_peak", True))
        mb, s = ("residual_mb", "residual_s") if own else ("mb", "s")
        return float(params["compressive_strength"]) / 1000.0, float(params[mb]), float(params[s]), 0.5
    raise ValueError(f"{criterion} is not a Hoek-Brown criterion")


def rock_mass_strength_mpa(criterion: str, params: Params, sig3max_mpa: float) -> float | None:
    """Global rock mass strength sigcm (MPa), for HB-family criteria only."""

    if criterion == "generalized_hoek_brown":
        return ghb_result(params, sig3max_mpa).sigcm
    if criterion == "hoek_brown":
        sigci, mb, s, a = hb_terms(criterion, params, sig3max_mpa)
        inp = HbInput(sigci=sigci, gsi=50.0, mi=10.0, disturbance=0.0, sig3max=sig3max_mpa)
        return global_strength(inp, mb, s, a)
    return None


def application_sig3max(criterion: str, params: Params, mode: str, unit_weight_mn_m3: float, depth_m: float,
                        sig3max_mpa: float) -> float | None:
    """sigma3max (MPa) from the application (specs 009, 031), or None when it gives none.

    General: sigci / 4 (the range of eq. 17 of Hoek et al. 2002). Tunnel and
    slope: eqs. 18 and 19 of the same paper, from sigcm. None for Custom, for
    criteria outside the Hoek-Brown family, and when the inputs are not
    valid (spec 030 ranges, unit weight or depth not positive): the caller
    then keeps its last sigma3max (spec 031 RF-16).
    """

    if mode == application.CUSTOM or not application.available(mode, criterion):
        return None
    if criterion == "generalized_hoek_brown" and hoek_brown.ghb_problems(params):
        return None
    sigci = hb_terms(criterion, params, sig3max_mpa)[0]
    if not (math.isfinite(sigci) and sigci > 0.0):
        return None
    if mode == application.GENERAL:
        return application.sig3max_general(sigci)
    if application.input_problems(unit_weight_mn_m3 * 1000.0, depth_m):
        return None
    sigcm = rock_mass_strength_mpa(criterion, params, sig3max_mpa)
    if sigcm is None or not sigcm > 0.0:
        return None
    if mode == application.TUNNEL:
        return application.sig3max_tunnel(sigcm, unit_weight_mn_m3, depth_m)
    if mode == application.SLOPE:
        return application.sig3max_slope(sigcm, unit_weight_mn_m3, depth_m)
    raise ValueError(f"unknown application mode {mode!r}")


def apply_application(material) -> float | None:
    """Set the material's sigma3max from its application; returns it, or None (the last one is kept).

    One function for the operations layer, the report and the factories
    (spec 031 RF-17); the window does the same on its form.
    """

    app = material.application
    value = application_sig3max(material.criterion, material.parameters, app.mode, app.unit_weight, app.depth,
                                material.sig3max_mpa)
    if value is not None:
        material.sig3max_mpa = value
    return value


def ghb_computed(criterion: str, params: Params, sig3max_mpa: float) -> dict[str, float]:
    """GHB computed values of the clipboard contract (empty for other criteria)."""

    if criterion != "generalized_hoek_brown":
        return {}
    r = ghb_result(params, sig3max_mpa)
    out = {
        "mb": r.mb,
        "s": r.s,
        "a": r.a,
        "sigt_mpa": r.sigt,
        "sigc_mpa": r.sigc,
        "sigcm_mpa": r.sigcm,
        "c_mpa": r.mc.cohesion,
        "phi_deg": r.mc.friction_deg,
    }
    if r.erm is not None:  # spec 005 note (spec 028): no Erm, no erm_mpa
        out["erm_mpa"] = r.erm
    return out


def mc_fit(criterion: str, params: Params, sig3max_mpa: float, residual: bool = False, shear_curve=None) -> McFit | None:
    """The Mohr-Coulomb fit of a material over its stress range, or None if its criterion has none (spec 032).

    Hoek-Brown family: the equivalent c and phi of Hoek, Carranza-Torres &
    Corkum (2002), eqs. 12 and 13, over sigt < sigma3 < sig3max (sigt of
    eq. 7). Power Curve and Barton-Bandis: the least-squares line through
    the shear curve of the range (``samplers.best_fit_mc``; no published
    source, as in the earlier reference program).

    ``residual``: the fit of the residual constants over the same range;
    None for the least-squares criteria, whose residual fields enter no
    calculation (spec 026). ``shear_curve``: the curve already drawn, to
    fit that one. The single source of c and phi for the results, the
    report, the overlay and the equivalent material (RF-18).
    """

    if criterion in HB_FAMILY:
        sigci, mb, s, a = hb_terms(criterion, params, sig3max_mpa, residual)
        # closed form over sigt < sigma3 < sig3max; only sigci and sig3max of
        # the input are used by the formulation
        inp = HbInput(sigci=sigci, gsi=50.0, mi=10.0, disturbance=0.0, sig3max=sig3max_mpa)
        mc = equivalent_mc(inp, mb, s, a)
        return McFit(mc.cohesion, mc.friction_deg, EQUIVALENT, "sigma3", tensile_strength(inp, mb, s), float(sig3max_mpa))
    if criterion in BEST_FIT_CRITERIA:
        if residual:
            return None
        curve = shear_curve if shear_curve is not None else ce.shear_curve(criterion, params, sig3max_mpa)
        if curve is None:
            return None
        fit = samplers.best_fit_mc(*curve)
        return McFit(fit.cohesion_mpa, fit.friction_deg, BEST_FIT, "sigma_n", float(curve[0][0]), float(curve[0][-1]))
    return None


def no_fit_reason(criterion: str, params: Params, sig3max_mpa: float) -> str | None:
    """Why a material has no Mohr-Coulomb fit (a text of NO_FIT_REASONS), or None when it has one (spec 032 RF-12)."""

    if criterion not in FIT_CRITERIA:
        return NO_FIT_REASONS["criterion"]
    if criterion == "generalized_hoek_brown" and hoek_brown.ghb_problems(params):
        return NO_FIT_REASONS["inputs"]  # spec 030: the fields say which
    try:
        fit = mc_fit(criterion, params, sig3max_mpa)
    except (ValueError, ZeroDivisionError, FloatingPointError, OverflowError):
        return NO_FIT_REASONS["envelope"]
    if fit is None or not (math.isfinite(fit.cohesion_mpa) and math.isfinite(fit.friction_deg)):
        return NO_FIT_REASONS["envelope"]
    return None


def overlay_mc(criterion: str, params: Params, sig3max_mpa: float, shear_curve=None) -> samplers.InstantaneousMC | None:
    """The Mohr-Coulomb line drawn over a curved envelope: the fit of :func:`mc_fit`, or None."""

    fit = mc_fit(criterion, params, sig3max_mpa, shear_curve=shear_curve)
    if fit is None:
        return None
    return samplers.InstantaneousMC(fit.cohesion_mpa, fit.friction_deg, 0.0, 0.0, 0.0)


def computed(criterion: str, params: Params, sig3max_mpa: float) -> dict[str, float]:
    """All derived values of a material, as the Computed panel (MPa, degrees).

    GHB: the clipboard values. Classic HB: sigcm and the equivalent MC.
    Power Curve and Barton-Bandis: the best-fit MC over the range.
    """

    if criterion == "generalized_hoek_brown":
        return ghb_computed(criterion, params, sig3max_mpa)
    if criterion == "hoek_brown":
        mc = mc_fit(criterion, params, sig3max_mpa)
        return {"sigcm_mpa": rock_mass_strength_mpa(criterion, params, sig3max_mpa), "c_mpa": mc.cohesion_mpa, "phi_deg": mc.friction_deg}
    if criterion in BEST_FIT_CRITERIA:
        mc = mc_fit(criterion, params, sig3max_mpa)
        return {} if mc is None else {"c_mpa": mc.cohesion_mpa, "phi_deg": mc.friction_deg}
    return {}


# Fit parameter -> (criterion of the form, {fit key: (registry field, factor to kPa)}): spec 006.
FIT_TO_FORM: dict[str, tuple[str, dict[str, tuple[str, float]]]] = {
    "mohr_coulomb": ("mohr_coulomb", {"cohesion_mpa": ("peak_cohesion", 1000.0), "friction_deg": ("peak_friction", 1.0)}),
    "hoek_brown": ("hoek_brown", {"sigci_mpa": ("compressive_strength", 1000.0), "mi": ("mb", 1.0)}),
    # the GHB rock-mass fit gives mb and s: it fills classic HB (a = 0.5 there)
    "generalized_hoek_brown": ("hoek_brown", {"mb": ("mb", 1.0), "s": ("s", 1.0)}),
    "barton_bandis": ("barton_bandis", {"jrc": ("jrc", 1.0), "jcs_mpa": ("jcs", 1000.0)}),
    "power_curve": ("power_curve", {"a": ("a", 1.0), "b": ("b", 1.0), "d_mpa": ("d", 1000.0)}),
}


def fit_to_parameters(result) -> tuple[str, dict[str, float]]:
    """(criterion, registry values in kPa/deg) that applying a FitResult writes into the form."""

    target, fields = FIT_TO_FORM[result.criterion]
    values = {field: float(result.parameters[key]) * factor for key, (field, factor) in fields.items() if key in result.parameters}
    if result.criterion == "power_curve" and "a" in values and "b" in values:
        values["a"] = power_curve_a_to_kpa(values["a"], values["b"])  # spec 026: fits run in MPa
    if target == "hoek_brown" and result.criterion == "hoek_brown":
        values["s"] = 1.0  # intact rock
    if target == "barton_bandis" and result.fixed and "phi_b_deg" in result.fixed:
        values["phi_r"] = float(result.fixed["phi_b_deg"])
    return target, values
