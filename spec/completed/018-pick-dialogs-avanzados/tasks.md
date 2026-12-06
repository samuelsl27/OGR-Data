# Tasks 018 — Pick dialogs avanzados

- [x] Buscar y descargar fuentes oficiales: FHWA-TS-89-045 (φb, grados S1–S5) y UFC 3-220-01N (Tabla 8-3.1)
- [x] Transcribir desde las imágenes de las páginas (JSON con fuente y notas)
- [x] `core/barton.py`: ecs. 5–7 de Hoek PRE 2023 y c/φ por grupo USCS
- [x] Diálogos φr, JRC, JCS y c/φ de suelos compactados; picks en el registro
- [x] `_pick` con varios campos a la vez
- [x] Clasificador USCS: valores numéricos y crear material Mohr-Coulomb
- [x] Tests; suite en verde; commit y push
- [x] Perfiles de JRC de Barton y Choubey 1977: **descartados** (2026-12-06,
      decisión de la propietaria): figura con copyright y sin fuente libre; el
      diálogo pide JRC0 y remite a la figura del libro
- [x] SP, que no figura en la Tabla 8-3.1: fila de la antecesora NAVFAC DM-7.2
      (1982), Tabla 1, p. 7.2-39 (c = 0, φ' = 37°), leída en la imagen de la
      página; cita por fila en el núcleo, la ventana y la API
      (`test_barton.py`, `test_api.py`); suite en verde (2026-12-06)

## Validación (2026-12-06)

Suite entera: Failed: 0. Criterio → test → resultado:

| Criterio | Test | Resultado |
|---|---|---|
| Cada tabla nueva con su fuente y un spot-check contra el documento | `test_barton.py::test_source_tables` (FHWA φb y S1–S5, UFC 3-220-01N, fila SP de NAVFAC DM-7.2) | ✓ |
| Ecuaciones de Barton-Bandis (Hoek PRE 2023, ecs. 5–7) | `test_barton_bandis_equations`, `test_phi_r_dialog`, `test_jrc_and_jcs_dialogs` | ✓ |
| El clasificador propone c y φ de la fuente y crea el material; los grupos sin datos lo dicen | `test_uscs_typical_strength`, `test_classifier_creates_material` (CL, SP; PT sin datos), `test_compacted_soil_dialog_and_window_pick`, `test_api.py::test_estimation_without_tests` | ✓ |
| Perfiles de JRC | — (descartados: sin fuente libre) | descartado |

Veredicto: **completa**; se mueve a `spec/completed/`.
