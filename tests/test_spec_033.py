# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 033: a compact sidebar (collapsible sections, fields without arrows, regrouped inputs).

No new formula (rule 1 does not apply, as the spec says): the guarantee is
that the results do not move. The blocks of parameters and their
summaries are defined in the core (``core.parameter_blocks``) and the
window asks it.
"""

from __future__ import annotations


# ------------------------------------------------------------- T3: blocks


def test_every_field_in_one_block() -> None:
    """RF-14, RF-16: every field of the registry in one block and only one, none invented."""

    from ogr_data.core import parameter_blocks as pb
    from ogr_data.core.models import CRITERIA

    for key, crit in CRITERIA.items():
        placed = [f for block in pb.blocks(key) for f in block.fields]
        registry = [f.key for f in crit.fields]
        assert sorted(placed) == sorted(registry), (key, set(placed) ^ set(registry))
        assert len(placed) == len(set(placed)), (key, placed)
        for block in pb.blocks(key):
            assert block.fields, (key, block.key)
            assert block.title == pb.TITLES[block.key]


def test_blocks_at_most_nine() -> None:
    """RF-16: no block over 9 fields (U2: 7 ± 2)."""

    from ogr_data.core import parameter_blocks as pb
    from ogr_data.core.models import CRITERIA

    assert pb.MAX_FIELDS == 9
    for key in CRITERIA:
        for block in pb.blocks(key):
            assert len(block.fields) <= pb.MAX_FIELDS, (key, block.key, len(block.fields))


def test_blocks_by_criterion() -> None:
    """RF-14, RF-16: titles, order and fields of the plan's table."""

    from ogr_data.core import parameter_blocks as pb

    def layout(criterion):
        return [(b.title, list(b.fields)) for b in pb.blocks(criterion)]

    assert layout("generalized_hoek_brown") == [
        ("Classification", ["define_by", "sigci", "gsi", "mi", "d"]),
        ("Criterion constants", ["mb", "s", "a"]),
        ("Deformability", ["ei", "modulus_method", "erm"]),
        ("Tensile", ["tensile_cutoff_type"]),
        ("Residual", ["set_residual_to_peak", "gsi_residual", "mi_residual", "d_residual",
                      "mb_residual", "s_residual", "a_residual"]),
    ]
    assert layout("mohr_coulomb") == [
        ("Peak", ["peak_cohesion", "peak_friction"]),
        ("Tensile", ["peak_tensile"]),
        ("Residual", ["set_residual_to_peak", "residual_tensile", "residual_cohesion", "residual_friction"]),
        ("Other", ["material_type", "dilation"]),
    ]
    for cam in ("cam_clay", "modified_cam_clay"):
        assert layout(cam) == [
            ("Critical state", ["critical_state_slope", "volume_reference", "specific_volume_unit_pressure",
                                "kappa", "lambda"]),
            ("Initial state", ["initial_consolidation", "ocr", "preconsolidation_stress"]),
        ], cam
    assert layout("norsand") == [
        ("Critical state", ["m_tc", "lambda", "gamma"]),
        ("Plasticity", ["h0", "chi_tc", "n", "hy"]),
        ("Initial state", ["psi0", "initial_consolidation_condition", "ocr"]),
        ("Other", ["cap_softening", "fluid_bulk_modulus"]),
    ]
    assert layout("softening_hardening") == [
        ("Peak", ["peak_friction", "peak_cohesion"]),
        ("Tensile", ["peak_tensile"]),
        ("Cone", ["cone_hardening_type", "hardening_property", "cone_hardening_table", "dilation_angle",
                  "cone_dilation_type"]),
        ("Cap", ["cap_type", "cap_hardening_type", "initial_mean_stress", "lambda_kappa", "cap_hardening_table"]),
    ]
    # the residual block is the one that folds (RF-17): the same key in every criterion that has one
    assert [b.key for b in pb.blocks("power_curve")] == ["peak", "residual", "other"]
    assert [b.key for b in pb.blocks("barton_bandis")] == ["peak", "residual"]
    assert pb.RESIDUAL == "residual"
