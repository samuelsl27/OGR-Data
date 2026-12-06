# Spec 043 — Primera release (v0.1.0) con ejecutables para Windows, macOS y Linux

> Estado: hecha (2026-12-06): release v0.1.0 publicada y validada (ver tasks.md). Decisiones de la propietaria del
> 2026-12-06: versión v0.1.0, ejecutables portátiles sin firmar, solo la
> aplicación (sin el servidor MCP), spec corta antes de implementar.
> Cambio del 2026-12-06 (tras la primera prueba en GitHub Actions, con OK
> de la propietaria): RF-10 y RF-11, tests saltados y listados.

## Contexto y objetivo

OGR Data solo se puede usar hoy instalándolo con pip desde el código, lo
que exige Python y saber usarlo. El programa ya está completo para un uso
normal (las specs 040–042 son funciones avanzadas). Una release en GitHub
con ejecutables para los tres sistemas permite usarlo sin Python, y deja
una versión etiquetada que se puede citar (`CITATION.cff`).

## Usuarios / actores

- Geotécnico sin Python que quiere usar el programa.
- Quien cita el programa en un trabajo y necesita una versión fija.

## Historias de usuario

- H1: Como geotécnico quiero descargar un archivo para mi sistema,
  descomprimirlo y abrir el programa, sin instalar Python.
- H2: Como investigador quiero una versión etiquetada con sus notas, para
  citarla y reproducir mis resultados.

## Requisitos funcionales (EARS)

- **RF-1** (evento): CUANDO se suba a GitHub la etiqueta de una versión
  (`vX.Y.Z`), EL SISTEMA compilará los ejecutables de Windows (x64),
  macOS (Apple Silicon) y Linux (x86_64) y creará la release de GitHub con
  los tres archivos y las notas de esa versión.
- **RF-2** (no deseado): SI la etiqueta no coincide con la versión que
  declara el paquete, ENTONCES EL SISTEMA no creará la release y lo dirá.
- **RF-3** (no deseado): SI la suite de tests falla en alguno de los tres
  sistemas, ENTONCES EL SISTEMA no creará la release.
- **RF-10** (no deseado): SI un test necesita algo que esa máquina no
  tiene (los ejemplos privados de `../Referencias`, que no se publican por
  la regla 9; las fuentes de Windows), o comprueba algo que falla en ese
  sistema por una anomalía conocida y abierta, ENTONCES EL SISTEMA lo
  marcará como saltado con su motivo, lo listará al final y no lo contará
  como aprobado; donde sí lo tiene, el test se ejecuta como siempre. Las
  anomalías abiertas se dicen en las notas de la versión.
- **RF-11** (estado): MIENTRAS la suite corra en la integración continua
  (variable `CI`), EL SISTEMA no comprobará los límites de tiempo (U17) y
  dará esos tests por saltados con el tiempo medido; en el PC de desarrollo
  se exigen como siempre.
- **RF-4** (ubicuo): EL SISTEMA entregará la aplicación portátil: en
  Windows un `.zip` con una carpeta y `OGR Data.exe`; en macOS un `.dmg`
  con `OGR Data.app`; en Linux un `.tar.gz` con una carpeta y su
  ejecutable. Se descomprime y se abre sin instalar nada.
- **RF-5** (ubicuo): EL SISTEMA llevará en cada ejecutable el icono de la
  aplicación (spec 036) y abrirá la ventana con el mismo idioma, tema,
  datos bibliográficos e iconos que la instalación con pip.
- **RF-6** (evento): CUANDO se ejecute el programa congelado con la opción
  de autocomprobación, EL SISTEMA resolverá sin pantalla un caso validado
  (la calculadora Hoek-Brown contra ORMAS, como la spec 001), abrirá la
  ventana, cargará las tablas bibliográficas y saldrá con código 0 si todo
  coincide, o con otro código y el motivo si no.
- **RF-7** (ubicuo): EL SISTEMA comprobará cada ejecutable con RF-6 en su
  propio sistema antes de publicarlo.
- **RF-8** (ubicuo): EL SISTEMA incluirá en cada archivo la licencia
  AGPL-3.0, el enlace al código fuente de esa versión y los avisos de
  licencia de las bibliotecas que lleva dentro (Qt y PySide6 con LGPL-3,
  NumPy, SciPy, Matplotlib).
- **RF-9** (ubicuo): EL SISTEMA tendrá unas notas de la versión v0.1.0
  (qué hace el programa, para qué sistemas es, el aviso de que los
  ejecutables no están firmados y cómo abrirlos la primera vez) y una
  sección de descargas en los dos README.

## Requisitos no funcionales

- Validación (regla 1): la autocomprobación compara con ORMAS (valores
  publicados ya usados en `tests/test_hoek_brown.py`), no con lo que el
  programa imprime hoy.
- Sin dependencias nuevas del programa. PyInstaller (GPL-2.0 con excepción
  de distribución, compatible con AGPL; el mismo que usa OGR FEM2D) es una
  herramienta de compilación, no una dependencia.
- Sin telemetría ni llamadas de red en el programa.
- El servidor MCP sigue instalándose con pip; no va en los ejecutables.

## UX

No cambia la ventana. Lo que ve quien descarga:

- U15 (transparencia): las notas dicen que los ejecutables no están
  firmados y qué aviso dará el sistema.
- U4 (convenciones de la plataforma): `.app` en un `.dmg` en macOS,
  carpeta con `.exe` en Windows.

Lista de comprobación (se marca al validar):

- [x] El ejecutable de Windows se abre en este PC con ventana real («Untitled
  - OGR Data») y se cierra con código 0; el icono incrustado en el `.exe` es
  el de la spec 036. Idiomas y temas: la autocomprobación carga el catálogo
  de Qt en español y los iconos de los dos temas (no se cambió a mano).
- [x] Los de macOS y Linux pasan la autocomprobación en GitHub Actions.

## Casos límite

- Una etiqueta subida dos veces o borrada y vuelta a subir: la release se
  rehace con los archivos nuevos.
- Ajustes del usuario: los ejecutables usan los mismos ajustes que la
  instalación con pip (no se pisan ni se duplican).
- Rutas con espacios o acentos donde se descomprime el programa.

## Fuera de alcance

- Firmar o notarizar los ejecutables (certificados de pago).
- Instalador de Windows, macOS Intel, paquetes de distribución de Linux
  (AppImage, deb, Flatpak).
- Publicar en PyPI.
- Actualización automática.

## Criterios de finalización

- La release v0.1.0 existe en GitHub con los tres archivos y sus notas.
- Los tres pasan la autocomprobación en su sistema; el de Windows,
  además, abierto a mano en este PC.
- La suite entera en verde en los tres sistemas.
