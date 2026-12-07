# Spec 045 — Imagen de OGR Data en los asistentes de instalación

> Estado: hecha (2026-12-07), validada (ver tasks.md). Aprobada el 2026-12-07. La propietaria pidió, tras ver el
> asistente del `.msi` de la v0.1.2, que su imagen por defecto (un CD
> rojo) se cambie por el icono de OGR Data. Amplía la spec 044, ya
> terminada.

## Contexto y objetivo

Los asistentes de la spec 044 enseñan las imágenes por defecto de sus
herramientas: el `.msi`, un CD rojo en la franja superior y una imagen
genérica en la primera y la última página; el `.exe`, el dibujo de Inno
Setup. Parecen de otro programa. El icono de OGR Data (spec 036) tiene
que estar allí, como en la ventana y en el menú Inicio.

## Usuarios / actores

- Quien instala OGR Data en Windows.

## Historias de usuario

- H1: Como usuario quiero reconocer OGR Data en el asistente que lo
  instala.

## Requisitos funcionales (EARS)

- **RF-1** (ubicuo): EL SISTEMA mostrará el icono de OGR Data (spec 036),
  y ninguna imagen por defecto de la herramienta, en la franja superior de
  las páginas interiores de los dos asistentes.
- **RF-2** (ubicuo): EL SISTEMA mostrará el icono de OGR Data en la
  imagen lateral de las páginas de bienvenida y final de los dos
  asistentes (las que la tienen: en el `.exe`, la final), sobre un fondo
  claro con el verde del icono.
- **RF-3** (ubicuo): EL SISTEMA generará esas imágenes desde los PNG del
  icono de la spec 036 en cada compilación, para que no se queden
  desfasadas si el icono cambia.
- **RF-4** (ubicuo): EL SISTEMA dará al asistente del `.exe` sus
  imágenes en varias resoluciones, para que se vean nítidas con la
  pantalla escalada (100 % a 250 %).

## Requisitos no funcionales

- Sin dependencias nuevas: las imágenes se dibujan con Qt (PySide6), que
  ya es dependencia del programa.
- Los textos del asistente no cambian ni quedan tapados por la imagen.

## UX

- U4 (convenciones de la plataforma): las imágenes ocupan los huecos y
  tamaños estándar de cada asistente (WiX: franja de 493×58 y lateral de
  493×312; Inno Setup: 55×55 y 164×314 y sus escalas).
- Identidad: el mismo icono que la ventana, el menú Inicio y los
  archivos `.ogrdata`.

Lista de comprobación (se marca al validar):

- [x] Captura del asistente del `.msi`: icono de OGR Data en la franja
  superior y en la página de bienvenida o final, sin el CD rojo.
- [x] Captura del asistente del `.exe`: icono de OGR Data en las páginas
  interiores (y en la final, que se ve al terminar una instalación).
- [x] Los textos de esas páginas se leen enteros.

## Casos límite

- Pantalla escalada al 150 % o al 200 %: Inno elige la imagen más
  cercana a la escala; Windows Installer escala la suya.

## Fuera de alcance

- Cambiar los textos o las páginas de los asistentes.
- Un icono distinto para los documentos `.ogrdata`.

## Criterios de finalización

- Los RF con su test en verde y la suite entera en verde.
- Los dos instaladores compilados y vistos en este PC con las imágenes
  nuevas; `check_installers.py` sigue pasando.

## Dudas abiertas

Ninguna.
