# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 045: the OGR Data icon in the installer wizards, drawn from the icon of spec 036."""

from __future__ import annotations

import importlib.util
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT / "packaging" / "windows"
GREEN = (0x27, 0x7A, 0x66)  # the icon's green


def _branding():
    spec = importlib.util.spec_from_file_location("ogr_data_branding", WINDOWS / "branding.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _images() -> dict:
    return _branding().make_images(Path(tempfile.mkdtemp()))


def _load(path: Path):
    from PySide6.QtGui import QImage

    image = QImage(str(path))
    assert not image.isNull(), path
    return image


def _white(image, x: int, y: int) -> bool:
    c = image.pixelColor(x, y)
    return c.red() > 250 and c.green() > 250 and c.blue() > 250


def _box_has_icon(image, x0: int, y0: int, x1: int, y1: int) -> bool:
    """Enough non-white pixels in the box: the icon was drawn there."""

    drawn = sum(not _white(image, x, y) for x in range(x0, x1, 2) for y in range(y0, y1, 2))
    return drawn > ((x1 - x0) // 2) * ((y1 - y0) // 2) * 0.15


def test_msi_banner() -> None:
    """RF-1: WiX's 493x58 banner, white, the icon at the right, the left free for the page's title."""

    banner = _load(_images()["msi_banner"])
    assert (banner.width(), banner.height()) == (493, 58)
    assert _box_has_icon(banner, 493 - 53, 5, 493 - 5, 53)
    assert all(_white(banner, x, y) for x in range(0, 400, 7) for y in range(0, 58, 5))


def test_msi_dialog() -> None:
    """RF-2: WiX's 493x312 side image: icon on the light green strip, the text side white."""

    dialog = _load(_images()["msi_dialog"])
    assert (dialog.width(), dialog.height()) == (493, 312)
    assert _box_has_icon(dialog, 18, 92, 146, 220)
    corner = dialog.pixelColor(4, 4)
    assert corner.green() > corner.red() and not _white(dialog, 4, 4)  # tinted with the icon's green
    assert all(_white(dialog, x, y) for x in range(170, 493, 9) for y in range(0, 312, 9))


def test_inno_images_at_every_scale() -> None:
    """RF-1, RF-2, RF-4: Inno's small and side images from 100 % to 250 %."""

    images = _images()
    small = [_load(p) for p in images["inno_small"]]
    assert [(i.width(), i.height()) for i in small] == [(55, 55), (69, 69), (83, 83), (110, 110), (138, 138)]
    for image in small:
        n = image.width()
        assert _box_has_icon(image, n // 5, n // 5, 4 * n // 5, 4 * n // 5)
    side = [_load(p) for p in images["inno_side"]]
    assert [(i.width(), i.height()) for i in side] == [(164, 314), (205, 393), (246, 471), (328, 628),
                                                       (410, 785)]
    for image in side:
        w, h = image.width(), image.height()
        assert _box_has_icon(image, w // 8, h // 2 - w // 3, 7 * w // 8, h // 2 + w // 3)
        assert not _white(image, 3, 3)


def test_images_come_from_the_icon() -> None:
    """RF-3: drawn from the PNG of spec 036 on every build, never from a stored copy."""

    branding = _branding()
    assert branding.ICON == ROOT / "ogr_data" / "gui" / "icons" / "app" / "ogr-data-256.png"
    assert not list(WINDOWS.glob("*.bmp")) and not list(WINDOWS.glob("*.png"))
    assert branding.GREEN == "#277A66"


def test_installers_use_the_images() -> None:
    """RF-1, RF-2: the Inno script and the WiX package take the generated files."""

    iss = (WINDOWS / "ogr-data.iss").read_text(encoding="utf-8-sig")
    assert re.search(r"^WizardImageFile=\{#WizardImages\}$", iss, re.M)
    assert re.search(r"^WizardSmallImageFile=\{#WizardSmallImages\}$", iss, re.M)
    wxs = (WINDOWS / "ogr-data.wxs").read_text(encoding="utf-8")
    assert '<WixVariable Id="WixUIBannerBmp" Value="$(var.BannerBmp)" />' in wxs
    assert '<WixVariable Id="WixUIDialogBmp" Value="$(var.DialogBmp)" />' in wxs
    build = (ROOT / "packaging" / "build.py").read_text(encoding="utf-8")
    for needle in ("/DWizardImages=", "/DWizardSmallImages=", "BannerBmp=", "DialogBmp="):
        assert needle in build, needle
