# Spec 044 — Instaladores de Windows (.exe y .msi)

> Estado: hecha (2026-12-07): validada en este PC y en GitHub Actions
> (ver tasks.md); sale en la release v0.1.2. Aprobada el 2026-12-07. Decisiones de la propietaria del
> 2026-12-07: un instalador `.exe` con asistente y además un `.msi`; el
> asistente pregunta si se instala para todos los usuarios o solo para el
> actual; los archivos `.ogrdata` quedan vinculados al programa y se abren
> con él; el asistente sale en español si Windows está en español y en
> inglés en cualquier otro caso; el `.msi` se hace con la versión actual
> de su herramienta, aceptando su contrato de licencia (el proyecto no
> genera ingresos); se pueden instalar en el PC de desarrollo las
> herramientas para crear y probar los instaladores. Pidió la spec, el
> plan, las tareas y su implementación completa en una sola orden.

## Contexto y objetivo

La release v0.1.1 lleva para Windows un `.zip` portátil (spec 043): se
descomprime y se abre `OGR Data.exe`, pero no se instala. No aparece en
el menú Inicio ni en «Aplicaciones instaladas», no se desinstala como los
demás programas y un proyecto `.ogrdata` no se abre con doble clic. La
spec 043 dejó el instalador fuera de alcance. Esta spec añade dos
instaladores: uno con asistente para quien descarga el programa y un
paquete de Windows Installer para quien lo despliega en muchos equipos.

## Usuarios / actores

- Geotécnico con Windows que quiere instalar el programa como cualquier
  otro, con o sin permisos de administrador.
- Administrador de sistemas (universidad, empresa) que despliega el
  programa en muchos equipos sin intervención.

## Historias de usuario

- H1: Como geotécnico quiero descargar un instalador, seguir un asistente
  en mi idioma y encontrar OGR Data en el menú Inicio.
- H2: Como geotécnico sin permisos de administrador quiero instalarlo solo
  para mí.
- H3: Como geotécnico quiero abrir un proyecto `.ogrdata` con doble clic.
- H4: Como administrador quiero instalarlo en silencio en muchos equipos
  con las herramientas estándar de Windows.
- H5: Como usuario quiero actualizar a una versión nueva y desinstalar el
  programa desde la configuración de Windows sin perder mis proyectos.

## Requisitos funcionales (EARS)

- **RF-1** (evento): CUANDO se compile la release de Windows, EL SISTEMA
  entregará, además del `.zip` portátil de la spec 043, un instalador
  `OGR-Data-<versión>-windows-x64-setup.exe` y un paquete
  `OGR-Data-<versión>-windows-x64.msi`, y los dos irán en la release de
  GitHub.
- **RF-2** (ubicuo): EL SISTEMA preguntará en el asistente de los dos
  instaladores si se instala para todos los usuarios del equipo o solo
  para el usuario actual; solo la primera opción pide permisos de
  administrador.
- **RF-3** (ubicuo): EL SISTEMA mostrará el asistente en español cuando
  el idioma de la interfaz de Windows sea el español (cualquier variante
  regional) y en inglés en cualquier otro caso, sin preguntar el idioma.
- **RF-4** (evento): CUANDO termine la instalación, EL SISTEMA habrá
  dejado el programa en la carpeta de programas que corresponde al modo
  elegido, un acceso directo en el menú Inicio y una entrada en
  «Aplicaciones instaladas» con el nombre, la versión, el autor y el
  icono del programa.
- **RF-5** (opcional): DONDE el usuario marque la casilla del acceso
  directo en el escritorio (desmarcada por defecto), EL SISTEMA lo creará.
- **RF-6** (ubicuo): EL SISTEMA vinculará la extensión `.ogrdata` al
  programa instalado: los proyectos llevan el icono del programa, un
  nombre de tipo («OGR Data project» / «Proyecto de OGR Data») y se abren
  con OGR Data con doble clic.
- **RF-7** (evento): CUANDO el programa arranque con la ruta de un
  proyecto `.ogrdata` como argumento, EL SISTEMA abrirá la ventana con ese
  proyecto cargado, como si se hubiera abierto con «File > Open», y lo
  añadirá a los proyectos recientes.
- **RF-8** (no deseado): SI el proyecto del argumento no existe o no se
  puede leer, ENTONCES EL SISTEMA abrirá la ventana con un proyecto nuevo
  y dirá por qué no lo abrió (el mismo aviso que «File > Open» para un
  archivo dañado; en la barra de estado si no existe).
- **RF-9** (evento): CUANDO se instale una versión más nueva sobre una
  instalada con el mismo instalador, EL SISTEMA reemplazará la anterior
  sin dejar dos entradas en «Aplicaciones instaladas».
- **RF-10** (no deseado): SI se intenta instalar una versión más antigua
  que la instalada, ENTONCES EL SISTEMA no instalará nada y dirá que ya
  hay una versión más nueva.
- **RF-11** (evento): CUANDO se desinstale el programa, EL SISTEMA
  quitará sus archivos, sus accesos directos, su entrada en
  «Aplicaciones instaladas» y el vínculo de `.ogrdata`, y conservará los
  ajustes del usuario y sus proyectos.
- **RF-12** (estado): MIENTRAS se instale sin interfaz (instalación
  silenciosa), EL SISTEMA instalará para todos los usuarios salvo que se
  pida expresamente para el usuario actual, sin ninguna pregunta.
- **RF-13** (ubicuo): EL SISTEMA comprobará cada instalador antes de
  publicarlo: instalarlo en silencio, pasar la autocomprobación de la
  spec 043 al programa instalado, verificar el vínculo de `.ogrdata` y
  desinstalarlo sin dejar sus archivos.
- **RF-14** (ubicuo): EL SISTEMA mostrará la licencia AGPL-3.0 en el
  asistente e instalará junto al programa la licencia, los avisos de las
  bibliotecas incluidas y el README, como en el `.zip` (spec 043 RF-8).

## Requisitos no funcionales

- Sin cambios en el cálculo: la autocomprobación del programa instalado
  es la de la spec 043 (caso de ORMAS, regla 1).
- Herramientas de compilación, no dependencias del programa: Inno Setup
  (licencia propia, libre y gratuita para un proyecto no comercial) para
  el `.exe` y WiX Toolset v7 (código MS-RL; sus binarios piden la «Open
  Source Maintenance Fee» solo a quien obtiene ingresos con ellos, y OGR
  Data no los genera) para el `.msi`. La propietaria acepta el contrato
  de licencia de WiX v7 (2026-12-07).
- Sin telemetría ni llamadas de red en los instaladores.
- El texto nuevo de la ventana (RF-8) pasa por `tr()` con su español
  (regla 2).
- Los instaladores no están firmados, como los ejecutables de la 043.

## UX

La ventana cambia solo en RF-7 y RF-8. Lo que ve quien instala:

- U4 (convenciones de la plataforma): asistente estándar de Windows,
  acceso en el menú Inicio, entrada en «Aplicaciones instaladas»,
  desinstalación desde allí; los `.ogrdata` se abren con doble clic.
- U15 (transparencia): el asistente dice qué modo pide permisos de
  administrador; las notas y el README dicen que los instaladores no
  están firmados y qué aviso dará SmartScreen.
- Patrones prohibidos: nada marcado por defecto que el usuario no haya
  pedido (el acceso directo en el escritorio va desmarcado).

Lista de comprobación (se marca al validar):

- [x] El `.exe` se instala en este PC solo para el usuario actual, sin
  permisos de administrador; el asistente sale en español (Windows en
  español) y pregunta el modo (captura del 2026-12-07: «Selección del
  Modo de Instalación», con el escudo de administrador solo en «Instalar
  para todos los usuarios»).
- [x] El `.msi` se instala en este PC solo para el usuario actual; su
  asistente sale en español (licencia AGPL y, tras «Avanzada», «Ámbito
  de la instalación»).
- [x] Un `.ogrdata` se abre con doble clic en el programa instalado (la
  asociación del sistema abre el `.exe` instalado y su ventana se titula
  con el proyecto, guardado en una carpeta con espacios y «ñ»).
- [x] Las dos desinstalaciones dejan la carpeta del programa vacía y los
  ajustes intactos.
- [x] Las instalaciones para todos los usuarios y el asistente en inglés
  se comprueban en GitHub Actions (Windows en inglés, con permisos de
  administrador): ejecución 47802976696, los dos instaladores en los dos
  modos, en inglés.

## Casos límite

- El programa está abierto mientras se actualiza o se desinstala: el
  instalador pide cerrarlo.
- Instalado para el usuario actual y luego para todos: son dos
  instalaciones distintas, como en cualquier programa de Windows; el
  vínculo de `.ogrdata` del usuario manda sobre el del equipo.
- Instalado con el `.exe` y con el `.msi` a la vez: dos entradas; las
  notas dicen que se use uno u otro.
- Una ruta de proyecto con espacios o acentos, abierta con doble clic.
- Un doble clic en otro `.ogrdata` con el programa ya abierto: se abre en
  una ventana nueva (un proceso por proyecto, como hoy).

## Fuera de alcance

- Firmar los instaladores (certificado de pago o programa de firma para
  software libre).
- Abrir un segundo proyecto en la ventana ya abierta (instancia única).
- Actualización automática o aviso de versión nueva.
- Instaladores de macOS y Linux (siguen el `.dmg` y el `.tar.gz` de la
  043).
- Detectar o migrar entre una instalación del `.exe` y una del `.msi`.
- Un icono propio para los documentos `.ogrdata` distinto del programa.

## Criterios de finalización

- Todos los RF con su test o su comprobación en verde y la suite entera
  en verde.
- Los dos instaladores compilados, instalados, comprobados y
  desinstalados en este PC para el usuario actual.
- El workflow de release compila y comprueba los dos instaladores en
  GitHub Actions (prueba manual sin publicar), con las dos instalaciones
  para todos los usuarios.

## Dudas abiertas

Ninguna: resueltas por la propietaria el 2026-12-07.
