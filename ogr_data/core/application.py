"""sigma3max estimation by application (spec 009): tunnels and slopes.

Hoek, Carranza-Torres & Corkum (2002), section 6, equations 18 and 19:

    tunnels:  sig3max = 0.47 * sigcm * (sigcm / (gamma * H)) ** (-0.94)
    slopes:   sig3max = 0.72 * sigcm * (sigcm / (gamma * H)) ** (-0.91)

where sigcm is the global rock mass strength (paper eq. 17, see
core/hoek_brown.py), gamma the rock mass unit weight (MN/m3) and H the
tunnel depth or slope height (m); gamma * H is a stress in MPa. Marinos &
Hoek (2000) section 2.2 gives the range 0 < sig3 < sigv with
sigv = depth * unit weight.

Validated against ORMAS V2.0 (spec 009): default material
(sigci 30 MPa, GSI 50, mi 10, D 0 -> sigcm 5.2300 MPa), gamma = 0.026
MN/m3 and H = 50 m give sig3max = 0.6643 MPa (ORMAS: 0.6642) for tunnels
and 1.0610 MPa for slopes (reproduces the ORMAS fit phi = 46.50 deg).

Spec 031: the rules of the application selector live here, so that the
window, the operations layer (API / MCP) and the report ask the same
module: the modes and their order, which criteria admit them, the
reason when they do not, what a change of criterion does to the mode and
which unit weights and depths are refused.
"""

from __future__ import annotations

import math

#: spec 031 RF-1: the modes in the order of the selector
CUSTOM, GENERAL, TUNNEL, SLOPE = "custom", "general", "tunnel", "slope"
MODES = (CUSTOM, GENERAL, TUNNEL, SLOPE)

#: Criteria with sigci and the global rock mass strength sigcm (Hoek et al.
#: 2002, eq. 17): the only ones General, Tunnel and Slope can work with.
HOEK_BROWN_FAMILY = ("generalized_hoek_brown", "hoek_brown")

#: spec 031 RF-2: why General, Tunnel and Slope are not available (fixed text, translated by the window)
UNAVAILABLE_REASON = (
    "General, Tunnel and Slope need a Hoek-Brown criterion: they use sigci or the rock mass "
    "strength sigcm, which this criterion does not have."
)

#: spec 031 RF-16: why a unit weight or a depth / height is refused (the unit is the one shown: kN/m3)
INPUT_REASONS = {
    "unit_weight": "Must be greater than 0 kN/m3.",
    "depth": "Must be greater than 0 m.",
}

TUNNEL_FACTOR = 0.47
TUNNEL_EXPONENT = -0.94
SLOPE_FACTOR = 0.72
SLOPE_EXPONENT = -0.91


def _check(sigcm_mpa: float, unit_weight_mn_m3: float, depth_m: float) -> float:
    if sigcm_mpa <= 0.0:
        raise ValueError("sigcm must be positive")
    if unit_weight_mn_m3 <= 0.0:
        raise ValueError("unit weight must be positive")
    if depth_m <= 0.0:
        raise ValueError("depth must be positive")
    return sigcm_mpa / (unit_weight_mn_m3 * depth_m)


def sig3max_tunnel(sigcm_mpa: float, unit_weight_mn_m3: float, depth_m: float) -> float:
    """Maximum sigma3 for tunnel design (Hoek et al. 2002, eq. 18)."""

    ratio = _check(sigcm_mpa, unit_weight_mn_m3, depth_m)
    return TUNNEL_FACTOR * sigcm_mpa * ratio ** TUNNEL_EXPONENT


def sig3max_slope(sigcm_mpa: float, unit_weight_mn_m3: float, height_m: float) -> float:
    """Maximum sigma3 for slope design (Hoek et al. 2002, eq. 19)."""

    ratio = _check(sigcm_mpa, unit_weight_mn_m3, height_m)
    return SLOPE_FACTOR * sigcm_mpa * ratio ** SLOPE_EXPONENT


def sig3max_general(sigci_mpa: float) -> float:
    """sigma3max = sigci / 4 (spec 031, General).

    The range sigt < sigma3 < sigci / 4 over which Hoek, Carranza-Torres &
    Corkum (2002) fit the global rock mass strength sigcm (eq. 17). Checked
    against ORMAS V2.0: sigci 30 MPa gives 7.5 MPa and, with GSI 50, mi 10,
    D 0, c = 1.4941 MPa and phi = 30.52 deg.
    """

    if not (math.isfinite(sigci_mpa) and sigci_mpa > 0.0):
        raise ValueError("sigci must be positive")
    return sigci_mpa / 4.0


# ----------------------------------------------------------- spec 031: rules


def available(mode: str, criterion: str) -> bool:
    """Whether ``mode`` can be chosen for a material of ``criterion`` (RF-2, RF-3)."""

    return mode == CUSTOM or criterion in HOEK_BROWN_FAMILY


def unavailable_reason(mode: str, criterion: str) -> str | None:
    """Why ``mode`` is not available for ``criterion``, or None when it is."""

    return None if available(mode, criterion) else UNAVAILABLE_REASON


def mode_after_criterion_change(mode: str, criterion: str) -> tuple[str, bool]:
    """The mode a material keeps when its criterion becomes ``criterion``, and whether it changed.

    A mode the new criterion cannot use falls back to Custom (RF-12; the
    caller keeps the last sigma3max). Custom stays Custom, also when the
    material comes back to a Hoek-Brown criterion (RF-13).
    """

    if available(mode, criterion):
        return mode, False
    return CUSTOM, True


def input_problems(unit_weight_kn_m3: float, depth_m: float) -> dict[str, str]:
    """Unit weight and depth / height that are not positive, each with its reason (RF-16)."""

    ok = {
        "unit_weight": math.isfinite(unit_weight_kn_m3) and unit_weight_kn_m3 > 0.0,
        "depth": math.isfinite(depth_m) and depth_m > 0.0,
    }
    return {key: INPUT_REASONS[key] for key, good in ok.items() if not good}
