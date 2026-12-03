# Spec 039 — El informe de la API y el MCP, también en español

> Estado: borrador (2026-12-03). Abierta a petición de la propietaria al
> cerrar la spec 037; la entrevista (fase 1) y la clarificación quedan para
> la próxima sesión: ver «Dudas abiertas».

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
  interfaz (hoy inglés y español).
- **RF-3** (no deseado): SI se pide un idioma que el programa no tiene,
  ENTONCES EL SISTEMA rechazará la llamada con un error que diga los
  idiomas disponibles, sin escribir ningún archivo.
- **RF-4** (estado): MIENTRAS no se indique idioma, EL SISTEMA
  [NECESITA ACLARACIÓN: ver duda 1].
- **RF-5** (ubicuo): EL SISTEMA dará el mismo informe, en el mismo idioma,
  por la API que por la ventana para el mismo proyecto, las mismas
  secciones y las mismas vistas (salvo la fecha de generación).
- **RF-6** (ubicuo): EL SISTEMA dirá los idiomas disponibles en el
  catálogo de la API (`catalog`) y en la descripción de la herramienta del
  MCP.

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

- [ ] U14 El informe en español de la API y el de la ventana dicen lo
  mismo con las mismas palabras.

## Casos límite

- Un idioma escrito con otra forma («ES», «spanish», «es-ES»):
  [NECESITA ACLARACIÓN: ver duda 2].
- Imágenes de las vistas (gráficas) creadas por la API: sus títulos y ejes
  en el idioma pedido o en inglés: [NECESITA ACLARACIÓN: ver duda 3].
- Un proyecto con nombres de materiales o títulos en otro idioma: no se
  traducen (son del usuario).

## Fuera de alcance

- Otras salidas de la API en español (las imágenes de `render_envelope`,
  los textos de `material_get`, los mensajes de error).
- Idiomas nuevos además del inglés y el español.
- Lo que deja la ventana en inglés dentro de las vistas (spec 038).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Un informe en español generado por el MCP, comparado a ojo con el de la
  ventana para el mismo proyecto.

## Dudas abiertas

Preguntas de la entrevista (fase 1), para la próxima sesión, de una en una:

1. Sin idioma indicado, ¿el informe sale en inglés (como hoy, nada cambia
   para quien ya lo usa), en el idioma guardado de la ventana, o en el del
   sistema operativo?
2. ¿Se aceptan formas alternativas del idioma («ES», «es-ES», «spanish»)
   o solo el código exacto («en», «es»)?
3. Las gráficas de las vistas que crea la API, ¿con títulos y ejes en el
   idioma del informe (como la ventana en español) o en inglés?
4. ¿El idioma también se puede fijar una vez para toda la sesión del
   servidor MCP (una opción al arrancarlo), además de en cada llamada?
