# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 032: the results in titled groups and the equivalent Mohr-Coulomb material.

Numerical reference (rule 1): ORMAS V2.0, capture 01_ormas_default.png
(sigci 30 MPa, GSI 50, mi 10, D 0, Ei 12000 MPa, sig3max 7.5 MPa,
Generalized Hoek & Diederichs): mb 1.6768, s 0.0039, a 0.5057, sigt
-0.0692 MPa, sigc 1.8068 MPa, sigcm 5.2300 MPa, c 1.4941 MPa, phi 30.52
deg, Erm 3686.23 MPa. No new formula: the groups, the report and the
equivalent material must give the numbers already validated (specs 001, 009).

The least-squares fit of Power Curve and Barton-Bandis has no external
reference: the tests check that every output gives the same fit.
"""

from __future__ import annotations

ORMAS_SIG3MAX = 7.5  # MPa


def _ormas_params(**changes) -> dict:
    """Generalized Hoek-Brown of the ORMAS V2.0 default case (kPa, as the registry)."""

    from ogr_data.core.models import defaults

    params = defaults("generalized_hoek_brown")
    params.update({"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0, "ei": 12000000.0})
    params.update(changes)
    return params


def _close(value: float, expected: float, tol: float = 0.005) -> bool:
    return abs(value - expected) <= tol * abs(expected)


# ------------------------------------------------------------- T3: one fit


def test_mc_fit_matches_ormas() -> None:
    """RF-5: c and phi of the Hoek-Brown family over sigt < sigma3 < sig3max (Hoek et al. 2002, eqs. 12-13)."""

    from ogr_data.core import material_results as mr
    from ogr_data.core.models import defaults

    fit = mr.mc_fit("generalized_hoek_brown", _ormas_params(), ORMAS_SIG3MAX)
    assert _close(fit.cohesion_mpa, 1.4941) and _close(fit.friction_deg, 30.52)
    assert fit.kind == mr.EQUIVALENT and fit.variable == "sigma3"
    # the range the closed form covers: from sigt (ORMAS -0.0692 MPa) to sig3max
    assert _close(fit.low_mpa, -0.0692) and fit.high_mpa == ORMAS_SIG3MAX
    # the same numbers as every other output (RF-18): results, clipboard values, overlay, API dictionary
    result = mr.ghb_result(_ormas_params(), ORMAS_SIG3MAX)
    assert (fit.cohesion_mpa, fit.friction_deg) == (result.mc.cohesion, result.mc.friction_deg)
    clip = mr.ghb_computed("generalized_hoek_brown", _ormas_params(), ORMAS_SIG3MAX)
    assert (fit.cohesion_mpa, fit.friction_deg) == (clip["c_mpa"], clip["phi_deg"])
    overlay = mr.overlay_mc("generalized_hoek_brown", _ormas_params(), ORMAS_SIG3MAX)
    assert (fit.cohesion_mpa, fit.friction_deg) == (overlay.cohesion_mpa, overlay.friction_deg)
    # classic Hoek-Brown (a = 0.5): the same closed form, range from its sigt = -s sigci / mb
    hb = defaults("hoek_brown")
    fit = mr.mc_fit("hoek_brown", hb, ORMAS_SIG3MAX)
    computed = mr.computed("hoek_brown", hb, ORMAS_SIG3MAX)
    assert (fit.cohesion_mpa, fit.friction_deg) == (computed["c_mpa"], computed["phi_deg"])
    sigci = float(hb["compressive_strength"]) / 1000.0
    assert abs(fit.low_mpa - (-float(hb["s"]) * sigci / float(hb["mb"]))) < 1e-12 and fit.kind == mr.EQUIVALENT


def test_residual_fit_matches_ormas() -> None:
    """RF-14: the residual constants over the same range; here they are those of the ORMAS case."""

    from ogr_data.core import material_results as mr
    from ogr_data.core.models import defaults

    params = _ormas_params(gsi=60.0, set_residual_to_peak=False, gsi_residual=50.0, mi_residual=10.0, d_residual=0.0)
    peak = mr.mc_fit("generalized_hoek_brown", params, ORMAS_SIG3MAX)
    residual = mr.mc_fit("generalized_hoek_brown", params, ORMAS_SIG3MAX, residual=True)
    assert _close(residual.cohesion_mpa, 1.4941) and _close(residual.friction_deg, 30.52)
    assert peak.cohesion_mpa > residual.cohesion_mpa and residual.high_mpa == ORMAS_SIG3MAX
    # residual set to peak: the residual fit is the peak one
    same = _ormas_params(gsi=60.0, gsi_residual=20.0)  # set_residual_to_peak stays True
    assert mr.mc_fit("generalized_hoek_brown", same, ORMAS_SIG3MAX, residual=True) == mr.mc_fit(
        "generalized_hoek_brown", same, ORMAS_SIG3MAX)
    # classic Hoek-Brown: residual mb and s, a = 0.5
    hb = defaults("hoek_brown")
    hb.update({"compressive_strength": 30000.0, "mb": 3.0, "s": 0.01, "set_residual_to_peak": False,
               "residual_mb": 1.5, "residual_s": 0.002})
    low = dict(hb, mb=1.5, s=0.002, set_residual_to_peak=True)
    assert mr.mc_fit("hoek_brown", hb, ORMAS_SIG3MAX, residual=True) == mr.mc_fit("hoek_brown", low, ORMAS_SIG3MAX)
    assert mr.hb_terms("hoek_brown", hb, ORMAS_SIG3MAX, residual=True) == (30.0, 1.5, 0.002, 0.5)
    assert mr.hb_terms("hoek_brown", hb, ORMAS_SIG3MAX) == (30.0, 3.0, 0.01, 0.5)


def test_best_fit_criteria_use_one_fit() -> None:
    """RF-6: Power Curve and Barton-Bandis, the least-squares line over the curve of the range (no external reference)."""

    from ogr_data.core import criteria_envelopes as ce
    from ogr_data.core import material_results as mr
    from ogr_data.core import samplers
    from ogr_data.core.models import defaults

    for criterion in ("power_curve", "barton_bandis"):
        params = defaults(criterion)
        normal, shear = ce.shear_curve(criterion, params, ORMAS_SIG3MAX)
        direct = samplers.best_fit_mc(normal, shear)
        fit = mr.mc_fit(criterion, params, ORMAS_SIG3MAX)
        assert (fit.cohesion_mpa, fit.friction_deg) == (direct.cohesion_mpa, direct.friction_deg)
        assert fit.kind == mr.BEST_FIT and fit.variable == "sigma_n"
        assert (fit.low_mpa, fit.high_mpa) == (float(normal[0]), float(normal[-1]))  # the range the fit used
        computed = mr.computed(criterion, params, ORMAS_SIG3MAX)
        overlay = mr.overlay_mc(criterion, params, ORMAS_SIG3MAX)
        assert (fit.cohesion_mpa, fit.friction_deg) == (computed["c_mpa"], computed["phi_deg"])
        assert (fit.cohesion_mpa, fit.friction_deg) == (overlay.cohesion_mpa, overlay.friction_deg)
        # their residual fields enter no calculation (spec 026): no residual fit
        assert mr.mc_fit(criterion, params, ORMAS_SIG3MAX, residual=True) is None
    # Barton-Bandis is fitted up to JCS when sig3max is beyond it
    bb = defaults("barton_bandis")
    bb["jcs"] = 2000.0  # 2 MPa
    assert mr.mc_fit("barton_bandis", bb, ORMAS_SIG3MAX).high_mpa == 2.0


def test_no_fit_says_why() -> None:
    """RF-12: a criterion without a fit, or inputs that give none, with a fixed reason."""

    from ogr_data.core import material_results as mr
    from ogr_data.core.models import CRITERIA, defaults

    for criterion in CRITERIA:
        params = defaults(criterion)
        reason = mr.no_fit_reason(criterion, params, ORMAS_SIG3MAX)
        if criterion in mr.FIT_CRITERIA:
            assert reason is None and mr.mc_fit(criterion, params, ORMAS_SIG3MAX) is not None, criterion
        else:
            assert reason == mr.NO_FIT_REASONS["criterion"] and mr.mc_fit(criterion, params, ORMAS_SIG3MAX) is None
    assert mr.FIT_CRITERIA == ("generalized_hoek_brown", "hoek_brown", "power_curve", "barton_bandis")
    # spec 030: a Generalized Hoek-Brown input out of range
    assert mr.no_fit_reason("generalized_hoek_brown", _ormas_params(gsi=0.0), ORMAS_SIG3MAX) == mr.NO_FIT_REASONS["inputs"]
    assert mr.no_fit_reason("generalized_hoek_brown", _ormas_params(sigci=-1.0), ORMAS_SIG3MAX) == mr.NO_FIT_REASONS["inputs"]
    # parameters that give no envelope (classic Hoek-Brown without strength)
    hb = defaults("hoek_brown")
    hb["compressive_strength"] = 0.0
    assert mr.no_fit_reason("hoek_brown", hb, ORMAS_SIG3MAX) == mr.NO_FIT_REASONS["envelope"]
    assert len(set(mr.NO_FIT_REASONS.values())) == 3 and all("Mohr-Coulomb" in r for r in mr.NO_FIT_REASONS.values())

# ------------------------------------------------------- T4: groups and rows


def _material(criterion: str, parameters: dict | None = None, sig3max_mpa: float = ORMAS_SIG3MAX, mode: str = "custom"):
    from ogr_data.core import project
    from ogr_data.core.models import defaults

    params = defaults(criterion)
    params.update(parameters or {})
    m = project.Material(name="Rock", criterion=criterion, parameters=params, sig3max_mpa=sig3max_mpa)
    m.application.mode = mode
    return m


def _shape(groups) -> list[tuple[str, list[str]]]:
    return [(g.title, [row.key for row in g.rows]) for g in groups]


def test_groups_by_criterion() -> None:
    """RF-1 to RF-8: which groups a material has, in which order, with which rows."""

    from ogr_data.core import result_groups as rg
    from ogr_data.core.models import CRITERIA

    fit = ("Mohr-Coulomb Fit", ["c", "phi", "range", "application"])
    # RF-2: Generalized Hoek-Brown by GSI, the four groups (Ei with the default method, which reads it)
    by_gsi = rg.groups(_material("generalized_hoek_brown", _ormas_params()))
    assert _shape(by_gsi) == [
        ("Hoek-Brown Classification", ["sigci", "gsi", "mi", "d", "ei"]),
        ("Hoek-Brown Criterion", ["mb", "s", "a"]),
        fit,
        ("Rock Mass Parameters", ["sigt", "sigc", "sigcm", "erm"]),
    ]
    assert [g.key for g in by_gsi] == list(rg.GROUP_KEYS)
    # RF-3: by mb, s, a there is no classification and sigci goes with the criterion
    direct = rg.groups(_material("generalized_hoek_brown", _ormas_params(define_by="mb, s, a", mb=1.6768, s=0.0039, a=0.5057)))
    assert _shape(direct) == [
        ("Hoek-Brown Criterion", ["sigci", "mb", "s", "a"]),
        fit,
        ("Rock Mass Parameters", ["sigt", "sigc", "sigcm", "erm"]),
    ]
    # RF-3, RF-7: classic Hoek-Brown, sigci with the criterion (a = 0.5) and sigcm alone
    hb = rg.groups(_material("hoek_brown"))
    assert _shape(hb) == [
        ("Hoek-Brown Criterion", ["compressive_strength", "mb", "s", "a"]),
        fit,
        ("Rock Mass Parameters", ["sigcm"]),
    ]
    assert dict((r.key, r.value) for r in hb[0].rows)["a"] == 0.5
    # RF-6: Power Curve and Barton-Bandis, the fit alone
    for criterion in ("power_curve", "barton_bandis"):
        assert _shape(rg.groups(_material(criterion))) == [fit], criterion
    # RF-8: the other criteria have no groups (the window keeps its message)
    for criterion in CRITERIA:
        if criterion not in ("generalized_hoek_brown", "hoek_brown", "power_curve", "barton_bandis"):
            assert rg.groups(_material(criterion)) == [], criterion
    # U2: no group above 7 +- 2 rows
    assert max(len(g.rows) for g in by_gsi + direct + hb) <= 5
    # panel labels: every row has a distinct one inside its material
    for groups in (by_gsi, direct, hb):
        labels = [rg.label_text(row, short=True) for g in groups for row in g.rows]
        assert len(labels) == len(set(labels)), labels
    # spec 030 RF-5: inputs out of range give no groups but an error the caller reports
    try:
        rg.groups(_material("generalized_hoek_brown", _ormas_params(gsi=0.0)))
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_ei_only_when_the_method_uses_it() -> None:
    """RF-2: Ei is listed only with the Erm method that reads it (generalized Hoek & Diederichs 2006)."""

    from ogr_data.core import hoek_brown as hb
    from ogr_data.core import result_groups as rg
    from ogr_data.core.models import MODULUS_METHODS

    inp = hb.HbInput(sigci=30.0, gsi=50.0, mi=10.0)
    other = hb.HbInput(sigci=30.0, gsi=50.0, mi=10.0, ei=24000.0)
    for method, label in zip(hb.ModulusMethod, MODULUS_METHODS):
        moves = hb.rock_mass_modulus(inp, method) != hb.rock_mass_modulus(other, method)
        assert hb.uses_ei(method) == moves, method  # the rule is what the formulas do
        keys = [r.key for r in rg.groups(_material("generalized_hoek_brown", _ormas_params(modulus_method=label)))[0].rows]
        assert ("ei" in keys) == moves, label
    assert [hb.uses_ei(m) for m in hb.ModulusMethod] == [True, False, False]


def test_origin_lines() -> None:
    """RF-4, RF-5, RF-6: each group says where its values come from."""

    from ogr_data.core import result_groups as rg

    by_gsi = {g.key: g for g in rg.groups(_material("generalized_hoek_brown", _ormas_params(), mode="general"))}
    assert by_gsi["classification"].origin == ""
    assert rg.origin_text(by_gsi["criterion"]) == "Calculated from GSI, mi and D (Hoek et al. 2002, eqs. 3-5)"
    assert rg.origin_text(by_gsi["mc_fit"]) == "Equivalent over sigt < sigma3 < sig3max (Hoek et al. 2002, eqs. 12-13)"
    assert rg.origin_text(by_gsi["rock_mass"]) == "Erm: Generalized Hoek & Diederichs (2006)"  # RF-7: Erm with its method
    simplified = {g.key: g for g in rg.groups(_material("generalized_hoek_brown", _ormas_params(
        modulus_method="Simplified Hoek & Diederichs (2006)")))}
    assert rg.origin_text(simplified["rock_mass"]) == "Erm: Simplified Hoek & Diederichs (2006)"
    direct = {g.key: g for g in rg.groups(_material("generalized_hoek_brown", _ormas_params(
        define_by="mb, s, a", mb=1.6768, s=0.0039, a=0.5057, erm=4000000.0)))}
    assert rg.origin_text(direct["criterion"]) == "Entered by the user (Define by mb, s, a)"
    assert rg.origin_text(direct["rock_mass"]) == "Erm entered by the user"
    hb = {g.key: g for g in rg.groups(_material("hoek_brown"))}
    assert rg.origin_text(hb["criterion"]) == "mb and s entered by the user; a = 0.5 (Hoek et al. 2002, eq. 1)"
    assert hb["rock_mass"].origin == ""
    for criterion in ("power_curve", "barton_bandis"):
        (only,) = rg.groups(_material(criterion))
        assert rg.origin_text(only) == "Least-squares best fit over the range"
    # RF-5: the application that sets sig3max, and the range in the stress of the fit
    rows = {r.key: r for r in by_gsi["mc_fit"].rows}
    assert rows["application"].value == "General" and rows["range"].symbol == "sigma3"
    assert rows["range"].value == (by_gsi["rock_mass"].rows[0].value, ORMAS_SIG3MAX)  # from sigt to sig3max
    (only,) = rg.groups(_material("power_curve"))
    rows = {r.key: r for r in only.rows}
    assert rows["application"].value == "Custom" and rows["range"].symbol == "sigma_n" and rows["range"].value == (0.0, ORMAS_SIG3MAX)
    # the origin translates the labels it names
    spanish = {"Erm: {0}": "Erm: {0}", "Generalized Hoek & Diederichs (2006)": "Hoek y Diederichs generalizado (2006)"}
    assert rg.origin_text(by_gsi["rock_mass"], lambda t: spanish.get(t, t)) == "Erm: Hoek y Diederichs generalizado (2006)"


def test_erm_not_computed_has_its_reason() -> None:
    """RF-7: by mb, s, a without an Erm typed, the row says so and the group gives the reason (spec 028 RF-6)."""

    from ogr_data.core import result_groups as rg

    params = _ormas_params(define_by="mb, s, a", mb=1.6768, s=0.0039, a=0.5057)  # erm = 0: not given
    rock = rg.groups(_material("generalized_hoek_brown", params))[-1]
    erm = rock.rows[-1]
    assert erm.key == "erm" and erm.kind == rg.TEXT and erm.value == rg.NOT_COMPUTED == "not computed"
    assert rg.origin_text(rock).startswith("No Erm:") and "mb, s, a" in rg.origin_text(rock)
    # the other groups and rows are there as always
    assert [r.key for r in rock.rows] == ["sigt", "sigc", "sigcm", "erm"] and rock.rows[2].kind == rg.STRESS
    # every text the interface must translate is listed
    for group in rg.groups(_material("generalized_hoek_brown", params)):
        assert group.title in rg.TEXTS and (not group.origin or group.origin in rg.TEXTS)

# ------------------------------------------------- T5: the text of the groups


def test_groups_match_ormas() -> None:
    """RNF: the values of the groups against ORMAS V2.0 (01_ormas_default.png), 0.5 %."""

    from ogr_data.core import result_groups as rg

    groups = {g.key: g for g in rg.groups(_material("generalized_hoek_brown", _ormas_params()))}
    values = {row.key: row.value for g in groups.values() for row in g.rows}
    # the inputs shown again are the ones typed
    assert (values["sigci"], values["gsi"], values["mi"], values["d"], values["ei"]) == (30.0, 50.0, 10.0, 0.0, 12000.0)
    for key, expected in (("mb", 1.6768), ("a", 0.5057), ("sigt", -0.0692), ("sigc", 1.8068), ("sigcm", 5.2300),
                          ("c", 1.4941), ("phi", 30.52), ("erm", 3686.23)):
        assert _close(values[key], expected), (key, values[key], expected)
    # ORMAS shows s with 4 decimals (0.0039): 0.5 % of it is less than its rounding
    assert round(values["s"], 4) == 0.0039
    assert values["range"] == (values["sigt"], ORMAS_SIG3MAX)
    # as written in MPa: what ORMAS shows, to its decimals
    text = {row.key: rg.value_text(row, "MPa") for g in groups.values() for row in g.rows}
    assert text["c"].startswith("1.4941") and text["c"].endswith(" MPa") and text["phi"].startswith("30.51") and text["phi"].endswith("°")
    assert text["sigcm"].startswith("5.23") and text["erm"].startswith("3686.23") and text["mb"].startswith("1.6767")


def test_group_text_by_unit() -> None:
    """RF-10 (U8): one text for the panel and the report, in the display unit, with symbols or names."""

    from ogr_data.core import result_groups as rg
    from ogr_data.core import units
    from ogr_data.core.numbers import format_number, symbols

    groups = rg.groups(_material("generalized_hoek_brown", _ormas_params(), mode="general"))
    fit = next(g for g in groups if g.key == "mc_fit")
    c, phi, stress_range, app = fit.rows
    for unit in ("kPa", "MPa"):
        short = dict(rg.text_rows(fit, unit, short=True))
        assert short["c"] == units.stress_text(c.value, unit) and short["phi"] == f"{format_number(phi.value, 'angle')}°"
        low, high = stress_range.value
        assert short["sigma3"] == f"{format_number(units.to_display(low, unit))} to {units.stress_text(high, unit)}"
        assert short["Application"] == "General"
        named = dict(rg.text_rows(fit, unit))
        assert list(named) == ["Equivalent cohesion c", "Equivalent friction angle phi", "Range of sigma3", "Application"]
        assert list(named.values()) == list(short.values())  # the same values under either label
    assert dict(rg.text_rows(fit, "kPa", short=True))["sigma3"].endswith(" to 7500 kPa")
    # the panel's labels become symbols; no internal key is shown (U8)
    labels = [symbols(label) for g in groups for label, _ in rg.text_rows(g, "kPa", short=True)]
    assert labels == ["σci", "GSI", "mi", "D", "Ei", "mb", "s", "a", "c", "φ", "σ₃", "Application", "σt", "σc", "σcm", "Erm"]
    # the flat list of derived results leaves out the inputs and the range
    listed = [label for g in groups for label, _ in rg.text_rows(g, "kPa", short=True, listed_only=True)]
    assert listed == ["mb", "s", "a", "c", "phi", "sigt", "sigc", "sigcm", "Erm"]
    # translated: the range and the fixed texts; numbers stay as they are
    spanish = {"{0} to {1}": "de {0} a {1}", "General": "General", "Equivalent cohesion c": "Cohesión equivalente c"}
    es = dict(rg.text_rows(fit, "kPa", lambda t: spanish.get(t, t)))
    assert es["Cohesión equivalente c"] == units.stress_text(c.value, "kPa") and es["Range of sigma3"].startswith("de ")
    # the API's values: kPa and degrees
    api = rg.api_values(fit)
    assert api["c_kpa"] == c.value * 1000.0 and api["phi_deg"] == phi.value and api["application"] == "General"
    assert api["range_kpa"] == [low * 1000.0, 7500.0]
    # Power Curve: the range is in the normal stress
    (only,) = rg.groups(_material("power_curve"))
    assert [symbols(label) for label, _ in rg.text_rows(only, "kPa", short=True)] == ["c", "φ", "σn", "Application"]
    assert dict(rg.text_rows(only, "kPa"))["Range of sigma_n"] == "0 to 7500 kPa"

# -------------------------------------------------------------- T6: report

_TITLES = ["Hoek-Brown Classification", "Hoek-Brown Criterion", "Mohr-Coulomb Fit", "Rock Mass Parameters"]
_TITLES_ES = ["Clasificación de Hoek-Brown", "Criterio de Hoek-Brown", "Ajuste de Mohr-Coulomb", "Parámetros del macizo rocoso"]


def _project_of(*materials, unit: str = "MPa"):
    from ogr_data.core import project

    proj = project.Project.new()
    proj.materials[:] = list(materials)
    proj.stress_unit = unit
    return proj


def _in_order(text: str, pieces) -> bool:
    positions = [text.find(piece) for piece in pieces]
    return -1 not in positions and positions == sorted(positions)


def _named(criterion: str, name: str, parameters: dict | None = None):
    material = _material(criterion, parameters)
    material.name = name
    return material


def test_report_groups() -> None:
    """RF-10: the report shows the groups of the panel: same titles, order and values."""

    import html
    import re

    from ogr_data.core import report
    from ogr_data.core import result_groups as rg
    from ogr_data.core.numbers import symbols
    from ogr_data.gui.i18n import translator

    rock = _named("generalized_hoek_brown", "Rock", _ormas_params())
    proj = _project_of(rock, _named("power_curve", "Joint"), _named("mohr_coulomb", "Soil"),
                       _named("generalized_hoek_brown", "Wrong", _ormas_params(gsi=0.0)))
    document = report.build_html(proj, report.ReportViews())
    models = document[document.index('id="material_models"'):]
    ghb, curve, soil, wrong = models.split("<h3>")[1:]  # one block per material
    headings = [f"<h4>{title}</h4>" for title in _TITLES]
    assert _in_order(ghb, headings) and "<h4>Computed</h4>" not in ghb
    # every row of the core's groups, written as the core writes it (the panel does the same)
    for group in rg.groups(rock):
        for label, value in rg.text_rows(group, "MPa"):
            cell = f"<th>{html.escape(symbols(label))}</th><td>{html.escape(symbols(value))}</td>"
            assert cell in ghb, cell
        if group.origin:
            assert html.escape(symbols(rg.origin_text(group))) in ghb, group.key
    # the ORMAS case, as the report reads (01_ormas_default.png)
    for label, shown in (("mb", r"1\.6767\d*"), ("s", r"0\.0038\d*"), ("a", r"0\.5057\d*"),
                         ("Tensile strength σt", r"-0\.0691\d* MPa"), ("Uniaxial compressive strength σc", r"1\.8068\d* MPa"),
                         ("Global strength σcm", r"5\.23\d* MPa"), ("Equivalent cohesion c", r"1\.4941\d* MPa"),
                         ("Equivalent friction angle φ", r"30\.51\d*°"), ("Rock mass modulus Erm", r"3686\.23 MPa")):
        assert re.search(f"<th>{re.escape(label)}</th><td>{shown}</td>", ghb), label
    assert "<th>Range of σ₃</th><td>-0.0691672 to 7.5 MPa</td>" in ghb and "<th>Application</th><td>Custom</td>" in ghb
    # RF-6: Power Curve, the fit alone and said to be a least-squares one
    assert headings[2] in curve and not any(h in curve for h in (headings[0], headings[1], headings[3]))
    assert "Best-fit MC cohesion c" in curve and "Least-squares best fit over the range" in curve
    assert "<th>Range of σn</th><td>0 to 7.5 MPa</td>" in curve
    # RF-8: no groups for a criterion without derived results
    assert not any(h in soil for h in headings) and "<h4>Computed</h4>" not in soil
    # inputs out of range: no groups, and the report says the computation is not available
    assert not any(h in wrong for h in headings) and "not available (" in wrong
    # Spanish (spec 024): the same groups, translated, with the decimal comma
    es = report.build_html(proj, report.ReportViews(), translate=translator("es"), lang="es", decimal=",")
    ghb_es = es[es.index('id="material_models"'):].split("<h3>")[1]
    assert _in_order(ghb_es, [f"<h4>{title}</h4>" for title in _TITLES_ES])
    assert re.search(r"<th>Cohesión equivalente c</th><td>1,4941\d* MPa</td>", ghb_es)
    assert "<td>de -0,0691672 a 7,5 MPa</td>" in ghb_es and "Calculados con GSI, mi y D" in ghb_es
    # the flat list of derived results is the same rows, without the inputs and the range
    flat = report.computed_rows(rock, "MPa")
    assert [label for label, _ in flat] == ["mb", "s", "a", "Equivalent cohesion c", "Equivalent friction angle phi",
                                           "Tensile strength sigt", "Uniaxial compressive strength sigc",
                                           "Global strength sigcm", "Rock mass modulus Erm"]
    listed = [row for g in rg.groups(rock) for row in rg.text_rows(g, "MPa", listed_only=True)]
    assert flat == listed
    # Erm not computed: one text for the panel and the report (it was a longer one in the report)
    direct = _named("generalized_hoek_brown", "Direct", _ormas_params(define_by="mb, s, a", mb=1.6768, s=0.0039, a=0.5057))
    assert dict(report.computed_rows(direct, "MPa"))["Rock mass modulus Erm"] == "not computed" == report.ERM_NOT_COMPUTED


def test_report_view_groups() -> None:
    """RF-10: a graph view keeps the groups of its material; a view without them is written as before."""

    import tempfile
    from pathlib import Path

    from ogr_data.api import Workspace, call
    from ogr_data.core import report
    from ogr_data.core import result_groups as rg
    from ogr_data.gui.i18n import translator

    rock = _named("generalized_hoek_brown", "Rock", _ormas_params())
    view = report.ReportView(title="Rock - Strength Graphs", material="Rock", criterion="Generalized Hoek Brown",
                             stress_unit="MPa", parameters=report.parameter_rows(rock, "MPa"),
                             result_groups=rg.groups(rock))
    legacy = report.ReportView(title="Old view", results=[("mb", "7.6")])
    proj = _project_of(rock)
    document = report.build_html(proj, [view, legacy])
    views = document[document.index('id="views"'):document.index('id="material_models"')]
    first, second = views.split('<div class="view"')[1:]
    assert _in_order(first, [f"<h4>{title}</h4>" for title in _TITLES]) and "<h4>Computed</h4>" not in first
    assert "<td>1.49414 MPa</td>" in first and "Erm: Generalized Hoek &amp; Diederichs (2006)" in first
    assert "<h4>Computed</h4>" in second and "<td>7.6</td>" in second
    # the view is a snapshot: editing the material later does not change it
    rock.parameters["gsi"] = 70.0
    again = report.build_html(proj, [view])
    assert "<td>1.49414 MPa</td>" in again[again.index('id="views"'):again.index('id="material_models"')]
    # translated when the report is written, with its decimal separator
    es = report.build_html(proj, [view], translate=translator("es"), lang="es", decimal=",")
    es_views = es[es.index('id="views"'):es.index('id="material_models"')]
    assert _in_order(es_views, [f"<h4>{title}</h4>" for title in _TITLES_ES]) and "<td>1,49414 MPa</td>" in es_views
    # the API's views bring the groups too
    ws = Workspace(database_path=Path(tempfile.gettempdir()) / "ogr_data_test_no_db.json")
    call(ws, "project_new", title="032")
    call(ws, "material_set", criterion="generalized_hoek_brown", parameters={"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0},
         application_mode="custom", sig3max_kpa=7500.0)
    with tempfile.TemporaryDirectory() as tmp:
        ws.workdir = Path(tmp)
        out = call(ws, "report_generate", path="report", views=["0"], unit="MPa")
        written = Path(out["saved_to"]).read_text(encoding="utf-8")
    api_views = written[written.index('id="views"'):written.index('id="material_models"')]
    assert _in_order(api_views, [f"<h4>{title}</h4>" for title in _TITLES]) and "<td>1.49414 MPa</td>" in api_views

# --------------------------------------------------------------- T7: the panel


def test_panel_shows_groups() -> None:
    """RF-1, RF-9: the panel lays out titled groups, reusing its labels, and still gives the flat list."""

    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QApplication, QScrollArea

    from ogr_data.gui.results_panel import PanelGroup, ResultsPanel, two_lines

    app = QApplication.instance() or QApplication([])
    action = QAction("Create Equivalent Mohr-Coulomb Material")
    action.setToolTip("why")
    panel = ResultsPanel(fit_action=action)
    try:
        panel.resize(240, 700)
        panel.show()
        four = [
            PanelGroup("classification", "Hoek-Brown Classification", "", [("sigci", "30 MPa", "tip sigci"), ("GSI", "50", "")]),
            PanelGroup("criterion", "Hoek-Brown Criterion", "Calculated from GSI, mi and D", [("mb", "1.67677", "tip mb")]),
            PanelGroup("mc_fit", "Mohr-Coulomb Fit", "Equivalent over sigt < sigma3 < sig3max",
                       [("c", "1.49414 MPa", ""), ("phi", "30.5151 deg", ""), ("sigma3", "-0.0691672 to 7.5 MPa", "")]),
            PanelGroup("rock_mass", "Rock Mass Parameters", "Erm: method", [("sigt", "-0.0691672 MPa", ""), ("Erm", "3686.23 MPa", "")]),
        ]
        panel.set_groups("Rock (Generalized Hoek Brown)", four)
        app.processEvents()
        # titles in order, each above its rows; symbols written as the screen shows them (spec 025e)
        assert [title for title, _ in panel.groups()] == [g.title for g in four]
        assert panel.groups()[2][1] == [("c", "1.49414 MPa"), ("φ", "30.5151°"), ("σ₃", "-0.0691672 to 7.5 MPa")]
        assert panel.origin("mc_fit") == "Equivalent over σt < σ₃ < σ₃max" and panel.origin("classification") == ""
        assert panel.rows() == [("σci", "30 MPa"), ("GSI", "50"), ("mb", "1.67677"), ("c", "1.49414 MPa"), ("φ", "30.5151°"),
                                ("σ₃", "-0.0691672 to 7.5 MPa"), ("σt", "-0.0691672 MPa"), ("Erm", "3686.23 MPa")]
        sections = [panel._sections[key] for key in ("classification", "criterion", "mc_fit", "rock_mass")]
        assert all(s.isVisibleTo(panel) and s.title.isVisibleTo(panel) for s in sections)
        tops = [s.mapTo(panel, s.rect().topLeft()).y() for s in sections]
        assert tops == sorted(tops) and len(set(tops)) == 4
        assert not sections[0].origin.isVisibleTo(panel) and sections[1].origin.isVisibleTo(panel)
        assert sections[0].shown_rows() == [("σci", "30 MPa"), ("GSI", "50")] and sections[0].tooltips() == ["tip sigci", ""]
        text = panel.results_text()
        assert "Mohr-Coulomb Fit" in text and "c = 1.49414 MPa" in text and "Erm = 3686.23 MPa" in text
        # the button of the fit is its action: text (whole, on two lines), state, reason; it sits in the fit's group
        button = panel.fit_button
        assert sections[2].isAncestorOf(button) and button.isVisibleTo(panel)
        assert button.text().replace("\n", " ") == "Create Equivalent Mohr-Coulomb Material" and button.text().count("\n") == 1
        assert button.isEnabled() and button.toolTip() == "why"
        action.setEnabled(False)
        action.setToolTip("no fit")
        assert not button.isEnabled() and button.toolTip() == "no fit"
        fired = []
        action.setEnabled(True)
        action.triggered.connect(lambda: fired.append(1))
        button.click()
        assert fired == [1]
        # from four groups to one: nothing of the others is left on screen
        panel.set_groups("Joint (Power Curve)", [PanelGroup("mc_fit", "Mohr-Coulomb Fit", "Least-squares best fit over the range",
                                                            [("c", "0.1 MPa", ""), ("phi", "35 deg", "")])])
        app.processEvents()
        assert [s.isVisibleTo(panel) for s in sections] == [False, False, True, False]
        assert sections[2].shown_rows() == [("c", "0.1 MPa"), ("φ", "35°")] and panel.rows() == [("c", "0.1 MPa"), ("φ", "35°")]
        # a message instead of groups (RF-8): no group stays
        panel.set_message("Soil (Mohr Coulomb)", "This criterion has no derived parameters.")
        app.processEvents()
        assert not any(s.isVisibleTo(panel) for s in sections) and panel.rows() == [] and panel.groups() == []
        assert panel.results_text() == "This criterion has no derived parameters." and panel._note.isVisibleTo(panel)
        # and back, the note is gone
        panel.set_groups("Rock", four)
        app.processEvents()
        assert not panel._note.isVisibleTo(panel) and len(panel.groups()) == 4
        # everything lives in a vertical scroll area: a low window scrolls instead of growing (U1 keeps the bar off when it fits)
        scroll = panel.findChild(QScrollArea)
        assert scroll is not None and scroll.widgetResizable() and scroll.isAncestorOf(panel.copy_button)
        assert not scroll.verticalScrollBar().isVisible()
        panel.resize(240, 150)
        app.processEvents()
        assert scroll.verticalScrollBar().isVisible() and panel.minimumSizeHint().height() < 150
        assert two_lines("Crear material Mohr-Coulomb equivalente") == "Crear material\nMohr-Coulomb equivalente"
        assert two_lines("Copy") == "Copy"
    finally:
        panel.close()
        panel.deleteLater()
        app.processEvents()


# --------------------------------------------------------- window helpers

from contextlib import contextmanager  # noqa: E402


@contextmanager
def _window(stress_unit: str = "kPa", language: str = "en", size: tuple[int, int] | None = None):
    from PySide6.QtWidgets import QApplication

    from ogr_data.gui import i18n
    from ogr_data.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    i18n.set_language(language)
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    try:
        w._set_stress_unit(stress_unit)
        if size is not None:
            w.resize(*size)
        w.show()
        app.processEvents()
        yield w, app
    finally:
        w._set_stress_unit("kPa")
        w.close()
        w.deleteLater()
        app.processEvents()
        i18n.set_language("en")


def _choose(w, combo, data) -> None:
    combo.setCurrentIndex(combo.findData(data))


def _ormas_window(w, app, unit_mpa: float = ORMAS_SIG3MAX) -> None:
    """The ORMAS case in the form: Generalized Hoek-Brown, Custom, sig3max 7.5 MPa."""

    from ogr_data.core import units

    _choose(w, w._criterion_combo, "generalized_hoek_brown")
    _choose(w, w._application_combo, "custom")
    w._sig3max.setValue(units.to_display(unit_mpa, w._stress_unit))
    w.set_form_values({"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0, "ei": 12000000.0})
    app.processEvents()


# ------------------------------------------------- T8: the window shows groups


def test_window_groups_by_criterion() -> None:
    """RF-1 to RF-7: the panel of each criterion, with the ORMAS values."""

    with _window("MPa") as (w, app):
        _ormas_window(w, app)
        groups = w._results.groups()
        assert [title for title, _ in groups] == _TITLES
        assert [[label for label, _ in rows] for _, rows in groups] == [
            ["σci", "GSI", "mi", "D", "Ei"], ["mb", "s", "a"], ["c", "φ", "σ₃", "Application"], ["σt", "σc", "σcm", "Erm"]]
        values = dict(w._results.rows())
        # ORMAS V2.0 (01_ormas_default.png)
        assert values["σci"] == "30 MPa" and values["GSI"] == "50" and values["Ei"] == "12000 MPa"
        for label, start in (("mb", "1.6767"), ("s", "0.0038"), ("a", "0.5057"), ("σt", "-0.0691"), ("σc", "1.8068"),
                             ("σcm", "5.23"), ("c", "1.4941"), ("φ", "30.51"), ("Erm", "3686.23")):
            assert values[label].startswith(start), (label, values[label])
        assert values["σ₃"] == "-0.0691672 to 7.5 MPa" and values["Application"] == "Custom"
        assert w._results.origin("criterion").startswith("Calculated from GSI, mi and D")
        assert w._results.origin("mc_fit").startswith("Equivalent over σt < σ₃ < σ₃max")
        assert w._results.origin("rock_mass") == "Erm: Generalized Hoek & Diederichs (2006)"
        # RF-5: the application that sets sig3max is said
        _choose(w, w._application_combo, "general")
        app.processEvents()
        assert dict(w._results.rows())["Application"] == "General"
        # RF-2: Ei leaves the classification with a method that does not read it
        w._widgets["modulus_method"].setCurrentIndex(1)
        app.processEvents()
        assert [label for label, _ in w._results.groups()[0][1]] == ["σci", "GSI", "mi", "D"]
        assert w._results.origin("rock_mass").startswith("Erm: Simplified")
        w._widgets["modulus_method"].setCurrentIndex(0)
        # RF-3, RF-4, RF-7: by mb, s, a there is no classification; Erm is not computed, with its reason
        _choose(w, w._widgets["define_by"], "mb, s, a")
        app.processEvents()
        groups = w._results.groups()
        assert [title for title, _ in groups] == _TITLES[1:] and [label for label, _ in groups[0][1]] == ["σci", "mb", "s", "a"]
        assert w._results.origin("criterion").startswith("Entered by the user")
        assert dict(w._results.rows())["Erm"] == "not computed" and w._results.origin("rock_mass").startswith("No Erm:")
        # classic Hoek-Brown: sigci with the criterion, a = 0.5 said to be fixed, sigcm alone
        _choose(w, w._criterion_combo, "hoek_brown")
        app.processEvents()
        groups = w._results.groups()
        assert [title for title, _ in groups] == _TITLES[1:]
        assert [label for label, _ in groups[0][1]] == ["σci", "mb", "s", "a"] and dict(groups[0][1])["a"] == "0.5"
        assert "a = 0.5" in w._results.origin("criterion") and [label for label, _ in groups[2][1]] == ["σcm"]
        # RF-6: Power Curve and Barton-Bandis, the fit alone, said to be a least-squares one
        for criterion in ("power_curve", "barton_bandis"):
            _choose(w, w._criterion_combo, criterion)
            app.processEvents()
            groups = w._results.groups()
            assert [title for title, _ in groups] == ["Mohr-Coulomb Fit"], criterion
            assert [label for label, _ in groups[0][1]] == ["c", "φ", "σn", "Application"]
            assert w._results.origin("mc_fit") == "Least-squares best fit over the range"


def test_window_matches_report() -> None:
    """RF-10: the panel and the report show the same groups: titles, order and values, in both languages."""

    import html
    import re

    from ogr_data.core import report
    from ogr_data.core.numbers import symbols
    from ogr_data.gui import i18n
    from ogr_data.gui.report_dialog import ReportGeneratorDialog

    for language, titles in (("en", _TITLES), ("es", _TITLES_ES)):
        with _window("MPa", language) as (w, app):
            _ormas_window(w, app)
            assert [title for title, _ in w._results.groups()] == titles
            dialog = ReportGeneratorDialog(w)
            document = dialog.html()
            dialog.deleteLater()
            block = document[document.index('id="material_models"'):].split("<h3>")[1]
            assert _in_order(block, [f"<h4>{html.escape(title)}</h4>" for title in titles])
            # each group of the panel: the same values, in the same order, under the same title
            parts = re.split(r"<h4>(.*?)</h4>", block)
            by_title = dict(zip(parts[1::2], parts[2::2]))
            for title, rows in w._results.groups():
                cells = re.findall(r"<td>(.*?)</td>", by_title[html.escape(title)])
                assert [html.unescape(c) for c in cells] == [value for _, value in rows], (language, title)
            # and the same origin line
            for key in ("criterion", "mc_fit", "rock_mass"):
                assert html.escape(w._results.origin(key)) in block, (language, key)
            assert i18n.current_language() == language
            # the report's labels name what the panel's symbols stand for
            names = [symbols(name) for name, _ in report.computed_rows(w._current_material(), "MPa", i18n.translator())]
            assert len(names) == 9 and names[0] == "mb"


def test_window_messages_stay() -> None:
    """RF-8 and spec 030 RF-5: no groups for a criterion without results nor with an input out of range."""

    from ogr_data.gui.i18n import tr

    with _window() as (w, app):
        assert w._criterion_combo.currentData() == "mohr_coulomb"
        assert w._results.groups() == [] and "no derived parameters" in w._results.results_text()
        _ormas_window(w, app)
        assert len(w._results.groups()) == 4
        w.set_form_values({"gsi": 0.0})
        app.processEvents()
        assert w._results.groups() == [] and w._results.rows() == []
        assert w._results.results_text() == tr("Not computed: correct the values marked in the parameters.")
        w.set_form_values({"gsi": 50.0})
        app.processEvents()
        assert len(w._results.groups()) == 4
        for criterion in ("drucker_prager", "cam_clay", "norsand"):
            _choose(w, w._criterion_combo, criterion)
            app.processEvents()
            assert w._results.groups() == [] and w._results.results_text(), criterion


def test_window_groups_update_fast() -> None:
    """RF-9: a change of a parameter updates the groups in less than 400 ms."""

    import time

    with _window("MPa") as (w, app):
        _ormas_window(w, app)
        before = dict(w._results.rows())
        start = time.perf_counter()
        w.set_form_values({"sigci": 40000.0})
        app.processEvents()
        elapsed = time.perf_counter() - start
        after = dict(w._results.rows())
        assert after["σci"] == "40 MPa" and after["c"] != before["c"] and after["σcm"] != before["σcm"]
        assert after["mb"] == before["mb"]  # sigci does not move mb
    from tests._needs import timing

    timing(elapsed, 0.4, "groups updated after a change of sigci (RF-9)")  # spec 043 RF-11: skipped on CI


# ------------------------------------------------------ T9: tooltips of the rows


def test_every_row_has_a_tooltip() -> None:
    """U11: each row of each group explains itself: definition, unit, and the source with its equation."""

    import html

    from ogr_data.core import parameter_help as ph
    from ogr_data.core import result_groups as rg

    direct = _ormas_params(define_by="mb, s, a", mb=1.6768, s=0.0039, a=0.5057)
    cases = [("generalized_hoek_brown", _ormas_params()), ("generalized_hoek_brown", direct),
             ("generalized_hoek_brown", dict(direct, erm=4000000.0)), ("hoek_brown", {}), ("power_curve", {}),
             ("barton_bandis", {})]
    # the core: every row points at a help entry with its definition and where it is stated, in both languages
    for criterion, params in cases:
        for group in rg.groups(_material(criterion, params)):
            for row in group.rows:
                entry = ph.help_for(criterion, row.help_key)
                assert entry is not None, (criterion, row.key, row.help_key)
                assert entry.definition["en"] and entry.definition["es"] and entry.where("en") and entry.where("es")
                if row.help_key.startswith("result."):
                    assert entry.where("es") != entry.where("en"), (criterion, row.help_key)  # written in Spanish too
    # the results of the Hoek-Brown family name their equation of Hoek et al. (2002), as read in the paper
    for key, equation in (("result.mb", "eq. 3"), ("result.s", "eq. 4"), ("result.a", "eq. 5"), ("result.sigt", "eq. 7"),
                          ("result.sigc", "eq. 6"), ("result.sigcm", "eqs. 16-17"), ("result.c", "eq. 13"),
                          ("result.phi", "eq. 12"), ("result.erm", "eq. 11")):
        entry = ph.help_for("generalized_hoek_brown", key)
        assert equation in entry.where("en"), key
        assert equation.replace("eqs.", "ec.").replace("eq.", "ec.") in entry.where("es"), key
    assert "eq. 1" in ph.help_for("hoek_brown", "result.a").where("en")  # a = 0.5: the original criterion
    assert "σt < σ3 < σ3max" in ph.help_for("hoek_brown", "result.range").where("en")
    # the least-squares fit has no published source of its own: its help says it is OGR Data's
    for criterion in ("power_curve", "barton_bandis"):
        for key in ("result.c", "result.phi", "result.range"):
            entry = ph.help_for(criterion, key)
            assert entry.deduced and "OGR Data" in entry.where("en") and "OGR Data" in entry.where("es"), (criterion, key)
        assert "least squares" in ph.help_for(criterion, "result.c").definition["en"]
        assert "mínimos cuadrados" in ph.help_for(criterion, "result.c").definition["es"]
    # the window: every row shown has its tooltip, in both languages
    for language, source, unit_word, eq in (("en", "Source", "Unit", "eq."), ("es", "Fuente", "Unidad", "ec.")):
        with _window("MPa", language) as (w, app):
            _ormas_window(w, app)

            def tooltips() -> dict:
                sections = [s for s in w._results._sections.values() if s.isVisibleTo(w._results)]
                tips = [html.unescape(tip) for s in sections for tip in s.tooltips()]  # rich text: "<" is escaped
                labels = [label for label, _ in w._results.rows()]
                assert len(tips) == len(labels) and all(source in tip for tip in tips), (language, labels, tips)
                return dict(zip(labels, tips))

            tips = tooltips()
            assert f"{eq} 13" in tips["c"] and "MPa" in tips["c"] and unit_word in tips["c"]
            assert f"{eq} 12" in tips["φ"] and "°" in tips["φ"] and f"{eq} 3" in tips["mb"] and "Marinos" in tips["GSI"]
            assert "σt < σ3 < σ3max" in tips["σ₃"] and f"{eq} 7" in tips["σt"] and f"{eq} 11" in tips["Erm"]
            _choose(w, w._widgets["define_by"], "mb, s, a")
            app.processEvents()
            assert "mb" in tooltips()
            for criterion in ("hoek_brown", "power_curve", "barton_bandis"):
                _choose(w, w._criterion_combo, criterion)
                app.processEvents()
                tips = tooltips()
                assert "OGR Data" in tips["c"] if criterion != "hoek_brown" else f"{eq} 13" in tips["c"], criterion


# ------------------------------------------------ T10: the equivalent material


def test_equivalent_material() -> None:
    """RF-13, RF-18: a Mohr-Coulomb material with the c and phi of the fit, the same numbers."""

    from ogr_data.core import criteria_envelopes as ce
    from ogr_data.core import material_factory as factory
    from ogr_data.core import material_results as mr
    from ogr_data.core import project
    from ogr_data.core.models import defaults
    from ogr_data.core.states import FailureState

    rock = _named("generalized_hoek_brown", "Rock", _ormas_params())
    rock.application = project.Application("general", 0.027, 80.0)  # sigci / 4 = 7.5 MPa, the ORMAS range
    rock.stiffness = {**rock.stiffness, "young": 3686230.0, "poisson": 0.25}
    rock.failure_states.append(FailureState())
    fit = mr.mc_fit(rock.criterion, rock.parameters, rock.sig3max_mpa)
    new = factory.equivalent_mc(rock, "Rock (equivalent MC)")
    p = new.parameters
    assert new.criterion == "mohr_coulomb" and new.name == "Rock (equivalent MC)"
    # the same numbers as the fit (kPa in the registry), and those of ORMAS V2.0: 1.4941 MPa, 30.52 deg
    assert p["peak_cohesion"] == fit.cohesion_mpa * 1000.0 and p["peak_friction"] == fit.friction_deg
    assert _close(p["peak_cohesion"], 1494.1) and _close(p["peak_friction"], 30.52)
    # tensile strength 0, peak and residual: the fit defines c and phi only
    assert p["peak_tensile"] == 0.0 and p["residual_tensile"] == 0.0
    # the original has its residual equal to peak: so has the equivalent (RF-14)
    assert p["set_residual_to_peak"] is True
    assert (p["residual_cohesion"], p["residual_friction"]) == (p["peak_cohesion"], p["peak_friction"])
    # the rest are the registry defaults of Mohr-Coulomb
    base = defaults("mohr_coulomb")
    assert set(p) == set(base) and p["material_type"] == base["material_type"] and p["dilation"] == base["dilation"]
    # same stiffness (a copy), Custom with the same sig3max; the test data stay with the original
    assert new.stiffness == rock.stiffness and new.stiffness is not rock.stiffness
    assert new.application.mode == "custom" and new.sig3max_mpa == rock.sig3max_mpa == ORMAS_SIG3MAX
    assert new.failure_states == [] and new.stress_paths == [] and new.test_simulations == []
    # its envelope is the line of the fit
    sig3, sig1 = ce.principal_curve("mohr_coulomb", p, new.sig3max_mpa)
    (_, line), _ = ce.mc_line(fit.cohesion_mpa, fit.friction_deg, rock.sig3max_mpa)
    assert abs(sig1[0] - line[0]) < 1e-9 and abs(sig1[-1] - line[-1]) < 1e-9
    # classic Hoek-Brown: the same rule
    hb = _named("hoek_brown", "HB")
    fit = mr.mc_fit(hb.criterion, hb.parameters, hb.sig3max_mpa)
    p = factory.equivalent_mc(hb, "HB (equivalent MC)").parameters
    assert (p["peak_cohesion"], p["peak_friction"]) == (fit.cohesion_mpa * 1000.0, fit.friction_deg)


def test_equivalent_residual_rule() -> None:
    """RF-14: residual = peak as the original; otherwise the fit of the residual constants over the same range."""

    from ogr_data.core import material_factory as factory
    from ogr_data.core import material_results as mr

    # ORMAS V2.0 as the residual set: peak GSI 60, residual GSI 50 (c 1.4941 MPa, phi 30.52 deg)
    params = _ormas_params(gsi=60.0, set_residual_to_peak=False, gsi_residual=50.0, mi_residual=10.0, d_residual=0.0)
    rock = _named("generalized_hoek_brown", "Rock", params)
    p = factory.equivalent_mc(rock, "x").parameters
    residual = mr.mc_fit(rock.criterion, rock.parameters, rock.sig3max_mpa, residual=True)
    assert p["set_residual_to_peak"] is False
    assert (p["residual_cohesion"], p["residual_friction"]) == (residual.cohesion_mpa * 1000.0, residual.friction_deg)
    assert _close(p["residual_cohesion"], 1494.1) and _close(p["residual_friction"], 30.52)
    assert p["peak_cohesion"] > p["residual_cohesion"] and p["residual_tensile"] == 0.0
    # classic Hoek-Brown with its residual mb and s
    hb = _named("hoek_brown", "HB", {"set_residual_to_peak": False, "residual_mb": 0.5, "residual_s": 0.0005})
    p = factory.equivalent_mc(hb, "x").parameters
    residual = mr.mc_fit(hb.criterion, hb.parameters, hb.sig3max_mpa, residual=True)
    assert p["set_residual_to_peak"] is False and p["residual_cohesion"] == residual.cohesion_mpa * 1000.0
    assert p["residual_cohesion"] < p["peak_cohesion"]
    # Power Curve and Barton-Bandis: residual equal to peak, whatever their unused residual fields hold (spec 026)
    for criterion, changes in (("power_curve", {"residual_a": 0.1, "residual_b": 0.5}), ("barton_bandis", {"residual_strength": 5.0})):
        joint = _named(criterion, "Joint", changes)
        fit = mr.mc_fit(joint.criterion, joint.parameters, joint.sig3max_mpa)
        p = factory.equivalent_mc(joint, "x").parameters
        assert p["set_residual_to_peak"] is True, criterion
        assert p["residual_cohesion"] == p["peak_cohesion"] == fit.cohesion_mpa * 1000.0
        assert p["residual_friction"] == p["peak_friction"] == fit.friction_deg


def test_equivalent_twice_and_original_kept() -> None:
    """RF-13, RF-15: placed after its original with a unique name; the original is not touched."""

    import copy

    from ogr_data.core import history as hist
    from ogr_data.core import material_factory as factory
    from ogr_data.core import material_results as mr
    from ogr_data.core import project

    proj = project.Project.new()  # "Material" (Mohr-Coulomb)
    index = proj.add("rock")
    proj.add("soil")
    rock = proj.materials[index]
    before = copy.deepcopy(rock.to_dict())
    history = hist.History(hist.snapshot(proj))
    name = f"{rock.name} (equivalent MC)"
    first = proj.insert_after(index, factory.equivalent_mc(rock, name))
    step = history.record(hist.snapshot(proj))
    assert first == index + 1 and step.text == "Add Material 'Rock (equivalent MC)'"  # one step, the existing text
    second = proj.insert_after(index, factory.equivalent_mc(rock, name))
    assert second == index + 1
    assert [m.name for m in proj.materials] == ["Material", "Rock", "Rock (equivalent MC) 2", "Rock (equivalent MC)", "Soil"]
    assert rock.to_dict() == before  # the original, as it was
    colors = [m.color for m in proj.materials]
    assert all(colors[1:]) and len(set(colors)) == len(colors)  # each with its own colour (spec 011)
    # undoing the step gives the project back without the first equivalent
    undone = project.Project.from_dict(history.undo())
    assert [m.name for m in undone.materials] == ["Material", "Rock", "Soil"]
    # a material without a fit: an error with the core's reason, and nothing added
    count = len(proj.materials)
    try:
        factory.equivalent_mc(proj.materials[0], "x")
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert str(exc) == mr.NO_FIT_REASONS["criterion"]
    assert len(proj.materials) == count


# ------------------------------------------------------------ T11: API and MCP

_ORMAS_API = {"sigci": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0}


def _api_rock():
    import tempfile
    from pathlib import Path

    from ogr_data.api import Workspace, call

    ws = Workspace(database_path=Path(tempfile.gettempdir()) / "ogr_data_test_no_db.json")
    pid = call(ws, "project_new", title="032")["project_id"]
    call(ws, "material_set", project_id=pid, name="Rock", criterion="generalized_hoek_brown", parameters=_ORMAS_API,
         application_mode="custom", sig3max_kpa=7500.0)
    return ws, pid


def test_api_equivalent_mc() -> None:
    """RF-17, RF-15: the operation gives the material the core builds, as one undo step."""

    from pathlib import Path

    from ogr_data.api import Conflict, call
    from ogr_data.core import material_factory as factory

    ws, pid = _api_rock()
    source = ws.get(pid).project.materials[0]
    expected = factory.equivalent_mc(source, "Rock (equivalent MC)")
    out = call(ws, "material_equivalent_mc", project_id=pid)
    assert out["name"] == "Rock (equivalent MC)" and out["criterion"] == "mohr_coulomb" and out["index"] == 1 and out["selected"]
    assert out["parameters"] == expected.parameters and out["stiffness"] == expected.stiffness
    assert out["sig3max_kpa"] == 7500.0 and out["application"]["mode"] == "custom" and out["source"] == "Rock"
    # the fit it used, in kPa: ORMAS V2.0, 1.4941 MPa and 30.52 deg
    fit = out["fit"]
    assert fit["kind"] == "equivalent" and _close(fit["c_kpa"], 1494.1) and _close(fit["phi_deg"], 30.52)
    assert fit["c_kpa"] == out["parameters"]["peak_cohesion"] and fit["phi_deg"] == out["parameters"]["peak_friction"]
    assert fit["range"]["stress"] == "sigma3" and fit["range"]["to_kpa"] == 7500.0 and _close(fit["range"]["from_kpa"], -69.2)
    assert any("range" in note for note in out["notes"]) and any("tensile" in note.lower() for note in out["notes"])
    # the same c and phi as material_compute gives for the original
    computed = call(ws, "material_compute", project_id=pid, material="Rock")["computed"]
    assert (computed["c_kpa"], computed["phi_deg"]) == (fit["c_kpa"], fit["phi_deg"])
    # a name of the caller's; a second one without name does not repeat the first
    named = call(ws, "material_equivalent_mc", project_id=pid, material="Rock", name="MC of the rock")
    assert named["name"] == "MC of the rock" and named["index"] == 1
    again = call(ws, "material_equivalent_mc", project_id=pid, material="Rock")
    assert again["name"] == "Rock (equivalent MC) 2"
    # one undo step each (spec 023), and the original as it was
    history = call(ws, "project_history", project_id=pid)
    assert history["undo"][:3] == ["Add Material 'Rock (equivalent MC) 2'", "Add Material 'MC of the rock'",
                                   "Add Material 'Rock (equivalent MC)'"]
    assert call(ws, "project_history", project_id=pid, action="undo", steps=3)["steps_done"] == 3
    assert [m["name"] for m in call(ws, "project_summary", project_id=pid)["materials"]] == ["Rock"]
    rock = call(ws, "material_get", project_id=pid, material="Rock")
    assert rock["criterion"] == "generalized_hoek_brown" and rock["parameters"]["gsi"] == 50.0
    # no fit: a conflict that says why, and nothing added
    call(ws, "material_add", project_id=pid, template="soil")
    try:
        call(ws, "material_equivalent_mc", project_id=pid, material="Soil")
        raise AssertionError("expected Conflict")
    except Conflict as exc:
        assert "No Mohr-Coulomb fit for this criterion" in str(exc)
    assert len(call(ws, "project_summary", project_id=pid)["materials"]) == 2
    # the MCP server publishes it and its guide explains it
    root = Path(__file__).resolve().parent.parent / "ogr_data" / "mcp_server"
    assert '@tool("material_equivalent_mc", _EDIT)' in (root / "server.py").read_text(encoding="utf-8")
    assert "material_equivalent_mc" in (root / "guide.py").read_text(encoding="utf-8")


# ----------------------------------------------- T12: the groups through the API


def test_api_compute_groups() -> None:
    """U14: material_compute gives the groups of the panel, with the core's titles; 'computed' stays as it was."""

    from ogr_data.api import call
    from ogr_data.core import result_groups as rg

    ws, pid = _api_rock()
    out = call(ws, "material_compute", project_id=pid)
    assert set(out["computed"]) == {"mb", "s", "a", "sigt_kpa", "sigc_kpa", "sigcm_kpa", "c_kpa", "phi_deg", "erm_kpa"}
    groups = out["groups"]
    assert [g["title"] for g in groups] == _TITLES and [g["key"] for g in groups] == list(rg.GROUP_KEYS)
    by_key = {g["key"]: g for g in groups}
    fit = by_key["mc_fit"]
    assert fit["values"]["c_kpa"] == out["computed"]["c_kpa"] and fit["values"]["phi_deg"] == out["computed"]["phi_deg"]
    assert fit["values"]["range_kpa"] == [out["computed"]["sigt_kpa"], 7500.0] and fit["values"]["application"] == "Custom"
    assert fit["origin"].startswith("Equivalent over sigt < sigma3 < sig3max")
    assert by_key["classification"]["values"] == {"sigci_kpa": 30000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0, "ei_kpa": 12000000.0}
    assert by_key["criterion"]["values"]["mb"] == out["computed"]["mb"]
    assert by_key["rock_mass"]["values"]["erm_kpa"] == out["computed"]["erm_kpa"]
    assert by_key["rock_mass"]["origin"] == "Erm: Generalized Hoek & Diederichs (2006)"
    # the same as the core's groups of that material
    core = rg.groups(ws.get(pid).project.materials[0])
    assert [g["values"] for g in groups] == [rg.api_values(g) for g in core]
    # a criterion without derived results: no groups
    call(ws, "material_add", project_id=pid, template="soil")
    assert call(ws, "material_compute", project_id=pid, material="Soil")["groups"] == []


# ------------------------------------------------- T13: the action of the window


def _materials_menu(w):
    from ogr_data.gui.accelerators import plain
    from ogr_data.gui.i18n import tr

    return next(a.menu() for a in w.menuBar().actions() if plain(a.text()) == tr("Materials"))


def test_window_action_and_button() -> None:
    """RF-11, RF-12: one action, in Materials and as the button of the fit; disabled with its reason."""

    from ogr_data.core import material_results as mr
    from ogr_data.gui.accelerators import plain

    with _window("MPa") as (w, app):
        action = w._equivalent_mc_act
        menu = _materials_menu(w)
        assert action in menu.actions() and plain(action.text()) == "Create Equivalent Mohr-Coulomb Material"
        assert menu.toolTipsVisible()  # the reason of a disabled entry is read in the menu
        button = w._results.fit_button
        # Mohr-Coulomb has no fit: disabled, and it says why (tooltip and status bar)
        assert w._criterion_combo.currentData() == "mohr_coulomb"
        assert not action.isEnabled() and action.toolTip() == mr.NO_FIT_REASONS["criterion"] == action.statusTip()
        assert not button.isVisibleTo(w)  # no fit group, no button
        w.create_equivalent_mc()  # asked anyway (a shortcut, a script): nothing is created, the reason is said
        assert len(w._project.materials) == 1 and w.statusBar().currentMessage() == mr.NO_FIT_REASONS["criterion"]
        # a Hoek-Brown material: enabled, the button in the fit's group with the action's text
        _ormas_window(w, app)
        assert action.isEnabled() and button.isEnabled() and button.isVisibleTo(w)
        assert button.text().replace("\n", " ") == plain(action.text()) and button.toolTip() == action.toolTip() != ""
        assert "Mohr-Coulomb" in action.statusTip() and action.statusTip() not in mr.NO_FIT_REASONS.values()
        assert w._results._sections["mc_fit"].isAncestorOf(button)
        # U13: reached with Tab, before "Copy material", and named for a screen reader
        from PySide6.QtCore import Qt

        assert button.focusPolicy() & Qt.FocusPolicy.TabFocus and button.accessibleName() == plain(action.text())
        chain, widget = [], button
        for _ in range(4):
            widget = widget.nextInFocusChain()
            chain.append(widget)
        assert w._results.copy_button in chain
        # an input out of range (spec 030): disabled with that reason
        w.set_form_values({"gsi": 0.0})
        app.processEvents()
        assert not action.isEnabled() and action.toolTip() == mr.NO_FIT_REASONS["inputs"]
        w.set_form_values({"gsi": 50.0})
        app.processEvents()
        assert action.isEnabled()
        # every criterion with a fit enables it; the others do not
        for criterion in ("hoek_brown", "power_curve", "barton_bandis", "drucker_prager", "cam_clay"):
            _choose(w, w._criterion_combo, criterion)
            app.processEvents()
            assert action.isEnabled() == (criterion in mr.FIT_CRITERIA), criterion
            assert button.isVisibleTo(w) == (criterion in mr.FIT_CRITERIA), criterion


def test_window_creates_equivalent() -> None:
    """RF-13, RF-16, RF-18: the new material after its original, selected, with the panel's c and phi, and said."""

    from ogr_data.core import history as hist
    from ogr_data.core import material_results as mr
    from ogr_data.core import units

    with _window("MPa") as (w, app):
        _ormas_window(w, app)
        w._name_edit.setText("Rock")
        w._add_material("soil")  # a third material, to see where the new one goes
        w._tree.setCurrentItem(w._tree.topLevelItem(0))
        app.processEvents()
        assert w._current == 0 and w._current_material().name == "Rock"
        shown = dict(w._results.rows())
        original = w._current_material()
        fit = mr.mc_fit(original.criterion, original.parameters, original.sig3max_mpa)
        stiffness = dict(original.stiffness)
        w._results.fit_button.click()
        app.processEvents()
        assert [m.name for m in w._project.materials] == ["Rock", "Rock (equivalent MC)", "Soil"]
        assert w._current == 1 and w._tree.indexOfTopLevelItem(w._tree.currentItem()) == 1  # selected
        new = w._current_material()
        assert new.criterion == "mohr_coulomb" == w._criterion_combo.currentData()
        # the same c and phi as the panel showed (ORMAS V2.0: 1.4941 MPa, 30.52 deg)
        assert units.stress_text(new.parameters["peak_cohesion"] / 1000.0, "MPa") == shown["c"]
        assert abs(new.parameters["peak_cohesion"] - fit.cohesion_mpa * 1000.0) <= 1e-9 * fit.cohesion_mpa * 1000.0
        assert new.parameters["peak_friction"] == fit.friction_deg and shown["c"].startswith("1.4941")
        assert w._widgets["peak_friction"].text().startswith("30.51") and shown["φ"].startswith("30.51")
        assert new.parameters["peak_tensile"] == 0.0 and new.parameters["residual_tensile"] == 0.0
        assert new.parameters["set_residual_to_peak"] is True
        assert new.application.mode == "custom" == w._application_combo.currentData()
        assert abs(new.sig3max_mpa - ORMAS_SIG3MAX) < 1e-12
        assert hist.comparable(new.stiffness) == hist.comparable(stiffness)  # through the display unit
        # RF-16: what was created, with which c and phi, where the fit holds, and the tensile strength left at 0
        message = w.statusBar().currentMessage()
        for piece in ("Rock (equivalent MC)", shown["c"], shown["φ"], shown["σ₃"], "σ₃", "0", "Ctrl+Z"):
            assert piece in message, (piece, message)
        assert "tensile" in message.lower()
        # the new material is Mohr-Coulomb: nothing to fit, the action is off again
        assert not w._equivalent_mc_act.isEnabled()
        # a second one from the same original does not repeat the name
        w._tree.setCurrentItem(w._tree.topLevelItem(0))
        app.processEvents()
        w._equivalent_mc_act.trigger()
        app.processEvents()
        assert [m.name for m in w._project.materials] == ["Rock", "Rock (equivalent MC) 2", "Rock (equivalent MC)", "Soil"]
        # Power Curve: the least-squares fit, the range in the normal stress
        w._tree.setCurrentItem(w._tree.topLevelItem(3))
        app.processEvents()
        _choose(w, w._criterion_combo, "power_curve")
        app.processEvents()
        shown = dict(w._results.rows())
        w._equivalent_mc_act.trigger()
        app.processEvents()
        new = w._current_material()
        assert new.name == "Soil (equivalent MC)" and new.criterion == "mohr_coulomb"
        assert units.stress_text(new.parameters["peak_cohesion"] / 1000.0, "MPa") == shown["c"]
        assert shown["σn"] in w.statusBar().currentMessage() and "σn" in w.statusBar().currentMessage()


def test_window_equivalent_is_one_undo_step() -> None:
    """RF-15: creating it is one step; Ctrl+Z removes it and shows the original, untouched."""

    from ogr_data.core import history as hist
    from ogr_data.gui.accelerators import plain

    with _window("MPa") as (w, app):
        _ormas_window(w, app)
        w._name_edit.setText("Rock")
        app.processEvents()
        w._close_history_group()
        before = hist.comparable(w._current_material().to_dict())
        steps = len(w._history.undo_steps)
        w._equivalent_mc_act.trigger()
        app.processEvents()
        assert len(w._history.undo_steps) == steps + 1
        assert plain(w._undo_act.text()) == "Undo Add Material 'Rock (equivalent MC)'"
        assert hist.comparable(w._project.materials[0].to_dict()) == before  # the original, as it was
        w.undo()
        app.processEvents()
        assert [m.name for m in w._project.materials] == ["Rock"] and w._current == 0
        assert w._criterion_combo.currentData() == "generalized_hoek_brown"
        assert hist.comparable(w._current_material().to_dict()) == before
        assert len(w._history.undo_steps) == steps and w._equivalent_mc_act.isEnabled()
        w.redo()
        app.processEvents()
        assert [m.name for m in w._project.materials] == ["Rock", "Rock (equivalent MC)"]
        assert len(w._history.undo_steps) == steps + 1
        # editing the original afterwards does not move the equivalent (it is an independent material)
        cohesion = w._project.materials[1].parameters["peak_cohesion"]
        w._tree.setCurrentItem(w._tree.topLevelItem(0))
        app.processEvents()
        w.set_form_values({"gsi": 70.0})
        app.processEvents()
        assert w._project.materials[1].parameters["peak_cohesion"] == cohesion


# ------------------------------------------------- T14: Spanish and the space


def test_window_in_spanish() -> None:
    """RNF: titles, origin lines, button, reason and message in Spanish (spec 024)."""

    from ogr_data.gui.accelerators import plain

    with _window("MPa", "es") as (w, app):
        action = w._equivalent_mc_act
        assert plain(action.text()) == "Crear material Mohr-Coulomb equivalente"
        assert action.toolTip().startswith("Este criterio no tiene ajuste de Mohr-Coulomb")
        _ormas_window(w, app)
        w._name_edit.setText("Roca")
        app.processEvents()
        assert [title for title, _ in w._results.groups()] == _TITLES_ES
        assert w._results.origin("criterion") == "Calculados con GSI, mi y D (Hoek et al. 2002, ec. 3-5)"
        assert w._results.origin("mc_fit") == "Equivalente en σt < σ₃ < σ₃max (Hoek et al. 2002, ec. 12-13)"
        assert w._results.origin("rock_mass").startswith("Erm: ")
        values = dict(w._results.rows())
        assert values["c"].startswith("1,4941") and values["σ₃"] == "de -0,0691672 a 7,5 MPa"
        assert values["Aplicación"] == "Personalizada"
        assert w._results.fit_button.text().replace("\n", " ") == "Crear material Mohr-Coulomb equivalente"
        w.set_form_values({"gsi": 0.0})
        app.processEvents()
        assert action.toolTip() == "Sin ajuste de Mohr-Coulomb: corrija los valores señalados en los parámetros."
        w.set_form_values({"gsi": 50.0})
        app.processEvents()
        action.trigger()
        app.processEvents()
        assert w._current_material().name == "Roca (MC equivalente)"
        message = w.statusBar().currentMessage()
        assert message.startswith("Creado") and "Roca (MC equivalente)" in message and "1,4941" in message
        assert "tracción" in message and "de -0,0691672 a 7,5 MPa" in message
        # Power Curve: the least-squares fit says so in Spanish
        _choose(w, w._criterion_combo, "power_curve")
        app.processEvents()
        assert w._results.origin("mc_fit") == "Mejor ajuste por mínimos cuadrados sobre el rango"


def test_groups_fit_without_scrolling() -> None:
    """U1: at 1366x768 the four groups and both buttons are in view, nothing to scroll to, in both languages."""

    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QScrollArea

    for language in ("en", "es"):
        with _window("kPa", language, size=(1366, 768)) as (w, app):
            _ormas_window(w, app)
            app.processEvents()
            panel = w._results
            assert len(panel.groups()) == 4
            scroll = panel.findChild(QScrollArea)
            assert not scroll.verticalScrollBar().isVisible(), language
            viewport_bottom = scroll.viewport().mapTo(w, QPoint(0, scroll.viewport().height())).y()
            for widget in (panel._sections["rock_mass"], panel.fit_button, panel.copy_button):
                assert widget.isVisibleTo(w)
                bottom = widget.mapTo(w, QPoint(0, widget.height())).y()
                assert bottom <= viewport_bottom <= w.height(), (language, bottom, viewport_bottom)
            # the button shows its whole text: as wide as its two lines need, inside the panel
            button = panel.fit_button
            lines = button.text().split("\n")
            assert len(lines) == 2 and max(button.fontMetrics().horizontalAdvance(line) for line in lines) < button.width()
            assert button.mapTo(panel, QPoint(button.width(), 0)).x() <= panel.width()


# ------------------------------------------------------- T15: validation


def test_same_c_phi_everywhere() -> None:
    """RF-18: one c and one phi in the panel, the report, the clipboard and the equivalent material."""

    import re

    from ogr_data.core import clipboard
    from ogr_data.core import material_factory as factory
    from ogr_data.core import material_results as mr
    from ogr_data.core import report
    from ogr_data.core import result_groups as rg
    from ogr_data.core import units
    from ogr_data.core.numbers import format_number

    rock = _named("generalized_hoek_brown", "Rock", _ormas_params())
    fit = mr.mc_fit(rock.criterion, rock.parameters, rock.sig3max_mpa)
    c_text, phi_text = units.stress_text(fit.cohesion_mpa, "MPa"), f"{format_number(fit.friction_deg, 'angle')}°"
    # panel (the window writes these texts) and report
    panel = {row.key: rg.value_text(row, "MPa") for g in rg.groups(rock) for row in g.rows}
    assert (panel["c"], panel["phi"]) == (c_text, phi_text)
    document = report.build_html(_project_of(rock), report.ReportViews())
    assert f"<th>Equivalent cohesion c</th><td>{c_text}</td>" in document
    assert f"<th>Equivalent friction angle φ</th><td>{phi_text}</td>" in document
    # clipboard (contract of spec 005): the computed values copied with the material
    computed = mr.ghb_computed(rock.criterion, rock.parameters, rock.sig3max_mpa)
    assert (computed["c_mpa"], computed["phi_deg"]) == (fit.cohesion_mpa, fit.friction_deg)
    payload = clipboard.parse_material(clipboard.material_text(rock.name, rock.criterion, rock.parameters, computed))
    assert (payload.computed["c_mpa"], payload.computed["phi_deg"]) == (fit.cohesion_mpa, fit.friction_deg)
    # equivalent material
    new = factory.equivalent_mc(rock, "Rock (equivalent MC)")
    assert new.parameters["peak_cohesion"] == fit.cohesion_mpa * 1000.0 and new.parameters["peak_friction"] == fit.friction_deg
    assert units.stress_text(new.parameters["peak_cohesion"] / 1000.0, "MPa") == c_text
    # ORMAS V2.0: 1.4941 MPa and 30.52 deg
    assert re.fullmatch(r"1\.4941\d* MPa", c_text) and _close(fit.friction_deg, 30.52)


def test_groups_are_laid_out_at_once_and_never_cut() -> None:
    """Found in the validation: after any change every row has its height at once, and nothing is cut sideways.

    A change of rows travelled up one layout per pass of the event loop, so
    a group was painted for a few frames with its rows squeezed into the
    height it had before; and a font wider than Windows' made the content
    wider than the panel, which cut it on the right.
    """

    from PySide6.QtWidgets import QScrollArea

    with _window("kPa") as (w, app):
        _ormas_window(w, app)
        panel = w._results
        scroll = panel.findChild(QScrollArea)

        def check(step: str) -> None:
            for key, section in panel._sections.items():
                if section.isHidden():
                    continue
                assert section.rows_host.height() >= section.rows_host.minimumSizeHint().height(), (step, key)
                assert section.height() >= section.heightForWidth(section.width()), (step, key)
            assert scroll.viewport().width() >= scroll.widget().minimumSizeHint().width(), step
            assert not scroll.horizontalScrollBar().isVisible(), step

        check("by GSI")
        steps = (
            ("mb, s, a", lambda: _choose(w, w._widgets["define_by"], "mb, s, a")),
            ("hoek_brown", lambda: _choose(w, w._criterion_combo, "hoek_brown")),
            ("power_curve", lambda: _choose(w, w._criterion_combo, "power_curve")),
            ("mohr_coulomb", lambda: _choose(w, w._criterion_combo, "mohr_coulomb")),
            ("generalized_hoek_brown", lambda: _choose(w, w._criterion_combo, "generalized_hoek_brown")),
        )
        for step, change in steps:
            change()
            check(step)  # at once: before the event loop runs again
            app.processEvents()
            check(step)
