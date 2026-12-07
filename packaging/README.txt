OGR Data {version}
==================

Rock and soil material properties for the OpenGeoRock suite.
Propiedades de materiales de roca y suelo para la suite OpenGeoRock.

(c) 2026 Samuel Saez Lopez, Universidad Politecnica de Cartagena.
Free software: GNU Affero General Public License, version 3 or later
(LICENSE.txt). Software libre: licencia AGPL-3.0 o posterior.

Source code of this version / codigo fuente de esta version:
  {repository}/tree/v{version}
Bundled libraries and their licences / bibliotecas incluidas y sus
licencias: THIRD-PARTY-NOTICES.md


Starting the program
--------------------

* Windows, installer: run OGR-Data-{version}-windows-x64-setup.exe and
  choose "Install for me only" (no administrator rights) or "Install
  for all users". The .msi does the same and suits deployments
  ("msiexec /i OGR-Data-{version}-windows-x64.msi /qn" installs for all
  users; add MSIINSTALLPERUSER=1 for the current user). Use one of the
  two, not both. OGR Data then appears in the Start menu, .ogrdata
  projects open with a double click, and it is uninstalled from
  Settings > Apps; uninstalling keeps your projects and settings.
* Windows, portable .zip: nothing to install; keep the whole folder
  together and open "OGR Data.exe".
  Neither is signed, so the first time Windows SmartScreen may say
  "Windows protected your PC": choose "More info" and then "Run anyway".
* macOS (Apple Silicon): drag "OGR Data.app" to Applications. It is not
  signed by Apple, so the first time macOS refuses to open it: go to
  System Settings > Privacy & Security and choose "Open Anyway". If it
  says the app is damaged, run in Terminal:
    xattr -dr com.apple.quarantine "/Applications/OGR Data.app"
* Linux (x86_64): run ./ogr-data from the folder. It needs the usual
  libraries of a desktop with X11 or Wayland (libxcb-cursor0, libegl1,
  libxkbcommon-x11-0 on Debian or Ubuntu).


Arrancar el programa
--------------------

* Windows, instalador: ejecuta OGR-Data-{version}-windows-x64-setup.exe
  y elige "Instalar solo para mi" (sin permisos de administrador) o
  "Instalar para todos los usuarios". El .msi hace lo mismo y sirve
  para despliegues ("msiexec /i OGR-Data-{version}-windows-x64.msi /qn"
  instala para todos; con MSIINSTALLPERUSER=1, para el usuario actual).
  Usa uno de los dos, no ambos. OGR Data aparece en el menu Inicio, los
  proyectos .ogrdata se abren con doble clic y se desinstala desde
  Configuracion > Aplicaciones; al desinstalar se conservan tus
  proyectos y tus ajustes.
* Windows, .zip portatil: no hay que instalar nada; deja la carpeta
  entera junta y abre "OGR Data.exe".
  Ninguno esta firmado: la primera vez Windows SmartScreen puede decir
  "Windows protegio su PC"; elige "Mas informacion" y despues "Ejecutar
  de todas formas".
* macOS (Apple Silicon): arrastra "OGR Data.app" a Aplicaciones. No esta
  firmado por Apple: la primera vez macOS no lo abre; ve a Ajustes del
  Sistema > Privacidad y seguridad y elige "Abrir igualmente". Si dice
  que la aplicacion esta danada, ejecuta en el Terminal:
    xattr -dr com.apple.quarantine "/Applications/OGR Data.app"
* Linux (x86_64): ejecuta ./ogr-data desde la carpeta. Necesita las
  bibliotecas habituales de un escritorio X11 o Wayland (libxcb-cursor0,
  libegl1, libxkbcommon-x11-0 en Debian o Ubuntu).


The MCP server for AI agents is not in the executables: install the
program with pip from the source code ("python -m pip install .[mcp]" in
a copy of the repository) and run ogr-data-mcp.
El servidor MCP para agentes de IA no va en los ejecutables: instala el
programa con pip desde el codigo fuente ("python -m pip install .[mcp]"
en una copia del repositorio) y ejecuta ogr-data-mcp.
