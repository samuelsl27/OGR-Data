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

Nothing to install: keep the whole folder together.

* Windows: open "OGR Data.exe". The executable is not signed, so the
  first time Windows SmartScreen may say "Windows protected your PC":
  choose "More info" and then "Run anyway".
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

No hay que instalar nada: deja la carpeta entera junta.

* Windows: abre "OGR Data.exe". No esta firmado: la primera vez Windows
  SmartScreen puede decir "Windows protegio su PC"; elige "Mas
  informacion" y despues "Ejecutar de todas formas".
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
