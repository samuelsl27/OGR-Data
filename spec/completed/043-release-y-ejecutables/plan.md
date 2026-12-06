# Plan 043 — Release v0.1.0 y ejecutables

| Decisión | Alternativa descartada | RF |
|---|---|---|
| **PyInstaller en modo carpeta** (`onedir`), un `.spec` versionado en `packaging/`, con los datos de `ogr_data/data` y los iconos como `datas` (las rutas ya se leen con `importlib.resources` y `Path(__file__)`, que funcionan congelados) | `onefile`: se descomprime en una carpeta temporal en cada arranque (lento con Qt) y deja las bibliotecas LGPL dentro de un solo binario, menos claro de reemplazar. Nuitka: compila más lento y la suite (OGR FEM2D) ya usa PyInstaller | RF-4, RF-5, RF-8 |
| PyInstaller como herramienta: un extra `build` en `pyproject.toml` (`pyinstaller>=6`), que no instala quien usa el programa | Instalarlo a mano en cada máquina: la versión no queda escrita | RF-1 |
| **Autocomprobación en el propio programa**: `ogr-data --self-test INFORME.json`. Aísla los ajustes en una carpeta temporal (`isolate_for_tests`), resuelve el caso de ORMAS de `tests/test_hoek_brown.py` con el núcleo, carga todas las tablas de `ogr_data/data`, abre y cierra `MainWindow` sin pantalla y escribe el informe; sale con 0 o 1 | Comprobar el ejecutable solo con que arranque: no ve una tabla o un icono que falten en el paquete | RF-6, RF-7 |
| **GitHub Actions**, `.github/workflows/release.yml`, al subir una etiqueta `v*` (y a mano, sin publicar, con `workflow_dispatch`): (1) `check`: la etiqueta es `v` + la versión de `pyproject.toml` y de `ogr_data.__version__`; (2) `test`: la suite en `windows-latest`, `macos-15` y `ubuntu-latest`, Python 3.11, `QT_QPA_PLATFORM=offscreen`; (3) `freeze`: en los tres, PyInstaller, autocomprobación del ejecutable fuera del árbol de fuentes y empaquetado; (4) `release`: `gh release create` con las notas de `docs/changelog/CHANGELOG_vX.Y.Z.md` y los tres archivos | Compilar en este PC: no se puede compilar para macOS ni Linux desde Windows. Una release a mano: no repetible | RF-1, RF-2, RF-3, RF-7 |
| Acciones `actions/checkout@v7` y `actions/setup-python@v7`, como OGR Slip2D y OGR FEM2D (las v4/v5 usan Node 20, ya retirado de los runners) | — | RF-1 |
| Linux: las bibliotecas del sistema que Qt necesita (`libegl1`, `libxkbcommon-x11-0`, `libxcb-*`…), la misma lista que el workflow de OGR FEM2D | — | RF-3, RF-7 |
| Icono: `.ico` existente en Windows; en macOS el `.icns` se genera en el runner con `iconutil` a partir de los PNG de la spec 036; en Linux, el PNG de 256 junto al ejecutable | Añadir Pillow para que PyInstaller convierta: una herramienta más | RF-5 |
| Empaquetado: Windows `OGR-Data-0.1.0-windows-x64.zip`; macOS `OGR-Data-0.1.0-macos-arm64.dmg` (`hdiutil`); Linux `OGR-Data-0.1.0-linux-x86_64.tar.gz` | — | RF-4 |
| Avisos: `LICENSE`, `THIRD-PARTY-NOTICES.md` (bibliotecas, licencias y dónde está su código; Qt/PySide6 LGPL-3 van como bibliotecas compartidas reemplazables) y un `LEEME.txt`/`README.txt` con el enlace al código de la etiqueta | Solo `LICENSE`: la LGPL pide avisar de las bibliotecas | RF-8 |
| Notas en `docs/changelog/CHANGELOG_v0.1.0.md` (la convención de OGR FEM2D) y sección «Download / Descargas» en `README.md` y `README.es.md`; `CITATION.cff` con la fecha de la release | Un `CHANGELOG.md` único: la suite usa uno por versión | RF-9 |

## Riesgos

- La suite **nunca se ha ejecutado en macOS ni en Linux**. Si falla allí
  por algo del sistema (rutas, fuentes, Qt), se informa antes de tocar
  nada (regla 6) y la release espera.
- El tamaño de cada archivo rondará los 150–250 MB (Qt, SciPy, Matplotlib).
  Se excluyen los módulos de Qt que el programa no usa (WebEngine, 3D,
  Multimedia…) y se mide.

## Tests

- `tests/test_spec_043.py`: la autocomprobación pasa desde el código
  fuente y falla con código 1 si se rompe un dato (una tabla que falta);
  la etiqueta coincide con las dos versiones; el `.spec` de PyInstaller
  incluye todos los patrones de `package-data` de `pyproject.toml` (que
  ningún archivo de datos se quede fuera del ejecutable).
- El ejecutable real se prueba en el workflow (RF-7) y a mano en Windows.
