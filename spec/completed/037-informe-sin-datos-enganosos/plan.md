# Plan 037 — El informe sin parámetros que no se usan ni claves internas

Sin código. Cada apartado dice qué RF cubre.

## Situación de partida (leída en el código el 2026-12-03)

- `core/report.py` `parameter_rows(material, unit, translate)` escribe una
  fila por campo del registro del criterio y solo salta los que da
  `models.inactive_fields` (spec 028: los que no usa el modo «Define by»
  de Hoek-Brown generalizado). No mira «Set Residual to Peak».
- `parameter_rows` lo usan los dos sitios del informe: la instantánea de
  una vista (`ReportView.parameters`, creada por la ventana en
  `MainWindow.add_view_to_report` y por la API en `report_generate`) y la
  sección «Defined Material Models» (`material_models`).
- `models.inactive_fields` tiene otros dos usos que esta spec deja como
  están: la ventana desactiva esos editores con el motivo, y `material_get`
  los devuelve en `unused_parameters`.
- `core/parameter_blocks.py` (spec 033, sin Qt) agrupa los campos de cada
  criterio en bloques; el bloque `RESIDUAL` de Mohr-Coulomb, Hoek-Brown,
  Hoek-Brown generalizado y Drucker-Prager empieza por
  `set_residual_to_peak` y lleva todos sus campos residuales. Power Curve y
  Barton-Bandis también tienen un bloque `RESIDUAL`, pero **sin** esa
  casilla.
- `ReportView.criterion`: la ventana guarda el nombre del registro
  (`CRITERIA[key].label`, en inglés); la API guarda la clave
  (`m.criterion`). `views_section` lo pasa por la traducción tal cual, así
  que una clave sale sin traducir.
- Las vistas no se guardan en el `.ogrdata`: viven en memoria en la
  ventana, y la API las crea en cada llamada a `report_generate`.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **La regla vive en el núcleo**, en `core/parameter_blocks.py`: una función que da los campos del bloque `RESIDUAL` de un criterio, sin la propia casilla, cuando el criterio tiene la casilla «Set Residual to Peak» y está en «Yes». | Ampliar `models.inactive_fields`: también desactivaría esos editores en la ventana (que tienen que seguir editables para cuando se quite la casilla) y cambiaría `unused_parameters` de `material_get`; las dos cosas están fuera de alcance. Una lista de claves escrita en `report.py`: repetiría el bloque `RESIDUAL` de la spec 033 y acabarían diciendo cosas distintas. | RF-1, RF-3 |
| **La función exige que el criterio tenga la casilla**, no solo un bloque `RESIDUAL`. | Mirar solo el bloque: quitaría los residuales de Power Curve y Barton-Bandis, que no tienen la casilla (la spec los deja sin cambios). | RF-3 |
| **`parameter_rows` salta la unión** de los campos de la spec 028 y los de esta regla, y deja la fila «Set Residual to Peak». | Filtrar en cada sitio que escribe filas (vista de la ventana, vista de la API, «Defined Material Models»): tres copias de la misma regla. | RF-1, RF-2, RF-3 |
| **Los campos sin uso se leen de la marca del registro** (el mismo atributo con el que la ventana los desactiva, spec 026); `parameter_rows` también los salta. | Una lista de los 12 campos en `report.py`: el día que un cálculo use uno, habría que acordarse de quitarlo de dos sitios (RF-7 lo pide automático). | RF-6, RF-7 |
| **`ReportView.criterion` lleva siempre el nombre del registro** (en inglés, como ya hace la ventana); la API pasa a guardar `CRITERIA[key].label`. | Dejar la API como está y arreglarlo solo al escribir el informe: el mismo campo tendría dos significados según quién creó la vista. | RF-4 |
| **Al escribir el subtítulo, una clave conocida se cambia por su nombre** antes de traducirlo. | No hacerlo: una vista creada con el código de antes (una sesión de la ventana o del MCP abierta durante la actualización) seguiría sacando la clave. | RF-5 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_data/core/parameter_blocks.py` — la función de los residuales que
  no se usan (RF-1, RF-3).
- `ogr_data/core/report.py` — `parameter_rows` salta esos campos y los
  que el registro marca sin uso (RF-1, RF-2, RF-6, RF-7); `views_section`
  cambia una clave por su nombre (RF-5).
- `ogr_data/api/ops/output.py` — la vista se crea con el nombre del
  criterio (RF-4).
- `ogr_data/gui/` — sin cambios: la ventana ya usa `parameter_rows` y ya
  guarda el nombre.
- `ogr_data/mcp_server/` — sin cambios (publica la operación de la API).
- `ogr_data/gui/i18n/es_*.py` — sin textos nuevos: «Set Residual to Peak»
  («Residual igual a pico») y los nombres de los criterios ya están
  traducidos.

## Modelo de datos

Sin cambios en `.ogrdata`, en el portapapeles ni en las tablas de
`ogr_data/data/`. Los parámetros residuales se siguen guardando y copiando
como hoy; solo deja de escribirlos el informe.

## Validación numérica

No cambia ninguna fórmula ni ningún número calculado. Lo que se comprueba
es que ningún valor de los que quedan cambia: las filas que no son
residuales y los grupos de resultados son idénticos antes y después para
el mismo material.

## Estrategia de tests

`tests/test_spec_037.py`, con la cabecera SPDX.

- Núcleo, sin Qt:
  - Mohr-Coulomb, Hoek-Brown, Hoek-Brown generalizado y Drucker-Prager con
    «Set Residual to Peak» en «Yes»: ninguna fila residual, y la fila de la
    casilla está (RF-1, RF-3). Con «No»: todas las filas residuales con sus
    valores (RF-2). Cambiar solo la casilla cambia las filas: la casilla
    mueve el informe (regla 7).
  - Hoek-Brown generalizado por «mb, s, a» con «Yes»: ni los residuales de
    GSI/mi/D ni los de mb/s/a (caso límite).
  - Cam-Clay: las mismas filas que antes (no tiene campos sin uso ni la
    casilla). Power Curve, Barton-Bandis, NorSand y Hoek-Brown
    generalizado: sin sus campos sin uso y con todos los demás (RF-6, caso
    límite).
  - Recorriendo el registro entero: ningún campo marcado sin uso sale en
    `parameter_rows` de ningún criterio, y todo campo usado y activo sí
    (RF-6). Con un campo sin uso que se marca como usado dentro del test
    (y se restaura), vuelve a salir (RF-7).
  - Un campo sin uso con un valor distinto del de por defecto tampoco sale
    (caso límite).
  - Las filas no residuales y los grupos de resultados no cambian
    (requisito no funcional).
  - Una vista con la clave `generalized_hoek_brown` guardada sale con
    «Generalized Hoek Brown» en inglés y «Hoek Brown generalizado» en
    español (RF-5).
- API: `report_generate` con una vista, en inglés y en español: el HTML no
  contiene `generalized_hoek_brown` ni «GSI Residual» / su traducción, y sí
  el nombre del criterio en el subtítulo y la fila de la casilla, en la
  vista y en «Defined Material Models» (RF-1, RF-4).
- Ventana (offscreen): «Add View To Report» con «Yes» da una vista sin
  filas residuales y con el nombre del criterio; la vista conserva sus
  filas si después se quita la casilla, y «Defined Material Models» sigue
  el estado actual (caso límite).
- Idioma: los tests de HTML en los dos idiomas restauran el idioma al
  terminar (regla 5). El tema no interviene en el informe.
- `tests/test_report.py:98` comprueba la fila «Set Residual to Peak» =
  «Yes» y las de pico, no las residuales: sigue valiendo sin tocarlo.

## Riesgos

- Quien imprimiera un informe con los residuales «para que consten» deja
  de verlos con la casilla en «Yes». Es lo que pide RF-1; los valores
  siguen en el proyecto.
- Los 12 campos sin uso (RF-6) se encontraron al escribir este plan y la
  spec se amplió con RF-6 y RF-7 (fase 7, 2026-12-03). Un informe de
  Power Curve pierde seis de sus once filas: es lo que pide RF-6, y los
  valores siguen en el proyecto y el portapapeles.
