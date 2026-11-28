# Plan 030 — Precisión de lo escrito y validación de GSI, mi, D y σci

Sin código. Cada apartado dice qué RF cubre. Aprobado el 2026-11-28.

## Situación de partida

- Los 19 campos numéricos de la aplicación son `NumberSpinBox`
  (spec 025e), un `QDoubleSpinBox` con 10 decimales por debajo y una
  presentación de hasta 6 cifras significativas. Qt redondea el valor a
  esos 10 decimales al guardarlo: s = 1,23456·10⁻⁷ queda en 1,235·10⁻⁷.
- La spec 028 tapó el síntoma en un solo sitio: la ventana guarda aparte
  los mb, s y a del material y los usa mientras el campo los muestra
  redondeados. Lo que se escribe a mano no se salva.
- Comprobado el 2026-11-28 en un script: con 323 decimales (el máximo que
  admite Qt, el que cubre todo el recorrido de un `double`) el campo
  guarda `exp(−15)` exacto, y su validación acepta tanto
  «0,000000305902» como «3.05e-7».
- La validación de GSI, mi, D y σci solo existe dentro del cálculo
  (`HbInput`, mensajes en inglés). En la ventana, un fallo no se captura:
  la gráfica se vacía y el panel deja los resultados anteriores.
- La spec 028 ya tiene el camino completo para mb, s y a: motivos fijos en
  el núcleo, nota bajo el campo, panel sin resultados. Basta con
  extenderlo.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| `NumberSpinBox` pasa de 10 al máximo de decimales de Qt (323): el valor guardado es el `double` escrito, sin redondeo | Un valor exacto guardado aparte dentro del campo: duplica el estado del widget y hay que sincronizarlo en cada señal; es lo que la 028 tuvo que hacer en la ventana | RF-1, RF-3 |
| La presentación no cambia (`textFromValue` de la 025e) y el tamaño del campo tampoco (la 029 ya lo mide por el texto mostrado, no por los decimales) | — | RF-2 |
| Se retira el apaño de la 028 en la ventana (comparar con el valor redondeado a 10 decimales): con el campo exacto sobra | Dejarlo: código que nadie entendería sin la historia | RF-1 |
| Los rangos de σci, GSI, mi y D, con motivos fijos (traducibles), se añaden a la misma función del núcleo que da los problemas de mb, s, a (`ghb_problems`, spec 028). Valen para los dos modos (σci siempre; GSI, mi, D en modo «GSI»; los residuales solo si no son iguales al pico) | Traducir los mensajes de `HbInput`: son texto libre, y la ventana tendría que reconocerlos; además la API los repetiría distintos | RF-4, RF-7 |
| La ventana usa la nota bajo el campo y el panel sin resultados que ya hizo la 028, ahora para todos los campos del GHB. Los campos que no tocan al modo activo no se validan | Un diálogo de error: U7 pide el aviso junto al campo, tras editar | RF-4, RF-5 |
| Al cambiar «Definir por», la ventana pregunta primero los problemas al núcleo y, si los hay, dice los motivos traducidos en la barra de estado | Seguir mostrando el texto de la excepción: es el bug | RF-6 |
| La API (`material_set`/`material_add`) ya llama a `ghb_problems` desde la 028; ahora también rechazará GSI, mi, D y σci fuera de rango con su motivo (en inglés, como el resto de la API) | — | RF-4 |

## Capas y archivos

- `ogr_data/core/hoek_brown.py`: motivos y rangos de σci, GSI, mi, D en
  `ghb_problems` (RF-4, RF-7).
- `ogr_data/gui/number_spin.py`: decimales al máximo (RF-1, RF-2).
- `ogr_data/gui/main_window.py`: notas bajo σci, GSI, mi, D y residuales;
  mensaje traducido al no poder cambiar «Definir por»; se quita el apaño
  de los 10 decimales (RF-4, RF-5, RF-6).
- `ogr_data/gui/i18n/es_registry.py`: los motivos nuevos (RF-4, RF-6).
- `ogr_data/api/`: sin cambios de código (RF-4 llega por `ghb_problems`).

## Modelo de datos

Sin cambios en `.ogrdata` ni en el portapapeles: ya guardaban el `double`
completo; lo que cambia es que el campo ya no lo recorta antes.

## Validación numérica

| Qué | Referencia | Tolerancia |
|---|---|---|
| s escrita con más de 10 decimales | s = exp((GSI − 100)/(9 − 3D)) con GSI = 10 y D = 1, Hoek et al. (2002) ec. 4: s = e⁻¹⁵ ≈ 3,059·10⁻⁷ | igualdad exacta del `double` guardado |
| σt de ese material | σt = −s·σci/mb, Hoek et al. (2002) ec. 7, calculada en el test | 1e-12 relativo |
| Rangos | Los de `HbInput` (σci > 0, 1 ≤ GSI ≤ 100, mi > 0, 0 ≤ D ≤ 1) | exactos en los bordes |

## Estrategia de tests

- **Núcleo**: `ghb_problems` con cada campo dentro, en el borde y fuera;
  residuales solo cuando no son iguales al pico; σci en los dos modos.
- **Campo numérico (offscreen)**: escribir con el teclado «3,0590232050182579e-7»
  en español y «0.00000030590232050182579» en inglés: `value()` es el
  `double` exacto, el texto mostrado es el de la 025e, y lo mismo con
  10⁶ kPa y con 0.
- **Ventana (offscreen, EN/ES)**: s escrita a mano llega igual a
  `_params()`, al proyecto guardado y al portapapeles (RF-3); GSI = 0 da la
  nota bajo GSI, ni envolvente ni resultados viejos, y al corregirlo todo
  vuelve (RF-4, RF-5); con D = 2, «Definir por» no cambia y la barra de
  estado lo dice en español (RF-6).
- Los tests de la 028 y de la 029 (tamaño de los campos) siguen en verde
  sin tocarlos.

## UX

- **U7**: el motivo bajo el campo, tras editarlo, en frase normal.
- **U1**: el panel nunca enseña resultados que no son los del formulario.
- **U8**: la notación de pantalla no cambia.

## Riesgos

- **Coste de 323 decimales**: Qt formatea internamente cada valor con esos
  decimales. Se medirá que redibujar sigue por debajo de 400 ms (U17) al
  mover un campo.
- **Validación del texto**: Qt acepta notación científica con su propio
  validador (comprobado). Si en español el separador decimal de la
  mantisa diera problemas, se usaría el `parse_number` de la spec 024 en
  `valueFromText`. El test con teclado lo dirá.
