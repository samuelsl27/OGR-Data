# Spec 036 — Icono de la aplicación

> Estado: hecha (2026-12-03). Pedida por la propietaria el 2026-12-03
> («ponle icono a la app, lo debes copiar de `Web/desarrollo/iconos`»),
> junto con la puesta al día del repositorio en GitHub. Validación en
> `tasks.md`.

## Contexto y objetivo

OGR Data se abría con el icono genérico de Qt en la barra de título y con
el de Python en la barra de tareas de Windows (el proceso es
`python.exe`). La suite tiene ya iconos aprobados para cada programa
(ronda 5, noviembre de 2026, carpeta de la suite
`Web/desarrollo/iconos/`): el de OGR Data es una probeta de código
binario rota por cizalla, con la grieta en el verde pátina de la suite.
Esta spec lo lleva al programa.

## Usuarios / actores

- Quien usa OGR Data en el escritorio, con otros programas de la suite
  abiertos a la vez.

## Historias de usuario

- H1: Como usuario quiero reconocer la ventana de OGR Data en la barra de
  tareas y en Alt+Tab, para no confundirla con otra ventana de Python o
  con OGR Slip2D.

## Requisitos funcionales (EARS)

- **RF-1** (ubicuo): EL SISTEMA llevará en el paquete instalable el
  juego de iconos de OGR Data de la suite: PNG de 16, 20, 24, 32, 40, 48,
  64, 96, 128, 256 y 512 px, el `.ico` de Windows y el SVG maestro, sin
  modificarlos.
- **RF-2** (ubicuo): EL SISTEMA dibujará el icono a 16, 24 y 32 px con
  sus másteres ajustados a píxel, no con el dibujo grande reducido.
- **RF-3** (ubicuo): EL SISTEMA mostrará el icono en la ventana principal
  y en todos sus diálogos, también cuando la ventana se cree sin pasar
  por `python -m ogr_data` (un script, los tests).
- **RF-4** (opcional): DONDE el sistema operativo sea Windows, EL SISTEMA
  se presentará en la barra de tareas con identidad propia
  (`OpenGeoRock.OGRData`), con su icono y no con el de Python; SI no
  puede fijarla, ENTONCES arrancará igual, con el icono de Python en la
  barra de tareas.

## Requisitos no funcionales

- Sin dependencias nuevas; sin llamadas de red.
- Los iconos se copian tal cual: su fuente y su historia están en el
  README de la carpeta de iconos de la suite (no se versiona aquí).

## UX

No añade textos, menús ni ajustes (reglas U de la guía sin cambios). El
icono no se puede apagar: no es un ajuste (regla 7 no aplica).

## Casos límite

- Pantallas con escala 125–200 %: Qt elige el PNG más cercano por
  tamaño físico (por eso se llevan todos los tamaños).
- Linux/macOS: sin identidad de barra de tareas (RF-4 no aplica); el
  icono de la ventana sí.

## Fuera de alcance

- Empaquetado con instalador (`.exe`, `.msi`, acceso directo): el `.ico`
  queda listo para cuando exista.
- Icono en el «Acerca de»: `QMessageBox.about` ya usa el de la
  aplicación.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Demostración manual: el programa abierto en Windows muestra el icono en
  la barra de título.
