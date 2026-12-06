# Spec 041 — Calibración: ajuste por mb, s y a, intervalo de predicción y material de solo lectura

> Estado: borrador (2026-12-06). Abierta al cerrar la spec 014 con sus
> tres pendientes; decisión de la propietaria del 2026-12-06. Falta la
> entrevista (`/sdd-spec`) y la aprobación.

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
   regresión no lineal estándar (Seber y Wild 1989; Draper y Smith 1998).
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

- **RF-1** (opcional): DONDE el tipo de datos sea «Rock Mass Data» y el
  criterio Hoek-Brown generalizado, EL SISTEMA permitirá elegir qué se
  ajusta: «GSI y mi» (como hoy) o «mb, s, a», con σci fijo.
- **RF-2** (evento): CUANDO se calibre por «mb, s, a», EL SISTEMA creará
  un material Hoek-Brown generalizado con «Define by» = «mb, s, a» (spec
  028) y los valores ajustados.
- **RF-3** (no deseado): SI el ajuste libre da mb, s o a fuera de los
  límites de Hoek et al. (2002), ENTONCES EL SISTEMA dará el óptimo dentro
  de los límites y lo dirá, como ya hace con c ≥ 0 (spec 014).
- **RF-4** (opcional): DONDE el usuario marque «Prediction Interval» con
  un porcentaje, EL SISTEMA dibujará las dos curvas del intervalo de
  predicción de ese nivel junto a la envolvente calibrada.
  [NECESITA ACLARACIÓN: ¿solo en la vista previa del diálogo, también en
  las gráficas principales, en el informe?]
- **RF-5** (no deseado): SI hay tan pocos puntos como parámetros (o
  menos), ENTONCES EL SISTEMA no dibujará el intervalo y dirá por qué.
- **RF-6** (ubicuo): EL SISTEMA creará el material calibrado de solo
  lectura: sus parámetros se ven pero no se editan, y el motivo se dice en
  el formulario.
- **RF-7** (evento): CUANDO el usuario quiera cambiar un material
  calibrado, EL SISTEMA le ofrecerá una copia editable.
  [NECESITA ACLARACIÓN: ¿basta con «Duplicar», o hace falta una acción
  para desbloquearlo?]
- **RF-8** (ubicuo): EL SISTEMA ofrecerá RF-1, RF-4 y RF-6 también por la
  API y el MCP.

## Requisitos no funcionales

- **Validación numérica (regla 1)**:
  - mb, s, a: [NECESITA ACLARACIÓN: referencia externa. Candidatas: un
    caso publicado de ajuste de datos de macizo, o puntos generados con
    la ecuación de Hoek et al. (2002) y unos mb, s, a conocidos (una
    solución cerrada: el ajuste debe recuperarlos).]
  - Intervalo de predicción: los conjuntos de referencia de regresión no
    lineal del NIST (StRD), con desviaciones típicas certificadas, y un
    caso de regresión lineal resuelto en Draper y Smith (1998).
- El formato `.ogrdata` gana una marca de «solo lectura» en el material:
  se cambia antes la spec 007/011 y los ficheros viejos siguen abriendo.
- EN/ES en todo texto nuevo.

## UX

- U15 (transparencia) y U11 (tooltip): un campo de solo lectura dice por qué lo es.
- U10: la elección «GSI y mi» / «mb, s, a» solo aparece cuando aplica
  (datos de macizo y Hoek-Brown generalizado).

Lista de comprobación (se marca al validar):

- [ ] El motivo del solo lectura se ve sin abrir nada más.
- [ ] La elección de qué se ajusta solo aparece con datos de macizo y GHB.

## Casos límite

- a fijado en 0,5 (Hoek-Brown original): [NECESITA ACLARACIÓN: ¿opción
  aparte?]
- Todos los puntos sobre la envolvente: el intervalo se reduce a la
  propia curva.
- Un material calibrado antes de esta spec (editable) al abrir un
  proyecto viejo: [NECESITA ACLARACIÓN: ¿pasa a solo lectura o sigue
  editable?]

## Fuera de alcance

- Intervalos de confianza de los parámetros por separado.
- Ajustar σci junto con mb, s y a.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- La referencia numérica acordada para cada parte, reproducida en un test.
- Demostración manual del diálogo en los dos idiomas y los dos temas.

## Dudas abiertas

- Las marcadas arriba.
