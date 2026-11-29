# Spec 034 — Cartas GSI completas: textos, cabeceras y croquis dibujados

> Estado: aprobada (2026-11-28); plan el 2026-11-29. Cambios tras la
> aprobación, al final.

## Contexto y objetivo

La spec 022 dibujó en vectorial, con clic para leer GSI, tres cartas
digitalizadas: la general de Hoek y Marinos (2000), la de flysch de
Marinos y Hoek (2000) y la de macizos heterogéneos de V. Marinos (2007).
Se dibujó solo la rejilla de lectura: isolíneas, franjas de cada tipo,
celdas N/A, flechas y rótulos cortos («VERY GOOD», «BLOCKY»,
«A»…«H»). Lo que hace útil la carta en el campo se quedó fuera:

- el título y el texto de instrucciones de la cabecera;
- la descripción de cada condición de superficie sobre su columna y la
  flecha «DECREASING SURFACE QUALITY»;
- la columna de estructura: cada fila con su croquis, su nombre y su
  descripción, y la flecha «DECREASING INTERLOCKING OF ROCK PIECES»;
- en flysch y en la heterogénea, la columna «COMPOSITION AND STRUCTURE»
  con los croquis y las descripciones de cada tipo, el recuadro de nota
  y las flechas entre tipos.

La propietaria lo marcó en amarillo sobre las cartas originales
(2026-11-28) y pide que se dibuje todo, no como imagen sino dibujado por
el programa. Todo ese texto ya está transcrito, en inglés original y con
traducción propia al español, en los datos de las cartas de la spec 022.

Decisiones de la propietaria (2026-11-28): el texto se muestra tal cual
(inglés original y su traducción), siempre con la fuente citada; los
croquis son dibujos propios, esquemáticos, que representan lo que dice
cada descripción, no calcos de los originales; se completan las tres
cartas.

Referencias: Marinos, P. y Hoek, E. (2000), *GSI: a geologically friendly
tool for rock mass strength estimation*, GeoEng2000; Marinos, P. y Hoek,
E. (2001), *Estimating the geotechnical properties of heterogeneous rock
masses such as flysch*, Bull. Eng. Geol. Env. 60, 85–92; Marinos, V.
(2014), JRMGE 6(3), 227–239, fig. 3 (carta de 2007). Las citas completas
ya están en los datos de cada carta.

## Usuarios / actores

- Geotécnico o geólogo que estima GSI con la carta, a menudo sin el
  artículo a mano.

## Historias de usuario

- H1: Como geólogo quiero leer en la propia carta qué significa cada fila
  y cada columna, con un croquis de la estructura, para elegir la celda
  sin abrir el artículo.
- H2: Como geólogo quiero leer las instrucciones de uso de la carta
  (rango en vez de valor exacto, roturas controladas por la estructura,
  agua) para no aplicarla donde no vale.
- H3: Como geotécnico quiero la carta en español o en el inglés original,
  con su fuente citada, para el informe y para mis alumnos.

## Requisitos funcionales (EARS)

**Contenido de las tres cartas**

- **RF-1** (ubicuo): EL SISTEMA dibujará en cada carta su título y su
  texto de instrucciones, en la cabecera, con la misma disposición que la
  carta original (instrucciones arriba a la izquierda, sobre la columna de
  estructura).
- **RF-2** (ubicuo): EL SISTEMA dibujará sobre cada columna de la rejilla
  su rótulo y la descripción de la condición de superficie, el título del
  eje de columnas («SURFACE CONDITIONS…») y, donde la carta original la
  tenga, la flecha de calidad de superficie con su rótulo original (la
  general, «DECREASING SURFACE QUALITY»; la heterogénea, «DECREASE OF THE
  QUALITY OF DISCONTINUITIES»; la de flysch no tiene), y su traducción.
  Sobre la columna izquierda dibujará su título («STRUCTURE», «COMPOSITION
  AND STRUCTURE» o «STRUCTURE AND COMPOSITION»).
- **RF-3** (ubicuo): EL SISTEMA dibujará a la izquierda de cada fila de la
  carta general su croquis, su nombre y su descripción, y la flecha
  vertical rotulada «DECREASING INTERLOCKING OF ROCK PIECES» / su
  traducción.
- **RF-4** (ubicuo): EL SISTEMA dibujará en las cartas de flysch (2000) y
  heterogénea (2007) la columna de composición y estructura: el croquis,
  la letra o número y la descripción de cada tipo (A–H en flysch, I–XI en
  la heterogénea), las flechas entre tipos dentro de esa columna (como en
  el original; la rejilla ya no las lleva), el recuadro de nota (flysch),
  la nota lateral «WHEN THICKNESS OF SANDSTONE BEDS ~50cm» con su flecha
  (heterogénea) y, debajo de la carta, la leyenda de símbolos (la flecha y,
  en la heterogénea, «N/A»), cada uno con su significado.
- **RF-5** (ubicuo): EL SISTEMA mostrará la fuente completa de cada carta
  en la propia carta, debajo de ella, y dirá que la traducción al español
  es propia y no oficial cuando se muestre en español.
- **RF-6** (ubicuo): EL SISTEMA dibujará todo el texto de RF-1 a RF-5
  como texto del programa (no como imagen), en el idioma elegido en el
  selector de texto de las cartas ya existente (inglés original o
  español).

**Croquis**

- **RF-7** (ubicuo): EL SISTEMA dibujará un croquis propio por cada
  estructura o tipo (6 en la carta general, 8 en flysch, 11 en la
  heterogénea), esquemático, en vectorial y en blanco y negro, que muestre
  lo que dice su descripción (número de familias de juntas, forma y
  trabazón de los bloques, alternancia y espesor relativo de capas,
  plegado o cizallamiento).
- **RF-8** (ubicuo): EL SISTEMA dibujará cada croquis con el color de
  texto del tema, legible en claro y en oscuro.

**Lectura y visualización**

- **RF-9** (ubicuo): EL SISTEMA mantendrá la lectura de GSI por clic en la
  rejilla con el mismo resultado que hoy (mismas isolíneas, mismos puntos
  de control de la spec 022).
- **RF-10** (estado): MIENTRAS el cursor esté sobre una celda de la
  rejilla, EL SISTEMA resaltará la fila de estructura (o tipo) y la
  columna de superficie que le corresponden.
- **RF-11** (evento): CUANDO se abra una carta, EL SISTEMA la mostrará
  entera ajustada al espacio del diálogo, y el diálogo abrirá dentro del
  área disponible de la pantalla.
- **RF-12** (ubicuo): EL SISTEMA permitirá ampliar y reducir la carta
  (Ctrl + rueda, Ctrl + «+» / «−», y Ctrl+0 o un botón «Fit» / «Ajustar»
  para volver a verla entera) y desplazarse por ella cuando esté
  ampliada.
- **RF-13** (evento): CUANDO el usuario cambie el idioma del texto de las
  cartas, EL SISTEMA redibujará todos los textos de RF-1 a RF-5 en ese
  idioma sin cambiar el GSI elegido.

## Requisitos no funcionales

- **Validación numérica (regla 1)**: no hay cálculo nuevo. Los tests de
  la spec 022 que leen GSI en los puntos de control de cada carta (error
  máximo 1,3 GSI contra las cartas publicadas) siguen en verde sin
  tocarlos.
- **Fidelidad del texto**: el texto en inglés coincide con la
  transcripción de la carta original guardada en la spec 022 (con las
  dos correcciones de datos de «Cambios tras la aprobación»); un test
  comprueba que cada texto de la carta que se dibuja sale de esos datos y
  que no falta ninguno.
- **Croquis**: no tienen referencia numérica; los aprueba la propietaria
  con capturas, uno por uno, antes de cerrar la spec.
- Abrir una carta o cambiar de idioma responde en menos de 400 ms (U17).
- Inglés y español; temas claro y oscuro.
- Sin cambios en `.ogrdata` ni en el portapapeles.

## UX

Reglas aplicadas: U11 (la carta explica cada fila y columna: reconocer
mejor que recordar), U8 (la notación y los rótulos de la fuente), U13
(zoom con teclado, contraste de texto y croquis en los dos temas), U15
(se dice de dónde sale cada texto y que la traducción no es oficial), U17
(respuesta al abrir y al cambiar idioma), U14 (los mismos nombres de
estructura y superficie en el selector de la pestaña «Chart 2000
(selector)» y en la carta).

- [ ] U1 El resultado principal se ve sin desplazar a 1366×768.
- [ ] U2 Controles agrupados por significado; nada de proyecto/programa entre los del material.
- [ ] U3 No añade un menú de una sola entrada.
- [ ] U4 Atajos y nombres de la plataforma; `QDialogButtonBox`; Esc e Intro.
- [ ] U5 Lo destructivo se deshace; solo se confirma lo irreversible.
- [ ] U6 Cada vista vacía dice cómo llenarla.
- [ ] U7 Validación en línea, tras actuar, con cómo arreglarlo.
- [ ] U8 Símbolos, unidades y decimales correctos; ninguna clave interna en pantalla.
- [ ] U9 Valores por defecto con fuente; cada ajuste mueve el número (test).
- [ ] U10 Lo avanzado plegado, lo frecuente expuesto.
- [ ] U11 Tooltips con definición, unidad y fuente.
- [ ] U12 Acción frecuente en sitio fijo y visible.
- [ ] U13 Teclado, foco, *buddies*, contraste AA, tema oscuro completo.
- [ ] U14 Términos iguales en EN/ES, menús, informe y API.
- [ ] U15 Sin *nagging*, red ni telemetría; progreso y cancelar si tarda.
- [ ] U16 Mensaje final de qué se hizo.
- [ ] U17 Respuesta < 400 ms o indicador de trabajo.
- [ ] Ningún patrón prohibido.

## Casos límite

- Diálogo pequeño (1366×768 sin maximizar): la carta entera ajustada
  puede tener texto demasiado pequeño; se amplía y se desplaza (RF-12).
- El texto en español es más largo que el inglés: las descripciones se
  ajustan a su celda sin salirse ni cortarse.
- Filas que agrupan varios tipos (flysch «B, C, D, E»; heterogénea «III,
  IV, V, VI»): cada tipo lleva su croquis y su descripción dentro de la
  fila.
- Celdas sin isolíneas de flysch (G, H × muy buena y buena): se siguen
  marcando como en la spec 022.
- Errores tipográficos del original («meanigless», «oxylised»): el inglés
  los conserva como en la fuente (la spec 022 los transcribió así); el
  español es la traducción ya guardada.

## Fuera de alcance

- La carta cuantificada de 2013 y la calculadora (pestañas aparte, sin
  cambios).
- Unir la pestaña «Chart 2000 (selector)» con la carta.
- Exportar la carta como imagen o llevarla al informe.
- Cartas GSI nuevas (por ejemplo, la de rocas tectonizadas o la de
  macizos de ofiolitas).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Capturas de las tres cartas en EN y ES y en claro y oscuro, revisadas
  por la propietaria junto a la original marcada.
- Los 25 croquis aprobados por la propietaria.

## Dudas abiertas

Resueltas con la propietaria el 2026-11-28: texto original citado (con
la traducción propia al español), croquis propios, las tres cartas.

- Ninguna abierta.

## Cambios tras la aprobación

Aprobados por la propietaria con el plan (2026-11-29):

- **RF-2**: la flecha «DECREASING SURFACE QUALITY» solo está en la carta
  general; la heterogénea dice «DECREASE OF THE QUALITY OF
  DISCONTINUITIES» y la de flysch no tiene flecha. Cada carta dibuja la
  suya, y ninguna la de flysch (inventarla rompería la fidelidad). Se
  añaden el título del eje de columnas y el de la columna izquierda, que
  las tres cartas tienen.
- **RF-4**: las flechas entre tipos van solo en la columna de
  composición, como en el original; se quitan de la rejilla, donde las
  puso la spec 022 y el original no las tiene. Se nombran la nota lateral
  de la heterogénea y la leyenda de símbolos de debajo de la carta.
- **RF-11**: el diálogo abría a 1000 × 860, más alto que una pantalla de
  768 px; ahora abre dentro del área disponible.
- **RF-12**: Ctrl+0 vuelve a ver la carta entera (atajo de la plataforma,
  U4).
- **Datos de la spec 022** (regla 6, reportado en el plan):
  - las notas al pie de flysch y de la heterogénea llevaban marcas de la
    transcripción en castellano dentro del texto inglés («(flecha)»,
    «(leyenda de la flecha)»), donde el original tiene una flecha
    dibujada; pasan a una leyenda con su símbolo, sin cambiar ninguna otra
    palabra;
  - la cita mezclaba notas en castellano; se añade un texto de fuente por
    idioma, que es el que se dibuja (en español, con el aviso de
    traducción propia y no oficial). La cita que usa la API no cambia.
- Fuera de alcance, apuntado: `data/gsi_chart.json` (selector de la spec
  003) cita la carta general como «Table 5»; en el PDF es la «Table 3».
