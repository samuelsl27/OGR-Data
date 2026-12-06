# Spec 042 — Variables de los ejes en las «Stress Path Graphs»

> Estado: borrador (2026-12-06). Abierta al cerrar la spec 021, que lo
> dejó fuera de alcance para una ampliación de la 016 (ya cerrada: según
> `AGENTS.md`, ampliar una spec cerrada es una spec nueva). Decisión de la
> propietaria del 2026-12-06. Falta la entrevista (`/sdd-spec`) y la
> aprobación.

## Contexto y objetivo

La pestaña «Stress Path Graphs» dibuja siempre las mismas cuatro
gráficas, con las rutas de tensión (spec 021) y los ensayos simulados
(spec 013). En el programa de referencia, el editor de gráfica tiene un
«Axis Type» por eje con 27 variables: componentes de deformación y de
tensión, deformación y tensión axiales, deformación volumétrica y
desviadora, p, q, σ1, σ2, σ3, presión de poros y tensiones totales. Su
editor permite además añadir gráficas. Visto en el análisis del programa
de referencia (plan de la spec 016, «Ampliaciones detectadas»).

## Usuarios / actores

- Geotécnico que compara ensayos simulados con datos de laboratorio en
  los ejes que usa su laboratorio.

## Historias de usuario

- H1: Como geotécnico quiero dibujar σ1 frente a la deformación axial, o
  la presión de poros frente a la deformación desviadora, para comparar
  con mis ensayos en sus propios ejes.

## Requisitos funcionales (EARS)

- **RF-1** (evento): CUANDO el usuario elija en el editor de gráfica
  (spec 016) la variable del eje X o del eje Y de una «Stress Path Graph»,
  EL SISTEMA la redibujará con esa variable para todas sus series.
- **RF-2** (ubicuo): EL SISTEMA ofrecerá como variables las que puede
  calcular para rutas y ensayos. [NECESITA ACLARACIÓN: ¿las 27 del
  programa de referencia, o solo las que OGR ya calcula (εa, εv, εq, p,
  q, σ1, σ3, u)?]
- **RF-3** (ubicuo): EL SISTEMA rotulará cada eje con el nombre y la
  unidad de su variable, en la unidad de pantalla (spec 017) y en el
  idioma de la ventana.
- **RF-4** (no deseado): SI una serie no tiene datos de la variable
  elegida (por ejemplo la presión de poros en un ensayo drenado, o una
  ruta que no se dibuja, spec 021), ENTONCES EL SISTEMA la omitirá en esa
  gráfica y lo dirá en la leyenda o en una nota.
- **RF-5** (ubicuo): EL SISTEMA guardará la elección de variables en el
  proyecto y la recuperará al abrirlo.
- **RF-6** (evento): CUANDO se exporte la gráfica (CSV, imagen) o se
  añada al informe, EL SISTEMA usará las variables elegidas.

## Requisitos no funcionales

- **Validación numérica (regla 1)**: cada variable nueva se comprueba
  contra su definición en un caso de solución cerrada (por ejemplo, un
  triaxial elástico drenado), no contra lo que el programa dibuja hoy.
- El formato `.ogrdata` gana la elección de ejes: se cambia antes la spec
  007/011 y los ficheros viejos siguen abriendo con las cuatro gráficas
  de hoy.
- EN/ES en todos los nombres de variables.
- Redibuja en < 400 ms al cambiar una variable (U17).

## UX

- U14: una palabra por concepto, la misma que en los ejes de hoy.
- U10: las variables sin datos para ninguna serie no se ofrecen, o se
  ofrecen desactivadas con su motivo. [NECESITA ACLARACIÓN: ¿cuál de
  las dos?]

Lista de comprobación (se marca al validar):

- [ ] Ejes rotulados con nombre y unidad en los dos idiomas.
- [ ] Ninguna serie desaparece sin que se diga.

## Casos límite

- La misma variable en los dos ejes.
- Rutas no drenadas: tensiones efectivas frente a totales (spec 021).
- La animación (spec 013c) con ejes cambiados: el punto actual sigue a
  las variables elegidas.

## Fuera de alcance

- Añadir gráficas a la pestaña (el «+» del programa de referencia).
  [NECESITA ACLARACIÓN: ¿dentro o fuera?]
- Que la segunda gráfica pase sola a presión de poros cuando todas las
  rutas son no drenadas (no verificado en el programa de referencia).
- El botón de exportación a Excel del proyecto entero.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Demostración manual en los dos idiomas y los dos temas.

## Dudas abiertas

- Las marcadas arriba.
