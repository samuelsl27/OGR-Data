# Plan 032 — Resultados agrupados por tipo y material Mohr-Coulomb equivalente

Sin código. Cada apartado dice qué RF cubre.

## Situación de partida (leída en el código el 2026-11-29)

- `core/material_results.py`: `ghb_result` (mb, s, a, σt, σc, σcm, c, φ y
  Erm de un Hoek-Brown generalizado), `overlay_mc` (c y φ equivalentes de
  la familia Hoek-Brown con las ec. 12–13 de Hoek et al. 2002, o el mejor
  ajuste por mínimos cuadrados de Power Curve y Barton-Bandis sobre la
  curva τ(σn) del rango), `computed` (diccionario plano de la API) y
  `ghb_computed` (portapapeles). Solo con el juego de pico.
- `gui/main_window.py` `_redraw`: monta a mano las nueve filas del
  Hoek-Brown generalizado (símbolos: mb, s, a, σt…) y, para los demás
  criterios, toma las de `report.computed_rows`, con rótulos largos
  («Best-fit MC cohesion c»). Dos fuentes para el mismo panel.
- `gui/results_panel.py`: un marco sin título con una cabecera (material y
  criterio), una rejilla de pares etiqueta–valor que se reutilizan, una
  nota y el botón «Copy material». Las filas no tienen tooltip. No hay
  área de desplazamiento.
- `core/report.py` `computed_rows`: lista plana bajo «Computed». En
  Hoek-Brown generalizado escribe mb y a con 4 decimales fijos y s con 6
  cifras, distinto del panel (formato de la spec 025e). Sin Erm, el
  informe dice «not computed (Define by mb, s, a without Erm)» y el panel
  «not computed» más una nota.
- `data/parameter_help.json`: ya tiene las entradas `result.mb` …
  `result.erm` (definición EN/ES, fuente y ecuación en `locator`, spec
  025f), pero ningún código las muestra.
- `core/material_factory.py`: las fábricas de materiales (USCS, base de
  datos, calibración, `.roc`). `Project.append` añade al final con nombre
  único y color; `Project.duplicate` inserta detrás del original.
- `core/history.py`: el texto del paso se deduce comparando estados; un
  material más es «Add Material '{0}'». La API registra un paso por
  operación que edita.
- «Deduce Equivalent GSI» (spec 028) es el precedente de una acción del
  menú «Materials» con su botón y un solo estado activado. Los menús de
  las gráficas ya dicen en el tooltip por qué una acción está desactivada
  (spec 025d RF-5).
- Spec 030 RF-5 y `test_spec_030`: con un dato fuera de rango el panel no
  muestra resultados; dice «Not computed: correct the values marked in the
  parameters.».
- Medido a 1366×768 (sin pantalla): el panel tiene 657 px de alto y cada
  fila ocupa 20 px. Hoy usa 270 px.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Los grupos se definen una sola vez, en el núcleo** (módulo nuevo `core/result_groups.py`). Para un material da los grupos en orden; cada uno con su clave, su título en inglés, una línea de origen, sus filas (clave, símbolo, nombre, valor en MPa, grados o sin unidad, o un texto fijo, y la clave de su ayuda) y sus notas. El panel, el informe y la API le preguntan. La ventana deja de montar filas y `report.computed_rows` se reescribe sobre él. | Agrupar solo en el panel: el informe seguiría con su lista, y las dos ya difieren hoy (decimales de mb, s y a; texto de Erm). RF-10 pide que sean iguales | RF-1, RF-10 |
| **Un solo texto para panel e informe.** El mismo módulo escribe cada fila en la unidad de pantalla con `core.numbers` (spec 025e). El panel rotula con el símbolo, como hoy, y pone el nombre en el tooltip; el informe rotula con nombre y símbolo, como hoy. Cada uno pone la coma decimal como ya hace. Consecuencia visible: en el informe mb, s y a pasan de decimales fijos al formato de pantalla (1.6768 → 1.67677). | Dos formateadores: es lo que hay y por eso difieren | RF-10 |
| **Qué lleva cada grupo**: la tabla de abajo. Ningún grupo pasa de 5 filas. | — | RF-2 a RF-7 |
| **El origen de cada grupo se dice en una línea bajo su título**: «Calculated from GSI, mi and D (Hoek et al. 2002, eqs. 3-5)», «Entered by the user (Define by mb, s, a)», «mb and s entered by the user; a = 0.5 (Hoek et al. 2002, eq. 1)»; en el ajuste, «Equivalent over sigt < sigma3 < sig3max (Hoek et al. 2002, eqs. 12-13)» o «Least-squares best fit over the range». | Una marca por fila («calc.» / «escrito»): tres marcas iguales por grupo, más ancho en un panel de 220 px | RF-4, RF-6 |
| **Erm lleva su método en la línea de origen del grupo del macizo** («Erm: Generalized Hoek & Diederichs (2006)», o «Erm entered by the user»). Sin Erm, el valor es «not computed» y la línea da el motivo de la spec 028. El informe dice lo mismo: desaparece su forma larga propia. | Dejar los dos textos de hoy: RF-10 pide los mismos valores | RF-7, RF-10 |
| **Ei se muestra solo si el método de Erm lo usa.** La regla va al núcleo (`core/hoek_brown.py`): solo el Hoek-Diederichs generalizado lee Ei. | Mirar el método en la ventana: el informe no lo sabría | RF-2 |
| **El ajuste sale de una sola función del núcleo** (`material_results.mc_fit`): c, φ, el tipo (equivalente o mínimos cuadrados) y el rango usado, de pico o residual. Familia Hoek-Brown: `hoek_brown.equivalent_mc`, la que ya usan el panel y el portapapeles. Power Curve y Barton-Bandis: `samplers.best_fit_mc` sobre la curva del rango. `overlay_mc` y `computed` pasan a llamarla. | Calcular el residual en la fábrica del material: sería una segunda ruta al mismo número | RF-5, RF-6, RF-14, RF-18 |
| **Rango del ajuste = el que usó el cálculo.** Familia Hoek-Brown: de σt (ec. 7) a σ3max, en σ3. Power Curve y Barton-Bandis: los extremos de la curva τ(σn), en σn (en Barton-Bandis el tope es el menor de σ3max y JCS). Se muestra como «de −69,17 a 7500 kPa», más la fila «Application». | Escribir solo «σt < σ3 < σ3max»: la historia H1 pide saber en qué tensiones vale | RF-5 |
| **Con datos fuera de rango no hay grupos**: se mantiene el mensaje de la spec 030 RF-5 y la acción de RF-11 se desactiva. Choca con un caso límite de la spec (ver «Dudas»). | Mostrar el último resultado válido: la spec 030 lo prohíbe («nunca los resultados de antes») y su test lo comprueba | RF-8, RF-12 |
| **El material equivalente lo fabrica el núcleo** (`material_factory.equivalent_mc`): Mohr-Coulomb con los valores por defecto del registro (tipo Plastic, dilatancia 0) y, encima, cohesión y rozamiento de pico = c y φ del ajuste, tracción de pico y residual 0, la rigidez copiada, aplicación Custom y el mismo σ3max. No copia estados de rotura, trayectorias ni simulaciones. | Hacerlo en la ventana: la API crearía otro material | RF-13, RF-17 |
| **Residual del equivalente.** Hoek-Brown y Hoek-Brown generalizado: si «Set Residual to Peak» está marcado, el equivalente también; si no, c y φ del ajuste con las constantes residuales y el mismo σ3max (ec. 12–13). Power Curve y Barton-Bandis: residual igual al pico, porque sus campos residuales no entran en ningún cálculo (spec 026). | Ajustar los residuales de Power Curve: darían un número a campos que el programa declara sin uso (regla 7) | RF-14 |
| **Cohesión en kPa = c en MPa × 1000**, una vez, en la fábrica. Es «el mismo número»: el test compara ese producto con `==` y el texto del panel con el del material nuevo. | Redondear al crear: el equivalente dejaría de coincidir con el panel | RF-18 |
| **El equivalente va detrás del original en la lista**, como «Duplicate Material», con el nombre único y el color de la spec 011 (`Project` gana insertar un material detrás de otro). | Al final, como los importados: lejos de su origen cuando hay varios materiales | RF-13 |
| **El nombre lo compone quien llama**: la ventana, con su idioma («{0} (equivalent MC)» / «{0} (MC equivalente)»); la API, en inglés o con el `name` que reciba. El núcleo solo lo hace único. | Componerlo en el núcleo: no conoce idiomas (principio 4) | RF-13, RF-17 |
| **Una acción (`QAction`) para el menú y el botón.** Va en «Materials», junto a «Deduce Equivalent GSI». El botón del grupo «Mohr-Coulomb Fit» es esa misma acción. | Dos controles con su propio estado: acaban distintos | RF-11, RF-12 |
| **El motivo de la acción desactivada sale del núcleo** (textos fijos: criterio sin ajuste; valores señalados por corregir; parámetros sin envolvente) y se pone en el tooltip de la acción (el menú «Materials» muestra tooltips, como los de las gráficas) y en su texto de la barra de estado. | Solo desactivarla, como «Deduce Equivalent GSI»: no dice por qué | RF-12 |
| **Crear es un paso de deshacer con el patrón de «Duplicate Material»**: guardar el formulario, insertar, cargar el material nuevo y cerrar el grupo. El texto del paso es el que ya existe («Add Material '{0}'»). | Un texto de paso nuevo: el historial deduce el texto del cambio y este ya lo describe | RF-15 |
| **Mensaje al crear** en la barra de estado, 10 s: nombre, c, φ, el rango en que vale, tracción en 0 y «Ctrl+Z lo deshace». | Un diálogo: U5 y U15 | RF-16 |
| **API y MCP**: operación `material_equivalent_mc` (material, `name` opcional) y su herramienta escrita a mano. Devuelve el detalle del material nuevo, el ajuste usado (c, φ, tipo, rango en kPa) y las notas de RF-16. Sin ajuste, `Conflict` con el motivo del núcleo. | Un parámetro de `material_duplicate`: no es un duplicado | RF-17, RF-15 |
| **`material_compute` añade `groups`** (clave, título, valores en kPa y grados, origen); `computed` no cambia. La spec aplica U14 también a la API. Va en una tarea aparte (ver «Dudas»). | Dejar la API solo con el diccionario plano: un agente no sabe en qué rango valen c y φ | U14 |
| **El contenido del panel va en un área de desplazamiento vertical**, sin barra horizontal. Con Hoek-Brown generalizado caben los cuatro grupos sin desplazar; el área solo actúa si la ventana es más baja o si se abre el muestreador. | Panel rígido como hoy: con 16 filas en vez de 9, su alto mínimo obligaría a la ventana a crecer más que una pantalla de 768 px | RF-1, U1 |
| **Tooltip de cada fila con lo que ya hay en `parameter_help.json`**, más la línea de la ecuación (`locator`) en las filas de resultados. Una fila escrita por el usuario (mb con «mb, s, a») usa la ayuda de su campo; una calculada, la de `result.*`. Entradas nuevas: `result.c` y `result.phi` de Power Curve y Barton-Bandis, `result.a` de Hoek-Brown (a = 0,5, ec. 1) y el rango del ajuste. | Escribir las definiciones en los diccionarios de la interfaz: duplica el fichero de ayuda | RF-1 (U11) |
| **Las vistas del informe guardan los grupos** (`ReportView` gana un campo; no se guarda en `.ogrdata`). Una vista sin grupos se pinta como hoy. `computed_rows` queda como la lista plana de las filas derivadas, con sus rótulos de hoy. | Borrar `computed_rows`: obliga a reescribir seis comprobaciones de las specs 015 y 028 que no cambian de sentido | RF-10 |

Grupos por criterio (RF-1 a RF-8). «Origen» es la línea bajo el título.

| Material | Clasificación de Hoek-Brown | Criterio de Hoek-Brown | Ajuste de Mohr-Coulomb | Parámetros del macizo rocoso |
|---|---|---|---|---|
| Hoek-Brown generalizado por GSI | σci, GSI, mi, D; Ei si el método lo usa | mb, s, a. Origen: calculados | c, φ, rango de σ3, aplicación. Origen: equivalente | σt, σc, σcm, Erm. Origen: método de Erm |
| Hoek-Brown generalizado por mb, s, a | — | σci, mb, s, a. Origen: escritos | igual | σt, σc, σcm, Erm escrito o «sin calcular». Origen: Erm escrito, o el motivo |
| Hoek-Brown | — | σci, mb, s, a = 0,5. Origen: mb y s escritos | igual | σcm |
| Power Curve, Barton-Bandis | — | — | c, φ, rango de σn, aplicación. Origen: mínimos cuadrados | — |
| Otros | El mensaje actual (spec 025b RF-9) | | | |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_data/core/result_groups.py` (nuevo, con cabecera SPDX): los
  grupos, sus filas y su texto (RF-1 a RF-8, RF-10).
- `ogr_data/core/material_results.py`: `mc_fit` (pico y residual, tipo y
  rango), el motivo de que no haya ajuste, `hb_terms` con el juego
  residual; `overlay_mc` y `computed` sobre `mc_fit` (RF-5, RF-6, RF-12,
  RF-14, RF-18).
- `ogr_data/core/hoek_brown.py`: qué métodos de Erm usan Ei (RF-2).
- `ogr_data/core/material_factory.py`: `equivalent_mc` (RF-13, RF-14).
- `ogr_data/core/project.py`: insertar un material detrás de otro con
  nombre único y color (RF-13).
- `ogr_data/core/report.py`: los grupos en «Defined Material Models» y en
  las vistas; `computed_rows` sobre los grupos; `ReportView` con grupos
  (RF-10).
- `ogr_data/data/parameter_help.json`: las entradas de ayuda que faltan
  (U11).
- `ogr_data/api/ops/materials.py`: `material_equivalent_mc`; `groups` en
  `material_compute` (RF-17, U14). `api/ops/output.py`: las vistas con
  grupos (RF-10).
- `ogr_data/mcp_server/server.py` y `guide.py`: la herramienta y su
  párrafo en la guía (RF-17).
- `ogr_data/gui/results_panel.py`: grupos con título, origen, filas con
  tooltip, botón del ajuste y área de desplazamiento (RF-1, RF-9, RF-11).
- `ogr_data/gui/main_window.py`: pintar los grupos del núcleo; la acción,
  su estado y su motivo; crear, seleccionar y avisar (RF-1, RF-8, RF-9,
  RF-11 a RF-16).
- `ogr_data/gui/parameter_tooltip.py`: la línea de la ecuación (U11).
- `ogr_data/gui/status_tips.py`: la frase de la acción nueva.
- `ogr_data/gui/i18n/es_report.py`, `es_main.py` y `es_tips.py`: textos
  nuevos (abajo).
- `spec/completed/024-interfaz-bilingue/plan.md`: los términos nuevos en
  el glosario (RNF de la spec).

Textos nuevos (inglés → español):

- Títulos: «Hoek-Brown Classification» → «Clasificación de Hoek-Brown»;
  «Hoek-Brown Criterion» → «Criterio de Hoek-Brown»; «Mohr-Coulomb Fit» →
  «Ajuste de Mohr-Coulomb»; «Rock Mass Parameters» → «Parámetros del
  macizo rocoso».
- Origen: «Calculated from GSI, mi and D (Hoek et al. 2002, eqs. 3-5)» →
  «Calculados con GSI, mi y D (Hoek et al. 2002, ec. 3-5)»; «Entered by
  the user (Define by mb, s, a)» → «Escritos por el usuario (Definir por
  mb, s, a)»; «mb and s entered by the user; a = 0.5 (Hoek et al. 2002,
  eq. 1)» → «mb y s escritos por el usuario; a = 0,5 (Hoek et al. 2002,
  ec. 1)»; «Equivalent over sigt < sigma3 < sig3max (Hoek et al. 2002,
  eqs. 12-13)» → «Equivalente en σt < σ3 < σ3max (Hoek et al. 2002, ec.
  12-13)»; «Least-squares best fit over the range» → «Mejor ajuste por
  mínimos cuadrados sobre el rango»; «Erm: {0}» y «Erm entered by the
  user» → «Erm escrito por el usuario».
- Filas: «Range of sigma3» → «Rango de σ3»; «Range of sigma_n» → «Rango
  de σn»; «{0} to {1}» → «de {0} a {1}». Las demás filas conservan su
  rótulo de hoy.
- Acción y nombre: «Create Equivalent Mohr-Coulomb Material» → «Crear
  material Mohr-Coulomb equivalente»; «{0} (equivalent MC)» → «{0} (MC
  equivalente)».
- Motivos: «No Mohr-Coulomb fit for this criterion: only Hoek-Brown,
  Generalized Hoek-Brown, Power Curve and Barton-Bandis have one.» →
  «Este criterio no tiene ajuste de Mohr-Coulomb: solo lo tienen
  Hoek-Brown, Hoek-Brown generalizado, Curva potencial y Barton-Bandis.»;
  «No Mohr-Coulomb fit: correct the values marked in the parameters.» →
  «Sin ajuste de Mohr-Coulomb: corrija los valores señalados en los
  parámetros.»; «No Mohr-Coulomb fit: these parameters give no envelope.»
  → «Sin ajuste de Mohr-Coulomb: estos parámetros no dan envolvente.»
- Aviso: «Created '{0}': c = {1}, phi = {2}. The fit holds only for {3};
  tensile strength is 0 (Ctrl+Z undoes it).» → «Creado «{0}»: c = {1},
  φ = {2}. El ajuste solo vale en {3}; la resistencia a tracción queda en
  0 (Ctrl+Z lo deshace).»
- Tooltip del botón y frase de la barra de estado de la acción.

Cómo cumple cada regla de UX de la spec:

- **U1**: los cuatro grupos, el botón del ajuste y «Copy material» caben
  sin desplazar a 1366×768 (16 filas × 20 px, cuatro títulos y sus líneas
  de origen: unos 600 px de 657). Un test lo mide en inglés y en español.
- **U2**: grupos de 5 filas como mucho, cada uno con su título.
- **U8**: símbolos y decimales de `core.numbers`; ninguna clave interna.
- **U11**: tooltip en cada fila con definición, unidad, ecuación y fuente.
- **U12**: el botón está dentro del grupo cuyo resultado usa.
- **U14**: los títulos salen del núcleo y son los mismos en panel,
  informe y API; el español, del mismo diccionario.
- **U16**: el aviso de RF-16. **U5**: crear se deshace, no se pregunta.
- **U3**: la acción va al menú «Materials» que ya existe.
- **U13**: el botón entra en el orden de tabulación del panel; títulos y
  líneas de origen usan los colores del tema, sin colores fijos.
- **U17**: los grupos son fórmulas cerradas y un ajuste lineal de 200
  puntos; las etiquetas del panel se reutilizan en vez de recrearse.

## Modelo de datos

- `.ogrdata` y portapapeles: **sin cambios**. El equivalente es un
  material Mohr-Coulomb normal.
- `ReportView` gana los grupos; vive en memoria, no en el fichero.
- API, cambios que solo añaden: operación `material_equivalent_mc` y
  clave `groups` en `material_compute`.
- `parameter_help.json`: entradas nuevas con su fuente. Lo que no tiene
  fuente publicada (el ajuste por mínimos cuadrados de Power Curve y
  Barton-Bandis) se marca como deducción de OGR Data, como permite la
  spec 025f.

## Validación numérica

No hay fórmula nueva. Se comprueba que los grupos, el informe y el
material equivalente dan los números ya validados.

| Caso | Referencia externa | Esperado | Tolerancia |
|---|---|---|---|
| Grupos de un Hoek-Brown generalizado: σci 30 MPa, GSI 50, mi 10, D 0, Ei 12000 MPa, σ3max 7,5 MPa, Hoek-Diederichs generalizado | ORMAS V2.0, captura `01_ormas_default.png` (releída el 2026-11-29) | mb 1,6768; s 0,0039; a 0,5057; σt −0,0692 MPa; σc 1,8068 MPa; σcm 5,2300 MPa; c 1,4941 MPa; φ 30,52°; Erm 3686,23 MPa | 0,5 %; s, redondeado a los 4 decimales de ORMAS |
| Residual del equivalente: el mismo material con GSI de pico 60 y residual 50, residual distinto del pico | El mismo caso de ORMAS: las constantes residuales son las suyas | c residual 1,4941 MPa; φ residual 30,52° | 0,5 % |
| Equivalente de pico del primer caso | ORMAS V2.0 | cohesión 1494,1 kPa; rozamiento 30,52° | 0,5 %, e igual al panel con `==` |
| Power Curve y Barton-Bandis | Sin referencia externa (se dice en el test): se comprueba que el grupo, `computed` y el equivalente dan el mismo ajuste de `samplers.best_fit_mc` | — | igualdad exacta |

Sobre s: el núcleo da 0,0038659 y ORMAS muestra 0,0039. Con un 0,5 %
relativo estricto no pasaría, por el redondeo de ORMAS y no por el
cálculo. `tests/test_hoek_brown.py` (spec 001) ya lo compara con
tolerancia absoluta; aquí se redondea a 4 decimales.

Ecuaciones, comprobadas en el PDF de Hoek, Carranza-Torres y Corkum
(2002) de `../Referencias/`: ec. 1 (criterio original, exponente 0,5),
ec. 3–5 (mb, s, a), ec. 6 (σc), ec. 7 (σt), ec. 11 (Erm de 2002), ec.
12–13 (φ y c), ec. 17 (σcm). Los tests de validación existentes no se
tocan.

## Estrategia de tests

`tests/test_spec_032.py`, más los cambios señalados.

- **Núcleo / API (sin Qt)**:
  - `mc_fit`: el caso de ORMAS; el residual; Power Curve y Barton-Bandis
    iguales a `best_fit_mc` y con los extremos de su curva como rango;
    Mohr-Coulomb y GSI = 0 sin ajuste, cada uno con su motivo;
  - grupos por criterio y modo: títulos, orden y filas de la tabla de
    arriba; Ei solo con Hoek-Diederichs generalizado; Erm sin calcular
    con su motivo; línea de origen de cada caso;
  - los grupos del caso de ORMAS, con sus valores;
  - el texto de los grupos en kPa y en MPa;
  - el equivalente: c y φ exactos, tracción 0, rigidez igual, Custom y el
    mismo σ3max; residual según la regla; Power Curve y Barton-Bandis con
    residual igual al pico; dos veces, dos nombres; el original no
    cambia; va detrás del original;
  - informe: los cuatro títulos en orden, en inglés y en español, con los
    valores de ORMAS; una vista con grupos;
  - API: `material_equivalent_mc` igual que el núcleo, un paso en
    `project_history` que se deshace, `Conflict` sin ajuste; `groups` en
    `material_compute`; la herramienta MCP existe (`test_mcp_server`).
- **Ventana (offscreen)**:
  - los grupos de cada criterio y los mismos títulos y valores que el
    informe (RF-10);
  - Mohr-Coulomb y dato fuera de rango: el mensaje de hoy, sin grupos;
  - cambiar σci actualiza los grupos en menos de 400 ms;
  - cada fila tiene tooltip, en los dos idiomas;
  - la acción está en «Materials» y el botón en el grupo, con el mismo
    estado; desactivada con su motivo en Mohr-Coulomb y con GSI = 0;
  - crear: material nuevo detrás del original y seleccionado, c y φ
    iguales a los del panel, aviso con nombre, c, φ, rango y tracción;
    Ctrl+Z lo quita y vuelve al original; rehacer lo devuelve;
  - a 1366×768, en inglés y en español: los cuatro grupos y los dos
    botones dentro del área visible, sin barra de desplazamiento, y el
    texto del botón entero.
- **Idioma y tema**: `test_i18n.py` cubre `tr()` y el español de los
  textos nuevos; un test abre la ventana en español y lee los cuatro
  títulos, el botón y el aviso. Las capturas en claro y oscuro son de la
  demostración manual.
- **Regla 7**: la spec no añade ningún ajuste; no aplica.
- **Tests existentes que cambian** (ninguno es de validación; se avisa
  con su salida antes de tocarlos, regla 6):
  - `test_ux_025b.py::test_results_panel_is_in_view_on_the_right`: la
    lista exacta de nueve rótulos pasa a ser la de los cuatro grupos;
  - `test_ux_025b.py::test_other_criteria_show_derived_results_or_why_not`:
    comparaba el panel con los rótulos largos del informe; el panel
    muestra ahora símbolos bajo un título;
  - `test_spec_028.py::test_window_erm_by_hand`: lee la nota única del
    panel; el motivo pasa a la línea de origen del grupo del macizo;
  - `test_i18n.py`: los textos del módulo nuevo entran en las etiquetas
    del registro.
  - Los que leen un valor por su símbolo (`dict(rows())["mb"]`, «Erm»,
    «c», «φ») siguen igual: el panel conserva la lista plana.

## Riesgos

- **U1 justo.** El cálculo deja unos 55 px de margen a 1366×768; en
  español las líneas de origen pueden partirse en dos. Si el test de U1
  falla, se para y se trae la medida antes de recortar nada.
- **Texto del botón.** «Create Equivalent Mohr-Coulomb Material» no cabe
  en una línea en un panel de 220 px. El botón lo parte en dos líneas por
  una palabra; nunca lo corta ni ensancha el panel (spec 029 RF-1).
- **Cohesión negativa.** Un Power Curve con b > 1 da un ajuste con c < 0
  (medido: a = 0,01, b = 1,5, σ3max 7,5 MPa → c = −0,74 MPa). La spec no
  dice qué hacer (ver «Dudas»).
- **Dos specs sobre la misma zona.** La 033 reagrupa el panel izquierdo
  con subtítulos parecidos («Classification», «Criterion constants»). No
  tocan los mismos archivos salvo `main_window.py`; se hace primero esta.
- **Specs terminadas.** El glosario de la 024 recibe los términos nuevos
  como añadido, sin tocar sus RF.

## Dudas para la propietaria

1. **Caso límite que contradice la spec 030.** La spec 032 dice: «Un dato
   fuera de rango (spec 030): los grupos muestran el último resultado
   válido como hoy». Hoy no es así: la spec 030 RF-5 manda «nunca los
   resultados de antes» y el panel dice que falta corregir los valores.
   El plan sigue a la 030. Propuesta de cambio de la spec (fase 7): «…el
   panel dice que falta corregir los valores señalados (spec 030 RF-5),
   sin grupos, y la acción de RF-11 se desactiva (RF-12)».
2. **Cohesión negativa en el ajuste.** Propuesta: desactivar la acción
   con su motivo («el ajuste da una cohesión negativa en este rango»),
   porque un material con c < 0 llevado a OGR Slip2D da un modelo
   erróneo sin avisar. Necesita una línea nueva en los casos límite de
   la spec. Sin tu respuesta, las tareas no lo incluyen.
3. **`groups` en `material_compute`.** Ningún RF lo pide; sale de cómo la
   spec aplica U14 («mismos títulos en panel, informe, API»). Va en una
   tarea aparte para poder quitarlo.
4. **Hoek-Brown clásico en «Parámetros del macizo rocoso»**: solo σcm,
   sin fila de Erm, porque ese criterio no tiene método ni campo de Erm.
   Es mi lectura de RF-7.
5. **Numeración de ecuaciones en el contexto de la spec**: dice «ec. 1–5
   (mb, s, a), 7–8 (σc, σt)». En el artículo son 3–5, 6 y 7. Es una
   corrección de una línea, sin efecto en los RF.
6. **Anomalía vista, fuera de esta spec** (regla 6): con los métodos de
   Erm que no usan Ei (Hoek-Diederichs simplificado y Hoek et al. 2002),
   el campo Ei sigue activo en el formulario y no mueve ningún número
   (regla 7). No se toca aquí.
