# Plan 040 — Ablandamiento del casquete de NorSand

Sin código. Cada apartado dice qué RF cubre. Aprobado junto con la spec
por la propietaria (2026-12-07: «redacta el plan, las tareas y realiza
todas las tareas seguidas»).

## Estado de partida (2026-12-07)

- `core/simulation.py`, `NorSandModel`: integración explícita en subpasos
  de 1e-4, consistencia con dF/dpi completo y corrección de deriva de pi
  tras cada subpaso plástico (pi se recalcula para que la tensión quede en
  la superficie). La ley de endurecimiento por unidad de multiplicador
  plástico es h = pi H g(θ) (p/pi)² (exp(−χi ψi/Mi,tc) − pi/p); ε̇qᵖ = λ̇
  porque la parte desviadora de la normal tiene módulo 1.
- `core/models.py`: `cap_softening` con `used=False` (spec 026). Por esa
  marca el formulario la muestra desactivada con la nota «OGR Data does
  not use this value…», el informe no la escribe (spec 037) y
  `test_spec_026::test_every_field_is_used_or_marked_unused` exige que la
  marca y la lectura en el núcleo coincidan.
- API: `fields_schema` y `material_get` no exponen la marca `used`
  (`unused_parameters` solo lista los campos inactivos del Hoek-Brown
  generalizado). La API nunca dijo que el campo no se usara; lo que cambia
  en la API es que `test_simulation_run` lo tiene en cuenta.
- La ayuda del parámetro (`data/parameter_help.json`) ya cita Jefferies,
  Shuttle y Been (2015), Tabla 1, e Itasca (2025), y dice que en carga
  drenada se desaconseja.
- Prototipo (2026-12-07, fuera del repositorio) con la formulación de
  abajo: arena de Fraser River suelta (ψ0 = 0,08, 200 kPa, no drenado), q
  pico 149 → 105 kPa con el término; el tutorial denso (ψ0 = −0,025),
  q final 778 → 879 kPa; con S = 0, idéntico al código actual. La ley de
  la Tabla 1 evaluada sobre los estados de salida tiene un residuo
  mediano de 1e-4 con la S correcta y de 0,3-0,9 con la equivocada.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Sumar el término a la ley actual: d ln pi = T_H dεqᵖ + S (η/ηL) d ln σmx, con σmx = p exp(−χi ψi/Mi,tc), ηL = Mi (1 − χi ψi/Mi,tc), Mi = g(θ) Mi,tc | Adoptar la Tabla 1 literal con χtc en σmx: cambiaría también el primer término al activar la casilla, y la propia tabla usa χi en ηL. Forma de Itasca (ec. 21): no es la fuente científica y, tal como está escrita, endurece | RF-1 |
| d ln σmx = dp/p − B dψi, con B = χi Mtc/Mi,tc² (derivada exacta de ψi/Mi,tc, ya que Mi,tc = Mtc − N χi \|ψi\|), dψi = de + λ d ln pi y de = −(1 + e) tr dε. Como d ln pi aparece a los dos lados, se despeja: dpi = h' λ̇ + k' tr dε, h' = pi (T_H − A K tr n/p)/(1 + A B λ), k' = pi A (K/p + B (1 + e))/(1 + A B λ), A = S η/ηL; dp = K (tr dε − λ̇ tr n) | Evaluar d ln σmx con el estado del subpaso anterior (explícito retrasado): introduce un desfase de un subpaso y depende del tamaño del paso | RF-1 |
| Consistencia: λ̇ = (n:D:dε + ∂F/∂pi k' tr dε)/(n:D:n − ∂F/∂pi h'); el término solo actúa con λ̇ > 0 (si λ̇ ≤ 0, el subpaso es elástico y pi no cambia), como el resto de la ley y como Itasca (proporcional a ε̇qᵖ) | Aplicarlo también en descarga elástica (la tabla lo escribe como tasa de σmx): movería la superficie sin deformación plástica, contra la definición de endurecimiento | RF-1 |
| Con S = 0 el código sigue el camino de siempre, sin ninguna operación nueva en la rama (A = 0 da h' = h, k' = 0, pero se evita incluso el redondeo) | Una sola fórmula para los dos casos: 0·x puede cambiar el último bit (−0, NaN de un ηL ≤ 0 aunque S = 0) y RF-2 pide resultados idénticos | RF-2 |
| Estados no físicos solo con S = 1: ηL ≤ 0 y denominador ≤ 0 con carga (n:D:dε > 0) lanzan el fallo de paso con su motivo; el conductor subdivide y, si agota la subdivisión, el error lleva ese motivo («…: eta_L <= 0 …»). p' ≤ 0 ya es un fallo de paso | Lanzar `SimulationError` desde el modelo: un tanteo del Newton del control mixto podría pasar por un estado así y abortar una simulación que tiene solución. Con S = 0 el denominador ≤ 0 se sigue tomando como descarga elástica (RF-2; ver Riesgos) | RF-5 |
| El motivo se guarda en el modelo (`failure_reason`) y se borra al empezar cada paso del conductor | Pasar el motivo en la excepción a través de `_solve_step`: cambia la firma de una función que usan todos los modelos | RF-5 |
| `cap_softening` pasa a `used=True`: el formulario la habilita con su ayuda normal, el informe la escribe (spec 037 RF-7 ya prevé que vuelva) | Marca nueva «usado solo en simulaciones»: nada en la guía UX la pide | RF-3 |
| Ayuda: la definición dice qué hace OGR con la casilla (término de la Tabla 1 sumado a la ley en las simulaciones, solo en carga plástica) y mantiene el aviso de carga drenada; las fuentes no cambian | Aviso emergente en carga drenada o al abrir proyectos antiguos: descartado por la propietaria (2026-12-07) | RF-4 |
| El registro de cambios va en la spec (no hay aún notas de la próxima versión: `docs/changelog/` tiene un archivo por versión publicada, spec 043); se pasará a las notas de la próxima release | Crear `CHANGELOG_v0.2.0.md`: fijaría el número de la próxima versión sin decisión | RF-2 (cambio de comportamiento de proyectos con la casilla activada) |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_data/core/simulation.py` — `NorSandModel`: lee `cap_softening`,
  término S en `_plastic`, motivos de fallo; `simulate`: borra el motivo
  en cada paso y lo añade al error de subdivisión agotada; docstrings
  (módulo y clase) con la fuente (RF-1, RF-2, RF-4, RF-5).
- `ogr_data/core/models.py` — `cap_softening` con `used=True` (RF-3).
- `ogr_data/data/parameter_help.json` — definición en inglés y español
  (RF-4).
- `ogr_data/api/`, `ogr_data/gui/`, `ogr_data/mcp_server/` — sin cambios
  de código: la ventana y la API ya leen la marca y ya muestran los
  errores de simulación («Not drawn: …», `InvalidArgument`).
- `ogr_data/i18n/` — sin textos nuevos: los mensajes de error del núcleo
  se muestran como los demás de la spec 013 (en inglés dentro de «No
  dibujado: …»), y la ayuda va en el JSON con sus dos idiomas.

## Modelo de datos

Ninguno. `cap_softening` ya se guarda en `.ogrdata` y en el portapapeles
como booleano; un proyecto antiguo con la casilla activada abre igual y
da otras curvas (registro de cambios de la spec).

## Validación numérica

Sin referencia numérica externa (decisión de la propietaria, 2026-12-07;
la spec dice por qué). Se comprueba contra:

1. **S = 0 idéntico** (RF-2): curvas de la arena de Fraser River del
   tutorial y de la arena suelta iguales bit a bit con la casilla
   desactivada y con el campo ausente; los tests de validación de la spec
   013 (`test_simulation_13c.py`) siguen sin tocar y en verde.
2. **La ecuación publicada** (RF-1): de los estados de cada paso del
   conductor (e, pi, p, q; 200 pasos de 1e-3) se calcula, en el test y sin
   el integrador, Δln pi frente a T_H Δεqᵖ + S (η/ηL) Δln σmx con
   coeficientes en el punto medio (Δεqᵖ = Δεq − Δq/(3G)). Tolerancia: el
   residuo relativo |izq − der|/(|izq| + |T_H Δεqᵖ| + |término S|) tiene
   mediana < 1e-3 y percentil 95 < 1e-2 con la S de la simulación, y
   mediana > 0,1 con la otra S (el test discrimina). Se excluye el paso
   en que empieza la fluencia (en parte elástico). Arena suelta
   (ψ0 = 0,08) y densa (ψ0 = −0,025), triaxial no drenado.
3. **Tendencia de Itasca (2025)**: arena suelta no drenada, q pico más
   bajo y alcanzado antes con la casilla, y q a 5 % de deformación menor.
4. **Regla 7**: el mismo ensayo con y sin la casilla da curvas distintas
   (diferencia de q pico > 20 %).

## Estrategia de tests

Todo en `tests/test_spec_040.py`.

- Núcleo (sin Qt): RF-2 (idénticos), RF-1 (ley de la Tabla 1, tendencia,
  regla 7, también corte simple y drenado: el término actúa y converge),
  RF-5 (ηL ≤ 0 con ψ0 muy suelto; denominador ≤ 0 forzado con un estado
  construido; el mensaje de error lleva el motivo; con S = 0 el mismo
  estado sigue sin error), RF-4 (docstring de `NorSandModel` cita Jefferies,
  Shuttle & Been 2015, Table 1).
- API (sin Qt): `test_simulation_run` da otro pico con la casilla;
  `material_get` no la lista entre los parámetros sin uso; un estado no
  físico da `InvalidArgument` con el motivo.
- Ventana (offscreen): la casilla está habilitada y su ayuda no lleva la
  nota de campo sin uso y cita la fuente, en inglés y en español; marcarla
  cambia la curva dibujada; un estado no físico sale como «No dibujado».
- Informe: la fila «Cap Softening» aparece (spec 037 RF-7).
- `test_spec_037::test_rows_without_unused_fields` cuenta 11 campos sin
  uso en lugar de 12 (es un recuento de la spec 037, no un test de
  validación).

## Riesgos

- **Sin referencia externa** (regla 1): la validación es la propia
  ecuación y casos límite; si aparece la hoja de 2015 o un resultado
  publicado con S = 1, se añade el test.
- **Anomalía previa (regla 6), fuera de alcance**: con S = 0, un
  denominador de consistencia ≤ 0 con carga se toma en silencio como
  descarga elástica (`_plastic` devuelve `None`). En los casos medidos
  (arena de Fraser River, ψ0 de −0,1 a 0,2, drenado y no drenado) no
  ocurre nunca. No se cambia porque RF-2 pide los mismos resultados; se
  cuenta en la validación.
- La forma de Itasca (ec. 21) no coincide con la Tabla 1 (no lleva Dᵖ y
  su signo endurece en lugar de ablandar en carga no drenada contractiva);
  no se usa ni se cita como fórmula, solo como descripción cualitativa.
