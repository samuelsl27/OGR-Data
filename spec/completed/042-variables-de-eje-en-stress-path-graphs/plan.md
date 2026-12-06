# Plan 042 — Variables de los ejes en las «Stress Path Graphs», y gráficas que se añaden y se quitan

Sin código. Cada apartado dice qué RF cubre. Escrito sobre la spec
revisada del 2026-12-06 y el código de `7196e1e`.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Módulo nuevo del núcleo `core/path_graphs.py`** (sin Qt): el catálogo de las 27 variables, el estado de una serie (ruta o ensayo) y los valores de cada variable, la disposición de las gráficas y sus reglas (máximo, última, por defecto, forma de la rejilla) | Calcular las variables en `main_window.py`, como hoy los cuatro pares: una regla que solo impone la ventana (regla de capas de `AGENTS.md`), y la API no la vería | RF-1, RF-2, RF-6, RF-7 |
| **Catálogo** con clave estable, nombre inglés y magnitud («stress» o «strain») por variable, en el orden de las capturas del Graph Editor (tabla de abajo). Las claves se guardan en el proyecto; el nombre inglés es la clave de traducción, el texto del CSV y el del eje | Guardar el nombre visible: cambiar una traducción rompería los ficheros | RF-2, RF-3, RF-9 |
| **Un estado común por serie**: seis tensiones efectivas, seis deformaciones (corte ingenieril, γ) y la presión intersticial por paso, en kPa. Todas las variables salen de él con su definición (abajo). Se calcula una vez por serie y redibujado, y lo comparten todas las gráficas | Una función por par de ejes: 27 × 27 combinaciones; o calcular cada variable desde cero en cada gráfica: σ1, σ2, σ3 piden autovalores por paso, y repetirlos por gráfica pone en riesgo los 400 ms (U17) | RF-1, RF-2, RNF U17 |
| **Ruta de laboratorio dibujable → estado axisimétrico**: XX = YY = σ'r, ZZ = σ'a, corte nulo; εXX = εYY = εr; u = la columna de la ruta no drenada, 0 en drenada y uniaxial. `PathInvariants` gana la presión intersticial (hoy la resta y la pierde) | Dejar las componentes de corte y σ2 como «sin dato» (spec antes de revisar): son valores conocidos (decisión 5 de la spec) | RF-13, RF-5 |
| **Orientación de los ensayos simulados**: la simulación guarda (a, x, y, a-x, x-y, a-y). ZZ = a siempre. Uniaxial, triaxial, biaxial y general: XX = x, YY = y, XY = x-y, XZ = a-x, ZY = a-y (el biaxial carga en X, como la columna SigmaXX de su tabla). Corte simple: XX = y, YY = x, XZ = a-y, **ZY = a-x**, para que el corte caiga en ZY como en su tabla (SigmaZY, EpsilonZY). Una sola tabla en el núcleo | Identidad para todos: el corte simple simulado saldría en XZ y no se compararía con la componente que nombra la tabla de la ruta | RF-2 |
| Deformaciones de corte **ingenieriles** (γ = 2ε), como las guarda la simulación y las entra la tabla de corte simple; en español «deformación angular» | Tensoriales: habría que dividir la tabla del usuario por 2 y no coincidiría con su laboratorio | RF-2 |
| Una serie que no se dibuja (ruta no verificada de la spec 021, ensayo con error de simulación) **no se dibuja en ninguna gráfica** y cada gráfica la cita en su nota con el motivo. El mecanismo «sin la variable elegida» queda en el núcleo (un valor o un motivo por variable), aunque hoy ninguna serie dibujable lo use | Nota solo para la variable que falta: las rutas no verificadas seguirían desapareciendo sin decirlo (U15) | RF-4 |
| La nota es una etiqueta de la ventana **bajo cada gráfica**, visible solo si hay algo que decir, con una línea por serie: «Not drawn: <serie> (<motivo>)» | Texto dentro de la figura de matplotlib: tapa los datos y entraría en la imagen del informe como si fuera parte de la gráfica | RF-4 |
| **Disposición = lista ordenada de gráficas** (id, variable X, variable Y, opciones) dentro de `graph_options["path_graphs"]`. Las cuatro de hoy conservan sus ids (`axial`, `volumetric`, `deviatoric`, `pq`); las nuevas, `graph5`, `graph6`… sin repetir | Un diccionario por posición: reordenar o quitar cambiaría los ids que usan los tests y la animación | RF-6, RF-9, RF-10 |
| **Máximo seis**; con seis «añadir» se desactiva y dice por qué; la última no se quita y dice por qué. Las dos reglas y sus motivos (en inglés) están en el núcleo; la ventana los pregunta y traduce | Comprobarlo en el editor y en el menú por separado: dos copias de la regla | RF-6, RF-7 |
| **Rejilla**: 1 gráfica → 1 columna; 2 a 4 → 2 columnas; 5 y 6 → 3 columnas (2 filas). Medido hoy a 1366×728: la zona de gráficas mide 774×639 px; con 3×2 cada gráfica queda en ≈245×183 px con la animación desplegada y ≈245×290 plegada | 2 columnas y 3 filas: ≈374×118 px con la animación desplegada, por debajo de lo legible | RF-6, U1 |
| **Panel de animación plegable** con `CollapsibleSection` (spec 033), clave propia en los ajustes (`app_settings()`), desplegado por defecto (como hoy) y con su entrada marcable en «View» | Moverlo al panel lateral (como el programa de referencia): cambia la spec 013c y el panel lateral, que tiene su propio límite de alto (spec 029) | RF-15, RF-6 |
| **Opciones de las gráficas de rutas = `PlotOptions` de la spec 016** sin los estilos de serie: título, posición de las etiquetas, rangos, ejes cuadrados y rejilla. `PathCanvas` las aplica como `PlotCanvas` | Una clase de opciones nueva: dos formatos para lo mismo | RF-14 |
| Rangos guardados en la unidad interna **de la gráfica** (MPa en ejes de tensión, como hacen hoy las de resistencia; adimensional en deformación) y editados con la escala **de cada eje**: el editor de hoy usa una sola escala para los dos ejes, que no vale con un eje de tensión y otro de deformación | Guardarlos en la unidad de pantalla: cambiar de unidad (spec 017) los dejaría mal | RF-14 |
| **Cambiar la variable de un eje devuelve ese eje a rango automático**; el otro conserva el suyo | Conservarlo: un rango en kPa aplicado a una deformación deja la gráfica vacía | RF-1 |
| **Título por defecto compuesto**: «{0} vs {1}» con los nombres de Y y X; en español «{0} frente a {1}» con la primera letra del segundo nombre en minúscula. La regla del idioma va en `ogr_data/i18n`. Reproduce los cuatro títulos de hoy en los dos idiomas; esos cuatro conservan su entrada en `es_main.py` (un título con traducción propia la usa), así los tests de la spec 038 no cambian | Una clave por combinación: 729 títulos | RF-14, RF-3 |
| **El editor lista las gráficas de la pestaña activa** (como el programa de referencia) y se abre seleccionando la gráfica de cuyo menú contextual viene. En las de rutas, el grupo «Axis Type» (X e Y, las 27 variables) en «Title and Axis», y «Series Display» desactivada con su motivo | Un editor aparte para las de rutas: dos diálogos para lo mismo (U14) | RF-1, RF-14 |
| **Añadir, quitar y restaurar en el editor** (botones «+», papelera y «Restore default graphs» bajo la lista) y en **«View → Stress Path Graphs»**: «Add Graph…» (añade y abre el editor sobre la nueva), «Remove Graph» (submenú con los títulos) y «Restore Default Graphs». El menú contextual de cada gráfica gana «Graph Editor…» y «Remove This Graph» | Quitar «la gráfica seleccionada» desde el menú: la pestaña no tiene selección de gráfica, y crearla es otra interfaz | RF-6, RF-7, RF-8 |
| **Gráfica nueva por defecto**: presión intersticial frente a deformación axial (la gráfica de triaxial más común que no está entre las cuatro) | Copiar la última: sale repetida y el usuario no ve que se añadió | RF-6 |
| **Deshacer**: la disposición forma parte de `graph_options`, que ya entra en la instantánea del historial (spec 023). Un paso por acción de menú y uno por editor aceptado (como hoy); textos nuevos «Add Stress Path Graph», «Remove Stress Path Graph» y «Restore Default Stress Path Graphs», deducidos del cambio en `history.describe_parts` | Un historial propio de las gráficas: dos historias que se desincronizan | RF-7, U5 |
| Cancelar el editor restaura también la disposición que tenía al abrirse (gráficas añadidas o quitadas en él) | Aplicar las altas y bajas al momento: Cancelar no cancelaría todo | RF-6, RF-7 |
| **Animación**: el punto actual se marca en cada gráfica con sus variables, tomando el paso del estado del ensayo; la superficie de fluencia se dibuja solo en las gráficas con X = p e Y = q | Superficie en todas: no tiene sentido fuera del plano p–q | RF-12 |
| **CSV**: dos columnas por serie con «<serie> <nombre inglés de la variable> (<unidad>)»; tensiones en la unidad de pantalla, como hoy | Cabeceras traducidas: los ficheros no cambian con el idioma (spec 024) | RF-11 |
| **Sin operaciones nuevas de API ni MCP**: la disposición viaja en `graph_options` del proyecto y la API la conserva al abrir y guardar (con test) | Una operación `path_graph_set`: la spec no la pide (fuera de alcance) | RF-9 |

### Las 27 variables

Orden de las capturas del Graph Editor. EN es la clave y el texto del
CSV; `symbols()` (spec 025e) escribe σ₁, σ₂ y σ₃ en pantalla.

| # | Clave | EN | ES | Magnitud | Definición (estado común) |
|---|---|---|---|---|---|
| 1 | `strain_xx` | Strain XX | Deformación XX | deformación | εXX |
| 2 | `strain_yy` | Strain YY | Deformación YY | deformación | εYY |
| 3 | `axial_strain` | Axial Strain | Deformación axial | deformación | εZZ |
| 4 | `strain_xy` | Shear Strain XY | Deformación angular XY | deformación | γXY |
| 5 | `strain_xz` | Shear Strain XZ | Deformación angular XZ | deformación | γXZ |
| 6 | `strain_zy` | Shear Strain ZY | Deformación angular ZY | deformación | γZY |
| 7 | `stress_xx` | Stress XX | Tensión XX | tensión | σ'XX |
| 8 | `stress_yy` | Stress YY | Tensión YY | tensión | σ'YY |
| 9 | `axial_stress` | Axial Stress | Tensión axial | tensión | σ'ZZ |
| 10 | `stress_xy` | Shear Stress XY | Tensión tangencial XY | tensión | τXY |
| 11 | `stress_xz` | Shear Stress XZ | Tensión tangencial XZ | tensión | τXZ |
| 12 | `stress_zy` | Shear Stress ZY | Tensión tangencial ZY | tensión | τZY |
| 13 | `volumetric_strain` | Volumetric Strain | Deformación volumétrica | deformación | εv = εXX + εYY + εZZ |
| 14 | `deviatoric_strain` | Deviatoric Strain | Deformación desviadora | deformación | εq = √(2/3 e:e) con signo de la carga (la de hoy; = εa − εv/3 en la ruta axisimétrica) |
| 15 | `p` | p | p | tensión | p' = (σ'XX + σ'YY + σ'ZZ)/3 |
| 16 | `q` | q | q | tensión | q = √(3 J2), sin signo |
| 17 | `sigma1` | sigma1 | σ₁ | tensión | mayor autovalor del tensor efectivo |
| 18 | `sigma2` | sigma2 | σ₂ | tensión | autovalor intermedio |
| 19 | `sigma3` | sigma3 | σ₃ | tensión | menor autovalor |
| 20 | `pore_pressure` | Pore Water Pressure | Presión intersticial | tensión | u |
| 21 | `total_stress_xx` | Total Stress XX | Tensión total XX | tensión | σ'XX + u |
| 22 | `total_stress_yy` | Total Stress YY | Tensión total YY | tensión | σ'YY + u |
| 23 | `total_axial_stress` | Total Axial Stress | Tensión axial total | tensión | σ'ZZ + u |
| 24 | `total_p` | Total p | p total | tensión | p' + u |
| 25 | `total_sigma1` | Total sigma1 | σ₁ total | tensión | σ1 + u |
| 26 | `total_sigma2` | Total sigma2 | σ₂ total | tensión | σ2 + u |
| 27 | `total_sigma3` | Total sigma3 | σ₃ total | tensión | σ3 + u |

Compresión positiva, como el resto del programa. p, q, εv y εq dan los
mismos números que hoy para las cuatro gráficas por defecto (lo comprueban
los tests de las specs 012, 013 y 021, que no se tocan).

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_data/core/path_graphs.py` (nuevo, cabecera SPDX) — catálogo;
  estado de una serie desde una `StressPath` o un `SimulationResult`
  (con la orientación por tipo de ensayo) o el motivo de no tenerlo;
  valores de una variable; `GraphSpec` (id, x, y, opciones) con ida y
  vuelta a dict; disposición por defecto; lectura tolerante de una
  disposición guardada; reglas de añadir y quitar con su motivo; forma de
  la rejilla.
- `ogr_data/core/states.py` — `PathInvariants` guarda la presión
  intersticial de la ruta (0 si es drenada o uniaxial).
- `ogr_data/core/history.py` — tres textos de paso nuevos en
  `describe_parts` y `STEP_TEMPLATES`.
- `ogr_data/core/numbers.py` — `sigma2` → σ₂ en `symbols()`.
- `ogr_data/i18n/__init__.py` — el título «Y vs X» por idioma.
- `ogr_data/i18n/es_main.py`, `es_history.py` — nombres de las 27
  variables, la plantilla «{0} vs {1}», menús, motivos, notas y pasos de
  deshacer.
- `ogr_data/gui/plots.py` — `PathCanvas` se construye desde un
  `GraphSpec`: rótulos, título por defecto, magnitud de cada eje, opciones
  de la spec 016, menú contextual con «Graph Editor…» y «Remove This
  Graph».
- `ogr_data/gui/main_window.py` — la rejilla se construye desde la
  disposición (gráfica + nota por celda); `_draw_path_graphs` toma los
  valores del núcleo; la disposición entra en `_state`,
  `_project_for_save`, `_show_project` y el cambio de idioma; menú
  «View → Stress Path Graphs»; animación con las variables de cada
  gráfica; CSV desde las variables; panel de animación plegable.
- `ogr_data/gui/graph_editor.py` — lista de la pestaña activa, «Axis
  Type», escala por eje, botones «+», papelera y «Restore default
  graphs», «Series Display» desactivada con motivo, Cancelar restaura la
  disposición.
- `ogr_data/api` y `ogr_data/mcp_server` — sin cambios (test de que la
  API conserva la clave).
- `tests/test_i18n.py` — recoge los nombres del catálogo, como hace con
  los pasos de deshacer.
- `spec/completed/011-proyectos-multi-material/spec.md` — línea en
  «Cambios» (como la de la spec 041).

## Modelo de datos

`.ogrdata` sigue en `ogr-data-project/3`. `graph_options` gana la clave
opcional `path_graphs`:

```json
"graph_options": {
  "principal": {"...": "spec 016"},
  "shear": {"...": "spec 016"},
  "path_graphs": [
    {"id": "axial", "x": "axial_strain", "y": "axial_stress",
     "options": {"title": "", "grid": true, "square_axis": false,
                 "labels_inside": false, "x_range": null, "y_range": null}},
    {"id": "graph5", "x": "axial_strain", "y": "pore_pressure", "options": {}}
  ]
}
```

- Sin la clave (proyecto nuevo o anterior a la spec): las cuatro de hoy
  (RF-10).
- Lectura tolerante: se ignoran las entradas con una variable desconocida
  o un id repetido; se toman las seis primeras; si no queda ninguna, las
  cuatro por defecto. Las opciones que faltan toman su valor por defecto.
- Una versión anterior del programa lee `principal` y `shear` e ignora
  `path_graphs`: abre el fichero con las cuatro gráficas.
- El portapapeles (spec 005) no cambia.

## Validación numérica

Referencias externas (regla 1), nunca lo que el programa dibuja hoy:

- **Triaxial elástico drenado** (solución cerrada, elasticidad lineal
  isótropa; Timoshenko y Goodier 1951): E = 20 000 kPa, ν = 0,3,
  σ'0 = 100 kPa, K0 = 1, εa impuesta. σ'a = σ'0 + E εa; σ'r = σ'0;
  εr = −ν εa; εv = (1 − 2ν) εa; εq = ⅔ (1 + ν) εa; p' = σ'0 + E εa/3;
  q = E εa; σ1 = σ'a, σ2 = σ3 = σ'0; corte nulo; u = 0; totales =
  efectivas. Tolerancia 1e-9 relativa.
- **Triaxial elástico no drenado** (misma solución con εv = 0 y presión
  de cámara constante; Wood 1990, *Soil Behaviour and Critical State Soil
  Mechanics*): εr = −εa/2; q = 3G εa con G = E/(2(1 + ν)); p' = σ'0
  constante; u = q/3; σ'r = σ'0 − u; totales: σa = σ'0 + q,
  σr = σ'0, p = σ'0 + q/3, σ1 total = σ'0 + q, σ2 total = σ3 total = σ'0.
  Tolerancia 1e-9 relativa.
- **Corte simple elástico drenado** (solución cerrada): τZY = G γ;
  normales constantes; εv = 0; p' constante; q = √3 τ;
  σ1,3 = σ'0 ± τ, σ2 = σ'0 (arranque isótropo); εq = γ/√3; la
  componente de corte está en ZY y las otras dos de corte son nulas.
  Tolerancia 1e-9 relativa.
- **Ruta de laboratorio**: los números del programa de referencia que ya
  usa la spec 021 (ruta triaxial no drenada, carga axial, σ'h0 = 100,
  SigmaZZ = 100/200/300, u = 0/10/20): σ'a = 100/190/280,
  p' = 100/123,33/146,67, q = 0/100/200; además u = 0/10/20, tensión
  axial total = 100/200/300 (la columna de la tabla), tensión radial total
  = 100 y σ2 = σ'r = 100/90/80. Tolerancia 1e-9.

Sin referencia externa (se dice en el test): la orientación del corte
simple simulado (ZY) y que el corte sea ingenieril: convenciones de este
programa, no verificadas en el de referencia.

## Estrategia de tests

Archivo nuevo `tests/test_spec_042.py` (cabecera SPDX); los que cambian
idioma, tema, unidad o ajustes los restauran (regla 5).

- **Núcleo (sin Qt)**: catálogo (27, orden, magnitudes); los cuatro casos
  de la validación; ruta no dibujable y ensayo con error → motivo;
  disposición: por defecto, ida y vuelta, lectura tolerante, máximo,
  última, forma de la rejilla; proyecto: ida y vuelta, fichero sin la
  clave → cuatro por defecto; historial: los tres textos nuevos; API:
  abrir y guardar conserva `path_graphs`.
- **Ventana (offscreen)**: las cuatro por defecto con los ids y datos de
  hoy (los tests de las specs 012, 013, 021, 025d y 038 siguen en verde
  sin cambios); cambiar una variable cambia los datos dibujados (regla 7);
  cada opción de RF-14 cambia la gráfica (regla 7); nota con la ruta no
  dibujable; añadir hasta seis, la séptima desactivada con motivo; quitar
  hasta una, la última desactivada con motivo; restaurar; cada acción se
  deshace y rehace; Cancelar el editor restaura la disposición; guardar,
  abrir, proyecto nuevo y cambio de idioma conservan o reinician la
  disposición; CSV con las cabeceras de las variables; vista del informe
  con los títulos nuevos; animación marcada en una gráfica de σ1 frente
  a deformación axial y superficie solo en p–q; quitar la gráfica animada.
- **Tamaño (U1)**: ventana de 1366×728 con seis gráficas, animación
  plegada y desplegada: cada gráfica ≥ 240×170 px y ninguna barra de
  desplazamiento. Necesita las fuentes de Windows (`tests/_needs.py`).
- **Tiempo (U17)**: cambiar una variable con seis gráficas, tres rutas y
  tres ensayos de 200 pasos redibuja en < 400 ms; se salta en la CI
  (`tests/_needs.py`, como los demás de tiempo).
- **Idioma y tema**: rótulos y títulos en EN y ES (los cuatro títulos por
  defecto iguales a los de hoy); `test_i18n` sin textos sin traducir ni
  claves muertas; captura de la pestaña con seis gráficas en los dos
  idiomas y los dos temas para la demostración manual.

## Riesgos

- **Orientación y γ sin verificar** en el programa de referencia (ver
  Validación): una sola tabla en el núcleo, documentada; si se verifica
  otra cosa, se cambia en un sitio.
- **Tamaño a 1366×768**: ≈245×183 px por gráfica con la animación
  desplegada es justo; la leyenda puede tapar datos. Se mide en el test de
  U1 y se revisa en la demostración manual; si no se lee, se pliega la
  animación por defecto con seis gráficas (cambio de spec).
- **Rendimiento**: σ1–σ3 piden autovalores por paso; el estado se calcula
  una vez por serie y redibujado, y el test de U17 lo vigila.
- **Tests existentes** que usan `_path_canvases["pq"]` y compañía: se
  conservan los ids de las cuatro por defecto.
- **Cambio de idioma**: la ventana se reconstruye (spec 024); la
  disposición viaja en el proyecto, como las opciones de las otras dos
  gráficas, y lo prueba un test.
