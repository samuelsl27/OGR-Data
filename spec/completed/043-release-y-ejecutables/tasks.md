# Tasks 043 — Release v0.1.0 y ejecutables

- [x] **T1** Autocomprobación `--self-test INFORME` (núcleo ORMAS, tablas,
      ventana sin pantalla, ajustes aislados) y `tests/test_spec_043.py`
      primero. RF-6. *Hecho cuando* pasa desde el código fuente, un dato
      roto da código 1 y la suite está en verde.
- [x] **T2** Extra `build` (PyInstaller, con OK previo de la propietaria),
      `packaging/ogr-data.spec` y `packaging/build.py` (compila, comprueba
      fuera del árbol y empaqueta), con el test de los `package-data`.
      RF-4, RF-5. *Hecho cuando* en este PC sale el `.zip` de Windows, su
      `OGR Data.exe` pasa la autocomprobación y se abre con su icono.
- [x] **T3** `LICENSE`, `THIRD-PARTY-NOTICES.md` y `README.txt` dentro de
      cada archivo. RF-8. *Hecho cuando* están en el `.zip` de T2.
- [x] **T4** `.github/workflows/release.yml` (check, test, freeze,
      release) y prueba con `workflow_dispatch` sin publicar. RF-1, RF-2,
      RF-3, RF-7. *Hecho cuando* los tres sistemas pasan suite y
      autocomprobación en GitHub Actions (o se informa de lo que falla).
- [x] **T4b** (cambio del 2026-12-06) Tests saltados y listados (RF-10,
      RF-11): `unittest.SkipTest` en el runner, `tests/_needs.py` y los tests
      que dependen de `../Referencias`, de las fuentes de Windows, del tamaño
      de pantalla o del tiempo; tolerancia de la meseta del triaxial (OK de
      la propietaria). *Hecho cuando* la suite pasa en los tres sistemas en
      GitHub Actions y aquí no salta nada.
- [x] **T5** `docs/changelog/CHANGELOG_v0.1.0.md`, descargas en los dos
      README, `CITATION.cff`, roadmap. RF-9. *Hecho cuando* la suite está
      en verde.
- [x] **T6** Etiqueta `v0.1.0`, push, release publicada; validación
      (lista UX, criterios de finalización). *Hecho cuando* la release
      existe con los tres archivos.

## Validación (2026-12-06)

Suite en este PC: Passed: 506, Failed: 0, sin saltados. En GitHub Actions
(etiqueta v0.1.0, run 47682177077): Windows 497 + 9 saltados, macOS 492 + 14,
Linux 494 + 12, Failed: 0 en los tres.

| RF | Evidencia | Resultado |
|---|---|---|
| RF-1 | La etiqueta `v0.1.0` creó la release con los tres archivos y las notas; `test_spec_043.py::test_release_workflow_gates` | ✓ |
| RF-2 | `test_tag_must_be_the_package_version`; job «tag is the package version» | ✓ |
| RF-3 | El job `freeze` necesita la suite de los tres sistemas (`test_release_workflow_gates`); la primera prueba falló y no publicó nada | ✓ |
| RF-4 | `test_archive_names_per_system`; zip (104 MB), dmg (79 MB), tar.gz (145 MB) | ✓ |
| RF-5 | `test_every_data_file_goes_into_the_package_and_the_executable`; icono del `.exe` comparado con el de la spec 036 | ✓ |
| RF-6 | `test_self_test_passes_from_source`, `test_self_test_fails_when_a_table_is_missing`, `test_command_line_self_test` | ✓ |
| RF-7 | Autocomprobación de cada ejecutable en su sistema (ORMAS, 17 tablas, 24 iconos, ventana) y del `.zip` descargado de la release | ✓ |
| RF-8 | LICENSE.txt, THIRD-PARTY-NOTICES.md y README.txt en el `.zip` publicado | ✓ |
| RF-9 | `docs/changelog/CHANGELOG_v0.1.0.md` como notas; sección de descargas en los dos README | ✓ |
| RF-10 | `test_skipped_tests_are_listed_not_passed`, `test_needs_helpers`; listas de saltados de la CI | ✓ |
| RF-11 | `test_needs_helpers`; los tres tests de tiempo saltados en la CI con su tiempo medido | ✓ |

Anomalías encontradas (abiertas, en las notas de la versión): en macOS y
Linux un desplegable del panel en su ancho mínimo queda 4–5 px corto (spec
029); en macOS la carta GSI se abre 3–4 px más ancha que su vista (spec
034). Corregida con OK: la tolerancia de la meseta del triaxial (spec 013).

Veredicto: **completa**; se mueve a `spec/completed/`.
