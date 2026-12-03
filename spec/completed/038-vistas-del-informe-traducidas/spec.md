# Spec 038 — Las vistas del informe, enteras en el idioma del informe

> Estado: hecha (2026-12-03): implementada (T1–T10) y validada (T11). Abierta a petición de la propietaria al
> cerrar la spec 037.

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
  cada fila. Por la misma causa, un campo de tabla (las tablas de
  endurecimiento del cono y del casquete) sale como «3 rows: (…)», y la
  lista de resultados de una vista sin grupos, con sus textos en inglés.
- **Con la ventana en inglés al añadir la vista y en español al generar el
  informe** (se cambió de idioma entre medias), además quedan en inglés el
  título de la vista («Rock - Strength Graphs»), los títulos de las
  gráficas («Principal Stresses», «Axial Stress vs Axial Strain»…), los
  nombres de sus ejes y sus pies de figura: son una instantánea tomada en
  el idioma de la ventana.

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
- H2: Como usuario que cambia de idioma quiero que las vistas que añadí
  antes salgan en el idioma del informe, títulos y gráficas incluidos,
  para no tener que volver a añadirlas.

## Requisitos funcionales (EARS)

- **RF-1** (ubicuo): EL SISTEMA escribirá en el idioma del informe los
  textos de las tablas de cada vista: los valores sí/no, las opciones de
  las listas, el recuento de filas de los campos de tabla y los textos de
  la lista de resultados, igual que los escribe en «Defined Material
  Models».
- **RF-2** (ubicuo): EL SISTEMA dejará sin traducir los valores que no son
  texto de la interfaz: números, unidades y nombres propios que la
  interfaz tampoco traduce.
- **RF-3** (estado): MIENTRAS el idioma del informe sea distinto del de la
  ventana al añadir la vista, EL SISTEMA escribirá en el idioma del informe
  el título automático de la vista y, en sus gráficas, el título por
  defecto, los nombres de los ejes, el pie de figura y el aviso que la
  gráfica dibuja cuando está vacía (añadido el 2026-12-03, al aprobar el
  plan).
- **RF-4** (ubicuo): EL SISTEMA dejará como los escribió el usuario los
  títulos que él puso: el de una vista renombrada en «Manage Report View»
  y el título propio de una gráfica (opciones de visualización, spec 016).
- **RF-5** (ubicuo): EL SISTEMA dejará sin traducir las leyendas de las
  gráficas, que solo llevan nombres de datos (material, estado de rotura,
  ruta de tensiones, ensayo simulado), también los que propuso el programa
  al crearlos («Path 1», «Test 1»…).

## Requisitos no funcionales

- Ningún número cambia; el separador decimal sigue la regla de hoy
  (coma en español, solo en las celdas de las tablas).
- Idiomas: inglés y español; ningún texto nuevo sin su traducción.
- La vista sigue siendo una instantánea: sus valores y sus gráficas no
  cambian si después se edita el material (spec 015).
- Añadir una vista puede tardar más que hoy (se dibuja en los dos
  idiomas), pero sigue sin pedir nada al usuario.

## UX

Toca un documento de salida. Reglas que aplican:

- U14 Una palabra por concepto: el mismo texto en la ventana, en la vista
  y en «Defined Material Models».

Lista de comprobación (se marca al validar):

- [x] U14 Ningún texto de la interfaz en inglés dentro de un informe en
  español (y al revés).

## Casos límite

- Una vista añadida con la ventana en español y un informe generado en
  inglés (el caso inverso de RF-3).
- Valores que son a la vez texto en inglés y nombre propio (el nombre de
  un material, el título que el usuario dio a una vista): no se traducen
  (RF-2, RF-4).
- Un material que se llama igual que un texto de la interfaz («Material»,
  «Rock»): se escribe tal cual.
- Las leyendas de «Stress Path Graphs» (nombres de rutas y ensayos): no se
  traducen (RF-5).
- La lectura del muestreador («Samples»), hecha de símbolos y números, se
  guarda como se tomó.

## Fuera de alcance

- El idioma de los informes que genera la API o el MCP (spec 039).
- Traducir textos bibliográficos o nombres de métodos que la interfaz deja
  en su idioma original (spec 024).
- Cualquier otro cambio de contenido o diseño del informe.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Un informe en español y otro en inglés, con vistas de las dos pestañas
  añadidas en cada idioma, revisados a ojo sin textos en el otro idioma.

## Decisiones de la entrevista (2026-12-03)

1. Vista añadida en un idioma e informe en otro: título, gráficas y pies
   **pasan al idioma del informe** (se dibujan en los dos idiomas al
   añadir la vista). Descartado dejarlos como se tomaron, con o sin aviso.
2. Las leyendas de «Stress Path Graphs» **no se traducen**: son nombres de
   datos, también los propuestos por el programa.
3. Los títulos que escribe el usuario (vista renombrada, título propio de
   una gráfica) **se dejan siempre como los escribió**, sin aviso.
