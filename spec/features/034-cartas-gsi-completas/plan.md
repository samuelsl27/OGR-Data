# Plan 034 — Cartas GSI completas: textos, cabeceras y croquis dibujados

Sin código. Cada apartado dice qué RF cubre.

## Situación de partida (leída en el código el 2026-11-29)

- `core/gsi_charts.py` lee los tres `data/gsi_digitized_<carta>.json`, que
  tienen las isolíneas, las celdas N/A, las bandas de tipo y las flechas,
  todo en el marco (u, v): la rejilla es [0, 1] × [0, 1], con u hacia la
  derecha y v hacia abajo. También hace la interpolación y `pick`. Los
  textos están en `i18n.en` (literal) e `i18n.es` (traducción propia),
  con las mismas claves.
- `gui/gsi_chart_view.py` redibuja la rejilla con Matplotlib
  (`DigitizedGsiChart`, un `FigureCanvasQTAgg`):
  - los rótulos cortos se parten por número de caracteres, no por ancho
    medido;
  - la rejilla se estira al lienzo: mide 966 × 601 px, cuando la rejilla
    original es casi el doble de alta que de ancha en la carta general;
  - no tiene zoom.
- `DigitizedGsiPage` añade el selector de tipo, la línea de *hover*, el
  detalle de la celda elegida y la ventana «Chart notes…» con las
  instrucciones y la fuente.
- `gui/estimation.py`, `GsiDialog`:
  - abre a 1000 × 860, que no cabe en una pantalla de 768 px;
  - con la ventana a 1000 × 688 (lo que deja 1366 × 728), la carta tiene
    966 × 429 px;
  - el cambio de idioma tarda unos 170–200 ms.
- Comparadas las cartas originales con los datos (carta general: PDF de
  Marinos y Hoek 2000, p. 4; flysch: Practical Rock Engineering, cap. 11,
  p. 14, imagen girada; heterogénea: Marinos 2014, fig. 3):
  - Todo el texto está transcrito.
  - La disposición (dónde va cada texto) no está guardada en ningún
    sitio.
- Tests que leen la carta y deben seguir en verde **sin tocarlos**:
  - `tests/test_gsi_charts.py`, el de validación de la spec 022. Usa
    `page.chart.set_point`, `page._type`, `page._type_chosen`,
    `page.notes_html` y `page.result`.
  - `tests/test_estimation.py` y `tests/test_i18n.py`, que construyen
    `GsiDialog`.

## Cambio de spec previo (fase 7, con OK de la propietaria antes de implementar)

Cinco puntos de la spec no encajan con las cartas originales o con los
datos. Propuesta para cada uno:

1. **RF-2.** No todas las cartas tienen la flecha «DECREASING SURFACE
   QUALITY»:
   - la carta general sí la tiene;
   - la heterogénea dice «DECREASE OF THE QUALITY OF DISCONTINUITIES»;
   - la de flysch no tiene ninguna.

   Dibujarla en las tres sería inventar texto, y eso choca con el
   requisito de fidelidad. Propuesta: cada carta dibuja **la flecha y el
   rótulo que trae su original** (los datos ya los tienen en
   `axis_labels`), y la de flysch se queda sin flecha.

   Además, las tres cartas originales tienen dos rótulos de cabecera que
   RF-2 a RF-4 no nombran, y se añaden:
   - el título del eje de columnas, en vertical («SURFACE CONDITIONS…»);
   - el título de la columna izquierda: «STRUCTURE», «COMPOSITION AND
     STRUCTURE» o «STRUCTURE AND COMPOSITION», según la carta.
2. **RF-4.** Las flechas entre tipos:
   - En los originales, las flechas entre tipos están en la columna de
     composición (de croquis a croquis). La spec 022 las dibujó en la
     rejilla, entre las letras, donde el original no tiene ninguna.
     Propuesta: se dibujan solo en la columna, como el original, y **se
     quitan de la rejilla**.
   - RF-4 tampoco nombra otros textos que la heterogénea sí tiene, y se
     añaden:
     - la nota lateral «WHEN THICKNESS OF SANDSTONE BEDS ~50cm», con su
       flecha hacia arriba, en la fila III–VI;
     - la leyenda de debajo de la carta: «N/A» y la flecha, cada una con
       su significado.
   - La de flysch también tiene leyenda: la flecha y su significado.
3. **RF-11.** El diálogo abre a 1000 × 860, más alto que una pantalla de
   768 px. Propuesta: **el diálogo abre dentro del área disponible de la
   pantalla**. Si no, «la carta entera ajustada al diálogo» puede quedar
   fuera de la pantalla.
4. **RF-12.** Se añade **Ctrl+0 = Ajustar**, el atajo de la plataforma
   para volver al tamaño de ajuste (U4).
5. **Datos (regla 6: se reporta antes de corregir).** Tres anomalías:
   - **a.** En las notas al pie de flysch y de la heterogénea hay marcas
     de la transcripción, en castellano, dentro del texto «literal» en
     inglés: `': Means deformation after tectonic disturbance (leyenda de
     la flecha)'` y `'(flecha) Direction of tectonic disturbance…'`. En
     el original, en ese sitio hay una flecha dibujada, no una palabra.
     Propuesta: se cambian por una leyenda estructurada (símbolo
     «flecha» o «N/A» más el texto), sin tocar ninguna otra palabra del
     texto.
   - **b.** El campo `citation` mezcla la referencia con notas en
     castellano («Carta: …», «(La carta lleva la referencia…)»).
     Propuesta: un texto de fuente nuevo por idioma
     (`i18n.<idioma>.source`), que es el que se dibuja.
     - En español termina con «Traducción al español propia, no
       oficial» (RF-5).
     - `citation` no se toca, porque lo usa la API.
   - **c.** Fuera de alcance, solo se avisa: `data/gsi_chart.json` (el
     selector de la spec 003) cita la carta general como «Table 5».
     En el PDF es la «Table 3», que es lo que dicen los datos de la spec
     022.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Las tres cartas se dibujan con `QGraphicsView` / `QGraphicsScene`** (un componente nuevo en `gui/gsi_chart_view.py` que sustituye a `DigitizedGsiChart` y conserva su API: `set_point`, `point`, `on_pick`, `on_hover` y `set_language`). Todo es un elemento de la escena: texto, líneas, polígonos y croquis. El zoom es la transformación de la vista y el clic se pasa a (u, v) con `mapToScene`. | **Seguir con Matplotlib:** parte el texto por número de caracteres (el castellano se saldría de su celda o se cortaría), no tiene zoom ni desplazamiento sin una barra de herramientas, y resaltar al pasar el ratón obliga a redibujar la figura (≈ 150–200 ms cada vez). **Un `QWidget` con `paintEvent` propio:** habría que escribir a mano el zoom, el desplazamiento y la detección de clics, que `QGraphicsView` ya trae. | RF-6, RF-9 a RF-13 |
| **La disposición de cada carta se guarda como datos**: una sección `sheet` nueva en cada `gsi_digitized_<carta>.json`. Lleva las cajas de cada elemento (título, instrucciones, rótulos de eje, cabecera de cada columna, celda de cada estructura o tipo con su croquis, recuadro de nota, nota lateral, flechas, leyenda y fuente). Las coordenadas van en el mismo marco (u, v) de la rejilla, con u < 0 a la izquierda y v < 0 arriba. Se miden sobre la carta original, como se midió la rejilla. La sección también guarda la proporción real de la rejilla (ancho / alto), que hoy se pierde. | **Disposición calculada en la ventana:** la regla «misma disposición que el original» quedaría en la interfaz, y no se podría probar sin Qt que todo texto tiene su sitio. **Disposición en código Python, carta a carta:** son datos de la fuente, como las isolíneas, y su sitio es junto a ellas. | RF-1 a RF-5 |
| **`core/gsi_chart_sheet.py`** (nuevo, sin Qt) da, para una carta y un idioma, la lista de lo que se dibuja: cada texto con su caja, su papel (título, cuerpo, rótulo, nota…), su giro (0° o 90°) y sus tramos con énfasis (subrayado o negrita, `emphasis`), más las cajas de croquis, las flechas y la caja de la rejilla. Saca cada texto **solo** de los datos de la carta (`i18n.<idioma>`). | Leer los datos directamente en la ventana: el test de fidelidad («cada texto sale de los datos y no falta ninguno») necesitaría Qt, y la regla de qué se dibuja quedaría en la interfaz | RF-1 a RF-6; requisito de fidelidad |
| **Textos de los tipos**: en las cartas con tipos se dibuja la descripción de la fila (`rows[*].description`) partida por « \| ». Cada trozo lleva su prefijo literal («A.», «TYPE I.»), que va en negrita. En la carta general se dibuja «LABEL - description», como el original. Las columnas se escriben como en su original: rótulo en una línea y descripción en la siguiente en la general y la heterogénea; «VERY GOOD - Very rough…» en flysch. | Dibujar `type_descriptions`: les falta el prefijo «TYPE I.», que sí está en el original | RF-3, RF-4 |
| **Tamaño de letra**: cada papel de texto (título, instrucciones, cabecera de columna, descripción de fila o tipo, nota, leyenda, fuente) tiene un tamaño máximo en la carta. Al montar la escena, la vista busca por bisección el mayor tamaño con el que **todas** las cajas de ese papel caben, con el texto partido por palabras al ancho real medido. Todo el papel usa ese tamaño, así que se ven iguales, como en el original. Hay un suelo (70 % del máximo). Si una caja no cabe ni en el suelo, falla un test, y se corrige la disposición, no el texto. | **Recortar con «…»:** lo prohíbe el caso límite de la spec («sin salirse ni cortarse»). **Un tamaño por caja:** una fila en letra distinta de la de al lado parece un error. **Agrandar la caja:** rompe la disposición del original. | RF-1 a RF-4, caso límite del castellano |
| **Croquis propios, generados**: `core/gsi_sketches.py` (nuevo, sin Qt) tiene una «receta» por estructura o tipo, con sus parámetros y su generador. Los parámetros salen de la descripción: número de familias de juntas, persistencia, forma de los bloques (cúbicos o angulosos), trabazón (separación entre piezas), proporción de arenisca, espesor de los bancos, plegado (ninguno, suave, intenso o caótico) y fragmentos sueltos. El generador es determinista (semilla fija por clave) y da primitivas en un cuadrado unidad: polilíneas, polígonos y puntos. La ventana las dibuja con el color de texto del tema. La tabla de recetas va abajo. | **25 SVG dibujados a mano:** el doble de archivos por los dos temas, y ningún test podría comprobar que el croquis dice lo que dice su descripción. **Calcar los originales:** lo descarta la propietaria. | RF-7, RF-8 |
| **Los croquis van en negro (o blanco) sobre el fondo**: trazo del color de texto del tema. La arenisca son bancos con su contorno y juntas cortas. La limolita y la lutita, líneas finas y apretadas. Los fragmentos, polígonos cerrados. Sin grises ni rellenos de color. | Rellenos de gris para distinguir litologías: con el tema oscuro hacen falta otros grises y bajan el contraste | RF-7, RF-8, U13 |
| **Resaltado al pasar el ratón**: dos bandas translúcidas del color de selección del tema. Una cubre la fila: la celda de estructura o de tipo y su fila de la rejilla. La otra, la columna: su cabecera y su columna de la rejilla. En las cartas con tipos, la celda del tipo que da `pick` (`types`) lleva además un contorno. Mover el ratón solo mueve las bandas, no reconstruye la escena. Fuera de la rejilla no se resalta nada. | Redibujar la carta en cada movimiento: más de 100 ms por evento | RF-10, U17 |
| **Zoom y desplazamiento**: al abrir, la carta entera se ajusta a la vista (`fitInView` manteniendo la proporción) y sigue ajustada si el diálogo cambia de tamaño. Ctrl + rueda amplía o reduce bajo el cursor. Ctrl + «+» / Ctrl + «−» amplían o reducen (los atajos estándar `ZoomIn` y `ZoomOut`). Ctrl+0 y el botón «Fit» / «Ajustar» vuelven a ajustar. El zoom va del ajuste a 6 veces el ajuste. Con la carta ampliada salen barras de desplazamiento; la rueda sin Ctrl desplaza en vertical y Mayúsculas + rueda, en horizontal. El clic sigue leyendo GSI. El botón «Ajustar» va en la fila de arriba de la página, junto a «Notas de la carta…», con un tooltip que explica los atajos. | **Arrastrar para desplazar:** el clic ya es leer GSI. **Botones «+» y «−»:** la spec pide solo «Ajustar», y los atajos van en el tooltip. | RF-11, RF-12, U4, U13 |
| **El diálogo abre dentro de la pantalla**: tamaño inicial = el menor entre el de hoy (1000 × 860) y el área disponible de la pantalla. | Bajar el tamaño fijo: en pantallas grandes desperdicia sitio | RF-11 (cambio 3), U1 |
| **Cambiar de idioma reconstruye solo los textos y los ajusta**. Los tamaños de letra se guardan por carta e idioma. Las líneas, los croquis, el punto elegido y el zoom se quedan como estaban. | Reconstruir la escena entera: también valdría, pero pierde el zoom y el desplazamiento | RF-13, U17 |
| **Fuente y aviso de traducción**: debajo de la carta va el texto `i18n.<idioma>.source` (cambio 5b), con el pie de la fuente original si lo hay («Table 3: …»). En español termina con «Traducción al español propia, no oficial». La ventana «Notas de la carta…» se queda como está: es donde se explica la digitalización. | Solo en la ventana de notas, como hoy: RF-5 pide la fuente en la propia carta | RF-5, U15 |
| **Nombres iguales en el selector de 2000 (U14)**: el selector de la pestaña «Chart 2000 (selector)» toma los nombres y descripciones de estructura y superficie de los textos de la carta general (`gsi_charts.texts("general_2000", idioma)`), por clave (las claves coinciden, comprobado). Además sigue el idioma de las cartas del diálogo. Los rangos de GSI siguen saliendo de `gsi_chart.json`. | Dejarlo como está: hoy enseña siempre los nombres ingleses de `gsi_chart.json`, aunque la carta de al lado esté en español | U14 |
| **Sin imágenes**: la escena no tiene ningún `QGraphicsPixmapItem`; un test lo comprueba. | — | RF-6 |
| **Sin cambios en la API, el MCP, `.ogrdata` ni el portapapeles**: `pick`, `gsi_at` y `texts` no cambian. La sección `sheet` es un dato nuevo que la API no lee. | — | RNF |

### Disposición de cada carta (como el original)

| Carta | Cabecera | Columna izquierda | Debajo |
|---|---|---|---|
| General (Hoek y Marinos 2000), vertical | Arriba a la izquierda, el título y las instrucciones (con «Note that the table does not apply to structurally controlled failures.» subrayado). A su derecha, «SURFACE CONDITIONS» en vertical y las cinco columnas en vertical (rótulo y descripción). Sobre la rejilla, la flecha «DECREASING SURFACE QUALITY ⇒». Sobre la columna izquierda, «STRUCTURE». | Seis filas, cada una con su croquis y «LABEL - description». Entre la columna y la rejilla, la flecha vertical «DECREASING INTERLOCKING OF ROCK PIECES ⇓». | La fuente |
| Flysch (Marinos y Hoek 2000), horizontal | Arriba a la izquierda, el título y las instrucciones. Debajo, «COMPOSITION AND STRUCTURE». A la derecha, el rótulo del eje en vertical y las cinco columnas en vertical («VERY GOOD - …»). | La fila A. La fila B, C, D, E (cuatro croquis con su texto). La fila F con el recuadro de nota a su izquierda. La fila G → H. Las flechas C→F, D→F, E→F y G→H. | La leyenda (flecha: su significado) y la fuente |
| Heterogénea (V. Marinos 2007), horizontal | Arriba a la izquierda, el título y las instrucciones (con el tramo de `emphasis` en negrita). Debajo, «STRUCTURE AND COMPOSITION». A la derecha, el rótulo del eje en vertical y las cinco columnas en vertical. Sobre la rejilla, «DECREASE OF THE QUALITY OF DISCONTINUITIES ⇒». | Las filas I, II · III, IV, V, VI · VII, VIII · IX, X · XI, con las siete flechas entre tipos. Entre la columna y la rejilla, en la fila III–VI, la nota lateral vertical con su flecha hacia arriba. | La leyenda (N/A y flecha) y la fuente |

### Croquis: qué dibuja cada uno (receta y la frase de la descripción que la justifica)

| Carta | Clave | Dibujo |
|---|---|---|
| General | Intact or massive | Macizo casi vacío, con 2 trazas cortas y muy separadas («few widely spaced discontinuities») |
| General | Blocky | 3 familias de juntas rectas y persistentes, dos casi ortogonales y una oblicua; bloques cúbicos encajados («cubical blocks… three intersecting sets») |
| General | Very blocky | 4 familias o más con trazas más cortas; bloques angulosos de muchas caras, todavía encajados («multi-faceted angular blocks… 4 or more joint sets») |
| General | Blocky/disturbed/seamy | Bancos plegados y continuos (pliegue suave) cortados por juntas cortas en bloques angulosos («folded… persistence of bedding planes») |
| General | Disintegrated | Piezas sueltas, angulosas y redondeadas, separadas entre sí («poorly interlocked… angular and rounded rock pieces») |
| General | Laminated/sheared | Muchas láminas onduladas y muy juntas, sin bloques («close spacing of weak schistosity or shear planes») |
| Flysch | A | 2–3 bancos gruesos de arenisca con juntas («thick bedded, very blocky sandstone») |
| Flysch | B | Bancos gruesos de arenisca y capas finas de limolita (≈ 80 % de arenisca) |
| Flysch | C | Arenisca y limolita alternadas a partes iguales (≈ 50 %) |
| Flysch | D | Limolita con capas de arenisca (≈ 30 % de arenisca) |
| Flysch | E | Limolita débil o lutita con capas finas de arenisca (≈ 20 %; líneas de lutita más onduladas que en D) |
| Flysch | F | Pliegues apretados de limolita y lutita con trozos de arenisca rotos y deformados; casi caótico |
| Flysch | G | Lutita en láminas paralelas, con 1–2 capas muy finas de arenisca, sin deformar |
| Flysch | H | Lutita en láminas caóticas con bolsas de arcilla (lentes vacías) y la arenisca en trocitos sueltos |
| Heterogénea | I | Bancos gruesos o medios de arenisca con películas finas de limolita, sin deformar |
| Heterogénea | II | Limolita masiva (sin láminas visibles) con 1–2 intercalaciones finas de arenisca |
| Heterogénea | III | Como I, con una ondulación suave («moderately disturbed») |
| Heterogénea | IV | Arenisca y limolita a partes iguales, con ondulación suave |
| Heterogénea | V | Limolita con intercalaciones de arenisca, con ondulación suave |
| Heterogénea | VI | Limolita con alguna intercalación aislada de arenisca, con ondulación suave |
| Heterogénea | VII | Pliegues marcados de arenisca y limolita a partes iguales, con las capas continuas («retains its structure») |
| Heterogénea | VIII | Pliegues marcados, con dominio de limolita y capas de arenisca continuas, sin cizalla |
| Heterogénea | IX | Fragmentos angulosos de roca frágil con limolita deformada entre ellos («desintegrated… brittle material») |
| Heterogénea | X | Igual que F (misma descripción) |
| Heterogénea | XI | Como H, más caótico: arcilla en bolsas y fragmentos pequeños («behaviour… of a soil») |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_data/data/gsi_digitized_{general_2000,flysch_2000,heterogeneous_marinos_2007}.json`:
  - sección `sheet`: proporción de la rejilla y cajas de cada elemento;
  - `i18n.<idioma>.source`;
  - la leyenda estructurada en vez de las marcas «(flecha)».

  La rejilla, las isolíneas y los puntos de control no se tocan.
  RF-1 a RF-5, cambio 5.
- `ogr_data/core/gsi_chart_sheet.py` (nuevo, SPDX): qué se dibuja y
  dónde, por carta e idioma. RF-1 a RF-6.
- `ogr_data/core/gsi_sketches.py` (nuevo, SPDX): las 25 recetas y su
  generador de primitivas. RF-7.
- `ogr_data/core/gsi_charts.py`: sin cambios en `pick`, `gsi_at` ni
  `texts`; como mucho, una función de acceso a `sheet`. RF-9.
- `ogr_data/api/`, `ogr_data/mcp_server/`: sin cambios.
- `ogr_data/gui/gsi_chart_view.py`: la vista nueva sobre
  `QGraphicsView`, con la escena, el ajuste de letra, el resaltado, el
  zoom y el clic, y el botón «Ajustar» en `DigitizedGsiPage`. Desaparece
  el dibujo con Matplotlib. Las notas, el selector de tipo y el detalle
  siguen. RF-6, RF-8 a RF-13.
- `ogr_data/gui/estimation.py`: el tamaño inicial del diálogo y pasar el
  idioma al selector de 2000. RF-11, U14.
- `ogr_data/gui/pickers.py`: los nombres del selector de 2000 salen de
  los textos de la carta general y siguen el idioma. U14.
- `ogr_data/gui/i18n/es_estimation.py`: los textos nuevos de la
  interfaz, que no son textos de la carta:
  - «Fit» → «Ajustar» (ya está en el glosario);
  - el tooltip «Show the whole chart (Ctrl+0). Zoom with Ctrl + wheel or
    Ctrl + + / Ctrl + −.» → «Ver la carta entera (Ctrl+0). Ampliar o
    reducir con Ctrl + rueda o Ctrl + + / Ctrl + −.»

  Los textos dibujados en la carta salen de los datos y siguen el
  selector de idioma de las cartas (como hoy), no `tr()`.

## Modelo de datos

- `.ogrdata` y el portapapeles: sin cambios.
- `data/gsi_digitized_*.json`, sección nueva `sheet`. Un ejemplo de su
  forma (los números se miden en la tarea):
  `{"grid_aspect": 0.61, "extent": [-1.05, -0.86, 1.0, 1.06], "boxes":
  {"title": [u0, v0, u1, v1], "instructions": […], "columns_header": […],
  "column.very_good": […], "row.blocky": […], "sketch.blocky": […],
  "type.C": […], "sketch.C": […], "box_note": […], "legend": […],
  "source": […]}, "arrows": [{"from": "sketch.C", "to": "sketch.F"}]}`.

  Son datos nuevos: nadie los leía antes, y los ficheros `.ogrdata` no
  dependen de ellos.
- `i18n.en.texts.footnotes` → `i18n.<idioma>.texts.legend: [{"symbol":
  "arrow" | "na", "text": "…"}]`, en los dos idiomas. Se pasa así:
  - Las marcas de transcripción «(flecha)» y «(leyenda de la flecha)»
    desaparecen.
  - En flysch, el `': '` inicial pasa a ser el separador que se dibuja
    tras la flecha.
  - El resto del texto queda letra por letra.

  `notes_html` cambia para leer `legend`.
- `i18n.<idioma>.source`: la referencia legible en cada idioma. `citation`
  no cambia.

## Validación numérica

No hay cálculo nuevo. La lectura de GSI se valida contra las cartas
publicadas con los tests de la spec 022, que no se tocan: los puntos de
control dan un error máximo de 1,3 GSI, y el interpolador reproduce su
propio resultado con ±0,05. Un test nuevo comprueba que el clic en la
vista nueva, pasado a (u, v) por la transformación de la escena, da en
los puntos de control el mismo GSI que `gsi_at` (±0,1), con el zoom de
ajuste y con el zoom al máximo. Los croquis no tienen referencia
numérica: los aprueba la propietaria (criterio de finalización).

## Estrategia de tests

`tests/test_spec_034.py`. Lo primero, en el núcleo, sin Qt:

- **Fidelidad.** Para cada carta y cada idioma, todo texto de
  `i18n.<idioma>` que la carta original tiene aparece exactamente una
  vez en lo que da `gsi_chart_sheet`. Son estos:
  - el título y las instrucciones;
  - los rótulos de eje y las flechas;
  - cada columna y cada fila o tipo;
  - la nota, la nota lateral, la leyenda y la fuente.

  Además, ningún texto de lo que da `gsi_chart_sheet` falta en los datos.
- **Cajas.**
  - Todas caen dentro de la hoja.
  - Ninguna pisa la rejilla ni a otra.
  - Hay una caja de croquis por estructura o tipo: 6, 8 y 11.
- **Croquis.**
  - Hay 25 recetas, una por clave.
  - Las primitivas caen dentro del cuadrado unidad.
  - Generar dos veces da lo mismo.
  - Los parámetros cumplen lo que dicen sus descripciones:
    - número de familias de juntas: blocky = 3, very blocky ≥ 4,
      intact ≤ 2 trazas;
    - proporción de arenisca, de mayor a menor:
      B > C ≈ 0,5 > D > E > G, I > III y IV ≈ 0,5;
    - plegado: ninguno en A–E, G, I y II; suave en III–VI; intenso en
      VII y VIII; caótico en F, H, X y XI;
    - fragmentos sueltos en disintegrated, H, IX y XI.
- **Datos.** `_keys(en) == _keys(es)` con `legend` y `source`, y ninguna
  marca «(flecha)».

En la ventana, sin pantalla:

- **El texto cabe.** Ninguna caja de texto se sale (el alto del
  documento ≤ su caja), en inglés y en español, en las tres cartas, y
  ningún papel baja del suelo de tamaño. Se mide con las fuentes de la
  suite, que son más anchas que las de Windows: es el peor caso. Si solo
  fallara por las fuentes, se mide en un proceso con
  `QT_QPA_FONTDIR=C:/Windows/Fonts`, como RF-18 de la spec 033.
- **Sin imágenes.** No hay `QGraphicsPixmapItem` en la escena.
- **El clic.** Un clic simulado en la posición de pantalla de cada punto
  de control da el mismo GSI que `gsi_at` (RF-9). `test_gsi_charts.py`
  sigue en verde sin tocarlo.
- **El resaltado.** Un movimiento simulado sobre una celda muestra las
  dos bandas en la fila y la columna correctas, y en flysch el contorno
  del tipo; fuera de la rejilla no se ve ninguna (RF-10).
- **Zoom.**
  - Al abrir, la carta entera cabe en la vista (RF-11).
  - Ctrl + rueda, `ZoomIn`, `ZoomOut`, Ctrl+0 y el botón cambian la
    escala dentro de sus límites, y salen barras al ampliar (RF-12).
  - El diálogo abierto con el área de 1366 × 728 cabe en ella.
- **Idioma.** Cambiarlo cambia todos los textos, conserva el GSI elegido
  y el zoom, y tarda < 400 ms. Abrir la carta tarda < 400 ms (RF-13,
  U17).
- **Tema.** El trazo de los croquis y del texto es el color de texto del
  tema, en claro y en oscuro, con contraste ≥ 4,5:1 sobre el fondo
  (RF-8, U13).
- **Fuente.** El texto de la fuente está en la escena, y el aviso de
  traducción sale solo en español (RF-5).
- **Selector de 2000.** Para cada clave, el nombre del selector es igual
  al de la carta general, en los dos idiomas (U14).

Para la validación, la propietaria revisa:
- 12 capturas: tres cartas, en inglés y en español, en claro y en oscuro,
  a 1366 × 768 y ampliadas;
- una lámina con los 25 croquis junto a sus descripciones.

## Riesgos

- **Letra pequeña en el ajuste.** Con el diálogo en 1366 × 728, la vista
  mide unos 966 × 429 px.
  - La carta general es vertical y su hoja es ≈ 1,6 veces más alta que
    ancha: ajustada, su texto queda en ≈ 5 px, ilegible.
  - Las horizontales quedan algo mejor.

  Es el caso límite que la spec ya acepta: se amplía con Ctrl + rueda
  bajo el cursor. Además, la línea de *hover* y el detalle de la celda,
  en la letra de la interfaz, siguen diciendo el texto de la fila y de
  la columna. Si la propietaria quiere que abra legible, sería abrir
  ajustada al ancho, y eso es otro cambio de RF-11.
- **El castellano en las cajas del original.** Algunas cajas del
  original van justas en inglés, y el castellano es un 20–30 % más
  largo:
  - las instrucciones;
  - las columnas en vertical de flysch;
  - los tipos de la heterogénea.

  El suelo del 70 % puede no bastar. Si no basta, falla el test de «el
  texto cabe», y se ensancha esa caja dentro de su hueco, sin cambiar la
  disposición.
- **Croquis.** No tienen una medida objetiva. Pueden necesitar varias
  vueltas con la propietaria. La lámina de los 25 se entrega pronto
  (en su propia tarea), antes de montar las cartas, para que las
  correcciones no lleguen al final.
- **Cambiar el motor de dibujo.** Pasar de Matplotlib a `QGraphicsView`
  puede romper lo que hoy usan los tests de la spec 022 y el diálogo.
  Por eso se conserva la API de `DigitizedGsiChart` y de
  `DigitizedGsiPage`, y esos tests se ejecutan en cada tarea.
- **Medir la disposición sobre las imágenes** (sobre todo la heterogénea,
  un JPEG de 922 × 691 px) da cajas con ±1–2 px de error. Es suficiente
  para la disposición, que no se usa para leer GSI.
