# SPDX-License-Identifier: AGPL-3.0-or-later
"""The parameters of each criterion in titled blocks (spec 033).

One definition for the sidebar: which blocks a criterion's parameters
fall into, in which order and with which fields. The window lays the
form out from it instead of keeping a list of its own (the layering rule
of AGENTS.md: what only the window knows ends up saying something else).

Generalized Hoek-Brown: Classification (Define by, sigci, GSI, mi, D),
Criterion constants (mb, s, a), Deformability (Ei, Erm method, Erm),
Tensile (the tensile cutoff) and Residual (RF-14). The other criteria:
Peak, Tensile, Residual and Other, and for the soil models Critical
state, Plasticity, Initial state, Cone and Cap (RF-16, as changed on
2026-11-29). No block holds more than ``MAX_FIELDS`` fields; inside a
block the fields keep the order of the registry (``core.models``).

The core knows no languages: titles are English texts that the interface
translates.
"""

from __future__ import annotations

from dataclasses import dataclass

from .models import CRITERIA

#: RF-16: at most this many fields in a block (U2: 7 ± 2)
MAX_FIELDS = 9

CLASSIFICATION = "classification"
CONSTANTS = "constants"
DEFORMABILITY = "deformability"
PEAK = "peak"
TENSILE = "tensile"
RESIDUAL = "residual"  # the block that folds (RF-17)
CRITICAL_STATE = "critical_state"
PLASTICITY = "plasticity"
INITIAL_STATE = "initial_state"
CONE = "cone"
CAP = "cap"
OTHER = "other"

TITLES = {
    CLASSIFICATION: "Classification",
    CONSTANTS: "Criterion constants",
    DEFORMABILITY: "Deformability",
    PEAK: "Peak",
    TENSILE: "Tensile",
    RESIDUAL: "Residual",
    CRITICAL_STATE: "Critical state",
    PLASTICITY: "Plasticity",
    INITIAL_STATE: "Initial state",
    CONE: "Cone",
    CAP: "Cap",
    OTHER: "Other",
}


@dataclass(frozen=True)
class Block:
    key: str
    title: str  # English; the interface translates it
    fields: tuple[str, ...]


#: criterion -> the blocks in the order shown, each with its field keys
_LAYOUT: dict[str, tuple[tuple[str, tuple[str, ...]], ...]] = {
    "generalized_hoek_brown": (
        (CLASSIFICATION, ("define_by", "sigci", "gsi", "mi", "d")),
        (CONSTANTS, ("mb", "s", "a")),
        (DEFORMABILITY, ("ei", "modulus_method", "erm")),
        (TENSILE, ("tensile_cutoff_type",)),
        (RESIDUAL, ("set_residual_to_peak", "gsi_residual", "mi_residual", "d_residual",
                    "mb_residual", "s_residual", "a_residual")),
    ),
    "mohr_coulomb": (
        (PEAK, ("peak_cohesion", "peak_friction")),
        (TENSILE, ("peak_tensile",)),
        (RESIDUAL, ("set_residual_to_peak", "residual_tensile", "residual_cohesion", "residual_friction")),
        (OTHER, ("material_type", "dilation")),
    ),
    "hoek_brown": (
        (PEAK, ("compressive_strength", "mb", "s")),
        (RESIDUAL, ("set_residual_to_peak", "residual_mb", "residual_s")),
        (OTHER, ("material_type", "dilation_parameter")),
    ),
    "drucker_prager": (
        (PEAK, ("peak_q", "peak_k")),
        (TENSILE, ("peak_tensile",)),
        (RESIDUAL, ("set_residual_to_peak", "residual_tensile", "residual_q", "residual_k")),
        (OTHER, ("dilation_parameter",)),
    ),
    "cam_clay": (
        (CRITICAL_STATE, ("critical_state_slope", "volume_reference", "specific_volume_unit_pressure",
                          "kappa", "lambda")),
        (INITIAL_STATE, ("initial_consolidation", "ocr", "preconsolidation_stress")),
    ),
    "softening_hardening": (
        (PEAK, ("peak_friction", "peak_cohesion")),
        (TENSILE, ("peak_tensile",)),
        (CONE, ("cone_hardening_type", "hardening_property", "cone_hardening_table", "dilation_angle",
                "cone_dilation_type")),
        (CAP, ("cap_type", "cap_hardening_type", "initial_mean_stress", "lambda_kappa", "cap_hardening_table")),
    ),
    "norsand": (
        (CRITICAL_STATE, ("m_tc", "lambda", "gamma")),
        (PLASTICITY, ("h0", "chi_tc", "n", "hy")),
        (INITIAL_STATE, ("psi0", "initial_consolidation_condition", "ocr")),
        (OTHER, ("cap_softening", "fluid_bulk_modulus")),
    ),
    "power_curve": (
        (PEAK, ("a", "b", "c", "d", "waviness")),
        (RESIDUAL, ("residual_a", "residual_b", "residual_c", "residual_d", "residual_waviness")),
        (OTHER, ("dilation_ratio",)),
    ),
    "barton_bandis": (
        (PEAK, ("phi_r", "jrc", "jcs")),
        (RESIDUAL, ("residual_dilation", "residual_strength")),
    ),
}
_LAYOUT["modified_cam_clay"] = _LAYOUT["cam_clay"]


def blocks(criterion: str) -> tuple[Block, ...]:
    """The blocks of ``criterion`` in the order shown; fields in the order of the registry."""

    order = {f.key: i for i, f in enumerate(CRITERIA[criterion].fields)}
    return tuple(
        Block(key, TITLES[key], tuple(sorted(keys, key=lambda k: order.get(k, len(order)))))
        for key, keys in _LAYOUT[criterion]
    )


def block_of(criterion: str, field: str) -> str:
    """The key of the block holding ``field``."""

    for key, keys in _LAYOUT[criterion]:
        if field in keys:
            return key
    raise KeyError(f"{field!r} is in no block of {criterion!r}")
