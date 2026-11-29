# Tareas 032 — Resultados agrupados por tipo y material Mohr-Coulomb equivalente

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_032.py`. Cada tarea añade el español de los
textos que introduce (lo exige `test_i18n`).

- [x] **T1** Cambio de spec (fase 7, con el diff aprobado antes de
  escribirlo): el caso límite del dato fuera de rango pasa a decir lo que
  manda la spec 030 RF-5 (mensaje, sin grupos, acción desactivada), y la
  numeración de ecuaciones del contexto queda como en el artículo (3–5,
  6 y 7) — RF-8, RF-12
  - Hecho cuando: la propietaria aprueba el diff, `spec.md` lo recoge y
    `test_spec_027` está en verde.
- [x] **T2** Glosario: los cuatro títulos de grupo y «equivalent
  Mohr-Coulomb material» / «material Mohr-Coulomb equivalente» en el
  glosario de la spec 024, como añadido posterior — RNF de idioma (U14)
  - Hecho cuando: el glosario tiene las cinco entradas y `test_spec_027`
    está en verde.
- [x] **T3** Núcleo, un solo ajuste: `mc_fit` (c, φ, tipo y rango; pico y
  residual), el motivo de que no haya ajuste, `hb_terms` con el juego
  residual; `overlay_mc` y `computed` pasan a usarlo — RF-5, RF-6, RF-12,
  RF-14, RF-18
  - Hecho cuando: `test_mc_fit_matches_ormas` (c 1,4941 MPa, φ 30,52°,
    ±0,5 %; rango de σt a σ3max), `test_residual_fit_matches_ormas` (GSI
    de pico 60, residual 50 → los mismos c y φ),
    `test_best_fit_criteria_use_one_fit` (Power Curve y Barton-Bandis
    iguales a `best_fit_mc`, rango = extremos de la curva) y
    `test_no_fit_says_why` (Mohr-Coulomb; GSI = 0) en verde;
    `test_hoek_brown.py`, `test_samplers.py` y `test_application.py`, sin
    tocar, en verde.
- [x] **T4** Núcleo, grupos y filas: `core/result_groups.py` con los
  grupos de cada criterio y modo, sus filas (clave, símbolo, nombre,
  valor, clave de ayuda) y su línea de origen; la regla de qué métodos de
  Erm usan Ei — RF-1 a RF-8
  - Hecho cuando: `test_groups_by_criterion` (títulos, orden y filas de
    la tabla del plan para Hoek-Brown generalizado por GSI y por mb, s,
    a, Hoek-Brown, Power Curve, Barton-Bandis; ninguno para
    Mohr-Coulomb), `test_ei_only_when_the_method_uses_it`,
    `test_origin_lines` (calculados, escritos, a = 0,5, equivalente,
    mínimos cuadrados) y `test_erm_not_computed_has_its_reason` en verde,
    sin Qt.
- [x] **T5** Núcleo, el texto de los grupos: cada fila escrita una vez
  en la unidad de pantalla con `core.numbers`, con rótulo de símbolo o de
  nombre — RF-10, RNF de validación
  - Hecho cuando: `test_groups_match_ormas` (los nueve valores de la
    spec, ±0,5 %; s redondeado a 4 decimales) y `test_group_text_by_unit`
    (kPa y MPa; rango «… to …»; símbolos sin claves internas) en verde.
- [x] **T6** Informe: los grupos con título en «Defined Material Models»
  y en las vistas (`ReportView` con grupos; la API las rellena);
  `computed_rows` sobre los grupos; Erm sin calcular con el mismo texto
  que el panel — RF-10
  - Hecho cuando: `test_report_groups` (los cuatro títulos en orden, en
    inglés y en español, con los valores de ORMAS; Power Curve con un
    solo grupo; Mohr-Coulomb sin ninguno) y `test_report_view_groups` en
    verde; `test_report.py` en verde. Si algún test de `test_spec_028.py`
    falla por el texto de Erm, se informa con su salida antes de tocarlo.
- [x] **T7** Panel: `ResultsPanel` pinta grupos (título, línea de origen,
  filas reutilizadas, sitio para el botón del ajuste) dentro de un área
  de desplazamiento vertical; conserva la lista plana `rows()`, el texto
  y el mensaje — RF-1, RF-9
  - Hecho cuando: `test_panel_shows_groups` (el panel solo: títulos y
    origen visibles, filas por grupo, `rows()` plano con los símbolos,
    `set_message` sin grupos, pasar de 4 grupos a 1 no deja restos) en
    verde.
- [x] **T8** Ventana: los grupos del núcleo en el panel para todos los
  criterios; el mensaje actual donde no hay resultados o hay un dato
  fuera de rango; se actualizan los tres tests que leen la forma antigua
  del panel (lista del plan) — RF-1 a RF-9, RF-10
  - Hecho cuando: `test_window_groups_by_criterion`,
    `test_window_matches_report` (mismos títulos, orden y valores),
    `test_window_messages_stay` (Mohr-Coulomb; GSI = 0) y
    `test_window_groups_update_fast` (cambiar σci, < 400 ms) en verde, y
    los tres tests actualizados en verde.
- [x] **T9** Tooltips de las filas: entradas que faltan en
  `parameter_help.json` (c y φ de mínimos cuadrados, a = 0,5 de
  Hoek-Brown, rango del ajuste), escritas desde su fuente o marcadas como
  deducción; la línea de la ecuación en el tooltip — RF-1 (U11)
  - Hecho cuando: `test_every_row_has_a_tooltip` (todas las filas de
    todos los criterios, en inglés y en español, con definición, fuente
    y, en las de resultados, su ecuación) y `test_ux_025f.py` en verde.
- [x] **T10** Núcleo, material equivalente:
  `material_factory.equivalent_mc` e insertar detrás del original con
  nombre único y color — RF-13, RF-14, RF-15, RF-18
  - Hecho cuando: `test_equivalent_material` (cohesión = c × 1000 con
    `==`, φ igual, tracción de pico y residual 0, rigidez igual, Custom y
    el mismo σ3max, 1494,1 kPa y 30,52° ±0,5 %),
    `test_equivalent_residual_rule` (residual igual al pico; residual
    distinto con el caso de ORMAS; Power Curve y Barton-Bandis con
    residual igual al pico) y `test_equivalent_twice_and_original_kept`
    (dos nombres, detrás del original, el original idéntico; sin ajuste,
    error con el motivo) en verde.
- [x] **T11** API y MCP: operación `material_equivalent_mc`, su
  herramienta y su párrafo en la guía — RF-15, RF-17
  - Hecho cuando: `test_api_equivalent_mc` (mismo material que el núcleo;
    `name` opcional; un paso en `project_history` que se deshace;
    `Conflict` con el motivo para Mohr-Coulomb) en verde y
    `test_mcp_server.py` en verde.
- [x] **T12** API: `groups` en `material_compute`, con los títulos del
  núcleo y los valores en kPa y grados; `computed` no cambia (duda 3 del
  plan: se quita si la propietaria no lo quiere) — U14
  - Hecho cuando: `test_api_compute_groups` (mismos títulos y números que
    el núcleo; `computed` igual que antes) y `test_api.py` en verde.
- [x] **T13** Ventana, la acción: una `QAction` en «Materials» y el botón
  del grupo con el mismo estado; desactivada con su motivo; crear,
  seleccionar, un paso de deshacer y aviso en la barra de estado; su
  frase de la barra de estado — RF-11, RF-12, RF-13, RF-15, RF-16, RF-18
  - Hecho cuando: `test_window_action_and_button` (misma acción en menú y
    botón; desactivada con motivo en Mohr-Coulomb y con GSI = 0),
    `test_window_creates_equivalent` (detrás del original y
    seleccionado; c y φ iguales al texto del panel; aviso con nombre, c,
    φ, rango y tracción 0; dos veces, dos nombres) y
    `test_window_equivalent_is_one_undo_step` (Ctrl+Z lo quita y vuelve
    al original sin cambios; rehacer lo devuelve) en verde.
- [x] **T14** Español y espacio: la ventana en español y la medida de U1
  — RNF de idioma, U1, U14
  - Hecho cuando: `test_window_in_spanish` (los cuatro títulos, las
    líneas de origen, el botón, el motivo y el aviso en español) y
    `test_groups_fit_without_scrolling` (1366×768, inglés y español: los
    cuatro grupos y los dos botones dentro del área visible, sin barra,
    y el texto del botón entero) en verde. Si la medida falla, se para y
    se informa con los números.
- [x] **T15** Validación final — todos los RF
  - Hecho cuando:
    - tabla RF → test → resultado, con el caso de ORMAS en el panel y en
      el informe;
    - `test_same_c_phi_everywhere` (panel, informe, portapapeles y
      material equivalente, RF-18) en verde;
    - lista UX de la spec marcada;
    - capturas EN/ES en claro y oscuro a 1366×768 (Hoek-Brown
      generalizado con los cuatro grupos; Power Curve; el equivalente
      junto al original con las dos envolventes);
    - suite entera con `Failed: 0`;
    - roadmap marcado y carpeta movida a `spec/completed/`.

Cobertura: los 18 RF aparecen en alguna tarea.

- RF-1: T4, T7, T8, T9
- RF-2, RF-3, RF-4, RF-7: T4, T8
- RF-5, RF-6: T3, T4, T8
- RF-8: T1, T4, T8
- RF-9: T7, T8
- RF-10: T5, T6, T8
- RF-11: T13
- RF-12: T1, T3, T13
- RF-13: T10, T13
- RF-14: T3, T10
- RF-15: T10, T11, T13
- RF-16: T13
- RF-17: T11
- RF-18: T3, T10, T13, T15

Pendiente de respuesta (duda 2 del plan): si se aprueba desactivar la
acción cuando el ajuste da cohesión negativa, entra en T1 (línea nueva en
los casos límite), T3 (motivo) y T13 (test).

## Validación (2026-11-29)

Suite entera: **363 tests, 0 fallos** (30 de ellos en
`tests/test_spec_032.py`). La suite tarda unos 10 minutos y medio en el
PC de desarrollo; ya los tardaba antes de esta spec (medido en T1, con
333 tests).

| RF | Test | Referencia | Resultado |
|---|---|---|---|
| RF-1 | `test_groups_by_criterion`, `test_panel_shows_groups`, `test_window_groups_by_criterion` | — | ok |
| RF-2 | `test_groups_by_criterion`, `test_ei_only_when_the_method_uses_it`, `test_window_groups_by_criterion` | — | ok |
| RF-3 | `test_groups_by_criterion`, `test_window_groups_by_criterion` | — | ok |
| RF-4 | `test_origin_lines`, `test_window_groups_by_criterion` | — | ok |
| RF-5 | `test_mc_fit_matches_ormas`, `test_origin_lines`, `test_group_text_by_unit`, `test_window_groups_by_criterion` | ORMAS V2.0: c 1,4941 MPa, φ 30,52°, σt −0,0692 MPa (±0,5 %) | ok |
| RF-6 | `test_best_fit_criteria_use_one_fit`, `test_origin_lines`, `test_window_groups_by_criterion` | sin referencia externa (se dice en el test): igualdad con `samplers.best_fit_mc` | ok |
| RF-7 | `test_groups_by_criterion`, `test_erm_not_computed_has_its_reason`, `test_origin_lines`, `test_window_groups_by_criterion` | — | ok |
| RF-8 | `test_groups_by_criterion`, `test_window_messages_stay` | — | ok |
| RF-9 | `test_window_groups_update_fast` (cambiar σci, < 400 ms), `test_groups_are_laid_out_at_once_and_never_cut` | — | ok |
| RF-10 | `test_group_text_by_unit`, `test_report_groups`, `test_report_view_groups`, `test_window_matches_report` (EN y ES) | ORMAS V2.0, los nueve valores en el informe | ok |
| RF-11 | `test_window_action_and_button` | — | ok |
| RF-12 | `test_no_fit_says_why`, `test_window_action_and_button`, `test_window_in_spanish` | — | ok |
| RF-13 | `test_equivalent_material`, `test_equivalent_twice_and_original_kept`, `test_window_creates_equivalent` | ORMAS V2.0: 1494,1 kPa y 30,52° (±0,5 %) | ok |
| RF-14 | `test_residual_fit_matches_ormas`, `test_equivalent_residual_rule` | ORMAS V2.0 como juego residual (pico GSI 60, residual GSI 50) | ok |
| RF-15 | `test_equivalent_twice_and_original_kept`, `test_api_equivalent_mc`, `test_window_equivalent_is_one_undo_step` | — | ok |
| RF-16 | `test_window_creates_equivalent`, `test_window_in_spanish` | — | ok |
| RF-17 | `test_api_equivalent_mc`, `test_mcp_server.py` (herramienta ↔ operación) | — | ok |
| RF-18 | `test_mc_fit_matches_ormas`, `test_same_c_phi_everywhere`, `test_window_creates_equivalent` | — | ok |

Requisitos no funcionales:

- Validación numérica: `test_groups_match_ormas` (mb 1,6768; s 0,0039 a
  sus cuatro decimales; a 0,5057; σt −0,0692; σc 1,8068; σcm 5,2300;
  c 1,4941; φ 30,52°; Erm 3686,23 MPa), en el panel
  (`test_window_groups_by_criterion`) y en el informe
  (`test_report_groups`). Los tests de validación anteriores, sin tocar.
- Idioma: `test_window_in_spanish`, `test_i18n.py`; los cinco términos en
  el glosario de la spec 024 (T2).
- Sin cambios en `.ogrdata` ni en el portapapeles.
- Regla 7: no se añade ningún ajuste.

Capturas a 1366×768, revisadas: Hoek-Brown generalizado en General (EN
claro, ES oscuro), definido por mb, s, a (EN claro), Hoek-Brown (ES
oscuro), Power Curve (EN oscuro) y el equivalente junto a su original
con las dos envolventes y el aviso (ES claro). La demostración manual de
la spec (crear, ver las dos envolventes, deshacer) la cubren esas
capturas y `test_window_equivalent_is_one_undo_step`; no la ha hecho una
persona con el ratón.

Hallazgos de la validación, corregidos con su test
(`test_groups_are_laid_out_at_once_and_never_cut`):

- **Filas aplastadas un instante.** Al cambiar de grupos, el cambio subía
  un nivel de la disposición por cada vuelta del bucle de eventos y un
  grupo se pintaba durante unos fotogramas con sus filas encogidas en el
  alto anterior (se vio en una captura). El panel sirve ahora sus
  peticiones de disposición al terminar cada cambio.
- **Contenido cortado con fuentes anchas** (T14). El área de
  desplazamiento no avisaba del ancho que pide su contenido. El panel pide
  ahora ese ancho, con 220 px de mínimo, y lo conserva de un material a
  otro.

Tests existentes que cambiaron, ninguno de validación (anunciados en el
plan):

- `test_ux_025b.py::test_results_panel_is_in_view_on_the_right`: la lista
  de rótulos es la de los cuatro grupos.
- `test_ux_025b.py::test_other_criteria_show_derived_results_or_why_not`:
  el panel se compara con los grupos del núcleo (símbolos bajo un título).
- `test_spec_028.py::test_window_erm_by_hand`: el motivo de «sin
  calcular» está en la línea de origen del grupo del macizo.
- `test_i18n.py`: los textos de `core.result_groups` y los motivos de
  `material_results.NO_FIT_REASONS` entran en las etiquetas del registro.

Queda fuera, pendiente de decisión de la propietaria (duda 2 del plan,
sin respuesta): qué hacer cuando el ajuste por mínimos cuadrados da una
cohesión negativa (un Power Curve con b > 1). Hoy el material equivalente
se crea con esa cohesión. Si se quiere otra cosa, es un cambio de spec.
