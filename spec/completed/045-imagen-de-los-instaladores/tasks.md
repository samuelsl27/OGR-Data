# Tareas 045 — Imagen de OGR Data en los asistentes de instalación

En orden. La propietaria pidió el cambio directamente el 2026-12-07.

- [x] **T1** `branding.py`: las imágenes desde el icono — RF-1, RF-2, RF-3, RF-4
  - Hecho cuando: `test_spec_045` comprueba tamaños, posición del icono,
    zona libre para el texto y fondo; suite en verde.
- [x] **T2** Los dos instaladores las usan — RF-1, RF-2, RF-4
  - Hecho cuando: los tests del `.iss` y del `.wxs` pasan y
    `build.py --installers-only` compila los dos con las imágenes.
- [x] **T3** Validación — todos los RF
  - Hecho cuando: capturas de los dos asistentes con el icono y textos
    enteros, `check_installers.py --scope user` en verde y la suite
    entera pasa.
  - Validación (2026-12-07): suite `Passed: 632  Failed: 0`;
    `check_installers.py --scope user` en verde con los dos instaladores
    de la 0.1.2 nuevos. Capturas en este PC (Windows en español): el `.msi`
    con el icono en la franja de «Ámbito de la instalación» y en la página
    lateral de «Se interrumpió el Asistente»; el `.exe` con el icono en la
    franja de «Acuerdo de Licencia» y en la página lateral de «Completando
    la instalación» (instalación real para el usuario actual, desinstalada
    después). Los textos se leen enteros.

    | RF | Test o comprobación | Resultado |
    |---|---|---|
    | RF-1 | `test_msi_banner`, `test_inno_images_at_every_scale`, `test_installers_use_the_images`; capturas de las franjas | ✅ |
    | RF-2 | `test_msi_dialog`, `test_inno_images_at_every_scale`; capturas de las páginas laterales | ✅ |
    | RF-3 | `test_images_come_from_the_icon` (ninguna imagen versionada; dibujadas desde el PNG de la spec 036) | ✅ |
    | RF-4 | `test_inno_images_at_every_scale` (cinco escalas de cada imagen) | ✅ |
