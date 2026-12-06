"""Materials and failure states made from other data (spec 019).

What the window's "create material" buttons build — from a USCS group
(spec 018), a database record (spec 010), a calibration (spec 014) or a
.roc file (spec 007) — as plain functions, so that the window and the
operations layer create exactly the same object.
"""

from __future__ import annotations

from typing import Iterable

from . import application
from . import database as mdb
from . import material_results as mr
from . import states as st
from .models import defaults
from .project import DEFAULT_SIG3MAX_MPA, Application, Material, start_in_general

#: spec 032 RF-13: the name of the equivalent of a material, in English (the window gives its own language's)
EQUIVALENT_NAME = "{0} (equivalent MC)"


def from_uscs(symbol: str, parameters: dict, sig3max_mpa: float = DEFAULT_SIG3MAX_MPA) -> Material:
    """Mohr-Coulomb material of a USCS group (UFC 3-220-01N Table 8-3.1); residual = peak."""

    params = defaults("mohr_coulomb")
    params.update(parameters)
    params["residual_cohesion"] = params["peak_cohesion"]
    params["residual_friction"] = params["peak_friction"]
    return Material(name=f"{symbol} (typical compacted, UFC 3-220-01N)", criterion="mohr_coulomb",
                    parameters=params, sig3max_mpa=sig3max_mpa)


def from_record(record: dict, sig3max_mpa: float = DEFAULT_SIG3MAX_MPA) -> Material:
    """Generalized Hoek-Brown material from a database record (sigci, mi), in General; GSI and D keep their defaults."""

    params = defaults("generalized_hoek_brown")
    params.update(mdb.to_material_parameters(record))
    material = Material(name=mdb.title(record) or "Material", criterion="generalized_hoek_brown",
                        parameters=params, sig3max_mpa=sig3max_mpa)
    start_in_general(material)  # spec 031 RF-14: sigma3max = sigci / 4
    return material


def state_from_record(record: dict, existing: Iterable[st.FailureState] = ()) -> st.FailureState:
    """Triaxial failure state with the record's specimens (sigma3, sigma1); flagged ones excluded."""

    points = mdb.specimen_points(record)
    if not points:
        raise ValueError("the record has no specimens with sigma3 and sigma1")
    existing = list(existing)
    return st.FailureState(
        name=st.unique_name(mdb.title(record) or "Database", (s.name for s in existing)),
        color=st.next_color(s.color for s in existing),
        points=[st.TestPoint(s3, s1, exclude) for s3, s1, exclude in points],
    )


def from_calibration(name: str, result, sig3max_mpa: float = DEFAULT_SIG3MAX_MPA, record: dict | None = None) -> Material:
    """New material from a calibration (the source material is not changed).

    ``record`` (core.calibration.calibration_record) makes it a calibrated,
    read-only material with its prediction interval (spec 041); without it,
    an ordinary material as before.
    """

    return Material(name=name.strip() or "Calibrated Material", criterion=result.criterion,
                    parameters=dict(result.parameters), sig3max_mpa=sig3max_mpa, calibration=record)


def equivalent_mc(material: Material, name: str) -> Material:
    """Mohr-Coulomb material with the c and phi of the fit of ``material`` over its stress range (spec 032 RF-13, RF-14).

    c and phi are those of ``material_results.mc_fit``: the equivalent ones
    of Hoek, Carranza-Torres & Corkum (2002), eqs. 12 and 13, for the
    Hoek-Brown family, or the least-squares line of Power Curve and
    Barton-Bandis. The cohesion goes to the registry in kPa (c in MPa x 1000).
    The other parameters are the registry defaults of Mohr-Coulomb, with:

    - tensile strength 0, peak and residual: the fit defines only c and phi
      over sigt < sigma3 < sig3max, and the sigt of Hoek-Brown would add a
      tension cut-off that the fit does not contain;
    - residual equal to peak when the original has it so, and for the
      least-squares criteria, whose residual fields enter no calculation
      (spec 026); otherwise c and phi of the fit of the residual constants
      over the same range (the same eqs. 12 and 13);
    - the stiffness and sig3max of the original, and Custom as application.

    The original is not changed and keeps its test data. ValueError with a
    reason of ``material_results.NO_FIT_REASONS`` when there is no fit.
    """

    reason = mr.no_fit_reason(material.criterion, material.parameters, material.sig3max_mpa)
    if reason is not None:
        raise ValueError(reason)
    fit = mr.mc_fit(material.criterion, material.parameters, material.sig3max_mpa)
    own_residual = material.criterion in mr.HB_FAMILY and not bool(material.parameters.get("set_residual_to_peak", True))
    residual = mr.mc_fit(material.criterion, material.parameters, material.sig3max_mpa, residual=True) if own_residual else fit
    params = defaults("mohr_coulomb")
    params.update({
        "peak_cohesion": fit.cohesion_mpa * 1000.0,
        "peak_friction": fit.friction_deg,
        "peak_tensile": 0.0,
        "set_residual_to_peak": not own_residual,
        "residual_tensile": 0.0,
        "residual_cohesion": residual.cohesion_mpa * 1000.0,
        "residual_friction": residual.friction_deg,
    })
    return Material(name=name.strip() or EQUIVALENT_NAME.format(material.name), criterion="mohr_coulomb", parameters=params,
                    sig3max_mpa=material.sig3max_mpa, application=Application(mode=application.CUSTOM),
                    stiffness=dict(material.stiffness))


def from_roc(roc) -> Material:
    """Material of an imported .roc file."""

    return Material(name=roc.title or "Imported", criterion=roc.criterion, parameters=dict(roc.parameters),
                    sig3max_mpa=roc.sig3max_mpa if roc.sig3max_mpa is not None else DEFAULT_SIG3MAX_MPA)
