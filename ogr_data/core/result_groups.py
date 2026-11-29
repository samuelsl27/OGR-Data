# SPDX-License-Identifier: AGPL-3.0-or-later
"""The results of a material in titled groups (spec 032).

One definition for the results panel, the HTML report and the API: which
groups a material has, in which order and with which rows. Before, the
window built its own rows and the report another list, and the two had
drifted apart (decimals of mb, s and a; the text of a missing Erm).

Groups, in this order, each left out when it does not apply:

- "Hoek-Brown Classification": the inputs of a Generalized Hoek-Brown
  defined by GSI (sigci, GSI, mi, D, and Ei when the Erm method reads it).
- "Hoek-Brown Criterion": mb, s and a (Hoek, Carranza-Torres & Corkum 2002,
  eqs. 3-5; a = 0.5 in the original criterion, eq. 1), computed or typed;
  sigci too when there is no classification group.
- "Mohr-Coulomb Fit": c, phi and the stress range of the fit
  (``material_results.mc_fit``), with the application that sets sig3max
  (spec 031).
- "Rock Mass Parameters": sigt (eq. 7), sigc (eq. 6), sigcm (eq. 17) and
  Erm (Hoek & Diederichs 2006, or eq. 11 of the 2002 paper).

The core knows no languages: titles, names and notes are English texts
(``TEXTS`` lists them for the interface's dictionaries) and the functions
that write a text take ``translate``. Values are kept in MPa and degrees;
:func:`value_text` writes them in the display unit with the screen format
of spec 025e (``core.numbers``), the same for the panel and the report.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping

from . import application
from . import hoek_brown
from . import material_results as mr
from . import units
from .hoek_brown import ModulusMethod
from .models import CRITERIA, MODULUS_METHODS
from .numbers import format_number

Translate = Callable[[str], str]

CLASSIFICATION = "classification"
CRITERION = "criterion"
MC_FIT = "mc_fit"
ROCK_MASS = "rock_mass"
#: The groups, in the order they are shown (RF-1).
GROUP_KEYS = (CLASSIFICATION, CRITERION, MC_FIT, ROCK_MASS)
TITLES = {
    CLASSIFICATION: "Hoek-Brown Classification",
    CRITERION: "Hoek-Brown Criterion",
    MC_FIT: "Mohr-Coulomb Fit",
    ROCK_MASS: "Rock Mass Parameters",
}

# kinds of value of a row
STRESS = "stress"  # MPa
ANGLE = "angle"  # degrees
NUMBER = "number"
RANGE = "range"  # (low, high) in MPa
TEXT = "text"  # an English text

#: RF-4, RF-6, RF-7: where the values of a group come from (the line under its title)
ORIGINS = {
    "computed": "Calculated from GSI, mi and D (Hoek et al. 2002, eqs. 3-5)",
    "typed": "Entered by the user (Define by mb, s, a)",
    "classic": "mb and s entered by the user; a = 0.5 (Hoek et al. 2002, eq. 1)",
    "equivalent": "Equivalent over sigt < sigma3 < sig3max (Hoek et al. 2002, eqs. 12-13)",
    "best_fit": "Least-squares best fit over the range",
    "erm_method": "Erm: {0}",
    "erm_typed": "Erm entered by the user",
    # spec 028 RF-6: the sentence the Erm button of the stiffness also gives
    "erm_missing": "No Erm: with Define by mb, s, a type the rock mass modulus Erm in the parameters.",
}
#: spec 028 RF-6: the value of an Erm that was neither computed nor typed
NOT_COMPUTED = "not computed"
#: a stress range as it is written, the unit once at the end: "-69.17 to 7500 kPa"
RANGE_TEXT = "{0} to {1}"
#: names of the rows that are not registry fields (the report's labels; the panel shows the symbol)
NAMES = {
    "sigt": "Tensile strength sigt",
    "sigc": "Uniaxial compressive strength sigc",
    "sigcm": "Global strength sigcm",
    "erm": "Rock mass modulus Erm",
    "c_equivalent": "Equivalent cohesion c",
    "phi_equivalent": "Equivalent friction angle phi",
    "c_best_fit": "Best-fit MC cohesion c",
    "phi_best_fit": "Best-fit MC friction angle phi",
    "range_sigma3": "Range of sigma3",
    "range_sigma_n": "Range of sigma_n",
    "application": "Application",
}
APPLICATION_LABELS = {
    application.CUSTOM: "Custom",
    application.GENERAL: "General",
    application.TUNNEL: "Tunnel",
    application.SLOPE: "Slope",
}
#: Every English text of this module that the interface translates (spec 024).
TEXTS = tuple(dict.fromkeys([*TITLES.values(), *ORIGINS.values(), NOT_COMPUTED, RANGE_TEXT, *NAMES.values(),
                             *APPLICATION_LABELS.values()]))


@dataclass(frozen=True)
class Row:
    """One value of a group.

    ``symbol`` is the panel's label in ASCII ("sigt"; ``core.numbers.symbols``
    writes it σt), empty when the row has none and shows its name; ``name``
    the report's label. ``value`` is in MPa, degrees or without unit, a
    (low, high) pair in MPa, or an English text, as ``kind`` says. ``listed``
    is False for an input shown again and for the range of the fit: they are
    not derived results, so the flat list of results leaves them out.
    """

    key: str
    symbol: str
    name: str
    kind: str
    value: object
    help_key: str = ""  # entry of data/parameter_help.json (the row's tooltip)
    listed: bool = True


@dataclass(frozen=True)
class Group:
    """A titled group of rows; ``origin`` is the line under the title, with the registry labels it names."""

    key: str
    title: str
    rows: tuple[Row, ...]
    origin: str = ""
    origin_args: tuple[str, ...] = ()


def _field_label(criterion: str, key: str) -> str:
    return next(f.label for f in CRITERIA[criterion].fields if f.key == key)


def _input(criterion: str, key: str, symbol: str, kind: str, value: float) -> Row:
    """A registry parameter shown again among the results, under the name its field has."""

    return Row(key, symbol, _field_label(criterion, key), kind, value, help_key=key, listed=False)


def _fit_group(fit: mr.McFit, application_mode: str) -> Group:
    kind = "equivalent" if fit.kind == mr.EQUIVALENT else "best_fit"
    rows = (
        Row("c", "c", NAMES[f"c_{kind}"], STRESS, fit.cohesion_mpa, "result.c"),
        Row("phi", "phi", NAMES[f"phi_{kind}"], ANGLE, fit.friction_deg, "result.phi"),
        # RF-5: the stresses the fit holds for, as the calculation used them
        Row("range", fit.variable, NAMES[f"range_{fit.variable}"], RANGE, (fit.low_mpa, fit.high_mpa), "result.range",
            listed=False),
        Row("application", "", NAMES["application"], TEXT, APPLICATION_LABELS.get(application_mode, application_mode),
            "application", listed=False),
    )
    return Group(MC_FIT, TITLES[MC_FIT], rows, ORIGINS[kind])


def _ghb_groups(params: Mapping, sig3max_mpa: float, fit: mr.McFit, application_mode: str) -> list[Group]:
    criterion = "generalized_hoek_brown"
    result = mr.ghb_result(params, sig3max_mpa)
    direct = hoek_brown.is_direct(params)
    out: list[Group] = []
    sigci = _input(criterion, "sigci", "sigci", STRESS, float(params["sigci"]) / 1000.0)
    if not direct:  # RF-2
        rows = [sigci, _input(criterion, "gsi", "GSI", NUMBER, float(params["gsi"])),
                _input(criterion, "mi", "mi", NUMBER, float(params["mi"])),
                _input(criterion, "d", "D", NUMBER, float(params["d"]))]
        if hoek_brown.uses_ei(mr.modulus_method(params)):
            rows.append(_input(criterion, "ei", "Ei", STRESS, float(params.get("ei", mr.DEFAULT_EI_KPA)) / 1000.0))
        out.append(Group(CLASSIFICATION, TITLES[CLASSIFICATION], tuple(rows)))
    # RF-3, RF-4: typed constants are explained by their field's help, computed ones by the result's
    constants = tuple(Row(key, key, key, NUMBER, value, key if direct else f"result.{key}")
                      for key, value in (("mb", result.mb), ("s", result.s), ("a", result.a)))
    out.append(Group(CRITERION, TITLES[CRITERION], ((sigci,) if direct else ()) + constants,
                     ORIGINS["typed" if direct else "computed"]))
    out.append(_fit_group(fit, application_mode))
    # RF-7: Erm with its method, or why there is none (spec 028 RF-6)
    if result.erm is None:
        erm = Row("erm", "Erm", NAMES["erm"], TEXT, NOT_COMPUTED, "erm")
        origin, args = ORIGINS["erm_missing"], ()
    elif direct:
        erm = Row("erm", "Erm", NAMES["erm"], STRESS, result.erm, "erm")
        origin, args = ORIGINS["erm_typed"], ()
    else:
        erm = Row("erm", "Erm", NAMES["erm"], STRESS, result.erm, "result.erm")
        method = MODULUS_METHODS[list(ModulusMethod).index(mr.modulus_method(params))]
        origin, args = ORIGINS["erm_method"], (method,)
    rows = (
        Row("sigt", "sigt", NAMES["sigt"], STRESS, result.sigt, "result.sigt"),
        Row("sigc", "sigc", NAMES["sigc"], STRESS, result.sigc, "result.sigc"),
        Row("sigcm", "sigcm", NAMES["sigcm"], STRESS, result.sigcm, "result.sigcm"),
        erm,
    )
    out.append(Group(ROCK_MASS, TITLES[ROCK_MASS], rows, origin, args))
    return out


def _hb_groups(params: Mapping, sig3max_mpa: float, fit: mr.McFit, application_mode: str) -> list[Group]:
    criterion = "hoek_brown"
    sigci, mb, s, a = mr.hb_terms(criterion, params, sig3max_mpa)
    rows = (
        _input(criterion, "compressive_strength", "sigci", STRESS, sigci),
        Row("mb", "mb", "mb", NUMBER, mb, "mb", listed=False),
        Row("s", "s", "s", NUMBER, s, "s", listed=False),
        Row("a", "a", "a", NUMBER, a, "result.a", listed=False),  # fixed by the criterion (eq. 1)
    )
    sigcm = Row("sigcm", "sigcm", NAMES["sigcm"], STRESS, mr.rock_mass_strength_mpa(criterion, params, sig3max_mpa),
                "result.sigcm")
    return [
        Group(CRITERION, TITLES[CRITERION], rows, ORIGINS["classic"]),
        _fit_group(fit, application_mode),
        Group(ROCK_MASS, TITLES[ROCK_MASS], (sigcm,)),  # RF-7: sigcm only; this criterion has no Erm
    ]


def groups_for(criterion: str, params: Mapping, sig3max_mpa: float,
               application_mode: str = application.CUSTOM) -> list[Group]:
    """The groups of results of a material, in order; [] for a criterion without derived results (RF-1 to RF-8).

    Raises ValueError (or an arithmetic error of the formulas) when the
    inputs give no result: the caller says so instead of showing groups
    (spec 030 RF-5).
    """

    fit = mr.mc_fit(criterion, params, sig3max_mpa)
    if fit is None:
        return []
    if criterion == "generalized_hoek_brown":
        return _ghb_groups(params, sig3max_mpa, fit, application_mode)
    if criterion == "hoek_brown":
        return _hb_groups(params, sig3max_mpa, fit, application_mode)
    return [_fit_group(fit, application_mode)]  # RF-6: Power Curve and Barton-Bandis


def groups(material) -> list[Group]:
    """:func:`groups_for` of a project material."""

    return groups_for(material.criterion, material.parameters, material.sig3max_mpa, material.application.mode)


# ------------------------------------------------------------------- texts


def _t(text: str, translate: Translate | None) -> str:
    return translate(text) if translate is not None else text


def title_text(group: Group, translate: Translate | None = None) -> str:
    return _t(group.title, translate)


def origin_text(group: Group, translate: Translate | None = None) -> str:
    """The line under the title ("" if the group has none), with the labels it names translated."""

    if not group.origin:
        return ""
    return _t(group.origin, translate).format(*(_t(arg, translate) for arg in group.origin_args))


def label_text(row: Row, translate: Translate | None = None, short: bool = False) -> str:
    """The row's label: its symbol in the panel (``short``), its name in the report."""

    return row.symbol if short and row.symbol else _t(row.name, translate)


def value_text(row: Row, unit: str, translate: Translate | None = None) -> str:
    """The row's value as the screen writes it (spec 025e), stresses in the display ``unit``.

    One writing for the panel and the report (RF-10); each puts the decimal
    separator of its language afterwards, as it already does.
    """

    if row.kind == STRESS:
        return units.stress_text(row.value, unit)
    if row.kind == ANGLE:
        return f"{format_number(row.value, 'angle')}°"
    if row.kind == NUMBER:
        return format_number(row.value)
    if row.kind == RANGE:
        low, high = row.value
        return _t(RANGE_TEXT, translate).format(format_number(units.to_display(low, unit)), units.stress_text(high, unit))
    return _t(str(row.value), translate)


def text_rows(group: Group, unit: str, translate: Translate | None = None, short: bool = False,
              listed_only: bool = False) -> list[tuple[str, str]]:
    """(label, value) of the rows of a group; ``listed_only`` leaves out the inputs and the range of the fit."""

    return [(label_text(row, translate, short), value_text(row, unit, translate))
            for row in group.rows if row.listed or not listed_only]


def api_values(group: Group) -> dict:
    """The rows of a group as the API gives them: stresses in kPa, angles in degrees, texts as they are."""

    out: dict = {}
    for row in group.rows:
        if row.kind == STRESS:
            out[f"{row.key}_kpa"] = float(row.value) * 1000.0
        elif row.kind == ANGLE:
            out[f"{row.key}_deg"] = float(row.value)
        elif row.kind == RANGE:
            low, high = row.value
            out[f"{row.key}_kpa"] = [float(low) * 1000.0, float(high) * 1000.0]
        elif row.kind == NUMBER:
            out[row.key] = float(row.value)
        else:
            out[row.key] = str(row.value)
    return out
