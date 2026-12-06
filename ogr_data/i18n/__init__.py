# SPDX-License-Identifier: AGPL-3.0-or-later
"""The program's languages without Qt (spec 024, spec 039).

English is the key: the English text is the one in the code. The Spanish
dictionaries live in ``es_<zone>.py`` (``ES = {...}``) and are merged here;
a key with two different translations is an error.

Spec 039: the API writes the report in Spanish too, and it cannot import
the window (``core → api → {gui, mcp_server}``), so what does not depend
on the window's state lives here: the languages, their decimal separator,
the dictionaries and a translator for a given language. The window's
``gui.i18n`` adds its active language, ``tr`` and Qt's locale on top. This
package imports nothing of the program; the core does not import it either
(it receives the translation as an argument).
"""

from __future__ import annotations

import importlib
import re
from typing import Callable

LANGUAGES: dict[str, str] = {"en": "English", "es": "Español"}
#: Decimal separator of each language (what the user reads and types).
DECIMAL_POINT: dict[str, str] = {"en": ".", "es": ","}
ZONES = ("main", "dialogs", "estimation", "registry", "report", "history", "tips")

_DECIMAL_DOT = re.compile(r"(?<=\d)\.(?=\d)")
_SPANISH: dict[str, str] | None = None


def _load_spanish() -> dict[str, str]:
    merged: dict[str, str] = {}
    for zone in ZONES:
        try:
            module = importlib.import_module(f"{__name__}.es_{zone}")
        except ModuleNotFoundError:
            continue
        for key, value in module.ES.items():
            if key in merged and merged[key] != value:
                raise ValueError(f"i18n: {key!r} translated twice ({merged[key]!r} / {value!r})")
            merged[key] = value
    return merged


def spanish() -> dict[str, str]:
    """The Spanish dictionary (English text → Spanish), loaded once."""

    global _SPANISH
    if _SPANISH is None:
        _SPANISH = _load_spanish()
    return _SPANISH


def table(code: str) -> dict[str, str]:
    """The translations into ``code`` (empty for English, the key language)."""

    if code not in LANGUAGES:
        raise ValueError(f"unknown language {code!r}")
    return spanish() if code == "es" else {}


def translator(code: str) -> Callable[[str], str]:
    """A function giving each English text in ``code``; English if there is no translation."""

    entries = table(code)
    return lambda text: entries.get(text, text)


def localize(text: str, code: str) -> str:
    """A text with numbers written for reading in ``code``: its decimal separator.

    Only a point between two digits changes (not a sentence's full stop).
    """

    separator = DECIMAL_POINT[code]
    return _DECIMAL_DOT.sub(separator, text) if separator != "." else text


#: Title of a Stress Path Graph from the names of its axes (spec 042): "<y> vs <x>".
GRAPH_TITLE = "{0} vs {1}"


def graph_title(y: str, x: str, code: str) -> str:
    """The title "<y> vs <x>" of a Stress Path Graph in ``code``; ``y`` and ``x`` are English names.

    A whole title with a translation of its own (the four default graphs)
    takes it. Otherwise the names are translated into the template; Spanish
    writes the second name as running text, first letter in lower case
    ("Tensión axial frente a deformación axial"), unless it starts with an
    acronym or a symbol.
    """

    translate = translator(code)
    english = GRAPH_TITLE.format(y, x)
    whole = translate(english)
    if whole != english:
        return whole
    first, second = translate(y), translate(x)
    if code == "es" and second[:1].isupper() and not second[1:2].isupper():
        second = second[0].lower() + second[1:]
    return translate(GRAPH_TITLE).format(first, second)
