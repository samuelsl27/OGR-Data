# Tareas 036 — Icono de la aplicación

Spec pequeña, hecha de una vez a petición de la propietaria
(2026-12-03), junto con el README y la portada del repositorio en GitHub.

- [x] **T1** Copiar el juego de iconos de OGR Data de la suite
  (`Web/desarrollo/iconos/png/ogr-data/`, `ico/`, `svg/`) a
  `ogr_data/gui/icons/app/` y declararlo en `package-data`; `*.ico` como
  binario en `.gitattributes` — RF-1
  - Hecho cuando: `test_icon_files_are_the_suite_set` y
    `test_icon_files_are_packaged` en verde.
- [x] **T2** `gui/app_icon.py` (`app_icon()`, `set_windows_app_id()`),
  usado en `__main__` y en el constructor de `MainWindow` — RF-2, RF-3,
  RF-4
  - Hecho cuando: `test_small_sizes_use_their_own_masters`,
    `test_main_window_has_the_icon` y
    `test_main_sets_the_application_icon_and_taskbar_id` en verde.

## Validación (2026-12-03)

| RF | Test | Resultado |
|---|---|---|
| RF-1 | `test_icon_files_are_the_suite_set`, `test_icon_files_are_packaged` | verde |
| RF-2 | `test_small_sizes_use_their_own_masters` (falla con un icono hecho solo del PNG de 256, comprobado) | verde |
| RF-3 | `test_main_window_has_the_icon`, `test_main_sets_the_application_icon_and_taskbar_id` | verde |
| RF-4 | `test_main_sets_the_application_icon_and_taskbar_id` | verde |

Demostración manual: `pythonw -m ogr_data` en Windows 11 (escala 150 %)
muestra el icono en la barra de título, a su tamaño de 24 px sin
emborronar. La barra de tareas estaba oculta en la captura; queda por
mirarla a ojo.

Suite entera (2026-12-03): 448 tests, `Failed: 0` en paralelo con 15
procesos (56 s) y otra vez con `-j 8` (1 min 02 s). Dos corridas
intermedias con el procesador ocupado por otros procesos (13–15
procesos) dieron 446/2: `test_spec_031::test_window_computed_sig3max` y
`test_spec_032::test_window_groups_update_fast`, los dos con un límite
de 0,4 s (0,436 s medido); aislados pasan 3 de 3 cada uno. Anomalía
anterior a esta spec, anotada aquí y sin tocar: los límites de tiempo
fallan con la máquina cargada.

Veredicto: **completa**.
