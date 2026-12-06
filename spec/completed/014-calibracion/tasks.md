# Tasks 014 — Calibración

- [x] Opciones verificadas en el programa de referencia (documento 07 §4) y en el manual del programa de referencia antiguo
- [x] core/calibration.py: puntos de varios estados, 4 tipos de resistencia,
      lab / macizo, 3 algoritmos, error absoluto/relativo, límites físicos
- [x] Caso de verificación del programa de referencia (con y sin el punto excluido)
- [x] gui/calibration_dialog.py con vista previa; menú Calibrate
- [x] Material calibrado nuevo; el original no cambia
- [x] tests/test_calibration.py; suite en verde; commit y push
- [x] Prediction Interval; material de solo lectura; GHB por mb, s, a: pasan a
      la **spec 041** (2026-12-06, decisión de la propietaria; mb, s, a ya es
      posible desde la spec 028)

## Validación (2026-12-06)

Suite entera: Failed: 0. Criterio → test → resultado:

| Criterio | Test | Resultado |
|---|---|---|
| MC contra dos estados con ruido: parámetros entre los de ambos, error global | `test_calibration.py::test_two_states_give_parameters_in_between` | ✓ |
| El original no cambia; el calibrado aparece en el árbol | `test_calibration_dialog_creates_material` | ✓ |
| Caso de verificación del programa de referencia (con el punto excluido: c = 10,4788 kPa, φ = 34,9894°) | `test_reference_case_with_excluded_point`, `test_states.py::test_exclude_reproduces_the_reference_calibration` | ✓ |
| Con los 4 puntos (óptimo acotado c = 0; la diferencia con el programa de referencia está documentada) | `test_reference_case_all_points_bounded` | ✓ |
| GHB laboratorio/macizo, corte directo, error relativo | `test_hoek_brown_lab_and_rock_mass`, `test_direct_shear_models`, `test_relative_error_and_validation` | ✓ |

Veredicto: **completa**. Lo pendiente pasa a la spec 041; se mueve a
`spec/completed/`.
