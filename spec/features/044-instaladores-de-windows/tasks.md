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
- [ ] **T6** Workflow de release — RF-1, RF-13
  - Hecho cuando: `release.yml` instala las herramientas, compila,
    comprueba en los dos modos y sube los tres archivos de Windows;
    validado en GitHub Actions con una ejecución manual sin publicar
    (necesita push, con OK de la propietaria).
  - Estado (2026-12-07): `release.yml` escrito; falta la ejecución en
    GitHub Actions, que es la única prueba de la instalación para todos
    los usuarios y del asistente con Windows en inglés.
- [x] **T7** Documentación: README del paquete, avisos de terceros y los dos README — RF-14, U15
  - Hecho cuando: dicen cómo instalar y desinstalar, el aviso de
    SmartScreen y que se use el `.exe` o el `.msi`, no los dos.
- [ ] **T8** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test o comprobación en verde, la lista
    UX de la spec está marcada y la suite entera pasa.
