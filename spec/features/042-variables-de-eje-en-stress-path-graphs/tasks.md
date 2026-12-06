# Tareas 042 — Variables de los ejes en las «Stress Path Graphs», y gráficas que se añaden y se quitan

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_042.py` (cabecera SPDX); los que cambian
idioma, tema, unidad o ajustes lo restauran (regla 5). Cada texto nuevo de
la ventana entra en su `es_*.py` en la misma tarea que lo crea, y
`test_i18n` lo exige.

**Formato y arranque**

- [x] **T1** Anotar en la spec 011 («Cambios») la clave opcional
  `graph_options.path_graphs` (esquema del plan, compatibilidad en los dos
  sentidos) y poner la 042 «en curso» en `spec/constitution/roadmap.md` —
  RF-9, RF-10 (preparación).
  - Hecho cuando: la spec 011 tiene la línea «2026-12-xx (spec 042)», el
    roadmap la marca en curso y la suite está en verde.

**Núcleo (sin Qt)**

- [x] **T2** Catálogo de las 27 variables en `core/path_graphs.py`
  (clave, nombre inglés, magnitud, orden de las capturas), `sigma2` → σ₂
  en `symbols()`, nombres en español en `es_main.py` y `test_i18n`
  recogiendo el catálogo — RF-2, RF-3.
  - Hecho cuando: `test_catalog_has_the_27_reference_variables` (número,
    orden, claves únicas, magnitudes) y `test_i18n` en verde.
- [x] **T3** Estado común de un ensayo simulado (seis tensiones, seis
  deformaciones, u) con la orientación por tipo de ensayo, y los valores
  de las 20 variables efectivas — RF-2, RNF validación.
  - Hecho cuando: `test_drained_triaxial_closed_form` y
    `test_simple_shear_closed_form` (las 20 efectivas, 1e-9 relativa; el
    corte en ZY y los otros dos nulos) en verde.
- [x] **T4** Presión intersticial y las siete totales de un ensayo
  simulado; drenado → u = 0 — RF-2, RF-5, RNF validación.
  - Hecho cuando: `test_undrained_triaxial_closed_form` (u = q/3 y las
    siete totales, 1e-9 relativa) y `test_drained_pore_pressure_is_zero`
    en verde.
- [x] **T5** `PathInvariants` guarda u; estado axisimétrico de una ruta
  de laboratorio dibujable; motivo para la ruta no dibujable y para el
  ensayo con error — RF-13, RF-5, RF-4 (núcleo).
  - Hecho cuando: `test_lab_path_matches_the_reference_numbers` (σ'a, p',
    q, u, totales y σ2 de la ruta no drenada del plan, 1e-9),
    `test_uniaxial_path_pore_pressure_is_zero` y
    `test_unverified_path_and_failed_test_give_a_reason` en verde, y los
    tests de la spec 021 sin cambios.
- [x] **T6** Disposición: `GraphSpec` con opciones de la spec 016 sin
  estilos, las cuatro por defecto con sus ids, ida y vuelta, lectura
  tolerante, reglas de añadir (máx. 6) y quitar (no la última) con
  motivo, ids nuevos sin repetir y forma de la rejilla — RF-6, RF-7,
  RF-9, RF-10.
  - Hecho cuando: `test_default_layout_is_today`,
    `test_layout_round_trip`, `test_invalid_layouts_are_read_safely`,
    `test_add_and_remove_limits_with_reason` y `test_grid_shape` en verde.
- [x] **T7** Proyecto, historial y API: `path_graphs` en `graph_options`
  (fichero sin la clave → cuatro por defecto), textos de paso «Add / Remove
  Stress Path Graph» y «Restore Default Stress Path Graphs» (con su
  español en `es_history.py`), y la API conserva la clave — RF-9, RF-10,
  RF-7, U5.
  - Hecho cuando: `test_project_keeps_the_layout`,
    `test_old_project_opens_with_four_graphs`,
    `test_history_names_graph_steps` y `test_api_keeps_the_layout` en
    verde.

**Gráfica**

- [x] **T8** `PathCanvas` desde un `GraphSpec`: rótulo de cada eje con
  nombre y unidad (deformación sin unidad), magnitud de cada eje, título
  compuesto con la regla del español en `ogr_data/i18n` (los cuatro de
  hoy conservan su traducción) — RF-3, RF-14.
  - Hecho cuando: `test_axis_labels_name_and_unit` (EN y ES, kPa y MPa) y
    `test_default_titles_are_today_in_both_languages` en verde, y los
    tests de la spec 038 sin cambios.
- [x] **T9** `PathCanvas` aplica las opciones de la spec 016: título
  propio, posición de las etiquetas, rangos, ejes cuadrados y rejilla —
  RF-14, regla 7.
  - Hecho cuando: `test_each_path_graph_option_moves_the_graph` (una
    comprobación por opción) en verde.

**Ventana**

- [x] **T10** La rejilla se construye desde la disposición (gráfica +
  nota por celda, forma del núcleo) y `_draw_path_graphs` toma los valores
  del núcleo con un estado por serie — RF-1, RF-10.
  - Hecho cuando: `test_window_draws_the_four_default_graphs` (mismos
    datos que hoy) y `test_changing_a_variable_changes_the_data` (regla 7)
    en verde, y los tests de las specs 012, 013, 021 y 025d sin cambios.
- [x] **T11** Nota bajo cada gráfica con las series que no se dibujan y su
  motivo; oculta si no hay nada que decir — RF-4, U15.
  - Hecho cuando: `test_note_names_unverified_path` y
    `test_note_names_failed_simulation` (EN y ES) y
    `test_no_note_when_everything_is_drawn` en verde.
- [x] **T12** Panel de animación plegable (`CollapsibleSection`, clave
  propia en `app_settings()`, desplegado por defecto) con su entrada
  marcable en «View» — RF-15, regla 3.
  - Hecho cuando: `test_animation_panel_folds_and_is_remembered` y
    `test_animation_panel_in_view_menu` en verde.
- [x] **T13** La disposición en `_state`, `_project_for_save`,
  `_show_project` y el cambio de idioma; proyecto nuevo → cuatro por
  defecto — RF-9, RF-10.
  - Hecho cuando: `test_layout_survives_save_and_open`,
    `test_new_project_restores_four_graphs` y
    `test_language_switch_keeps_the_layout` en verde.

**Editor**

- [x] **T14** El editor lista las gráficas de la pestaña activa, se abre
  desde el menú contextual de una gráfica de rutas con ella seleccionada, y
  muestra «Axis Type» (X e Y, 27 variables) para las de rutas; cambiar una
  variable redibuja y devuelve ese eje a rango automático — RF-1.
  - Hecho cuando: `test_editor_lists_the_active_tab`,
    `test_axis_type_redraws_the_graph` y
    `test_new_variable_resets_its_axis_range` en verde.
- [x] **T15** Opciones del editor sobre las de rutas: escala por eje en
  los rangos, título por defecto en el campo vacío, «Series Display»
  desactivada con su motivo; Cancelar restaura opciones y variables —
  RF-14, RF-1.
  - Hecho cuando: `test_editor_ranges_use_each_axis_scale`,
    `test_series_tab_disabled_with_reason_for_path_graphs` y
    `test_editor_cancel_restores_path_graph` en verde.
- [x] **T16** Botones «+», papelera y «Restore default graphs» en el
  editor, con los límites del núcleo (desactivados con motivo); Cancelar
  restaura la disposición — RF-6, RF-7, RF-8.
  - Hecho cuando: `test_editor_adds_up_to_six`,
    `test_editor_keeps_the_last_graph`,
    `test_editor_restores_default_graphs` y
    `test_editor_cancel_restores_the_layout` en verde.

**Menús y deshacer**

- [x] **T17** «View → Stress Path Graphs»: «Add Graph…» (añade la gráfica
  por defecto y abre el editor sobre ella, con gancho para los tests),
  «Remove Graph» (submenú con los títulos), «Restore Default Graphs»; y
  «Remove This Graph» en el menú contextual. Un paso de deshacer por
  acción — RF-6, RF-7, RF-8, U5.
  - Hecho cuando: `test_menu_adds_removes_and_restores`,
    `test_menu_limits_disabled_with_reason` y
    `test_graph_actions_undo_and_redo` en verde.

**Salidas**

- [x] **T18** CSV e imagen con las variables de la gráfica; vista del
  informe con las gráficas y títulos de ese momento en los dos idiomas —
  RF-11.
  - Hecho cuando: `test_csv_headers_follow_the_variables` (cabeceras
    inglesas con unidad, tensiones en la unidad de pantalla) y
    `test_report_view_uses_the_current_graphs` en verde.
- [x] **T19** Animación con las variables de cada gráfica; superficie de
  fluencia solo con X = p e Y = q; quitar la gráfica animada no la para en
  las demás — RF-12.
  - Hecho cuando: `test_animation_marks_each_graph_variables` (marca de
    σ1 frente a deformación axial igual al estado del paso),
    `test_yield_surface_only_on_p_q` y
    `test_removing_the_animated_graph` en verde.

**Medidas y demostración**

- [x] **T20** Tamaño y tiempo: seis gráficas a 1366×728 con la animación
  plegada y desplegada; redibujo al cambiar una variable — RF-6, U1, U17.
  - Hecho cuando: `test_six_graphs_fit_1366x768` (cada gráfica ≥ 240×170
    px, sin barras de desplazamiento) y `test_axis_change_under_400_ms`
    (se salta en la CI, `tests/_needs.py`) en verde en el PC de
    desarrollo, sin `Skipped`.
- [ ] **T21** Capturas de la pestaña con seis gráficas y una nota en EN y
  ES, temas claro y oscuro, para la demostración manual; corregir lo que
  no se lea — criterios de finalización.
  - Hecho cuando: las cuatro capturas están en la carpeta de trabajo y la
    propietaria las ha visto.
  - **Pendiente** (2026-12-07): las capturas están hechas y enviadas; falta
    que la propietaria las vea. Lo que no se leía (títulos cortados y
    rótulos del eje Y a tres columnas) se corrigió en esta tarea:
    `test_narrow_graphs_use_smaller_texts`.

- [x] **T22** Validación final — todos los RF.
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec
    está marcada y la suite entera pasa.

Cobertura: RF-1 (T10, T14, T15), RF-2 (T2–T4), RF-3 (T2, T8), RF-4 (T5,
T11), RF-5 (T4, T5), RF-6 (T6, T16, T17, T20), RF-7 (T6, T7, T16, T17),
RF-8 (T16, T17), RF-9 (T1, T6, T7, T13), RF-10 (T1, T6, T7, T10, T13),
RF-11 (T18), RF-12 (T19), RF-13 (T5), RF-14 (T8, T9, T15), RF-15 (T12).
Ninguno sin tarea.

## Validación (2026-12-07)

Suite entera: Passed: 594, Failed: 0, sin `Skipped` (en paralelo, 13
procesos, 1 min 15 s). Tests en `tests/test_spec_042.py` (54).

| RF | Tests | Resultado |
|---|---|---|
| RF-1 | `test_changing_a_variable_changes_the_data`, `test_editor_lists_the_active_tab`, `test_axis_type_redraws_the_graph`, `test_new_variable_resets_its_axis_range`, `test_path_graph_menu_opens_the_editor_on_it` | ✓ |
| RF-2 | `test_catalog_has_the_27_reference_variables`, `test_drained_triaxial_closed_form`, `test_simple_shear_closed_form`, `test_undrained_triaxial_closed_form` | ✓ |
| RF-3 | `test_variable_names_on_screen`, `test_axis_labels_name_and_unit` | ✓ |
| RF-4 | `test_unverified_path_and_failed_test_give_a_reason`, `test_note_names_unverified_path`, `test_note_names_failed_simulation`, `test_no_note_when_everything_is_drawn` | ✓ |
| RF-5 | `test_drained_pore_pressure_is_zero`, `test_uniaxial_path_pore_pressure_is_zero` | ✓ |
| RF-6 | `test_add_and_remove_limits_with_reason`, `test_grid_shape`, `test_editor_adds_up_to_six`, `test_menu_limits_disabled_with_reason`, `test_six_graphs_fit_1366x768` | ✓ |
| RF-7 | `test_editor_keeps_the_last_graph`, `test_menu_limits_disabled_with_reason`, `test_graph_actions_undo_and_redo`, `test_history_names_graph_steps` | ✓ |
| RF-8 | `test_editor_restores_default_graphs`, `test_menu_adds_removes_and_restores` | ✓ |
| RF-9 | `test_layout_round_trip`, `test_project_keeps_the_layout`, `test_api_keeps_the_layout`, `test_layout_survives_save_and_open`, `test_language_switch_keeps_the_layout` | ✓ |
| RF-10 | `test_default_layout_is_today`, `test_invalid_layouts_are_read_safely`, `test_old_project_opens_with_four_graphs`, `test_window_draws_the_four_default_graphs`, `test_new_project_restores_four_graphs` | ✓ |
| RF-11 | `test_csv_headers_follow_the_variables`, `test_report_view_uses_the_current_graphs` | ✓ |
| RF-12 | `test_animation_marks_each_graph_variables`, `test_yield_surface_only_on_p_q`, `test_removing_the_animated_graph`, `test_animation_follows_a_new_variable` | ✓ |
| RF-13 | `test_lab_path_matches_the_reference_numbers` | ✓ |
| RF-14 | `test_default_titles_are_today_in_both_languages`, `test_each_path_graph_option_moves_the_graph`, `test_editor_ranges_use_each_axis_scale`, `test_series_tab_disabled_with_reason_for_path_graphs`, `test_editor_cancel_restores_path_graph` | ✓ |
| RF-15 | `test_animation_panel_folds_and_is_remembered`, `test_animation_panel_in_view_menu` | ✓ |

Referencias externas (regla 1): soluciones cerradas de la elasticidad
lineal isótropa (triaxial drenado y no drenado, corte simple drenado) a
1e-9 relativa, y los números del programa de referencia de la ruta
triaxial no drenada de la spec 021 (σ'a, p', q) más los que se siguen de
su tabla (u, totales, σ2) a 1e-9. Sin referencia, y así dicho en el test:
que el corte simple simulado caiga en ZY y que el corte sea ingenieril.
Regla 7: `test_changing_a_variable_changes_the_data` y
`test_each_path_graph_option_moves_the_graph`. U17: cambiar una variable
con seis gráficas, tres rutas y tres ensayos de 200 pasos tarda ≈ 80 ms
(solo se redibuja la gráfica que cambia). U1: a 1366×728 cada una de las
seis gráficas mide 246×175 px con la animación desplegada y 246×286
plegada.

Los tests de las specs 012, 013, 021, 025d y 038 no cambiaron. Sí cambió
`tests/test_i18n.py`: recoge del núcleo los nombres de las variables, los
motivos y los títulos «<y> vs <x>».

Desviaciones del plan:

- Los cuatro títulos de hoy conservan su entrada en `es_main.py` (un
  título con traducción propia la usa); así los tests de la spec 038 no
  cambian. Ya anotado en el plan.
- La marca de la animación con las variables de cada gráfica (T19) se
  hizo en T16: quitar una gráfica por defecto rompía la marca fija de las
  cuatro.
- El paso de deshacer se llama «Restaurar…» cuando se vuelve a las cuatro
  por defecto y no es quitar una sola gráfica; quitar la quinta de cinco
  (si las otras cuatro son las de siempre) sigue siendo «Quitar…».
- Con tres columnas (menos de 330 px de ancho) las gráficas usan textos
  más pequeños y el título se parte en dos líneas: en las capturas de T21
  los títulos se cortaban.
- Cambiar una variable redibuja solo esa gráfica y su marca de animación
  (U17): la primera medida, redibujando las seis, era de ≈ 0,3 s.

Lista UX: marcada con capturas offscreen (`QT_QPA_FONTDIR`) en inglés y
español y en los dos temas: seis gráficas, una con variables nuevas, la
nota de una ruta biaxial y el panel de animación desplegado.

Anomalías vistas al validar, fuera de esta spec (regla 6):

- Tema oscuro: el boceto de la probeta de la animación tiene el fondo
  blanco, y el color por defecto de rutas y ensayos (#800000) apenas se
  distingue sobre el fondo oscuro.
- El panel de animación desplegado ocupa 245 px de alto con mucho hueco
  bajo sus controles; con seis gráficas es lo que más espacio les quita.

Veredicto: **incompleta solo por la demostración manual** (criterio de
finalización y T21): falta que la propietaria vea las capturas. Con su OK,
el roadmap pasa a «hecha» y la carpeta a `spec/completed/`.
