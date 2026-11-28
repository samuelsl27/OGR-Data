# Tareas 031 — Rango de tensiones por aplicación: General, Túnel y Talud a la vista

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_031.py`.

- [x] **T1** Anotar el modo «general» en la spec 011 (cambio posterior del
  formato `.ogrdata`, sin tocar sus RF) — RF-18
  - Hecho cuando: la spec 011 dice que `application.mode` admite
    «general», cómo leen los ficheros antiguos y qué hace una versión
    anterior con un fichero nuevo; `test_spec_027` en verde.
- [x] **T2** Núcleo, reglas: modos y su orden, familia Hoek-Brown definida
  una vez, motivo de no disponible, regla del cambio de criterio,
  problemas de γ/H no positivos; `HB_FAMILY` y `APPLICATION_MODES`
  reutilizados — RF-1, RF-2, RF-3, RF-12, RF-13, RF-16
  - Hecho cuando: `test_modes_and_availability`,
    `test_criterion_change_rule` (Hoek-Brown en Túnel → Mohr-Coulomb da
    «custom» + cambio; Mohr-Coulomb → Hoek-Brown sigue en «custom») y
    `test_unit_weight_and_depth_problems` en verde, sin Qt.
- [x] **T3** Núcleo, cálculo: `sig3max_general` (σci/4), «general» en
  `application_sig3max`, sin σ3max si las entradas no son válidas (γ/H ≤ 0
  o `ghb_problems`), y `apply_application(material)` llevado desde la API
  — RF-4, RF-7, RF-16, RF-17
  - Hecho cuando: `test_general_matches_ormas` (σ3max 7,5 MPa, c 1,4941
    MPa, φ 30,52°, ±0,5 %), `test_tunnel_slope_with_kn_m3` (casos de la
    spec 009 con 26 kN/m³) y `test_invalid_inputs_keep_no_sig3max` en
    verde; los tests de `test_application.py` del núcleo, sin tocar, en
    verde.
- [x] **T4** Núcleo, materiales nuevos y fichero: plantilla de roca y
  registro de la base de datos en «general» con σ3max = σci/4; «material»,
  «soil», USCS, calibración y `.roc` en «custom»; ida y vuelta de
  «general» en `.ogrdata` — RF-14, RF-18
  - Hecho cuando: `test_new_hoek_brown_material_starts_general`,
    `test_other_new_materials_stay_custom` y
    `test_general_round_trip_and_old_files` en verde. Antes de ajustar
    cualquier test existente que falle por el nuevo valor por defecto, se
    informa a la propietaria con su salida (regla 6).
- [x] **T5** API y MCP: la regla y `apply_application` del núcleo en
  `material_set`, `material_add` y `database_use`; «general» en
  `application_mode`, en el catálogo y en la guía del MCP — RF-14, RF-17,
  RF-19
  - Hecho cuando: `test_api_general_mode` (General por la API = mismo
    σ3max, c y φ que el núcleo; `sig3max_kpa` con «general» es
    `Conflict`; `material_add` de roca y `database_use` devuelven σ3max =
    σci/4; el catálogo lista los cuatro modos) en verde y `test_api.py`
    en verde.
- [x] **T6** Informe: etiqueta «General», γ en kN/m³, profundidad o
  altura junto a σ3max — RF-20
  - Hecho cuando: `test_report_application_rows` (General; Túnel con
    «26 kN/m3» y «50 m») en verde en inglés y en español.
- [x] **T7** Ventana, selector: cuatro opciones; con un criterio que no es
  Hoek-Brown, General/Túnel/Talud desactivadas con su tooltip y el motivo
  en el tooltip y la descripción accesible del desplegable — RF-1, RF-2,
  RF-3
  - Hecho cuando: `test_window_selector_availability` (Mohr-Coulomb: 3
    desactivadas con motivo; Hoek-Brown y Hoek-Brown generalizado: 4
    activas) en verde.
- [x] **T8** Ventana, σ3max calculado y campos: σ3max en solo lectura
  con etiqueta visible y línea de origen; General recalcula con σci; γ en
  kN/m³ (0–1000, 26 por defecto); Personalizado editable conservando el
  valor; se actualiza `test_application_window_offscreen` (γ = 30 kN/m³,
  etiqueta visible) — RF-4, RF-5, RF-6, RF-8, RF-9, RF-10, RF-11, RF-15
  - Hecho cuando: `test_window_computed_sig3max` (General, Túnel y Talud:
    solo lectura, etiqueta, origen correcto, valores de la validación con
    γ = 26 kN/m³; vuelta a Personalizado editable con el mismo valor;
    cambiar σci en General redibuja en < 400 ms) y
    `test_application_window_offscreen` actualizado en verde.
- [x] **T9** Ventana, cambio de criterio y errores: aviso en la barra de
  estado solo por acción del usuario, un único paso de deshacer con el
  cambio de criterio; nota bajo γ o H ≤ 0 sin tocar σ3max — RF-12, RF-13,
  RF-16
  - Hecho cuando: `test_window_criterion_change_to_custom` (aviso con el
    valor; Ctrl+Z devuelve Túnel con γ y H; sin aviso al cargar, deshacer
    o rehacer) y `test_window_unit_weight_depth_notes` en verde.
- [x] **T10** Textos en español y tooltips de γ, H y σ3max (definición,
  unidad, fuente) — RF-2, RF-9, RF-12, RF-16 (idioma)
  - Hecho cuando: `test_i18n.py` en verde y `test_window_in_spanish`
    (rótulos «General», «Túnel», «Talud», «Peso específico», línea
    «Calculado: …» y aviso de RF-12 en español) en verde.
- [x] **T11** Validación final — todos los RF
  - Hecho cuando:
    - tabla RF → test → resultado con los tres casos de ORMAS;
    - regla 7: cada modo mueve σ3max, c y φ (test);
    - lista UX de la spec marcada;
    - capturas EN/ES en claro y oscuro (Mohr-Coulomb con opciones
      desactivadas; Hoek-Brown generalizado en General y en Túnel);
    - suite entera con `Failed: 0`;
    - roadmap marcado y carpeta movida a `spec/completed/`.

Cobertura: los 20 RF aparecen en alguna tarea.

- RF-1–3: T2, T7
- RF-4: T3, T8
- RF-5: T8
- RF-6: T8
- RF-7: T3
- RF-8: T8
- RF-9–11: T8
- RF-12–13: T2, T9
- RF-14: T4, T5
- RF-15: T8
- RF-16: T2, T3, T9
- RF-17: T3, T5
- RF-18: T1, T4
- RF-19: T5
- RF-20: T6

## Validación (2026-11-29)

Suite entera: **333 tests, 0 fallos** (19 de ellos en
`tests/test_spec_031.py`). La suite tardó unos 11 minutos en el PC de
desarrollo; `AGENTS.md` anota entre 2 y 3 (2026-11-24, 274 tests).

| RF | Test | Referencia | Resultado |
|---|---|---|---|
| RF-1 | `test_modes_and_availability`, `test_window_selector_availability` | — | ok |
| RF-2 | `test_modes_and_availability`, `test_window_selector_availability`, `test_window_in_spanish` | — | ok |
| RF-3 | `test_modes_and_availability`, `test_window_selector_availability` | — | ok |
| RF-4 | `test_general_matches_ormas`, `test_window_computed_sig3max` | ORMAS V2.0, σ3max 7,5 MPa: c 1,4941 MPa, φ 30,52° (±0,5 %) | ok |
| RF-5 | `test_window_computed_sig3max` (σci 40 MPa → 10 MPa, < 400 ms) | — | ok |
| RF-6 | `test_window_computed_sig3max` | — | ok |
| RF-7 | `test_tunnel_slope_with_kn_m3`, `test_window_computed_sig3max`, `test_application.py` (spec 009, sin tocar) | ORMAS V2.0: túnel 0,6642 MPa, c 0,3669, φ 49,98°; talud 1,0610 MPa, c 0,4608, φ 46,50° | ok |
| RF-8 | `test_window_computed_sig3max`, `test_window_unit_weight_round_trip_is_exact` | — | ok |
| RF-9 | `test_window_computed_sig3max`, `test_window_in_spanish` | — | ok |
| RF-10 | `test_window_computed_sig3max`, `test_application_window_offscreen` | — | ok |
| RF-11 | `test_window_computed_sig3max` | — | ok |
| RF-12 | `test_criterion_change_rule`, `test_api_general_mode`, `test_window_criterion_change_to_custom` | — | ok |
| RF-13 | `test_criterion_change_rule`, `test_window_criterion_change_to_custom` | — | ok |
| RF-14 | `test_new_hoek_brown_material_starts_general`, `test_other_new_materials_stay_custom`, `test_api_general_mode` | — | ok |
| RF-15 | `test_new_hoek_brown_material_starts_general`, `test_window_computed_sig3max` | ORMAS V2.0 (0,026 MN/m³, 50 m) | ok |
| RF-16 | `test_unit_weight_and_depth_problems`, `test_invalid_inputs_keep_no_sig3max`, `test_window_unit_weight_depth_notes` | — | ok |
| RF-17 | `test_api_general_mode`, `test_invalid_inputs_keep_no_sig3max` (`apply_application` en el núcleo) | — | ok |
| RF-18 | `test_general_round_trip_and_old_files`; nota en la spec 011 (T1) | — | ok |
| RF-19 | `test_api_general_mode`, `test_mcp_offers_general` | — | ok |
| RF-20 | `test_report_application_rows` (EN/ES y documento entero sin MN/m3) | — | ok |

Regla 7: `test_every_mode_moves_the_number` (cada modo, γ y H mueven
σ3max, c y φ).

Capturas a 1366×768 en EN/ES y claro/oscuro (Mohr-Coulomb, Hoek-Brown
generalizado en General y en Túnel, vuelta a Mohr-Coulomb con el aviso):
revisadas.

Hallazgo en la validación (corregido en T11, con test): con
`NoButtons`, la hoja de estilo de los campos numéricos de los temas (spec
029) encoge el texto del campo a 1 px y el valor desaparece. Pasaba con
σ3max calculado (T8). Ahora σ3max queda en solo lectura con las flechas
inertes, y `test_window_computed_sig3max` comprueba que el texto se ve.
**Afecta a la spec 033** (campos del panel sin flechas): su plan tendrá
que dar a la hoja de estilo una regla para los campos sin botones.

Los tests que cambiaron sin ser de validación:

- `test_application.py::test_application_window_offscreen`: γ en kN/m³
  y etiqueta visible.
- `test_i18n.py`: «General» en `SAME_WORDS`; los motivos de
  `core.application` en las etiquetas del registro.
