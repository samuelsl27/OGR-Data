# Plan 033 — Panel lateral compacto: secciones plegables, campos sin flechas y entradas reagrupadas

Sin código. Cada apartado dice qué RF cubre.

## Situación de partida (leída en el código el 2026-11-29)

- `gui/main_window.py` monta el panel lateral como cinco `QGroupBox`
  apilados dentro de un `SidebarScroll` (spec 029): «Materials» (árbol de
  110–170 px y tres botones), «Material» (nombre, criterio y los botones
  del clasificador y del ajuste, **uno por fila**), «Stress range»,
  «Parameters» (un único `QFormLayout` que `_rebuild_form` rehace al
  cambiar de criterio) y la rigidez (`gui/stiffness_panel.py`, que **es**
  un `QGroupBox` con el título «Stiffness (Linear Isotropic)»).
- Cada campo con tabla lleva un `QPushButton` «Pick…» con texto
  (`_pick_buttons`), con tooltip de la tabla y su fuente (spec 025f RF-8).
- Todos los campos numéricos son `NumberSpinBox` (spec 025e/030). Las
  flechas las dibuja la hoja de estilo de `gui/themes.py`
  (`_spin_rules`), que además reserva `padding-right` en **todo**
  `QAbstractSpinBox`: quitar los botones sin tocar esa regla dejaría el
  hueco vacío.
- Generalizado de Hoek-Brown tiene 19 campos en una sola lista; el
  registro (`core/models.py`) no dice a qué grupo pertenece cada uno.
  `tensile_cutoff_type` no cae en ninguno de los cuatro bloques de RF-14.
  Cam-Clay, Cam-Clay modificado y NorSand no tienen pico ni residual, y
  NorSand (12 campos) y Softening-Hardening (13) no caben en los bloques
  de RF-16 sin pasar de 9 (ver «Cambio de spec previo»).
- Medido sin pantalla (Git Bash, `QT_QPA_FONTDIR=C:/Windows/Fonts`,
  ventana 1366×728, Generalizado de Hoek-Brown por defecto): el visor del
  panel mide 636 px; «Materials» ocupa 242 px; la sección «Material»
  empieza en y = 257 y el campo `a` acaba en y = 802. Plegando
  «Materiales» (cabecera de ~28 px) `a` acabaría hacia y = 590, y la fila
  de mb, s y a ahorra otros ~66 px: RF-18 se cumple con margen.
- Tests que leen la forma actual del panel y habrá que adaptar (no son
  de validación numérica):
  `test_ux_025b.test_sidebar_holds_only_the_material` (busca los
  `QGroupBox` por título), `test_spec_029.test_arrows_are_drawn_by_the_theme`
  (mira las flechas de `_sig3max`, que pasa a no tenerlas: la spec 033
  cambia el alcance de la 029 RF-2) y, si hiciera falta,
  `test_spec_029._check_numbers` (supone que el campo puede tener
  flechas). `test_ux_025f` (orden de tabulación, botones «Pick») debe
  seguir en verde sin tocarlo.

## Cambio de spec previo (fase 7, con OK de la propietaria antes de implementar)

La spec deja cuatro huecos que el plan no puede rellenar por su cuenta:

1. **RF-14**: `tensile_cutoff_type` («Tipo de límite de tracción») no
   está en ningún bloque. Propuesta: un quinto bloque «Tensile» /
   «Tracción» entre «Deformabilidad» y «Residual».
2. **RF-16**: con Pico / Residual / Tracción / Otros, NorSand quedaría
   con 12 campos en «Otros» y Softening-Hardening con 10, más de 9 (lo
   prohíbe la propia RF-16 y su caso límite). Propuesta: bloques propios
   de los modelos de suelo (tabla de abajo): «Critical state» / «Estado
   crítico», «Plasticity» / «Plasticidad», «Initial state» / «Estado
   inicial», «Cone» / «Cono» y «Cap» / «Casquete».
3. **RF-16**: un criterio cuyos campos caen todos en un bloque los
   muestra sin subtítulo (un subtítulo solo no agrupa nada, U2). Con la
   tabla de abajo no pasa con ninguno de los diez, pero la regla queda
   escrita.
4. **RF-3**: con «Define by: mb, s, a» GSI, mi y D no definen nada (spec
   028, campos inactivos); el resumen de «Parámetros» dice entonces σci,
   mb, s, a. Mostrar GSI, mi y D como «los datos principales» sería un
   valor sin efecto a la vista (U9).

Y una aclaración de RF-5: el bloque «Residual» se pliega (RF-17), así
que también tiene su entrada en «Ver > Secciones del panel» (regla 3).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Un componente de sección plegable** (`gui/collapsible.py`, nuevo): cabecera + cuerpo. La cabecera es un `QToolButton` marcable (marcado = desplegada) que ocupa el ancho, con el icono del triángulo, el título y, a su derecha, el resumen y el aviso de error. Lo usan las cinco secciones y el bloque «Residual». | `QGroupBox` marcable: su casilla **desactiva** el contenido, no lo pliega. `QToolBox`: solo deja una página abierta. Un árbol de propiedades: reescribir el panel entero | RF-1, RF-2, RF-17 |
| **El triángulo es un icono SVG propio por tema** (`gui/icons/section_{collapsed,expanded}_{light,dark}.svg`, dibujados para este repo como las flechas de la spec 029), que la ventana vuelve a poner al cambiar de tema. El texto de la cabecera es solo el título traducido. | El carácter ▸/▾ en el texto: se mezcla con el texto traducido (lo leería `test_i18n`) y sin la fuente adecuada sale como un cuadro. `setArrowType`: lo dibuja el estilo, distinto en `windows11` y Fusion y mal con la hoja de estilo de `QToolButton` | RF-1, U13 |
| **Teclado**: el botón de cabecera toma el foco con Tab (`StrongFocus`); Espacio lo pliega de serie y la cabecera atiende también Intro. Su nombre accesible lleva el estado («Materials, collapsed» / «Materiales, plegada»); la descripción accesible, el resumen. | Solo ratón: incumple U13 | RF-2, U13 |
| **Resumen solo mientras está plegada**, en una etiqueta que se recorta con «…» y cuyo ancho mínimo es pequeño, para que un nombre largo no ensanche el panel (spec 029 RF-5). El texto completo va en el tooltip de la cabecera. | Resumen siempre visible: repite lo que el cuerpo ya enseña | RF-3 |
| **Qué dice cada resumen**: Materiales → «Roca 1 · 3 materiales»; Material → el criterio; Rango → «General · σ3max 18,75 MPa»; Parámetros → los campos de resumen que da el núcleo (GHB: «σci 75 MPa · GSI 50 · mi 10 · D 0», o σci, mb, s, a con «mb, s, a»); Rigidez → las dos primeras filas visibles de su tipo («E 5000 MPa · ν 0,3»; Cam-Clay y NorSand, las suyas); Residual → «igual al pico» o sus valores principales. Números con `core.numbers` y la coma del idioma (spec 025e); tensiones en la unidad de pantalla. | Un resumen fijo «E y ν» en todos los criterios: Cam-Clay a G constante y NorSand no tienen E | RF-3, RF-17 |
| **Los bloques y los campos de resumen se definen en el núcleo**, en un módulo nuevo `core/parameter_blocks.py` (sin Qt): por criterio, los bloques en orden (clave, título en inglés, claves de campo); los campos de resumen de «Parámetros» y de «Residual» según los parámetros (modo de GHB, «Set Residual to Peak»); y el símbolo corto de cada campo de resumen o con tabla («sigci», «GSI», «c», «phi»…, escrito con `symbols`). La ventana le pregunta. Un test comprueba que cada campo del registro está en un bloque y solo en uno, y que ningún bloque pasa de 9. | Un atributo `block` en cada `Field` de `core/models.py`: tocar las ~100 definiciones y que el agrupado quede repartido por el registro. Agrupar en la ventana: regla de capas (lo que solo sabe la ventana acaba difiriendo) | RF-14, RF-16, RF-3 |
| **Bloques por criterio**: la tabla de abajo. El orden de los campos dentro de cada bloque es el del registro, salvo donde el bloque los reúne. | — | RF-14, RF-16 |
| **«Parámetros» pasa a ser una pila de bloques**: cada bloque, un subtítulo en negrita y su propio formulario `responsive_form` (spec 029); «Residual» es una sección plegable anidada, con su cabecera un nivel más pequeña. `_rebuild_form` rehace la pila al cambiar de criterio; `_widgets`, `_editors`, `_field_labels`, las notas y los *buddies* siguen igual. | Un solo `QFormLayout` con filas de subtítulo y `setRowVisible` para plegar «Residual»: alinea las etiquetas de todos los bloques, pero el plegado de «Residual» sería otra pieza distinta de la de las secciones | RF-14, RF-16, RF-17 |
| **Una fila que se parte entera** (`WrapRow`, un `QLayout` propio en `gui/forms.py`): pone sus elementos en una fila si caben a su ancho preferido y, si no, todos en columna. Su ancho mínimo es el del elemento más ancho y responde a `heightForWidth`, así que no sube el mínimo del panel (spec 029 RF-5). La usan los dos botones del material y mb, s, a (cada uno con su etiqueta y su *buddy*; sus notas de rango, debajo de la fila). | Cambiar la dirección de un `QBoxLayout` en `resizeEvent`: el mínimo horizontal sería la suma de los tres campos y el panel ya no podría estrecharse; además parpadea. Un *flow layout* que reparte 2 + 1: RF-13 y RF-15 piden «uno debajo de otro» | RF-13, RF-15 |
| **Campos del panel sin flechas**: una subclase `PanelSpinBox(NumberSpinBox)` en `gui/number_spin.py`, con `NoButtons`, la propiedad `compact` y política de foco `StrongFocus`. `themes.py` añade `QAbstractSpinBox[compact="true"] { padding-right: … }` para quitar el hueco de las flechas. Se usa en todos los campos numéricos del panel (rango, parámetros y rigidez); los diálogos siguen con `NumberSpinBox`. | Recorrer el panel tras construirlo y quitar las flechas: el formulario se rehace al cambiar de criterio y habría que acordarse de repetirlo. Un parámetro `arrows=False` en `NumberSpinBox`: la rueda necesita sobrescribir `wheelEvent` igualmente | RF-8, RF-9 |
| **↑ y ↓ siguen cambiando el valor**: es el comportamiento de `QAbstractSpinBox` con o sin botones; solo se comprueba. | — | RF-10 |
| **Rueda sin foco**: `PanelSpinBox.wheelEvent` ignora el evento si el campo no tiene el foco, y el área de desplazamiento lo recibe. Con foco, cambia el valor como hoy. | Filtro de eventos en el área: tendría que adivinar qué widget hay bajo el ratón | RF-11 |
| **Botón de tabla con icono**: un `QToolButton` cuadrado del alto del campo (≥ 24 × 24 px) con un icono de tabla propio por tema (`gui/icons/pick_table_{light,dark}[_disabled].svg`). Tooltip: «Pick σci from a table…» seguido de la tabla y su fuente de hoy (spec 025f RF-8); nombre accesible: «Pick σci from a table…». Sigue en `_pick_buttons` y en el orden de tabulación. | Un icono estándar del estilo (`SP_FileDialogDetailedView`): cambia de dibujo con el estilo y no se lee en oscuro sin teñirlo. Conservar el texto «Pick…»: es el ancho que se quiere recuperar | RF-12, U11, U12 |
| **Error en una sección plegada**: la cabecera cuenta las notas de error de su cuerpo que no están ocultas por sí mismas (las de rango de la spec 030 y las de peso específico y profundidad de la spec 031, que ya calcula el núcleo) y, si hay alguna, muestra el icono de aviso del estilo y «1 value to correct» / «{0} values to correct». No se despliega sola. | Recalcular los problemas en la cabecera: una segunda copia de la regla de la spec 030 | RF-6 |
| **Estado plegado como ajuste del programa**: `app_settings()` (nunca `QSettings` a mano), clave `sidebar_collapsed`, texto con las claves separadas por comas (`materials,residual`), escrito en cada cambio. Sin la clave: solo «residual» plegado. La ventana nueva del cambio de idioma lo lee al construirse. No entra en `_state()` ni en el proyecto. | Guardarlo en el `.ogrdata`: es una preferencia de pantalla y cambiaría el formato (prohibido sin spec 007/011). Escribirlo al cerrar: el cambio de idioma y los tests lo perderían | RF-4, RF-7 |
| **El ancho no salta al plegar**: el `sizeHint` y el `minimumSizeHint` horizontales de una sección cuentan su cuerpo aunque esté plegado; en vertical, solo la cabecera. Así el panel abre con el mismo ancho esté como esté (spec 029 RF-5) y desplegar no lo ensancha. | Dejar que el cuerpo oculto no cuente: al desplegar, el mínimo crecería y el divisor saltaría | RF-2, spec 029 RF-5 |
| **Menú**: «View > Panel sections» / «Ver > Secciones del panel», con una entrada marcable por sección (Materiales, Material, Rango de tensiones, Parámetros, Residual, Rigidez), un separador, «Expand All» / «Desplegar todo» y «Collapse All» / «Plegar todo». Entrada y cabecera son el mismo estado (cambiar una mueve la otra). Cada entrada lleva su *status tip* (spec 025f RF-2); las letras Alt las pone `accelerators.assign`. | Atajos de teclado por sección: no los pide la spec y gastan combinaciones | RF-5, U3 |
| **Plegar no recalcula**: el cambio solo oculta el cuerpo, actualiza el resumen y guarda el ajuste; no llama a `refresh` ni a `_checkpoint`. Si el foco estaba dentro del cuerpo, pasa a la cabecera. | — | RF-7, RNF < 100 ms |
| **Los resúmenes se rehacen en cada `refresh`** y al cargar un material o cambiar de criterio (texto corto, sin cálculo). | Actualizarlos solo al plegar: un valor cambiado por deshacer dejaría un resumen viejo | RF-3, caso límite |
| **«Stiffness» deja de ser un `QGroupBox`**: `StiffnessPanel` pasa a ser el cuerpo de su sección, conserva `title()` y avisa cuando cambia («Stiffness (CamClay Isotropic)»), y la cabecera lo muestra; también da su propio resumen. | Dejar el `QGroupBox` dentro de la sección: dos títulos y dos marcos | RF-1, RF-3 |
| **RF-18 se mide con la ventana de 1366×728** (768 menos los 40 px de la barra de tareas de Windows, lo que deja la ventana maximizada), más estricto que el 1366×768 que usó la spec 032. | 1366×768: no es lo que ve la ventana maximizada | RF-18 |

### Bloques por criterio (propuesta del cambio de spec)

| Criterio | Bloques (campos) |
|---|---|
| Generalizado de Hoek-Brown (19) | Clasificación (define_by, σci, GSI, mi, D) · Constantes del criterio (mb, s, a) · Deformabilidad (Ei, método de Erm, Erm) · Tracción (tipo de límite de tracción) · Residual (residual igual al pico, GSI, mi, D, mb, s, a residuales) |
| Mohr-Coulomb (9) | Pico (c, φ) · Tracción (σt de pico) · Residual (igual al pico, σt, c, φ residuales) · Otros (tipo de material, dilatancia) |
| Hoek-Brown (8) | Pico (σci, mb, s) · Residual (igual al pico, mb, s residuales) · Otros (tipo de material, dilatancia) |
| Drucker-Prager (8) | Pico (q, k) · Tracción (σt de pico) · Residual (igual al pico, σt, q, k residuales) · Otros (dilatancia) |
| Power Curve (11) | Pico (a, b, c, d, ondulación) · Residual (los cinco residuales) · Otros (relación de dilatancia) |
| Barton-Bandis (5) | Pico (φr, JRC, JCS) · Residual (dilatancia, resistencia residual) |
| Cam-Clay y Cam-Clay modificado (8) | Estado crítico (M, referencia de volumen, volumen específico a presión unidad, κ, λ) · Estado inicial (consolidación inicial, OCR, preconsolidación) |
| NorSand (12) | Estado crítico (Γ, λ, M_TC) · Plasticidad (N, H0, Hy, χ_TC) · Estado inicial (ψ0, consolidación inicial, OCR) · Otros (ablandamiento del casquete, módulo de compresibilidad del fluido) |
| Softening-Hardening (13) | Pico (φ, c) · Tracción (σt de pico) · Cono (tipo de endurecimiento, propiedad, tabla, dilatancia, tipo de dilatancia del cono) · Casquete (tipo, endurecimiento, tensión media inicial, λ/κ, tabla) |

Ningún bloque pasa de 7 campos (U2: 7 ± 2).

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_data/core/parameter_blocks.py` (nuevo, con cabecera SPDX) —
  bloques por criterio, campos de resumen según los parámetros y símbolos
  cortos. RF-3, RF-14, RF-16, RF-17.
- `ogr_data/api/`, `ogr_data/mcp_server/` — sin cambios: plegar es de la
  pantalla. RF-7.
- `ogr_data/gui/collapsible.py` (nuevo, SPDX) — la sección plegable:
  cabecera, cuerpo, resumen, aviso de error, nombre accesible, tema. RF-1,
  RF-2, RF-3, RF-6.
- `ogr_data/gui/forms.py` — `WrapRow`. RF-13, RF-15.
- `ogr_data/gui/number_spin.py` — `PanelSpinBox`. RF-8, RF-10, RF-11.
- `ogr_data/gui/themes.py` — la regla `compact` de los campos sin
  flechas; estilo de las cabeceras (título en negrita, foco visible y
  contraste en los dos temas). RF-8, U13.
- `ogr_data/gui/icons/` — triángulos y tabla, claro, oscuro y
  desactivado. RF-1, RF-12.
- `ogr_data/gui/stiffness_panel.py` — cuerpo de sección, título y
  resumen; `PanelSpinBox`. RF-1, RF-3, RF-8.
- `ogr_data/gui/main_window.py` — secciones, bloques, botones de icono,
  fila del clasificador y el ajuste, fila de mb, s, a, menú, ajuste
  guardado, resúmenes, avisos, orden de tabulación con las cabeceras,
  iconos al cambiar de tema. RF-1 a RF-19.
- `ogr_data/gui/status_tips.py` — *status tips* del submenú. RF-5.
- `ogr_data/gui/i18n/es_main.py` — los textos nuevos de la ventana
  (abajo); títulos de bloque marcados `i18n: registry` y añadidos a
  `registry_labels` de `test_i18n` como los grupos de la spec 032.

### Textos nuevos (EN → ES)

Panel sections → Secciones del panel · Expand All → Desplegar todo ·
Collapse All → Plegar todo · collapsed / expanded → plegada / desplegada ·
Classification → Clasificación · Criterion constants → Constantes del
criterio · Deformability → Deformabilidad · Peak → Pico · Residual →
Residual · Tensile → Tracción · Other → Otros · Critical state → Estado
crítico · Plasticity → Plasticidad · Initial state → Estado inicial ·
Cone → Cono · Cap → Casquete · same as peak → igual al pico ·
Pick {0} from a table… → Elegir {0} de una tabla… · 1 material /
{0} materials → 1 material / {0} materiales · 1 value to correct /
{0} values to correct → 1 valor que corregir / {0} valores que corregir ·
los *status tips* de cada entrada. Los términos nuevos («Plegar»,
«Desplegar», los títulos de bloque) se añaden al glosario de la spec 024
como añadido posterior, como hizo la 032.

## Modelo de datos

Sin cambios en `.ogrdata`, portapapeles ni tablas de `ogr_data/data/`.
Solo una clave nueva en los ajustes del programa (`sidebar_collapsed`);
sin ella, el estado por defecto. Los proyectos viejos abren igual.

## Validación numérica

No hay fórmulas nuevas (regla 1 no aplica, como dice la spec). La
garantía es negativa: los tests de resultados (`test_hoek_brown.py`,
`test_criteria.py`, `test_spec_030.py`, `test_spec_031.py`,
`test_spec_032.py`…) siguen en verde **sin tocarlos**, y un test
comprueba que el mismo material da los mismos parámetros (`_params()`)
y los mismos grupos de resultados antes y después de plegar todo.

## Estrategia de tests

Tests nuevos en `tests/test_spec_033.py`.

- **Núcleo (sin Qt)**: cada campo de cada criterio en un bloque y solo
  en uno; ≤ 9 por bloque; los bloques y su orden de la tabla; campos de
  resumen de GHB por GSI y por mb, s, a; resumen residual «igual al
  pico» o sus valores; un símbolo para todo campo de resumen o con tabla.
- **Componentes (offscreen)**: la sección sola (clic, Espacio, Intro,
  nombre accesible con estado, resumen visible solo plegada, aviso con 1
  y con 2 errores, ancho igual plegada y desplegada); `WrapRow` (en fila
  a su ancho, en columna por debajo, mínimo = el más ancho);
  `PanelSpinBox` (sin rectángulos de flecha, el texto ocupa el campo, ↑ y
  ↓ cambian el valor, la rueda sin foco desplaza el área y no el valor,
  con foco lo cambia).
- **Ventana (offscreen)**: las cinco cabeceras en orden con su título;
  todo campo numérico del panel sin flechas y todos los de los diálogos
  del panel (ajuste, calibración, estimación, clasificador) con ellas;
  botones de tabla ≥ 24 × 24 px con tooltip y nombre «Pick σci from a
  table…»; clasificador y ajuste en una fila a 380 px y en columna en el
  mínimo; bloques de GHB y de cada criterio; mb, s, a en una fila; menú
  con sus entradas sincronizadas con las cabeceras; plegar no añade paso
  de deshacer ni marca el proyecto; estado recordado en otra ventana y
  tras cambiar de idioma; aviso de error en «Parámetros» y «Rango»
  plegados (GSI = 0; peso específico 0); resúmenes que cambian con el
  material y el criterio; plegar todo deja solo cabeceras, sin barra;
  plegar en < 100 ms sin redibujar las gráficas; RF-18 a 1366×728; el
  orden de tabulación de arriba abajo con las cabeceras (RF-19); y las
  funciones de RF-19 siguen respondiendo (añadir, duplicar, borrar,
  clasificador, ajuste, «Define by», deducir GSI, selectores).
- **Idioma y tema**: textos y nombres accesibles en inglés y español;
  `test_i18n` en verde (todo texto por `tr()`, sin claves sobrantes);
  iconos de triángulo y tabla visibles y con contraste en claro y oscuro,
  con `windows11` y Fusion (como `test_spec_029`); capturas antes/después
  a 1366×768 en EN/ES y claro/oscuro con GHB y Mohr-Coulomb para la
  validación.
- **Aislamiento (regla 5)**: los tests que pliegan restauran
  `sidebar_collapsed`, idioma y tema.

## Riesgos

- **Estilo `windows11`**: su `sizeFromContents` de los campos podría
  seguir reservando el sitio de las flechas con `NoButtons`. Se mide en
  la tarea de `PanelSpinBox`; si pasa, `PanelSpinBox.sizeHint` lo
  descuenta, como ya hace con el texto (spec 029 RF-1).
- **Tests de la forma antigua**: los tres citados arriba se adaptan en
  la tarea que cambia lo que leen, diciendo qué línea y por qué (la 033
  cambia la 029 RF-2; las secciones dejan de ser `QGroupBox`). No son de
  validación numérica. Si falla cualquier otro test, se informa con su
  salida antes de tocar nada.
- **Orden de tabulación**: las cabeceras entran en la cadena de
  `_apply_tab_order`; con el formulario rehecho por bloques la cadena
  debe seguir el orden de lectura (`test_ux_025f`).
- **Iconos propios**: dibujados para este repositorio (SVG simples, sin
  copiar de ningún programa); si la propietaria prefiere otro dibujo para
  la tabla, es cambiar el archivo.
- **Observación fuera de alcance (regla 6)**: la rueda sobre un
  desplegable del panel sin foco (criterio, aplicación, «Define by»)
  también cambia su valor al desplazar el panel. RF-11 solo habla de los
  campos numéricos; no se toca aquí. Si se quiere, es una línea de esta
  spec o una spec nueva.
