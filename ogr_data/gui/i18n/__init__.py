"""Interface language (spec 024): English (reference) and Spanish.

``tr("English text")`` returns the text in the active language; English is
the key, so the English interface is exactly the text in the code.

Same design as OGR-Slip2D's ``ogr_gui/i18n`` (pure-Python dictionaries,
no Qt Linguist). The core never imports this module: what the core labels
(criteria, parameters, test types, report sections) is translated here by
its English label.

Spec 039: the languages, the dictionaries (``ogr_data/i18n/es_*.py``) and
the translator for a given language live in ``ogr_data.i18n``, without Qt,
so that the API can write the report in Spanish too; this module adds the
window's active language and Qt's locale, and gives those names as well.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Callable, Iterator

from ... import i18n as _base
from ...i18n import DECIMAL_POINT, LANGUAGES, ZONES, spanish  # noqa: F401 (the window's names, spec 039)

_LANG = "en"


def set_language(code: str) -> None:
    global _LANG
    if code not in LANGUAGES:
        raise ValueError(f"unknown language {code!r}")
    if code == "es":
        spanish()
    _LANG = code
    _apply_locale(code)


def _apply_locale(code: str) -> None:
    """Qt's default locale follows the language: spin boxes show and accept its
    decimal separator ("," in Spanish, "." in English), whatever Windows says."""

    from PySide6.QtCore import QLocale

    locale = QLocale(QLocale.Language.Spanish, QLocale.Country.Spain) if code == "es" else         QLocale(QLocale.Language.English, QLocale.Country.UnitedStates)
    locale.setNumberOptions(QLocale.NumberOption.OmitGroupSeparator)
    QLocale.setDefault(locale)


@contextmanager
def drawing_language(code: str) -> Iterator[None]:
    """``tr`` and ``localize`` in ``code`` while the block runs, then as before (spec 038 RF-3).

    For drawing a graph of a report view in the other language: neither
    Qt's default locale nor the saved choice change, and the language comes
    back even if the drawing fails. Draw without returning to the event
    loop: every ``tr`` meanwhile answers in ``code``.
    """

    global _LANG
    if code not in LANGUAGES:
        raise ValueError(f"unknown language {code!r}")
    if code == "es":
        spanish()
    previous = _LANG
    _LANG = code
    try:
        yield
    finally:
        _LANG = previous


def decimal_point() -> str:
    return DECIMAL_POINT[_LANG]


def localize(text: str) -> str:
    """A text with numbers written for reading: the decimal point of the language.

    For results and readings shown on screen (not files, clipboard or CSV,
    which keep the point). Only a point between two digits changes.
    """

    return _base.localize(text, _LANG)


def parse_number(text: str) -> float:
    """A number typed by the user, with "," or "." as decimal separator."""

    return float(str(text).strip().replace(",", "."))


def current_language() -> str:
    return _LANG


def tr(text: str) -> str:
    """``text`` (English) in the active language; English if there is no translation."""

    return _base.table(_LANG).get(text, text)


def translator(code: str | None = None) -> Callable[[str], str]:
    """A function translating into ``code`` (default: the active language), for the core (report)."""

    return _base.translator(code or _LANG)


def system_default() -> str:
    """Spanish if the system language is Spanish, English otherwise (first start)."""

    from PySide6.QtCore import QLocale

    return "es" if QLocale.system().name().lower().startswith("es") else "en"


def saved_language(settings) -> str:
    code = settings.value("language", None)
    return str(code) if code in LANGUAGES else system_default()


_QT_TRANSLATOR = None


def install_qt_translator(app, code: str) -> None:
    """Qt's own texts (OK / Cancel, Save / Discard, line-edit menus) in the language."""

    global _QT_TRANSLATOR
    from PySide6.QtCore import QLibraryInfo, QTranslator

    if _QT_TRANSLATOR is not None:
        app.removeTranslator(_QT_TRANSLATOR)
        _QT_TRANSLATOR = None
    if code == "en":
        return
    translator_ = QTranslator(app)
    if translator_.load(f"qtbase_{code}", QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(translator_)
        _QT_TRANSLATOR = translator_


_apply_locale(_LANG)  # English numbers until a language is chosen
