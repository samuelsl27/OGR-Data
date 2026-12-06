# Plan 041 — Calibración: mb, s, a, intervalo de predicción y solo lectura

Sin código. Cada apartado dice qué RF cubre.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Qué se ajusta con datos de macizo**: un ajuste nuevo de `CalibrationSettings` con tres valores, «GSI y mi» (el de hoy, por defecto), «mb, s, a» y «mb y s (a = 0,5)». Modelo de Hoek, Carranza-Torres y Corkum (2002), ec. 1: σ1 = σ3 + σci (mb σ3/σci + s)^a, con σci fijo | Un `strength_type` nuevo: el criterio es el mismo (Hoek-Brown generalizado), solo cambia qué parámetros son libres | RF-1 |
| Los límites de mb, s y a son los de `hoek_brown.constants_problems` (spec 028: mb > 0, 0 ≤ s ≤ 1, 0,5 ≤ a ≤ A_MAX), los mismos que el formulario. Si el óptimo libre de Levenberg-Marquardt los viola, se rehace acotado, como ya hace la calibración (spec 014) | Límites propios de la calibración: dos reglas para lo mismo (regla de capas de `AGENTS.md`) | RF-3 |
| Punto de partida de «mb, s, a»: las constantes que da el ajuste por GSI y mi de los mismos puntos (que ya existe y converge bien) | Un punto fijo (mb = 1, s = 0,01, a = 0,5): con pocos puntos LM puede quedarse en un mínimo local | RF-1 |
| El material resultante: Hoek-Brown generalizado con «Define by» = «mb, s, a», pico y residual iguales (como hoy con GSI y mi) y Erm «sin dar» (spec 028). **D no interviene** en las dos opciones nuevas: el campo D del diálogo se desactiva con su motivo (regla 7). La spec dice «σci y D fijos» para las tres; en las nuevas D no cambiaría nada | Dejar D activo: un ajuste que no mueve el número | RF-1, RF-2 |
| **Intervalo de predicción por el método delta** (Seber y Wild 1989, §5.1; Draper y Smith 1998): ŷ0 ± t(1 − α/2; n − p) · s · √(1 + g0ᵀ (JᵀJ)⁻¹ g0), con s² = SSR/(n − p), J el jacobiano de los residuos en el óptimo y g0 el gradiente del modelo en el punto nuevo. Con error relativo (residuos pesados por 1/│y│), la varianza de un ensayo nuevo es s² ŷ0² | Bootstrap: aleatorio (no reproducible en un test exacto) y lento para redibujar | RF-4, RF-5 |
| **Jacobiano numérico** (diferencias centradas) para los tres algoritmos | El jacobiano de `least_squares`: no existe con Simplex ni con Regresión lineal | RF-4 |
| Un parámetro que acaba en un límite (c = 0, s = 0, a = 0,5 por límite) se trata como fijo: su columna sale de J y la nota lo dice. En «mb y s (a = 0,5)» a no es parámetro | Incluirlo: la covarianza del método delta no vale en un límite | RF-4, RF-7 |
| El intervalo se guarda como **descripción estadística**, no como curvas: modelo, parámetros, covarianza, s², grados de libertad y nivel. Las curvas se calculan al dibujar sobre los σ3 (o σn) de la envolvente | Guardar las curvas muestreadas: no sirven si cambia el rango de la gráfica o la unidad | RF-4, RF-5, RF-6 |
| El intervalo se dibuja **solo en la gráfica del espacio de los datos**: σ1–σ3 si se calibró con ensayos triaxiales, τ–σn si con corte directo. En la otra gráfica no hay intervalo (no está definido allí) y su leyenda no lo menciona | Transformarlo al otro espacio: no es el intervalo de un ensayo nuevo de ese tipo | RF-5 |
| Nivel entre 50 y 99,9 % (spec RF-8), 95 % por defecto | — | RF-4, RF-8 |
| **Solo lectura = el criterio y sus parámetros** (lo que salió del ajuste): formulario de parámetros, criterio, «Define by», selectores «Pick», «Set Residual to Peak», «Deducir GSI equivalente», aplicar un ajuste (spec 006) o un registro de la base de datos. Siguen editables nombre, color, símbolo, visibilidad, rango de tensiones (σ3max, aplicación), rigidez, estados, rutas y ensayos | Bloquear todo el material: impediría añadirle un ensayo o simularlo, que no cambia la calibración | RF-9, RF-10 |
| La regla está en el núcleo: `Material.calibration` (None = editable) y una función que dice si un cambio de criterio o parámetros está permitido y por qué. La ventana y la API la preguntan | Comprobarlo en cada sitio: la ventana tiene varios caminos que cambian parámetros y la API otros tres (`material_set`, `material_equivalent_gsi`, aplicar un ajuste) | RF-9, RF-13 |
| «Duplicar» sobre un material calibrado se llama «Duplicate as Editable» («Duplicar como editable») y su copia no lleva calibración ni intervalo; el mismo botón aparece en el aviso de solo lectura del formulario | Una acción aparte junto a «Duplicar»: dos acciones casi iguales en el mismo menú (U3) | RF-11 |
| El portapapeles (spec 005) copia los parámetros, nunca la calibración | Ampliar el contrato: no hace falta y la spec 005 lo prohíbe sin cambiarla | casos límite |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_data/core/calibration.py` — el ajuste «mb, s, a» y «mb y s»; la
  descripción estadística del ajuste (jacobiano numérico, covarianza,
  s², grados de libertad, parámetros en límite); `prediction_band(calibración, x)`
  que devuelve las dos curvas o el motivo de no tenerlas.
- `ogr_data/core/project.py` — `Material.calibration` (dict opcional), su
  ida y vuelta en `.ogrdata`, `copy()` la conserva y `duplicate` como
  editable la quita; la regla de solo lectura.
- `ogr_data/core/material_factory.py` — `from_calibration` guarda la
  calibración (y el nivel, si se pidió).
- `ogr_data/core/report.py` — filas «Calibrated / Calibrado» y nivel del
  intervalo en los datos del material.
- `ogr_data/api/ops/data.py` — `calibrate` con `rock_mass_fit` y
  `prediction_interval` (nivel o nada); devuelve la descripción.
- `ogr_data/api/ops/materials.py` — `material_set` (criterio o parámetros)
  y `material_equivalent_gsi` rechazan un material calibrado con
  `Conflict` y una pista («material_duplicate da una copia editable»);
  `material_duplicate` siempre da una copia editable (sin calibración,
  como «Duplicar como editable»); `material_get` dice si está calibrado y
  su intervalo.
- `ogr_data/api/ops/data.py` — aplicar un ajuste (spec 006) a un
  calibrado se rechaza igual.
- `ogr_data/api/render.py` — las curvas del intervalo en las vistas que
  crea la API (como la ventana, spec 039 RF-5).
- `ogr_data/mcp_server/server.py` — los parámetros nuevos de las tres
  herramientas.
- `ogr_data/gui/calibration_dialog.py` — fila «Fit / Ajustar» (visible con
  datos de macizo y GHB, U10), D desactivado con motivo en las opciones
  nuevas, casilla «Prediction Interval» con su porcentaje; la vista previa
  dice el intervalo o por qué no hay.
- `ogr_data/gui/plots.py` — dos curvas discontinuas del color del material
  con su entrada de leyenda.
- `ogr_data/gui/main_window.py` — aviso de solo lectura en el formulario
  con «Duplicar como editable»; todo lo que escribe parámetros pregunta al
  núcleo; texto de «Duplicar» según el material.
- `ogr_data/i18n/es_*.py` — textos nuevos (abajo).

## Modelo de datos

`.ogrdata` v2, **clave aditiva** en el material (el formato no cambia de
versión, como en las specs 011–013). Antes de implementar se anota en la
spec 011:

```
"calibration": {
  "fit": "ghb_rock_mass_mb_s_a",
  "data_kind": "triaxial",
  "error_type": "Absolute",
  "algorithm": "levenberg_marquardt",
  "fixed": {"sigci_mpa": 50.0},
  "parameters": ["mb", "s", "a"],
  "values": [2.51, 0.0041, 0.509],
  "covariance": [[...], [...], [...]],
  "residual_variance": 0.84,
  "dof": 9,
  "n_points": 12,
  "at_bound": [],
  "states": ["Triaxial 1", "Triaxial 2"],
  "level": 95.0
}
```

- Unidades del espacio del ajuste (MPa), como `CalibrationResult.fitted`.
- `level: null` = calibrado sin intervalo (solo lectura igualmente).
- Ficheros viejos: sin la clave → `calibration = None` → editables (RF-12).
- Un programa viejo que abra un fichero nuevo ignora la clave: ve un
  material normal y editable (aceptable, sin pérdida de datos al no
  guardarlo).
- El historial (spec 023) compara instantáneas de `to_dict()`: la clave
  entra sola en deshacer y rehacer.

## Validación numérica

| Qué | Referencia externa | Tolerancia |
|---|---|---|
| Ajuste «mb, s, a» y «mb y s» | Solución cerrada: 12 puntos sin ruido de la ec. 1 de Hoek et al. (2002) con σci = 50 MPa, mb = 2,5, s = 0,004, a = 0,51 (y a = 0,5); el ajuste los recupera | 1e-6 relativa |
| Covarianza del ajuste no lineal | NIST Statistical Reference Datasets, regresión no lineal: Misra1a (dificultad baja) y un segundo de dificultad media, con parámetros, desviaciones típicas y desviación típica residual certificados (dominio público; se guardan en `tests/data/` con su fuente) | parámetros 1e-6, desviaciones típicas 1e-4 (jacobiano numérico) |
| Intervalo de predicción | (a) Solución cerrada: con Mohr-Coulomb en corte directo, τ = c + σn tan φ es lineal en (c, tan φ), y el método delta en (c, φ) da exactamente el intervalo clásico de la regresión lineal, ŷ0 ± t s √(1 + x0ᵀ(XᵀX)⁻¹x0); (b) un ejemplo publicado y resuelto: Draper y Smith (1998), o, si no está accesible, el del NIST/SEMATECH e-Handbook of Statistical Methods (dominio público) | (a) 1e-9; (b) las cifras publicadas |
| Regla 7 | Cambiar el nivel mueve las curvas; cada opción de «Fit» da otro material | — |

## Estrategia de tests

- **Núcleo (sin Qt)**: los tres casos de validación; parámetros en
  límite; menos puntos que parámetros (RF-7); nivel fuera de rango
  (RF-8); ida y vuelta de `calibration` en `.ogrdata` y fichero viejo
  (RF-12); regla de solo lectura; copia editable (RF-11).
- **API**: `calibrate` con las tres opciones y el intervalo;
  `material_set` y `material_equivalent_gsi` rechazados con su pista;
  nombre y color sí (RF-10); `material_duplicate(editable=True)`.
- **Ventana (offscreen)**: fila «Fit» visible solo con macizo y GHB; D
  desactivado con motivo; aviso de solo lectura y campos desactivados con
  tooltip; las curvas dibujadas solo en la gráfica de los datos con su
  leyenda; «Duplicar como editable» seleccionado y deshacible; aplicar un
  ajuste o un «Pick» bloqueado.
- **Informe**: filas de calibrado y nivel; las curvas en la vista.
- **Idioma y tema**: `test_i18n` (todo por `tr()` con español); las curvas
  y el aviso en los dos temas (contraste del discontinuo).

Textos nuevos (`ogr_data/i18n/es_dialogs.py` y `es_main.py`): «Fit»,
«GSI and mi», «mb, s, a», «mb and s (a = 0.5)», «Prediction Interval»,
«D is not used when mb, s and a are fitted», «prediction interval
{0} %», «Calibrated from failure states: read only.», «Duplicate as
Editable», «Not enough points for a prediction interval: {0} points,
{1} parameters», «A parameter at its limit is held fixed in the
interval: {0}», «Calibrated», el rechazo de edición.

## Riesgos

- El método delta es una **aproximación** en modelos no lineales (Seber y
  Wild 1989): las bandas son exactas solo para Mohr-Coulomb lineal. Se
  dice en la ayuda del intervalo.
- El ejemplo de Draper y Smith puede no estar accesible (libro con
  copyright, solo se citan sus números): alternativa ya decidida, el
  NIST/SEMATECH e-Handbook.
- Con 3 parámetros (mb, s, a) y pocos puntos, la covarianza puede salir
  casi singular: se detecta (número de condición) y el intervalo se omite
  con su motivo, como RF-7.
- Varias vías de la ventana cambian parámetros (formulario, «Pick»,
  ajuste de la spec 006, base de datos, «Set Residual to Peak», GSI
  equivalente): en T1 se inventarían todas y cada una lleva su test, para
  que ninguna se salte la regla.

## Vías que cambian el criterio o los parámetros (inventario de T1)

Cada una pregunta a la regla del núcleo y tiene su test (T7, T9). No las
cambian (y siguen permitidas): crear materiales (añadir, plantilla,
importar `.roc`, base de datos, clasificador USCS, Mohr-Coulomb
equivalente, calibrar), deshacer y rehacer (restauran instantáneas).

| Capa | Vía | Archivo y función |
|---|---|---|
| Ventana | Campos del formulario (incluidos «Set Residual to Peak» y «Define by») | `gui/main_window.py`, `_store_current` |
| Ventana | Desplegable de criterio | `gui/main_window.py`, `_criterion_combo` → `_store_current` |
| Ventana | Botones «Pick» | `gui/main_window.py`, `_pick` → `set_form_values` |
| Ventana | Aplicar un ajuste (spec 006) | `gui/main_window.py`, `apply_fit_parameters` (desde `gui/fit_dialog.py`) |
| Ventana | «Deduce Equivalent GSI» (menú y botón) | `gui/main_window.py`, `deduce_equivalent_gsi` |
| API | Editar criterio o parámetros | `api/ops/materials.py`, `material_set` |
| API | GSI equivalente | `api/ops/materials.py`, `material_equivalent_gsi` |
| API | Aplicar un ajuste | `api/ops/data.py`, `fit_data(apply_to=…)` |

