# Spec 040 — Ablandamiento del casquete de NorSand («Cap Softening»)

> Estado: borrador (2026-12-06). Abierta al cerrar la spec 013, que dejó
> este punto pendiente; decisión de la propietaria del 2026-12-06. Falta la
> entrevista (`/sdd-spec`) y la aprobación.

## Contexto y objetivo

NorSand tiene la casilla «Cap Softening» («Ablandamiento del casquete»),
como el programa de referencia, pero ningún cálculo la lee (spec 026,
anomalía A9: se muestra como campo sin uso). La spec 013 la dejó sin
modelar porque decía que su formulación no estaba publicada. **No es así**:
Jefferies, Shuttle y Been (2015), *Principal stress rotation as cause of
cyclic mobility*, Geotechnical Research 2(2), Tabla 1 (p. 77), publican la
regla de endurecimiento de NorSand en la superficie de fluencia exterior
con un término adicional multiplicado por un interruptor booleano S (0 o
1). Itasca (2025) lo describe como un término opcional de ablandamiento
del casquete, no admitido en su implementación y desaconsejado en carga
drenada. El PDF está en `../Referencias/Bibliografia/Suelos/`.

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
  activado, EL SISTEMA simulará los ensayos con el término de
  ablandamiento de la regla de endurecimiento de Jefferies, Shuttle y
  Been (2015), Tabla 1, con S = 1.
- **RF-2** (estado): MIENTRAS «Cap Softening» esté desactivado, EL SISTEMA
  dará exactamente los mismos resultados que antes de esta spec.
- **RF-3** (ubicuo): EL SISTEMA dejará de marcar «Cap Softening» como un
  campo que ningún cálculo usa: en el formulario, en el informe (spec 037)
  y en la API.
- **RF-4** (ubicuo): EL SISTEMA citará la fuente del término en la ayuda
  del parámetro y en el docstring de la función que lo aplica.
- **RF-5** (no deseado): SI la simulación con el término activado no
  converge o da un estado no físico, ENTONCES EL SISTEMA lo dirá con un
  mensaje visible en lugar de dibujar una curva.
  [NECESITA ACLARACIÓN: ¿qué cuenta como estado no físico aquí (p' ≤ 0,
  índice de huecos negativo, pi creciente sin límite)?]

## Requisitos no funcionales

- **Validación numérica (regla 1)**: hoy **no hay ninguna referencia
  numérica externa** para el término activado. El tutorial de NorSand del
  programa de referencia no lo usa. [NECESITA ACLARACIÓN: ¿basta con casos
  límite (S = 0 no cambia nada; el término solo actúa cuando la tensión
  crece en el casquete) o hay que conseguir antes una referencia? La
  candidata es la hoja Excel/VBA de código abierto que publican
  Jefferies, Shuttle y Been (2015) con el artículo; habría que descargarla
  y comprobar su licencia.]
- Regla 7: un test demuestra que activar la casilla mueve el resultado de
  un ensayo triaxial no drenado de arena suelta.
- API/MCP: el campo ya existe; nada nuevo en el formato `.ogrdata`.

## UX

Toca el formulario de NorSand solo para que la casilla deje de aparecer
como campo sin uso (U15, respeto y transparencia: lo que se ve dice la verdad). Lista de comprobación
(se marca al validar):

- [ ] La casilla «Cap Softening» se ve como un campo que se usa, con su
  ayuda y su fuente, en inglés y en español.

## Casos límite

- Carga drenada: el término se aplica igual (lo desaconseja Itasca, pero
  la decisión es del usuario). [NECESITA ACLARACIÓN: ¿avisar en carga
  drenada?]
- Ensayo cíclico (spec 013c) con la casilla activada.
- Proyectos guardados con la casilla activada antes de esta spec: al
  abrirlos, sus simulaciones cambian. [NECESITA ACLARACIÓN: ¿avisar?]

## Fuera de alcance

- La rotación de tensiones principales (parámetro Z de la misma tabla) y
  las cargas cíclicas propias de NorSand.
- La diferencia de ≈ 10 % al final del ensayo del tutorial de NorSand
  (plan de la spec 013).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- La referencia numérica acordada en la entrevista, reproducida en un test.

## Dudas abiertas

- Las marcadas arriba.
- [NECESITA ACLARACIÓN: la ley de endurecimiento base de OGR sigue a
  FLAC3D con el acoplamiento de Nova (spec 013); la de la Tabla 1 de 2015
  tiene otra forma en el término principal. ¿El término S se añade a la
  ley actual o se adopta entera la ley de 2015 cuando la casilla está
  activada?]
