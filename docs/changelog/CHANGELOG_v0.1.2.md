<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# OGR Data v0.1.2

OGR Data, the materials workbench of the
[OpenGeoRock suite](https://opengeorock.org), now installs on Windows like
any other program. This release adds a setup program and a Windows Installer
package. With either one, `.ogrdata` projects open with a double click.

[Español más abajo](#español)

## Download

Ready-to-run programs. You don't need to install Python.

| System | File | How to start it |
|---|---|---|
| Windows 10/11 (x64) | `OGR-Data-0.1.2-windows-x64-setup.exe` | **Recommended.** Run it and follow the wizard |
| Windows 10/11 (x64) | `OGR-Data-0.1.2-windows-x64.msi` | The same installer, for administrators who deploy it on many PCs |
| Windows 10/11 (x64) | `OGR-Data-0.1.2-windows-x64.zip` | Portable: unzip it and open `OGR Data.exe` |
| macOS (Apple Silicon) | `OGR-Data-0.1.2-macos-arm64.dmg` | Drag `OGR Data.app` to Applications |
| Linux (x86_64) | `OGR-Data-0.1.2-linux-x86_64.tar.gz` | Extract it and run `./ogr-data` |

**On Windows, use the `.exe` or the `.msi`, not both.** If you install
both, Windows lists OGR Data twice.

**The programs are not signed**, so the first time you open one:

- **Windows:** SmartScreen may say "Windows protected your PC". Choose *More info*, then *Run anyway*.
- **macOS:** go to *System Settings → Privacy & Security* and choose *Open Anyway*. If macOS says the app is damaged, run `xattr -dr com.apple.quarantine "/Applications/OGR Data.app"`.
- **Linux:** the archive was built on Ubuntu 24.04. It needs a recent distribution with the usual X11/Wayland desktop libraries (`libxcb-cursor0`, `libegl1`, `libxkbcommon-x11-0`).

The **MCP server for AI agents** and the **Python API** are not in the
programs. Install them with pip from the source code, as the
[README](https://github.com/samuelsl27/OGR-Data#installation) explains.

Projects saved with v0.1.0 and v0.1.1 open in v0.1.2.

## What's new

- **Windows installers** (spec 044):
  - **Who it is for:** the wizard asks whether to install OGR Data for
    *all users* or *only for me*. Only the first one needs administrator
    rights.
  - **Language:** the wizard is in Spanish when Windows is in Spanish,
    and in English otherwise.
  - **Where it appears:** OGR Data is in the Start menu and in
    *Settings → Apps*. A desktop shortcut is created only if you tick it.
  - **Projects:** `.ogrdata` files open in OGR Data with a double click.
  - **Updates:** a newer version replaces the installed one. An older
    version refuses to install over a newer one.
  - **Uninstalling:** done from *Settings → Apps*. It removes the program
    and keeps your projects and settings.
  - **For administrators:**
    - `msiexec /i OGR-Data-0.1.2-windows-x64.msi /qn` installs for all users;
    - add `MSIINSTALLPERUSER=1` to install for the current user only;
    - the setup program takes `/VERYSILENT` with `/ALLUSERS` or `/CURRENTUSER`.
- **Open a project from the command line:** `OGR Data.exe <project>.ogrdata`.
  If the file is missing, OGR Data opens a new project and says so in the
  status bar.
- **627 tests** (608 in v0.1.1).

Before this release was published, each installer was tested on Windows
for both kinds of installation. The test installs it without the wizard
and runs the program's self-test. It then opens a project by double
click, updates to a newer version and checks that an older one is
refused. Finally it uninstalls the program and checks that nothing of it
is left behind.

## Known limitations

- The programs are not signed, and there is no build for macOS on Intel.
- **Layout issues on some systems:**
  - on macOS and Linux, at the narrowest width of the side panel, a
    drop-down list is 4–5 px narrower than its text;
  - on macOS, the digitized GSI charts open 3–4 px wider than their view;
  - on the Windows machine of the build service, six stress-path graphs
    in Spanish are 221–222 px wide instead of 240 px.

  These three were already in v0.1.1.

## Licence

GNU Affero General Public License v3.0 or later. © 2026 Samuel Sáez López,
Universidad Politécnica de Cartagena. The installers include parts of
Inno Setup and WiX Toolset, under their own licences: see
`THIRD-PARTY-NOTICES.md`.

---

## Español

**OGR Data ya se instala en Windows como cualquier otro programa.**

**Descarga.** Programas listos para usar, sin instalar Python:

- **Windows 10/11 (x64):** puedes elegir entre tres archivos.
  - **`-setup.exe` (recomendado):** ejecútalo y sigue el asistente.
  - **`.msi`:** el mismo instalador, para administradores que lo despliegan en muchos equipos.
  - **`.zip` portátil:** descomprímelo y abre `OGR Data.exe`.

  Usa el `.exe` o el `.msi`, no los dos: si instalas ambos, Windows
  muestra OGR Data dos veces.
- **macOS (Apple Silicon):** el `.dmg`. Arrastra `OGR Data.app` a Aplicaciones.
- **Linux (x86_64):** el `.tar.gz`. Extráelo y ejecuta `./ogr-data`.

**Los programas no están firmados**, así que la primera vez:

- **Windows:** elige *Más información* y después *Ejecutar de todas formas*.
- **macOS:** ve a *Ajustes del Sistema → Privacidad y seguridad* y elige
  *Abrir igualmente*. Si dice que la aplicación está dañada, ejecuta
  `xattr -dr com.apple.quarantine "/Applications/OGR Data.app"`.

**Novedades:**

- **Instaladores de Windows** (spec 044):
  - **Para quién:** el asistente pregunta si se instala para *todos los
    usuarios* o *solo para mí*. Solo la primera opción pide permisos de
    administrador.
  - **Idioma:** el asistente sale en español si Windows está en español,
    y en inglés en cualquier otro caso.
  - **Dónde aparece:** OGR Data aparece en el menú Inicio y en
    *Configuración → Aplicaciones*. El acceso en el escritorio se crea
    solo si lo marcas.
  - **Proyectos:** los archivos `.ogrdata` se abren con doble clic.
  - **Actualizaciones:** una versión nueva sustituye a la instalada, y una
    más antigua no se instala encima de una más nueva.
  - **Desinstalar:** se hace desde *Configuración → Aplicaciones*. Quita
    el programa y conserva tus proyectos y tus ajustes.
  - **Para administradores:** `msiexec /i … /qn` instala para todos los
    usuarios; con `MSIINSTALLPERUSER=1`, solo para el usuario actual.
- **627 tests** (608 en la v0.1.1).

Los proyectos guardados con la v0.1.0 y la v0.1.1 se abren en la v0.1.2.
El servidor MCP y la API de Python se instalan con pip desde el código
fuente.

**Anomalías conocidas:** las tres de la v0.1.1, todas de maquetación en
otros sistemas; las detalla el texto en inglés.
