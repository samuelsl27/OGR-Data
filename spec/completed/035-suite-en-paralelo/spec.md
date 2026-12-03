# Spec 035 — Suite de tests en paralelo, con limpieza de ventanas y una corrida en serie cada 100 commits

> Estado: hecha (2026-12-03). Aprobada, con plan y tareas, el
> 2026-12-03. Validación en `tasks.md`.

## Contexto y objetivo

La suite entera es la puerta de cada tarea (AGENTS.md), y se ha vuelto
lenta: tardaba 2–3 minutos con 274 tests (2026-11-24) y ahora unos 50
con 430, en un solo proceso, en un PC de 32 núcleos. Medido el
2026-11-29 y el 2026-12-03:

- La causa principal no es el número de tests: los tests no destruyen
  las ventanas que crean, y cada test es más lento cuantos más widgets
  siguen vivos. El mismo test (`test_spec_033::test_panel_spin_has_no_arrows`)
  tarda 0,18 s con 20 widgets vivos, 3,2 s con 1 592 y 10,3 s con 4 868;
  en la suite entera, 162 s. `test_spec_033` suma 22 minutos y
  `test_spec_029`, 9.
- Un prototipo fuera del repositorio, con cada archivo de test en su
  propio proceso y 8 a la vez, pasó los 430 tests en 3,5 minutos, sin
  fallos.
- Cerrando las ventanas tras cada test, `test_spec_033` bajó de 191 s a
  71 s y `test_spec_029` de 75 s a 46 s, con todos sus tests en verde.

En paralelo cada archivo empieza limpio, así que un test que solo pasa
gracias al estado que dejó otro archivo, o que falla por él, se ve
distinto en serie y en paralelo. Por eso la propietaria pide además una
corrida en serie cada 100 commits (2026-11-29).

## Usuarios / actores

- La propietaria y los agentes que implementan tareas y pasan la suite
  como puerta.

## Historias de usuario

- H1: Como quien implementa una tarea quiero que la suite entera tarde
  minutos y no casi una hora, para pasarla en cada tarea sin esperar.
- H2: Como propietaria quiero que la suite siga corriendo en serie de vez
  en cuando, sin depender de que alguien se acuerde, para que no se
  escondan fallos que solo salen con los tests uno tras otro.

## Requisitos funcionales (EARS)

Modo de corrida:

- **RF-1** (ubicuo): EL SISTEMA correrá la suite por defecto en
  paralelo, cada archivo de test en su propio proceso, con tantos
  procesos a la vez como la mitad de los procesadores lógicos del equipo
  (al menos uno y como mucho tantos como archivos).
- **RF-2** (estado): MIENTRAS el procesador esté ya ocupado al lanzar la
  suite (otra suite, la aplicación, una compilación), EL SISTEMA reducirá
  el número de procesos de RF-1 en la misma proporción que la parte
  ocupada, medida al empezar, y dirá cuántos usa y por qué.
- **RF-3** (opcional): DONDE quien la lance indique un número de
  procesos, EL SISTEMA usará ese número.
- **RF-4** (opcional): DONDE quien la lance pida la corrida en serie, EL
  SISTEMA correrá todos los tests en un solo proceso, uno tras otro, en
  el mismo orden que hoy.

Limpieza:

- **RF-5** (evento): CUANDO termine un test, pase o falle, EL SISTEMA
  cerrará y destruirá las ventanas que haya dejado abiertas antes de
  empezar el siguiente, en serie y en paralelo.

Informe:

- **RF-6** (ubicuo): EL SISTEMA dará el mismo informe en paralelo que en
  serie: una línea por test con su resultado y su `archivo::test`, el
  total «Passed: N  Failed: M», el detalle de cada fallo, y el código de
  salida 0 sin fallos y 1 con alguno.
- **RF-7** (evento): CUANDO termine la suite, EL SISTEMA dirá con qué
  modo corrió (en serie, o en paralelo y con cuántos procesos) y cuánto
  tardó.
- **RF-8** (no deseado): SI un proceso termina con un código anómalo
  después de informar de que acabó todos sus tests, ENTONCES EL SISTEMA
  contará sus resultados y lo dirá como aviso al final (archivo y
  código), sin que la suite falle por ello.
- **RF-9** (no deseado): SI un proceso termina antes de acabar sus tests,
  ENTONCES EL SISTEMA lo contará como fallo y dirá el archivo, el último
  test que empezó y la salida de error del proceso.
- **RF-10** (no deseado): SI quien la lanza interrumpe la suite, ENTONCES
  EL SISTEMA parará todos sus procesos y no dará la corrida por buena.

Corrida en serie cada 100 commits:

- **RF-11** (evento): CUANDO una corrida en serie de la suite entera
  termine sin fallos, EL SISTEMA recordará, en ese equipo, el commit en
  que se hizo.
- **RF-12** (evento): CUANDO se lance la suite sin elegir el modo y
  hayan pasado 100 commits o más desde la última corrida en serie sin
  fallos recordada en ese equipo, o no haya ninguna, EL SISTEMA la
  correrá en serie y dirá por qué al empezar.
- **RF-13** (opcional): DONDE quien la lance pida la corrida en paralelo
  expresamente, EL SISTEMA correrá en paralelo aunque toque la de serie,
  y dirá que toca.
- **RF-14** (no deseado): SI no se puede contar el número de commits (no
  hay git, o no es un repositorio), ENTONCES EL SISTEMA correrá en
  paralelo y lo dirá.

## Requisitos no funcionales

- **Tiempo**: la suite entera en paralelo, en el PC de desarrollo, en
  menos de 5 minutos (el prototipo tardó 3,5). El tiempo en serie con la
  limpieza se mide al validar y se apunta en AGENTS.md.
- **Aislamiento** (regla 5): cada proceso escribe los ajustes del
  programa en su propio archivo temporal, nunca en los del usuario ni en
  los de otro proceso.
- **Lo recordado** (RF-11) no se versiona ni viaja con el repositorio, ni
  toca los ajustes del programa.
- Sin dependencias nuevas, sin red ni telemetría, sin pytest.
- Los tests no cambian para ir en paralelo; si alguno falla solo en un
  modo, se reporta antes de tocarlo (regla 6).
- **AGENTS.md**: «Comandos» explica los dos modos, la corrida en serie
  cada 100 commits y los tiempos medidos; la puerta de cada tarea sigue
  siendo la suite entera, en cualquiera de los dos modos.

## UX

No toca la interfaz del programa. No aplica la lista de la guía de UX.

## Casos límite

- Un test que reutiliza una ventana creada por otro test anterior del
  mismo archivo: la limpieza de RF-5 la destruye y el test falla. Se
  reporta (regla 6) y se arregla el test para que cree la suya.
- Un test que pasa en serie y falla en paralelo (o al revés): depende del
  estado de otro archivo. Se reporta antes de tocarlo.
- Un archivo que no crea ninguna ventana: la limpieza no hace nada.
- El aborto al cerrar el intérprete (código 127 en Git Bash, 0xC0000409):
  en el prototipo le pasó a un proceso de 46, después de pasar sus
  tests; es el caso de RF-8. Si la limpieza lo hace desaparecer, se
  apunta en AGENTS.md; si no, sigue siendo una anomalía abierta.
- Corrida en serie con fallos: no se recuerda (RF-11), y la siguiente
  vuelve a ir en serie (RF-12).
- Un clon nuevo o un PC nuevo, sin nada recordado: la primera corrida va
  en serie (RF-12).
- Commits deshechos o ramas: se cuentan los commits entre el recordado y
  el actual; si el recordado no está en la historia del actual, se trata
  como si no hubiera ninguno.
- Un equipo con un solo núcleo: un proceso (RF-1).
- El procesador casi lleno al lanzarla: un proceso (RF-2); la suite
  tarda más, pero no pelea con lo que ya corre.
- «Siempre la misma mitad de los núcleos» (observado por la propietaria
  con las suites de la suite OGR): el PC de desarrollo tiene 16 núcleos
  físicos y 32 procesadores lógicos (dos por núcleo). Windows reparte
  primero un proceso por núcleo físico y deja libre su segundo lógico,
  que apenas añade rendimiento; por eso el Administrador de tareas
  enseña la mitad de las gráficas en uso. La mitad de los lógicos (RF-1)
  es un proceso por núcleo físico.

## Fuera de alcance

- Filtrar qué tests se corren (el runner sigue corriendo todo).
- Repartir los tests de un mismo archivo entre procesos.
- Fijar a qué núcleos va cada proceso (afinidad): el sistema operativo
  ya lleva cada proceso al núcleo libre y lo mueve si otro se ocupa;
  fijarlo se lo impediría. Lo que se ajusta es cuántos procesos (RF-2).
- Tiempo límite por test o por archivo (un test que se cuelga cuelga la
  suite, como hoy).
- Diagnosticar el aborto al cerrar el intérprete.
- Integración continua en un servidor.
- Cambiar los tests para que sean más rápidos uno a uno.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en los dos
  modos (una corrida en serie y una en paralelo, con sus tiempos).
- AGENTS.md actualizado con los dos modos, la regla de los 100 commits y
  los tiempos medidos.

## Dudas abiertas

Resueltas con la propietaria el 2026-12-03: corrida en serie automática
cada 100 commits (RF-12), aviso y no fallo si un proceso aborta al
cerrarse tras acabar sus tests (RF-8), la mitad de los núcleos por
defecto (RF-1), y menos si el procesador ya está ocupado al lanzarla
(RF-2, pedido el mismo día).

- Ninguna abierta.
