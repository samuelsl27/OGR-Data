# Tareas 044 — Instaladores de Windows (.exe y .msi)

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. La propietaria pidió el
2026-12-07 hacerlas todas seguidas.

- [x] **T1** El programa abre el proyecto de su línea de órdenes — RF-7, RF-8
  - Hecho cuando: `test_spec_044` cubre `project_argument` y la ventana
    con un proyecto válido, uno que no existe y uno dañado; el aviso nuevo
    pasa por `tr()` con su español; suite en verde.
- [x] **T2** Guion de Inno Setup y su compilación desde `build.py` — RF-1, RF-2, RF-3, RF-4, RF-5, RF-6, RF-9, RF-10, RF-14
  - Hecho cuando: los tests del guion pasan y `build.py --installers-only`
    deja `OGR-Data-<v>-windows-x64-setup.exe` en `build/release`.
- [x] **T3** Transformación de idioma del `.msi` con `msi.dll` — RF-3
  - Hecho cuando: el test de ida y vuelta sobre dos MSI mínimos pasa en
    este PC (y se salta con su motivo fuera de Windows).
- [x] **T4** Paquete WiX y su compilación desde `build.py` — RF-1, RF-2, RF-3, RF-4, RF-5, RF-6, RF-9, RF-10, RF-12, RF-14
  - Hecho cuando: los tests del `.wxs` y las `.wxl` pasan y
    `build.py --installers-only` deja también
    `OGR-Data-<v>-windows-x64.msi`, con la transformación española.
- [x] **T5** `check_installers.py` y su paso por los dos instaladores en este PC (modo usuario) — RF-13, RF-2, RF-4, RF-6, RF-9, RF-10, RF-11, RF-12
  - Hecho cuando: el script instala, autocomprueba, verifica el vínculo,
    rechaza la versión antigua y desinstala sin restos los dos
    instaladores; el registro de `msiexec` muestra el español.
- [x] **T6** Workflow de release — RF-1, RF-13
  - Hecho cuando: `release.yml` instala las herramientas, compila,
    comprueba en los dos modos y sube los tres archivos de Windows;
    validado en GitHub Actions con una ejecución manual sin publicar
    (necesita push, con OK de la propietaria).
  - Hecho (2026-12-07): ejecución manual 47802976696 sobre `5b16960`, todo
    en verde. En `windows-latest` (Windows en inglés, administrador),
    `check_installers.py --scope machine` y `--scope user` pasan con los
    dos instaladores: `C:\Program Files\OGR Data` y
    `%LOCALAPPDATA%\Programs\OGR Data`, tipo de archivo «OGR Data
    project», `ProductLanguage = 1033`, doble clic que abre el proyecto,
    actualización a 0.1.2 con una sola entrada, rechazo de la vuelta atrás
    (1603 y 1) y desinstalación sin restos. El artefacto de Windows lleva
    los tres archivos (253 MB).
- [x] **T7** Documentación: README del paquete, avisos de terceros y los dos README — RF-14, U15
  - Hecho cuando: dicen cómo instalar y desinstalar, el aviso de
    SmartScreen y que se use el `.exe` o el `.msi`, no los dos.
- [x] **T8** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test o comprobación en verde, la lista
    UX de la spec está marcada y la suite entera pasa.
  - Validación (2026-12-07): suite `Passed: 627  Failed: 0`. «Comprobación»
    es `packaging/check_installers.py`: en este PC (Windows en español,
    modo usuario) y en GitHub Actions (Windows en inglés, los dos modos).

    | RF | Test o comprobación | Resultado |
    |---|---|---|
    | RF-1 | `test_installer_names`, `test_missing_tool_says_what_to_install`; ejecución 47802976696 (tres archivos de Windows) | ✅ |
    | RF-2 | `test_inno_install_mode_dialog`, `test_msi_install_mode`; capturas de los dos asistentes; comprobación en los dos modos | ✅ |
    | RF-3 | `test_inno_language_follows_windows`, `test_msi_texts_in_both_languages`, `test_spanish_lcids`, `test_language_transform_round_trip`; comprobación: español aquí (`ProductLanguage = 3082`), inglés en la CI (1033) | ✅ |
    | RF-4 | `test_inno_shortcuts_and_licence`, `test_msi_shortcuts_association_and_licence`; comprobación (carpeta, menú Inicio, entrada con versión y autor) | ✅ |
    | RF-5 | los mismos tests (escritorio desmarcado / apagado); comprobación: sin acceso en el escritorio | ✅ |
    | RF-6 | `test_inno_ogrdata_association`, `test_msi_shortcuts_association_and_licence`; comprobación: doble clic por la asociación abre el programa instalado con el proyecto | ✅ |
    | RF-7 | `test_project_argument`, `test_open_from_command_line_opens_the_project`; comprobación (doble clic) | ✅ |
    | RF-8 | `test_open_from_command_line_missing_file`, `test_open_from_command_line_damaged_file`, `test_missing_file_message_is_translated` | ✅ |
    | RF-9 | `test_inno_upgrade_and_downgrade`, `test_msi_upgrade_and_downgrade`; comprobación (`.exe` sobre sí mismo, `.msi` a 0.1.2: una entrada) | ✅ |
    | RF-10 | los mismos tests; comprobación: rechazo con su mensaje (registros de Inno y `msiexec`) | ✅ |
    | RF-11 | `test_msi_shortcuts_association_and_licence` (ninguna clave de los ajustes); comprobación: sin restos y ajustes intactos | ✅ |
    | RF-12 | `test_inno_install_mode_dialog`, `test_msi_install_mode`; comprobación `--scope machine` sin parámetros de modo | ✅ |
    | RF-13 | `packaging/check_installers.py` en `release.yml`, en verde | ✅ |
    | RF-14 | `test_inno_shortcuts_and_licence`, `test_licence_rtf`; captura de la licencia del `.msi`; comprobación de los tres documentos instalados | ✅ |
