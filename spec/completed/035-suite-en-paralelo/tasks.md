# Tareas 035 — Suite de tests en paralelo, con limpieza de ventanas y una corrida en serie cada 100 commits

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez. Tests
nuevos en `tests/test_spec_035.py`; las suites falsas que usan se
escriben en una carpeta temporal dentro del test (nada versionado), y
ninguno corre la suite real. Todo archivo nuevo lleva la cabecera SPDX.

Hasta T8 la puerta de cada tarea es la suite con el runner de hoy (en
serie, unos 50 min); desde T8, el runner nuevo.

Nota (2026-12-03): la propietaria pidió hacer todas las tareas seguidas
(«realiza todas las task hasta completar la spec»). T1–T9 solo añaden
archivos en `tests/` que nada más importa, así que no se pasó la suite
vieja de 50 min tras cada una: sus tests se pasaron al terminar cada
tarea, y la suite entera, con el runner nuevo, en paralelo y en serie
tras T9 (validación, abajo).

**Lógica sin procesos**

- [x] **T1** `tests/_suite.py` con el número de procesos: la mitad de los
  procesadores lógicos por la parte libre del procesador, al menos 1,
  como mucho tantos como archivos, o el número pedido — RF-1, RF-2, RF-3
  - Hecho cuando: `test_worker_count` (32 lógicos libres → 16; a la
    mitad → 8; llenos → 1; 3 archivos → 3; 1 lógico → 1; pedido 4 → 4) en
    verde.
- [x] **T2** Medir la parte libre del procesador durante medio segundo
  (Windows con la llamada de tiempos del sistema, Linux con
  `/proc/stat`; sin medida posible, se toma libre y se dice), y el texto
  de cuántos procesos y por qué — RF-2
  - Hecho cuando: `test_cpu_free_share` (un valor entre 0 y 1 en este
    PC; el texto dice procesos, lógicos y parte ocupada) en verde.
- [x] **T3** Decisión del modo a partir de lo pedido y de los commits
  desde la última corrida en serie: sin registro → serie; < 100 →
  paralelo; ≥ 100 → serie; sin git → paralelo con aviso; serie o
  paralelo pedidos ganan, y el paralelo pedido avisa si tocaba la serie
  — RF-4, RF-12, RF-13, RF-14
  - Hecho cuando: `test_mode_decision` (cada caso, con su mensaje) en
    verde.
- [x] **T4** Registro de la corrida en serie en la carpeta de git del
  clon (commit, fecha, tiempos por archivo): leer, escribir, contar
  commits si el registrado es antecesor; ilegible o no antecesor → sin
  registro — RF-11, RF-12
  - Hecho cuando: `test_serial_record` (en un repositorio git temporal:
    sin registro, recién escrito → 0, tras 3 commits → 3, tras reescribir
    la historia → sin registro, archivo roto → sin registro; nada
    aparece en `git status`) en verde.
- [x] **T5** Limpieza tras un test: si hay aplicación Qt, cerrar y
  destruir las ventanas de primer nivel y procesar esos borrados; si el
  proceso no cargó Qt, no cargarlo — RF-5
  - Hecho cuando: `test_cleanup_closes_windows` (una ventana y un diálogo
    abiertos ya no existen tras limpiar; la aplicación sigue viva) y
    `test_cleanup_without_qt` (en un proceso aparte sin Qt, la limpieza
    no lo importa) en verde.

**Procesos e informe**

- [x] **T6** Modo trabajador: corre un archivo con sus ajustes en su
  propia carpeta temporal, limpia tras cada test, y escribe en UTF-8
  «empieza», el resultado con su traza y «terminado» — RF-5, RF-6, RNF
  aislamiento
  - Hecho cuando: `test_worker_protocol` (sobre un archivo falso con un
    test que pasa, uno que falla y uno con «ñ» en su traza: líneas en
    orden, traza completa, «terminado» al final, carpeta de ajustes
    distinta de la del padre y borrada) en verde.
- [x] **T7** Corrida en paralelo: lanzar trabajadores del más largo al
  más corto (tiempos del registro; sin dato, primero), imprimir cada
  archivo al acabar con el formato de hoy, total, trazas, avisos, modo y
  tiempo; aborto tras «terminado» = aviso; sin «terminado» = fallo con el
  último test y la salida de error; códigos 0 y 1 — RF-1, RF-6, RF-7,
  RF-8, RF-9
  - Hecho cuando: `test_parallel_run_on_a_fake_suite` (archivos falsos:
    pasa, falla, sale con código anómalo tras acabar, muere a mitad:
    totales, aviso, fallo con su test, código 1, línea de modo y tiempo;
    sin el que falla ni el que muere, código 0) y
    `test_longest_files_start_first` en verde.
- [x] **T8** Corrida en serie con `_suite` (un proceso, el orden de hoy,
  con la limpieza y el mismo informe) y `tests/_runner.py` como entrada:
  opciones para serie, paralelo y número de procesos; decisión automática
  de T3; registro escrito solo tras una serie entera sin fallos — RF-3,
  RF-4, RF-6, RF-11, RF-12, RF-13, RF-14
  - Hecho cuando: `test_serial_run_on_a_fake_suite` (mismos totales que
    en paralelo; registro escrito si no hay fallos y no escrito si los
    hay, en un repositorio git temporal) y `test_runner_options` en
    verde, y la suite entera pasa con el runner nuevo.
- [x] **T9** Interrupción: Ctrl+C para todos los trabajadores, dice
  «interrumpida», sale con un código distinto de 0 y 1 y no escribe el
  registro — RF-10
  - Hecho cuando: `test_interrupt_stops_workers` (trabajadores falsos que
    esperan: ninguno queda vivo; sin registro) en verde.

**Cierre**

- [x] **T10** Medir la suite entera en serie y en paralelo en el PC de
  desarrollo y actualizar «Comandos» de AGENTS.md: los dos modos y sus
  opciones, la corrida en serie cada 100 commits, los tiempos medidos y
  lo que se sepa del aborto al cerrar — RNF tiempo, RNF AGENTS.md
  - Hecho cuando: las dos corridas en verde, la paralela en menos de
    5 min, y el diff de AGENTS.md enseñado a la propietaria.
- [x] **T11** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde y la suite entera pasa
    en los dos modos (la spec no toca la interfaz: no hay lista UX).

Cobertura: RF-1 (T1, T7), RF-2 (T1, T2), RF-3 (T1, T8), RF-4 (T3, T8),
RF-5 (T5, T6), RF-6 (T6, T7, T8), RF-7 (T7), RF-8 (T7), RF-9 (T7),
RF-10 (T9), RF-11 (T4, T8), RF-12 (T3, T4, T8), RF-13 (T3, T8),
RF-14 (T3, T8). Los 14 RF están en alguna tarea.

## Validación (2026-12-03)

Suite entera con el runner nuevo, en el PC de desarrollo (16 núcleos, 32
lógicos), **443 tests, 0 fallos** en las tres corridas (13 de ellos en
`tests/test_spec_035.py`), todas con código de salida 0:

| Corrida | Modo | Tiempo |
|---|---|---|
| `--parallel` (tocaba la serie: lo dijo) | 14 procesos, CPU 11 % ocupada | 1 min 18 s |
| automática, sin registro → serie | un proceso | 4 min 21 s |
| automática, 0 commits desde la serie → paralelo | 14 procesos, CPU 12 % ocupada | 1 min 07 s |

Antes: unos 50 min en serie (430 tests). La corrida en serie dejó el
registro en `.git/ogr-data-serial-run.json` con el commit `191c3a1`.

| RF | Test | Resultado |
|---|---|---|
| RF-1 | `test_worker_count`, `test_parallel_run_on_a_fake_suite`, `test_longest_files_start_first` | ok |
| RF-2 | `test_worker_count`, `test_cpu_free_share` | ok |
| RF-3 | `test_worker_count`, `test_runner_options` | ok |
| RF-4 | `test_mode_decision`, `test_serial_run_on_a_fake_suite` | ok |
| RF-5 | `test_cleanup_closes_windows`, `test_cleanup_without_qt`, `test_worker_protocol` | ok |
| RF-6 | `test_worker_protocol`, `test_parallel_run_on_a_fake_suite`, `test_serial_run_on_a_fake_suite` | ok |
| RF-7 | `test_parallel_run_on_a_fake_suite`, `test_serial_run_on_a_fake_suite` | ok |
| RF-8 | `test_parallel_run_on_a_fake_suite` (sale con código 3 tras acabar: aviso, suite en verde) | ok |
| RF-9 | `test_parallel_run_on_a_fake_suite` (muere a mitad: fallo con su último test) | ok |
| RF-10 | `test_interrupt_stops_workers`, `test_interrupt_of_the_runner_process` (Ctrl+Break real) | ok |
| RF-11 | `test_serial_record`, `test_serial_run_on_a_fake_suite` | ok |
| RF-12 | `test_mode_decision`, `test_serial_record`, `test_runner_options` | ok |
| RF-13 | `test_mode_decision`, `test_runner_options` | ok |
| RF-14 | `test_mode_decision`, `test_serial_record`, `test_runner_options` | ok |

Requisitos no funcionales:

- Tiempo: en paralelo, 1 min 7–18 s (< 5 min); en serie, 4 min 21 s,
  apuntado en AGENTS.md.
- Aislamiento: cada proceso, su INI en su carpeta temporal, borrada al
  salir (`test_worker_protocol`).
- El registro vive dentro de `.git`; `git status` no lo ve
  (`test_serial_record`, `test_serial_run_on_a_fake_suite`).
- Sin dependencias nuevas (biblioteca estándar; la carga del procesador,
  con la llamada del sistema de Windows o `/proc/stat`), sin red, sin
  pytest. Ningún test de la suite cambió para ir en paralelo.
- AGENTS.md: «Comandos» con los dos modos, la regla de los 100 commits,
  los tiempos y el aborto al cerrar.

Notas:

- La limpieza oculta y borra las ventanas, sin cerrarlas: cerrar la
  ventana principal puede preguntar por cambios sin guardar, y un diálogo
  modal bloquearía la corrida sin pantalla.
- Ctrl+Break en Windows para la corrida como Ctrl+C (sin eso mataba el
  runner y dejaba vivos sus procesos).
- Un archivo que no se puede cargar cuenta como un fallo
  (`archivo::<load>`) en los dos modos; antes paraba la suite entera.
- Además de la serie, las corridas en paralelo guardan sus tiempos por
  archivo en el mismo registro, para empezar por los más largos; el commit
  de la serie no cambia.
- El aborto al cerrar (código 127) no salió en ninguna de las tres
  corridas; sigue abierto, sin diagnosticar.

Cobertura: los 14 RF con test en verde. Nada pendiente.
