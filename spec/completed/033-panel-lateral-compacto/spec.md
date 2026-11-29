# Spec 033 — Panel lateral compacto: secciones plegables, campos sin flechas y entradas reagrupadas

> Estado: hecha (2026-11-29). Aprobada el 2026-11-28; cambios tras la
> aprobación, al final. Validación en `tasks.md`.

## Contexto y objetivo

La propietaria compara el panel lateral con ORMAS V2.0 y con el programa
de referencia (capturas del 2026-11-28). En los dos, las entradas de un
macizo rocoso (σci, GSI, mi, D con su botón de tabla, el rango de
tensiones y las constantes calculadas) caben en una columna estrecha sin
desplazar. En OGR Data el panel es largo: con Hoek-Brown generalizado hay
que desplazarse para pasar de σci a Ei. Le gusta el panel actual
(materiales múltiples, clasificador USCS, ajuste de ensayos) y quiere
conservarlo, pero más compacto:

1. La lista de materiales ocupa entre 110 y 170 px siempre, aunque solo se
   use al cambiar de material. Pide plegarla con un triángulo.
2. Las flechas de subir y bajar de los campos numéricos no se usan («los
   vas a introducir siempre a mano») y ocupan ancho. Se quitan **solo en
   el panel lateral**; los diálogos las conservan.
3. Los campos y botones se pueden agrupar mejor: hoy cada «Elegir…» es un
   botón con texto, los dos botones del material (clasificador, ajuste)
   ocupan una fila cada uno, y los quince campos de Hoek-Brown generalizado
   van en una sola lista.

Esta spec cambia el alcance de la spec 029 RF-2 (flechas visibles en
todos los campos numéricos): a partir de aquí, en todos menos en los del
panel lateral. El resto de la 029 (nada cortado, panel adaptable, sin
barra horizontal) se mantiene.

Objetivo: que lo que se usa en cada sesión quepa sin desplazar y que lo
menos frecuente se pueda plegar, sin perder ninguna función ni esconder
ningún valor que cambie el resultado.

## Usuarios / actores

- Geotécnico que introduce los datos de un material en el panel lateral,
  a menudo en un portátil de 1366×768.

## Historias de usuario

- H1: Como geotécnico quiero plegar la lista de materiales cuando trabajo
  en uno solo, para tener a la vista sus parámetros.
- H2: Como geotécnico quiero ver σci, GSI, mi, D y su botón de tabla en
  líneas compactas, como en ORMAS, sin flechas que no uso.
- H3: Como geotécnico quiero que lo que plego siga diciéndome lo
  importante (qué material, qué σ3max), para no olvidar un dato escondido.

## Requisitos funcionales (EARS)

**Secciones plegables**

- **RF-1** (ubicuo): EL SISTEMA mostrará cada sección del panel lateral
  («Materials» / «Materiales», «Material», «Stress range» / «Rango de
  tensiones», «Parameters» / «Parámetros», «Stiffness» / «Rigidez») con
  una cabecera que lleva un triángulo (▸ plegada, ▾ desplegada) y su
  título.
- **RF-2** (evento): CUANDO el usuario haga clic en la cabecera, o pulse
  Espacio o Intro con el foco en ella, EL SISTEMA plegará o desplegará la
  sección.
- **RF-3** (estado): MIENTRAS una sección esté plegada, EL SISTEMA
  mostrará en su cabecera un resumen de una línea: Materiales → nombre del
  material actual y número de materiales; Material → criterio; Rango de
  tensiones → aplicación y σ3max; Parámetros → los datos principales del
  criterio (en Hoek-Brown generalizado: σci, GSI, mi, D, o σci, mb, s, a
  MIENTRAS «Define by» sea «mb, s, a»); Rigidez → E y ν.
- **RF-4** (ubicuo): EL SISTEMA recordará entre sesiones qué secciones
  están plegadas, como ajuste del programa (no del proyecto); la primera
  vez todas estarán desplegadas.
- **RF-5** (ubicuo): EL SISTEMA ofrecerá en el menú «View» / «Ver» un
  submenú «Panel sections» / «Secciones del panel» con una entrada
  marcable por sección y otra para el bloque «Residual» (RF-17), y las
  acciones «Expand All» / «Desplegar todo» y
  «Collapse All» / «Plegar todo» (regla 3).
- **RF-6** (no deseado): SI una sección plegada contiene un campo con un
  error de validación (spec 030), ENTONCES EL SISTEMA lo indicará en su
  cabecera con un icono y un texto, sin desplegarla sola.
- **RF-7** (ubicuo): EL SISTEMA no registrará plegar o desplegar como un
  paso de deshacer ni como un cambio del proyecto.

**Campos numéricos del panel**

- **RF-8** (ubicuo): EL SISTEMA mostrará los campos numéricos del panel
  lateral sin botones de subir y bajar.
- **RF-9** (ubicuo): EL SISTEMA mantendrá las flechas de subir y bajar en
  los campos numéricos de los diálogos (spec 029 RF-2).
- **RF-10** (ubicuo): EL SISTEMA seguirá cambiando el valor de un campo
  del panel con las teclas ↑ y ↓.
- **RF-11** (evento): CUANDO el usuario gire la rueda del ratón sobre un
  campo numérico del panel que no tiene el foco, EL SISTEMA desplazará el
  panel y no cambiará el valor.

**Botones de tabla y del material**

- **RF-12** (ubicuo): EL SISTEMA mostrará cada botón «Pick…» / «Elegir…»
  como un botón compacto con icono, en la misma línea que su campo, de al
  menos 24 × 24 px, con un tooltip y un nombre accesible que digan qué
  tabla abre («Elegir σci de una tabla…»).
- **RF-13** (ubicuo): EL SISTEMA pondrá «Soil classifier (USCS)…» y «Fit
  lab data…» en una misma fila, y SI no caben enteros en el ancho del
  panel, ENTONCES uno debajo del otro (spec 029 RF-4).

**Parámetros agrupados**

- **RF-14** (estado): MIENTRAS el criterio sea Hoek-Brown generalizado, EL
  SISTEMA dividirá «Parámetros» en bloques con subtítulo: «Classification»
  / «Clasificación» («Define by», σci, GSI, mi, D), «Criterion constants»
  / «Constantes del criterio» (mb, s, a), «Deformability» /
  «Deformabilidad» (Ei, método de Erm, Erm), «Tensile» / «Tracción» (tipo
  de límite de tracción) y «Residual» (residual igual al pico y los campos
  residuales).
- **RF-15** (ubicuo): EL SISTEMA mostrará mb, s y a en una sola fila de
  tres campos, y SI no caben enteros, ENTONCES uno debajo de otro (spec
  029 RF-1 y RF-4).
- **RF-16** (estado): MIENTRAS el criterio no sea Hoek-Brown generalizado,
  EL SISTEMA agrupará sus campos en los bloques que tenga de «Peak» /
  «Pico», «Tensile» / «Tracción», «Residual», «Critical state» / «Estado
  crítico», «Plasticity» / «Plasticidad», «Initial state» / «Estado
  inicial», «Cone» / «Cono», «Cap» / «Casquete» y «Other» / «Otros», sin
  más de 9 campos por bloque, y SI todos sus campos caen en un mismo
  bloque, ENTONCES los mostrará sin subtítulo.
- **RF-17** (ubicuo): EL SISTEMA hará plegable el bloque «Residual», con
  su resumen («igual al pico» o los valores principales) en la cabecera,
  y lo mostrará plegado la primera vez.

**Objetivo de espacio**

- **RF-18** (ubicuo): EL SISTEMA mostrará sin desplazar el panel, a
  1366×768 con la ventana maximizada, Hoek-Brown generalizado por defecto
  y «Materiales» plegada, desde la sección «Material» hasta la fila de mb,
  s y a incluida.

**Sin pérdidas**

- **RF-19** (ubicuo): EL SISTEMA conservará todas las funciones del panel
  actual (materiales múltiples, colores, plantillas, duplicar y borrar,
  clasificador USCS, ajuste de ensayos, «Define by», «Deducir GSI
  equivalente», los selectores de tabla, la validación de la spec 030 y el
  orden de tabulación de arriba abajo).

## Requisitos no funcionales

- Sin cambios en el cálculo, en el formato `.ogrdata` ni en el
  portapapeles: no hay validación numérica nueva (regla 1 no aplica); los
  tests existentes de resultados siguen en verde sin tocarlos.
- Inglés y español; estilos `windows11` y Fusion; temas claro y oscuro
  (spec 029).
- Plegar o desplegar responde en menos de 100 ms y no redibuja las
  gráficas.

## UX

Reglas aplicadas: U1 y U10 (lo frecuente expuesto, lo raro plegable, el
resultado a la vista), U2 (bloques con subtítulo, ≤ 7 ± 2 elementos), U9 y
patrones prohibidos (lo plegado resume sus valores: nada que cambie el
resultado queda escondido sin rastro), U11 (los botones de icono con
tooltip), U12 (botones de icono ≥ 24 px), U13 (cabeceras con teclado y
foco, nombre accesible con el estado plegado/desplegado, *buddies*,
contraste en los dos temas), U3 (el submenú va dentro de «Ver»).

- [x] U1 El resultado principal se ve sin desplazar a 1366×768. (`test_ghb_fits_without_scrolling`: de «Material» a mb, s, a, a 1366×728; el panel de resultados, `test_spec_032`)
- [x] U2 Controles agrupados por significado; nada de proyecto/programa entre los del material. (bloques del núcleo, ≤ 7 campos; `test_blocks_at_most_nine`, `test_ux_025b`)
- [x] U3 No añade un menú de una sola entrada. (submenú dentro de «Vista», el nombre del programa desde la spec 024; la spec decía «Ver»)
- [x] U4 Atajos y nombres de la plataforma; `QDialogButtonBox`; Esc e Intro. (sin diálogos nuevos; Espacio e Intro en las cabeceras)
- [x] U5 Lo destructivo se deshace; solo se confirma lo irreversible. (plegar no destruye ni pregunta)
- [x] U6 Cada vista vacía dice cómo llenarla. (todo plegado: cada cabecera con su resumen)
- [x] U7 Validación en línea, tras actuar, con cómo arreglarlo. (aviso en la cabecera plegada; `test_collapsed_section_shows_errors`)
- [x] U8 Símbolos, unidades y decimales correctos; ninguna clave interna en pantalla. (`test_symbols_for_summaries_and_picks`, `test_section_summaries`)
- [x] U9 Valores por defecto con fuente; cada ajuste mueve el número (test). (ningún ajuste de cálculo nuevo; la entrada «Residual» se desactiva con motivo donde no hay bloque)
- [x] U10 Lo avanzado plegado, lo frecuente expuesto. (Residual plegado la primera vez; `test_first_time_all_expanded`)
- [x] U11 Tooltips con definición, unidad y fuente. (botones de tabla: qué tabla y su fuente; `test_pick_buttons_are_icons`)
- [x] U12 Acción frecuente en sitio fijo y visible. (botones de tabla ≥ 24 × 24 px junto a su campo)
- [x] U13 Teclado, foco, *buddies*, contraste AA, tema oscuro completo. (`test_section_toggles`, `test_section_accessible_name`, `test_tab_goes_down_the_sidebar`, `test_text_contrast_reaches_wcag_aa`, iconos por tema)
- [x] U14 Términos iguales en EN/ES, menús, informe y API. (glosario de la spec 024; `test_sidebar_in_spanish`)
- [x] U15 Sin *nagging*, red ni telemetría; progreso y cancelar si tarda.
- [x] U16 Mensaje final de qué se hizo. (no aplica: plegar no es una acción sobre el proyecto)
- [x] U17 Respuesta < 400 ms o indicador de trabajo. (plegar < 100 ms; `test_collapse_is_fast`)
- [x] Ningún patrón prohibido. (lo plegado dice sus valores y sus errores)

## Casos límite

- Todas las secciones plegadas: el panel muestra solo las cabeceras con
  sus resúmenes; el resto queda vacío, sin barra de desplazamiento.
- Cambiar de material o de criterio con secciones plegadas: los resúmenes
  se actualizan; el estado plegado no cambia.
- Cambiar de idioma (la ventana se reabre, spec 024): se conserva qué
  secciones están plegadas.
- Criterios con campos de tabla (spec 013b) o con muchos campos
  (NorSand): los bloques no superan 9 campos (RF-16).
- Panel en su ancho mínimo (spec 029 RF-5): los botones de icono no se
  cortan; mb, s y a pasan a una columna.
- Un campo con foco y la rueda del ratón: con el foco, la rueda cambia el
  valor como hoy (RF-11 solo aplica sin foco).

## Fuera de alcance

- Quitar las flechas de los diálogos.
- Mostrar la ecuación de Hoek-Brown en el panel (como ORMAS).
- Mover campos del panel a otros sitios (diálogos, menús) o quitar
  funciones.
- Guardar el ancho del panel entre sesiones (fuera de alcance ya en la
  spec 029).
- Agrupar los resultados del panel derecho: spec 032.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Capturas antes/después a 1366×768 en EN/ES y claro/oscuro, con
  Hoek-Brown generalizado y con Mohr-Coulomb.
- Revisión `/ux-review` del panel sin hallazgos P0.

## Dudas abiertas

Resuelta con la propietaria el 2026-11-28: las flechas se quitan solo en
el panel lateral.

- Ninguna abierta. Decisiones por defecto tomadas en la redacción, que la
  propietaria puede cambiar al aprobar: todas las secciones desplegadas la
  primera vez salvo el bloque «Residual» (RF-4, RF-17); el estado plegado
  es un ajuste del programa, no del proyecto (RF-4).

## Cambios tras la aprobación

Aprobados por la propietaria con el plan (2026-11-29):

- **RF-14**: el tipo de límite de tracción de Hoek-Brown generalizado no
  estaba en ningún bloque; va en un bloque «Tracción», entre
  «Deformabilidad» y «Residual».
- **RF-16**: con Pico, Residual, Tracción y Otros, NorSand dejaba 12
  campos en «Otros» y Softening-Hardening 10, más de los 9 que la propia
  RF-16 permite. Se añaden los bloques de los modelos de suelo (Estado
  crítico, Plasticidad, Estado inicial, Cono, Casquete) y la regla del
  criterio de un solo bloque, sin subtítulo (un subtítulo solo no agrupa
  nada, U2). El reparto de cada criterio está en el plan.
- **RF-3**: con «Define by: mb, s, a», GSI, mi y D no definen nada (spec
  028); el resumen de «Parámetros» dice entonces σci, mb, s, a, para no
  enseñar valores sin efecto (U9).
- **RF-5**: el bloque «Residual» se pliega (RF-17), así que también tiene
  su entrada en el submenú (regla 3).
