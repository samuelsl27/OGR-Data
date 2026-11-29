# Tareas 033 — Panel lateral compacto: secciones plegables, campos sin flechas y entradas reagrupadas

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_033.py`. Cada tarea añade el español de los
textos que introduce (lo exige `test_i18n`). Todo archivo nuevo lleva la
cabecera SPDX.

- [x] **T1** Cambio de spec (fase 7, con el diff aprobado antes de
  escribirlo): los cuatro huecos del plan (bloque «Tracción» de GHB en
  RF-14; bloques de los modelos de suelo y criterio de un solo bloque sin
  subtítulo en RF-16; resumen de GHB según «Define by» en RF-3; entrada
  «Residual» en el submenú de RF-5); una nota en la spec 029 de que su
  RF-2 vale ya solo para los diálogos; roadmap con la 033 en curso —
  RF-3, RF-5, RF-14, RF-16
  - Hecho cuando: la propietaria aprueba el diff, `spec.md` y el roadmap
    lo recogen y `test_spec_027` está en verde.
- [x] **T2** Glosario: «Plegar» / «Desplegar», «Secciones del panel» y
  los títulos de bloque (Clasificación, Constantes del criterio,
  Deformabilidad, Pico, Residual, Tracción, Otros, Estado crítico,
  Plasticidad, Estado inicial, Cono, Casquete) en el glosario de la spec
  024, como añadido posterior — RNF de idioma (U14)
  - Hecho cuando: el glosario tiene las entradas y `test_spec_027` está
    en verde.
- [x] **T3** Núcleo, bloques: `core/parameter_blocks.py` con los bloques
  de cada criterio (clave, título en inglés, campos) en el orden de la
  tabla del plan — RF-14, RF-16
  - Hecho cuando: `test_every_field_in_one_block` (los diez criterios:
    cada campo del registro en un bloque y solo en uno, ninguno inventado),
    `test_blocks_at_most_nine` y `test_blocks_by_criterion` (títulos,
    orden y campos de GHB, Mohr-Coulomb, Cam-Clay, NorSand y
    Softening-Hardening) en verde, sin Qt.
- [x] **T4** Núcleo, resúmenes y símbolos: campos de resumen de
  «Parámetros» y de «Residual» según los parámetros; símbolo corto de
  cada campo de resumen o con tabla — RF-3, RF-12, RF-17
  - Hecho cuando: `test_summary_fields` (GHB por GSI: σci, GSI, mi, D;
    por mb, s, a: σci, mb, s, a; Mohr-Coulomb: c, φ),
    `test_residual_summary` («Set Residual to Peak» marcado → igual al
    pico; desmarcado → sus valores; GHB según el modo) y
    `test_symbols_for_summaries_and_picks` (todo campo de resumen o con
    tabla tiene símbolo; sin claves internas tras `symbols`) en verde,
    sin Qt.
- [x] **T5** `PanelSpinBox` y su regla de tema: sin botones, propiedad
  `compact`, `StrongFocus`, rueda ignorada sin foco; `themes.py` quita el
  hueco de las flechas en los `compact` — RF-8, RF-10, RF-11
  - Hecho cuando: `test_panel_spin_has_no_arrows` (con `windows11` y
    Fusion, claro y oscuro: sin rectángulos de flecha y el texto ocupa el
    campo; si `windows11` aún reserva el sitio, se mide y se informa
    antes de corregir `sizeHint`), `test_panel_spin_keys_step` (↑ y ↓
    cambian el valor) y `test_panel_spin_wheel_needs_focus` (sin foco no
    cambia; con foco cambia) en verde.
  - Nota (2026-11-29): `NoButtons`, como decía el plan, no sirve: con
    cualquier hoja de estilo Qt 6.12 deja el campo de texto de 1 px de
    ancho (medido con Fusion y `windows11`). Los botones siguen ahí pero
    la regla `compact` del tema les da 0 px de ancho, sin dibujo y sin
    hueco; el efecto es el que pide RF-8.
- [x] **T6** Ventana, campos sin flechas: rango, parámetros y rigidez con
  `PanelSpinBox`; `test_spec_029.test_arrows_are_drawn_by_the_theme` pasa
  a mirar un campo de un diálogo (se dice la línea y el motivo: la 033
  cambia el alcance de la 029 RF-2) — RF-8, RF-9, RF-11
  - Hecho cuando: `test_sidebar_numbers_without_arrows` (todo campo
    numérico visible del panel, en los diez criterios),
    `test_dialogs_keep_arrows` (ajuste, calibración, estimación y
    clasificador), `test_wheel_scrolls_the_sidebar` (rueda sobre un campo
    sin foco: el panel se desplaza y el valor no cambia) y
    `test_spec_029.py` en verde.
- [x] **T7** `WrapRow` en `gui/forms.py`: en fila si caben a su ancho
  preferido, si no todos en columna; mínimo = el más ancho;
  `heightForWidth` — RF-13, RF-15
  - Hecho cuando: `test_wrap_row` (tres campos: en fila a su ancho, en
    columna un píxel por debajo, `minimumSizeHint` = el más ancho, sin
    solaparse ni cortarse) en verde.
- [x] **T8** Sección plegable (`gui/collapsible.py`): cabecera
  marcable con icono de triángulo por tema (SVG nuevos), título,
  resumen solo plegada y recortado; clic, Espacio e Intro; nombre
  accesible con el estado; anchos que cuentan el cuerpo plegado; el foco
  pasa a la cabecera si estaba dentro — RF-1, RF-2, RF-3, U13
  - Hecho cuando: `test_section_toggles` (clic, Espacio, Intro),
    `test_section_accessible_name` («…, collapsed» / «…, expanded» y en
    español), `test_section_summary_only_collapsed` (un nombre largo no
    sube el ancho mínimo), `test_section_width_does_not_jump` y
    `test_section_icons_by_theme` (triángulo visible con contraste en
    claro y oscuro) en verde.
- [ ] **T9** Aviso de error en la sección: cuenta las notas de error de
  su cuerpo no ocultas; icono y «1 value to correct» / «{0} values to
  correct»; no se despliega sola — RF-6
  - Hecho cuando: `test_section_error_notice` (0, 1 y 2 notas; plegada lo
    muestra, desplegada no; sigue plegada) en verde.
- [ ] **T10** Ventana, las cinco secciones: «Materials», «Material»,
  «Stress range», «Parameters» y la rigidez (`StiffnessPanel` como cuerpo,
  con su título en la cabecera) pasan a secciones plegables; las
  cabeceras entran en `_apply_tab_order`;
  `test_ux_025b.test_sidebar_holds_only_the_material` lee las secciones
  en vez de los `QGroupBox` (se dice la línea y el motivo) — RF-1, RF-2,
  RF-19
  - Hecho cuando: `test_sidebar_sections_in_order` (cinco cabeceras con
    su título, «Stiffness (CamClay Isotropic)» al cambiar a Cam-Clay),
    `test_collapse_all_leaves_headers` (solo cabeceras, sin barra) y
    `test_ux_025b.py`, `test_ux_025f.py` (orden de tabulación) y
    `test_spec_029.py` en verde.
- [ ] **T11** Ventana, estado recordado: ajuste `sidebar_collapsed` en
  `app_settings()`, escrito en cada cambio; por defecto solo «residual»;
  no entra en el deshacer ni en el proyecto — RF-4, RF-7
  - Hecho cuando: `test_collapsed_state_is_remembered` (otra ventana y
    tras cambiar de idioma; restaura el ajuste al terminar),
    `test_first_time_all_expanded` y `test_collapse_is_not_an_edit` (ni
    paso de deshacer ni proyecto modificado) en verde.
- [ ] **T12** Ventana, menú: «View > Panel sections» con una entrada
  marcable por sección, separador, «Expand All» y «Collapse All»,
  sincronizadas con las cabeceras; *status tips* — RF-5, U3
  - Hecho cuando: `test_panel_sections_menu` (entradas en orden; marcar
    una mueve la cabecera y al revés; todo / nada) y
    `test_ux_025f.test_every_menu_action_has_a_status_tip` en verde.
- [ ] **T13** Ventana, botones de tabla: `QToolButton` cuadrado del alto
  del campo con icono de tabla por tema (SVG nuevos, también
  desactivado), tooltip «Pick σci from a table…» + la tabla y su fuente,
  mismo nombre accesible; iconos de nuevo al cambiar de tema — RF-12,
  U11, U12
  - Hecho cuando: `test_pick_buttons_are_icons` (todos los criterios con
    tabla: ≥ 24 × 24 px, en la línea de su campo, tooltip y nombre en
    inglés y español, icono visible en claro y oscuro) y
    `test_ux_025f.test_classifier_is_live_and_pick_buttons_say_what_they_open`
    en verde.
- [ ] **T14** Ventana, botones del material: «Soil classifier (USCS)…» y
  «Fit lab data…» en una `WrapRow` — RF-13
  - Hecho cuando: `test_material_buttons_row` (en una fila a 380 px, en
    columna en el ancho mínimo, textos enteros, en inglés y español) y
    `test_spec_029.test_narrow_sidebar_wraps_rows_instead_of_cutting` en
    verde.
- [ ] **T15** Ventana, bloques de GHB: «Parameters» como pila de bloques
  con subtítulo y su formulario; mb, s y a en una `WrapRow` con sus
  etiquetas y *buddies*, sus notas debajo — RF-14, RF-15
  - Hecho cuando: `test_ghb_blocks` (cinco bloques con sus campos en
    orden), `test_mb_s_a_in_one_row` (en fila a 380 px, en columna en el
    mínimo, cada etiqueta con su *buddy*; en modo GSI siguen mostrando
    los valores calculados) y `test_spec_028.py`, `test_spec_030.py` en
    verde, sin tocarlos.
- [ ] **T16** Ventana, bloques de los demás criterios y «Residual»
  plegable: bloques del núcleo para los nueve criterios restantes; el
  bloque «Residual» como sección anidada, plegada la primera vez, con su
  entrada del menú — RF-16, RF-17, RF-5
  - Hecho cuando: `test_blocks_for_every_criterion` (subtítulos y campos
    del núcleo, ≤ 9 por bloque, ninguno perdido, campos de tabla de la
    spec 013b incluidos), `test_residual_block_collapsible` (plegado la
    primera vez; menú y cabecera sincronizados) y `test_ux_025f.py` en
    verde.
- [ ] **T17** Ventana, resúmenes: los seis resúmenes (Materiales,
  Material, Rango, Parámetros, Rigidez, Residual) con números de
  `core.numbers`, coma del idioma y unidad de pantalla; se rehacen en
  cada `refresh`, al cargar un material y al cambiar de criterio —
  RF-3, RF-17
  - Hecho cuando: `test_section_summaries` (los seis, en kPa y MPa, en
    inglés y español), `test_summaries_follow_material_and_criterion` (el
    estado plegado no cambia) y `test_summaries_follow_undo` en verde.
- [ ] **T18** Ventana, errores en secciones plegadas: las notas de la
  spec 030 (parámetros y residual) y de la spec 031 (peso específico,
  profundidad) se registran en su sección — RF-6
  - Hecho cuando: `test_collapsed_section_shows_errors` (GSI = 0 con
    «Parámetros» plegada; GSI residual fuera de rango con «Residual»
    plegada; peso específico 0 con «Rango» plegada; al corregir
    desaparece; ninguna se despliega sola) en verde.
- [ ] **T19** Español y espacio: la ventana en español y la medida de
  RF-18 — RF-18, RNF de idioma, U1, U14
  - Hecho cuando: `test_sidebar_in_spanish` (cabeceras, menú, resúmenes,
    avisos y tooltips en español) y `test_ghb_fits_without_scrolling`
    (1366×728, inglés y español, `windows11` y Fusion, GHB por defecto y
    «Materiales» plegada: desde «Material» hasta la fila de mb, s y a
    dentro del visor del panel) en verde. Si la medida falla, se para y se
    informa con los números.
- [ ] **T20** Sin pérdidas y rapidez: las funciones de RF-19 siguen
  respondiendo; plegar no recalcula — RF-19, RNF de rapidez, RNF de
  resultados
  - Hecho cuando: `test_nothing_lost` (añadir, plantillas, color,
    duplicar, borrar, clasificador, ajuste, «Define by», deducir GSI,
    selectores, validación: alcanzables con todo plegado desde el menú),
    `test_same_results_collapsed` (mismo `_params()` y mismos grupos de
    resultados con todo plegado) y `test_collapse_is_fast` (< 100 ms,
    ninguna llamada a redibujar las gráficas) en verde.
- [ ] **T21** Validación final — todos los RF
  - Hecho cuando:
    - tabla RF → test → resultado;
    - lista UX de la spec marcada y `/ux-review` del panel sin
      hallazgos P0;
    - capturas antes/después a 1366×768 en EN/ES y claro/oscuro, con
      Hoek-Brown generalizado y con Mohr-Coulomb;
    - los tests de resultados de specs anteriores en verde sin tocarlos;
    - suite entera con `Failed: 0`;
    - roadmap marcado y carpeta movida a `spec/completed/`.

Cobertura: los 19 RF aparecen en alguna tarea.

- RF-1: T8, T10
- RF-2: T8, T10
- RF-3: T1, T4, T8, T17
- RF-4: T11
- RF-5: T1, T12, T16
- RF-6: T9, T18
- RF-7: T11
- RF-8: T5, T6
- RF-9: T6
- RF-10: T5
- RF-11: T5, T6
- RF-12: T4, T13
- RF-13: T7, T14
- RF-14: T1, T3, T15
- RF-15: T7, T15
- RF-16: T1, T3, T16
- RF-17: T4, T16, T17
- RF-18: T19
- RF-19: T10, T20
