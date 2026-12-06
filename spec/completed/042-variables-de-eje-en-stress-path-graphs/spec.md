# Spec 042 — Variables de los ejes en las «Stress Path Graphs», y gráficas que se añaden y se quitan

> Estado: hecha (2026-12-07; validación en `tasks.md`). Aprobada el
> 2026-12-06; revisada contra el código y aprobada de nuevo el 2026-12-06
> (cambios al final). Abierta al cerrar
> la spec 021, que lo dejó fuera de alcance para una ampliación de la 016
> (ya cerrada: según `AGENTS.md`, ampliar una spec cerrada es una spec
> nueva). Entrevista hecha el 2026-12-06 (decisiones al final).

## Contexto y objetivo

La pestaña «Stress Path Graphs» dibuja siempre las mismas cuatro gráficas
(q–p, tensión axial–deformación axial, deformación volumétrica–
deformación axial y q–deformación desviadora) con las rutas de tensión
(spec 021) y los ensayos simulados (spec 013). En el programa de
referencia, el editor de gráfica tiene un «Axis Type» por eje con 27
variables y un «+» para añadir gráficas (plan de la spec 016,
«Ampliaciones detectadas»). Quien compara simulaciones con su laboratorio
necesita los ejes de su laboratorio: σ1 frente a la deformación axial, la
presión intersticial frente a la deformación desviadora, una componente
de corte en un ensayo de corte simple…

Estado del código al revisar la spec (2026-12-06):

- El editor de gráfica (spec 016) solo edita las dos gráficas de
  resistencia; las de rutas no tienen título, rango ni rejilla propios, y
  su menú contextual no abre el editor.
- Las rutas que se dibujan (uniaxial y triaxial con carga axial, spec 021)
  son axisimétricas: el núcleo guarda tensión y deformación axiales y
  radiales, no la presión intersticial de una ruta no drenada.
- Las rutas que no se dibujan y los ensayos cuya simulación falla
  desaparecen de estas gráficas sin decirlo (el aviso de la spec 021 está
  solo en el diálogo de rutas).
- Medido a 1366×768 (ventana de 1366×728) con datos: cada una de las
  cuatro gráficas mide 374×183 px, porque el panel de animación ocupa
  218 px de alto debajo de ellas.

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
  series. El editor, que hoy solo edita las gráficas de resistencia,
  listará también las de rutas, y se abrirá además desde el menú
  contextual de cada una.
- **RF-2** (ubicuo): EL SISTEMA ofrecerá en cada eje las 27 variables del
  programa de referencia, en su orden (capturas del Graph Editor):
  deformaciones XX, YY, axial (= ZZ), XY, XZ y ZY; tensiones efectivas
  XX, YY, axial (= ZZ), XY, XZ y ZY; deformación volumétrica; deformación
  desviadora; p; q; σ1; σ2; σ3; presión intersticial; y siete totales:
  tensiones totales XX, YY y axial, p total, σ1 total, σ2 total y σ3
  total. Las componentes de corte de la deformación son ingenieriles
  (γ = 2ε), como las guardan la simulación y la tabla de corte simple.
- **RF-3** (ubicuo): EL SISTEMA rotulará cada eje con el nombre de su
  variable y su unidad, en la unidad de pantalla (spec 017) y en el
  idioma de la ventana; las deformaciones no llevan unidad.
- **RF-4** (no deseado): SI una serie visible no se puede dibujar (una
  ruta de configuración no verificada, spec 021, o un ensayo cuya
  simulación falló) o no tiene la variable elegida, ENTONCES EL SISTEMA
  no la dibujará en esa gráfica y lo dirá en una nota bajo ella con el
  nombre de la serie y el motivo.
- **RF-5** (ubicuo): EL SISTEMA dibujará la presión intersticial de un
  ensayo o una ruta drenados, y la de una ruta uniaxial, como cero (sí la
  tienen), no la omitirá.
- **RF-13** (ubicuo): EL SISTEMA dibujará una ruta de laboratorio que se
  dibuja (uniaxial, triaxial con carga axial) con sus valores
  axisimétricos: tensiones XX = YY = radial, componentes de corte nulas,
  σ2 = radial, deformaciones XX = YY = radial; y una ruta no drenada con
  la presión intersticial de su tabla y totales = efectivas + presión
  intersticial.

Añadir y quitar gráficas:

- **RF-6** (evento): CUANDO el usuario añada una gráfica, EL SISTEMA la
  pondrá en la pestaña con los ejes que elija y repartirá todas en una
  rejilla que se ve sin desplazar a 1366×768; como mucho seis gráficas.
  Con seis, cada una mide al menos 240×170 px con el panel de animación
  desplegado. Con seis, añadir está desactivado y dice por qué.
- **RF-7** (evento): CUANDO el usuario quite una gráfica, EL SISTEMA la
  retirará (se deshace como cualquier edición, spec 023); SI es la
  última, ENTONCES EL SISTEMA no la quitará y dirá por qué.
- **RF-8** (ubicuo): EL SISTEMA ofrecerá añadir, quitar y «Restore default
  graphs» («Restaurar las gráficas por defecto») en la barra de menús
  (regla 3) además del editor.
- **RF-14** (ubicuo): EL SISTEMA aplicará a cada gráfica de rutas las
  opciones del editor que hoy tienen las de resistencia: título, posición
  de las etiquetas, rango de los ejes, ejes cuadrados y rejilla. El
  título por defecto es «<Y> vs <X>» («<Y> frente a <x>») con los nombres
  de sus variables. La pestaña «Series Display» quedará desactivada para
  ellas y dirá por qué (el color de cada serie es el de su ruta o
  ensayo).
- **RF-15** (ubicuo): EL SISTEMA permitirá plegar el panel de animación de
  la pestaña, recordará si está plegado y ofrecerá la acción también en
  el menú «View» (regla 3).

Guardar y salidas:

- **RF-9** (ubicuo): EL SISTEMA guardará en el proyecto qué gráficas hay,
  la variable de cada eje y sus opciones, y las recuperará al abrirlo.
- **RF-10** (ubicuo): EL SISTEMA abrirá un proyecto nuevo, o uno guardado
  antes de esta spec, con las cuatro gráficas de hoy.
- **RF-11** (evento): CUANDO se exporte una gráfica (CSV, imagen) o se
  añada al informe (spec 015), EL SISTEMA usará sus variables.
- **RF-12** (estado): MIENTRAS la animación de un ensayo esté activa (spec
  013c), EL SISTEMA marcará el punto actual en cada gráfica con sus
  variables.

## Requisitos no funcionales

- **Validación numérica (regla 1)**: cada variable se comprueba contra su
  definición en casos de solución cerrada: un triaxial elástico drenado,
  un triaxial elástico no drenado (presión intersticial y totales) y uno
  de corte simple elástico; y las de una ruta de laboratorio contra los
  números del programa de referencia de la spec 021 (ruta triaxial no
  drenada con u = 0/10/20 kPa). Nunca contra lo que el programa dibuja
  hoy.
- Regla 7: un test demuestra que cambiar la variable de un eje cambia los
  datos dibujados, y otro que cada opción nueva del editor (RF-14) cambia
  la gráfica.
- El formato `.ogrdata` gana la disposición de las gráficas como clave
  opcional de `graph_options`, sin cambiar de versión; antes se anota en
  la spec 011 (como hizo la 041) y los ficheros viejos siguen abriendo
  (RF-10).
- EN/ES en los nombres de las 27 variables.
- Redibuja en < 400 ms al cambiar una variable (U17).

## UX

- U14: una palabra por concepto: los nombres de las variables son los
  mismos en el desplegable, el eje, el título, la nota, el CSV y el
  informe; «presión intersticial» (glosario de la spec 024).
- U15: ninguna serie desaparece sin que se diga (RF-4).
- U5: añadir, quitar, restaurar y cambiar ejes se deshacen.
- U1: con seis gráficas todas se ven sin desplazar a 1366×768 (RF-6).
- U6: una gráfica vacía dice cómo llenarla, con sus ejes elegidos.

Lista de comprobación (se marca al validar):

- [x] Ejes rotulados con nombre y unidad en los dos idiomas.
- [x] Ninguna serie desaparece sin que se diga.
- [x] Añadir, quitar y restaurar están en un menú y se deshacen.
- [x] Seis gráficas sin desplazar a 1366×768, con el panel de animación
  plegado y desplegado.

## Casos límite

- La misma variable en los dos ejes: se dibuja (una recta).
- Rutas no drenadas: tensiones efectivas en las componentes y totales en
  las «totales» (spec 021).
- Un proyecto sin rutas ni ensayos: las gráficas vacías dicen cómo
  llenarlas (U6), con sus ejes elegidos.
- Quitar la gráfica que tiene la animación activa: la animación sigue en
  las demás.
- Cambiar la variable de un eje con rango manual: ese eje vuelve a rango
  automático (el rango era de otra magnitud).
- Un fichero con una disposición inválida (variable desconocida, más de
  seis gráficas, lista vacía): se abre con las gráficas válidas, hasta
  seis, o con las cuatro por defecto si no queda ninguna.
- Cancelar el editor deshace también las gráficas añadidas o quitadas en
  él.

## Fuera de alcance

- Que la segunda gráfica pase sola a presión intersticial cuando todas las
  rutas son no drenadas (no verificado en el programa de referencia).
- El botón de exportación a Excel del proyecto entero.
- Variables calculadas a medida por el usuario (fórmulas).
- Guardar la disposición en las preferencias del programa (va en el
  proyecto).
- Pestañas de gráficas nuevas (el «+» junto a las pestañas del programa de
  referencia): se añaden gráficas a la pestaña que hay.
- Dibujar las rutas no verificadas (biaxial, corte simple, carga lateral o
  ninguna, spec 021) en las variables que sí tienen.
- Operaciones de la API y del MCP para la disposición: la disposición
  viaja en el fichero del proyecto y la API la conserva.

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

## Cambios de la revisión contra el código (2026-12-06)

Decisiones de la propietaria al revisar:

5. Las rutas de laboratorio que se dibujan tienen las 27 variables, con
   sus valores axisimétricos (RF-13). El ejemplo anterior de RF-4 («σ2 o
   una componente de corte en una ruta introducida a mano») no se cumplía:
   esos valores son conocidos. RF-4 queda para las series que no se
   dibujan.
6. Las gráficas de rutas tienen en el editor las mismas opciones que las
   de resistencia salvo «Series Display» (RF-14).
7. El panel de animación se pliega para dar sitio a seis gráficas (RF-15).

Aclaraciones resueltas con el código y las referencias:

- RF-2: la lista exacta, leída de las capturas del Graph Editor del
  programa de referencia (análisis privado del 2026-11-23). «Axial
  Strain» y «Axial Stress» son las componentes ZZ, no variables
  aparte; las totales son XX, YY, ZZ, p, σ1, σ2 y σ3 (las de corte
  totales son las efectivas).
- RF-6: el número máximo es seis.
- RF-5: «presión de poros» pasa a «presión intersticial», el término del
  glosario (U14).
- Se añaden los casos límite del rango manual, el fichero inválido y la
  cancelación del editor, y tres exclusiones de alcance.
