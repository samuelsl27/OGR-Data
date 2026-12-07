<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# OGR Data v0.1.3

A small release of OGR Data, the materials workbench of the
[OpenGeoRock suite](https://opengeorock.org). The Windows installers now
show the OGR Data icon. Until v0.1.2 they showed the default pictures of
the tools that build them (a red CD in the `.msi`).

[Español más abajo](#español)

## Download

Ready-to-run programs. You don't need to install Python.

| System | File | How to start it |
|---|---|---|
| Windows 10/11 (x64) | `OGR-Data-0.1.3-windows-x64-setup.exe` | **Recommended.** Run it and follow the wizard |
| Windows 10/11 (x64) | `OGR-Data-0.1.3-windows-x64.msi` | The same installer, for administrators who deploy it on many PCs |
| Windows 10/11 (x64) | `OGR-Data-0.1.3-windows-x64.zip` | Portable: unzip it and open `OGR Data.exe` |
| macOS (Apple Silicon) | `OGR-Data-0.1.3-macos-arm64.dmg` | Drag `OGR Data.app` to Applications |
| Linux (x86_64) | `OGR-Data-0.1.3-linux-x86_64.tar.gz` | Extract it and run `./ogr-data` |

**Updating from v0.1.2:** run the new installer, the same kind you used
before (`.exe` or `.msi`). It replaces the installed version and keeps your
projects and settings.

**The programs are not signed**, so the first time you open one:

- **Windows:** SmartScreen may say "Windows protected your PC". Choose *More info*, then *Run anyway*.
- **macOS:** go to *System Settings → Privacy & Security* and choose *Open Anyway*. If macOS says the app is damaged, run `xattr -dr com.apple.quarantine "/Applications/OGR Data.app"`.
- **Linux:** the archive was built on Ubuntu 24.04. It needs a recent distribution with the usual X11/Wayland desktop libraries (`libxcb-cursor0`, `libegl1`, `libxkbcommon-x11-0`).

The **MCP server for AI agents** and the **Python API** are not in the
programs. Install them with pip from the source code, as the
[README](https://github.com/samuelsl27/OGR-Data#installation) explains.

## What's new

- **The OGR Data icon in the installers** (spec 045). Both wizards, the
  `.exe` and the `.msi`, show it:
  - in the top strip of their inner pages;
  - in the side image of their first and last pages.

  The images are drawn from the program's icon when the installers are
  built, and they come in several sizes so they stay sharp on scaled
  screens.
- **632 tests** (627 in v0.1.2).

The program itself is the same as in v0.1.2.

## Known limitations

The same as in v0.1.2:

- The programs are not signed, and there is no build for macOS on Intel.
- There are three small layout issues on other systems, listed in the
  notes of v0.1.2.

## Licence

GNU Affero General Public License v3.0 or later. © 2026 Samuel Sáez López,
Universidad Politécnica de Cartagena.

---

## Español

**Versión pequeña.** Los instaladores de Windows llevan ahora el icono de
OGR Data, en lugar de las imágenes por defecto de las herramientas que los
crean (un CD rojo en el `.msi`). El programa es el mismo que en la v0.1.2.

**Descarga.** Los mismos cinco archivos que en la v0.1.2, ahora con el
número 0.1.3:

- **Windows:** el `-setup.exe` (recomendado), el `.msi` para despliegues o
  el `.zip` portátil;
- **macOS:** el `.dmg`;
- **Linux:** el `.tar.gz`.

**Para actualizar desde la v0.1.2:** ejecuta el instalador nuevo, del
mismo tipo que usaste (`.exe` o `.msi`). Sustituye la versión instalada y
conserva tus proyectos y tus ajustes.

**Los programas no están firmados:** la primera vez, Windows SmartScreen
pide *Más información → Ejecutar de todas formas*.

**Novedades:**

- **El icono de OGR Data en los dos asistentes** (spec 045): en la franja
  superior y en la imagen lateral de la primera y la última página.
- **632 tests** (627 en la v0.1.2).
