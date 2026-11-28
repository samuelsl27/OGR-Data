# Tareas 030 — Precisión de lo escrito y validación de GSI, mi, D y σci

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde.

- [x] **T1** Rangos de σci, GSI, mi y D con motivos fijos en `ghb_problems`
  (pico y residual, según el modo) — RF-4, RF-7
  - Hecho cuando: `test_input_ranges_*` en verde (dentro, bordes, fuera; residuales solo sin «igual a pico»; σci en los dos modos) y la API rechaza GSI = 0 con su motivo.
- [x] **T2** Campo numérico exacto: decimales al máximo de Qt, presentación de la 025e intacta; se retira el apaño de la 028 — RF-1, RF-2, RF-3
  - Hecho cuando: escribir con el teclado e⁻¹⁵ en EN y ES guarda el `double` exacto, lo mostrado no cambia, y el valor llega igual a `_params()`, al `.ogrdata` y al portapapeles; σt (ec. 7) a 1e-12; los tests de la 028 y la 029 siguen en verde.
- [x] **T3** Ventana: nota bajo σci, GSI, mi, D (y residuales) fuera de rango; sin envolvente ni resultados viejos — RF-4, RF-5
  - Hecho cuando: test offscreen EN/ES con GSI = 0: nota traducida bajo GSI, panel sin resultados, y al corregir vuelve todo.
- [x] **T4** «Definir por» que no puede cambiar: motivos traducidos en la barra de estado — RF-6
  - Hecho cuando: test offscreen en español con D = 2: el modo no cambia y el mensaje está en español.
- [x] **T5** Validación final — todos los RF
  - Hecho cuando: tabla RF → test, lista UX marcada, redibujado < 400 ms medido, capturas EN/ES en los dos temas, suite entera en verde; la carpeta pasa a `spec/completed/`.

## Validación (2026-11-28)

Suite entera: **314 tests, 0 fallos** (código de salida 127: el aborto al
cerrar anotado en `AGENTS.md`). Tests en `tests/test_spec_030.py`.

| RF | Test | Referencia | Resultado |
|---|---|---|---|
| RF-1 | `test_typed_value_is_kept_exact`, `test_typed_value_reaches_project_clipboard_and_results` | s = e⁻¹⁵ (Hoek et al. 2002, ec. 4, GSI 10, D 1), igualdad exacta | ok |
| RF-2 | `test_typed_value_is_kept_exact` (lo mostrado: «3.05902e-07» / «3,05902e-07», «0») | spec 025e | ok |
| RF-3 | `test_typed_value_reaches_project_clipboard_and_results` (proyecto, portapapeles, σt ec. 7 a 1e-12) | Hoek et al. 2002, ec. 7 | ok |
| RF-4 | `test_input_ranges_outside_have_their_reason`, `test_input_ranges_by_mode`, `test_input_ranges_through_the_api`, `test_window_explains_inputs_out_of_range` | — | ok |
| RF-5 | `test_window_explains_inputs_out_of_range` | — | ok |
| RF-6 | `test_define_by_refused_in_the_interface_language` | — | ok |
| RF-7 | `test_input_ranges_inside_and_edges` | rangos de `HbInput` | ok |

Redibujar al cambiar GSI (1366×768, 30 cambios): mediana 162 ms, máximo
188 ms (< 400 ms, U17), con los 323 decimales. Capturas EN/ES, claro y
oscuro, con GSI = 0 (fuera del repositorio).

Sin pendientes: la carpeta pasa a `spec/completed/`.
