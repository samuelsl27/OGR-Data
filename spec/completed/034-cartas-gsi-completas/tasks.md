# Tareas 034 — Cartas GSI completas: textos, cabeceras y croquis dibujados

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_034.py`. `tests/test_gsi_charts.py` (validación
de la spec 022) se ejecuta en cada tarea y no se toca. Cada tarea añade el
español de los textos de interfaz que introduce (lo exige `test_i18n`).
Todo archivo nuevo lleva la cabecera SPDX.

**Datos y núcleo (sin Qt)**

- [x] **T1** Cambio de spec (fase 7): los cinco puntos del plan en
  `spec.md` (RF-2, RF-4, RF-11, RF-12, fidelidad y «Cambios tras la
  aprobación»); roadmap con la 034 en curso — RF-2, RF-4, RF-11, RF-12
  - Hecho cuando: la propietaria aprueba el diff y `test_spec_027` está en
    verde.
- [x] **T2** Datos: en los tres `gsi_digitized_*.json`, `texts.footnotes`
  pasa a `texts.legend` (símbolo `arrow` / `na` + texto, sin las marcas
  «(flecha)» ni «(leyenda de la flecha)») y se añade `i18n.<idioma>.source`
  (en español, con «Traducción al español propia, no oficial»);
  `notes_html` lee `legend` — RF-4, RF-5
  - Hecho cuando: `test_legend_without_transcription_marks` (ninguna
    marca; el texto de cada entrada es el de la nota anterior sin la marca,
    letra por letra), `test_source_per_language` (mismas claves en los dos
    idiomas; el aviso solo en español) y `test_gsi_charts` en verde.
- [x] **T3** Disposición de la carta general: sección `sheet` medida sobre
  el PDF de Marinos y Hoek (2000), p. 4 (proporción de la rejilla, extensión
  de la hoja, cajas de título, instrucciones, rótulos de eje, flechas,
  cinco columnas, seis filas con su croquis y fuente); `core/gsi_chart_sheet.py`
  con la lectura de cajas y las comprobaciones geométricas — RF-1, RF-2, RF-3
  - Hecho cuando: `test_sheet_boxes` (general: todas dentro de la hoja,
    ninguna pisa la rejilla ni a otra; una caja de croquis por fila: 6) en
    verde.
- [x] **T4** Disposición de flysch: sección `sheet` medida sobre
  `flysch_ch11_p14_rotada.png` (filas A · B–E · nota + F · G → H, flechas
  C→F, D→F, E→F, G→H, leyenda) — RF-1, RF-2, RF-4
  - Hecho cuando: `test_sheet_boxes` cubre flysch (8 croquis, la nota, la
    leyenda, sin flecha de calidad de superficie) y está en verde.
- [x] **T5** Disposición de la heterogénea: sección `sheet` medida sobre
  `heterogeneous_gr3_rotada.png` (cinco filas, 11 tipos, siete flechas,
  nota lateral con su flecha, leyenda N/A y flecha) — RF-1, RF-2, RF-4
  - Hecho cuando: `test_sheet_boxes` cubre la heterogénea (11 croquis) y
    está en verde.
- [x] **T6** Núcleo, textos: `gsi_chart_sheet` da, por carta e idioma,
  cada texto con su caja, papel, giro y tramos con énfasis (subrayado en
  la general, negrita en la heterogénea); tipos partidos por « | » con su
  prefijo en negrita; columnas como en su original — RF-1 a RF-6, RNF de
  fidelidad
  - Hecho cuando: `test_sheet_texts_come_from_the_data` (las tres cartas,
    EN y ES: todo texto de la carta aparece una vez y ninguno sale de
    fuera de los datos) y `test_sheet_emphasis` en verde.
- [x] **T7** Núcleo, recetas de croquis: `core/gsi_sketches.py` con las 25
  recetas de la tabla del plan (familias de juntas, persistencia, forma,
  trabazón, proporción de arenisca, espesor, plegado, fragmentos) — RF-7
  - Hecho cuando: `test_sketch_recipes` (25, una por estructura o tipo) y
    `test_recipes_follow_descriptions` (familias: blocky 3, very blocky ≥ 4,
    intact ≤ 2 trazas; arenisca B > C ≈ 0,5 > D > E > G, I > III, IV ≈ 0,5;
    plegado ninguno / suave / intenso / caótico según el plan; fragmentos
    sueltos en disintegrated, H, IX, XI) en verde.
- [x] **T8** Núcleo, generador de macizos fracturados: primitivas para
  las recetas de familias de juntas, bloques, fragmentos y láminas (los
  seis de la carta general e IX), deterministas y dentro del cuadrado
  unidad — RF-7
  - Hecho cuando: `test_sketch_primitives` (las siete: dentro de [0, 1]²,
    iguales al generar dos veces, número de orientaciones de traza según la
    receta) en verde.
- [x] **T9** Núcleo, generador de macizos estratificados: bancos de
  arenisca y limolita/lutita con su proporción y espesor, ondulación,
  pliegues, caos, lentes de arcilla y trozos de arenisca (los 18 restantes)
  — RF-7
  - Hecho cuando: `test_sketch_primitives` cubre los 25 y
    `test_layered_sandstone_fraction` (la fracción de arenisca dibujada
    está a ±0,1 de la receta) en verde.
- [x] **T10** Lámina de los 25 croquis para la propietaria: un script en
  el scratchpad que los dibuja junto a su descripción (EN y ES, claro y
  oscuro); se entrega y se apuntan sus correcciones — RF-7, criterio de
  finalización
  - Hecho cuando: la lámina está entregada y sus correcciones apuntadas en
    esta tarea (la aprobación final de los croquis va en T20).
  - Entregada el 2026-11-29 (EN y ES, claro y oscuro). La propietaria
    cerró la spec el mismo día sin correcciones («finalizamos la spec
    034»); un cambio de croquis será una spec nueva.

**Ventana**

- [x] **T11** Vista nueva sobre `QGraphicsView`: rejilla con su proporción
  real, isolíneas con su valor, bandas de tipo, celdas N/A, contorno
  discontinuo, marcador y clic → `set_point` (misma API que
  `DigitizedGsiChart`); se quitan Matplotlib de esta vista y las flechas de
  la rejilla — RF-6, RF-9, cambio de RF-4
  - Hecho cuando: `test_click_reads_the_control_points` (clic simulado en
    cada punto de control → mismo GSI que `gsi_at`, ±0,1),
    `test_chart_has_no_images`, `test_no_arrows_on_the_grid` y
    `test_gsi_charts` en verde.
- [x] **T12** Textos en la escena: cada caja de `gsi_chart_sheet` con su
  texto partido por palabras al ancho medido, girado si toca y con su
  énfasis; tamaño por papel buscado por bisección con suelo del 70 % —
  RF-1 a RF-6, caso límite del castellano
  - Hecho cuando: `test_texts_fit_their_boxes` (tres cartas, EN y ES:
    ninguna se sale, ningún papel bajo el suelo) en verde.
  - Nota: con las fuentes sin pantalla de la suite casi nada cabe (son más
    anchas que las de cualquier usuario); se mide en un proceso propio con
    las fuentes de Windows, como RF-18 de la spec 033 (lo preveía el plan).
    Para que «intercalaciones» (B, en castellano) quepa en su caja, los
    cuatro croquis de la fila B–E de flysch se estrecharon de 112 a 90 px
    del original y sus textos se ensancharon lo mismo, dentro de su hueco.
- [x] **T13** Croquis, flechas entre tipos, nota lateral y leyenda en la
  escena, con el color de texto del tema — RF-4, RF-7, RF-8
  - Hecho cuando: `test_sketches_in_the_chart` (6, 8 y 11 croquis en su
    caja; flechas de flysch y de la heterogénea entre sus croquis) y
    `test_chart_ink_follows_theme` (trazo y texto del color del tema,
    contraste ≥ 4,5:1, claro y oscuro) en verde.
- [x] **T14** Resaltado al pasar el ratón: bandas de fila y columna y
  contorno del tipo, sin reconstruir la escena — RF-10
  - Hecho cuando: `test_hover_highlights_row_and_column` (general y
    flysch; nada fuera de la rejilla) en verde.
- [x] **T15** Zoom: ajuste al abrir y al cambiar de tamaño, Ctrl + rueda
  bajo el cursor, `ZoomIn` / `ZoomOut`, Ctrl+0 y botón «Fit» / «Ajustar»
  con su tooltip, límites de 1 a 6 veces el ajuste, barras al ampliar —
  RF-11, RF-12, U4, U13
  - Hecho cuando: `test_chart_opens_fitted`, `test_zoom_keys_wheel_and_fit`
    y `test_click_reads_when_zoomed` en verde.
  - Nota (validación): el clic ampliado quedó dentro de
    `test_click_reads_the_control_points` (ajustada y al zoom máximo), y
    `test_chart_opens_fitted` pasó a `test_chart_opens_readable` con T22.
- [x] **T16** Cambio de idioma: solo se rehacen los textos (tamaños por
  carta e idioma guardados); se conservan GSI, punto y zoom — RF-13, U17
  - Hecho cuando: `test_language_switch_keeps_pick_and_zoom` (todos los
    textos cambian; GSI, punto y escala iguales) y
    `test_open_and_switch_under_400_ms` en verde.
- [x] **T17** El diálogo abre dentro del área disponible de la pantalla —
  RF-11, U1
  - Hecho cuando: `test_gsi_dialog_fits_the_screen` (con un área de
    1366 × 728, el diálogo cabe y la carta abre entera) en verde.
- [x] **T18** Selector de 2000: nombres y descripciones de estructura y
  superficie desde los textos de la carta general, en el idioma de las
  cartas — U14
  - Hecho cuando: `test_selector_names_match_the_chart` (EN y ES, cada
    clave) y `test_tables` / `test_i18n` en verde.

**Cierre**

- [x] **T19** Capturas para la propietaria: las tres cartas en EN y ES,
  claro y oscuro, a 1366 × 768 ajustadas y ampliadas, junto a la original;
  `/ux-review` de la página — RF-1 a RF-8, lista UX
  - Hecho cuando: capturas entregadas y hallazgos P0–P1 corregidos o
    reportados.

**Correcciones de la revisión de UX de T19** (pedidas por la propietaria
el 2026-11-29: «corrige P2 y P3»; cambio de spec en «Cambios tras la
aprobación»)

- [x] **T21** Cambio de spec (fase 7): RF-11, U14, regla 3, fidelidad de
  los rótulos y valores de isolínea en `spec.md` — RF-11
  - Hecho cuando: el diff está en `spec.md` y se enseña a la propietaria.
- [x] **T22** La carta abre legible: al ancho de la vista, como mucho al
  tamaño de la letra de la interfaz, nunca menor que entera, desde arriba;
  se recalcula al cambiar de tamaño hasta que el usuario elige zoom — RF-11, U1
  - Hecho cuando: `test_chart_opens_readable`,
    `test_zoom_keys_wheel_and_fit` y `test_gsi_dialog_fits_the_screen` en
    verde.
- [x] **T23** Los controles de la página en el idioma de la interfaz
  (`tr()` y su español) — U14
  - Hecho cuando: `test_page_controls_follow_the_interface` y `test_i18n`
    en verde.
- [x] **T24** Menú «Vista» del diálogo GSI: Ampliar, Reducir, Ajustar y
  Notas de la carta…, activos solo en las cartas dibujadas — regla 3, U3, U4
  - Hecho cuando: `test_view_menu_of_the_gsi_dialog` en verde.
- [x] **T25** Fidelidad: título de la columna de tipos a la izquierda
  (flysch y heterogénea) y rótulos de eje en negrita (heterogénea); valores
  de isolínea sin pisar tipos, N/A ni otros valores — RF-2, RF-4, RF-9
  - Hecho cuando: `test_sheet_emphasis`,
    `test_isoline_values_clear_of_the_letters`, `test_texts_fit_their_boxes`
    y `test_gsi_charts` en verde.
  - Nota: en las capturas nuevas se vio que, con la carta entera, la
    primera letra de cada línea salía cortada («ʌ partir»): el texto se
    pintaba solo dentro de su rectángulo y no tenía margen. Se ensancha
    el rectángulo de pintado sin mover el texto (`test_texts_fit_their_boxes`
    lo comprueba).
- [x] **T26** La carta abre colocada en su rejilla (opción A de la
  propietaria, 2026-11-29): entera a la vista si cabe, con lo que quepa
  encima; si no, desde su borde de arriba — RF-11
  - Hecho cuando: `test_chart_opens_readable` (las tres cartas, EN y ES) y
    `test_gsi_dialog_fits_the_screen` en verde.

- [x] **T20** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la propietaria ha
    aprobado las capturas y los 25 croquis, la lista UX de la spec está
    marcada y la suite entera pasa.

## Validación (2026-11-29)

Suite entera con los cambios de T21–T26: **430 tests, 0 fallos** (40 de
ellos en `tests/test_spec_034.py`). Salió con el código 127 de AGENTS.md
(aborto al cerrar el intérprete, con `Failed: 0`). Tardó unos 50 minutos
(ver la nota de tiempos al final).

| RF | Test | Resultado |
|---|---|---|
| RF-1 | `test_sheet_boxes`, `test_sheet_texts_come_from_the_data`, `test_sheet_emphasis`, `test_texts_fit_their_boxes` | ok (1) |
| RF-2 | los de RF-1; negrita de los ejes de la heterogénea en `test_sheet_emphasis` | ok |
| RF-3 | `test_sheet_boxes`, `test_sketches_in_the_chart`, `test_sheet_texts_come_from_the_data` | ok |
| RF-4 | `test_sheet_boxes_with_types`, `test_no_arrows_on_the_grid`, `test_sketches_in_the_chart`, `test_legend_without_transcription_marks`, `test_notes_read_the_legend` | ok |
| RF-5 | `test_source_per_language`, `test_sheet_texts_come_from_the_data` | ok |
| RF-6 | `test_chart_has_no_images`, `test_language_switch_keeps_pick_and_zoom`, `test_page_controls_follow_the_interface` | ok |
| RF-7 | `test_sketch_recipes`, `test_recipes_follow_descriptions`, `test_sketch_primitives`, `test_layered_sandstone_fraction`, `test_sketches_in_the_chart`; lámina de T10 | ok |
| RF-8 | `test_chart_ink_follows_theme` | ok |
| RF-9 | `test_click_reads_the_control_points`, `test_gsi_charts` (validación de la spec 022, sin tocar), `test_isoline_values_clear_of_the_letters` | ok |
| RF-10 | `test_hover_highlights_row_and_column` | ok |
| RF-11 | `test_chart_opens_readable` (EN y ES), `test_gsi_dialog_fits_the_screen` | ok |
| RF-12 | `test_zoom_keys_wheel_and_fit`, `test_view_menu_of_the_gsi_dialog` | ok |
| RF-13 | `test_language_switch_keeps_pick_and_zoom`, `test_open_and_switch_under_400_ms` | ok |

(1) Que los textos quepan se mide en un proceso propio con las fuentes de
Windows (nota de T12): las de la suite sin pantalla son más anchas.

Capturas con el diálogo de 1000 × 728 (pantalla de 1366 × 768), las tres
cartas en EN y ES, claro y oscuro, abiertas y enteras, más la interfaz y
las cartas en idiomas distintos: revisadas por la propietaria (T19 y sus
correcciones T21–T26). Abiertas al ancho y en la rejilla, la letra de
filas y columnas llega a la de la interfaz (12 px); enteras quedaba en
5–7 px. En flysch y en la heterogénea la rejilla cabe entera y se ve el
pie de las cabeceras de columna; en la general, vertical, la rejilla
empieza arriba y su última fila se alcanza con la rueda.

Lista UX de la spec: U1–U17 y «Ningún patrón prohibido» marcados, con su
evidencia en `spec.md`.

Notas:

- Corregido por el camino (T25): la primera letra de cada línea salía
  cortada con la carta entera; se ensancha el rectángulo de pintado.
- T15 nombraba `test_chart_opens_fitted` y `test_click_reads_when_zoomed`:
  el primero pasó a `test_chart_opens_readable` (T22) y el segundo quedó
  dentro de `test_click_reads_the_control_points`.
- Tiempos: la suite tardaba 2–3 minutos con 274 tests (2026-11-24) y
  ahora unos 50 con 430; lo que más pesa son `test_spec_033` (≈ 22 min) y
  `test_spec_029` (≈ 9 min), no los de esta spec. Se trata aparte, con la
  propuesta de paralelizar la suite.

Cobertura: los 13 RF con test en verde. Nada pendiente.
