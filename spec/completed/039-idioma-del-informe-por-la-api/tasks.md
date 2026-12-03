# Tareas 039 — El informe de la API y el MCP, también en español

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_039.py` (cabecera SPDX); los que cambian el
idioma de la ventana lo restauran al terminar (regla 5). Un solo texto
nuevo que traducir (plan: «no envelope to draw in this space»), en la
tarea que lo crea (T3); si otra tarea encuentra uno, lo añade a su
`es_*.py` dentro de la misma tarea y `test_i18n` lo exige.

**Idiomas sin Qt**

- [x] **T1** Paquete `ogr_data/i18n/` (cabecera SPDX): `LANGUAGES`,
  `DECIMAL_POINT`, carga y fusión de los diccionarios (con el error de
  clave traducida dos veces), `spanish()`, `translator(code)` y
  `localize(text, code)`. Los siete `es_*.py` se mueven con `git mv`
  desde `gui/i18n/`; `gui/i18n/__init__.py` usa y reexporta lo movido sin
  cambiar su comportamiento; la ruta citada en el docstring de
  `tests/test_spec_038.py` se actualiza — RF-1, RF-2 (base). Hecha:
  también el import de `es_tips` en `tests/test_ux_025f.py` (regla 9),
  que leía el diccionario en su ruta vieja.
  - Hecho cuando: `test_i18n_package_without_qt` (un subproceso que
    importa `ogr_data.i18n` y pide `translator("es")("Undo") == "Deshacer"`
    no carga PySide6 ni `ogr_data.gui`), `test_translator_ignores_window_language`
    (`translator("en")` da inglés con la ventana en español, y al revés) y
    `test_localize_by_code` («1.5» → «1,5» en «es», igual en «en») en
    verde, y `test_i18n.py` y `test_spec_038.py` sin tocar sus
    comprobaciones y en verde.
- [x] **T2** La ruta nueva de los diccionarios en la documentación:
  `AGENTS.md` (tabla de estructura, regla 2, «español solo en
  `ogr_data/i18n/` y en `spec/`», y la hoja `ogr_data/i18n` en la nota de
  capas), `.claude/skills/sdd-plan/SKILL.md` y
  `spec/features/000-plantilla/plan.md` — (soporte de T1, sin RF)
  - Hecho cuando: `git grep "gui/i18n/es_\|español solo en .gui/i18n"`
    fuera de `spec/completed/` no da resultados y la suite pasa.

**Gráficas de la API**

- [x] **T3** `api/render.py`: una función que construye la figura y
  `envelope_png` que la convierte en PNG; las dos reciben el idioma
  («en» por defecto). Ejes con las claves de la ventana traducidas, el
  aviso «no envelope to draw in this space» traducido (clave nueva en
  `ogr_data/i18n/es_report.py`: «sin envolvente que dibujar en este
  espacio») y las marcas de los ejes con el punto decimal cambiado por el
  separador del idioma. `tests/test_i18n.py` busca también las claves de
  `api/render.py` y `api/ops/output.py` — RF-6
  - Hecho cuando: `test_render_axes_in_spanish` (ejes «sigma3 (MPa)» /
    «tensión normal (MPa)» y «tensión tangencial (MPa)», marcas con coma y
    sin punto decimal), `test_render_empty_notice_in_spanish` y
    `test_render_english_unchanged` (los bytes del PNG sin idioma y con
    «en» son iguales, y los textos de la figura en inglés son los de hoy)
    en verde, `render_envelope` sin cambios y `test_i18n.py` en verde.

**`report_generate`**

- [x] **T4** Argumento `language` en `report_generate` de la API:
  normalizado a minúsculas y validado con `choice()` contra `LANGUAGES`
  antes de dibujar y antes de comprobar o crear el archivo; `None` es
  inglés. La respuesta lleva `language` — RF-2, RF-3, RF-4, RF-8.
  Hecha: el argumento del MCP se adelantó aquí desde T7, porque
  `test_mcp_server.py::test_tool_parameters_are_operation_parameters`
  exige que la herramienta y la operación tengan los mismos argumentos;
  T7 conserva sus tests.
  - Hecho cuando: `test_language_forms_accepted` («es», «ES», «Es», «en»,
    «EN»; la respuesta da el código en minúsculas),
    `test_language_rejected_without_writing` («es-ES», «es_MX», «spanish»,
    «español», «fr», «» y `5` dan `InvalidArgument` con «en» y «es» en el
    mensaje; no se crean ni el archivo ni la carpeta, y un archivo previo
    con `overwrite=True` queda con los mismos bytes) y
    `test_no_language_is_english` (sin idioma: `language == "en"` y
    `<html lang="en">`) en verde.
- [x] **T5** El informe en el idioma pedido: `build_html` con
  `translator(code)`, `lang` y `DECIMAL_POINT[code]`; las vistas se crean
  con `rpt.material_view(m, unidad, "Strength Graphs", …)` (copia del
  material, título automático), dibujadas en el idioma pedido y con los
  pies «Principal Stresses» y «Shear - Normal Stresses» traducidos;
  `views` de la respuesta con los títulos como los escribe el informe —
  RF-1, RF-6, RF-8, RNF (ningún número cambia)
  - Hecho cuando: `test_api_report_in_spanish` (material de roca y de
    suelo con una vista: títulos de sección, criterios, parámetros, grupos
    de resultados y «Sí»/«No» en español, coma en las celdas, pies
    traducidos, título «Rock - Gráficas de resistencia» en el informe y
    en `views`), `test_api_report_numbers_same_in_both_languages` (las
    celdas en «es» con «,» → «.» son las de «en») y
    `test_api_view_title_and_captions_english` (en inglés: «Rock - Strength
    Graphs», «Principal Stresses», «Shear - Normal Stresses») en verde, y
    `test_api.py`, `test_spec_032.py` y `test_spec_037.py` en verde; si
    alguno de estos falla por el cambio de título o de pies, se reporta
    antes de tocarlo (regla 6).
- [x] **T6** Inglés por defecto aunque la ventana esté en español en el
  mismo proceso, y la API sigue sin cargar Qt con el informe en español —
  RF-4
  - Hecho cuando: `test_no_language_ignores_window_language` (con
    `gui.i18n.set_language("es")`, restaurado después, `report_generate`
    sin idioma escribe en inglés y con punto decimal),
    `test_explicit_english_equals_default` (con «en» y sin idioma, el mismo
    documento salvo la fecha) y el test de capas de `test_api.py` ampliado
    con una llamada con `language="es"` en verde.

**Catálogo y MCP**

- [x] **T7** `catalog("report_sections")` añade `languages`; la
  herramienta `report_generate` del MCP gana `language` (texto opcional,
  con «en» y «es» en su descripción) y la guía del MCP («Outputs») lo
  menciona — RF-2, RF-3, RF-7
  - Hecho cuando: `test_catalog_report_languages`
    (`["en", "es"]`), `test_mcp_report_language` (por el servidor MCP:
    «ES» escribe en español y la respuesta dice «es»; «es-ES» da el error
    con los idiomas y no escribe nada) y `test_mcp_describes_languages`
    (la descripción del argumento y la guía nombran «en» y «es») en verde,
    y `test_mcp_server.py` en verde.

**La API frente a la ventana**

- [x] **T8** Comparación con la ventana (offscreen): el mismo proyecto,
  una vista de la pestaña de resistencia del mismo material y las mismas
  secciones, en inglés y en español — RF-5, U14
  - Hecho cuando: `test_api_report_matches_window` (para cada idioma, el
    HTML de la ventana y el de la API son iguales tras quitar las
    imágenes y la línea de la fecha de generación) en verde. Una
    diferencia que no sea de imagen ni de fecha se reporta antes de
    corregirla (regla 6).

**Cierre**

- [x] **T9** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde (RF-1 T1/T5, RF-2 T4/T7,
    RF-3 T4/T7, RF-4 T4/T6, RF-5 T8, RF-6 T3/T5, RF-7 T7, RF-8 T4/T5), la
    lista UX de la spec (U14) está marcada con la evidencia de T8, un
    informe en español generado por el MCP se compara a ojo con el de la
    ventana para el mismo proyecto (criterio de finalización de la spec),
    el roadmap la marca hecha y la suite entera pasa con `Failed: 0`.

## Validación (2026-12-03)

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_api_report_in_spanish` (secciones, criterios, parámetros, grupos de resultados, «Sí», coma en todas las celdas, `lang="es"`), `test_mcp_report_language`, `test_i18n_package_without_qt`, `test_translator_ignores_window_language` | verde |
| RF-2 | `test_language_forms_accepted` («es», «ES», «Es», «en», «EN»), `test_mcp_report_language` («ES» por el protocolo) | verde |
| RF-3 | `test_language_rejected_without_writing` («es-ES», «es_MX», «spanish», «español», «fr», «», `5`: error con «en» y «es», sin carpeta ni archivo nuevos, archivo previo intacto con `overwrite`), `test_mcp_report_language` («es-ES» por el protocolo) | verde |
| RF-4 | `test_no_language_is_english`, `test_no_language_ignores_window_language` (ventana en español en el mismo proceso), `test_explicit_english_equals_default`, `test_render_english_unchanged` | verde |
| RF-5 | `test_api_report_matches_window` (ventana y API, en inglés y en español: iguales salvo imágenes y fecha), `test_api_view_title_and_captions_english` | verde |
| RF-6 | `test_render_axes_in_spanish` (ejes y coma en las marcas), `test_render_empty_notice_in_spanish`, pies traducidos en `test_api_report_in_spanish` | verde |
| RF-7 | `test_catalog_report_languages`, `test_mcp_describes_languages` (descripción del argumento y guía) | verde |
| RF-8 | `test_language_forms_accepted`, `test_no_language_is_english`, `test_api_report_in_spanish` (`views` como en el informe) | verde |
| No funcional (ningún número cambia) | `test_api_report_numbers_same_in_both_languages` | verde |
| Capas (la API sin Qt ni ventana) | `test_api.py::test_layering_no_qt_no_gui_no_sdk`, ampliado con el informe en español y una vista | verde |
| Compatibilidad | `test_api.py`, `test_spec_032.py`, `test_spec_037.py` y `test_spec_038.py` sin cambiar sus comprobaciones; los PNG de `render_envelope` idénticos byte a byte a los de antes (comprobado con su huella antes y después de T3) | verde |

Contra el código de antes de la spec (un `git worktree` en `1152e37` con
`tests/test_spec_039.py` copiado), fallan 16 de 18 tests. Los dos que
pasan (`test_i18n_package_without_qt`, `test_localize_by_code`) lo hacen
por un artefacto: la instalación editable resuelve el paquete
`ogr_data.i18n`, que no existía allí, con el del repositorio.

Revisión a ojo (criterio de finalización): mismo proyecto (material de
roca, vista de la pestaña de resistencia, MPa) con la ventana en español
y por el MCP con `language="ES"`: las mismas palabras en el texto, las
tablas y los pies («Tensiones principales», «Tensión tangencial - tensión
normal»), y los ejes de las gráficas de la API en español («tensión
normal (MPa)», «tensión tangencial (MPa)»). Diferencias que siguen, todas
de las imágenes y fuera de alcance (RF-5 las excluye; plan): la gráfica
de la API dibuja solo el material de la vista, sin el MC equivalente ni
título, escribe «sigma1» donde la ventana escribe «σ₁», y tiene otro
tamaño.

Suite entera: 497 tests, `Failed: 0` (en paralelo), tras T8 y otra vez al
cerrar.
