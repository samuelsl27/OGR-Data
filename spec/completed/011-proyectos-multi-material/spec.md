# Spec 011 — Proyectos multi-material

## Qué se construye

El modelo de proyecto real del programa de referencia (hoy OGR-Data guarda un material
por archivo, spec 007): un proyecto `.ogrdata` con **varios materiales**,
árbol de visibilidad (Add Material con plantillas roca/suelo, Duplicate,
borrar, renombrar, color/símbolo), selección que alimenta la barra
lateral y las gráficas, y persistencia de todo el conjunto.

## Motivación

Es la base sobre la que luego montan failure states, stress paths y
test simulations por material (specs 012-013). Sin él, cada spec
posterior tendría que improvisar el contenedor.

## Criterios de aceptación

- Proyecto con N materiales de criterios distintos; round-trip
  `.ogrdata` (formato v2 migrando v1: un material suelto = proyecto de
  un elemento).
- Árbol: añadir (rock/soil template), duplicar, borrar, renombrar.
- Cambiar de material en el árbol actualiza formulario y gráficas.
- Contrato de portapapeles (spec 005) copia el material seleccionado.

## Fuera de alcance

- Colecciones/estados por material (spec 012).
- Undo/redo (especificar aparte si se pide).

## Cambios

- **2026-11-28 (spec 028)**: cada material del proyecto puede guardar las
  claves nuevas del GHB definido por mb, s y a (ver la nota de la spec
  007); el formato v2 no cambia de versión y los ficheros anteriores abren
  igual.
- **2026-11-28 (spec 031)**: `application.mode` de cada material admite
  además `"general"` (σ3max = σci/4), junto a `"custom"`, `"tunnel"` y
  `"slope"`; `unit_weight` sigue en MN/m³ (la interfaz lo muestra en
  kN/m³). El formato v2 no cambia de versión: los ficheros anteriores
  abren igual, con su modo, peso específico, profundidad y σ3max. Una
  versión anterior del programa lee `"general"` como modo desconocido, es
  decir como `"custom"`, con el `sig3max_mpa` guardado (que ya es σci/4),
  así que la envolvente no cambia.
- **2026-12-06 (spec 041)**: cada material puede llevar la clave opcional
  `calibration` (el ajuste del que salió: modelo, parámetros, covarianza,
  varianza residual, grados de libertad, parámetros en límite, estados y
  nivel del intervalo de predicción, en las unidades del ajuste, MPa).
  Con la clave, el criterio y sus parámetros son de solo lectura. El
  formato v2 no cambia de versión: un fichero anterior no la tiene y sus
  materiales siguen editables; una versión anterior del programa ignora la
  clave y ve un material normal.
- **2026-12-06 (spec 042)**: `graph_options` puede llevar la clave
  opcional `path_graphs`: la lista ordenada (hasta seis) de las «Stress
  Path Graphs», cada una con `id`, `x` e `y` (claves de las 27 variables
  de la spec 042) y `options` (las de la spec 016 sin estilos de serie,
  rangos en la unidad interna de la gráfica). El formato no cambia de
  versión: un fichero anterior no la tiene y abre con las cuatro gráficas
  de siempre; una versión anterior del programa ignora la clave. Las
  entradas inválidas se ignoran al leer.
