# Plan 045 — Imagen de OGR Data en los asistentes de instalación

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Imágenes generadas en cada compilación** por `packaging/windows/branding.py`, con `QImage` y `QPainter` de PySide6 (sin `QApplication`: solo se dibujan imágenes, sin texto), desde `ogr_data/gui/icons/app/ogr-data-256.png`, en `build/freeze/branding/` | BMP versionados: quedarían viejos si cambia el icono (RF-3). Pillow: solo llega como dependencia de Matplotlib, no del programa | RF-3 |
| **Franja superior**: fondo blanco, icono a la derecha con 5 px de margen. WiX `WixUIBannerBmp` de 493×58 (icono de 48 px); Inno `WizardSmallImageFile` cuadrada, de 55 a 138 px (100 % a 250 %), icono a todo el cuadro sobre blanco | Fondo de color en la franja: el texto negro de la página va encima en WiX | RF-1, RF-4 |
| **Imagen lateral**: franja izquierda de 164 px con fondo verde claro (el verde del icono, `#277A66`, al 12 % sobre blanco) y el icono centrado de 152 px (el dibujo del icono tiene márgenes transparentes anchos), con una línea del verde del icono en el borde derecho de la franja; el resto, blanco. WiX `WixUIDialogBmp` de 493×312 (el texto de la página va a la derecha de los 164 px); Inno `WizardImageFile` de 164×314 y sus escalas a 125, 150, 200 y 250 % | El icono sobre todo el ancho: taparía el texto de WiX | RF-2, RF-4 |
| Paso a las herramientas: `build.py` genera las imágenes antes de compilar; a Inno le pasa `/DWizardImages=` y `/DWizardSmallImages=` (listas separadas por comas, Inno elige por la escala); a WiX, `-d BannerBmp=` y `-d DialogBmp=` para `WixVariable` | — | RF-1, RF-2 |

## Capas y archivos

- `packaging/windows/branding.py` (nuevo, con SPDX): dibuja y guarda las
  imágenes; devuelve sus rutas.
- `packaging/windows/ogr-data.iss`: `WizardImageFile`,
  `WizardSmallImageFile`.
- `packaging/windows/ogr-data.wxs`: `WixUIBannerBmp`, `WixUIDialogBmp`.
- `packaging/build.py`: genera y pasa las imágenes.

## Modelo de datos

Sin cambios.

## Validación numérica

No aplica.

## Estrategia de tests

- `tests/test_spec_045.py`: tamaños de cada imagen; el icono está donde
  toca (píxeles no blancos en el cuadro del icono, blancos en la zona del
  texto); el fondo de la franja lateral tiene el verde del icono; las
  escalas de Inno; el `.iss` y el `.wxs` usan las variables.
- Capturas de los dos asistentes en este PC y `check_installers.py`.

## Riesgos

- Inno escala la imagen lateral si el tamaño no coincide: se generan los
  tamaños de su documentación para que no haga falta.
