# Plan 031 — Rango de tensiones por aplicación: General, Túnel y Talud a la vista

Sin código. Cada apartado dice qué RF cubre.

## Situación de partida (leída en el código el 2026-11-28)

- `core/application.py`: ec. 18 y 19 de Hoek et al. (2002), con γ en
  MN/m³ y H en m (γ·H en MPa).
- `core/material_results.py`: `HB_FAMILY` y `application_sig3max`, que
  devuelve `None` en «custom» o fuera de la familia Hoek-Brown.
- `core/project.py`: `Application(mode, unit_weight [MN/m³], depth)`,
  `APPLICATION_MODES = ("custom", "tunnel", "slope")`. `from_dict` lee un
  modo desconocido como «custom».
- `api/ops/materials.py`: tiene su propia regla de cambio de criterio
  (vuelve a «custom» y añade una nota) y un `_apply_application` privado.
  La API ya recibe y devuelve γ en kN/m³.
- `gui/main_window.py` `_update_application`: con un criterio que no es
  Hoek-Brown vuelve a «custom» sin avisar. En Túnel o Talud oculta la
  etiqueta de σ3max y deja el campo desactivado. γ se edita en MN/m³ (de
  0,0001 a 1).
- `core/report.py` `range_rows`: γ en MN/m³ y sin etiqueta para
  «general».

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Las reglas de la aplicación viven en el núcleo.** `core/application.py` define: los modos y su orden (`custom`, `general`, `tunnel`, `slope`); qué criterios admite cada modo (la familia Hoek-Brown se define una sola vez allí y `material_results.HB_FAMILY` la reutiliza); el motivo de que un modo no esté disponible; la regla del cambio de criterio (modo resultante + «ha cambiado»); y los problemas de γ y H (no positivos). La ventana, la API y el informe preguntan al núcleo. | Arreglar solo la ventana: la API ya tiene su propia copia de la regla y acabarían diciendo cosas distintas (AGENTS.md, capas) | RF-2, RF-3, RF-12, RF-16, RF-17 |
| **General = σci/4 en el núcleo** (`application.sig3max_general`), y `material_results.application_sig3max` lo atiende junto a túnel y talud. σci sale de `hb_terms`, que ya da el σci de Hoek-Brown y de Hoek-Brown generalizado, también con mb, s, a (spec 028). | Calcularlo en la ventana: la API, el informe y el MCP no lo verían | RF-4, RF-5, RF-17 |
| **Si las entradas no son válidas, no hay σ3max por aplicación**: `application_sig3max` devuelve `None` cuando el material tiene problemas de rango (`hoek_brown.ghb_problems`, spec 030) o γ/H no son positivos, y quien llama conserva el último σ3max. | Calcular de todos modos: con σci < 0, General daría un σ3max negativo que el campo recortaría en silencio | RF-16, caso límite de spec 030 |
| **`_apply_application` de la API pasa al núcleo** (`material_results.apply_application(material)`) y lo usan la API (`material_set`, `material_add`, `database_use`) y el informe. La ventana sigue usando la versión de formulario que ya tiene, sobre la misma función del núcleo. | Dejar la función privada en la API: `material_add` y `database_use` no la llaman, y un material nuevo en General saldría con 7,5 MPa por la API | RF-14, RF-17 |
| **Modo inicial en el núcleo**: `Material.from_template` y `material_factory.from_record` crean en «general» cuando el criterio es de la familia Hoek-Brown. «Add Material» (Mohr-Coulomb), USCS, calibración, `.roc` y portapapeles siguen en «custom» con el σ3max que traen. | Ponerlo en `_add_material` de la ventana: la API crearía materiales distintos | RF-14, casos límite |
| **γ se guarda en MN/m³, como hoy; la ventana y el informe lo muestran en kN/m³** (×1000, en un solo sitio de la interfaz y en `range_rows`). El campo va de 0 a 1000 kN/m³, con 26 por defecto (0,026 MN/m³ de ORMAS). | Cambiar la unidad interna a kN/m³: cambiaría la clave del `.ogrdata` y todas las ecuaciones de `application.py` (que usan γ·H en MPa) sin mover ningún resultado | RF-8, RF-15, RF-18, RF-20 |
| **Opciones desactivadas en el desplegable** con el estado *enabled* del elemento en su modelo y un tooltip por elemento con el motivo. El desplegable entero lleva el mismo motivo en su tooltip y en su descripción accesible mientras haya opciones desactivadas, para que llegue también con teclado. | Ocultar las opciones: se ve menos y no explica nada (H2). Una nota fija bajo el selector: ruido en todos los materiales Mohr-Coulomb | RF-1, RF-2, RF-3 |
| **σ3max calculado = el mismo campo en solo lectura** (`setReadOnly`, sin flechas), con la etiqueta «σ3max (envelope range)» siempre visible y una línea gris debajo que dice de dónde sale: «Calculado: σci/4 (Hoek et al. 2002, rango de σcm)», «Calculado: Hoek et al. (2002), ec. 18 (túneles)» o «… ec. 19 (taludes)». En Personalizado la línea se oculta y el campo se edita. | Desactivarlo (hoy): en gris y sin etiqueta se lee como roto. Sustituirlo por una etiqueta: cambia el alto de la fila y el orden de tabulación al cambiar de modo | RF-9, RF-10, RF-11 |
| **Pasar a Personalizado conserva el número**: el campo ya contiene el último calculado, así que basta con dejar de recalcular. | Volver al σ3max manual anterior: obligaría a guardar un segundo valor que el formato no tiene | RF-11 |
| **El cambio automático de RF-12 va en el mismo paso de deshacer que el cambio de criterio**: deshacer el criterio devuelve Túnel con su γ y su H. El aviso sale en la barra de estado solo cuando el cambio lo hace el usuario, no al cargar un material o un proyecto. | Un paso aparte: deshacer el criterio dejaría un estado intermedio (Túnel con Mohr-Coulomb) que el núcleo prohíbe | RF-12, RF-13, caso límite de deshacer |
| **γ o H no positivos**: nota en rojo bajo el campo (el mismo mecanismo de notas por campo de la spec 030), con «Debe ser mayor que 0 kN/m³» / «… 0 m». σ3max conserva el último valor válido. | Dejar el mínimo del campo en 0,0001 (hoy): Qt rechaza el 0 sin decir nada (U7) | RF-16 |
| **Formato**: «general» se añade a los modos. Los ficheros antiguos no cambian, porque los modos que ya existían se leen igual. Antes del código se anota el modo nuevo en la spec 011 (plan y apartado de cambios posteriores), como pide AGENTS.md. | Una versión de formato nueva: no hace falta, el campo y su tipo son los mismos | RF-18 |
| **API y MCP**: `application_mode` admite «general», `catalog('application_modes')` lo lista con su nota y la guía del MCP lo explica. Con «general», `sig3max_kpa` es un conflicto, igual que hoy con túnel o talud. | Un parámetro nuevo: el modo basta | RF-17, RF-19 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_data/core/application.py`: modos, familia admitida, motivo,
  `sig3max_general`, regla del cambio de criterio y problemas de γ/H, con
  la referencia de cada fórmula en el docstring (RF-1–RF-4, RF-7, RF-12,
  RF-16).
- `ogr_data/core/material_results.py`: `HB_FAMILY` desde
  `application`; `application_sig3max` con «general» y con la guarda de
  entradas no válidas; `apply_application(material)` (RF-4, RF-7, RF-16,
  RF-17).
- `ogr_data/core/project.py`: `APPLICATION_MODES` desde `application`;
  `from_template` en «general» para Hoek-Brown (RF-14, RF-18).
- `ogr_data/core/material_factory.py`: `from_record` en «general» (RF-14).
- `ogr_data/core/report.py`: etiqueta «General», γ en kN/m³ (RF-20).
- `ogr_data/api/ops/materials.py` y `database.py`: la regla y
  `apply_application` del núcleo; `material_add` y `database_use`
  calculan σ3max (RF-14, RF-17).
- `ogr_data/api/ops/catalog.py`: modo «general» y su nota (RF-19).
- `ogr_data/mcp_server/server.py` y `guide.py`: `Literal` con «general» y
  el texto de la guía (RF-19).
- `ogr_data/gui/main_window.py`: el desplegable con cuatro opciones y
  sus estados, σ3max en solo lectura con su línea de origen, γ en kN/m³,
  notas de γ/H, aviso de RF-12 (RF-1–RF-3, RF-6, RF-8–RF-13, RF-16).
- `ogr_data/gui/i18n/es_main.py` y `es_report.py`: textos nuevos (abajo).
- `spec/completed/011-proyectos-multi-material/`: nota del modo «general»
  (RF-18, AGENTS.md).

Textos nuevos (inglés → español; términos del glosario de la spec 024):

- «General» → «General» (en `es_main` y `es_report`).
- Motivo: «General, Tunnel and Slope need a Hoek-Brown criterion: they use
  sigci or the rock mass strength sigcm, which this criterion does not
  have.» → «General, Túnel y Talud necesitan un criterio de Hoek-Brown:
  usan σci o la resistencia global del macizo σcm, que este criterio no
  tiene.»
- Origen: «Calculated: sigci/4 (Hoek et al. 2002, range of sigcm)»,
  «Calculated: Hoek et al. (2002), eq. 18 (tunnels)», «Calculated: Hoek
  et al. (2002), eq. 19 (slopes)» → «Calculado: …».
- Aviso: «Application set to Custom: {criterion} has no sigcm; sig3max
  stays at {value} (Ctrl+Z undoes it).» → «Aplicación cambiada a Personalizada:
  {criterio} no tiene σcm; σ3max se queda en {valor} (Ctrl+Z lo
  deshace).»
- Notas: «Must be greater than 0 kN/m3.», «Must be greater than 0 m.» →
  «Debe ser mayor que 0 kN/m³.», «Debe ser mayor que 0 m.»
- Tooltips de γ y H con definición, unidad y fuente (Hoek et al. 2002,
  §6; Marinos y Hoek 2000, §2.2).

## Modelo de datos

`.ogrdata`, en cada material:

```
"application": {"mode": "general", "unit_weight": 0.026, "depth": 50.0}
```

- `mode` admite además «general». `unit_weight` sigue en MN/m³.
- Ficheros antiguos («custom», «tunnel», «slope»): se leen igual (RF-18).
- Un fichero nuevo con «general» abierto en una versión anterior se lee
  como «custom» con su `sig3max_mpa` guardado. Es lo que esa versión ya
  hace con un modo desconocido, y el σ3max guardado ya es σci/4, así que
  la envolvente no cambia.
- Sin cambios en el portapapeles ni en las tablas de `ogr_data/data/`.

## Validación numérica

| Caso | Referencia externa | Esperado | Tolerancia |
|---|---|---|---|
| General: σci 30 MPa, GSI 50, mi 10, D 0 | ORMAS V2.0, captura `01_ormas_default.png` (σ3max 7,5 MPa); el programa de referencia da lo mismo en General (captura del 2026-11-28) | σ3max 7,5 MPa; c 1,4941 MPa; φ 30,52° | 0,5 % |
| Túnel: mismo material, γ 26 kN/m³, H 50 m | ORMAS V2.0, `02_ormas_tunnel.png` (spec 009) | σ3max 0,6642 MPa; c 0,3669 MPa; φ 49,98° | 0,5 % |
| Talud: igual | ORMAS V2.0, `03_ormas_slope.png` (spec 009) | σ3max 1,0610 MPa; c 0,4608 MPa; φ 46,50° | 0,5 % |

Los tres casos se comprueban en el núcleo, en la API y en la ventana,
escribiendo γ = 26 kN/m³. Los tests de núcleo de la spec 009 en
`tests/test_application.py` (validación) no se tocan.

## Estrategia de tests

`tests/test_spec_031.py`, más los cambios señalados:

- **Núcleo / API (sin Qt)**:
  - los tres casos de la tabla;
  - disponibilidad y motivo por criterio;
  - regla del cambio de criterio (Hoek-Brown → Mohr-Coulomb da
    «custom» + cambio; Mohr-Coulomb → Hoek-Brown deja «custom»);
  - γ/H ≤ 0 dan problema y sin σ3max;
  - σci fuera de rango en General da `None`;
  - una plantilla de roca y un registro de la base de datos salen en
    «general» con σ3max = σci/4; las plantillas «material» y «soil» en
    «custom»;
  - ida y vuelta de «general» en `.ogrdata`;
  - un fichero antiguo con «tunnel» abre igual;
  - API: `material_add`, `database_use`, `material_set` con
    «general», el conflicto `sig3max_kpa` + «general», y el catálogo;
  - informe: «General» y «26 kN/m3».
- **Ventana (offscreen)**:
  - cuatro opciones; con Mohr-Coulomb, tres desactivadas con tooltip;
  - con Hoek-Brown, todas activas;
  - General recalcula al cambiar σci;
  - en Túnel, γ y H visibles y γ en kN/m³;
  - σ3max en solo lectura, con etiqueta visible y línea de origen
    correcta;
  - al volver a Personalizado se edita y conserva el valor;
  - Hoek-Brown en Túnel → Mohr-Coulomb da Personalizado y mensaje en la
    barra de estado, y Ctrl+Z devuelve Túnel con γ y H;
  - γ = 0 muestra nota y σ3max no cambia;
  - redibujo < 400 ms al cambiar σci en General.
- **Regla 7**: cada modo mueve σ3max y c/φ respecto a Personalizado (test).
- **Idioma y tema**: `test_i18n.py` cubre que los textos nuevos pasen por
  `tr()` y estén en español. Un test abre la ventana en español y
  comprueba los rótulos «General», «Túnel», «Talud», «Peso específico» y
  la línea de origen. Las capturas en claro y oscuro son para la
  demostración manual.
- **Tests existentes que cambian** (no son de validación):
  - `test_application.py::test_application_window_offscreen` escribe γ
    en MN/m³ (`0.030`) y comprueba que la etiqueta se oculta. Pasa a
    escribir 30 kN/m³ y a comprobar la etiqueta visible y el campo en solo
    lectura. Los números esperados salen del mismo núcleo.

## Riesgos

- **El nuevo valor por defecto mueve números de tests.** Las plantillas
  de roca pasan de σ3max 7,5 MPa a σci/4 = 25 MPa. Los tests que crean
  una roca y comparan c, φ, σ3max o un informe con los valores de antes
  (candidatos: `test_materials`, `test_report`, `test_states`,
  `test_history`, `test_api`) pueden fallar. Si falla alguno, se informa
  con su salida **antes** de cambiarlo (regla 6). Solo se ajusta si lo que
  comprueba es el valor por defecto y no una referencia externa.
- **Tooltip de un elemento desactivado** en la lista del desplegable con
  el estilo `windows11`: puede no mostrarse. La descripción accesible y el
  tooltip del propio desplegable cubren el motivo en ese caso. Se
  comprueba en la demostración.
- **Deshacer**: cambiar el criterio dispara la reconstrucción del
  formulario y luego la aplicación. Hay que comprobar que entran en un
  solo paso del historial (spec 023) y que el aviso no salta al deshacer
  ni al rehacer.
- **Spec 011 terminada**: la nota del modo nuevo se añade como cambio
  posterior, sin reescribir sus RF.
