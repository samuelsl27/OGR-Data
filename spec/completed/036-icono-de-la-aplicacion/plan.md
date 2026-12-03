# Plan 036 — Icono de la aplicación

## Decisiones

1. **Un módulo `gui/app_icon.py`** con `app_icon()` y
   `set_windows_app_id()` — RF-2, RF-3, RF-4.
   Descartado: construir el icono en `__main__.py`; la ventana creada por
   un script o por los tests se quedaría sin él.
2. **El icono desde todos los PNG, uno por tamaño** (`QIcon.addFile`
   con su tamaño) — RF-2.
   Descartado: cargar el SVG maestro y dejar que Qt lo escale; a 16–32 px
   pierde los másteres ajustados a píxel y sale borroso.
3. **Archivos en `ogr_data/gui/icons/app/`**, junto a los demás iconos del
   paquete, y en `package-data` de `pyproject.toml` — RF-1.
   Descartado: leerlos de la carpeta de la suite; un programa instalado no
   la tiene.
4. **`QApplication.setWindowIcon` en `__main__` y
   `MainWindow.setWindowIcon` en su constructor** — RF-3. Los diálogos
   heredan el de la aplicación; la ventana lleva el suyo para cuando no
   hay `__main__`.
5. **`SetCurrentProcessExplicitAppUserModelID` por `ctypes`, antes de
   crear la aplicación** — RF-4. Es la forma documentada de Windows de
   separar un proceso `python.exe` en la barra de tareas; sin paquete
   nuevo. Un fallo devuelve `False` y no detiene el arranque.
   Descartado: `pywin32` (dependencia nueva).
6. **`*.ico binary` en `.gitattributes`**, como ya están los PNG.

## Tests (`tests/test_spec_036.py`)

- Archivos: cada PNG existe y mide lo que dice su nombre; el `.ico` tiene
  varias imágenes; el SVG es SVG; `pyproject.toml` los empaqueta — RF-1.
- A 16, 24 y 32 px el icono dibuja exactamente su máster (comprobado que
  el mismo test falla con un icono hecho solo del PNG de 256) — RF-2.
- La ventana principal tiene icono sin pasar por `__main__` — RF-3.
- `__main__` fija el icono de la aplicación y la identidad de Windows
  antes de crear `QApplication`; `set_windows_app_id()` es `True` en
  Windows y `False` fuera — RF-3, RF-4.
