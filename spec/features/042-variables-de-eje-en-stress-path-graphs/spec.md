# Spec 042 — Variables de los ejes en las «Stress Path Graphs», y gráficas que se añaden y se quitan

> Estado: aprobada (2026-12-06). Abierta al cerrar la spec 021, que lo
> dejó fuera de alcance para una ampliación de la 016 (ya cerrada: según
> `AGENTS.md`, ampliar una spec cerrada es una spec nueva). Entrevista
> hecha el 2026-12-06 (decisiones al final).

## Contexto y objetivo

La pestaña «Stress Path Graphs» dibuja siempre las mismas cuatro gráficas
(q–p, tensión axial–deformación axial, deformación volumétrica–
deformación axial y q–deformación desviadora) con las rutas de tensión
(spec 021) y los ensayos simulados (spec 013). En el programa de
referencia, el editor de gráfica tiene un «Axis Type» por eje con 27
variables y un «+» para añadir gráficas (plan de la spec 016,
«Ampliaciones detectadas»). Quien compara simulaciones con su laboratorio
necesita los ejes de su laboratorio: σ1 frente a la deformación axial, la
presión de poros frente a la deformación desviadora, una componente de
corte en un ensayo de corte simple…

## Usuarios / actores

- Geotécnico que compara ensayos simulados y rutas con datos de
  laboratorio en sus propios ejes.

## Historias de usuario

- H1: Como geotécnico quiero elegir la variable de cada eje de una gráfica
  de rutas, para dibujarla como la dibuja mi laboratorio.
- H2: Como geotécnico quiero añadir una gráfica más (o quitar una que no
  uso) sin perder las otras.
- H3: Como geotécnico quiero que el proyecto recuerde mis gráficas.

## Requisitos funcionales (EARS)

Variables de los ejes:

- **RF-1** (evento): CUANDO el usuario elija en el editor de gráfica
  (spec 016) la variable del eje X o del eje Y de una gráfica de la
  pestaña, EL SISTEMA la redibujará con esa variable para todas sus
  series.
- **RF-2** (ubicuo): EL SISTEMA ofrecerá en cada eje las 27 variables del
  programa de referencia: las seis componentes de tensión efectiva (XX,
  YY, ZZ, XY, YZ, XZ) y las seis de deformación, la tensión y la
  deformación axiales, la deformación volumétrica y la desviadora, p, q,
  σ1, σ2, σ3, la presión de poros y las tensiones totales.
  [NECESITA ACLARACIÓN en el plan: la lista exacta de las 27, leída del
  programa de referencia, y qué «tensiones totales» incluye.]
- **RF-3** (ubicuo): EL SISTEMA rotulará cada eje con el nombre de su
  variable y su unidad, en la unidad de pantalla (spec 017) y en el
  idioma de la ventana.
- **RF-4** (no deseado): SI una serie no tiene la variable elegida (por
  ejemplo σ2 o una componente de corte en una ruta introducida a mano, o
  una ruta que no se dibuja, spec 021), ENTONCES EL SISTEMA no la
  dibujará en esa gráfica y lo dirá en una nota bajo ella con el nombre
  de la serie y la variable que le falta.
- **RF-5** (ubicuo): EL SISTEMA dibujará la presión de poros de un ensayo
  drenado como cero (sí la tiene), no la omitirá.

Añadir y quitar gráficas:

- **RF-6** (evento): CUANDO el usuario añada una gráfica, EL SISTEMA la
  pondrá en la pestaña con los ejes que elija y repartirá todas en una
  rejilla que se ve sin desplazar a 1366×768 con hasta seis gráficas.
  [NECESITA ACLARACIÓN en el plan: el número máximo de gráficas.]
- **RF-7** (evento): CUANDO el usuario quite una gráfica, EL SISTEMA la
  retirará (se deshace como cualquier edición, spec 023); SI es la
  última, ENTONCES EL SISTEMA no la quitará y dirá por qué.
- **RF-8** (ubicuo): EL SISTEMA ofrecerá añadir, quitar y «Restore default
  graphs» («Restaurar las gráficas por defecto») en la barra de menús
  (regla 3) además del editor.

Guardar y salidas:

- **RF-9** (ubicuo): EL SISTEMA guardará en el proyecto qué gráficas hay y
  la variable de cada eje, y las recuperará al abrirlo.
- **RF-10** (ubicuo): EL SISTEMA abrirá un proyecto nuevo, o uno guardado
  antes de esta spec, con las cuatro gráficas de hoy.
- **RF-11** (evento): CUANDO se exporte una gráfica (CSV, imagen) o se
  añada al informe (spec 015), EL SISTEMA usará sus variables.
- **RF-12** (estado): MIENTRAS la animación de un ensayo esté activa (spec
  013c), EL SISTEMA marcará el punto actual en cada gráfica con sus
  variables.

## Requisitos no funcionales

- **Validación numérica (regla 1)**: cada variable se comprueba contra su
  definición en casos de solución cerrada (un triaxial elástico drenado y
  uno de corte simple elástico), no contra lo que el programa dibuja hoy.
- Regla 7: un test demuestra que cambiar la variable de un eje cambia los
  datos dibujados.
- El formato `.ogrdata` gana la disposición de las gráficas: se cambia
  antes la spec 007/011 y los ficheros viejos siguen abriendo (RF-10).
- EN/ES en los nombres de las 27 variables.
- Redibuja en < 400 ms al cambiar una variable (U17).

## UX

- U14: una palabra por concepto: los nombres de las variables son los
  mismos en el desplegable, el eje, la nota y el informe.
- U15: ninguna serie desaparece sin que se diga (RF-4).
- U5: añadir, quitar y cambiar ejes se deshacen.
- U1: con seis gráficas todas se ven sin desplazar a 1366×768.

Lista de comprobación (se marca al validar):

- [ ] Ejes rotulados con nombre y unidad en los dos idiomas.
- [ ] Ninguna serie desaparece sin que se diga.
- [ ] Añadir, quitar y restaurar están en un menú y se deshacen.

## Casos límite

- La misma variable en los dos ejes: se dibuja (una recta).
- Rutas no drenadas: tensiones efectivas en las componentes y totales en
  las «totales» (spec 021).
- Un proyecto sin rutas ni ensayos: las gráficas vacías dicen cómo
  llenarlas (U6), con sus ejes elegidos.
- Quitar la gráfica que tiene la animación activa.

## Fuera de alcance

- Que la segunda gráfica pase sola a presión de poros cuando todas las
  rutas son no drenadas (no verificado en el programa de referencia).
- El botón de exportación a Excel del proyecto entero.
- Variables calculadas a medida por el usuario (fórmulas).
- Guardar la disposición en las preferencias del programa (va en el
  proyecto).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Demostración manual en los dos idiomas y los dos temas.

## Decisiones de la entrevista (2026-12-06)

1. Las 27 variables del programa de referencia (RF-2).
2. Una serie sin la variable elegida se omite con una nota; el
   desplegable no desactiva nada (RF-4, RF-5).
3. Se pueden añadir y quitar gráficas (RF-6 a RF-8).
4. La disposición se guarda en el proyecto; los proyectos nuevos y viejos
   empiezan con las cuatro de hoy (RF-9, RF-10).
