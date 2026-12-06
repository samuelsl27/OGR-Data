# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 042: axis variables of the Stress Path Graphs, graphs that are added and removed.

External references (rule 1): closed-form linear isotropic elasticity
(Timoshenko & Goodier 1951) for a drained and an undrained triaxial test
(constant cell pressure, Wood 1990) and a drained simple shear test; the
reference program's numbers of an undrained triaxial lab path (spec 021,
private analysis 07). Not verified in the reference program (said where
tested): the simulated simple shear lands on the ZY component, and shear
strains are engineering (gamma).
"""

from __future__ import annotations

import os

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from ogr_data.core import path_graphs as pg  # noqa: E402

# ------------------------------------------------------------------ T2: the catalog

REFERENCE_ORDER = (
    "EpsilonXX", "EpsilonYY", "Axial Strain", "EpsilonXY", "EpsilonXZ", "EpsilonZY",
    "SigmaXX", "SigmaYY", "Axial Stress", "SigmaXY", "SigmaXZ", "SigmaZY",
    "Volumetric Strain", "Deviatoric Strain", "p", "q", "Sigma1", "Sigma2", "Sigma3", "Pore Water Pressure",
    "SigmaXX_Total", "SigmaYY_Total", "SigmaZZ_Total", "P_Total", "Sigma1 Total", "Sigma2 Total", "Sigma3 Total",
)


def test_catalog_has_the_27_reference_variables() -> None:
    """The 27 of the Axis Type combo (captures 65-66 of the private analysis), in its order."""

    assert len(pg.VARIABLES) == len(REFERENCE_ORDER) == 27
    keys = [v.key for v in pg.VARIABLES]
    assert len(set(keys)) == 27 and len(set(pg.NAMES)) == 27
    expected = (
        "strain_xx", "strain_yy", "axial_strain", "strain_xy", "strain_xz", "strain_zy",
        "stress_xx", "stress_yy", "axial_stress", "stress_xy", "stress_xz", "stress_zy",
        "volumetric_strain", "deviatoric_strain", "p", "q", "sigma1", "sigma2", "sigma3", "pore_pressure",
        "total_stress_xx", "total_stress_yy", "total_axial_stress", "total_p", "total_sigma1", "total_sigma2",
        "total_sigma3",
    )
    assert tuple(keys) == expected
    strains = {k for k in keys if pg.variable(k).kind == pg.STRAIN}
    assert strains == {"strain_xx", "strain_yy", "axial_strain", "strain_xy", "strain_xz", "strain_zy",
                       "volumetric_strain", "deviatoric_strain"}
    assert all(v.kind in (pg.STRESS, pg.STRAIN) for v in pg.VARIABLES)


def test_variable_names_on_screen() -> None:
    from ogr_data.core.numbers import symbols
    from ogr_data.i18n import translator

    es = translator("es")
    assert symbols("sigma2") == "σ₂" and symbols(es("Total sigma2")) == "σ₂ total"
    assert es("Pore Water Pressure") == "Presión intersticial" and es("Shear Strain ZY") == "Deformación angular ZY"
