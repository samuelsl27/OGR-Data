"""Materials: add, read, edit, delete, compute, copy/paste (clipboard contract), import .roc."""

from __future__ import annotations

from ...core import application
from ...core import clipboard
from ...core import hoek_brown
from ...core import criteria_envelopes as ce
from ...core import material_factory as factory
from ...core import material_results as mr
from ...core import result_groups as rg
from ...core import roc_import
from ...core import simulation as sm
from ...core.models import defaults
from ...core.project import APPLICATION_MODES, SYMBOLS, TEMPLATES, Material
from ..errors import Conflict, InvalidArgument, NotFound, choice
from . import operation
from ._common import refuse_read_only
from ._common import (MPA_TO_KPA, edited_parameters, get_material, kpa_dict, material_detail, number,
                      project_summary, sample, validate_parameters)
from ._common import criterion as get_criterion


def _apply_application(m: Material) -> float | None:
    """Recompute sigma3max from the application, as the window does live (spec 031: the core's rule)."""

    return mr.apply_application(m)


@operation("material_add", toolset="material", mutates=True)
def material_add(ws, project_id: str | None = None, template: str = "material", name: str | None = None,
                 criterion: str | None = None, parameters: dict | None = None) -> dict:
    """Add a material (Add Material / Add Rock Template / Add Soil Template) and select it."""

    handle = ws.get(project_id)
    p = handle.project
    choice("template", template, TEMPLATES)
    if criterion is not None:
        get_criterion(criterion)
    key = criterion or TEMPLATES[template][1]
    params = validate_parameters(key, parameters)
    new_params = edited_parameters(key, defaults(key), params)  # spec 028: checked before adding
    index = p.add(template)
    m = p.materials[index]
    m.criterion = key
    m.parameters = new_params
    # spec 031 RF-14: a new Hoek-Brown material starts in General with ITS sigci; any other, Custom
    m.application.mode = application.GENERAL if key in application.HOEK_BROWN_FAMILY else application.CUSTOM
    _apply_application(m)
    if name:
        p.rename(index, str(name))
    p.selected = index
    return material_detail(p, index)


@operation("material_get", toolset="material")
def material_get(ws, project_id: str | None = None, material: str | None = None) -> dict:
    """Everything about one material: criterion, parameters (kPa, deg), range, application, data."""

    p = ws.get(project_id).project
    index, _ = get_material(p, material)
    return material_detail(p, index)


@operation("material_set", toolset="material", mutates=True)
def material_set(ws, project_id: str | None = None, material: str | None = None, name: str | None = None,
                 criterion: str | None = None, parameters: dict | None = None, sig3max_kpa: float | None = None,
                 application_mode: str | None = None, unit_weight_kn_m3: float | None = None,
                 depth_m: float | None = None, stiffness: dict | None = None, color: str | None = None,
                 symbol: str | None = None, visible: bool | None = None) -> dict:
    """Edit a material. A new criterion starts from its defaults; only the parameters given change."""

    p = ws.get(project_id).project
    index, m = get_material(p, material)
    new_criterion = m.criterion if criterion is None else get_criterion(criterion).key
    params = validate_parameters(new_criterion, parameters)
    refuse_read_only(m, new_criterion, params)  # spec 041 RF-9: name, colour, range... still pass
    base = defaults(new_criterion) if new_criterion != m.criterion else m.parameters
    new_params = edited_parameters(new_criterion, base, params)  # spec 028 RF-4, RF-8, RF-11
    mode = m.application.mode if application_mode is None else choice("application_mode", application_mode, APPLICATION_MODES)
    notes = []
    if not application.available(mode, new_criterion):
        if application_mode is not None:
            raise Conflict(f"application_mode {mode!r}: {application.unavailable_reason(mode, new_criterion)}",
                           hint="Use application_mode='custom' and give sig3max_kpa.")
        # spec 031 RF-12, the core's rule (as the window): custom, keeping the last sigma3max
        mode, _changed = application.mode_after_criterion_change(mode, new_criterion)
        notes.append("application set back to custom: the new criterion is not Hoek-Brown; sig3max is kept.")
    if sig3max_kpa is not None and mode != application.CUSTOM:
        raise Conflict(f"sig3max comes from the application ({mode}: general = sigci / 4, tunnel / slope = Hoek 2002).",
                       hint="Pass application_mode='custom' together with sig3max_kpa.")
    if stiffness is not None:
        unknown_keys = set(stiffness) - set(sm.DEFAULT_STIFFNESS)
        if unknown_keys:
            raise InvalidArgument(f"unknown stiffness keys {sorted(unknown_keys)}.", hint=f"Known: {sorted(sm.DEFAULT_STIFFNESS)}.")
    if symbol is not None:
        choice("symbol", symbol, SYMBOLS)
    # all checked: apply
    m.criterion = new_criterion
    m.parameters = new_params
    if name is not None:
        p.rename(index, str(name))
    if sig3max_kpa is not None:
        m.sig3max_mpa = number("sig3max_kpa", sig3max_kpa, positive=True) / MPA_TO_KPA
    m.application.mode = mode
    if unit_weight_kn_m3 is not None:
        m.application.unit_weight = number("unit_weight_kn_m3", unit_weight_kn_m3, positive=True) / 1000.0
    if depth_m is not None:
        m.application.depth = number("depth_m", depth_m, positive=True)
    if stiffness is not None:
        m.stiffness = sm.stiffness_from({**m.stiffness, **stiffness})
    if color is not None:
        m.color = str(color)
    if symbol is not None:
        m.symbol = symbol
    if visible is not None:
        m.visible = bool(visible)
    try:
        _apply_application(m)
    except (ValueError, ZeroDivisionError) as exc:
        notes.append(f"sigma3max by application not computed: {exc}")
    out = material_detail(p, index)
    if notes:
        out["notes"] = notes
    return out


@operation("material_equivalent_gsi", toolset="material", mutates=True)
def material_equivalent_gsi(ws, project_id: str | None = None, material: str | None = None) -> dict:
    """Generalized Hoek-Brown by mb, s, a: deduce the GSI, mi and D that give them and switch to GSI (spec 028)."""

    p = ws.get(project_id).project
    index, m = get_material(p, material)
    refuse_read_only(m, always=True)  # spec 041 RF-9
    if m.criterion != "generalized_hoek_brown" or not hoek_brown.is_direct(m.parameters):
        raise Conflict("Only a Generalized Hoek-Brown material defined by mb, s, a has an equivalent GSI.",
                       hint="Set parameters={'define_by': 'mb, s, a'} first.")
    try:
        values = hoek_brown.ghb_equivalent_gsi(m.parameters)
    except ValueError as exc:
        raise InvalidArgument(str(exc), hint="Nothing was changed.") from None
    m.parameters.update(values)
    m.parameters["define_by"] = hoek_brown.DEFINE_BY[0]
    out = material_detail(p, index)
    out["deduced"] = values
    return out


@operation("material_equivalent_mc", toolset="material", mutates=True)
def material_equivalent_mc(ws, project_id: str | None = None, material: str | None = None, name: str | None = None) -> dict:
    """Add the Mohr-Coulomb material with the c and phi of a material's fit over its stress range (spec 032)."""

    p = ws.get(project_id).project
    index, m = get_material(p, material)
    reason = mr.no_fit_reason(m.criterion, m.parameters, m.sig3max_mpa)
    if reason is not None:
        raise Conflict(f"{m.name}: {reason}",
                       hint="Only hoek_brown, generalized_hoek_brown, power_curve and barton_bandis materials have a "
                            "Mohr-Coulomb fit; material_compute shows it. Nothing was added.")
    fit = mr.mc_fit(m.criterion, m.parameters, m.sig3max_mpa)
    new_name = str(name).strip() if name is not None else ""
    # the same material the window creates (core.material_factory), placed after its original
    new_index = p.insert_after(index, factory.equivalent_mc(m, new_name or factory.EQUIVALENT_NAME.format(m.name)))
    p.selected = new_index
    out = material_detail(p, new_index)
    out["source"] = m.name
    out["fit"] = {
        "kind": fit.kind,
        "c_kpa": fit.cohesion_mpa * MPA_TO_KPA,
        "phi_deg": fit.friction_deg,
        "range": {"stress": fit.variable, "from_kpa": fit.low_mpa * MPA_TO_KPA, "to_kpa": fit.high_mpa * MPA_TO_KPA},
    }
    out["notes"] = [
        "c and phi are a fit of the original's curved envelope: they hold only inside 'range'.",
        "tensile strength set to 0 (peak and residual): the fit defines only c and phi.",
        "the original material is not changed, and later edits of it do not move this one.",
    ]
    return out


@operation("material_delete", toolset="material", mutates=True)
def material_delete(ws, project_id: str | None = None, material: str | None = None) -> dict:
    """Delete a material (a project keeps at least one)."""

    handle = ws.get(project_id)
    p = handle.project
    index, m = get_material(p, material)
    if len(p.materials) == 1:
        raise Conflict("A project keeps at least one material.", hint="Add another material first, or edit this one.")
    p.selected = p.remove(index)
    return {"deleted": m.name, **project_summary(handle)}


@operation("material_duplicate", toolset="material", mutates=True)
def material_duplicate(ws, project_id: str | None = None, material: str | None = None) -> dict:
    """Duplicate a material (with its data and tests) under a new name; the copy is always editable (spec 041 RF-11)."""

    p = ws.get(project_id).project
    index, _ = get_material(p, material)
    new = p.duplicate(index)
    p.selected = new
    return material_detail(p, new)


@operation("material_compute", toolset="material")
def material_compute(ws, project_id: str | None = None, material: str | None = None, points: int = 11) -> dict:
    """Derived values (mb, s, a, sigt, sigc, sigcm, equivalent c/phi, Erm...) and the envelope, in kPa.

    'computed' is the flat dictionary; 'groups' gives the same values as the
    window's panel and the report group them (spec 032), with the range of
    the Mohr-Coulomb fit and where each group's values come from.
    """

    p = ws.get(project_id).project
    index, m = get_material(p, material)
    points = int(number("points", points, lo=2, hi=500))
    try:
        computed = kpa_dict(mr.computed(m.criterion, m.parameters, m.sig3max_mpa))
        principal, shear = ce.envelopes(m.criterion, m.parameters, m.sig3max_mpa)
        groups = rg.groups(m)
    except (ValueError, ZeroDivisionError, FloatingPointError) as exc:
        raise InvalidArgument(f"{m.name}: cannot compute with these parameters ({exc}).") from None
    out = {"index": index, "name": m.name, "criterion": m.criterion, "sig3max_kpa": m.sig3max_mpa * MPA_TO_KPA,
           "application": m.application.mode, "computed": computed,
           # spec 032 (U14): the titles of the window and the report, in English as every text of the API
           "groups": [{"key": g.key, "title": g.title, "origin": rg.origin_text(g), "values": rg.api_values(g)}
                      for g in groups]}
    if principal is not None:
        s3, s1 = sample(*principal, points)
        out["principal_envelope"] = {"sigma3_kpa": s3, "sigma1_kpa": s1}
    if shear is not None:
        sn, tau = sample(*shear, points)
        out["shear_envelope"] = {"normal_kpa": sn, "shear_kpa": tau}
    if principal is None and shear is None:
        out["note"] = "this criterion has no strength envelope (parameters only)."
    return out


@operation("material_copy", toolset="material")
def material_copy(ws, project_id: str | None = None, material: str | None = None, format: str = "ogr") -> dict:
    """The text Copy Material / Copy Data put on the clipboard: 'ogr' (contract for Slip2D/FEM2D) or 'tabular'."""

    p = ws.get(project_id).project
    _, m = get_material(p, material)
    choice("format", format, ("ogr", "tabular"))
    computed = mr.ghb_computed(m.criterion, m.parameters, m.sig3max_mpa)
    if format == "ogr":
        text = clipboard.material_text(m.name or get_criterion(m.criterion).label, m.criterion, m.parameters, computed)
    else:
        text = clipboard.tabular_data(m.criterion, m.parameters, computed)
    return {"format": format, "text": text}


@operation("material_paste", toolset="material", mutates=True)
def material_paste(ws, text: str, project_id: str | None = None) -> dict:
    """Add a material from clipboard text of the OGR material contract (OGR-DATA-MATERIAL:...)."""

    p = ws.get(project_id).project
    try:
        payload = clipboard.parse_material(text)
    except ValueError as exc:
        raise InvalidArgument(str(exc)) from None
    if payload is None:
        raise InvalidArgument(f"The text is not an OGR material: it must start with {clipboard.PREFIX!r}.")
    params = validate_parameters(payload.criterion, {k: v for k, v in payload.parameters.items()
                                                     if k in defaults(payload.criterion)})
    index = p.append(Material(name=payload.name or "Pasted", criterion=payload.criterion, parameters=params))
    p.selected = index
    return material_detail(p, index)


@operation("material_import_roc", toolset="material", mutates=True)
def material_import_roc(ws, path: str, project_id: str | None = None) -> dict:
    """Import a .roc file as a new material of the project."""

    p = ws.get(project_id).project
    f = ws.resolve(path)
    if not f.is_file():
        raise NotFound(f"{f} does not exist.")
    try:
        roc = roc_import.parse_roc(f)
    except (ValueError, OSError) as exc:
        raise InvalidArgument(f"{f.name}: {exc}") from None
    index = p.append(factory.from_roc(roc))
    p.selected = index
    return material_detail(p, index)
