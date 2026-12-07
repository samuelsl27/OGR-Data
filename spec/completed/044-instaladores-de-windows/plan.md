# Plan 044 — Instaladores de Windows (.exe y .msi)

Sin código. Cada apartado dice qué RF cubre. Parte de la carpeta
congelada y del `.zip` de la spec 043 (`packaging/build.py`), que no
cambian.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **`.exe` con Inno Setup 6** (`packaging/windows/ogr-data.iss`), compilado con `ISCC` y con la versión, la carpeta de origen y la de salida pasadas como definiciones | NSIS: mismo resultado con mucho más guion propio (páginas, modos, desinstalador). Inno lo trae de serie | RF-1, RF-4 |
| Modo de instalación en Inno: `PrivilegesRequired=admin` + `PrivilegesRequiredOverridesAllowed=dialog commandline`: el asistente pregunta «Install for all users / Install for me only» y solo el primero pide elevación; sin interfaz instala para todos salvo `/CURRENTUSER` (RF-12); carpetas `{autopf}`, `{autoprograms}`, `{autodesktop}` y registro `HKA`, que siguen al modo | `PrivilegesRequired=lowest`: la instalación silenciosa sería para el usuario actual, contra RF-12. Dos instaladores (usuario y equipo): duplica descargas y confunde | RF-2, RF-4, RF-12 |
| Idioma en Inno: inglés primero (`Default.isl`) y español (`Spanish.isl`); `LanguageDetectionMethod=uilanguage` y `ShowLanguageDialog=no`. Inno elige por el idioma de la interfaz de Windows, primero por coincidencia exacta y luego por idioma principal (todas las variantes del español), y si no hay coincidencia usa el primero, el inglés | Preguntar el idioma: la propietaria no lo quiere | RF-3 |
| **`.msi` con WiX Toolset v7.0.1** (`packaging/windows/ogr-data.wxs` + `en-US.wxl` y `es-ES.wxl`), como herramienta local de `dotnet` con versión fija; cada llamada lleva `-acceptEula wix7` (aceptación de la propietaria, 2026-12-07) | WiX 3.14: sin contrato, pero sin mantenimiento (descartado por la propietaria). `wixl` (msitools): no trae el diálogo de modo de instalación | RF-1 |
| Modo en el `.msi`: paquete de doble propósito (`Scope="perUserOrMachine"`) con la interfaz estándar `WixUI_Advanced`, que pregunta «for all users / just for you»; carpeta `ProgramFiles64Folder`, que Windows Installer lleva a `%LOCALAPPDATA%\Programs` en el modo de usuario; registro `HKMU`. Sin interfaz instala para todos (`WixAppFolder=WixPerMachineFolder`; `build.py` quita del paquete el `MSIINSTALLPERUSER=1` que WiX pone con ese ámbito) y `MSIINSTALLPERUSER=1` pide el modo de usuario. La carpeta por usuario es `%LOCALAPPDATA%\Programs` (la de `WixUI_Advanced` sería `…\Apps`) | Un `.msi` solo para el equipo: contradice RF-2 | RF-2, RF-4, RF-12 |
| **Idioma del `.msi`**: se compila dos veces (inglés, `en-US`, y español, `es-ES`); la diferencia se guarda como transformación de idioma incrustada en el `.msi` inglés, una copia por cada LCID del español, y la plantilla del paquete declara esos idiomas. Windows Installer aplica sola la transformación del idioma de la interfaz de Windows al abrir el paquete; sin coincidencia, inglés. La incrustación se hace con `msi.dll` desde Python (`ctypes`), sin dependencias nuevas | Dos `.msi`, uno por idioma: el administrador tendría que elegir, y RF-3 pide que no se pregunte. `wix msi transform` + VBScript de muestra del SDK: el VBScript ya no viene con Windows | RF-3 |
| Acceso directo en el escritorio: tarea de Inno `unchecked`; en el `.msi`, una característica aparte apagada por defecto (`Level` mayor que `INSTALLLEVEL`), que se enciende en «Custom» o con `ADDLOCAL` | Crearlo siempre: patrón prohibido (U15) | RF-5 |
| Vínculo de `.ogrdata`: ProgID `OGRData.Project` (nombre del tipo traducido, icono `OGR Data.exe,0`, orden `"…\OGR Data.exe" "%1"`), la extensión apunta a él y lo lista en `OpenWithProgids`; Inno con `ChangesAssociations=yes` avisa al Explorador | Asociación «anunciada» de Windows Installer: repara el paquete al abrir un archivo y no funciona igual en el `.exe` | RF-6, RF-11 |
| **El programa abre el archivo de su línea de órdenes**: `ogr_data/__main__.py` toma el primer argumento que no es una opción y, ya visible la ventana, llama a `MainWindow.open_from_command_line(path)`: si no existe, proyecto nuevo y aviso en la barra de estado; si existe, `open_project_file` (aviso de archivo dañado y recientes, los de siempre) | Abrir antes de mostrar la ventana: un aviso de archivo dañado saldría sin ventana detrás. Usar `open_project_file` para el que no existe: diría «quitado de recientes» de un archivo que nunca estuvo | RF-7, RF-8 |
| Actualizar y no bajar de versión: Inno con `AppId` fijo (misma entrada) y un `[Code]` que compara la versión instalada (`DisplayVersion` de su entrada, en `HKLM` y `HKCU`) con la del instalador y se niega si es más nueva; el `.msi` con `UpgradeCode` fijo y `MajorUpgrade` con su mensaje de versión más nueva e `IgnoreLanguage` (el `.msi` instalado es inglés o español según la transformación, y la versión siguiente tiene que encontrarlo en los dos casos); el `ProductCode` sale de la versión (UUID v5), el mismo en las dos compilaciones de idioma | — | RF-9, RF-10 |
| Desinstalar: Inno y Windows Installer quitan lo que instalaron; los ajustes del programa viven en `HKCU\Software\OpenGeoRock\OGR-Data` (`QSettings`) y ningún instalador escribe ahí. La clave del `.msi` para sus accesos directos va en `Software\OpenGeoRock\OGR Data Installer` | — | RF-11 |
| Licencia en el asistente: `LicenseFile` en Inno; en el `.msi`, `WixUILicenseRtf` con un RTF que `build.py` genera desde `LICENSE` en cada compilación (no se versiona una copia que pueda quedar vieja). Los dos instalan `LICENSE.txt`, `THIRD-PARTY-NOTICES.md` y `README.txt` desde la misma carpeta preparada del `.zip` | — | RF-14 |
| **Comprobación de los instaladores**, `packaging/check_installers.py`: instala en silencio (Inno `/VERYSILENT /SUPPRESSMSGBOXES /CURRENTUSER` o `/ALLUSERS`; `msiexec /i … /qn` con o sin `MSIINSTALLPERUSER=1`), lee del registro la orden de abrir `.ogrdata`, pasa `--self-test` al `.exe` al que apunta, comprueba la entrada de desinstalación y el acceso del menú Inicio, desinstala en silencio y comprueba que no quedan ni la carpeta ni el ProgID. También comprueba RF-10 (el instalador se niega sobre una versión «más nueva», simulada en la entrada de desinstalación de Inno). En este PC, modo usuario; en GitHub Actions, los dos modos | Probar solo que el instalador se compila: no ve un programa que no arranca instalado ni un vínculo roto | RF-13, RF-2, RF-4, RF-6, RF-9, RF-10, RF-11, RF-12 |
| `build.py`: en Windows, tras el `.zip`, `installers()` compila los dos; `--installers-only` reutiliza la carpeta preparada para no volver a congelar. Busca `ISCC.exe` en el `PATH` y en las carpetas de instalación habituales y `wix` en el `PATH` o en `build/tools/wix`. `GITHUB_OUTPUT` pasa a dar la carpeta `build/release` | — | RF-1 |
| Workflow: en el trabajo `freeze` de Windows, instalar Inno Setup (`choco install innosetup`, si no está) y WiX 7.0.1 con su extensión de interfaz; tras `build.py`, `check_installers.py` en los dos modos; subir toda la carpeta `build/release` | — | RF-1, RF-13 |

## Capas y archivos

El programa solo cambia en la entrada y la ventana (`core` no se toca):

- `ogr_data/__main__.py` — argumento del proyecto (`project_argument`).
- `ogr_data/gui/main_window.py` — `open_from_command_line`.
- `ogr_data/i18n/es_*.py` — el aviso de archivo que no existe.
- `packaging/windows/ogr-data.iss`, `ogr-data.wxs`, `en-US.wxl`,
  `es-ES.wxl` — los instaladores (nuevos, con SPDX).
- `packaging/windows/msi_tools.py` — transformación de idioma con
  `msi.dll` (nuevo).
- `packaging/build.py` — compilar los instaladores.
- `packaging/check_installers.py` — comprobarlos (nuevo).
- `packaging/README.txt`, `packaging/THIRD-PARTY-NOTICES.md`, `README.md`,
  `README.es.md` — instalar en Windows, avisos de Inno Setup y WiX.
- `.github/workflows/release.yml` — herramientas y comprobación.

## Modelo de datos

Sin cambios en `.ogrdata` ni en el portapapeles. Identificadores fijos,
que no deben cambiar entre versiones: `AppId` de Inno y `UpgradeCode`
del `.msi` (GUID nuevos), ProgID `OGRData.Project`.

## Validación numérica

No hay fórmulas nuevas. El programa instalado pasa la autocomprobación
de la spec 043 (caso de ORMAS, regla 1).

## Estrategia de tests

- `tests/test_spec_044.py` (suite):
  - RF-7, RF-8: `project_argument` (ruta, opciones, `--self-test`,
    sin argumento); la ventana abre un proyecto guardado por argumento
    (título, ruta, recientes), uno que no existe (proyecto nuevo y
    mensaje en la barra de estado) y uno dañado (aviso, con el gancho de
    `QMessageBox` sustituido; sin diálogos modales).
  - RF-2, RF-3, RF-5, RF-6, RF-9, RF-10, RF-12, RF-14: el guion de Inno
    y el `.wxs` dicen lo que el plan decide (modo con diálogo, inglés
    primero, detección por idioma de interfaz, tarea del escritorio
    desmarcada, orden con `"%1"`, `AppId`/`UpgradeCode` fijos, mensaje
    de versión más nueva, licencia); las dos `.wxl` tienen las mismas
    claves.
  - RF-3: la transformación de idioma, de ida y vuelta sobre dos bases
    de datos MSI mínimas creadas con `msi.dll` (sin WiX): se incrusta una
    copia por LCID del español y la plantilla los declara. Solo en
    Windows (`SkipTest` en macOS y Linux).
  - RF-1: nombres de los archivos y que `build.py` encuentra o explica
    la falta de las herramientas.
- `packaging/check_installers.py` sobre los instaladores reales (RF-13):
  en este PC en modo usuario; en GitHub Actions en los dos modos.
- Manual, en este PC: el asistente del `.exe` en español con su pregunta
  de modo, y un doble clic en un `.ogrdata`.

## Riesgos

- La aplicación automática de la transformación de idioma del `.msi` es
  un comportamiento de Windows Installer poco documentado. Se comprueba
  aquí (Windows en español) con el registro de `msiexec`, y en inglés en
  GitHub Actions. Si no funcionase, se informa antes de cambiar de
  camino (regla 6).
- El paquete de doble propósito tiene avisos conocidos de validación
  (ICE) por los componentes del perfil de usuario; no se ejecuta la
  validación ICE en la compilación y la prueba real es RF-13.
- El tamaño: dos instaladores más de unos 100–200 MB cada uno en la
  release.
