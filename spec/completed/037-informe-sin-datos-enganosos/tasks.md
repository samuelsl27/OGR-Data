# Tareas 037 — El informe sin parámetros que no se usan ni claves internas

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_037.py` (cabecera SPDX); los que cambian el
idioma o el registro lo restauran al terminar (regla 5). No hay textos
nuevos que traducir (plan: todos existen ya en `gui/i18n/`).

**Núcleo, sin Qt**

- [x] **T1** En `core/parameter_blocks.py`, la función que da los campos
  residuales que no se usan: los del bloque «Residual» sin la casilla,
  solo si el criterio tiene «Set Residual to Peak» y está en «Yes» — RF-1,
  RF-3
  - Hecho cuando: `test_residual_fields_unused` en verde: Mohr-Coulomb,
    Hoek-Brown, Hoek-Brown generalizado (por GSI y por «mb, s, a») y
    Drucker-Prager con «Yes» dan sus residuales y con «No» ninguno; Power
    Curve, Barton-Bandis (bloque «Residual» sin casilla), Cam-Clay y
    NorSand no dan ninguno.
- [x] **T2** `report.parameter_rows` salta los campos de T1, además de los
  de la spec 028, y deja la fila de la casilla — RF-1, RF-2, RF-3
  - Hecho cuando: `test_rows_without_unused_residuals` (los cuatro
    criterios con «Yes»: sin filas residuales y con «Set Residual to
    Peak: Yes»; con «No»: todas, con sus valores; cambiar solo la casilla
    cambia las filas) y `test_ghb_mb_s_a_residuals` (por «mb, s, a» con
    «Yes»: ni GSI/mi/D residual ni mb/s/a residual) en verde, y
    `tests/test_report.py` sin tocar y en verde.
- [x] **T3** `report.parameter_rows` salta también los campos que el
  registro marca sin uso — RF-6, RF-7
  - Hecho cuando: `test_rows_without_unused_fields` (recorre el registro
    entero: ningún campo sin uso sale y todo campo usado y activo sí; un
    material Power Curve por defecto sale sin sus seis filas sin uso),
    `test_unused_field_with_other_value` (un campo sin uso con un valor
    distinto del de por defecto tampoco sale) y
    `test_field_marked_used_comes_back` (un campo sin uso marcado como
    usado dentro del test, y restaurado, vuelve a salir) en verde.
- [x] **T4** Las filas que quedan y los grupos de resultados no cambian —
  requisito no funcional (ningún número cambia)
  - Hecho cuando: `test_kept_rows_and_results_unchanged` en verde: para un
    material de cada criterio, cada fila que sigue en el informe tiene el
    mismo texto que antes de la spec (las filas de `parameter_rows` sin
    filtrar, calculadas en el test a partir del registro) y
    `result_snapshot` da los mismos grupos con la casilla en «Yes» y en
    «No» cuando los residuales coinciden con el pico.

**Nombre del criterio en las vistas**

- [x] **T5** El subtítulo de una vista cambia una clave del registro por
  el nombre del criterio, en el idioma del informe — RF-5
  - Hecho cuando: `test_view_with_criterion_key` en verde: una vista con
    `generalized_hoek_brown` sale con «Generalized Hoek Brown» en inglés y
    «Hoek Brown generalizado» en español, y sin la clave; una vista con el
    nombre sigue saliendo igual.
- [x] **T6** La API crea las vistas con el nombre del criterio — RF-4,
  RF-1, RF-6
  - Hecho cuando: `test_api_report_names_and_rows` en verde:
    `report_generate` con una vista de un Hoek-Brown generalizado con
    «Yes» y de un Power Curve da un HTML sin `generalized_hoek_brown` ni
    `power_curve`, con el nombre de cada criterio en su subtítulo y sin
    filas residuales ni campos sin uso, ni en las vistas ni en «Defined
    Material Models».
  - Corrección al implementarla (2026-12-03): `report_generate` no tiene
    opción de idioma y escribe el informe siempre en inglés, así que el
    test de la API es en inglés. El español de las vistas lo cubren T5 (el
    nombre traducido, también desde una clave) y T7 (el informe de la
    ventana en español). Dar idioma al informe de la API queda fuera de
    esta spec.

**Ventana (offscreen)**

- [x] **T7** «Add View To Report» y la instantánea — RF-1, RF-4, RF-6,
  caso límite
  - Hecho cuando: `test_window_view_and_snapshot` en verde: con «Yes», la
    vista añadida no tiene filas residuales ni campos sin uso y lleva el
    nombre del criterio; si después se quita la casilla, la vista conserva
    sus filas y «Defined Material Models» del informe sigue el estado
    actual (con sus residuales).

**Cierre**

- [x] **T8** Validación final — RF-1 a RF-7
  - Hecho cuando: cada RF tiene su test en verde (tabla RF → test →
    resultado en este archivo), la lista UX de la spec (U8, U14) está
    marcada, se ha revisado a ojo un informe de la ventana y otro de la
    API para el mismo material en inglés y en español, y la suite entera
    pasa (`Failed: 0`). Si queda completa y sin pendientes, la carpeta pasa
    a `spec/completed/` y la hoja de ruta la marca hecha.

Cobertura: RF-1 (T1, T2, T6, T7), RF-2 (T2), RF-3 (T1, T2), RF-4 (T6,
T7), RF-5 (T5), RF-6 (T3, T6, T7), RF-7 (T3). Todos los RF están en
alguna tarea.

Nota (2026-12-03): la propietaria pidió hacer todas las tareas seguidas
(«continúa con todas las tareas hasta completar la spec»). Cada tarea se
cerró con sus tests escritos primero (fallando antes del cambio, salvo T4,
que solo comprueba) y la suite entera en verde.

## Validación (2026-12-03)

| RF | Test que lo cubre (`tests/test_spec_037.py`) | Resultado |
|---|---|---|
| RF-1 | `test_residual_fields_unused`, `test_rows_without_unused_residuals`, `test_ghb_mb_s_a_residuals`, `test_api_report_names_and_rows`, `test_window_view_and_snapshot` | verde |
| RF-2 | `test_rows_without_unused_residuals` (con «No», todas las filas residuales con sus valores; la casilla mueve el informe) | verde |
| RF-3 | `test_residual_fields_unused` (exactamente los cuatro criterios con la casilla; Power Curve y Barton-Bandis, con bloque «Residual» sin casilla, no cambian), `test_rows_without_unused_residuals` | verde |
| RF-4 | `test_api_report_names_and_rows` (las vistas de la API guardan el nombre; falla con el código de antes), `test_window_view_and_snapshot` | verde |
| RF-5 | `test_view_with_criterion_key` (clave → nombre en inglés y en español; un texto que no es clave queda igual) | verde |
| RF-6 | `test_rows_without_unused_fields` (registro entero: los 12 campos sin uso no salen, todo campo usado y activo sí), `test_unused_field_with_other_value`, `test_api_report_names_and_rows`, `test_window_view_and_snapshot` | verde |
| RF-7 | `test_field_marked_used_comes_back` | verde |
| No funcional (ningún número cambia) | `test_kept_rows_and_results_unchanged` | verde |

`test_window_view_and_snapshot` se comprobó también contra el código de
antes de la spec (con los cambios apartados): falla, como debe.

Suite entera: 458 tests, `Failed: 0` (en paralelo, 15 procesos, 58 s),
tras T7, y otra vez al cerrar con todo en git: 458, `Failed: 0` (58 s).

Lista UX de la spec:

- [x] U8 Ninguna clave interna en el texto del informe (comprobado en el
  HTML de la API y de la ventana: ni `generalized_hoek_brown` ni
  `power_curve`).
- [x] U14 Los nombres del informe son los de la interfaz, en los dos
  idiomas («Generalized Hoek Brown» / «Hoek Brown generalizado», «Set
  Residual to Peak» / «Residual igual a pico»).

Revisión a ojo (criterio de finalización): informe de la API (inglés) con
un Hoek-Brown generalizado y un Power Curve, e informe de la ventana en
español con un material de roca, renderizados con el motor del navegador.
Sin filas residuales ni campos sin uso en las vistas ni en «Defined
Material Models»; la fila de la casilla, presente; el nombre del criterio
en el subtítulo. El informe de la API solo existe en inglés (corrección de
T6), así que «la API en español» no se pudo revisar: no hay tal informe.

Anomalías vistas y no tocadas (regla 6), anteriores a esta spec:

- En el informe en español, las tablas de las **vistas** escriben los
  valores sí/no y de lista en inglés («Residual igual a pico: Yes»): la
  vista guarda sus filas sin traducir y el informe traduce solo el nombre
  de la fila. Pasaba igual con cualquier casilla antes de esta spec.
  «Defined Material Models» sí sale traducido.
- `report_generate` (API y MCP) no tiene opción de idioma.

Veredicto: **completa**. Sin tareas ni fuentes pendientes: la carpeta pasa
a `spec/completed/`.
