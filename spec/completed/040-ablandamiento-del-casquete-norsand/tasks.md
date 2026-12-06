# Tareas 040 — Ablandamiento del casquete de NorSand

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez (la
propietaria pidió hacerlas seguidas, 2026-12-07).

- [x] **T1** Término S en `NorSandModel` (núcleo) y `cap_softening` con
  `used=True` (van juntos: `test_spec_026` exige que marca y lectura
  coincidan); recuento de campos sin uso de la spec 037 a 11 — RF-1,
  RF-2, RF-3 (registro), RF-4 (docstring)
  - Hecho cuando: en `tests/test_spec_040.py` están en verde
    `test_off_is_identical` (S = 0 y campo ausente, bit a bit),
    `test_hardening_rule_of_table_1` (ley evaluada sobre los estados,
    discrimina S), `test_loose_undrained_softens_earlier` (tendencia y
    regla 7), `test_other_tests_converge` (drenado, corte simple, cíclico)
    y `test_docstring_cites_source`; y la suite entera pasa.
- [x] **T2** Estados no físicos con la casilla: ηL ≤ 0 y denominador ≤ 0
  con carga como fallo de paso con motivo; el error de subdivisión agotada
  lleva el motivo — RF-5
  - Hecho cuando: `test_eta_l_not_positive_is_reported`,
    `test_no_consistent_state_is_reported` y `test_off_keeps_old_path`
    en verde.
- [x] **T3** La casilla como campo usado en ventana, informe y API; ayuda
  del parámetro con lo que hace OGR (inglés y español) — RF-3, RF-4, RF-5
  - Hecho cuando: `test_form_checkbox_enabled_with_source` (los dos
    idiomas), `test_checkbox_moves_the_drawn_curve`,
    `test_window_says_not_drawn`, `test_report_writes_cap_softening`,
    `test_api_simulation_uses_cap_softening` y
    `test_api_unphysical_state_error` en verde.
- [x] **T4** Documentación: docstring del módulo de simulación, roadmap
  («en curso» → «hecha» al validar), registro de cambios en la spec — RF-4
  - Hecho cuando: ningún texto del repositorio dice que «Cap Softening»
    no se modela (búsqueda), y la suite pasa.
- [x] **T5** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec
    está marcada mirando el formulario (capturas offscreen en inglés y
    español), la suite entera pasa y el roadmap dice «hecha».

Cobertura: RF-1 (T1), RF-2 (T1, T2), RF-3 (T1, T3), RF-4 (T1, T3, T4),
RF-5 (T2, T3). Ninguno sin tarea.

## Validación (2026-12-07)

Suite entera: Passed: 608, Failed: 0 (en paralelo, 10 procesos). Tests en
`tests/test_spec_040.py` salvo donde se dice.

| RF | Tests | Resultado |
|---|---|---|
| RF-1 | `test_hardening_rule_of_table_1`, `test_loose_undrained_softens_earlier`, `test_other_tests_converge`, `test_checkbox_moves_the_drawn_curve` | ✓ |
| RF-2 | `test_off_is_identical`, `test_off_keeps_old_path`; `test_simulation_13c.py` (validación de la spec 013, sin tocar); además, comparación bit a bit con el código de `5efa467` en cinco ensayos (triaxial no drenado denso y suelto, drenado denso, corte simple, valores por defecto), fuera de la suite | ✓ |
| RF-3 | `test_form_checkbox_enabled_with_source`, `test_report_writes_cap_softening`, `test_api_simulation_uses_cap_softening`; `test_spec_026.py::test_every_field_is_used_or_marked_unused`, `test_spec_037.py::test_rows_without_unused_fields` (11 campos sin uso) | ✓ |
| RF-4 | `test_docstring_cites_source`, `test_form_checkbox_enabled_with_source` (inglés y español) | ✓ |
| RF-5 | `test_eta_l_not_positive_is_reported`, `test_no_consistent_state_is_reported`, `test_window_says_not_drawn` (los dos idiomas), `test_api_unphysical_state_error` | ✓ |

Referencia (regla 1): **no hay referencia numérica externa** para S = 1,
como dice la spec. Se valida con la ecuación publicada (Jefferies, Shuttle
y Been 2015, Tabla 1) evaluada sobre los estados que devuelve la
simulación: residuo relativo mediano < 1e-3 y percentil 95 < 1e-2 con la S
de la simulación, > 0,1 con la otra (medido: ~1e-4 frente a 0,3-0,98);
con S = 0, resultados idénticos; y la tendencia que describe Itasca
(2025): arena suelta de Fraser River (ψ0 = 0,08, 200 kPa, no drenado), q
pico 149 → 105 kPa y alcanzado antes. Regla 7: el mismo ensayo y la
curva dibujada cambian al marcar la casilla.

Lista UX: marcada con capturas offscreen (`QT_QPA_FONTDIR`) en inglés y
español: la casilla está habilitada y marcada (el «Fluid Bulk Modulus» de
al lado sigue atenuado), y su ayuda tiene definición, rango y fuente
(«Jefferies et al. (2015); Itasca, FLAC3D manual: NorSand (2025)») sin la
nota de campo sin uso.

Anomalías vistas al validar, fuera de esta spec (regla 6; no se tocan
porque RF-2 pide los mismos resultados con la casilla desactivada):

- **NorSand muy suelto en corte no drenado, sin la casilla**: con la arena
  de Fraser River, ψ0 ≥ 0,25 da una resistencia que crece sin límite
  (ψ0 = 0,25: q = 2,5 MPa a 20 %; ψ0 = 0,30: 15,8 MPa; a 200 kPa de
  confinamiento), y ψ0 ≥ 0,33 no converge. A e constante el estado
  crítico estaría en p' ≈ 3 kPa. Causa probable: Mi,tc = Mtc − N χi |ψi|
  baja tanto con ψi grande que la superficie de Nova queda por debajo de
  η y la regla de flujo da dilatancia (Dᵖ < 0), que en no drenado sube p'.
  Con la casilla activada esos estados licúan (q final 2-5 kPa) o paran
  con el error de RF-5. Hace falta una spec para decidir qué hacer.
- **Con S = 0, un denominador de consistencia ≤ 0 en carga se toma como
  descarga elástica** sin decir nada (`NorSandModel._plastic`). No se ha
  visto en ningún caso medido (ψ0 de −0,1 a 0,3 con ν = 0,15; ψ0 = 0,05 y 0,22 con ν = 0,49), pero
  si pasara la curva sería falsa sin aviso.
- Los motivos de error del núcleo salen en inglés dentro de la nota en
  español («Sin dibujar: UTC (sin simular: the simulation did not
  converge …)»); es lo mismo que con los demás errores de simulación de
  la spec 013.

Veredicto: **completa**; se mueve a `spec/completed/`.
