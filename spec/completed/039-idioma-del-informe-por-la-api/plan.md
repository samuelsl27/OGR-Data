# Plan 039 — El informe de la API y el MCP, también en español

Sin código. Cada apartado dice qué RF cubre.

## Punto de partida (leído en el código, 2026-12-03)

- El núcleo ya escribe el informe en cualquier idioma: `core/report.py`
  recibe `translate`, `lang` y `decimal` en `build_html` (spec 024) y no
  conoce idiomas. Quien le da la traducción es `gui/i18n`, que es lo único
  que la API no puede importar: el paquete importa PySide6 al cargarse
  (fija el `QLocale` por defecto) y `tests/test_api.py` prohíbe que la API
  cargue `ogr_data.gui` o PySide6.
- Las vistas que crea la API (`api/ops/output.py`) se construyen a mano,
  **sin la copia del material** (`snapshot`, spec 038): el informe escribe
  sus tablas con las filas que guardaron en inglés, así que aunque se le
  pasara la traducción, las tablas de las vistas seguirían en inglés.
- Las gráficas de esas vistas las dibuja `api/render.py` con textos fijos
  en inglés y el formateador de marcas por defecto de matplotlib (punto
  decimal). Sus ejes usan ya las mismas claves que la ventana
  («sigma3 ({0})», «normal stress ({0})», «shear stress ({0})»), que
  tienen su español; sus pies («sigma1 - sigma3», «shear - normal
  stress») no las usan.
- Precedente en la API: `gsi_chart` ya tiene un argumento `language`
  («en» por defecto), y el catálogo de cartas GSI da sus `languages`.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Los diccionarios y la consulta de idioma sin estado (`LANGUAGES`, `DECIMAL_POINT`, `spanish()`, `translator(code)`, un `localize` que recibe el idioma) pasan a un paquete nuevo **sin Qt**, `ogr_data/i18n/`; los `es_*.py` se mueven allí con `git mv`. `gui/i18n` se queda con lo que es de la ventana (idioma activo, `tr`, `drawing_language`, `QLocale`, traductor de Qt) y **reexporta** lo movido, para que sus 41 importadores no cambien | (a) Que la API importe `gui.i18n`: rompe las capas y carga PySide6 (lo prohíbe `test_api`). (b) Copiar las traducciones del informe en la API: dos diccionarios que acaban diciendo cosas distintas (U14, y la regla de `AGENTS.md` de mover y no copiar). (c) Meterlos en `core/`: el núcleo dice en varios sitios que no conoce idiomas y recibe la traducción como argumento; se respeta | RF-1, RF-2, RF-5 |
| `ogr_data/i18n` es una hoja: no importa nada del programa; lo importan `api` y `gui`, nunca `core` | Ponerlo por encima de `api`: el MCP y la API no podrían usarlo | RF-1 |
| Argumento `language` en `report_generate` (API y MCP), mismo nombre que en `gsi_chart`. Se normaliza a minúsculas y se valida con `choice()` contra `LANGUAGES`, **antes** de dibujar nada y antes de comprobar o crear el archivo de salida. `None` significa inglés; la cadena vacía o un valor que no es texto se rechazan | `language or "en"`: aceptaría la cadena vacía en silencio, contra RF-3. Validar después de `_target`: un error podría dejar creada la carpeta | RF-2, RF-3, RF-4 |
| En el MCP el argumento es texto opcional (`Optional[str]`) con los códigos en la descripción | `Literal["en", "es"]`, como `gsi_chart`: el esquema rechazaría «ES», que RF-2 acepta, y con un mensaje que no es el de RF-3 | RF-2, RF-3, RF-7 |
| Las vistas de la API se crean con `rpt.material_view(m, unidad, "Strength Graphs", …)`, la misma función que la ventana: llevan la copia del material, el tipo de título automático y el nombre del criterio. **Cambio visible también en inglés**: el título de la vista pasa de «Rock» a «Rock - Strength Graphs», como en la ventana | Mantener el título = nombre del material: el informe de la API y el de la ventana dirían cosas distintas para la misma vista (RF-5, U14). Pasar solo la traducción sin la copia: las tablas de las vistas seguirían en inglés | RF-1, RF-5 |
| Pies de las gráficas de la API = títulos de las gráficas de la ventana, «Principal Stresses» y «Shear - Normal Stresses», traducidos («Tensiones principales», «Tensión tangencial - tensión normal»). **Cambio visible también en inglés** (hoy «sigma1 - sigma3», «shear - normal stress») | Claves nuevas para los pies actuales: otra forma de decir lo mismo en cada idioma (U14) | RF-5, RF-6 |
| `render.envelope_png` recibe el idioma (por defecto «en»): ejes con las claves que ya usa la ventana, el aviso «no envelope to draw in this space» traducido, y las marcas de los ejes con el formateador por defecto de matplotlib al que solo se le cambia el punto decimal entre dígitos. Se separa en una función que construye la figura y otra que da el PNG, para que los tests lean los textos sin descifrar la imagen | Formatear las marcas como la ventana (`{:g}`) en los dos idiomas: cambiaría las imágenes en inglés y las de `render_envelope`, fuera de alcance. Aplicar `symbols()` (σ₃): cambiaría las imágenes en inglés; «sigma3» se escribe igual en los dos idiomas | RF-6 |
| `render_envelope` no gana argumento de idioma y sus imágenes no cambian | — (fuera de alcance de la spec) | — |
| El informe se construye con `translate=translator(code)`, `lang=code`, `decimal=DECIMAL_POINT[code]`, igual que la ventana | — | RF-1, RF-5 |
| Respuesta: clave nueva `language` con el código normalizado («es» aunque se pidiera «ES»); `views` da los títulos como los escribe el informe; `sections` sigue dando claves | Dar los títulos de `views` siempre en inglés: no coincidirían con lo que el agente lee en el informe | RF-8 |
| Catálogo: `catalog("report_sections")` añade `languages` (lista de códigos), junto a `sections`; la guía del MCP (`guide.py`, «Outputs») lo menciona | Un tipo de catálogo nuevo `languages`: los idiomas solo sirven hoy para el informe y las cartas GSI, que ya da los suyos en su entrada | RF-7 |
| Sin idioma, el informe se escribe en inglés aunque la ventana esté en español en el mismo proceso: la traducción sale de `translator(code)`, que no mira el idioma activo de la ventana | Leer el idioma guardado de la ventana: decisión 1 de la entrevista | RF-4 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}`, con `ogr_data/i18n` como
hoja que usan `api` y `gui` (el núcleo no importa Qt ni idiomas):

- `ogr_data/i18n/__init__.py` (nuevo, con cabecera SPDX) — idiomas,
  separadores, carga y fusión de los diccionarios (con el error de clave
  traducida dos veces), `translator(code)`, `localize(text, code)`.
- `ogr_data/i18n/es_*.py` — los siete diccionarios, movidos con `git mv`
  desde `gui/i18n/`, más una clave nueva en `es_report.py`.
- `ogr_data/gui/i18n/__init__.py` — usa y reexporta lo anterior; sin
  cambio de comportamiento.
- `ogr_data/api/render.py` — idioma en el dibujo de la envolvente.
- `ogr_data/api/ops/output.py` — argumento `language`, vistas con
  `material_view`, traducción y separador al construir el informe,
  respuesta con `language`.
- `ogr_data/api/ops/catalog.py` — `languages` en `report_sections`.
- `ogr_data/mcp_server/server.py` y `guide.py` — argumento y textos.
- `tests/test_i18n.py` — también busca claves en `api/render.py` y
  `api/ops/output.py` (para que la clave nueva no salga como muerta ni
  falte); `tests/test_spec_038.py` — la ruta citada en su docstring.
- Documentación que nombra la ruta de los diccionarios (**necesita tu
  OK** por tocar `AGENTS.md` y las skills): `AGENTS.md` (tabla de
  estructura, regla 2 y «español solo en `gui/i18n/`» → `ogr_data/i18n/`),
  `.claude/skills/sdd-plan/SKILL.md` y `spec/features/000-plantilla/plan.md`.

## Textos nuevos

Uno solo, en `ogr_data/i18n/es_report.py`:

- «no envelope to draw in this space» → «sin envolvente que dibujar en
  este espacio» (propuesta; dime si prefieres otra redacción).

Todo lo demás (títulos de gráficas, ejes, «Strength Graphs», textos del
informe) ya tiene su español y se reutiliza (U14).

## Modelo de datos

Sin cambios en `.ogrdata`, portapapeles ni `ogr_data/data/`.

## Validación numérica

No hay fórmula nueva: la spec no cambia ningún número. La comprobación es
de invariancia: el mismo informe en inglés y en español tiene las mismas
cifras en todas las celdas de tabla (cambiando «,» por «.»), como el test
`test_view_numbers_same_in_both_languages` de la spec 038. No hace falta
referencia externa (regla 1): no se valida un cálculo.

## Estrategia de tests

Archivo nuevo `tests/test_spec_039.py`; todos sin Qt salvo los marcados.

- **RF-1**: informe en «es» por la API con un material de roca, uno de
  suelo y una vista: títulos de sección, nombres de criterio y de
  parámetros, grupos de resultados y «Sí»/«No» en español; coma decimal
  en las celdas; `<html lang="es">`.
- **RF-2**: «es», «ES», «Es», «en», «EN» aceptados; «ES» da lo mismo que
  «es» (salvo la fecha).
- **RF-3**: «es-ES», «es_MX», «spanish», «español», «fr», «» y un número
  rechazados con `InvalidArgument` cuyo mensaje lista «en» y «es»; no se
  crea el archivo ni la carpeta, y un archivo que ya existía con
  `overwrite=true` queda intacto.
- **RF-4**: sin idioma, informe en inglés y respuesta `language == "en"`;
  con la ventana en español en el mismo proceso (`gui.i18n.set_language("es")`,
  restaurado después) sigue saliendo en inglés; «en» explícito da el mismo
  documento que sin idioma (salvo la fecha).
- **RF-5 / U14** (offscreen): el mismo proyecto, la misma vista
  (pestaña de resistencia) y las mismas secciones, informe de la ventana y
  de la API, en inglés y en español: iguales tras quitar las imágenes y la
  fecha. Es también la evidencia de la lista UX.
- **RF-6**: con la figura de `render`: ejes y aviso en español, marcas con
  coma; en inglés, la figura y el PNG idénticos a los de hoy (la llamada
  sin idioma y con «en» dan los mismos bytes). Pies de las vistas en el
  idioma pedido.
- **RF-7**: `catalog("report_sections")["languages"] == ["en", "es"]`; la
  descripción de la herramienta MCP y la guía nombran los dos códigos.
- **RF-8**: la respuesta trae `language` normalizado y los títulos de
  `views` como están en el informe.
- **Capas**: el test de `test_api.py` que prohíbe PySide6 y `ogr_data.gui`
  sigue en verde con el informe en español (se añade la llamada con «es»
  a ese subproceso).
- **Idioma**: los tests que cambian el idioma de la ventana lo restauran
  (regla 5). Tema: no aplica (la API dibuja siempre en claro).
- Los tests existentes de `report_generate` (`test_api`, `test_spec_032`,
  `test_spec_037`) no fijan títulos ni pies; si alguno cambia por la
  decisión del título, se dice antes de tocarlo (regla 6).

## Riesgos

- **Cambio visible en el informe en inglés de la API** (título de la vista
  y pies de las gráficas). Es lo que pide RF-5; si prefieres que el inglés
  no cambie nada, hay que relajar RF-5 en la spec (los títulos y pies
  seguirían distintos de la ventana).
- **Mover los diccionarios** toca muchos importadores indirectos; el
  reexporte de `gui.i18n` lo evita, y `test_i18n` comprueba que cada clave
  sigue teniendo su español.
- **RF-5 puede revelar diferencias** entre el proyecto de la ventana y el
  del espacio de trabajo de la API (algo que la ventana añade al informe y
  la API no). Si aparece, se reporta antes de corregirlo (regla 6).
- **El formateador de marcas**: el de matplotlib puede escribir notación
  científica o un desplazamiento («1e3», «+2.5»); solo se cambia el punto
  entre dos dígitos, así que el exponente no se toca.
