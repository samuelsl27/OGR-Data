# SPDX-License-Identifier: AGPL-3.0-or-later
"""Variables and layout of the Stress Path Graphs (spec 042).

The reference program lets each axis of a Stress Path Graph show one of
27 variables (Axis Type of its Graph Editor, private captures of
2026-11-23), in this order: the six strain components (ZZ is the axial
strain), the six effective stress components (ZZ is the axial stress),
volumetric and deviatoric strain, p, q, sigma1, sigma2, sigma3, the pore
water pressure and seven totals (XX, YY, ZZ, p, sigma1, sigma2, sigma3;
the total shear components are the effective ones).

Every series (a lab stress path, spec 021, or a simulated test, spec 013)
becomes one common state: six effective stresses, six strains and the
pore pressure per step. Each variable is defined from that state, so all
the graphs read the same numbers. Compression positive, stresses in kPa,
shear strains engineering (gamma = 2 epsilon), as the simulation keeps
them and the simple-shear path table holds them.
"""

from __future__ import annotations

from dataclasses import dataclass

STRESS = "stress"
STRAIN = "strain"


@dataclass(frozen=True)
class Variable:
    key: str  # stored in the project
    name: str  # English: the translation key, the CSV text and the axis label
    kind: str  # STRESS (kPa, shown in the display unit) or STRAIN (no unit)


#: The 27 variables in the order of the reference program's Axis Type combo.
VARIABLES: tuple[Variable, ...] = (
    Variable("strain_xx", "Strain XX", STRAIN),
    Variable("strain_yy", "Strain YY", STRAIN),
    Variable("axial_strain", "Axial Strain", STRAIN),
    Variable("strain_xy", "Shear Strain XY", STRAIN),
    Variable("strain_xz", "Shear Strain XZ", STRAIN),
    Variable("strain_zy", "Shear Strain ZY", STRAIN),
    Variable("stress_xx", "Stress XX", STRESS),
    Variable("stress_yy", "Stress YY", STRESS),
    Variable("axial_stress", "Axial Stress", STRESS),
    Variable("stress_xy", "Shear Stress XY", STRESS),
    Variable("stress_xz", "Shear Stress XZ", STRESS),
    Variable("stress_zy", "Shear Stress ZY", STRESS),
    Variable("volumetric_strain", "Volumetric Strain", STRAIN),
    Variable("deviatoric_strain", "Deviatoric Strain", STRAIN),
    Variable("p", "p", STRESS),
    Variable("q", "q", STRESS),
    Variable("sigma1", "sigma1", STRESS),
    Variable("sigma2", "sigma2", STRESS),
    Variable("sigma3", "sigma3", STRESS),
    Variable("pore_pressure", "Pore Water Pressure", STRESS),
    Variable("total_stress_xx", "Total Stress XX", STRESS),
    Variable("total_stress_yy", "Total Stress YY", STRESS),
    Variable("total_axial_stress", "Total Axial Stress", STRESS),
    Variable("total_p", "Total p", STRESS),
    Variable("total_sigma1", "Total sigma1", STRESS),
    Variable("total_sigma2", "Total sigma2", STRESS),
    Variable("total_sigma3", "Total sigma3", STRESS),
)
BY_KEY: dict[str, Variable] = {v.key: v for v in VARIABLES}
#: English names, for the interface's dictionaries (spec 024).
NAMES: tuple[str, ...] = tuple(v.name for v in VARIABLES)


def variable(key: str) -> Variable:
    return BY_KEY[key]
