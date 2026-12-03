# Plan 035 — Suite de tests en paralelo, con limpieza de ventanas y una corrida en serie cada 100 commits

Sin código. Cada apartado dice qué RF cubre. No toca `ogr_data/`: es la
herramienta de la suite, en `tests/`, y AGENTS.md.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| El mismo comando de hoy (`python tests/_runner.py`) decide el modo solo; opciones para forzar serie, forzar paralelo y dar el número de procesos | Un segundo script para el paralelo: dos puertas distintas, y la de los 100 commits tendría que decidir cuál usar quien la lanza | RF-1, RF-3, RF-4, RF-13 |
| La lógica (elegir modo y procesos, leer lo que dice cada proceso, el registro de la corrida en serie, la limpieza) va en un módulo nuevo `tests/_suite.py`; `_runner.py` queda como entrada fina | Todo en `_runner.py`: los tests de esta spec tendrían que importar el programa que los corre; y `_runner.py` no lleva cabecera SPDX y ponérsela es una tarea aparte (regla 4) | todos |
| Un proceso nuevo del mismo intérprete por archivo de test, lanzado con el propio runner en «modo trabajador» | `multiprocessing`: en Windows arranca cada trabajador reimportando el proceso padre, y un aborto de un trabajador rompe el grupo entero; con un proceso por archivo se tiene su código de salida y su salida de error exactos, que es lo que piden RF-8 y RF-9 | RF-1, RF-8, RF-9 |
| Cada trabajador anuncia por su salida, línea a línea: «empieza archivo::test», el resultado de cada test con su traza, y «terminado» al acabar el archivo | Leer solo el código de salida: no distingue un aborto al cerrar tras acabar (aviso, RF-8) de uno a mitad (fallo, RF-9), ni dice en qué test estaba | RF-6, RF-8, RF-9 |
| El informe se imprime archivo a archivo, cuando cada uno acaba, con el mismo formato de línea que hoy; al final, el total, los fallos con su traza, los avisos, el modo y el tiempo | Ir imprimiendo las líneas de todos los procesos según llegan: se entremezclan y no se leen | RF-6, RF-7 |
| Los archivos se reparten del más largo al más corto según lo que tardaron la última vez (guardado junto al registro de RF-11); los que no tienen dato, primero | Orden alfabético: `test_spec_033` (≈ 70 s, el más largo) podría empezar tarde y alargar la corrida un minuto | RF-1, RNF tiempo |
| Limpieza tras cada test, pase o falle, en los dos modos: si hay aplicación Qt, se cierran todas las ventanas de primer nivel, se marcan para borrar y se procesan esos borrados antes del siguiente test; si el archivo no ha cargado Qt, no se carga | Que cada test cierre lo suyo: unos 40 archivos que tocar, y el próximo test lo vuelve a olvidar | RF-5 |
| Procesos = la mitad de los procesadores lógicos, multiplicada por la parte libre del procesador medida durante medio segundo al empezar (en Windows, con la llamada del sistema que da los tiempos de reposo; en Linux, `/proc/stat`), al menos 1 y como mucho tantos como archivos | `psutil`: dependencia nueva. Contadores de rendimiento de Windows con PowerShell (`Get-Counter`): en el PC de desarrollo fallan porque sus nombres están traducidos («El objeto especificado no se encontró») | RF-1, RF-2 |
| El registro de la última corrida en serie sin fallos va dentro de la carpeta de git del clon (la que da `git rev-parse --git-path`), con el commit, la fecha y los tiempos por archivo | Un archivo en `tests/` con una entrada en `.gitignore`: se puede versionar por error y viajar con el repositorio; dentro de la carpeta de git es de ese clon y de ese PC por construcción | RF-11, RNF «lo recordado» |
| Commits desde el registro: `git rev-list --count` entre el registrado y el actual, solo si el registrado es antecesor del actual (`git merge-base --is-ancestor`); si no lo es, como si no hubiera registro | Contar commits por fecha: falla con rebases y ramas | RF-12, casos límite |
| Sin git o fuera de un repositorio: paralelo, y lo dice | Fallar: la suite tiene que poder correr en un paquete sin historia | RF-14 |
| Interrupción (Ctrl+C): el runner mata todos sus procesos, dice «interrumpida», sale con código distinto de 0 y 1 y no escribe el registro | Dejar que cada proceso muera por su cuenta: en Windows algún proceso de Qt puede quedar vivo | RF-10 |
| Cada trabajador aísla sus ajustes en su propia carpeta temporal, como hace hoy el runner, y la borra al salir | Una carpeta compartida: dos procesos escribirían el mismo INI | RNF aislamiento |
| Salida de los trabajadores en UTF-8 forzado y leída con sustitución de caracteres raros | La codificación de la consola de Windows: rompe con «ñ» y con las tildes de las trazas | RF-6 |

## Capas y archivos

No toca `core`, `api`, `gui` ni `mcp_server`.

- `tests/_suite.py` (nuevo, con cabecera SPDX): elegir modo y número de
  procesos, medir la parte libre del procesador, registro de la corrida
  en serie, lanzar y leer trabajadores, limpieza de ventanas, informe.
- `tests/_runner.py`: entrada; lee las opciones y llama a `_suite`;
  conserva el modo en serie de hoy (mismo orden) con la limpieza.
- `tests/test_spec_035.py` (nuevo): los tests de esta spec.
- `AGENTS.md`, sección «Comandos»: los dos modos, las opciones, la regla
  de los 100 commits, los tiempos medidos y lo que se sepa del aborto al
  cerrar.

## Modelo de datos

Ningún cambio en `.ogrdata`, portapapeles ni tablas. El registro de la
corrida en serie es un JSON pequeño en la carpeta de git del clon:
`{"commit": "<sha>", "date": "AAAA-MM-DD", "durations": {"test_x.py": s}}`.
Si falta o no se lee, se trata como si no hubiera ninguno (RF-12).

## Validación numérica

No hay fórmulas. Las medidas de referencia son las del PC de desarrollo
en la spec (50 min en serie hoy, 3,5 min el prototipo en paralelo).

## Estrategia de tests

Sin Qt salvo la limpieza; ninguno corre la suite real.

- Número de procesos (RF-1, RF-2, RF-3): con 32 lógicos y el procesador
  libre, 16; ocupado a la mitad, 8; lleno, 1; con 3 archivos, 3; con 1
  lógico, 1; con un número pedido, ese número.
- Decisión del modo (RF-4, RF-12, RF-13, RF-14): sin registro → serie;
  99 commits → paralelo; 100 → serie; registro no antecesor → serie;
  sin git → paralelo con su aviso; serie o paralelo pedidos ganan, y el
  paralelo pedido avisa si tocaba la serie.
- Registro (RF-11, RF-12): en un repositorio git temporal (local, sin
  red), una corrida en serie verde escribe el registro con el commit
  actual; una con fallos no lo escribe.
- Runner de verdad sobre una carpeta de tests falsa (RF-6 a RF-9), en
  serie y en paralelo: un archivo que pasa, uno con un fallo, uno que
  sale con un código anómalo después de acabar, uno que muere a mitad.
  Mismo total en los dos modos; el anómalo sale como aviso; el que muere,
  como fallo con su último test; códigos de salida 0/1; línea de modo y
  tiempo.
- Interrupción (RF-10): con trabajadores falsos que esperan, la parada
  los mata a todos y no escribe el registro.
- Limpieza (RF-5): una ventana de primer nivel abierta por un test ya no
  existe cuando empieza el siguiente; en un proceso sin Qt la limpieza no
  carga Qt.
- La suite entera en los dos modos, con sus tiempos, va en la
  validación (criterio de finalización).

## Riesgos

- Un test que solo pasa por el estado que dejó otro archivo, o que
  reutiliza una ventana de un test anterior: el prototipo pasó los 430
  en paralelo y la limpieza no rompió nada en `test_api`, `test_spec_029`
  ni `test_spec_033`; si alguno falla con la suite entera, se reporta
  antes de tocarlo (regla 6).
- La primera corrida tras implementar irá en serie (no hay registro):
  con la limpieza se espera bastante menos de 50 min, pero no está
  medido.
- Memoria: 16 procesos de Qt a la vez, unos 200–300 MB cada uno; el PC de
  desarrollo tiene 64 GB.
- Los tests de esta spec lanzan el runner como proceso; si el runner se
  cuelga, se cuelga la suite (sin tiempo límite, fuera de alcance).
