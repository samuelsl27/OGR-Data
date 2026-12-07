# Third-party software in the OGR Data executables

OGR Data is free software under the GNU Affero General Public License,
version 3 or later (`LICENSE.txt`). Its source code, for this version and
every other, is at <https://github.com/samuelsl27/OGR-Data>.

The executables bundle the following libraries, each under its own
licence. Their files are in the program folder (`_internal/` on Windows
and Linux, `OGR Data.app/Contents/Frameworks/` on macOS); the full licence
texts travel with most of them in their `*.dist-info` folders.

| Library | Licence | Source |
|---|---|---|
| Python | PSF License 2 | <https://www.python.org> |
| Qt 6 | GNU LGPL 3 | <https://download.qt.io/official_releases/qt/> |
| PySide6 and Shiboken6 (Qt for Python) | GNU LGPL 3 | <https://code.qt.io/cgit/pyside/pyside-setup.git/> |
| NumPy | BSD 3-Clause (bundled OpenBLAS: BSD 3-Clause; GCC runtime libraries: GPL 3 with the GCC Runtime Library Exception) | <https://github.com/numpy/numpy> |
| SciPy | BSD 3-Clause (bundled OpenBLAS and GCC runtime libraries as NumPy) | <https://github.com/scipy/scipy> |
| Matplotlib | Matplotlib License (PSF-based) | <https://github.com/matplotlib/matplotlib> |
| Pillow | MIT-CMU (HPND) | <https://github.com/python-pillow/Pillow> |
| contourpy | BSD 3-Clause | <https://github.com/contourpy/contourpy> |
| cycler | BSD 3-Clause | <https://github.com/matplotlib/cycler> |
| fontTools | MIT | <https://github.com/fonttools/fonttools> |
| kiwisolver | BSD 3-Clause | <https://github.com/nucleic/kiwi> |
| packaging | Apache 2.0 or BSD 2-Clause | <https://github.com/pypa/packaging> |
| pyparsing | MIT | <https://github.com/pyparsing/pyparsing> |
| python-dateutil | Apache 2.0 and BSD 3-Clause | <https://github.com/dateutil/dateutil> |
| PyInstaller bootloader | GPL 2 or later, with the bootloader exception | <https://github.com/pyinstaller/pyinstaller> |

## Qt and PySide6 (LGPL 3)

Qt and PySide6 are linked dynamically: they are separate shared libraries
in the program folder, and you may replace them with your own builds of
the same version. The GNU Lesser General Public License, version 3, is at
<https://www.gnu.org/licenses/lgpl-3.0.html>; the source code of the Qt and
Qt for Python versions bundled here is at the addresses above.

## The Windows installers

The setup `.exe` and the `.msi` (spec 044) carry code of the tools that
build them, which is not part of OGR Data:

| Tool | Licence | Source |
|---|---|---|
| Inno Setup (the setup program and its uninstaller) | Inno Setup License (zlib-style) | <https://github.com/jrsoftware/issrc> |
| WiX Toolset v7 (the `.msi` wizard dialogs and their custom actions) | Microsoft Reciprocal License (MS-RL) | <https://github.com/wixtoolset/wix> |
