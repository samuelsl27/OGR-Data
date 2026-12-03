# Spec 038 — Las vistas del informe, enteras en el idioma del informe

> Estado: borrador (2026-12-03). Abierta a petición de la propietaria al
> cerrar la spec 037; la entrevista (fase 1) y la clarificación quedan para
> la próxima sesión: ver «Dudas abiertas».

## Contexto y objetivo

Al validar la spec 037 (2026-12-03) se vio que el informe en español deja
textos en inglés dentro de las **vistas de gráficas** («Graph Views» /
«Vistas de gráfica»). Medido con un material de roca (Hoek-Brown
generalizado por defecto) y dos vistas, una de cada pestaña:

- **Con la ventana en español** (el caso normal: el informe sale en el
  idioma de la ventana), la tabla de parámetros de la vista escribe dos
  valores en inglés: «Residual igual a pico: **Yes**» y «Método de Erm:
  **Generalized Hoek & Diederichs (2006)**». Los dos tienen ya su
  traducción («Sí», «Hoek & Diederichs generalizado (2006)»), y la sección
  «Defined Material Models» los escribe bien traducidos: la vista guarda
  sus valores ya escritos en inglés y el informe solo traduce el nombre de
  cada fila.
- **Con la ventana en inglés al añadir la vista y en español al generar el
  informe** (se cambió de idioma entre medias), además quedan en inglés el
  título de la vista («Rock - Strength Graphs»), los títulos de las
  gráficas («Principal Stresses», «Axial Stress vs Axial Strain»…) y sus
  pies de figura: son una instantánea tomada en el idioma de la ventana.

Un informe en español con palabras sueltas en inglés parece descuidado, y
un «Yes» en una tabla de parámetros se lee como un dato del programa, no
como texto.

## Usuarios / actores

- Quien genera el informe en español para entregarlo.
- Quien trabaja con la interfaz en un idioma y entrega el informe en otro.

## Historias de usuario

- H1: Como autor de un informe en español quiero que las tablas de las
  vistas digan «Sí» y los nombres de las opciones en español, igual que la
  sección de modelos de material, para no corregirlo a mano.
- H2: Como usuario que cambia de idioma quiero [NECESITA ACLARACIÓN: ver
  duda 1].

## Requisitos funcionales (EARS)

- **RF-1** (ubicuo): EL SISTEMA escribirá en el idioma del informe los
  valores de texto de la tabla de parámetros de cada vista (sí/no y las
  opciones de las listas), igual que los escribe en «Defined Material
  Models».
- **RF-2** (ubicuo): EL SISTEMA dejará sin traducir los valores que no son
  texto de la interfaz: números, unidades y nombres propios que la
  interfaz tampoco traduce.
- **RF-3** (estado): MIENTRAS el idioma del informe sea distinto del de la
  ventana al añadir la vista, EL SISTEMA [NECESITA ACLARACIÓN: ver duda 1]
  el título de la vista, los títulos de sus gráficas y sus pies de figura.

## Requisitos no funcionales

- Ningún número cambia; el separador decimal sigue la regla de hoy
  (coma en español, solo en las celdas de las tablas).
- Idiomas: inglés y español; ningún texto nuevo sin su traducción.
- La vista sigue siendo una instantánea: sus valores no cambian si
  después se edita el material (spec 015).

## UX

Toca un documento de salida. Reglas que aplican:

- U14 Una palabra por concepto: el mismo texto en la ventana, en la vista
  y en «Defined Material Models».

Lista de comprobación (se marca al validar):

- [ ] U14 Ningún texto de la interfaz en inglés dentro de un informe en
  español (y al revés).

## Casos límite

- Una vista añadida con la ventana en español y un informe generado en
  inglés (el caso inverso de RF-3).
- Valores que son a la vez texto en inglés y nombre propio (el nombre de
  un material, el título que el usuario dio a una vista): no se traducen.
- [NECESITA ACLARACIÓN: ver duda 2] las vistas de la pestaña «Stress Path
  Graphs», cuyas gráficas tienen leyendas con nombres de ensayos.

## Fuera de alcance

- El idioma de los informes que genera la API o el MCP (spec 039).
- Traducir textos bibliográficos o nombres de métodos que la interfaz deja
  en su idioma original (spec 024).
- Cualquier otro cambio de contenido o diseño del informe.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Un informe en español y otro en inglés, con vistas de las dos pestañas,
  revisados a ojo sin textos en el otro idioma.

## Dudas abiertas

Preguntas de la entrevista (fase 1), para la próxima sesión, de una en una:

1. Si la vista se añadió en un idioma y el informe se genera en otro, ¿el
   título de la vista, los títulos de las gráficas y los pies de figura se
   pasan al idioma del informe (habría que volver a dibujar las gráficas),
   se dejan como se tomaron (la vista es una instantánea), o se avisa al
   generar el informe?
2. ¿Entran las leyendas de las gráficas de «Stress Path Graphs» (nombres
   de ensayos que pone el usuario mezclados con textos del programa)?
3. ¿Un título de vista que el usuario renombró en «Manage Report View» se
   deja siempre como lo escribió? (Parece obvio que sí; confirmar.)
