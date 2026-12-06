<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# OGR Data v0.1.0

**The first public release of OGR Data**, the materials workbench of the
[OpenGeoRock suite](https://opengeorock.org): rock and soil strength
properties for geotechnical design, open and traceable, with every formula
cited and every number checked against a published reference.

[Español más abajo](#español)

## Download

Ready-to-run programs. You don't need to install Python.

| System | File | How to start it |
|---|---|---|
| Windows 10/11 (x64) | `OGR-Data-0.1.0-windows-x64.zip` | Unzip it and open `OGR Data.exe` |
| macOS (Apple Silicon) | `OGR-Data-0.1.0-macos-arm64.dmg` | Drag `OGR Data.app` to Applications |
| Linux (x86_64) | `OGR-Data-0.1.0-linux-x86_64.tar.gz` | Extract it and run `./ogr-data` |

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

## What's in it

- **Ten strength criteria:** Mohr-Coulomb, Hoek-Brown, generalized Hoek-Brown
  (by GSI, mi and D, or by mb, s and a), Barton-Bandis, Power Curve,
  Drucker-Prager, Cam-Clay, Modified Cam-Clay, Softening-Hardening and NorSand.
- **Estimating parameters without tests:**
  - σci field grades, mi, D and MR;
  - the 2000 GSI chart, three digitized charts you can click, and the 2013
    quantified chart and calculator;
  - the rock-mass modulus by three methods;
  - σ3max by application (tunnel, slope).
- **From laboratory data to parameters:**
  - triaxial, direct-shear and general failure states, with points you can exclude;
  - stress paths;
  - fitting, and calibration against several states at once (linear
    regression, Levenberg-Marquardt or Simplex).
- **Element test simulation:** uniaxial, triaxial, biaxial, simple shear
  and general tests, drained or undrained, cyclic, and animated.
- **Discontinuities:** Barton-Bandis with φb, JRC and JCS, including the
  scale correction.
- **Soils:**
  - USCS classification (ASTM D2487) with the plasticity chart;
  - typical compacted-soil strengths (UFC 3-220-01N; the SP group from
    NAVFAC DM-7.2), and the classifier can create the material.
- **Materials database:** 150 built-in records, each with its source, plus your own.
- **Output:**
  - a self-contained HTML report in English or Spanish;
  - graphs as PNG, SVG or PDF, and data as CSV;
  - clipboard hand-off to OGR Slip2D and OGR FEM2D.
- **Interface:** English and Spanish, light and dark themes, kPa or MPa,
  undo and redo, `.ogrdata` projects.
- **Automation:** a Python API with named operations and an MCP server
  for AI agents.
- **Validation:** 504 tests. The numerical ones compare against external
  references (ORMAS, Hoek et al. 2002, closed-form solutions, published
  examples), never against a snapshot of the program's own output.

## Known limitations

- The executables are not signed, and there is no build for macOS on Intel.
- The program was developed and measured on Windows. Two small layout
  issues were found on the other systems when the release was built:
  - on macOS and Linux, at the narrowest width of the side panel, a
    drop-down list is 4–5 px narrower than its text;
  - on macOS, the digitized GSI charts open 3–4 px wider than their view.

  The tests that check these two things are skipped on those systems and
  listed in the test run. The Windows-only checks (text measured with the
  Windows fonts, response-time limits on shared CI machines) and the tests
  that need private reference examples are skipped the same way.
- Planned for later versions:
  - NorSand's cap softening (spec 040);
  - in calibration, fitting mb, s and a directly, prediction intervals and
    read-only calibrated materials (spec 041);
  - choosing the variable on each axis of the stress-path graphs (spec 042).

## Licence

GNU Affero General Public License v3.0 or later. © 2026 Samuel Sáez López,
Universidad Politécnica de Cartagena.

---

## Español

**Primera versión pública de OGR Data**, el banco de materiales de la suite
OpenGeoRock: propiedades de resistencia de rocas y suelos, con cada fórmula
citada y cada número contrastado con una referencia publicada.

**Descarga.** Programas listos para usar, sin instalar Python:

- **Windows 10/11 (x64):** el `.zip`. Descomprímelo y abre `OGR Data.exe`.
- **macOS (Apple Silicon):** el `.dmg`. Arrastra `OGR Data.app` a Aplicaciones.
- **Linux (x86_64):** el `.tar.gz`. Extráelo y ejecuta `./ogr-data`.

**Los ejecutables no están firmados**, así que la primera vez:

- **Windows:** elige *Más información* y después *Ejecutar de todas formas*.
- **macOS:** ve a *Ajustes del Sistema → Privacidad y seguridad* y elige
  *Abrir igualmente*. Si dice que la aplicación está dañada, ejecuta
  `xattr -dr com.apple.quarantine "/Applications/OGR Data.app"`.

Cada archivo lleva la licencia, los avisos de las bibliotecas incluidas y
un `README.txt`, y cada ejecutable pasó una autocomprobación en su sistema
antes de publicarse. El servidor MCP y la API de Python se instalan con pip
desde el código fuente.

**Qué incluye:**

- diez criterios de resistencia;
- estimación de parámetros sin ensayos (cartas GSI, tablas bibliográficas,
  módulo del macizo, σ3max por aplicación);
- ajuste y calibración con datos de laboratorio;
- simulación de ensayos;
- Barton-Bandis;
- clasificación USCS;
- base de datos de materiales;
- informe HTML, gráficas y CSV;
- interfaz en inglés y español, temas claro y oscuro;
- API de Python y servidor MCP;
- 504 tests contrastados con referencias externas.

**Anomalías conocidas en otros sistemas:** en macOS y Linux, con el panel
lateral en su ancho mínimo, un desplegable queda 4–5 px más estrecho que su
texto; en macOS, las cartas GSI digitalizadas se abren 3–4 px más anchas
que su vista.

**Pendiente para próximas versiones:** las specs 040 (ablandamiento del
casquete de NorSand), 041 (calibración por mb, s y a, intervalo de
predicción, material de solo lectura) y 042 (variables de los ejes en las
gráficas de rutas de tensión).
