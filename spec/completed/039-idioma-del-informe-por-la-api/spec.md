# Spec 039 — El informe de la API y el MCP, también en español

> Estado: hecha (2026-12-03): implementada (T1–T8) y validada (T9), con RF-8. Abierta a
> petición de la propietaria al cerrar la spec 037; entrevista hecha el
> 2026-12-03 (decisiones al final).

## Contexto y objetivo

La ventana genera el informe HTML en su idioma (inglés o español, spec
024): textos, nombres de criterios y de parámetros, y la coma decimal en
las tablas en español. La operación `report_generate` de la API, y su
herramienta del servidor MCP, **no tienen opción de idioma**: el informe
sale siempre en inglés y con punto decimal. Visto al implementar la spec
037 (2026-12-03, corrección de su T6).

Un agente de IA que prepara un informe para un cliente de habla hispana
no puede entregarlo en español, aunque el programa ya tiene todas las
traducciones del informe. Un dato del contexto para el plan: esas
traducciones viven hoy en la capa de la interfaz, y la API no puede
depender de ella (`AGENTS.md`, capas `core → api → {gui, mcp_server}`).

## Usuarios / actores

- Un agente de IA que genera el informe por el MCP.
- Quien automatiza informes con la API de Python.

## Historias de usuario

- H1: Como agente de IA quiero pedir el informe en español, para
  entregarlo en el idioma del cliente sin traducirlo a mano.
- H2: Como usuario de la API quiero que un informe en español generado por
  la API sea igual que el que genera la ventana en español.

## Requisitos funcionales (EARS)

- **RF-1** (opcional): DONDE quien llama a `report_generate` (API o MCP)
  indique el idioma del informe, EL SISTEMA escribirá el informe en ese
  idioma: textos, nombres de criterios, parámetros y grupos de resultados,
  y el separador decimal de ese idioma en las tablas.
- **RF-2** (ubicuo): EL SISTEMA aceptará los mismos idiomas que la
  interfaz (hoy inglés y español), por su código de dos letras («en»,
  «es») sin distinguir mayúsculas de minúsculas.
- **RF-3** (no deseado): SI se pide un idioma con cualquier otra forma
  (un idioma que el programa no tiene, una región como «es-ES» o un nombre
  como «spanish»), ENTONCES EL SISTEMA rechazará la llamada con un error
  que diga los idiomas disponibles, sin escribir ni sobrescribir ningún
  archivo.
- **RF-4** (estado): MIENTRAS no se indique idioma, EL SISTEMA escribirá
  el informe en inglés, como hoy, sea cual sea el idioma guardado de la
  ventana o el del sistema operativo.
- **RF-5** (ubicuo): EL SISTEMA escribirá por la API, para el mismo
  proyecto, las mismas secciones y el mismo idioma, los mismos textos y
  tablas que la ventana, salvo la fecha de generación y las imágenes de
  las gráficas (la API dibuja las suyas).
- **RF-6** (opcional): DONDE el informe de la API lleve vistas, EL
  SISTEMA escribirá sus gráficas en el idioma del informe: ejes, pies de
  figura y textos fijos de la gráfica, con el separador decimal de ese
  idioma en las marcas de los ejes.
- **RF-7** (ubicuo): EL SISTEMA dirá los idiomas disponibles en el
  catálogo de la API (`catalog`) y en la descripción de la herramienta del
  MCP.
- **RF-8** (ubicuo): EL SISTEMA devolverá en la respuesta de
  `report_generate` el idioma con que escribió el informe.

## Requisitos no funcionales

- Ningún número cambia; solo el idioma de los textos y el separador
  decimal.
- Sin dependencias nuevas.
- Las respuestas de la API (claves, mensajes de error) siguen en inglés,
  como hoy (spec 024: código, API, MCP y ficheros en inglés).

## UX

No toca la ventana. Regla que aplica al documento de salida:

- U14 Una palabra por concepto: el informe en español de la API usa las
  mismas palabras que el de la ventana.

Lista de comprobación (se marca al validar):

- [x] U14 El informe en español de la API y el de la ventana dicen lo
  mismo con las mismas palabras (`test_api_report_matches_window`, en
  inglés y en español; revisado a ojo el 2026-12-03).

## Casos límite

- «ES» o «En»: se aceptan (RF-2). «es-ES», «es_MX», «spanish»,
  «español» o una cadena vacía: se rechazan con la lista (RF-3).
- La ventana guardada en español y la llamada sin idioma: el informe sale
  en inglés (RF-4); la API no lee los ajustes de la ventana.
- Un informe en inglés pedido explícitamente («en»): idéntico al que sale
  sin indicar idioma, salvo la fecha.
- Los nombres de los materiales y de los estados de rotura en la leyenda
  de las gráficas: no se traducen (son del usuario).
- Un proyecto con nombres de materiales o títulos en otro idioma: no se
  traducen (son del usuario).

## Fuera de alcance

- Otras salidas de la API en español (las imágenes de `render_envelope`,
  los textos de `material_get`, los mensajes de error).
- Fijar el idioma una vez para toda la sesión del servidor MCP (una
  opción al arrancarlo): el idioma se da en cada llamada.
- Formas alternativas del idioma (región, nombre del idioma).
- Idiomas nuevos además del inglés y el español.
- Lo que deja la ventana en inglés dentro de las vistas (spec 038).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Un informe en español generado por el MCP, comparado a ojo con el de la
  ventana para el mismo proyecto.

## Decisiones de la entrevista (2026-12-03)

1. Sin idioma indicado, el informe sale en inglés, como hoy (RF-4): nada
   cambia para quien ya lo usa y el resultado no depende de la máquina.
2. Solo el código de dos letras, sin distinguir mayúsculas (RF-2, RF-3).
3. Las gráficas de las vistas que crea la API, en el idioma del informe
   (RF-6), como las de la ventana desde la spec 038.
4. El idioma se da en cada llamada; no hay opción de arranque del
   servidor MCP (fuera de alcance).
