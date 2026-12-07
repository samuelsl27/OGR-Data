<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# OGR Data v0.1.1

The second release of OGR Data, the materials workbench of the
[OpenGeoRock suite](https://opengeorock.org). It adds the three features
that v0.1.0 listed as planned: NorSand's cap softening, calibration by
mb, s and a with prediction intervals, and stress-path graphs with any
variable on each axis.

[Español más abajo](#español)

## Download

Ready-to-run programs. You don't need to install Python.

| System | File | How to start it |
|---|---|---|
| Windows 10/11 (x64) | `OGR-Data-0.1.1-windows-x64.zip` | Unzip it and open `OGR Data.exe` |
| macOS (Apple Silicon) | `OGR-Data-0.1.1-macos-arm64.dmg` | Drag `OGR Data.app` to Applications |
| Linux (x86_64) | `OGR-Data-0.1.1-linux-x86_64.tar.gz` | Extract it and run `./ogr-data` |

**The executables are not signed**, so the first time you open one:

- **Windows:** SmartScreen may say "Windows protected your PC". Choose *More info*, then *Run anyway*.
- **macOS:** go to *System Settings → Privacy & Security* and choose *Open Anyway*. If macOS says the app is damaged, run `xattr -dr com.apple.quarantine "/Applications/OGR Data.app"`.
- **Linux:** the archive was built on Ubuntu 24.04. It needs a recent distribution with the usual X11/Wayland desktop libraries (`libxcb-cursor0`, `libegl1`, `libxkbcommon-x11-0`).

Each archive also contains `LICENSE.txt`, the notices of the bundled
libraries (`THIRD-PARTY-NOTICES.md`) and a `README.txt`. Before it was
published, each executable passed a self-test on its own system: the ORMAS
Hoek-Brown case, every bibliographic table, the icons and the main window.

The **MCP server for AI agents** and the **Python API** are not in the
executables. Install them with pip from the source code, as the
[README](https://github.com/samuelsl27/OGR-Data#installation) explains.

Projects saved with v0.1.0 open in v0.1.1.

## What's new

- **NorSand cap softening** (spec 040). The *Cap Softening* box of NorSand
  used to do nothing; it now adds the optional softening term of the
  hardening rule published by Jefferies, Shuttle & Been (2015), Table 1.
  No published numbers exist for it: the tests check that the computed
  states obey that rule, and that the results are unchanged with the box off.
- **Calibration** (spec 041):
  - fit **mb, s and a** directly to rock-mass data, without going through
    GSI and mi;
  - a **prediction interval** at the confidence you choose: the band where
    a new test would fall (non-linear regression statistics, Seber & Wild
    1989; Draper & Smith 1998);
  - the calibrated material is **read-only**, so it stays the result of the fit.
- **Stress-path graphs** (spec 042):
  - **27 variables** for each axis: strain and effective stress
    components, volumetric and deviatoric strain, p, q, σ1, σ2, σ3, pore
    pressure and the total stresses;
  - add and remove graphs, **up to six**, or restore the default ones,
    from the graph editor or *View → Stress Path Graphs*; each change is
    one undo step;
  - the layout is **saved in the project**;
  - a note under each graph names the series it cannot draw and why;
  - CSV, image and report export follow the variables of each graph;
  - the animation panel folds away, and the program remembers it.
- **608 tests** (504 in v0.1.0).

## Known limitations

- The executables are not signed, and there is no build for macOS on Intel.
- Two small layout issues on the other systems, already present in v0.1.0:
  - on macOS and Linux, at the narrowest width of the side panel, a
    drop-down list is 4–5 px narrower than its text;
  - on macOS, the digitized GSI charts open 3–4 px wider than their view.
- New in v0.1.1, found when this release was built: on the Windows machine
  of the build service, with six stress-path graphs at 1366×768, the
  interface in Spanish and the animation panel open, each graph is
  221–222 px wide instead of the 240 px the design asks for (246 px on the
  Windows 11 PC where the program is developed). The graphs are still
  readable; the cause, probably different font metrics, is not diagnosed yet.

  The tests that check these three things are skipped only on the build
  machines where they show, and listed in the test run, like the Windows-only checks and the tests that
  need private reference examples.

## Licence

GNU Affero General Public License v3.0 or later. © 2026 Samuel Sáez López,
Universidad Politécnica de Cartagena.

---

## Español

**Segunda versión de OGR Data.** Añade las tres funciones que la v0.1.0
dejaba pendientes.

**Descarga.** Programas listos para usar, sin instalar Python:

- **Windows 10/11 (x64):** el `.zip`. Descomprímelo y abre `OGR Data.exe`.
- **macOS (Apple Silicon):** el `.dmg`. Arrastra `OGR Data.app` a Aplicaciones.
- **Linux (x86_64):** el `.tar.gz`. Extráelo y ejecuta `./ogr-data`.

**Los ejecutables no están firmados**, así que la primera vez:

- **Windows:** elige *Más información* y después *Ejecutar de todas formas*.
- **macOS:** ve a *Ajustes del Sistema → Privacidad y seguridad* y elige
  *Abrir igualmente*. Si dice que la aplicación está dañada, ejecuta
  `xattr -dr com.apple.quarantine "/Applications/OGR Data.app"`.

Los proyectos guardados con la v0.1.0 se abren en la v0.1.1. El servidor
MCP y la API de Python se instalan con pip desde el código fuente.

**Novedades:**

- **Ablandamiento del casquete de NorSand** (spec 040): la casilla, que
  antes no hacía nada, añade el término opcional de la regla de
  endurecimiento de Jefferies, Shuttle y Been (2015), Tabla 1.
- **Calibración** (spec 041): ajuste directo de mb, s y a con datos de
  macizo, intervalo de predicción con la confianza que elijas, y material
  calibrado de solo lectura.
- **Gráficas de rutas de tensión** (spec 042): 27 variables por eje, hasta
  seis gráficas que se añaden y se quitan, guardadas en el proyecto; una
  nota bajo cada gráfica dice qué series no dibuja y por qué; panel de
  animación plegable.
- **608 tests** (504 en la v0.1.0).

**Anomalías conocidas.** Las dos de la v0.1.0: en macOS y Linux, con el
panel lateral en su ancho mínimo, un desplegable queda 4–5 px más estrecho
que su texto; en macOS, las cartas GSI digitalizadas se abren 3–4 px más
anchas que su vista. Y una nueva: en el Windows del servicio de
compilación, con seis gráficas de rutas a 1366×768, la interfaz en español
y el panel de animación desplegado, cada gráfica mide 221–222 px de ancho
en lugar de los 240 px del diseño (246 px en el PC con Windows 11 donde se
desarrolla); se leen bien, y la causa, probablemente la métrica de las
fuentes, está sin diagnosticar.
