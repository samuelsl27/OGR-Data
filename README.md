<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

<div align="center">

<img src="docs/images/ogr-data-icon.png" alt="OGR Data icon: a binary-code rock specimen broken by shear" width="128">

# OGR Data

### part of the **OpenGeoRock** suite

**Rock and soil strength properties for geotechnical design — open, traceable and free.**

From a GSI chart or a box of triaxial results to the strength parameters
your slope or tunnel model needs, with every formula cited and every number
checked against a published reference.

[![release](https://img.shields.io/github/v/release/samuelsl27/OGR-Data)](#download)
[![tests](https://img.shields.io/badge/tests-632%20passing-brightgreen)](#tests-and-validation)
[![licence](https://img.shields.io/badge/licence-AGPL--3.0--or--later-blue)](LICENSE)
[![python](https://img.shields.io/badge/python-3.11%2B-blue)](#installation)
[![Qt](https://img.shields.io/badge/GUI-PySide6%20(Qt%206)-41cd52)](#installation)
[![MCP](https://img.shields.io/badge/AI%20agents-MCP%20server-8a63d2)](#driven-by-an-ai-agent-mcp)
[![languages](https://img.shields.io/badge/interface-English%20%C2%B7%20Espa%C3%B1ol-informational)](#languages-themes-and-units)
[![status](https://img.shields.io/badge/status-active%20development-orange)](#roadmap)

**English** · [Español](README.es.md)

[opengeorock.org](https://opengeorock.org) ·
[OGR Slip2D](https://github.com/samuelsl27/OGR-Slip2D) ·
[Rules for AI agents](AGENTS.md) ·
[Licence](#licence)

<img src="docs/images/main-window.png" alt="OGR Data main window: three generalized Hoek-Brown materials (intact rock fitted to triaxial tests, rock mass GSI 55, weathered rock mass GSI 35 with D = 0.7) on the principal-stress and shear-normal graphs, with the grouped results on the right" width="900">

<sub>Intact granodiorite fitted to triaxial data, the same rock as a GSI 55 rock mass
with its equivalent Mohr-Coulomb line, and a weathered, blast-disturbed version.
Demo data, generated for the picture.</sub>

</div>

---

## Contents

- [Why it exists](#why-it-exists)
- [At a glance](#at-a-glance)
- [What OGR Data does](#what-ogr-data-does)
  - [Ten strength criteria](#ten-strength-criteria)
  - [Hoek-Brown, in depth](#hoek-brown-in-depth)
  - [Estimating parameters without tests](#estimating-parameters-without-tests)
  - [From laboratory data to parameters](#from-laboratory-data-to-parameters)
  - [Element test simulation and stress paths](#element-test-simulation-and-stress-paths)
  - [Discontinuities: Barton-Bandis and Power Curve](#discontinuities-barton-bandis-and-power-curve)
  - [Soils: USCS classification](#soils-uscs-classification)
  - [Materials database](#materials-database)
  - [Samplers and overlays](#samplers-and-overlays)
  - [Reports, graphs and export](#reports-graphs-and-export)
  - [Projects, undo and the rest of the workflow](#projects-undo-and-the-rest-of-the-workflow)
  - [Languages, themes and units](#languages-themes-and-units)
  - [Hand-off to the rest of the suite](#hand-off-to-the-rest-of-the-suite)
- [Tests and validation](#tests-and-validation)
- [Download](#download)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Scripting: the Python API](#scripting-the-python-api)
- [Driven by an AI agent (MCP)](#driven-by-an-ai-agent-mcp)
- [Units and conventions](#units-and-conventions)
- [Repository layout](#repository-layout)
- [How it is developed](#how-it-is-developed)
- [Roadmap](#roadmap)
- [The OpenGeoRock suite](#the-opengeorock-suite)
- [Key references](#key-references)
- [Licence](#licence) · [Team](#team) · [Citing](#citing)

---

## Why it exists

Every slope, tunnel or foundation analysis starts from a handful of numbers:
a cohesion and a friction angle, a set of Hoek-Brown constants, a joint
roughness. Those numbers decide the factor of safety — yet the tools that
produce them are usually closed, and the path from field description or
laboratory sheet to model input is hard to audit.

**OGR Data makes that path explicit.** It turns field estimates, published
tables and test results into the strength parameters that numerical models
use, and shows you every curve, every intermediate value and every source
along the way. It is the materials workbench of the
[OpenGeoRock suite](#the-opengeorock-suite): what you build here is pasted
straight into [OGR Slip2D](https://github.com/samuelsl27/OGR-Slip2D)
(slope stability) and OGR FEM2D (finite elements).

Three commitments run through the whole program:

- **Every formula has a citable source** — author and year in the code, in
  the results panel and in the report (*Calculated from GSI, mi and D,
  Hoek et al. 2002, eqs. 3-5*).
- **Every number is checked against something external** — a published
  example, a closed-form solution or an independent calculator; never
  against what the code printed yesterday.
- **Nothing is hidden behind the window** — every action of the interface
  is also a named operation of a Python API and a tool of an MCP server.

---

## At a glance

| | |
|---|---|
| **Strength criteria** | 10 — Mohr-Coulomb, Hoek-Brown, Generalized Hoek-Brown, Barton-Bandis, Power Curve, Drucker-Prager, Cam-Clay, Modified Cam-Clay, Softening-Hardening, NorSand |
| **Rock-mass modulus** | 3 methods — Hoek & Diederichs (2006) generalized and simplified, Hoek, Carranza-Torres & Corkum (2002) |
| **σ3max by application** | General, Tunnel, Slope (Hoek et al. 2002) or custom |
| **GSI tools** | 2000 chart selector, three digitized clickable charts (general, flysch, heterogeneous), quantified chart and calculator (2013) |
| **Bibliographic tables** | σci field grades, mi, GSI ranges, D, modulus ratio MR, basic friction φb, soil grades, USCS properties — each row with its source |
| **Laboratory data** | Triaxial, direct shear and general (full tensor) failure states; fitting and multi-state calibration with linear regression, Levenberg-Marquardt or Simplex |
| **Element tests** | Uniaxial, triaxial, biaxial, simple shear and general; drained or undrained; compression or extension; cyclic; animated |
| **Materials database** | 150 built-in records with their reference (Hoek tables, CANMET 1995, MnDOT 2018) plus your own |
| **Soils** | USCS classification (ASTM D2487) with plasticity chart and typical compacted-soil strength |
| **Output** | Self-contained HTML report, PNG/SVG/PDF graphs, CSV data, clipboard hand-off to OGR Slip2D / OGR FEM2D |
| **Automation** | Python API with 39 named operations; MCP server for AI agents |
| **Interface** | English and Spanish, light and dark themes, kPa or MPa, undo/redo, keyboard shortcuts |

---

## What OGR Data does

### Ten strength criteria

Pick a criterion and its envelopes are redrawn as you type: principal
stresses (σ1–σ3) and shear–normal stress (τ–σn) side by side, with the
derived values grouped in the results panel.

| Criterion | Typical use | Envelope | Fit to data | Calibrate | Simulate tests |
|---|---|:-:|:-:|:-:|:-:|
| **Mohr-Coulomb** | soils, equivalent rock parameters | σ1–σ3 and τ–σn | triaxial, direct shear | ✔ | ✔ |
| **Hoek-Brown** | intact rock (classic form) | σ1–σ3 and τ–σn | triaxial | | ✔ |
| **Generalized Hoek-Brown** | jointed rock masses (GSI, mi, D) | σ1–σ3 and τ–σn | triaxial | ✔ | ✔ |
| **Barton-Bandis** | rock joints (φr, JRC, JCS) | τ–σn | direct shear | ✔ | |
| **Power Curve** | joints, infills, curved soil envelopes | τ–σn | direct shear | ✔ | |
| **Drucker-Prager** | soils, numerical-model input | σ1–σ3 | | | ✔ |
| **Cam-Clay** | normally / lightly over-consolidated clays | σ1–σ3 | | | ✔ |
| **Modified Cam-Clay** | clays | σ1–σ3 | | | ✔ |
| **Softening-Hardening** | strain-dependent strength (tables) | σ1–σ3 | | | ✔ |
| **NorSand** | sands, state-parameter based | — | | | ✔ |

Peak and residual parameters, tensile cut-offs and dilation are entered
where the criterion has them, and a parameter that no calculation reads is
not shown — a setting that does nothing is treated as a bug.

### Hoek-Brown, in depth

The generalized Hoek-Brown criterion is the heart of the program:

- **Two ways to define it**: from **GSI, mi and D** (Hoek, Carranza-Torres
  & Corkum 2002), or directly from **mb, s and a** — and *Deduce Equivalent
  GSI* turns the second into the first when the constants come from
  elsewhere.
- **Rock-mass parameters**: σt, σc, the global strength σcm and the
  deformation modulus **Erm** by three methods (Hoek & Diederichs 2006
  generalized and simplified; Hoek, Carranza-Torres & Corkum 2002).
- **The stress range that matters**: σ3max from the **application** —
  *General* (σci/4), *Tunnel* or *Slope* from depth and unit weight
  (Hoek et al. 2002, eqs. 18–19) — or typed in.
- **Equivalent Mohr-Coulomb** c and φ over that range (Hoek et al. 2002,
  eqs. 12–13), and one click to create the **equivalent Mohr-Coulomb
  material** for programs that only accept c and φ.
- **Grouped results**, the same in the panel, the report and the API:
  Hoek-Brown classification, Hoek-Brown criterion, Mohr-Coulomb fit and
  rock-mass parameters, each with the reference it was computed from.
- **Validation of the inputs**: out-of-range GSI, mi, D or σci are flagged
  where you type them, with the reason.

### Estimating parameters without tests

Every input field has a **pick button** that opens the bibliographic tool
for that parameter and writes the value back with one click.

<table>
<tr>
<td width="50%"><img src="docs/images/gsi-flysch.png" alt="GSI chart for flysch (Marinos and Hoek 2000), redrawn and clickable"></td>
<td width="50%"><img src="docs/images/gsi-marinos-2007.png" alt="GSI chart for heterogeneous rock masses (V. Marinos 2007), redrawn and clickable"></td>
</tr>
<tr>
<td><sub>GSI for flysch (Marinos & Hoek 2000): click a point, read the GSI.</sub></td>
<td><sub>GSI for heterogeneous rock masses (V. Marinos 2007), types I–XI.</sub></td>
</tr>
</table>

- **GSI**: the Hoek & Marinos (2000) chart as a structure × surface
  selector; three **digitized charts redrawn as vectors** with their texts
  and sketches — general (2000), flysch (2000) and heterogeneous rock
  masses (V. Marinos 2007) — where a click on the chart reads the GSI from
  the contour lines (maximum error 1.3 GSI at the control points); and the
  **quantified GSI** of Hoek, Carter & Diederichs (2013) as a clickable
  chart and as a calculator from RQD and joint condition (JCond89,
  JCond76 or Jr/Ja). The chart texts can be shown in English or Spanish.
- **σci**: field estimates of uniaxial compressive strength, grades R0–R6.
- **mi**: values for intact rock by rock type, with filters.
- **D**: disturbance factor by excavation and blasting quality.
- **Ei / MR**: modulus ratio by rock type.
- **Barton-Bandis**: residual friction φr from Schmidt hammer rebounds,
  JRC and JCS with the scale correction to block size, basic friction φb.
- **Soils**: field strength grades S1–S5 and the typical c and φ of each
  USCS group (UFC 3-220-01N).

<details>
<summary>More GSI tools: the general chart and the quantified chart</summary>

<img src="docs/images/gsi-chart-2000.png" alt="General GSI chart for jointed rocks (Hoek and Marinos 2000), redrawn and clickable" width="800">

<img src="docs/images/gsi-quantified.png" alt="Quantified GSI chart (Hoek, Carter and Diederichs 2013): 1.5 JCond89 against RQD/2" width="800">

</details>

### From laboratory data to parameters

- **Failure states**: peak test results attached to a material —
  triaxial (σ3, σ1), direct shear (σn, τ) or **general** (the full stress
  tensor) — plotted over the envelopes, with Mohr circles in the
  τ–σn graph. Points can be excluded without deleting them.
- **Fit lab data**: paste a column pair from a spreadsheet and fit
  Mohr-Coulomb, Hoek-Brown, generalized Hoek-Brown, Barton-Bandis or Power
  Curve by linear regression, Levenberg-Marquardt or Simplex; apply the
  result to the material in one click.
- **Calibration**: fit a criterion to **several failure states at once**,
  as lab data or rock-mass data, with absolute or relative error, and add
  the calibrated material to the project.

<table>
<tr>
<td width="50%"><img src="docs/images/calibration.png" alt="Calibration dialog: generalized Hoek-Brown calibrated to the triaxial failure state, giving sigci and mi"></td>
<td width="50%"><img src="docs/images/fit.png" alt="Fit lab data dialog: Hoek-Brown fitted by Levenberg-Marquardt to seven triaxial points"></td>
</tr>
<tr>
<td><sub>Calibration of σci and mi from the triaxial failure state (the data were generated with σci = 120 MPa, mi = 29).</sub></td>
<td><sub>Fit lab data: seven triaxial points, Levenberg-Marquardt.</sub></td>
</tr>
</table>

### Element test simulation and stress paths

<img src="docs/images/stress-paths.png" alt="Stress Path Graphs tab: three drained triaxial tests on a silty sand and an undrained test on a soft clay, with axial stress, volumetric strain, q–deviatoric strain and q–p plots and the animation panel" width="900">

- **Test simulations** for eight criteria: uniaxial, triaxial, biaxial,
  simple shear and a **general** test with any strain direction; drained
  or undrained; compression or extension; monotonic or **cyclic**.
  Elastoplastic integration with brittle residual strength, Drucker-Prager,
  Cam-Clay and Modified Cam-Clay, softening-hardening tables and NorSand.
- **Stress paths**: measured test paths entered step by step and plotted
  against the simulations.
- Four graphs — axial stress, volumetric strain, q–εq and **q–p** with the
  critical-state line — and an **animation** of the specimen along the
  test.

### Discontinuities: Barton-Bandis and Power Curve

<img src="docs/images/joints.png" alt="Barton-Bandis and Power Curve joints on the shear–normal stress graph, with direct shear points and the equivalent Mohr-Coulomb fit" width="900">

Joint criteria live in shear–normal stress space: Barton-Bandis from φr,
JRC and JCS, and the power curve τ = a (σn + d)^b + c for infilled joints
or curved soil envelopes, both with their equivalent Mohr-Coulomb fit over
the normal-stress range of the problem.

### Soils: USCS classification

<img src="docs/images/uscs.png" alt="USCS soil classifier: inputs on the left, plasticity chart with A-line and U-line, and the CL classification with its engineering properties and typical compacted strength" width="900">

The Unified Soil Classification System (ASTM D2487, NRCS criteria) from
grain size and Atterberg limits, with the plasticity chart, the
engineering properties of the group (NRCS NEH 631) and its typical
compacted strength (UFC 3-220-01N, USBR data) — and a button that creates
the Mohr-Coulomb material of that group.

### Materials database

<img src="docs/images/database.png" alt="Materials database: search panel, record list and the record details with its reference" width="900">

150 built-in, read-only records, each with its reference: the mi and
modulus-ratio tables of Hoek's *Practical Rock Engineering*, the physical
properties and Hoek-Brown constants of **CANMET (Jackson, Gorski & Gyenge
1995)** and the rock-core tests of **MnDOT (Folta et al. 2018)**, with
their specimens. Search with wildcards and exact phrases, keep
favourites, add your own records, export to CSV, print to PDF, and use a
record **as a material** or its specimens **as a failure state**.

### Samplers and overlays

- **Stress sampler**: read the envelope at any σ3 or σn.
- **Instantaneous Mohr-Coulomb sampler**: the tangent c and φ at a point
  of a curved envelope.
- **Overlay MC envelope** and **Mogi line** on the graphs.

### Reports, graphs and export

- **Report Generator**: a single, self-contained **HTML report** (cover,
  contents, project summary and settings, graph views, samples, material
  models, failure states, test simulations and stress paths; empty
  sections are left out), ready to print to PDF from the browser.
  *Add View To Report* stores the current graphs with their parameters and
  results.
- **Graph Editor**: titles, axes, limits, grid and legend; export images
  (PNG, SVG, PDF) and the curves as CSV for a spreadsheet.
- **Copy plot** and **Copy data** to the clipboard.

<details>
<summary>What a report looks like: a graph view with its parameters and grouped results</summary>

<img src="docs/images/report.png" alt="HTML report: graph view of the GSI 55 rock mass with both envelopes, and the Hoek-Brown classification, Hoek-Brown criterion, Mohr-Coulomb fit and rock mass parameters, each with its reference" width="800">

</details>

### Projects, undo and the rest of the workflow

- Projects with **many materials**, each with its failure states, stress
  paths and test simulations, saved as `.ogrdata` (plain JSON, versioned
  format; older files keep opening).
- **Undo / redo** of every edit, with a readable name for each step;
  unsaved-changes guard; recent projects.
- Material templates (material, rock, soil), duplicate, colours and
  symbols, visibility of each material on the graphs.
- Import of legacy `.roc` material files.
- Keyboard shortcuts for everything frequent (F1 lists them, F5 computes);
  every action is reachable from a menu, buttons are only shortcuts.

### Languages, themes and units

<table>
<tr>
<td width="50%"><img src="docs/images/main-window-es.png" alt="The main window in Spanish"></td>
<td width="50%"><img src="docs/images/main-window-dark.png" alt="The main window in the dark theme"></td>
</tr>
<tr>
<td><sub>The whole interface — and the HTML report — in Spanish.</sub></td>
<td><sub>Dark theme.</sub></td>
</tr>
</table>

English and Spanish (standard Spanish geotechnical terms), switched from
*View › Language* without losing anything; light and dark themes; stresses
shown in kPa or MPa while the files, the clipboard and the API always use
kPa.

### Hand-off to the rest of the suite

*Copy material* puts the material on the clipboard in an **open, documented
contract** (`OGR-DATA-MATERIAL:` followed by JSON, parameters in kPa) that
OGR Slip2D and OGR FEM2D paste directly, and *Copy data* gives a tabular
version for spreadsheets.

---

## Tests and validation

**632 tests**, run in parallel in about a minute
(`tests/_runner.py`, one process per test file, plus a full serial run
every 100 commits). The numerical tests compare against **external
references**, never against a snapshot of the program's own output:

| Area | Checked against |
|---|---|
| Generalized Hoek-Brown constants, σt, σc, σcm, Erm, equivalent c–φ | ORMAS V2.0 reference values (σci 30 MPa, GSI 50, mi 10, D 0) and Hoek, Carranza-Torres & Corkum (2002) |
| σ3max for tunnels and slopes | Hoek et al. (2002), eqs. 18–19, and ORMAS V2.0 |
| Hoek-Brown linearization of intact rock | Hoek, *Practical Rock Engineering*, ch. 11 |
| Quantified GSI | Hoek, Carter & Diederichs (2013), eqs. 1–6 and Tables 1–3 |
| Digitized GSI charts | control points of the published charts (max. error 1.3 GSI) |
| Barton-Bandis, φr from Schmidt rebound, JRC/JCS scale correction | the published equations of Barton & Bandis |
| Fitting (all criteria, all methods) | closed-form recovery of the parameters that generated the data |
| Calibration | a published verification case (four triaxial points) |
| Element tests — Mohr-Coulomb, Hoek-Brown, Drucker-Prager | closed-form solutions |
| Element tests — Cam-Clay / Modified Cam-Clay | closed forms and an independent fine-step integration of the rate equations |
| Element tests — NorSand | published tutorial cases (Fraser River sand) and an independent implementation of the model |
| Element tests — NorSand Cap Softening | no published numbers exist: the computed states obey the published hardening rule (Jefferies, Shuttle & Been 2015, Table 1), and the results are identical with the box off |
| USCS | ASTM D2487 / NRCS criteria, A-line and U-line |

Interface tests build the real windows off-screen: every visible text goes
through translation (a test fails if a string has no Spanish), every action
is in a menu, every dialog is checked against the project's UX guidelines,
and no test leaks settings, language or theme into the next.

---

## Download

Ready-to-run programs, no Python needed, on the
**[Releases page](https://github.com/samuelsl27/OGR-Data/releases/latest)**:

| System | File | How to start it |
|---|---|---|
| Windows 10/11 (x64) | `OGR-Data-<version>-windows-x64-setup.exe` | Run it: the wizard asks *Install for me only* (no administrator rights) or *for all users* |
| Windows 10/11 (x64) | `OGR-Data-<version>-windows-x64.msi` | The same installer for deployments: `msiexec /i … /qn` installs for all users (`MSIINSTALLPERUSER=1` for the current one) |
| Windows 10/11 (x64) | `OGR-Data-<version>-windows-x64.zip` | Portable: unzip it and open `OGR Data.exe` |
| macOS (Apple Silicon) | `OGR-Data-<version>-macos-arm64.dmg` | Drag `OGR Data.app` to Applications |
| Linux (x86_64) | `OGR-Data-<version>-linux-x86_64.tar.gz` | Extract it and run `./ogr-data` |

Installed with the `.exe` or the `.msi` (use one of them, not both), OGR
Data is in the Start menu, `.ogrdata` projects open with a double click,
and it is uninstalled from *Settings → Apps*, keeping your projects and
settings. The wizard speaks Spanish on a Spanish Windows and English
otherwise.

The executables are not signed: the first time, Windows SmartScreen asks
you to confirm (*More info → Run anyway*), and macOS sends you to
*System Settings → Privacy & Security → Open Anyway*. The `README.txt`
inside each archive has the details. The Python API and the MCP server are
installed from the source code (below).

To build the executable of your own system: `python -m pip install -e ".[build]"`,
then `python packaging/build.py` (it freezes the program with PyInstaller,
runs its self-test and writes the archive to `build/release/`). On Windows
it also builds the two installers, with [Inno Setup 6](https://jrsoftware.org/isinfo.php)
and [WiX Toolset 7.0.1](https://wixtoolset.org) (`dotnet tool install --global wix --version 7.0.1`);
`python packaging/check_installers.py --scope user` installs, checks and
uninstalls them.

---

## Installation

Requirements: **Python 3.11 or newer** on Windows, Linux or macOS.
Dependencies: PySide6, Matplotlib, NumPy and SciPy (all installed
automatically); the MCP SDK only with the `[mcp]` extra.

```powershell
git clone https://github.com/samuelsl27/OGR-Data.git
cd OGR-Data
python -m venv .venv
.venv\Scripts\Activate.ps1          # Linux / macOS: source .venv/bin/activate
python -m pip install -e ".[mcp]"   # or: python -m pip install -e .
```

Run it:

```powershell
python -m ogr_data                   # or simply: ogr-data
```

Run the tests:

```powershell
$env:QT_QPA_PLATFORM='offscreen'; python tests\_runner.py
```

---

## Quick start

1. **New Project** opens with one Mohr-Coulomb material. Change *Failure
   criterion* to **Generalized Hoek Brown**.
2. Type **σci**, **GSI**, **mi** and **D** — or press the table button
   beside each one to pick it from a chart or a table.
3. Choose the **Application** (General, Tunnel or Slope) to set the stress
   range, and read mb, s, a, Erm and the equivalent c and φ in the
   **Results** panel.
4. Add test results with *Tests › Define Failure States…* and adjust the
   parameters with *Tests › Calibrate…*.
5. **Copy material** and paste it into OGR Slip2D — or *Report › Report
   Generator…* for the HTML report.

---

## Scripting: the Python API

Everything the window does is also a named operation of `ogr_data.api`,
with no window and no Qt import, using the same core functions as the
interface:

```python
from ogr_data.api import Workspace, call

ws = Workspace()
call(ws, "project_new", title="Demo")
call(ws, "material_set", criterion="generalized_hoek_brown",
     parameters={"sigci": 30000, "gsi": 50, "mi": 10, "d": 0})
r = call(ws, "material_compute")
r["computed"]          # kPa: mb, s, a, sigt, sigc, sigcm, c, phi, Erm...

call(ws, "gsi_quantified", rqd=60, jcond89=20)          # Hoek, Carter & Diederichs 2013
call(ws, "classify_uscs", fines_pct=62, sand_pct=25, ll=38, pi=17)
call(ws, "render_envelope", save_path="envelope.png")
call(ws, "report_generate", path="report.html")
call(ws, "project_save", path="demo.ogrdata")
```

Wrong arguments come back as clear errors with a hint
(`Unknown parameter of mohr_coulomb 'cohesion'. Hint: Did you mean
'peak_cohesion' or 'residual_cohesion'?`), and every editing operation is one undo step.

| Toolset | Operations |
|---|---|
| info | `catalog` — criteria and their parameters, fits, test types, tables, GSI charts, report sections… |
| project | `project_new`, `project_open`, `project_save`, `project_close`, `project_list`, `project_summary`, `project_set`, `project_history` |
| material | `material_add`, `material_get`, `material_set`, `material_delete`, `material_duplicate`, `material_compute`, `material_equivalent_gsi`, `material_equivalent_mc`, `material_copy`, `material_paste`, `material_import_roc` |
| data | `failure_state_set`, `failure_state_delete`, `stress_path_set`, `stress_path_delete`, `fit_data`, `calibrate` |
| simulation | `test_simulation_set`, `test_simulation_delete`, `test_simulation_run` |
| estimation | `gsi_quantified`, `gsi_chart`, `table_get`, `classify_uscs`, `barton_estimate` |
| database | `database_search`, `database_get`, `database_use` |
| output | `render_envelope`, `report_generate` |

`call(ws, "catalog", kind="criteria")` lists every criterion with its
parameters, units and defaults.

---

## Driven by an AI agent (MCP)

An **MCP server** publishes one tool per API operation, so an AI agent —
Claude, a local model in LM Studio or Ollama, or any MCP client — can
build materials, estimate parameters, fit data, look at the envelopes and
write the report:

```powershell
python -m pip install -e ".[mcp]"
ogr-data-mcp --workdir C:\path\to\projects     # stdio
```

Example client configuration (Claude Desktop, Claude Code and most MCP
clients use the same shape):

```json
{
  "mcpServers": {
    "ogr-data": {
      "command": "C:\\path\\to\\OGR-Data\\.venv\\Scripts\\ogr-data-mcp.exe",
      "args": ["--workdir", "C:\\path\\to\\projects"]
    }
  }
}
```

Options: `--workdir` (folder for relative paths), `--database` (your
materials database), `--log-file`. The server sends the model a short
guide with the rules that change a number (units, defaults of a new
criterion, application modes…) and the full guide as the resource
`ogr-data://guide`. Nothing is printed on standard output: over stdio that
stream is the protocol.

---

## Units and conventions

| Quantity | Interface | Files, clipboard, API |
|---|---|---|
| Stress, strength, modulus | kPa or MPa (*View › Stress unit*) | kPa |
| Unit weight | kN/m³ | kN/m³ |
| Length, depth | m | m |
| Angles | degrees | degrees |
| Strains | fraction | fraction |

Compression is positive. Hoek-Brown inputs follow Hoek, Carranza-Torres &
Corkum (2002): σci of the intact rock, GSI 0–100, mi of the intact rock,
D 0–1.

---

## Repository layout

| Path | Contents |
|---|---|
| [`ogr_data/core/`](ogr_data/core) | Pure computation, no Qt: criteria, Hoek-Brown, fitting, calibration, failure states and stress paths, test simulation, USCS, GSI, database, HTML report, undo history, project format |
| [`ogr_data/data/`](ogr_data/data) | Versioned bibliographic tables (JSON/CSV), a source on every row |
| [`ogr_data/api/`](ogr_data/api) | Named operations without a window |
| [`ogr_data/mcp_server/`](ogr_data/mcp_server) | MCP server: one tool per operation |
| [`ogr_data/gui/`](ogr_data/gui) | PySide6 window, dialogs, themes, icons and translations (`i18n/`) |
| [`tests/`](tests) | Test files and the parallel runner |
| [`spec/`](spec) | Constitution (mission, principles, roadmap, UX guidelines) and one folder per feature specification |
| [`docs/images/`](docs/images) | Screenshots and icons used in this README |

Layers point one way only: `core → api → {gui, mcp_server}`.

---

## How it is developed

OGR Data is built with **spec-driven development**
([hello-sdd](https://github.com/mouredev/hello-sdd) methodology): every
feature is a numbered specification with functional requirements in EARS
form, a plan with the alternatives that were rejected, and tasks of at
most half an hour, each closed with the whole test suite green and a
validation report that maps every requirement to its test. Thirty-six
specifications so far, from the first Hoek-Brown calculator to this
program icon, all in [`spec/`](spec).

The working rules — for people and for AI agents alike — are in
[AGENTS.md](AGENTS.md). The short version:

1. Numerical work is validated against an **external** reference.
2. Every visible text goes through translation, in English and Spanish.
3. Every action is reachable from a menu.
4. Every file carries its SPDX licence identifier.
5. Tests do not leak state.
6. Anomalies are reported before they are fixed.
7. No setting may do nothing: each one has a test that shows it moves a number.
8. The interface follows the [UX guidelines](spec/constitution/ux-guidelines.md).
9. Commercial manuals may be read to understand a feature, never copied:
   formulas are cited by their original scientific source.

---

## Roadmap

Done: the ten criteria, Hoek-Brown with every input route, estimation from
charts and tables, fitting and calibration, failure states and stress
paths, element test simulation (13a–13c), materials database, reports,
graph editor and export, units, multi-material projects, undo/redo,
English/Spanish interface, the full UX review, the vectorized GSI charts,
the parallel test suite, the program icon, executables for Windows, macOS
and Linux (v0.1.0), NorSand cap softening, calibration by mb, s and a
with prediction intervals, and stress-path graphs with any variable on
each axis (v0.1.1), and Windows installers, .exe and .msi, with .ogrdata
projects opening with a double click (v0.1.2), with the OGR Data icon in
their wizards (v0.1.3).

Next ideas: native PDF export, imperial units, and the pending items
listed in the open specifications of [`spec/features/`](spec/features)
(JRC profiles, more database sources, advanced pick dialogs).

---

## The OpenGeoRock suite

| Program | What it does | Status |
|---|---|---|
| [**OGR Slip2D**](https://github.com/samuelsl27/OGR-Slip2D) | 2D slope stability: limit equilibrium, finite-element groundwater, probabilistic analysis | active development |
| **OGR Data** (this repository) | Rock and soil material properties | active development |
| [**OGR FEM2D**](https://github.com/samuelsl27/OGR-FEM2D) | 2D geotechnical finite elements: stress–strain, stages, strength reduction | in preparation |
| [**OGR Core**](https://github.com/samuelsl27/OGR-Core) | Shared core: geometry, materials, project model, mesh and seepage | shared library |
| [**OGR GUI**](https://github.com/samuelsl27/OGR-GUI) | Interface pieces the programs share | shared library |

OGR Data is deliberately **independent**: it does not depend on OGR Core,
and talks to the other programs through the open clipboard contract.

Website: **[opengeorock.org](https://opengeorock.org)**.

---

## Key references

- Hoek, E., Carranza-Torres, C. & Corkum, B. (2002). *Hoek-Brown failure
  criterion — 2002 edition*. Proc. NARMS-TAC, Toronto, 267–273.
- Hoek, E. & Diederichs, M.S. (2006). Empirical estimation of rock mass
  modulus. *Int. J. Rock Mech. Min. Sci.* 43, 203–215.
- Hoek, E. & Marinos, P. (2000). GSI: a geologically friendly tool for rock
  mass strength estimation. *Proc. GeoEng2000*, Melbourne, 1422–1440.
- Marinos, P. & Hoek, E. (2001). Estimating the geotechnical properties of
  heterogeneous rock masses such as flysch. *Bull. Eng. Geol. Env.* 60, 85–92.
- Marinos, V. (2014). Tunnel behaviour and support associated with the
  weak rock masses of flysch. *J. Rock Mech. Geotech. Eng.* 6(3), 227–239.
- Hoek, E., Carter, T.G. & Diederichs, M.S. (2013). Quantification of the
  Geological Strength Index chart. *47th US Rock Mechanics / Geomechanics
  Symposium*, ARMA 13-672.
- Barton, N. & Bandis, S. (1990). Review of predictive capabilities of
  JRC-JCS model in engineering practice. *Rock Joints*, Balkema, 603–610.
- Jackson, R., Gorski, B. & Gyenge, M. (1995). *Geotechnical Properties of
  Rock*. CANMET, Natural Resources Canada.
- Folta, B., Sharpe, J., Hu, C. & Labuz, J. (2018). *Development of a Rock
  Strength Database*. Minnesota DOT, MN/RC 2018-19.
- Jefferies, M. & Been, K. (2016). *Soil Liquefaction: A Critical State
  Approach*, 2nd ed. CRC Press (NorSand).
- USDA NRCS, *National Engineering Handbook*, Part 631, ch. 3 (USCS
  properties); UFC 3-220-01N (typical strength of compacted soils).

The source of every table row and every formula is in the code and in
`ogr_data/data/`.

---

## Licence

**AGPL-3.0-or-later** — see [LICENSE](LICENSE). You may use, study, modify
and share OGR Data; if you distribute a modified version, or offer it to
others over a network, you must publish its source under the same
licence.

---

## Team

**Samuel Sáez López** — author, copyright holder and maintainer. Mining
engineer and PhD candidate at the **Universidad Politécnica de Cartagena
(UPCT)**, in the *Technology and Modelling in Civil, Mining and Environmental
Engineering* programme.

**Prof. Emilio Trigueros Tornero** — academic supervisor of the doctoral
research at UPCT and collaborator in the scientific direction of the
project.

Collaborators: **Universidad Politécnica de Cartagena** (academic framework)
and **IMGA S.L.P.** — Ingeniería Minera, Geológica y Ambiental (professional
collaborator).

---

## Citing

If OGR Data contributes to published work (GitHub's *Cite this repository*
button gives the same data, from [CITATION.cff](CITATION.cff)):

```bibtex
@software{ogr_data,
  author  = {Sáez López, Samuel},
  title   = {{OGR Data}: rock and soil strength properties for the
             OpenGeoRock suite},
  year    = {2026},
  url     = {https://github.com/samuelsl27/OGR-Data},
  note    = {Universidad Politécnica de Cartagena. AGPL-3.0-or-later}
}
```

---

<div align="center">

<img src="docs/images/ogr-symbol.png" alt="OpenGeoRock symbol" width="48">

**[opengeorock.org](https://opengeorock.org)**

© 2026 Samuel Sáez López — Universidad Politécnica de Cartagena ·
AGPL-3.0-or-later

</div>
