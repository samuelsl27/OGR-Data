"""Generalized Hoek-Brown criterion (2002 edition).

Formulas from Hoek, Carranza-Torres & Corkum (2002), validated against
ORMAS V2.0 (see spec 001). Internal stress unit: MPa.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math
from typing import Mapping

import numpy as np


class ModulusMethod(Enum):
    """Empirical rock mass modulus estimation methods."""

    HOEK_DIEDERICHS_2006 = "hoek_diederichs_2006"
    HOEK_DIEDERICHS_2006_SIMPLIFIED = "hoek_diederichs_2006_simplified"
    HOEK_CARRANZA_TORRES_CORKUM_2002 = "hoek_carranza_torres_corkum_2002"


@dataclass(frozen=True)
class HbInput:
    """Inputs of the generalized Hoek-Brown criterion.

    sigci: intact uniaxial compressive strength (MPa)
    gsi: Geological Strength Index
    mi: intact rock material constant
    disturbance: disturbance factor D (0 to 1)
    sig3max: upper bound of the fitting range sigma3 (MPa)
    ei: intact elastic modulus (MPa), used by modulus methods
    """

    sigci: float = 30.0
    gsi: float = 50.0
    mi: float = 10.0
    disturbance: float = 0.0
    sig3max: float = 7.5
    ei: float = 12000.0

    def __post_init__(self) -> None:
        if self.sigci <= 0:
            raise ValueError("sigci must be positive")
        if not 1 <= self.gsi <= 100:
            raise ValueError("gsi must be in [1, 100]")
        if self.mi <= 0:
            raise ValueError("mi must be positive")
        if not 0 <= self.disturbance <= 1:
            raise ValueError("disturbance D must be in [0, 1]")
        if self.sig3max <= 0:
            raise ValueError("sig3max must be positive")


@dataclass(frozen=True)
class McEquivalent:
    """Mohr-Coulomb parameters equivalent to a curved envelope."""

    cohesion: float
    friction_deg: float


@dataclass(frozen=True)
class HbResult:
    """Computed Hoek-Brown rock mass parameters (MPa, degrees)."""

    mb: float
    s: float
    a: float
    sigt: float
    sigc: float
    sigcm: float
    mc: McEquivalent
    erm: float | None  # spec 028 RF-6: None with "mb, s, a" and no Erm typed


@dataclass(frozen=True)
class HbConstants:
    """mb, s and a of the generalized Hoek-Brown criterion (Hoek et al. 2002, eq. 2)."""

    mb: float
    s: float
    a: float


#: spec 028: the two ways of giving mb, s and a ("Define by"; registry options)
DEFINE_BY = ("GSI", "mb, s, a")

#: spec 028 RF-2, RF-3: fields each mode leaves unused, with the reason
_BY_GSI = ("gsi", "mi", "d", "gsi_residual", "mi_residual", "d_residual")
_DIRECT = ("mb", "s", "a", "mb_residual", "s_residual", "a_residual")
INACTIVE_REASONS = {
    "computed": "Computed from GSI, mi and D while Define by is GSI.",
    "erm_computed": "Computed by the Erm method while Define by is GSI.",
    "by_gsi": "Not used while Define by is mb, s, a.",
    "erm_method": "Not used while Define by is mb, s, a: the Erm methods need GSI and D; give Erm by hand.",
}


def is_direct(params: Mapping) -> bool:
    """True when a GHB material gives mb, s and a directly ("Define by" = "mb, s, a", spec 028)."""

    return params.get("define_by", DEFINE_BY[0]) == DEFINE_BY[1]


def ghb_mode_change(params: Mapping, mode: str) -> dict:
    """Parameters to write when "Define by" becomes ``mode`` (spec 028 RF-4, RF-11).

    To "mb, s, a" the first time (no value typed yet: mb = 0, not valid):
    mb, s, a and the residual ones take the values GSI, mi and D give now,
    so the envelope does not move. Otherwise only the mode changes: the
    values typed before stay and come back.
    """

    if mode not in DEFINE_BY:
        raise ValueError(f"Define by is one of {DEFINE_BY}")
    out: dict = {"define_by": mode}
    if mode == DEFINE_BY[1] and not is_direct(params) and float(params.get("mb", 0.0)) <= 0.0:
        peak, res = ghb_constants(params), ghb_constants(params, residual=True)
        out.update({"mb": peak.mb, "s": peak.s, "a": peak.a,
                    "mb_residual": res.mb, "s_residual": res.s, "a_residual": res.a})
    return out


#: spec 030 RF-4, RF-7: why sigci, GSI, mi or D is refused (fixed texts; the ranges of HbInput)
INPUT_REASONS = {
    "sigci": "sigci must be greater than 0.",
    "gsi": "GSI must be between 1 and 100.",
    "mi": "mi must be greater than 0.",
    "d": "D must be between 0 and 1.",
}


def input_problems(sigci: float, gsi: float, mi: float, d: float) -> dict[str, str]:
    """sigci, GSI, mi and D out of the ranges of :class:`HbInput`, each with its reason (spec 030)."""

    ok = {
        "sigci": math.isfinite(sigci) and sigci > 0.0,
        "gsi": math.isfinite(gsi) and 1.0 <= gsi <= 100.0,
        "mi": math.isfinite(mi) and mi > 0.0,
        "d": math.isfinite(d) and 0.0 <= d <= 1.0,
    }
    return {key: INPUT_REASONS[key] for key, good in ok.items() if not good}


def ghb_problems(params: Mapping) -> dict[str, str]:
    """Inputs of a GHB material out of range, by field key, with the reason (specs 028 RF-8, 030 RF-4).

    sigci always; GSI, mi and D with "GSI", mb, s and a with "mb, s, a";
    the residual ones only while they are not set to peak.
    """

    residual = not bool(params.get("set_residual_to_peak", True))
    out: dict[str, str] = {}
    sigci = float(params["sigci"])
    if is_direct(params):
        out.update(constants_problems(float(params["mb"]), float(params["s"]), float(params["a"])))
        if residual:
            res = constants_problems(float(params["mb_residual"]), float(params["s_residual"]), float(params["a_residual"]))
            out.update({f"{key}_residual": reason for key, reason in res.items()})
        if not (math.isfinite(sigci) and sigci > 0.0):
            out["sigci"] = INPUT_REASONS["sigci"]
        return out
    out.update(input_problems(sigci, float(params["gsi"]), float(params["mi"]), float(params["d"])))
    if residual:
        res = input_problems(sigci, float(params["gsi_residual"]), float(params["mi_residual"]), float(params["d_residual"]))
        out.update({f"{key}_residual": reason for key, reason in res.items() if key != "sigci"})
    return out


def ghb_inactive_fields(params: Mapping) -> dict[str, str]:
    """Fields of a GHB material its "Define by" mode does not use, with the reason (spec 028)."""

    if is_direct(params):
        out = {key: INACTIVE_REASONS["by_gsi"] for key in _BY_GSI}
        out.update({key: INACTIVE_REASONS["erm_method"] for key in ("ei", "modulus_method")})
        return out
    out = {key: INACTIVE_REASONS["computed"] for key in _DIRECT}
    out["erm"] = INACTIVE_REASONS["erm_computed"]
    return out


#: a for GSI = 0 in eq. 5 of Hoek et al. (2002); a = 0.5 is GSI = 100
A_MAX = 0.5 + (1.0 - math.exp(-20.0 / 3.0)) / 6.0

#: spec 028 RF-8: why a value is refused (fixed texts, so the window can translate them)
LIMIT_REASONS = {
    "mb": "mb must be greater than 0.",
    "s": "s must be between 0 and 1.",
    "a": "a must be between 0.5 and 0.6665, its range for GSI from 100 to 0 (Hoek et al. 2002, eq. 5).",
}


def constants_problems(mb: float, s: float, a: float) -> dict[str, str]:
    """The values of mb, s and a out of range, each with its reason (spec 028 RF-8).

    Limits from Hoek, Carranza-Torres & Corkum (2002), eqs. 3-5 over
    0 <= GSI <= 100, 0 <= D <= 1: mb > 0, 0 <= s <= 1 and
    0.5 <= a <= 1/2 + (1 - e^(-20/3))/6. An empty dict means all valid;
    nothing is computed otherwise.
    """

    ok = {
        "mb": math.isfinite(mb) and mb > 0.0,
        "s": math.isfinite(s) and 0.0 <= s <= 1.0,
        "a": math.isfinite(a) and 0.5 <= a <= A_MAX,
    }
    return {key: LIMIT_REASONS[key] for key, good in ok.items() if not good}


#: spec 028 RF-6c: why GSI, mi and D cannot be deduced (fixed texts, translated by the window)
EQUIVALENT_REASONS = {
    "a_half": "With a = 0.5 the GSI is 100 and D cannot be deduced from s.",
    "s_zero": "With s = 0 no GSI gives these values.",
    "s_one": "With s = 1 and a above 0.5 no D between 0 and 1 gives these values.",
    "gsi_low": "The equivalent GSI would be below 1.",
    "d_range": "The equivalent D would be outside 0 to 1.",
}


def equivalent_gsi(mb: float, s: float, a: float) -> tuple[float, float, float]:
    """GSI, mi and D that give exactly mb, s and a (spec 028 RF-6b).

    Eqs. 3-5 of Hoek, Carranza-Torres & Corkum (2002) solved backwards:
    GSI from a (eq. 5), D from s and GSI (eq. 4), mi from mb, GSI and D (eq. 3):

        GSI = -15 ln(6 (a - 1/2) + e^(-20/3))
        D   = (9 - (GSI - 100) / ln s) / 3
        mi  = mb / exp((GSI - 100) / (28 - 14 D))

    ValueError with a reason of ``EQUIVALENT_REASONS`` when there is no such
    GSI (>= 1) and D (0 to 1). Near a = 0.5 the GSI is very sensitive to a,
    but the values still give back the same mb, s and a.
    """

    problems = constants_problems(mb, s, a)
    if problems:
        raise ValueError(" ".join(problems.values()))
    if a <= 0.5:
        raise ValueError(EQUIVALENT_REASONS["a_half"])
    if s <= 0.0:
        raise ValueError(EQUIVALENT_REASONS["s_zero"])
    gsi = -15.0 * math.log(6.0 * (a - 0.5) + math.exp(-20.0 / 3.0))
    if s >= 1.0:
        raise ValueError(EQUIVALENT_REASONS["s_one"])
    if gsi < 1.0:
        raise ValueError(EQUIVALENT_REASONS["gsi_low"])
    d = (9.0 - (gsi - 100.0) / math.log(s)) / 3.0
    if not -1e-9 <= d <= 1.0 + 1e-9:
        raise ValueError(EQUIVALENT_REASONS["d_range"])
    d = min(max(d, 0.0), 1.0)  # round-off at the ends
    mi = mb / math.exp((gsi - 100.0) / (28.0 - 14.0 * d))
    return gsi, mi, d


def ghb_equivalent_gsi(params: Mapping) -> dict[str, float]:
    """GSI, mi and D (and the residual ones, unless equal to peak) of a GHB material by mb, s, a.

    The values to write before switching "Define by" to "GSI" (spec 028
    RF-6b); the envelope does not change. ValueError if any set cannot be
    deduced: then nothing is written (RF-6c).
    """

    gsi, mi, d = equivalent_gsi(float(params["mb"]), float(params["s"]), float(params["a"]))
    out = {"gsi": gsi, "mi": mi, "d": d}
    if not bool(params.get("set_residual_to_peak", True)):
        gsi_r, mi_r, d_r = equivalent_gsi(float(params["mb_residual"]), float(params["s_residual"]), float(params["a_residual"]))
        out.update({"gsi_residual": gsi_r, "mi_residual": mi_r, "d_residual": d_r})
    return out


def ghb_constants(params: Mapping, residual: bool = False) -> HbConstants:
    """mb, s and a of a GHB material from its registry parameters (spec 028).

    The single source of the constants: the envelope, the results, the
    report, the clipboard and the test simulation all ask here. ``residual``
    gives the residual set (the peak one while "Set Residual to Peak" is on).

    - "GSI": from GSI, mi and D, Hoek, Carranza-Torres & Corkum (2002), eqs. 3-5.
    - "mb, s, a": the values typed, within the limits of
      :func:`constants_problems` (ValueError with the reasons otherwise).
    """

    use_residual = residual and not bool(params.get("set_residual_to_peak", True))
    if is_direct(params):
        if float(params["sigci"]) <= 0.0:
            raise ValueError("sigci must be positive")
        if use_residual:
            k = HbConstants(float(params["mb_residual"]), float(params["s_residual"]), float(params["a_residual"]))
        else:
            k = HbConstants(float(params["mb"]), float(params["s"]), float(params["a"]))
        problems = constants_problems(k.mb, k.s, k.a)
        if problems:
            raise ValueError(" ".join(problems.values()))
        return k
    if use_residual:
        gsi, mi, d = params["gsi_residual"], params["mi_residual"], params["d_residual"]
    else:
        gsi, mi, d = params["gsi"], params["mi"], params["d"]
    inp = HbInput(sigci=float(params["sigci"]) / 1000.0, gsi=float(gsi), mi=float(mi), disturbance=float(d))
    return HbConstants(*hoek_brown_constants(inp))


def hoek_brown_constants(inp: HbInput) -> tuple[float, float, float]:
    """mb, s and a of the generalized Hoek-Brown criterion (2002)."""

    mb = inp.mi * math.exp((inp.gsi - 100.0) / (28.0 - 14.0 * inp.disturbance))
    s = math.exp((inp.gsi - 100.0) / (9.0 - 3.0 * inp.disturbance))
    a = 0.5 + (math.exp(-inp.gsi / 15.0) - math.exp(-20.0 / 3.0)) / 6.0
    return mb, s, a


def major_principal_stress(inp: HbInput, mb: float, s: float, a: float, sig3: np.ndarray) -> np.ndarray:
    """sigma1 of the Hoek-Brown envelope for the given sigma3 values (MPa)."""

    return sig3 + inp.sigci * (mb * sig3 / inp.sigci + s) ** a


def tensile_strength(inp: HbInput, mb: float, s: float) -> float:
    """Rock mass tensile strength sigt (MPa, negative)."""

    return -s * inp.sigci / mb


def uniaxial_compressive_strength(inp: HbInput, s: float, a: float) -> float:
    """Rock mass uniaxial compressive strength sigc (MPa)."""

    return inp.sigci * s**a


def global_strength(inp: HbInput, mb: float, s: float, a: float) -> float:
    """Global rock mass compressive strength sigcm (MPa)."""

    return (
        inp.sigci
        * ((mb + 4.0 * s - a * (mb - 8.0 * s)) * (mb / 4.0 + s) ** (a - 1.0))
        / (2.0 * (1.0 + a) * (2.0 + a))
    )


def equivalent_mc(inp: HbInput, mb: float, s: float, a: float, points: int = 200) -> McEquivalent:
    """Equivalent Mohr-Coulomb parameters over sigt < sigma3 < sig3max.

    Hoek, Carranza-Torres & Corkum (2002), eqs. 12 and 13, with
    sigma3n = sig3max / sigci:

        X = 6 a mb (s + mb sigma3n)^(a-1)
        sin(phi') = X / (2(1+a)(2+a) + X)                                (12)
        c' = sigci [(1+2a) s + (1-a) mb sigma3n] (s + mb sigma3n)^(a-1)
             / ((1+a)(2+a) sqrt(1 + X / ((1+a)(2+a))))                  (13)

    Validated against ORMAS V2.0 for the Custom (sig3max = 7.5 MPa),
    Tunnel and Slope cases (specs 001 and 009). The earlier form
    c' = sigcm (1 - sin phi') / (2 cos phi') is only valid for
    sig3max = sigci/4, the range of eq. 17 that defines sigcm.
    """

    sig3n = inp.sig3max / inp.sigci
    k = (1.0 + a) * (2.0 + a)
    base = (s + mb * sig3n) ** (a - 1.0)
    x_term = 6.0 * a * mb * base
    sin_phi = x_term / (2.0 * k + x_term)
    friction = math.degrees(math.asin(sin_phi))
    cohesion = (
        inp.sigci * ((1.0 + 2.0 * a) * s + (1.0 - a) * mb * sig3n) * base
        / (k * math.sqrt(1.0 + x_term / k))
    )
    return McEquivalent(cohesion=cohesion, friction_deg=friction)


def rock_mass_modulus(inp: HbInput, method: ModulusMethod = ModulusMethod.HOEK_DIEDERICHS_2006) -> float:
    """Rock mass deformation modulus Erm (MPa).

    - Generalized Hoek & Diederichs (2006): Ei (0.02 + (1-D/2) /
      (1 + e^((60+15D-GSI)/11)))  (Practical Rock Engineering 2023, eq. 22)
    - Simplified Hoek & Diederichs (2006): 100000 (1-D/2) /
      (1 + e^((75+25D-GSI)/11))  (idem, eq. 20; no 0.02 term)
    - Hoek, Carranza-Torres & Corkum (2002), eq. 11: Em (GPa) = (1-D/2)
      sqrt(sigci/100) 10^((GSI-10)/40); for sigci > 100 MPa the square root
      term is 1 (Practical Rock Engineering 2023, rock mass spreadsheet:
      IF(sigci>100, 1000*10^((GSI-10)/40), ...)). Returned in MPa.
    All three agree with ORMAS V2.0 (its code, saved in ORMAS_analisis).
    """

    d = inp.disturbance
    if method is ModulusMethod.HOEK_DIEDERICHS_2006:
        return inp.ei * (0.02 + (1.0 - d / 2.0) / (1.0 + math.exp((60.0 + 15.0 * d - inp.gsi) / 11.0)))
    if method is ModulusMethod.HOEK_DIEDERICHS_2006_SIMPLIFIED:
        return 100000.0 * (1.0 - d / 2.0) / (1.0 + math.exp((75.0 + 25.0 * d - inp.gsi) / 11.0))
    strength_term = math.sqrt(min(inp.sigci, 100.0) / 100.0)
    return 1000.0 * (1.0 - d / 2.0) * strength_term * 10.0 ** ((inp.gsi - 10.0) / 40.0)


#: spec 032 RF-2: the Erm methods that read the intact modulus Ei. Only the
#: generalized equation of Hoek & Diederichs (2006) does; their simplified
#: one and eq. 11 of Hoek et al. (2002) do not (see :func:`rock_mass_modulus`).
METHODS_USING_EI = (ModulusMethod.HOEK_DIEDERICHS_2006,)


def uses_ei(method: ModulusMethod) -> bool:
    """True if the Erm ``method`` reads Ei, so that a change of Ei moves Erm (spec 032 RF-2)."""

    return method in METHODS_USING_EI


def compute(inp: HbInput, method: ModulusMethod = ModulusMethod.HOEK_DIEDERICHS_2006,
            constants: HbConstants | None = None, erm: float | None | str = "method") -> HbResult:
    """Full Hoek-Brown rock mass parameter set.

    ``constants`` already resolved (spec 028) or, if None, from GSI, mi and D
    of ``inp``. ``erm``: "method" computes it by ``method`` from ``inp``;
    a number (MPa) or None is used as it is (spec 028 RF-6, "mb, s, a").
    """

    mb, s, a = (constants.mb, constants.s, constants.a) if constants is not None else hoek_brown_constants(inp)
    return HbResult(
        mb=mb,
        s=s,
        a=a,
        sigt=tensile_strength(inp, mb, s),
        sigc=uniaxial_compressive_strength(inp, s, a),
        sigcm=global_strength(inp, mb, s, a),
        mc=equivalent_mc(inp, mb, s, a),
        erm=rock_mass_modulus(inp, method) if erm == "method" else erm,
    )
