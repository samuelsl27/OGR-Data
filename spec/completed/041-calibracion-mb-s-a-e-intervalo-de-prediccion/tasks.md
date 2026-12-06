# Tareas 041 — Calibración: mb, s, a, intervalo de predicción y solo lectura

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_041.py` (cabecera SPDX); los que cambian
idioma o tema lo restauran (regla 5). Cada texto nuevo de la ventana entra
en su `es_*.py` en la misma tarea que lo crea, y `test_i18n` lo exige.

**Formato y referencias**

- [x] **T1** Anotar en la spec 011 la clave aditiva `calibration` del
  material (esquema del plan, compatibilidad en los dos sentidos) e
  inventariar en el plan todas las vías de la ventana y de la API que
  cambian el criterio o los parámetros de un material (cada una tendrá su
  test en T7 y T9) — RF-9, RF-12, RF-13 (preparación).
  - Hecho cuando: la spec 011 tiene la sección «Cambio por la spec 041» y
    el plan la lista de vías con archivo y función; suite en verde.
- [x] **T2** Datos de referencia del NIST (StRD, regresión no lineal):
  Misra1a y un segundo conjunto de dificultad media, con datos, modelo,
  parámetros, desviaciones típicas y desviación típica residual
  certificados, en `tests/data/` con su fuente; y el ejemplo publicado de
  intervalo de predicción (Draper y Smith 1998, o el NIST/SEMATECH
  e-Handbook si el libro no está accesible) con sus cifras y su cita —
  RNF validación.
  - Hecho cuando: los ficheros existen con su fuente por fila y un test
    los carga y comprueba que los datos reproducen la desviación típica
    residual certificada con los parámetros certificados (1e-6).

**Núcleo (sin Qt)**

- [x] **T3** Ajuste por «mb, s, a» y «mb y s (a = 0,5)» en
  `core/calibration.py`: ajuste nuevo en `CalibrationSettings`, modelo de
  Hoek et al. (2002) ec. 1 con σci fijo, partida desde el ajuste por GSI y
  mi, límites de `constants_problems` con la nota de solución acotada, y
  material con «Define by» = «mb, s, a», residual = pico — RF-1, RF-2,
  RF-3.
  - Hecho cuando: `test_mb_s_a_recovers_closed_form` (12 puntos sin ruido,
    σci = 50 MPa, mb = 2,5, s = 0,004, a = 0,51 y a = 0,5; 1e-6),
    `test_mb_s_a_bounded` (datos que empujan s < 0 → s = 0 y la nota) y
    `test_each_fit_moves_the_result` (regla 7) en verde.
- [x] **T4** Descripción estadística del ajuste: jacobiano numérico
  centrado, covarianza s²(JᵀJ)⁻¹, s², grados de libertad, parámetros en
  límite tratados como fijos, número de condición; para los cuatro
  criterios y los tres algoritmos — RF-4 (base), RF-7.
  - Hecho cuando: `test_covariance_matches_nist` (parámetros 1e-6,
    desviaciones típicas 1e-4, los dos conjuntos de T2),
    `test_parameter_at_bound_is_fixed` y `test_too_few_points_no_interval`
    (con el motivo) en verde.
- [x] **T5** `prediction_band(calibración, x)`: curvas inferior y superior
  al nivel pedido (t de Student, n − p), error absoluto y relativo, o el
  motivo de no haberlas; nivel entre 50 y 99,9 % — RF-4, RF-7, RF-8.
  - Hecho cuando: `test_band_is_the_linear_regression_interval`
    (Mohr-Coulomb en corte directo = intervalo clásico, 1e-9),
    `test_band_matches_published_example` (las cifras de T2),
    `test_level_moves_the_band` (regla 7) y `test_level_out_of_range` en
    verde.
- [x] **T6** `Material.calibration`: ida y vuelta en `.ogrdata`, fichero
  viejo sin la clave = editable, `copy()` la conserva, `duplicate(...,
  editable=True)` la quita; `from_calibration` la guarda con el nivel; la
  regla de solo lectura en el núcleo (`Project.duplicate` siempre da una
  copia editable, sin parámetro aparte) (qué cambios se permiten y por qué)
  — RF-4, RF-9, RF-10, RF-11, RF-12.
  - Hecho cuando: `test_calibration_round_trip`,
    `test_old_file_is_editable`, `test_duplicate_as_editable`,
    `test_read_only_rule` (criterio y parámetros no; nombre, color, rango,
    rigidez, estados, rutas y ensayos sí) y la ida y vuelta del historial
    (deshacer la calibración la quita entera) en verde.

**API y MCP**

- [x] **T7** `calibrate` con `rock_mass_fit` y `prediction_interval`;
  `material_set` (criterio o parámetros), `material_equivalent_gsi` y
  aplicar un ajuste rechazan un calibrado con `Conflict` y su pista;
  `material_duplicate` da una copia editable; `material_get` con la calibración;
  herramientas del MCP con los parámetros nuevos — RF-13 (y RF-1, RF-4,
  RF-9 a RF-11 por la API).
  - Hecho cuando: `test_api_calibrate_rock_mass_fits`,
    `test_api_prediction_interval`, `test_api_read_only_refusals` (una por
    vía del inventario de T1), `test_api_name_and_color_allowed` y
    `test_api_duplicate_editable` en verde, y `test_mcp_server.py` sin cambios en sus
    comprobaciones y en verde.

**Ventana**

- [x] **T8** Diálogo de calibración: fila «Fit / Ajustar» solo con datos
  de macizo y GHB (U10), D desactivado con su motivo en las opciones
  nuevas, casilla «Prediction Interval» con porcentaje (95 por defecto,
  50–99,9), la vista previa dice el intervalo o por qué no hay; textos en
  español — RF-1, RF-4, RF-7, RF-8.
  - Hecho cuando: `test_dialog_fit_row_visibility`,
    `test_dialog_d_disabled_with_reason`, `test_dialog_interval_and_reason`
    y `test_dialog_level_range` en verde, y `test_i18n` en verde.
- [x] **T9** Material calibrado en la ventana: aviso de solo lectura con
  el motivo y «Duplicar como editable»; parámetros, criterio, «Define by»
  y «Pick» desactivados con tooltip; nombre y color editables; «Duplicar»
  se llama «Duplicate as Editable» con un calibrado; cada vía del
  inventario de T1 bloqueada; deshacer y rehacer — RF-9, RF-10, RF-11.
  - Hecho cuando: `test_window_read_only_notice`,
    `test_window_every_path_refused` (una comprobación por vía),
    `test_window_rename_and_color`, `test_window_duplicate_as_editable`
    (seleccionado, editable, se deshace) en verde.
- [x] **T10** Curvas del intervalo: dos líneas discontinuas del color del
  material, solo en la gráfica del espacio de los datos, con su entrada de
  leyenda («prediction interval 95 %» / «intervalo de predicción del
  95 %»), en las dos gráficas al cambiar de material y de unidad — RF-5.
  - Hecho cuando: `test_window_band_drawn_in_data_space` (triaxial →
    σ1–σ3, corte directo → τ–σn, nunca en la otra),
    `test_window_band_follows_unit` (kPa/MPa) y
    `test_window_band_legend_both_languages` en verde.

**Informe**

- [x] **T11** Informe (spec 015): filas «Calibrated / Calibrado» y nivel
  del intervalo en los datos del material; las curvas en las vistas de la
  ventana y en las que dibuja la API (`api/render.py`) — RF-6.
  - Hecho cuando: `test_report_calibration_rows` (en los dos idiomas) y
    `test_report_view_has_band` (ventana y API) en verde, y
    `test_spec_037`/`038`/`039` sin cambios en sus comprobaciones y en
    verde.

**Cierre**

- [x] **T12** Validación final — todos los RF
  - Hecho cuando: cada RF (RF-1 a RF-13) tiene su test en verde, la lista
    UX de la spec está marcada mirando la ventana (capturas offscreen en
    inglés y español y en los dos temas: diálogo, aviso de solo lectura y
    curvas), la suite entera pasa y el roadmap dice «hecha».

Cobertura: RF-1 (T3, T7, T8), RF-2 (T3), RF-3 (T3), RF-4 (T4, T5, T6, T7,
T8), RF-5 (T10), RF-6 (T11), RF-7 (T4, T5, T8), RF-8 (T5, T8), RF-9 (T6,
T7, T9), RF-10 (T6, T9), RF-11 (T6, T7, T9), RF-12 (T6), RF-13 (T7).
Ninguno sin tarea.

## Validación (2026-12-06)

Suite entera: Passed: 540, Failed: 0 (`-j 2`: otra sesión cargaba el PC).
Tests en `tests/test_spec_041.py` salvo donde se dice.

| RF | Tests | Resultado |
|---|---|---|
| RF-1 | `test_mb_s_a_recovers_closed_form`, `test_each_fit_moves_the_result`, `test_dialog_fit_row_visibility`, `test_api_calibrate_rock_mass_fits` | ✓ |
| RF-2 | `test_mb_s_a_recovers_closed_form` (Define by = «mb, s, a», residual = pico, a = 0,5 exacto) | ✓ |
| RF-3 | `test_mb_s_a_bounded` | ✓ |
| RF-4 | `test_covariance_matches_nist`, `test_band_is_the_linear_regression_interval`, `test_band_matches_published_example`, `test_calibration_round_trip`, `test_dialog_interval_and_reason`, `test_api_prediction_interval` | ✓ |
| RF-5 | `test_window_band_drawn_in_data_space`, `test_window_band_follows_unit`, `test_window_band_legend_both_languages` | ✓ |
| RF-6 | `test_report_calibration_rows`, `test_report_view_has_band` | ✓ |
| RF-7 | `test_too_few_points_no_interval`, `test_parameter_at_bound_is_fixed`, `test_dialog_interval_and_reason` | ✓ |
| RF-8 | `test_level_out_of_range`, `test_dialog_level_range`, `test_api_prediction_interval` | ✓ |
| RF-9 | `test_read_only_rule`, `test_window_read_only_notice`, `test_window_every_path_refused`, `test_api_read_only_refusals` | ✓ |
| RF-10 | `test_read_only_rule`, `test_window_rename_and_color`, `test_api_name_and_color_allowed` | ✓ |
| RF-11 | `test_duplicate_as_editable`, `test_window_duplicate_as_editable`, `test_api_duplicate_editable` | ✓ |
| RF-12 | `test_old_file_is_editable` | ✓ |
| RF-13 | `test_api_calibrate_rock_mass_fits`, `test_api_prediction_interval`, `test_api_read_only_refusals`, `test_api_name_and_color_allowed`, `test_api_duplicate_editable` | ✓ |

Referencias externas (regla 1): NIST StRD Misra1a y Misra1c (parámetros
a 1e-7 y desviaciones típicas a 1e-4 de los certificados), límites de
predicción del 95 % del NIST/SEMATECH e-Handbook (Pressure/Temperature,
4.5.1.2: ŷ, σ̂, semianchura a todas sus cifras), intervalo clásico de la
regresión lineal (1e-9) y puntos de la ec. 1 de Hoek et al. (2002)
(1e-6). Regla 7: `test_each_fit_moves_the_result`, `test_level_moves_the_band`
y `test_dialog_d_disabled_with_reason`.

Desviaciones del plan, ya escritas en él: `material_duplicate` sin
parámetro `editable` (duplicar siempre da una copia editable); el cálculo
de las curvas (`calibration.material_band`) está en el núcleo y lo usan la
ventana y `api/render.py`.

Lista UX: marcada con capturas offscreen (`QT_QPA_FONTDIR`) en inglés y
español y en los dos temas (ventana con el aviso y las curvas; diálogo con
«Ajustar: mb, s, a» y el intervalo).

Anomalías vistas al validar, fuera de esta spec (regla 6):

- En el tema oscuro, un desplegable desactivado («Definir por», el
  criterio) no se ve atenuado: parece editable aunque no lo es (los tests
  lo confirman desactivado). En el tema claro se ve bien.
- `test_spec_039.py::test_api_report_numbers_same_in_both_languages` falla
  a veces: la fecha y hora del informe («%H:%M») está en una celda de
  tabla, y si los dos informes se generan en minutos distintos sus números
  difieren.

Veredicto: **completa**; se mueve a `spec/completed/`.
