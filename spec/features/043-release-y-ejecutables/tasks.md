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
- [ ] **T4b** (cambio del 2026-12-06) Tests saltados y listados (RF-10,
      RF-11): `unittest.SkipTest` en el runner, `tests/_needs.py` y los tests
      que dependen de `../Referencias`, de las fuentes de Windows, del tamaño
      de pantalla o del tiempo; tolerancia de la meseta del triaxial (OK de
      la propietaria). *Hecho cuando* la suite pasa en los tres sistemas en
      GitHub Actions y aquí no salta nada.
- [ ] **T5** `docs/changelog/CHANGELOG_v0.1.0.md`, descargas en los dos
      README, `CITATION.cff`, roadmap. RF-9. *Hecho cuando* la suite está
      en verde.
- [ ] **T6** Etiqueta `v0.1.0`, push, release publicada; validación
      (lista UX, criterios de finalización). *Hecho cuando* la release
      existe con los tres archivos.
