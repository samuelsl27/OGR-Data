# Spec 040 — Ablandamiento del casquete de NorSand («Cap Softening»)

> Estado: hecha (2026-12-07); validada, ver `tasks.md`. Abierta al cerrar la spec 013, que dejó
> este punto pendiente (decisión de la propietaria del 2026-12-06). Las
> dudas del borrador las resolvió la propietaria el 2026-12-07 (ver
> «Decisiones»).

## Contexto y objetivo

NorSand tiene la casilla «Cap Softening» («Ablandamiento del casquete»),
como el programa de referencia, pero ningún cálculo la lee (spec 026,
anomalía A9: se muestra como campo sin uso). La spec 013 la dejó sin
modelar porque decía que su formulación no estaba publicada. **No es así**:
Jefferies, Shuttle y Been (2015), *Principal stress rotation as cause of
cyclic mobility*, Geotechnical Research 2(2), Tabla 1 (p. 77), publican la
regla de endurecimiento de NorSand en la superficie de fluencia exterior
con un término adicional multiplicado por un interruptor booleano S (0 o
1):

  σ̇mi/σmi = H (Mi/Mi,tc) (σm/σmi)² [σmx/σm − σmi/σm] ε̇qᵖ + S (η/ηL) σ̇mx/σmx,

con σmx = σm exp(−χ ψi/Mi,tc) y ηL = Mi (1 − χi ψi/Mi,tc). Itasca (2025),
ecs. 20-21, lo describe como un término opcional de ablandamiento del
casquete, no admitido oficialmente en su implementación y desaconsejado
en carga drenada. El PDF está en `../Referencias/Bibliografia/Suelos/`.

El primer término de esa regla es **el mismo** que ya usa OGR (spec 013,
tomado de Itasca 2025, ec. 17): Mi/Mi,tc = g(θ). La única diferencia está
dentro de σmx: la Tabla 1 escribe χtc, pero usa χi en ηL, que se deduce de
σmx; Itasca (ec. 19) y OGR usan χi. (El borrador decía que el término
principal tenía otra forma: no es así.)

Con la casilla activada, la simulación de ensayos (spec 013) debe usar
ese término; así la casilla deja de ser un ajuste que no hace nada
(regla 7 de `AGENTS.md`).

## Usuarios / actores

- Geotécnico que calibra NorSand para arenas sueltas en carga no drenada
  (licuefacción estática).

## Historias de usuario

- H1: Como geotécnico quiero activar «Cap Softening» y ver cómo cambia la
  respuesta no drenada simulada, para calibrar el ablandamiento de una
  arena suelta.

## Requisitos funcionales (EARS)

- **RF-1** (opcional): DONDE el material NorSand tenga «Cap Softening»
  activado, EL SISTEMA simulará los ensayos sumando a la regla de
  endurecimiento actual el término S (η/ηL) σ̇mx/σmx de Jefferies, Shuttle
  y Been (2015), Tabla 1, con S = 1 y χi dentro de σmx (como en ηL y en el
  primer término). El término actúa solo durante la carga plástica, como
  el resto de la regla de endurecimiento.
- **RF-2** (estado): MIENTRAS «Cap Softening» esté desactivado, EL SISTEMA
  dará exactamente los mismos resultados que antes de esta spec.
- **RF-3** (ubicuo): EL SISTEMA dejará de marcar «Cap Softening» como un
  campo que ningún cálculo usa: en el formulario, en el informe (spec 037)
  y en la API.
- **RF-4** (ubicuo): EL SISTEMA citará la fuente del término en la ayuda
  del parámetro y en el docstring de la función que lo aplica.
- **RF-5** (no deseado): SI con el término activado la simulación llega a
  un estado no físico, ENTONCES EL SISTEMA lo dirá con un mensaje visible
  («No dibujado: …» en las gráficas, el error de la API) en lugar de
  dibujar una curva. Cuentan como no físicos:
  - ηL ≤ 0 (χi ψi ≥ Mi,tc: un estado tan suelto que el término no está
    definido);
  - p' ≤ 0;
  - un denominador de consistencia ≤ 0 en carga plástica (el ablandamiento
    supera la rigidez elástica: no hay estado plástico consistente);
  - además de la falta de convergencia que ya existe (subdivisión del paso
    agotada).

## Requisitos no funcionales

- **Validación numérica (regla 1)**: **no hay ninguna referencia numérica
  externa** para el término activado (2026-12-07). El tutorial de NorSand
  del programa de referencia no lo usa; el ejemplo de ensayo triaxial no
  drenado de Itasca dice comparar S = 0 y S = 1, pero sus ficheros de
  datos no fijan S y no da cifras; la hoja de Jefferies, Shuttle y Been
  (2015) es un suplemento que no está en `../Referencias/`. Decisión de la
  propietaria: se valida con
  - S = 0: resultados idénticos a los de antes (bit a bit), y los tests de
    validación de la spec 013 sin tocar;
  - la propia ecuación publicada: un test comprueba, con los estados que
    devuelve la simulación (e, pi, p, q) y sin usar el integrador, que
    cada paso plástico cumple Δln pi = T_H Δεqᵖ + S (η/ηL) Δln σmx con
    S = 1, y que no la cumple con S = 0 (y al revés);
  - la tendencia que describe Itasca (2025): una arena suelta en corte no
    drenado se ablanda antes y más con el término activado.
  La spec y el test dicen que no hay referencia externa.
- Regla 7: un test demuestra que activar la casilla mueve el resultado de
  un ensayo triaxial no drenado de arena suelta.
- API/MCP: el campo ya existe; nada nuevo en el formato `.ogrdata`.

## UX

Toca el formulario de NorSand solo para que la casilla deje de aparecer
como campo sin uso (U15, respeto y transparencia: lo que se ve dice la verdad). Lista de comprobación
(se marca al validar):

- [x] La casilla «Cap Softening» se ve como un campo que se usa, con su
  ayuda y su fuente, en inglés y en español.

## Casos límite

- Carga drenada: el término se aplica igual; sin aviso emergente. La ayuda
  del parámetro dice que Itasca lo desaconseja en carga drenada (decisión
  de la propietaria, 2026-12-07).
- Ensayo cíclico (spec 013c) con la casilla activada: se aplica en cada
  tramo de carga plástica.
- Proyectos guardados con la casilla activada antes de esta spec: al
  abrirlos, sus simulaciones cambian. Sin aviso al abrir: lo dice el
  registro de cambios (decisión de la propietaria, 2026-12-07).

## Fuera de alcance

- La rotación de tensiones principales (parámetro Z de la misma tabla) y
  las cargas cíclicas propias de NorSand.
- La diferencia de ≈ 10 % al final del ensayo del tutorial de NorSand
  (plan de la spec 013).
- El casquete interno (Tabla 1, «On internal cap») y la forma de Itasca
  (ec. 21), que no es la fuente científica citada.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- La validación acordada (casos límite, ecuación publicada, tendencia)
  en tests.

## Decisiones (2026-12-07, propietaria)

| Duda del borrador | Decisión |
|---|---|
| ¿Se suma el término a la ley actual o se adopta entera la de 2015? | Se suma a la ley actual, con χi en σmx (el término principal ya es el de la Tabla 1) |
| ¿Basta con casos límite o hace falta antes una referencia? | Casos límite + la ecuación publicada comprobada sobre los estados + la tendencia de Itasca; sin referencia externa, y se dice |
| ¿Qué es un estado no físico (RF-5)? | ηL ≤ 0, p' ≤ 0, denominador de consistencia ≤ 0, y la falta de convergencia de siempre |
| ¿Avisar en carga drenada? ¿Y al abrir proyectos antiguos? | No: la ayuda del parámetro y el registro de cambios |

## Registro de cambios

- 2026-12-06: borrador al cerrar la spec 013.
- 2026-12-07: dudas resueltas por la propietaria; aprobada. Se corrige el
  contexto: el término principal de la Tabla 1 coincide con el de OGR.
- Cambio de comportamiento: un proyecto que ya tuviera «Cap Softening»
  activado (por ejemplo, importado del programa de referencia) da otras
  curvas en sus ensayos NorSand simulados a partir de esta spec.
