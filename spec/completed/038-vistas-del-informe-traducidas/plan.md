# Plan 038 — Las vistas del informe, enteras en el idioma del informe

Sin código. Cada apartado dice qué RF cubre.

## Situación de partida (leída en el código el 2026-12-03)

- `MainWindow.add_view_to_report` (`gui/main_window.py`) crea un
  `core.report.ReportView` con `parameters=report.parameter_rows(material,
  unit)` **sin traducción**: los valores sí/no, las opciones de lista y el
  «{0} rows: » de los campos de tabla quedan escritos en inglés. Lo mismo
  `results=computed_rows(...)` (la lista plana, que el informe usa cuando
  la vista no tiene grupos). `views_section` traduce solo el nombre de
  cada fila, no el valor. Los grupos de resultados (spec 032) ya se
  escriben al generar el informe, en su idioma.
- El título de la vista se compone al añadirla:
  `f"{material.name} - {tr('Strength Graphs')}"`, ya traducido.
  «Manage Report View» lo edita con `ReportViews.rename`, que sobrescribe
  `title`.
- Las imágenes son `(pie, PNG)` tomadas con `_canvas_png`: el pie es
  `axes.get_title()` en «Strength Graphs» (el título propio de la spec 016
  si lo hay) y `canvas.title` en «Stress Path Graphs».
- Los lienzos fijan sus textos al crearse: `EnvelopeCanvas` recibe el
  título y los ejes ya traducidos (`tr("Principal Stresses")`,
  `tr("sigma3 ({0})").format(u)`, y `set_axes_labels` al cambiar de
  unidad); `PathCanvas` recibe el título traducido y los ejes en inglés,
  que traduce en `set_display`. El aviso de gráfica vacía («No stress
  paths or computed test simulations») se traduce en `set_series`.
- Las marcas de los ejes usan `i18n.localize`, que lee el idioma activo
  **al dibujar**.
- Cambiar de idioma crea una ventana nueva (`set_language` + `adopt`),
  que hereda `report_views` tal cual.
- Las vistas no se guardan en el `.ogrdata` ni en el historial de
  deshacer: viven en memoria. El diálogo del informe ya pasa
  `translate=translator()` y `lang=current_language()` a `build_html`.
- La API (`api/ops/output.py`) crea sus vistas sin traducción; el idioma
  de su informe es la spec 039.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **La vista guarda una copia del material** (`ReportView.snapshot`, una copia profunda tomada al añadirla) y el informe escribe sus filas de parámetros y su lista de resultados al generarse, con `parameter_rows` / `computed_rows` y la traducción del informe: las mismas funciones que «Defined Material Models». | Traducir el valor ya escrito en `views_section` (`tr(value)`): no arregla «3 rows: (…)», que es un texto con formato, y traduciría un valor que coincida por casualidad con una clave. Guardar filas con una marca de «traducible»: repetiría la lógica de `parameter_rows` en otro formato. | RF-1, RF-2 |
| **La copia es profunda y nadie la toca**: editar el material después no cambia la vista. | Guardar una referencia al material: rompería la instantánea (spec 015). | RNF instantánea |
| **`parameters` y `results` siguen existiendo** y se usan cuando la vista no trae copia (las vistas de la API y las de los tests de hoy). | Quitarlos: obligaría a cambiar la API, que es la spec 039, y los tests de las specs 032 y 037. | RF-1 (compatibilidad) |
| **El título automático se compone al generar el informe**: la vista guarda el tipo en inglés (`title_kind`: «Strength Graphs» / «Stress Path Graphs») y el título que escribió el usuario solo si lo renombró. Un método del núcleo da el título de una vista con una traducción dada; lo usan el informe (cabecera de la vista y tabla «Samples») y «Manage Report View». | Guardar el título traducido y traducirlo otra vez al generar: el título lleva el nombre del material, que no es una clave. | RF-3, RF-4 |
| **Renombrar con el mismo texto no fija el título**: si lo que se escribe es igual al título automático que muestra la lista, la vista sigue siendo automática. | Fijarlo siempre que se edite la celda: confirmar la edición sin cambiar nada dejaría el título en el idioma de la ventana. | RF-4 |
| **Cada gráfica se dibuja en los dos idiomas al añadir la vista**: `images_by_lang = {"en": [...], "es": [...]}`; el informe usa la lista de su idioma y, si no está, `images` (como hoy). | Volver a dibujar al generar el informe: la vista ya no tiene el estado de la gráfica (rangos, capas, unidades, muestreador), solo un PNG. Abrir una ventana oculta en el otro idioma (como hace `set_language`): carísimo y tendría que reproducir todo ese estado. Avisar en vez de traducir: descartado en la entrevista. | RF-3 |
| **Un contexto «dibujar en el idioma X»** en `gui/i18n` cambia el idioma activo solo para `tr` y `localize` mientras dura, y lo restaura en un `finally`. No toca el `QLocale`, ni los ajustes, ni la ventana. | Llamar a `set_language`: cambia el `QLocale` por defecto y lo guarda en los ajustes, y no hace falta para dibujar una figura. | RF-3 |
| **Los lienzos guardan sus textos en inglés** (título por defecto y plantillas de ejes con la unidad) y tienen un método que los vuelve a escribir con `tr`; se llama dentro del contexto antes del `savefig` y otra vez al salir. El título propio de la spec 016 y las leyendas no se tocan. | Traducir el texto que ya muestra la figura buscándolo al revés en el diccionario: ambiguo con dos claves para la misma traducción y frágil con los textos con formato. | RF-3, RF-4, RF-5 |
| **El pie de cada imagen es el título de la gráfica en ese idioma**, o el título propio si lo tiene. | Traducir el pie aparte: es el mismo texto que el título y podrían decir cosas distintas. | RF-3, RF-4 |
| **Las marcas de los ejes siguen el idioma de la imagen** (coma en la española, punto en la inglesa), porque `localize` lee el idioma activo al dibujar. | Fijar el punto en las imágenes: la ventana en español ya muestra coma en sus gráficas, y la imagen tiene que ser lo que se ve. | RNF |
| **El aviso de gráfica vacía también se traduce**, junto con el título y los ejes: está dibujado en la imagen, y lo prohíbe la lista de U14 (RF-3 ampliado al aprobar el plan). | Dejarlo: una gráfica vacía de una vista en español diría «No stress paths…». | RF-3, U14 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_data/core/report.py` — `ReportView` con `snapshot`, `title_kind` e
  `images_by_lang` (todos opcionales, para que las vistas de hoy sigan
  valiendo); el método del título con traducción; `ReportViews.rename`
  con la regla del mismo texto, y `titles` con traducción;
  `views_section` y `samples` escriben filas, título e imágenes en el
  idioma del informe (RF-1 a RF-4).
- `ogr_data/gui/i18n/__init__.py` — el contexto «dibujar en el idioma X»
  (RF-3).
- `ogr_data/gui/plots.py` — `EnvelopeCanvas` y `PathCanvas` guardan sus
  textos en inglés y saben volver a escribirlos (RF-3, RF-4, RF-5).
- `ogr_data/gui/main_window.py` — crea los lienzos con las claves en
  inglés; `add_view_to_report` guarda la copia del material y el tipo, y
  dibuja cada gráfica en los dos idiomas (RF-1, RF-3).
- `ogr_data/gui/report_dialog.py` — «Manage Report View» muestra el
  título de cada vista en el idioma de la ventana y renombra con la regla
  del mismo texto (RF-4).
- `ogr_data/api/`, `ogr_data/mcp_server/` — sin cambios (spec 039).
- `ogr_data/gui/i18n/es_*.py` — previsiblemente sin textos nuevos: «Yes»,
  «{0} rows: », «Strength Graphs», «Stress Path Graphs», los títulos y
  ejes de las gráficas y el aviso de gráfica vacía ya están traducidos.
  Si al implementar aparece uno, va a su `es_*.py` y `test_i18n` lo exige.

## Modelo de datos

Sin cambios en `.ogrdata`, en el portapapeles ni en `ogr_data/data/`: las
vistas no se guardan. Los campos nuevos de `ReportView` son opcionales;
una vista sin ellos se escribe como hoy.

Memoria: cada vista guarda una copia del material y el doble de imágenes
(unos 2 × 30–60 kB por gráfica a 110 ppp). Aceptable para las pocas vistas
de un informe.

## Validación numérica

No cambia ninguna fórmula ni ningún número. Sin referencia externa que
aplicar: lo que se comprueba es que los números de la vista son los mismos
en inglés y en español (salvo el separador decimal) y los mismos que hoy,
y que las traducciones son las de los diccionarios `es_*.py`, que ya
revisa `test_i18n`.

## Estrategia de tests

`tests/test_spec_038.py`, con la cabecera SPDX.

- Núcleo, sin Qt:
  - Una vista con copia de un Hoek-Brown generalizado («Set Residual to
    Peak» en «Yes», método de Erm generalizado): el HTML en español dice
    «Sí» y «Hoek & Diederichs generalizado (2006)» y no «Yes» ni el nombre
    inglés; en inglés, al revés (RF-1).
  - Un Drucker-Prager con tabla de endurecimiento: «filas» en español,
    «rows» en inglés (RF-1).
  - Una vista sin grupos de resultados: la lista sale en el idioma del
    informe (RF-1).
  - Los números de la tabla de la vista coinciden en los dos idiomas
    cambiando solo el separador, y con los de «Defined Material Models»
    (RF-2, RNF).
  - Un material llamado «Material» o «Rock» sale con ese nombre en los
    dos idiomas (RF-2, caso límite).
  - Cambiar el material después de crear la vista no cambia la vista
    (RNF instantánea).
  - Título automático en los dos idiomas; renombrado, igual en los dos;
    renombrar con el mismo texto que el automático no lo fija (RF-3,
    RF-4).
  - Una vista sin los campos nuevos (como las de la API) se escribe igual
    que hoy (compatibilidad).
- Ventana (offscreen):
  - Con la ventana en inglés, «Add View To Report» en las dos pestañas:
    la vista trae imágenes en los dos idiomas; los pies en español son
    «Tensiones principales», «Tensión axial frente a deformación axial»…
    (los del diccionario) y los ingleses los de siempre (RF-3).
  - Lo mismo con la ventana en español y el informe en inglés (caso
    inverso).
  - Al terminar de añadir la vista, el idioma activo, el título y los ejes
    de los lienzos vuelven a ser los de la ventana (el contexto restaura).
  - Dentro del contexto, el lienzo muestra el título y los ejes del otro
    idioma; las leyendas («Path 1», el nombre del material) no cambian
    (RF-3, RF-5).
  - Una gráfica con título propio (spec 016): el pie es ese título en los
    dos idiomas (RF-4).
  - Una gráfica de rutas vacía: el aviso en el idioma de cada imagen
    (RF-3).
  - El informe en español de una vista añadida en inglés no contiene
    ningún título ni pie inglés (RF-3, U14).
- Idioma y tema: cada test que cambia el idioma lo restaura (regla 5). La
  imagen se toma con el tema claro como hoy; un test con el tema oscuro
  activo comprueba que tras añadir la vista el lienzo vuelve a su tema y
  su idioma.
- `tests/test_report.py`, `test_spec_032.py` y `test_spec_037.py` crean
  vistas sin los campos nuevos: siguen valiendo sin tocarlos.
- Criterio de finalización: un informe en español y otro en inglés con
  vistas de las dos pestañas añadidas en cada idioma, revisados a ojo
  (captura con `QT_QPA_FONTDIR`).

## Riesgos

- **El aviso de gráfica vacía** no estaba en RF-3; se añadió a la spec
  al aprobar este plan (fase 7, 2026-12-03).
- **Cambiar el idioma activo un momento** afecta a todo lo que llame a
  `tr` en ese tiempo. Se dibuja sin volver al bucle de eventos (el
  `savefig` es síncrono) y se restaura en un `finally`; un test comprueba
  que el idioma, los títulos y el tema vuelven.
- **Añadir una vista tarda más**: dos dibujos por gráfica (seis en «Stress
  Path Graphs» con sus cuatro lienzos, más la vuelta al idioma de la
  ventana). Se medirá al implementar y se anotará en la tarea; la spec lo
  acepta.
- **Textos de la figura que no se conocen hoy**: si al implementar
  aparece otro texto del programa dibujado en una gráfica (un rótulo de
  una capa, por ejemplo), se dice antes de tocarlo (regla 6).
- **Anomalía aparte, fuera de alcance**: la leyenda de la envolvente usa
  `"Material"` sin `tr()` cuando el material no tiene etiqueta
  (`gui/plots.py`, `_update_legend`). Se deja anotada; no la arregla
  esta spec sin OK.
