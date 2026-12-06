# Tasks 012 — Estados de fallo y rutas de tensión

- [x] Spec 012 (plan.md, tasks.md; spec.md sin cambios)
- [x] core/states.py: FailureState, StressPath, círculo de Mohr, ruta en
      σ1–σ3, parser de tablas y CSV
- [x] Material con estados y rutas (persistencia v2 aditiva, plantillas
      Rock/Soil, duplicar)
- [x] Diálogos Define Failure States / Define Stress Paths con tablas
      (cortar/copiar/pegar/insertar/borrar/importar/exportar)
- [x] Árbol con hijos, menús Failure States / Stress Paths, menú contextual
- [x] Dibujo: puntos y círculos de Mohr (como el programa de referencia antiguo),
      rutas como polilíneas, leyenda, export CSV
- [x] Diálogo de ajuste (006) con el parser común
- [x] tests/test_states.py; suite en verde; commit y push
- [x] Segunda iteración: fuentes guardadas (ayuda del programa de referencia, Machaček 2023,
      UTM); pestaña Stress Path Graphs; rutas en τ–σn; campos y defectos
      oficiales del programa de referencia en el diálogo de rutas
- [x] Verificación en el programa de referencia de columnas y semántica de Loading Direction:
      hecha en la spec 021 (documento 07, capturas 44–74), que rehízo estados y
      rutas con lo verificado

## Validación (2026-12-06)

Suite entera: Failed: 0. Criterio → test → resultado:

| Criterio | Test | Resultado |
|---|---|---|
| Crear/editar/borrar estados y rutas por material; round-trip | `test_states.py::test_templates_and_project_round_trip`, `test_failure_states_dialog_and_plot`, `test_stress_paths_dialog_and_plot`, `test_states_follow_material_selection_and_files` | ✓ |
| Puntos en las dos gráficas (σ1–σ3 y círculos de Mohr) | `test_mohr_circle_geometry`, `test_failure_states_dialog_and_plot` | ✓ |
| Importar/exportar CSV con el parseo de la 006 | `test_parse_rows_variants`, `test_official_example_csv_reads`, `test_csv_round_trip` | ✓ |
| Rutas como polilíneas en las gráficas principales | `test_stress_paths_dialog_and_plot` | ✓ |
| Tablas Peak/Residual (sustituidas por la 021: una tabla por estado) | `test_legacy_residual_points_become_a_state` (los ficheros de la 012 abren) | ✓ (cambiado por la 021) |

Veredicto: **completa**; se mueve a `spec/completed/`.
