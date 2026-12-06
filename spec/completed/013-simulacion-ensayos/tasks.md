# Tasks 013 — Simulación de ensayos

## 13a

- [x] `core/simulation.py`: ensayo, rigidez lineal isótropa, resistencia MC/HB/GHB pico y residual
- [x] Return mapping multisuperficie en tensiones principales (aristas y vértice) con potencial no asociado
- [x] Control mixto: uniaxial, triaxial y biaxial; drenado y no drenado; compresión y extensión; cíclico básico
- [x] `Material.stiffness` y `Material.test_simulations` en `.ogrdata` (claves opcionales); plantilla de suelo con Test 1
- [x] Menús Tests / Compute, diálogo Define Test Simulations, hijos en el árbol, grupo Stiffness con botón Erm
- [x] Curvas simuladas en Stress Path Graphs y ruta σ'3–σ'1 en Strength Graphs; caché por entradas
- [x] Sección Defined Test Simulations del informe (spec 015)
- [x] Tests contra soluciones cerradas (criterio de aceptación: meseta triaxial CD MC al 1 %)
- [x] Roadmap; suite en verde; commit

## 13b

- [x] Leer los manuales del programa de elementos finitos de referencia y del programa de referencia (DP, CC/MCC, SH, MC, HB) desde las páginas renderizadas
- [x] Motor en tensores con retorno espectral; superficies genéricas y conjunto activo robusto
- [x] Corte a tracción (pico/residual) en MC, DP y Softening-Hardening
- [x] Drucker-Prager (frágil, no asociado); corregir el signo de qφ en su envolvente (spec 002)
- [x] Cam-Clay y Modified Cam-Clay (elasticidad no lineal, OCR, endurecimiento, vértice de CC)
- [x] Softening-Hardening, mecanismo desviador hiperbólico con las dos opciones de dilatancia
- [x] Simple Shear (drenado / no drenado)
- [x] Verificación: soluciones cerradas, integración de referencia MCC, ejemplos de los manuales (comparación documentada)
- [x] Plan, roadmap; suite en verde; commit
- [x] NorSand (FLAC3D + Nova, contrastado con el tutorial del programa de referencia)
- [x] General Test (trayectoria proporcional, diseño propio documentado)
- [x] Softening-Hardening: casquete vertical / elíptico y endurecimiento tabular (cono y casquete)
- [x] Campos reales del diálogo de ensayos: Initial Effective Lateral Stress / K0
- [x] Cam-Clay: N o Γ, OCR o Po, G constante o ν constante (tutorial MCC)
- [x] Cap Softening de NorSand: pasa a la **spec 040** (2026-12-06). La
      formulación sí está publicada (Jefferies, Shuttle y Been 2015, Tabla 1:
      interruptor S de la regla de endurecimiento); falta una referencia
      numérica para validarla. Hasta entonces el campo sigue marcado como sin
      uso (spec 026)

## 13c

- [x] Panel Animation: material - ensayo, boceto de la probeta, deslizador, Play / Pause
- [x] Punto actual en las cuatro gráficas y superficie de fluencia del paso en q-p
- [x] Carga cíclica: casilla Cyclic Loading Cycles (el programa de referencia no tiene modelos cíclicos aparte)
- [x] Tests; suite en verde; commit

## Validación (2026-12-06)

Suite entera: Failed: 0. Criterio → test → resultado:

| Criterio | Test | Resultado |
|---|---|---|
| 13a: triaxial CD sobre MC, meseta en el q_f analítico (1 %) | `test_simulation.py::test_triaxial_cd_mohr_coulomb_plateau`, `test_mohr_coulomb_other_tests_against_closed_forms` | ✓ |
| 13b: comparación documentada con los manuales y tutoriales | `test_simulation_13b.py` (DP, MCC, Cam-Clay, Softening-Hardening, Simple Shear), `test_simulation_13c.py::test_norsand_fraser_river_tutorial`, `test_cam_clay_reference_options_and_tutorial` | ✓ (NorSand ≈ 10 % por debajo al final del tutorial, documentado en el plan) |
| 13c: animación y carga cíclica | `test_simulation_13c.py::test_yield_surface_for_animation`, `test_window_stiffness_tables_and_animation`, `test_simulation.py::test_dilatancy_brittle_and_cyclic` | ✓ |
| Persistencia y ventana | `test_simulation.py::test_project_round_trip_and_templates`, `test_window_tests_dialog_compute_and_graphs` | ✓ |

Veredicto: **completa**. El único pendiente (Cap Softening) pasa a la spec
040; se mueve a `spec/completed/`.
