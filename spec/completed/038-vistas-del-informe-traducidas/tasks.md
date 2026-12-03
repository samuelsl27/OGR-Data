# Tareas 038 — Las vistas del informe, enteras en el idioma del informe

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_038.py` (cabecera SPDX); los que cambian el
idioma o el tema lo restauran al terminar (regla 5). No se esperan textos
nuevos que traducir (plan: todos existen ya en `gui/i18n/`); si una tarea
encuentra uno, lo añade a su `es_*.py` dentro de la misma tarea y
`test_i18n` lo exige.

**Núcleo, sin Qt**

- [x] **T1** `ReportView` con `snapshot` opcional (copia profunda del
  material); `views_section` escribe la tabla de parámetros de una vista
  con copia mediante `parameter_rows` y la traducción del informe, y la de
  una vista sin copia como hoy — RF-1
  - Hecho cuando: `test_view_parameters_in_report_language` (Hoek-Brown
    generalizado con «Set Residual to Peak» en «Yes» y el método de Erm
    generalizado: en español «Sí» y «Hoek & Diederichs generalizado
    (2006)», sin «Yes» ni el nombre inglés; en inglés, al revés) y
    `test_view_without_snapshot_unchanged` (una vista creada como las de
    la API y los tests de hoy da el mismo HTML que antes) en verde, y
    `test_report.py`, `test_spec_032.py` y `test_spec_037.py` sin tocar y
    en verde.
- [x] **T2** Lo mismo para la lista de resultados de una vista con copia
  y sin grupos (`computed_rows` con la traducción del informe); la copia
  no cambia al editar el material — RF-1, RF-2, RNF (instantánea, ningún
  número cambia)
  - Hecho cuando: `test_view_table_field_in_report_language`
    (Softening Hardening con sus tablas de endurecimiento: «filas» en
    español, «rows» en inglés; al escribir la tarea se puso Drucker-Prager
    por error, el campo de tabla es de Softening Hardening), `test_view_results_list_in_report_language`,
    `test_view_numbers_same_in_both_languages` (los números de la vista
    son iguales en los dos idiomas salvo el separador, e iguales a los de
    «Defined Material Models»), `test_view_material_name_not_translated`
    (materiales llamados «Material» y «Rock») y
    `test_view_snapshot_independent_of_material` en verde.
- [x] **T3** Título de la vista: `ReportView.title_kind` (el tipo en inglés) y
  un método que da el título con una traducción dada (automático
  `"<material> - <tipo traducido>"`, o el del usuario si lo renombró);
  `ReportViews.rename` no fija el título si el texto es el automático;
  `ReportViews.titles` con traducción; `views_section` y `samples` usan
  ese título — RF-3 (título), RF-4
  - Hecho cuando: `test_auto_view_title_in_report_language` («Rock -
    Strength Graphs» / «Rock - Gráficas de resistencia»),
    `test_renamed_view_title_kept` (igual en los dos idiomas, también en
    la tabla «Samples») y `test_rename_with_auto_title_keeps_it_automatic`
    en verde.
- [x] **T4** Imágenes por idioma: `ReportView.images_by_lang` opcional;
  `views_section` usa las del idioma del informe y, si no están,
  `images` — RF-3 (núcleo)
  - Hecho cuando: `test_view_images_by_report_language` (una vista con
    imágenes y pies distintos en inglés y en español: cada informe lleva
    los suyos y ninguno del otro) y `test_view_images_fallback` (sin
    `images_by_lang`, las de `images`, como hoy) en verde.

**Ventana (offscreen)**

- [x] **T5** En `gui/i18n`, el contexto «dibujar en el idioma X»: `tr` y
  `localize` en ese idioma mientras dura; restaura el anterior en un
  `finally`; no toca el `QLocale` ni los ajustes — RF-3
  - Hecho cuando: `test_drawing_language_context` (dentro, `tr` y
    `localize` del otro idioma; fuera, los de antes, también si dentro
    salta una excepción; `QLocale` por defecto y ajuste `language` sin
    cambiar) en verde.
- [x] **T6** `EnvelopeCanvas` guarda en inglés su título por defecto y las
  plantillas de sus ejes con la unidad, y tiene un método que los vuelve a
  escribir con `tr`; la ventana lo crea y le cambia la unidad con las
  claves — RF-3, RF-4, RF-5
  - Hecho cuando: `test_envelope_canvas_retranslate` (dentro del contexto
    en español, título «Tensiones principales» y ejes en español con la
    unidad; fuera, otra vez en inglés; un título propio de la spec 016 no
    cambia; la leyenda con nombres de material no cambia) en verde, y los
    tests de gráficas y unidades de hoy sin tocar y en verde.
- [x] **T7** Lo mismo en `PathCanvas`: título, ejes y aviso de gráfica
  vacía — RF-3, RF-5
  - Hecho cuando: `test_path_canvas_retranslate` (título, ejes con unidad
    y aviso «Sin trayectorias ni simulaciones calculadas» en español
    dentro del contexto; en inglés fuera; la leyenda «Path 1» no cambia;
    la exportación CSV sigue con los ejes en inglés) en verde.
- [x] **T8** `add_view_to_report` guarda la copia del material y el tipo,
  y dibuja cada gráfica en los dos idiomas (`images_by_lang`, pie = título
  de la gráfica en ese idioma o el propio); al acabar, idioma, textos y
  tema de los lienzos vuelven a ser los de la ventana. Medir el tiempo de
  añadir una vista en cada pestaña y anotarlo aquí — RF-1, RF-3, RF-4
  - Hecho cuando: `test_add_view_captures_both_languages` (ventana en
    inglés, las dos pestañas: pies en español del diccionario y en inglés
    los de siempre; ventana en español, el caso inverso),
    `test_add_view_restores_window` (con el tema oscuro: idioma, títulos,
    ejes y tema de los lienzos como antes) y
    `test_add_view_custom_graph_title` (el pie es el título propio en los
    dos idiomas) en verde; tiempos anotados.
  - Tiempos (2026-12-03, PC de desarrollo, offscreen, material de roca):
    «Strength Graphs» 0,09 s antes (las dos gráficas en un idioma) y
    0,16–0,19 s ahora; «Stress Path Graphs» 0,12 s antes y 0,27–0,34 s
    ahora. Unas dos veces y media como mucho; no se nota al usarlo.
- [x] **T9** «Manage Report View» muestra el título de cada vista en el
  idioma de la ventana y renombra con la regla de T3 — RF-4
  - Hecho cuando: `test_manage_views_titles_and_rename` (una vista
    automática se lista en el idioma de la ventana; confirmar la celda sin
    cambiarla la deja automática; renombrarla la fija en los dos idiomas)
    en verde, sin abrir el diálogo modal.
- [x] **T10** De punta a punta: el informe en español de vistas añadidas
  con la ventana en inglés, y al revés, con las dos pestañas y una gráfica
  de trayectorias vacía — RF-1, RF-3, RF-5, U14
  - Hecho cuando: `test_report_views_end_to_end` en verde: el HTML en
    español no contiene «Yes», «rows», «Strength Graphs», «Principal
    Stresses», «Axial Stress vs Axial Strain» ni el nombre inglés del
    método de Erm, y sí sus traducciones; el inglés, al revés; los nombres
    de rutas y materiales salen igual en los dos.

**Cierre**

- [x] **T11** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde (RF-1: T1, T2, T10;
    RF-2: T2; RF-3: T3, T4, T6–T8, T10; RF-4: T3, T6, T8, T9; RF-5: T6,
    T7, T10), un informe en español y otro en inglés con vistas de las dos
    pestañas añadidas en cada idioma revisados a ojo (capturas con
    `QT_QPA_FONTDIR`), la lista U14 de la spec marcada y la suite entera
    pasa (`Failed: 0`).

## Validación (2026-12-03)

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_view_parameters_in_report_language` («Sí» / «Yes», método de Erm), `test_view_table_field_in_report_language` («filas» / «rows», «Tabulado»), `test_view_results_list_in_report_language`, `test_add_view_captures_both_languages` (la ventana guarda la copia), `test_report_views_end_to_end` | verde |
| RF-2 | `test_view_numbers_same_in_both_languages` (mismos números que antes y que «Defined Material Models», solo cambia el separador), `test_view_material_name_not_translated` («Material», «Rock») | verde |
| RF-3 | `test_auto_view_title_in_report_language`, `test_view_images_by_report_language`, `test_drawing_language_context`, `test_envelope_canvas_retranslate`, `test_path_canvas_retranslate` (con el aviso de gráfica vacía), `test_add_view_captures_both_languages` (ventana en inglés y en español), `test_add_view_restores_window`, `test_report_views_end_to_end` | verde |
| RF-4 | `test_renamed_view_title_kept` (también en «Samples»), `test_rename_with_auto_title_keeps_it_automatic`, `test_envelope_canvas_retranslate` y `test_add_view_custom_graph_title` (título propio de la gráfica), `test_manage_views_titles_and_rename` | verde |
| RF-5 | `test_envelope_canvas_retranslate` (leyenda de materiales), `test_path_canvas_retranslate` («Path 1», «Test 1»), `test_report_views_end_to_end` | verde |
| No funcional (instantánea) | `test_view_snapshot_independent_of_material` | verde |
| Compatibilidad (vistas sin los campos nuevos: API, tests de las specs 015, 032 y 037) | `test_view_without_snapshot_unchanged`, `test_view_images_fallback`; `test_report.py`, `test_spec_032.py`, `test_spec_037.py` sin tocar | verde |

Contra el código de antes de la spec (con `ogr_data/` apartado en un
`git stash`), `test_report_views_end_to_end` falla, como debe; los demás
fallan también, salvo `test_add_view_restores_window` y
`test_window_canvases_follow_window_language`, que vigilan que no cambie lo
que ya iba bien (la ventana vuelve a su idioma y su tema).

Suite entera: 479 tests, `Failed: 0` (en paralelo, 1 min 18 s), tras T10
y otra vez al cerrar.

Lista UX de la spec:

- [x] U14 Ningún texto de la interfaz en inglés dentro de un informe en
  español (y al revés): comprobado en el HTML (test de punta a punta) y a
  ojo.

Revisión a ojo (criterio de finalización): un proyecto con una roca
(vistas de las dos pestañas añadidas con la ventana en inglés) y un suelo
(vistas añadidas con la ventana en español), informe generado en español
y en inglés tras cambiar de idioma, imágenes extraídas del HTML y miradas
una a una (offscreen, `QT_QPA_FONTDIR`). En el informe en español:
títulos de las vistas, pies, títulos y ejes de las gráficas, aviso de
gráfica vacía y tablas en español, también en las vistas añadidas en
inglés; en el inglés, al revés. Las leyendas («Rock», «Material», «Soil:
Test 1») salen igual en los dos. Las imágenes se toman con el tema claro,
como antes; `test_add_view_restores_window` comprueba que la ventana con el
tema oscuro vuelve a él.

Anomalías vistas y no tocadas (regla 6), anteriores a esta spec:

- En las gráficas de «Stress Path Graphs», los ejes de deformación (no de
  tensión) escriben sus marcas con punto también en español («0.02»):
  solo los ejes de tensión llevan el formateador con `localize`. Pasa
  igual en la ventana; en el informe se ve en la imagen española.
- La leyenda de la envolvente usa `"Material"` sin `tr()` cuando el
  material no tiene etiqueta (`gui/plots.py`, `_update_legend`).
- El motivo de «no disponible (…)» en la lista de resultados sale en
  inglés en los dos idiomas (es el texto de la excepción del núcleo),
  igual que en «Defined Material Models».

Veredicto: **completa**. Sin tareas ni fuentes pendientes: la carpeta pasa
a `spec/completed/`.
