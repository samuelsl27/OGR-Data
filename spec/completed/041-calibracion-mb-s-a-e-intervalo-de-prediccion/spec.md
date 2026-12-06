# Spec 041 — Calibración: ajuste por mb, s y a, intervalo de predicción y material de solo lectura

> Estado: hecha (2026-12-06): implementada (T1–T11) y validada (T12). Abierta al cerrar la spec 014 con sus
> tres pendientes; entrevista hecha el 2026-12-06 (decisiones al final).

## Contexto y objetivo

La calibración (spec 014) crea un material nuevo ajustado a varios
estados de rotura. Le quedaron tres cosas del diálogo del programa de
referencia:

1. **Ajuste por mb, s y a**. Con datos de macizo, OGR ajusta GSI y mi
   (σci y D fijos) porque el Hoek-Brown generalizado no se podía definir
   por mb, s y a. Desde la spec 028 sí se puede, y el programa de
   referencia antiguo ajustaba directamente mb, s y a.
2. **Intervalo de predicción** (casilla y %). El programa de referencia
   lo ofrece, pero no se ha verificado qué calcula. Es estadística de
   regresión no lineal estándar (Seber y Wild 1989; Draper y Smith 1998):
   la banda en que caería, con esa probabilidad, un ensayo nuevo.
3. **Material calibrado de solo lectura**, como en el programa de
   referencia: hoy en OGR se puede editar.

## Usuarios / actores

- Geotécnico que ajusta un criterio a ensayos de laboratorio o de macizo.
- Un agente de IA que calibra por la API o el MCP.

## Historias de usuario

- H1: Como geotécnico quiero ajustar mb, s y a a datos de macizo sin pasar
  por GSI y mi, para no suponer una relación entre ellos que mis datos no
  dicen.
- H2: Como geotécnico quiero ver la banda en que caería un ensayo nuevo
  con una probabilidad dada, para juzgar la dispersión del ajuste.
- H3: Como geotécnico quiero que el material calibrado no cambie por
  error, para que siga siendo el resultado del ajuste.

## Requisitos funcionales (EARS)

Ajuste por mb, s y a:

- **RF-1** (opcional): DONDE el tipo de datos sea «Rock Mass Data» y el
  criterio Hoek-Brown generalizado, EL SISTEMA permitirá elegir qué se
  ajusta, con σci y D fijos: «GSI y mi» (como hoy), «mb, s, a» o «mb y s
  (a = 0,5)».
- **RF-2** (evento): CUANDO se calibre por «mb, s, a» o «mb y s (a = 0,5)»,
  EL SISTEMA creará un material Hoek-Brown generalizado con «Define by» =
  «mb, s, a» (spec 028) y los valores ajustados (a = 0,5 exacto en la
  segunda).
- **RF-3** (no deseado): SI el ajuste libre da mb, s o a fuera de los
  límites de Hoek et al. (2002), ENTONCES EL SISTEMA dará el óptimo dentro
  de los límites y lo dirá, como ya hace con c ≥ 0 (spec 014).

Intervalo de predicción:

- **RF-4** (opcional): DONDE el usuario marque «Prediction Interval»
  («Intervalo de predicción») con un porcentaje, EL SISTEMA guardará con
  el material calibrado su intervalo de predicción de ese nivel.
- **RF-5** (estado): MIENTRAS un material calibrado tenga intervalo de
  predicción, EL SISTEMA dibujará en las gráficas de resistencia sus dos
  curvas, discontinuas y del color del material, con una entrada en la
  leyenda que diga el nivel («intervalo de predicción del 95 %»).
- **RF-6** (ubicuo): EL SISTEMA incluirá el intervalo en el informe (spec
  015): sus curvas en las vistas de gráficas y el nivel en los datos del
  material.
- **RF-7** (no deseado): SI hay tan pocos puntos como parámetros
  ajustados (o menos), ENTONCES EL SISTEMA no calculará el intervalo y
  dirá por qué en el diálogo, sin impedir la calibración.
- **RF-8** (no deseado): SI el porcentaje no está entre 50 y 99,9 %,
  ENTONCES EL SISTEMA no aceptará la calibración y dirá el rango válido.

Material calibrado de solo lectura:

- **RF-9** (ubicuo): EL SISTEMA creará el material calibrado de solo
  lectura: sus parámetros se ven pero no se editan, y el formulario dice
  por qué («calibrado a partir de ensayos»).
- **RF-10** (ubicuo): EL SISTEMA permitirá cambiar el nombre y el color de
  un material calibrado.
- **RF-11** (evento): CUANDO el usuario elija «Duplicate as editable»
  («Duplicar como editable»), EL SISTEMA creará una copia normal y
  editable, sin marca de calibrado ni intervalo, y la seleccionará.
- **RF-12** (ubicuo): EL SISTEMA abrirá los proyectos guardados antes de
  esta spec con todos sus materiales editables, como hasta ahora.

API y MCP:

- **RF-13** (ubicuo): EL SISTEMA ofrecerá por la API y el MCP la elección
  de qué se ajusta (RF-1), el intervalo (RF-4), la marca de solo lectura
  y la copia editable (RF-11); una edición por la API de los parámetros
  de un material calibrado se rechazará con un error que diga por qué.

## Requisitos no funcionales

- **Validación numérica (regla 1)**:
  - mb, s, a y mb, s (a = 0,5): puntos generados sin ruido con la
    ecuación de Hoek et al. (2002) a partir de unos mb, s y a conocidos;
    el ajuste debe recuperarlos (solución cerrada).
  - Intervalo de predicción: los conjuntos de referencia de regresión no
    lineal del NIST (Statistical Reference Datasets), con parámetros y
    desviaciones típicas certificados, y un ejemplo resuelto de intervalo
    de predicción de Draper y Smith (1998). Si ese ejemplo no está
    accesible al hacer el plan, se dice y se busca otro publicado antes de
    implementar.
- El formato `.ogrdata` gana la marca de calibrado y el intervalo del
  material: se cambia antes la spec 007/011, y los ficheros viejos siguen
  abriendo (RF-12).
- EN/ES en todo texto nuevo.
- Regla 7: un test demuestra que cambiar el porcentaje mueve las curvas
  del intervalo, y que cada opción de RF-1 mueve el resultado.

## UX

- U15 (transparencia) y U11 (tooltip): un campo de solo lectura dice por
  qué lo es.
- U10: la elección de qué se ajusta solo aparece cuando aplica (datos de
  macizo y Hoek-Brown generalizado).
- U5: «Duplicar como editable» se deshace como cualquier edición.
- U14: «intervalo de predicción» se llama igual en el diálogo, la leyenda,
  el informe y la API.

Lista de comprobación (se marca al validar):

- [x] El motivo del solo lectura se ve sin abrir nada más.
- [x] La elección de qué se ajusta solo aparece con datos de macizo y GHB.
- [x] Las curvas del intervalo se distinguen de la envolvente y la
  leyenda dice el nivel, en los dos temas.

## Casos límite

- Todos los puntos sobre la envolvente: el intervalo se reduce a la
  propia curva (se dibuja y no da error).
- Un material calibrado sin intervalo (casilla sin marcar): solo lectura,
  sin curvas extra.
- Copiar un material calibrado al portapapeles (spec 005): se copian sus
  parámetros; el destino no recibe la marca ni el intervalo.
- Deshacer la calibración (spec 023): el material calibrado desaparece
  entero, con su intervalo.

## Fuera de alcance

- Intervalos de confianza de los parámetros por separado.
- Ajustar σci junto con mb, s y a.
- Marcar como calibrados los materiales de proyectos viejos (RF-12).
- Un gráfico de vista previa en el diálogo de calibración.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- La referencia numérica acordada para cada parte, reproducida en un test.
- Demostración manual del diálogo y de las curvas en los dos idiomas y los
  dos temas.

## Decisiones de la entrevista (2026-12-06)

1. El intervalo se ve en las gráficas principales y en el informe, no en
   el diálogo (RF-4 a RF-6).
2. Para cambiar un calibrado: «Duplicar como editable»; nombre y color sí
   se cambian en el original (RF-9 a RF-11).
3. Los proyectos viejos siguen con sus materiales editables (RF-12).
4. Tres opciones de qué se ajusta, con «mb y s (a = 0,5)» (RF-1, RF-2).
5. Referencias: solución cerrada para mb, s, a; NIST StRD y Draper y
   Smith (1998) para el intervalo.
