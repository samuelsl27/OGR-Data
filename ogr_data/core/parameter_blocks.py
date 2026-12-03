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

A folded section says what it holds in one line (RF-3, RF-17): the
fields of that line are chosen here too (:func:`summary_fields`,
:func:`residual_summary_fields`), with the short symbol of each
(:func:`symbol`), also the one of a "Pick … from a table" button (RF-12).

The core knows no languages: titles are English texts that the interface
translates; symbols are the same in every language.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from .hoek_brown import is_direct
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


def blocks_by_key(criterion: str) -> dict[str, Block]:
    """The blocks of ``criterion`` by their key."""

    return {block.key: block for block in blocks(criterion)}


#: the checkbox that makes the residual set the peak one
RESIDUAL_TO_PEAK = "set_residual_to_peak"


def unused_residual_fields(criterion: str, params: Mapping) -> tuple[str, ...]:
    """Residual fields no calculation reads: "Set Residual to Peak" is Yes (spec 037 RF-1, RF-3).

    The fields of the "Residual" block but the checkbox itself, and only for
    the criteria that have the checkbox: Power Curve and Barton-Bandis have a
    "Residual" block without it. A missing value is the registry's default
    (Yes), which is what the calculation takes. The window keeps these fields
    editable (to untick the box); the report leaves them out.
    """

    fields = {f.key: f for f in CRITERIA[criterion].fields}
    if RESIDUAL_TO_PEAK not in fields:
        return ()
    if not bool(params.get(RESIDUAL_TO_PEAK, fields[RESIDUAL_TO_PEAK].default)):
        return ()
    block = blocks_by_key(criterion).get(RESIDUAL)
    if block is None:
        return ()
    return tuple(key for key in block.fields if key != RESIDUAL_TO_PEAK)


#: Short symbols of the fields a summary or a pick button names, per criterion
#: (the same key is another quantity in another criterion: "d" is D in GHB, d in
#: Power Curve). Notation of the sources each criterion cites in its help.
_SYMBOLS: dict[str, dict[str, str]] = {
    "generalized_hoek_brown": {
        "sigci": "σci", "gsi": "GSI", "mi": "mi", "d": "D", "mb": "mb", "s": "s", "a": "a",
        "ei": "Ei", "erm": "Erm", "gsi_residual": "GSI", "mi_residual": "mi", "d_residual": "D",
        "mb_residual": "mb", "s_residual": "s", "a_residual": "a",
    },
    "mohr_coulomb": {
        "peak_cohesion": "c", "peak_friction": "φ", "peak_tensile": "σt",
        "residual_cohesion": "c", "residual_friction": "φ", "residual_tensile": "σt",
    },
    "hoek_brown": {"compressive_strength": "σci", "mb": "mb", "s": "s", "residual_mb": "mb", "residual_s": "s"},
    "drucker_prager": {"peak_q": "q", "peak_k": "k", "residual_q": "q", "residual_k": "k"},
    "cam_clay": {"critical_state_slope": "M", "lambda": "λ", "kappa": "κ", "ocr": "OCR"},
    "softening_hardening": {"peak_cohesion": "c", "peak_friction": "φ"},
    "norsand": {"gamma": "Γ", "lambda": "λ", "m_tc": "Mtc", "psi0": "ψ0"},
    "power_curve": {
        "a": "a", "b": "b", "c": "c", "d": "d",
        "residual_a": "a", "residual_b": "b", "residual_c": "c", "residual_d": "d",
    },
    "barton_bandis": {"phi_r": "φr", "jrc": "JRC", "jcs": "JCS", "residual_dilation": "ψ", "residual_strength": "τr"},
}
_SYMBOLS["modified_cam_clay"] = _SYMBOLS["cam_clay"]

#: RF-3: the fields of the one-line summary of "Parameters", per criterion
_SUMMARY = {
    "mohr_coulomb": ("peak_cohesion", "peak_friction"),
    "hoek_brown": ("compressive_strength", "mb", "s"),
    "drucker_prager": ("peak_q", "peak_k"),
    "cam_clay": ("critical_state_slope", "lambda", "kappa", "ocr"),
    "modified_cam_clay": ("critical_state_slope", "lambda", "kappa", "ocr"),
    "softening_hardening": ("peak_cohesion", "peak_friction"),
    "norsand": ("m_tc", "lambda", "gamma", "psi0"),
    "power_curve": ("a", "b", "c", "d"),
    "barton_bandis": ("phi_r", "jrc", "jcs"),
}
_RESIDUAL_SUMMARY = {
    "mohr_coulomb": ("residual_cohesion", "residual_friction"),
    "hoek_brown": ("residual_mb", "residual_s"),
    "drucker_prager": ("residual_q", "residual_k"),
    "power_curve": ("residual_a", "residual_b", "residual_c", "residual_d"),
    "barton_bandis": ("residual_dilation", "residual_strength"),
}


def symbol(criterion: str, field: str) -> str:
    """The short symbol of ``field`` ("σci", "φ", "GSI"); "" for a field no summary or button names."""

    return _SYMBOLS.get(criterion, {}).get(field, "")


def summary_fields(criterion: str, params: Mapping) -> tuple[str, ...]:
    """Fields of the one-line summary of the folded "Parameters" (RF-3).

    Generalized Hoek-Brown: sigci, GSI, mi and D; with "Define by: mb, s, a"
    sigci, mb, s and a, since GSI, mi and D then define nothing (spec 028;
    RF-3 as changed on 2026-11-29).
    """

    if criterion == "generalized_hoek_brown":
        return ("sigci", "mb", "s", "a") if is_direct(params) else ("sigci", "gsi", "mi", "d")
    return _SUMMARY[criterion]


def residual_summary_fields(criterion: str, params: Mapping) -> tuple[str, ...] | None:
    """Fields of the summary of the folded "Residual" block (RF-17); None = "same as peak" or no block."""

    if RESIDUAL not in blocks_by_key(criterion):
        return None
    if params.get("set_residual_to_peak", False):
        return None
    if criterion == "generalized_hoek_brown":
        if is_direct(params):
            return ("mb_residual", "s_residual", "a_residual")
        return ("gsi_residual", "mi_residual", "d_residual")
    return _RESIDUAL_SUMMARY[criterion]
