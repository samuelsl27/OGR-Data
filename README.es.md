<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

<div align="center">

<img src="docs/images/ogr-data-icon.png" alt="Icono de OGR Data: una probeta de código binario rota por cizalla" width="128">

# OGR Data

### parte de la suite **OpenGeoRock**

**Propiedades resistentes de rocas y suelos para el diseño geotécnico — abiertas, trazables y libres.**

De una carta GSI o una caja de ensayos triaxiales a los parámetros de
resistencia que necesita tu modelo de talud o de túnel, con cada fórmula
citada y cada número contrastado con una referencia publicada.

[![versión](https://img.shields.io/github/v/release/samuelsl27/OGR-Data?label=versi%C3%B3n)](#descarga)
[![tests](https://img.shields.io/badge/tests-632%20en%20verde-brightgreen)](#tests-y-validación)
[![licencia](https://img.shields.io/badge/licencia-AGPL--3.0--or--later-blue)](LICENSE)
[![python](https://img.shields.io/badge/python-3.11%2B-blue)](#instalación)
[![Qt](https://img.shields.io/badge/interfaz-PySide6%20(Qt%206)-41cd52)](#instalación)
[![MCP](https://img.shields.io/badge/agentes%20IA-servidor%20MCP-8a63d2)](#manejado-por-un-agente-de-ia-mcp)
[![idiomas](https://img.shields.io/badge/interfaz-English%20%C2%B7%20Espa%C3%B1ol-informational)](#idiomas-temas-y-unidades)
[![estado](https://img.shields.io/badge/estado-desarrollo%20activo-orange)](#hoja-de-ruta)

[English](README.md) · **Español**

[opengeorock.org](https://opengeorock.org) ·
[OGR Slip2D](https://github.com/samuelsl27/OGR-Slip2D) ·
[Reglas para agentes de IA](AGENTS.md) ·
[Licencia](#licencia)

<img src="docs/images/main-window-es.png" alt="Ventana principal de OGR Data en español: tres materiales Hoek-Brown generalizado (roca intacta ajustada a ensayos triaxiales, macizo GSI 55 y macizo meteorizado GSI 35 con D = 0,7) en las gráficas de tensiones principales y de tensión tangencial-normal, con los resultados agrupados a la derecha" width="900">

<sub>Granodiorita intacta ajustada a ensayos triaxiales, la misma roca como macizo
de GSI 55 y una versión meteorizada y alterada por voladura. Datos de
demostración, generados para la imagen.</sub>

</div>

---

## Contenido

- [Por qué existe](#por-qué-existe)
- [De un vistazo](#de-un-vistazo)
- [Qué hace OGR Data](#qué-hace-ogr-data)
  - [Diez criterios de resistencia](#diez-criterios-de-resistencia)
  - [Hoek-Brown, a fondo](#hoek-brown-a-fondo)
  - [Estimar parámetros sin ensayos](#estimar-parámetros-sin-ensayos)
  - [De los datos de laboratorio a los parámetros](#de-los-datos-de-laboratorio-a-los-parámetros)
  - [Simulación de ensayos y trayectorias de tensiones](#simulación-de-ensayos-y-trayectorias-de-tensiones)
  - [Discontinuidades: Barton-Bandis y Power Curve](#discontinuidades-barton-bandis-y-power-curve)
  - [Suelos: clasificación USCS](#suelos-clasificación-uscs)
  - [Base de datos de materiales](#base-de-datos-de-materiales)
  - [Muestreadores y superposiciones](#muestreadores-y-superposiciones)
  - [Informes, gráficas y exportación](#informes-gráficas-y-exportación)
  - [Proyectos, deshacer y el resto del flujo](#proyectos-deshacer-y-el-resto-del-flujo)
  - [Idiomas, temas y unidades](#idiomas-temas-y-unidades)
  - [Paso al resto de la suite](#paso-al-resto-de-la-suite)
- [Tests y validación](#tests-y-validación)
- [Descarga](#descarga)
- [Instalación](#instalación)
- [Primeros pasos](#primeros-pasos)
- [Programarlo: la API de Python](#programarlo-la-api-de-python)
- [Manejado por un agente de IA (MCP)](#manejado-por-un-agente-de-ia-mcp)
- [Unidades y convenios](#unidades-y-convenios)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Cómo se desarrolla](#cómo-se-desarrolla)
- [Hoja de ruta](#hoja-de-ruta)
- [La suite OpenGeoRock](#la-suite-opengeorock)
- [Referencias principales](#referencias-principales)
- [Licencia](#licencia) · [Equipo](#equipo) · [Cómo citarlo](#cómo-citarlo)

---

## Por qué existe

Todo cálculo de un talud, un túnel o una cimentación empieza por un puñado
de números: una cohesión y un ángulo de rozamiento, unas constantes de
Hoek-Brown, una rugosidad de junta. Esos números deciden el factor de
seguridad, y sin embargo las herramientas que los producen suelen ser
cerradas, y el camino desde la descripción de campo o la hoja de
laboratorio hasta el dato del modelo es difícil de auditar.

**OGR Data hace explícito ese camino.** Convierte estimaciones de campo,
tablas publicadas y resultados de ensayo en los parámetros de resistencia
que usan los modelos numéricos, y enseña cada curva, cada valor intermedio
y cada fuente por el camino. Es el banco de materiales de la
[suite OpenGeoRock](#la-suite-opengeorock): lo que se prepara aquí se pega
directamente en [OGR Slip2D](https://github.com/samuelsl27/OGR-Slip2D)
(estabilidad de taludes) y en OGR FEM2D (elementos finitos).

Tres compromisos recorren todo el programa:

- **Cada fórmula tiene una fuente citable**: autor y año en el código, en
  el panel de resultados y en el informe (*Calculado a partir de GSI, mi y
  D, Hoek et al. 2002, ecs. 3-5*).
- **Cada número se contrasta con algo externo**: un ejemplo publicado, una
  solución cerrada o una calculadora independiente; nunca con lo que el
  código imprimía ayer.
- **Nada se esconde tras la ventana**: cada acción de la interfaz es
  también una operación con nombre de una API de Python y una herramienta
  de un servidor MCP.

---

## De un vistazo

| | |
|---|---|
| **Criterios de resistencia** | 10: Mohr-Coulomb, Hoek-Brown, Hoek-Brown generalizado, Barton-Bandis, Power Curve, Drucker-Prager, Cam-Clay, Cam-Clay modificado, Softening-Hardening, NorSand |
| **Módulo del macizo** | 3 métodos: Hoek y Diederichs (2006) generalizado y simplificado; Hoek, Carranza-Torres y Corkum (2002) |
| **σ3max por aplicación** | General, Túnel, Talud (Hoek et al. 2002) o personalizado |
| **Herramientas de GSI** | selector de la carta 2000, tres cartas digitalizadas con clic (general, flysch, heterogénea) y la carta cuantificada y su calculadora (2013) |
| **Tablas bibliográficas** | grados de campo de σci, mi, rangos de GSI, D, relación de módulos MR, rozamiento básico φb, grados de suelo, propiedades USCS; cada fila con su fuente |
| **Datos de laboratorio** | estados de rotura triaxial, de corte directo y generales (tensor completo); ajuste y calibración con varios estados por regresión lineal, Levenberg-Marquardt o Simplex |
| **Ensayos simulados** | uniaxial, triaxial, biaxial, corte simple y general; drenado o no drenado; compresión o extensión; cíclico; animado |
| **Base de datos de materiales** | 150 registros incluidos con su referencia (tablas de Hoek, CANMET 1995, MnDOT 2018) y los tuyos |
| **Suelos** | clasificación USCS (ASTM D2487) con carta de plasticidad y resistencia típica del suelo compactado |
| **Salidas** | informe HTML autocontenido, gráficas PNG/SVG/PDF, datos CSV, portapapeles hacia OGR Slip2D / OGR FEM2D |
| **Automatización** | API de Python con 39 operaciones con nombre; servidor MCP para agentes de IA |
| **Interfaz** | inglés y español, temas claro y oscuro, kPa o MPa, deshacer/rehacer, atajos de teclado |

---

## Qué hace OGR Data

### Diez criterios de resistencia

Se elige un criterio y sus envolventes se redibujan mientras se escribe:
tensiones principales (σ1–σ3) y tensión tangencial–normal (τ–σn) una
junto a otra, con los valores derivados agrupados en el panel de
resultados.

| Criterio | Uso típico | Envolvente | Ajuste a datos | Calibración | Simulación de ensayos |
|---|---|:-:|:-:|:-:|:-:|
| **Mohr-Coulomb** | suelos, parámetros equivalentes de roca | σ1–σ3 y τ–σn | triaxial, corte directo | ✔ | ✔ |
| **Hoek-Brown** | roca intacta (forma clásica) | σ1–σ3 y τ–σn | triaxial | | ✔ |
| **Hoek-Brown generalizado** | macizos rocosos diaclasados (GSI, mi, D) | σ1–σ3 y τ–σn | triaxial | ✔ | ✔ |
| **Barton-Bandis** | juntas de roca (φr, JRC, JCS) | τ–σn | corte directo | ✔ | |
| **Power Curve** | juntas, rellenos, envolventes curvas de suelo | τ–σn | corte directo | ✔ | |
| **Drucker-Prager** | suelos, datos para modelos numéricos | σ1–σ3 | | | ✔ |
| **Cam-Clay** | arcillas normalmente o ligeramente sobreconsolidadas | σ1–σ3 | | | ✔ |
| **Cam-Clay modificado** | arcillas | σ1–σ3 | | | ✔ |
| **Softening-Hardening** | resistencia dependiente de la deformación (tablas) | σ1–σ3 | | | ✔ |
| **NorSand** | arenas, basado en el parámetro de estado | — | | | ✔ |

Se introducen parámetros de pico y residuales, cortes a tracción y
dilatancia donde el criterio los tiene, y un parámetro que ningún cálculo
lee no se muestra: un ajuste que no hace nada se trata como un error.

### Hoek-Brown, a fondo

El criterio de Hoek-Brown generalizado es el corazón del programa:

- **Dos formas de definirlo**: a partir de **GSI, mi y D** (Hoek,
  Carranza-Torres y Corkum 2002), o directamente con **mb, s y a**; y
  *Deducir GSI equivalente* convierte lo segundo en lo primero cuando las
  constantes vienen de otro sitio.
- **Parámetros del macizo**: σt, σc, la resistencia global σcm y el módulo
  de deformación **Erm** por tres métodos (Hoek y Diederichs 2006
  generalizado y simplificado; Hoek, Carranza-Torres y Corkum 2002).
- **El rango de tensiones que importa**: σ3max a partir de la
  **aplicación** —*General* (σci/4), *Túnel* o *Talud* según profundidad y
  peso específico (Hoek et al. 2002, ecs. 18–19)— o escrito a mano.
- **Mohr-Coulomb equivalente**: c y φ en ese rango (Hoek et al. 2002,
  ecs. 12–13), y un clic para crear el **material Mohr-Coulomb
  equivalente** para los programas que solo admiten c y φ.
- **Resultados agrupados**, iguales en el panel, el informe y la API:
  clasificación Hoek-Brown, criterio Hoek-Brown, ajuste Mohr-Coulomb y
  parámetros del macizo, cada uno con la referencia de la que sale.
- **Validación de las entradas**: GSI, mi, D o σci fuera de rango se
  señalan donde se escriben, con el motivo.

### Estimar parámetros sin ensayos

Cada campo tiene un **botón de selección** que abre la herramienta
bibliográfica de ese parámetro y devuelve el valor con un clic.

<table>
<tr>
<td width="50%"><img src="docs/images/gsi-chart-2000-es.png" alt="Carta GSI para rocas diaclasadas (Hoek y Marinos 2000), redibujada, con los textos en español"></td>
<td width="50%"><img src="docs/images/gsi-marinos-2007.png" alt="Carta GSI para macizos heterogéneos (V. Marinos 2007), redibujada y con clic"></td>
</tr>
<tr>
<td><sub>Carta GSI general (Hoek y Marinos 2000) con los textos en español: clic en un punto y se lee el GSI.</sub></td>
<td><sub>GSI para macizos heterogéneos (V. Marinos 2007), tipos I–XI.</sub></td>
</tr>
</table>

- **GSI**: la carta de Hoek y Marinos (2000) como selector de estructura
  × superficie; tres **cartas digitalizadas y redibujadas en vectorial**
  con sus textos y croquis —general (2000), flysch (2000) y macizos
  heterogéneos (V. Marinos 2007)— en las que un clic lee el GSI de las
  isolíneas (error máximo de 1,3 GSI en los puntos de control); y el
  **GSI cuantificado** de Hoek, Carter y Diederichs (2013) como carta con
  clic y como calculadora a partir del RQD y la condición de las juntas
  (JCond89, JCond76 o Jr/Ja). Los textos de las cartas se pueden ver en
  inglés o en español.
- **σci**: estimaciones de campo de la resistencia a compresión simple,
  grados R0–R6.
- **mi**: valores para roca intacta por tipo de roca, con filtros.
- **D**: factor de alteración según la excavación y la calidad de la
  voladura.
- **Ei / MR**: relación de módulos por tipo de roca.
- **Barton-Bandis**: rozamiento residual φr a partir de rebotes del
  esclerómetro Schmidt, JRC y JCS con la corrección de escala al tamaño de
  bloque, rozamiento básico φb.
- **Suelos**: grados de resistencia de campo S1–S5 y la c y φ típicas de
  cada grupo USCS (UFC 3-220-01N).

<details>
<summary>Más herramientas de GSI: la carta de flysch y la carta cuantificada</summary>

<img src="docs/images/gsi-flysch.png" alt="Carta GSI para flysch (Marinos y Hoek 2000), redibujada y con clic" width="800">

<img src="docs/images/gsi-quantified.png" alt="Carta GSI cuantificada (Hoek, Carter y Diederichs 2013): 1,5 JCond89 frente a RQD/2" width="800">

</details>

### De los datos de laboratorio a los parámetros

- **Estados de rotura**: resultados de pico de ensayos asociados a un
  material —triaxial (σ3, σ1), corte directo (σn, τ) o **general** (el
  tensor de tensiones completo)— dibujados sobre las envolventes, con los
  círculos de Mohr en la gráfica τ–σn. Un punto se puede excluir sin
  borrarlo.
- **Ajustar datos de laboratorio**: se pega un par de columnas de una hoja
  de cálculo y se ajusta Mohr-Coulomb, Hoek-Brown, Hoek-Brown
  generalizado, Barton-Bandis o Power Curve por regresión lineal,
  Levenberg-Marquardt o Simplex; el resultado pasa al material con un clic.
- **Calibración**: ajuste de un criterio a **varios estados de rotura a la
  vez**, como datos de laboratorio o de macizo, con error absoluto o
  relativo, y el material calibrado se añade al proyecto.

<table>
<tr>
<td width="50%"><img src="docs/images/calibration.png" alt="Diálogo de calibración: Hoek-Brown generalizado calibrado con el estado de rotura triaxial, que da σci y mi"></td>
<td width="50%"><img src="docs/images/fit.png" alt="Diálogo de ajuste: Hoek-Brown ajustado por Levenberg-Marquardt a siete puntos triaxiales"></td>
</tr>
<tr>
<td><sub>Calibración de σci y mi con el estado de rotura triaxial (los datos se generaron con σci = 120 MPa, mi = 29).</sub></td>
<td><sub>Ajuste a datos de laboratorio: siete puntos triaxiales, Levenberg-Marquardt.</sub></td>
</tr>
</table>

### Simulación de ensayos y trayectorias de tensiones

<img src="docs/images/stress-paths-es.png" alt="Pestaña de gráficas de trayectorias de tensiones: tres triaxiales drenados en una arena limosa y uno no drenado en una arcilla blanda, con tensión axial, deformación volumétrica, q–deformación desviadora y q–p, y el panel de animación" width="900">

- **Ensayos simulados** para ocho criterios: uniaxial, triaxial, biaxial,
  corte simple y un ensayo **general** con cualquier dirección de
  deformación; drenado o no drenado; compresión o extensión; monótono o
  **cíclico**. Integración elastoplástica con resistencia residual frágil,
  Drucker-Prager, Cam-Clay y Cam-Clay modificado, tablas de
  softening-hardening y NorSand.
- **Trayectorias de tensiones**: trayectorias medidas, paso a paso,
  dibujadas frente a las simulaciones.
- Cuatro gráficas —tensión axial, deformación volumétrica, q–εq y **q–p**
  con la línea de estado crítico— y una **animación** de la probeta a lo
  largo del ensayo.

### Discontinuidades: Barton-Bandis y Power Curve

<img src="docs/images/joints.png" alt="Juntas Barton-Bandis y Power Curve en la gráfica de tensión tangencial–normal, con puntos de corte directo y el ajuste Mohr-Coulomb equivalente" width="900">

Los criterios de juntas viven en el espacio tensión tangencial–normal:
Barton-Bandis a partir de φr, JRC y JCS, y la curva potencial
τ = a (σn + d)^b + c para juntas con relleno o envolventes curvas de
suelo, ambos con su ajuste Mohr-Coulomb equivalente en el rango de
tensiones normales del problema.

### Suelos: clasificación USCS

<img src="docs/images/uscs-es.png" alt="Clasificador de suelos USCS: entradas a la izquierda, carta de plasticidad con la línea A y la línea U, y la clasificación CL con sus propiedades y su resistencia típica compactado" width="900">

El Sistema Unificado de Clasificación de Suelos (ASTM D2487, criterios
NRCS) a partir de la granulometría y los límites de Atterberg, con la
carta de plasticidad, las propiedades del grupo (NRCS NEH 631) y su
resistencia típica compactado (UFC 3-220-01N, datos del USBR), y un botón
que crea el material Mohr-Coulomb de ese grupo.

### Base de datos de materiales

<img src="docs/images/database.png" alt="Base de datos de materiales: panel de búsqueda, lista de registros y la ficha del registro con su referencia" width="900">

150 registros incluidos, de solo lectura, cada uno con su referencia: las
tablas de mi y de relación de módulos de *Practical Rock Engineering* de
Hoek, las propiedades físicas y las constantes de Hoek-Brown de **CANMET
(Jackson, Gorski y Gyenge 1995)** y los ensayos de testigos de **MnDOT
(Folta et al. 2018)**, con sus probetas. Búsqueda con comodines y frases
exactas, favoritos, registros propios, exportación a CSV, impresión a PDF,
y un registro se usa **como material** o sus probetas **como estado de
rotura**.

### Muestreadores y superposiciones

- **Muestreador de tensiones**: lee la envolvente en cualquier σ3 o σn.
- **Muestreador Mohr-Coulomb instantáneo**: la c y la φ tangentes en un
  punto de una envolvente curva.
- **Envolvente MC superpuesta** y **línea de Mogi** en las gráficas.

### Informes, gráficas y exportación

- **Generador de informes**: un único **informe HTML autocontenido**
  (portada, índice, resumen y ajustes del proyecto, vistas de gráficas,
  muestras, modelos de material, estados de rotura, ensayos simulados y
  trayectorias; las secciones vacías se omiten), listo para imprimir a PDF
  desde el navegador. *Añadir vista al informe* guarda las gráficas
  actuales con sus parámetros y resultados.
- **Editor de gráficas**: títulos, ejes, límites, rejilla y leyenda;
  exportación de imágenes (PNG, SVG, PDF) y de las curvas a CSV.
- **Copiar gráfica** y **Copiar datos** al portapapeles.

<details>
<summary>Cómo es un informe: una vista de gráficas con sus parámetros y los resultados agrupados</summary>

<img src="docs/images/report.png" alt="Informe HTML: vista de gráficas del macizo de GSI 55 con sus dos envolventes, y la clasificación Hoek-Brown, el criterio Hoek-Brown, el ajuste Mohr-Coulomb y los parámetros del macizo, cada uno con su referencia" width="800">

<sub>El informe de la imagen está en inglés; con la interfaz en español sale en español.</sub>

</details>

### Proyectos, deshacer y el resto del flujo

- Proyectos con **varios materiales**, cada uno con sus estados de rotura,
  trayectorias y ensayos simulados, guardados como `.ogrdata` (JSON puro,
  formato versionado; los ficheros antiguos siguen abriendo).
- **Deshacer / rehacer** de cada edición, con un nombre legible por paso;
  aviso de cambios sin guardar; proyectos recientes.
- Plantillas de material (material, roca, suelo), duplicar, colores y
  símbolos, visibilidad de cada material en las gráficas.
- Importación de ficheros de material `.roc` antiguos.
- Atajos de teclado para todo lo frecuente (F1 los lista, F5 calcula);
  toda acción está en un menú y los botones son solo atajos.

### Idiomas, temas y unidades

<table>
<tr>
<td width="50%"><img src="docs/images/main-window.png" alt="La ventana principal en inglés"></td>
<td width="50%"><img src="docs/images/main-window-dark.png" alt="La ventana principal con el tema oscuro"></td>
</tr>
<tr>
<td><sub>Toda la interfaz —y el informe HTML— también en inglés.</sub></td>
<td><sub>Tema oscuro.</sub></td>
</tr>
</table>

Inglés y español (con la terminología geotécnica castellana estándar),
cambiando desde *Vista › Idioma* sin perder nada; temas claro y oscuro;
tensiones en kPa o MPa en pantalla, mientras que los ficheros, el
portapapeles y la API usan siempre kPa.

### Paso al resto de la suite

*Copiar material* pone el material en el portapapeles con un **contrato
abierto y documentado** (`OGR-DATA-MATERIAL:` seguido de JSON, parámetros
en kPa) que OGR Slip2D y OGR FEM2D pegan directamente, y *Copiar datos* da
una versión tabular para hojas de cálculo.

---

## Tests y validación

**632 tests**, en paralelo en torno a un minuto (`tests/_runner.py`, un
proceso por archivo de test, y una corrida completa en serie cada 100
commits). Los tests numéricos se comparan con **referencias externas**,
nunca con una instantánea de lo que imprime el propio programa:

| Área | Contrastado con |
|---|---|
| Constantes de Hoek-Brown generalizado, σt, σc, σcm, Erm, c–φ equivalentes | valores de referencia de ORMAS V2.0 (σci 30 MPa, GSI 50, mi 10, D 0) y Hoek, Carranza-Torres y Corkum (2002) |
| σ3max para túneles y taludes | Hoek et al. (2002), ecs. 18–19, y ORMAS V2.0 |
| Linealización de Hoek-Brown de roca intacta | Hoek, *Practical Rock Engineering*, cap. 11 |
| GSI cuantificado | Hoek, Carter y Diederichs (2013), ecs. 1–6 y tablas 1–3 |
| Cartas GSI digitalizadas | puntos de control de las cartas publicadas (error máx. 1,3 GSI) |
| Barton-Bandis, φr por esclerómetro, corrección de escala de JRC/JCS | las ecuaciones publicadas de Barton y Bandis |
| Ajuste (todos los criterios y métodos) | recuperación exacta de los parámetros que generaron los datos |
| Calibración | un caso de verificación publicado (cuatro puntos triaxiales) |
| Ensayos simulados — Mohr-Coulomb, Hoek-Brown, Drucker-Prager | soluciones cerradas |
| Ensayos simulados — Cam-Clay / Cam-Clay modificado | soluciones cerradas y una integración independiente, a paso fino, de las ecuaciones |
| Ensayos simulados — NorSand | casos de tutorial publicados (arena de Fraser River) y una implementación independiente del modelo |
| Ensayos simulados — ablandamiento del casquete de NorSand | no hay cifras publicadas: los estados calculados cumplen la ley de endurecimiento publicada (Jefferies, Shuttle y Been 2015, tabla 1), y con la casilla desactivada los resultados son idénticos |
| USCS | criterios ASTM D2487 / NRCS, línea A y línea U |

Los tests de interfaz construyen las ventanas reales sin pantalla: todo
texto visible pasa por la traducción (un test falla si a un texto le falta
el español), toda acción está en un menú, cada diálogo se revisa con la
guía de UX del proyecto y ningún test deja ajustes, idioma o tema
cambiados para el siguiente.

---

## Descarga

Programas listos para usar, sin instalar Python, en la
**[página de versiones](https://github.com/samuelsl27/OGR-Data/releases/latest)**:

| Sistema | Archivo | Cómo se abre |
|---|---|---|
| Windows 10/11 (x64) | `OGR-Data-<versión>-windows-x64-setup.exe` | Ejecútalo: el asistente pregunta *Instalar solo para mí* (sin permisos de administrador) o *para todos los usuarios* |
| Windows 10/11 (x64) | `OGR-Data-<versión>-windows-x64.msi` | El mismo instalador para despliegues: `msiexec /i … /qn` instala para todos (`MSIINSTALLPERUSER=1`, para el usuario actual) |
| Windows 10/11 (x64) | `OGR-Data-<versión>-windows-x64.zip` | Portátil: descomprímelo y abre `OGR Data.exe` |
| macOS (Apple Silicon) | `OGR-Data-<versión>-macos-arm64.dmg` | Arrastra `OGR Data.app` a Aplicaciones |
| Linux (x86_64) | `OGR-Data-<versión>-linux-x86_64.tar.gz` | Extráelo y ejecuta `./ogr-data` |

Instalado con el `.exe` o con el `.msi` (uno de los dos, no ambos), OGR
Data aparece en el menú Inicio, los proyectos `.ogrdata` se abren con
doble clic y se desinstala desde *Configuración → Aplicaciones*,
conservando tus proyectos y tus ajustes. El asistente sale en español si
Windows está en español y en inglés en cualquier otro caso.

Los ejecutables no están firmados: la primera vez Windows SmartScreen pide
confirmación (*Más información → Ejecutar de todas formas*) y macOS lleva
a *Ajustes del Sistema → Privacidad y seguridad → Abrir igualmente*. El
`README.txt` de cada archivo lo explica. La API de Python y el servidor
MCP se instalan desde el código fuente (abajo).

Para compilar el ejecutable de tu sistema: `python -m pip install -e ".[build]"`
y después `python packaging/build.py` (congela el programa con PyInstaller,
pasa su autocomprobación y deja el archivo en `build/release/`). En Windows
compila además los dos instaladores, con [Inno Setup 6](https://jrsoftware.org/isinfo.php)
y [WiX Toolset 7.0.1](https://wixtoolset.org) (`dotnet tool install --global wix --version 7.0.1`);
`python packaging/check_installers.py --scope user` los instala, los
comprueba y los desinstala.

---

## Instalación

Requisitos: **Python 3.11 o posterior** en Windows, Linux o macOS.
Dependencias: PySide6, Matplotlib, NumPy y SciPy (se instalan solas); el
SDK de MCP solo con el extra `[mcp]`.

```powershell
git clone https://github.com/samuelsl27/OGR-Data.git
cd OGR-Data
python -m venv .venv
.venv\Scripts\Activate.ps1          # Linux / macOS: source .venv/bin/activate
python -m pip install -e ".[mcp]"   # o: python -m pip install -e .
```

Para abrirlo:

```powershell
python -m ogr_data                   # o simplemente: ogr-data
```

Para pasar los tests:

```powershell
$env:QT_QPA_PLATFORM='offscreen'; python tests\_runner.py
```

---

## Primeros pasos

1. **Nuevo proyecto** abre con un material Mohr-Coulomb. Cambia *Criterio
   de rotura* a **Hoek Brown generalizado**.
2. Escribe **σci**, **GSI**, **mi** y **D**, o pulsa el botón de tabla
   junto a cada uno para elegirlo en una carta o una tabla.
3. Elige la **Aplicación** (General, Túnel o Talud) para fijar el rango de
   tensiones, y lee mb, s, a, Erm y la c y φ equivalentes en el panel de
   **Resultados**.
4. Añade resultados de ensayo con *Ensayos › Definir estados de rotura…* y
   ajusta los parámetros con *Ensayos › Calibrar…*.
5. **Copiar material** y pégalo en OGR Slip2D, o *Informe › Generador de
   informes…* para el informe HTML.

---

## Programarlo: la API de Python

Todo lo que hace la ventana es también una operación con nombre de
`ogr_data.api`, sin ventana y sin importar Qt, con las mismas funciones de
cálculo que la interfaz:

```python
from ogr_data.api import Workspace, call

ws = Workspace()
call(ws, "project_new", title="Demo")
call(ws, "material_set", criterion="generalized_hoek_brown",
     parameters={"sigci": 30000, "gsi": 50, "mi": 10, "d": 0})
r = call(ws, "material_compute")
r["computed"]          # kPa: mb, s, a, sigt, sigc, sigcm, c, phi, Erm...

call(ws, "gsi_quantified", rqd=60, jcond89=20)          # Hoek, Carter y Diederichs 2013
call(ws, "classify_uscs", fines_pct=62, sand_pct=25, ll=38, pi=17)
call(ws, "render_envelope", save_path="envelope.png")
call(ws, "report_generate", path="report.html")
call(ws, "project_save", path="demo.ogrdata")
```

Un argumento equivocado devuelve un error claro con una pista
(`Unknown parameter of mohr_coulomb 'cohesion'. Hint: Did you mean
'peak_cohesion' or 'residual_cohesion'?`), y cada operación que edita es un paso de deshacer.
Los nombres de la API están en inglés, como el código.

| Grupo | Operaciones |
|---|---|
| info | `catalog`: criterios y sus parámetros, ajustes, tipos de ensayo, tablas, cartas GSI, secciones del informe… |
| proyecto | `project_new`, `project_open`, `project_save`, `project_close`, `project_list`, `project_summary`, `project_set`, `project_history` |
| material | `material_add`, `material_get`, `material_set`, `material_delete`, `material_duplicate`, `material_compute`, `material_equivalent_gsi`, `material_equivalent_mc`, `material_copy`, `material_paste`, `material_import_roc` |
| datos | `failure_state_set`, `failure_state_delete`, `stress_path_set`, `stress_path_delete`, `fit_data`, `calibrate` |
| simulación | `test_simulation_set`, `test_simulation_delete`, `test_simulation_run` |
| estimación | `gsi_quantified`, `gsi_chart`, `table_get`, `classify_uscs`, `barton_estimate` |
| base de datos | `database_search`, `database_get`, `database_use` |
| salida | `render_envelope`, `report_generate` |

`call(ws, "catalog", kind="criteria")` da todos los criterios con sus
parámetros, unidades y valores por defecto.

---

## Manejado por un agente de IA (MCP)

Un **servidor MCP** publica una herramienta por cada operación de la API,
de modo que un agente de IA —Claude, un modelo local en LM Studio u
Ollama, o cualquier cliente MCP— puede crear materiales, estimar
parámetros, ajustar datos, ver las envolventes y escribir el informe:

```powershell
python -m pip install -e ".[mcp]"
ogr-data-mcp --workdir C:\ruta\a\proyectos     # stdio
```

Ejemplo de configuración del cliente (Claude Desktop, Claude Code y la
mayoría de clientes MCP usan esta forma):

```json
{
  "mcpServers": {
    "ogr-data": {
      "command": "C:\\ruta\\a\\OGR-Data\\.venv\\Scripts\\ogr-data-mcp.exe",
      "args": ["--workdir", "C:\\ruta\\a\\proyectos"]
    }
  }
}
```

Opciones: `--workdir` (carpeta de las rutas relativas), `--database` (tu
base de datos de materiales), `--log-file`. El servidor envía al modelo
una guía corta con las reglas que cambian un número (unidades, valores por
defecto de un criterio nuevo, modos de aplicación…) y la guía completa
como el recurso `ogr-data://guide`. No se escribe nada en la salida
estándar: por stdio, ese canal es el protocolo.

---

## Unidades y convenios

| Magnitud | Interfaz | Ficheros, portapapeles, API |
|---|---|---|
| Tensión, resistencia, módulo | kPa o MPa (*Vista › Unidad de tensión*) | kPa |
| Peso específico | kN/m³ | kN/m³ |
| Longitud, profundidad | m | m |
| Ángulos | grados | grados |
| Deformaciones | fracción | fracción |

Compresión positiva. Las entradas de Hoek-Brown siguen a Hoek,
Carranza-Torres y Corkum (2002): σci de la roca intacta, GSI 0–100, mi de
la roca intacta, D 0–1.

---

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| [`ogr_data/core/`](ogr_data/core) | Cálculo puro, sin Qt: criterios, Hoek-Brown, ajuste, calibración, estados de rotura y trayectorias, simulación de ensayos, USCS, GSI, base de datos, informe HTML, historial de deshacer, formato de proyecto |
| [`ogr_data/data/`](ogr_data/data) | Tablas bibliográficas versionadas (JSON/CSV), con la fuente en cada fila |
| [`ogr_data/api/`](ogr_data/api) | Operaciones con nombre sin ventana |
| [`ogr_data/mcp_server/`](ogr_data/mcp_server) | Servidor MCP: una herramienta por operación |
| [`ogr_data/gui/`](ogr_data/gui) | Ventana PySide6, diálogos, temas, iconos y traducciones (`i18n/`) |
| [`tests/`](tests) | Archivos de test y el ejecutor en paralelo |
| [`spec/`](spec) | Constitución (misión, principios, hoja de ruta, guía de UX) y una carpeta por especificación |
| [`docs/images/`](docs/images) | Capturas e iconos de este README |

Las capas van en un solo sentido: `core → api → {gui, mcp_server}`.

---

## Cómo se desarrolla

OGR Data se construye con **desarrollo guiado por especificaciones**
(metodología [hello-sdd](https://github.com/mouredev/hello-sdd)): cada
funcionalidad es una especificación numerada con requisitos funcionales en
formato EARS, un plan con las alternativas descartadas y tareas de media
hora como mucho, cada una cerrada con la suite entera en verde y un
informe de validación que lleva cada requisito a su test. Treinta y seis
especificaciones hasta hoy, de la primera calculadora de Hoek-Brown a este
icono del programa, todas en [`spec/`](spec).

Las reglas de trabajo —para personas y agentes de IA por igual— están en
[AGENTS.md](AGENTS.md). En corto:

1. El trabajo numérico se valida contra una referencia **externa**.
2. Todo texto visible pasa por la traducción, en inglés y en español.
3. Toda acción se alcanza desde un menú.
4. Todo archivo lleva su identificador de licencia SPDX.
5. Los tests no dejan estado.
6. Las anomalías se cuentan antes de corregirlas.
7. Ningún ajuste puede no hacer nada: cada uno tiene un test que demuestra
   que mueve un número.
8. La interfaz cumple la [guía de UX](spec/constitution/ux-guidelines.md).
9. Los manuales comerciales se pueden leer para entender una función,
   nunca copiar: las fórmulas se citan por su fuente científica original.

---

## Hoja de ruta

Hecho: los diez criterios, Hoek-Brown con todas sus vías de entrada,
estimación con cartas y tablas, ajuste y calibración, estados de rotura y
trayectorias, simulación de ensayos (13a–13c), base de datos de
materiales, informes, editor de gráficas y exportación, unidades,
proyectos con varios materiales, deshacer/rehacer, interfaz en inglés y
español, la revisión de UX completa, las cartas GSI vectorizadas, la suite
de tests en paralelo, el icono del programa, los ejecutables para Windows,
macOS y Linux (v0.1.0), el ablandamiento del casquete de NorSand, la
calibración por mb, s y a con intervalo de predicción y las gráficas de
rutas de tensión con cualquier variable en cada eje (v0.1.1), y los
instaladores de Windows, `.exe` y `.msi`, con los proyectos `.ogrdata`
abriéndose con doble clic (v0.1.2), con el icono de OGR Data en sus
asistentes (v0.1.3).

Ideas siguientes: exportación PDF nativa, unidades imperiales y los
pendientes de las especificaciones abiertas en
[`spec/features/`](spec/features) (perfiles de JRC, más fuentes para la
base de datos, diálogos de selección avanzados).

---

## La suite OpenGeoRock

| Programa | Qué hace | Estado |
|---|---|---|
| [**OGR Slip2D**](https://github.com/samuelsl27/OGR-Slip2D) | Estabilidad de taludes 2D: equilibrio límite, flujo de agua por elementos finitos, análisis probabilístico | desarrollo activo |
| **OGR Data** (este repositorio) | Propiedades de materiales de roca y suelo | desarrollo activo |
| [**OGR FEM2D**](https://github.com/samuelsl27/OGR-FEM2D) | Elementos finitos geotécnicos 2D: tensión-deformación, fases, reducción de resistencia | en preparación |
| [**OGR Core**](https://github.com/samuelsl27/OGR-Core) | Núcleo compartido: geometría, materiales, modelo de proyecto, malla y flujo | biblioteca compartida |
| [**OGR GUI**](https://github.com/samuelsl27/OGR-GUI) | Piezas de interfaz que comparten los programas | biblioteca compartida |

OGR Data es **independiente** a propósito: no depende de OGR Core y se
comunica con los demás programas por el contrato abierto del portapapeles.

Web: **[opengeorock.org](https://opengeorock.org)**.

---

## Referencias principales

- Hoek, E., Carranza-Torres, C. y Corkum, B. (2002). *Hoek-Brown failure
  criterion — 2002 edition*. Proc. NARMS-TAC, Toronto, 267–273.
- Hoek, E. y Diederichs, M.S. (2006). Empirical estimation of rock mass
  modulus. *Int. J. Rock Mech. Min. Sci.* 43, 203–215.
- Hoek, E. y Marinos, P. (2000). GSI: a geologically friendly tool for rock
  mass strength estimation. *Proc. GeoEng2000*, Melbourne, 1422–1440.
- Marinos, P. y Hoek, E. (2001). Estimating the geotechnical properties of
  heterogeneous rock masses such as flysch. *Bull. Eng. Geol. Env.* 60, 85–92.
- Marinos, V. (2014). Tunnel behaviour and support associated with the
  weak rock masses of flysch. *J. Rock Mech. Geotech. Eng.* 6(3), 227–239.
- Hoek, E., Carter, T.G. y Diederichs, M.S. (2013). Quantification of the
  Geological Strength Index chart. *47th US Rock Mechanics / Geomechanics
  Symposium*, ARMA 13-672.
- Barton, N. y Bandis, S. (1990). Review of predictive capabilities of
  JRC-JCS model in engineering practice. *Rock Joints*, Balkema, 603–610.
- Jackson, R., Gorski, B. y Gyenge, M. (1995). *Geotechnical Properties of
  Rock*. CANMET, Natural Resources Canada.
- Folta, B., Sharpe, J., Hu, C. y Labuz, J. (2018). *Development of a Rock
  Strength Database*. Minnesota DOT, MN/RC 2018-19.
- Jefferies, M. y Been, K. (2016). *Soil Liquefaction: A Critical State
  Approach*, 2.ª ed. CRC Press (NorSand).
- USDA NRCS, *National Engineering Handbook*, parte 631, cap. 3
  (propiedades USCS); UFC 3-220-01N (resistencia típica de suelos
  compactados).

La fuente de cada fila de tabla y de cada fórmula está en el código y en
`ogr_data/data/`.

---

## Licencia

**AGPL-3.0-or-later**; ver [LICENSE](LICENSE). Puedes usar, estudiar,
modificar y compartir OGR Data; si distribuyes una versión modificada, o la
ofreces a otros a través de una red, debes publicar su código con la misma
licencia.

---

## Equipo

**Samuel Sáez López**: autor, titular del copyright y mantenedor.
Ingeniero de Minas y doctorando en la **Universidad Politécnica de
Cartagena (UPCT)**, en el programa *Tecnología y Modelización en
Ingeniería Civil, Minera y Ambiental*.

**Prof. Emilio Trigueros Tornero**: director académico de la
investigación doctoral en la UPCT y colaborador en la dirección
científica del proyecto.

Colaboradores: **Universidad Politécnica de Cartagena** (marco académico)
e **IMGA S.L.P.** — Ingeniería Minera, Geológica y Ambiental
(colaborador profesional).

---

## Cómo citarlo

Si OGR Data contribuye a un trabajo publicado (el botón *Cite this
repository* de GitHub da los mismos datos, desde
[CITATION.cff](CITATION.cff)):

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

<img src="docs/images/ogr-symbol.png" alt="Símbolo de OpenGeoRock" width="48">

**[opengeorock.org](https://opengeorock.org)**

© 2026 Samuel Sáez López — Universidad Politécnica de Cartagena ·
AGPL-3.0-or-later

</div>
