# Tasks 021 — Estados y rutas fieles al programa de referencia

- [x] Verificación en la interfaz del programa de referencia (Claude Desktop): documento 07
- [x] spec.md, plan.md, tasks.md
- [x] core/states.py: tipos, columnas, semántica verificada, migración 012
- [x] Diálogos con columnas/campos por combinación (PointTable.reconfigure)
- [x] Dibujo: una tabla por estado, excluidos fuera, estado General
- [x] tests/test_states.py con los números del programa de referencia (incl. Exclude ↔ ajuste 006)
- [x] Suite en verde; commit y push
- [x] Variables de eje seleccionables en Stress Path Graphs: pasan a la
      **spec 042** (2026-12-06; la 016 ya está cerrada)

## Validación (2026-12-06)

Suite entera: Failed: 0. Criterio → test → resultado:

| Criterio | Test | Resultado |
|---|---|---|
| Cada combinación muestra los campos y columnas de la tabla verificada | `test_states.py::test_failure_state_types_and_columns`, `test_path_columns_match_the_reference`, `test_stress_paths_dialog_and_plot` | ✓ |
| Números de la verificación (TX_Axial K1/K0,5, σ'h0 150, no drenado con u, UX_Volumetric) | `test_triaxial_axial_matches_the_reference_numbers`, `test_uniaxial_strains_and_shear_points` | ✓ |
| Exclude: c = 10,4788 kPa, φ = 34,9894° con el ajuste de la 006 | `test_exclude_reproduces_the_reference_calibration` | ✓ |
| Ficheros de la 012: residual → estado propio, Compression/Extension → Lateral, General → Uniaxial | `test_legacy_residual_points_become_a_state`, `test_defaults_and_legacy_values` | ✓ |
| Configuraciones no verificadas no se dibujan | `test_unverified_configurations_are_not_drawn` | ✓ |

Veredicto: **completa**. Las variables de eje pasan a la spec 042; se mueve
a `spec/completed/`.
