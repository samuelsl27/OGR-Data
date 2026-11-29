# Spec 032 — Resultados agrupados por tipo y material Mohr-Coulomb equivalente

> Estado: hecha (2026-11-29). Aprobada el 2026-11-28.

## Contexto y objetivo

La propietaria compara OGR Data con ORMAS V2.0 y con el programa de
referencia (capturas del 2026-11-28). En los dos, a partir de σci, GSI, mi
y D se leen de un vistazo, en bloques con título, la clasificación de
Hoek-Brown, las constantes del criterio (mb, s, a), el ajuste de
Mohr-Coulomb (c, φ) y los parámetros del macizo (σt, σc, σcm, Erm).

OGR Data ya calcula todos esos valores para Hoek-Brown generalizado
(c y φ con Hoek, Carranza-Torres y Corkum 2002, ec. 12–13, validados
contra ORMAS en las specs 001 y 009), pero el panel «Results» los da en
una lista plana de nueve filas sin títulos: mb, s, a, σt, σc, σcm, c, φ,
Erm. La propietaria no encontró c y φ: concluyó que «no podemos obtener
los parámetros de Mohr-Coulomb». Es un problema de organización, no de
cálculo (U2: agrupar por lo que significa).

Además, un c y φ equivalentes sirven sobre todo para llevarlos a un
programa que trabaja con Mohr-Coulomb (OGR Slip2D, OGR FEM2D). Hoy hay que
copiarlos a mano a un material nuevo.

Objetivo: los resultados en bloques con título, en el mismo orden en el
panel y en el informe, y una acción que crea el material Mohr-Coulomb
equivalente.

Referencias: Hoek, E., Carranza-Torres, C. y Corkum, B. (2002), ec. 3–5
(mb, s, a), 6–7 (σc, σt), 12–13 (c, φ), 17 (σcm); Hoek, E. y
Diederichs, M. S. (2006) (Erm). Capturas: ORMAS en
`../Referencias/Ejemplos/ORMAS_analisis/capturas/`, programa de
referencia en `../Referencias/Doc_Guia/`.

## Usuarios / actores

- Geotécnico que estima un macizo rocoso y necesita c y φ para un cálculo
  de estabilidad.
- Lector del informe HTML (spec 015).

## Historias de usuario

- H1: Como geotécnico quiero ver c y φ en un bloque «Ajuste de
  Mohr-Coulomb» con el rango de tensiones en que valen, para encontrarlos
  sin buscar y saber cuándo puedo usarlos.
- H2: Como geotécnico quiero ver juntos los datos de entrada, las
  constantes del criterio, el ajuste y los parámetros del macizo, para
  leer el material entero de un vistazo como en ORMAS.
- H3: Como geotécnico quiero crear con un clic un material Mohr-Coulomb
  con el c y φ equivalentes, para copiarlo a OGR Slip2D o compararlo con
  el original en la gráfica.

## Requisitos funcionales (EARS)

**Grupos del panel de resultados**

- **RF-1** (ubicuo): EL SISTEMA mostrará los resultados de un material en
  grupos con título, en este orden y omitiendo los que no apliquen:
  «Hoek-Brown Classification» / «Clasificación de Hoek-Brown»,
  «Hoek-Brown Criterion» / «Criterio de Hoek-Brown», «Mohr-Coulomb Fit» /
  «Ajuste de Mohr-Coulomb» y «Rock Mass Parameters» / «Parámetros del
  macizo rocoso».
- **RF-2** (estado): MIENTRAS el material sea Hoek-Brown generalizado
  definido por GSI, EL SISTEMA mostrará en «Clasificación de Hoek-Brown»
  σci, GSI, mi y D, y Ei cuando el método de Erm lo use.
- **RF-3** (estado): MIENTRAS el material sea Hoek-Brown generalizado
  definido por mb, s y a (spec 028) o Hoek-Brown, EL SISTEMA omitirá
  «Clasificación de Hoek-Brown» y mostrará σci dentro de «Criterio de
  Hoek-Brown».
- **RF-4** (estado): MIENTRAS el criterio sea de la familia Hoek-Brown, EL
  SISTEMA mostrará en «Criterio de Hoek-Brown» mb, s y a, e indicará cuáles
  son calculados y cuáles escritos por el usuario.
- **RF-5** (ubicuo): EL SISTEMA mostrará en «Ajuste de Mohr-Coulomb» la
  cohesión c, el ángulo de rozamiento φ y el rango de tensiones del ajuste
  (de σt a σ3max, y la aplicación de la spec 031 que fija σ3max).
- **RF-6** (estado): MIENTRAS el criterio sea Power Curve o Barton-Bandis,
  EL SISTEMA mostrará solo «Ajuste de Mohr-Coulomb», indicando que es el
  mejor ajuste por mínimos cuadrados sobre el rango.
- **RF-7** (estado): MIENTRAS el criterio sea de la familia Hoek-Brown, EL
  SISTEMA mostrará en «Parámetros del macizo rocoso» σt, σc y σcm (los tres
  en Hoek-Brown generalizado; σcm en Hoek-Brown) y Erm con su método, o
  «sin calcular» con su motivo (spec 028).
- **RF-8** (no deseado): SI el criterio no tiene resultados derivados,
  ENTONCES EL SISTEMA mantendrá el mensaje actual que lo explica (spec
  025b RF-9).
- **RF-9** (evento): CUANDO cambie un dato del material, EL SISTEMA
  actualizará los grupos en menos de 400 ms.

**Informe**

- **RF-10** (ubicuo): EL SISTEMA presentará en el informe HTML los mismos
  grupos, con los mismos títulos, el mismo orden y los mismos valores que
  el panel.

**Material Mohr-Coulomb equivalente**

- **RF-11** (ubicuo): EL SISTEMA ofrecerá la acción «Create Equivalent
  Mohr-Coulomb Material» / «Crear material Mohr-Coulomb equivalente» en el
  menú «Materials» / «Materiales» y como botón dentro del grupo «Ajuste de
  Mohr-Coulomb».
- **RF-12** (estado): MIENTRAS el material no tenga «Ajuste de
  Mohr-Coulomb» (criterio sin ajuste, o resultados no calculables por un
  dato fuera de rango), EL SISTEMA desactivará la acción y dirá por qué en
  su tooltip.
- **RF-13** (evento): CUANDO el usuario use la acción, EL SISTEMA añadirá
  al proyecto un material nuevo de criterio Mohr-Coulomb llamado
  «<nombre> (MC equivalente)» / «<name> (equivalent MC)», con la cohesión
  y el ángulo de rozamiento de pico iguales a c y φ del ajuste, la misma
  rigidez que el original, la resistencia a tracción de pico y residual
  en 0 y la aplicación «Personalizado» con el mismo σ3max, y lo
  seleccionará.
- **RF-14** (estado): MIENTRAS el material original tenga el residual
  igual al pico, EL SISTEMA creará el equivalente con «Set Residual to
  Peak»; en otro caso le pondrá como residuales c y φ del ajuste de los
  parámetros residuales sobre el mismo rango (Hoek et al. 2002, ec. 12–13).
- **RF-15** (ubicuo): EL SISTEMA dejará sin cambios el material original y
  registrará la creación como un único paso que se deshace (spec 023).
- **RF-16** (evento): CUANDO se cree el material equivalente, EL SISTEMA
  dirá en la barra de estado qué material creó, con qué c y φ, que el
  ajuste solo vale en el rango indicado y que la resistencia a tracción
  queda en 0 (U16).
- **RF-17** (ubicuo): EL SISTEMA ofrecerá la misma operación en la API y
  en el servidor MCP, con el mismo resultado que la ventana.
- **RF-18** (ubicuo): EL SISTEMA dará el mismo valor de c y φ en el panel,
  el informe, el portapapeles (contrato de la spec 005) y el material
  equivalente.

## Requisitos no funcionales

- **Validación numérica (regla 1)**: no hay cálculo nuevo. Los valores de
  los grupos se contrastan con ORMAS V2.0 (σci 30 MPa, GSI 50, mi 10, D 0,
  σ3max 7,5 MPa: mb 1,6768, s 0,0039, a 0,5057, σt −0,0692 MPa,
  σc 1,8068 MPa, σcm 5,2300 MPa, c 1,4941 MPa, φ 30,52°, Erm 3686,23 MPa
  con Hoek-Diederichs generalizado y Ei 12000 MPa), tolerancia 0,5 %. El
  material equivalente reproduce c y φ exactamente (son los mismos
  números).
- Respuesta < 400 ms (U17).
- Inglés y español (spec 024), títulos de grupo en el glosario.
- Sin cambios en el formato `.ogrdata` ni en el contrato del portapapeles:
  el material equivalente es un material Mohr-Coulomb normal.

## UX

Reglas aplicadas: U1 (todos los grupos de Hoek-Brown generalizado se ven
sin desplazar a 1366×768), U2 (grupos con título, ≤ 7 ± 2 filas cada
uno), U8 (símbolos, unidades y decimales de la spec 025e), U11 (cada fila
con su tooltip: definición, unidad, ecuación y fuente), U12 (la acción de
crear el equivalente en el grupo, a la vista), U14 (mismos títulos en
panel, informe, API y en EN/ES), U16 (mensaje al crear), U5 (crear se
deshace, no se pregunta), U3 (la acción va al menú «Materiales» ya
existente).

- [x] U1 El resultado principal se ve sin desplazar a 1366×768. (`test_groups_fit_without_scrolling`: los cuatro grupos y los dos botones, 564 px en inglés y 577 px en español de los 657 del panel; capturas)
- [x] U2 Controles agrupados por significado; nada de proyecto/programa entre los del material. (cuatro grupos con título, 5 filas como mucho: `test_groups_by_criterion`)
- [x] U3 No añade un menú de una sola entrada. (la acción va al menú «Materiales», junto a «Deducir GSI equivalente»)
- [x] U4 Atajos y nombres de la plataforma; `QDialogButtonBox`; Esc e Intro. (no aplica: ningún diálogo ni atajo nuevo)
- [x] U5 Lo destructivo se deshace; solo se confirma lo irreversible. (crear no pregunta y es un paso de deshacer: `test_window_equivalent_is_one_undo_step`)
- [x] U6 Cada vista vacía dice cómo llenarla. (un criterio sin resultados o con un dato fuera de rango conserva su mensaje: `test_window_messages_stay`)
- [x] U7 Validación en línea, tras actuar, con cómo arreglarlo. (la acción desactivada dice qué corregir: «corrija los valores señalados en los parámetros»)
- [x] U8 Símbolos, unidades y decimales correctos; ninguna clave interna en pantalla. (`test_group_text_by_unit`: símbolos y formato de la spec 025e, los mismos en panel e informe)
- [x] U9 Valores por defecto con fuente; cada ajuste mueve el número (test). (no añade ajustes; la tracción 0 del equivalente se dice en la barra de estado)
- [x] U10 Lo avanzado plegado, lo frecuente expuesto. (no aplica: nada plegado; los grupos que no aplican se omiten)
- [x] U11 Tooltips con definición, unidad y fuente. (`test_every_row_has_a_tooltip`: cada fila, con su ecuación, en los dos idiomas)
- [x] U12 Acción frecuente en sitio fijo y visible. (el botón dentro del grupo «Ajuste de Mohr-Coulomb», de dos líneas y entero)
- [x] U13 Teclado, foco, *buddies*, contraste AA, tema oscuro completo. (el botón se alcanza con Tab y tiene nombre accesible: `test_window_action_and_button`; títulos y notas con los colores del tema; capturas en oscuro)
- [x] U14 Términos iguales en EN/ES, menús, informe y API. (los títulos salen del núcleo: `test_window_matches_report`, `test_api_compute_groups`; glosario de la spec 024)
- [x] U15 Sin *nagging*, red ni telemetría; progreso y cancelar si tarda. (un solo aviso, al crear)
- [x] U16 Mensaje final de qué se hizo. (`test_window_creates_equivalent`: nombre, c, φ, rango y tracción 0 en la barra de estado)
- [x] U17 Respuesta < 400 ms o indicador de trabajo. (`test_window_groups_update_fast`)
- [x] Ningún patrón prohibido. (el equivalente no esconde nada: su rango de validez y su tracción 0 se dicen al crearlo y en la API)

## Casos límite

- Erm sin calcular (definido por mb, s, a sin Erm escrito): la fila dice
  «sin calcular» y por qué; el resto de grupos sigue.
- Un dato fuera de rango (spec 030): el panel dice que falta corregir los
  valores señalados (spec 030 RF-5), sin grupos, y la acción de RF-11 se
  desactiva (RF-12).
- σ3max muy pequeño frente a σci (túnel somero, spec 031): el ajuste puede
  dar φ alto (≈ 57°); se muestra tal cual con su rango.
- Crear el equivalente dos veces: el segundo nombre no repite el del
  primero (la regla de nombres de la spec 011).
- Material equivalente de un Power Curve o Barton-Bandis: c y φ del mejor
  ajuste; si el original no tiene residual, el equivalente se crea con
  residual igual al pico.
- Cambiar el material original después de crear el equivalente: el
  equivalente no se actualiza (es un material independiente).

## Fuera de alcance

- Mostrar el resumen de resultados como texto dentro de la gráfica (como
  el programa de referencia).
- Cambiar el contrato del portapapeles o la acción «Copy data».
- Un ajuste de Mohr-Coulomb para criterios distintos de Hoek-Brown, Power
  Curve y Barton-Bandis.
- Mantener el material equivalente enlazado al original.
- Compactar el panel lateral: spec 033.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- El caso ORMAS de RNF en verde en el panel y en el informe.
- Demostración manual: material de roca → leer los cuatro grupos → crear
  el equivalente MC → ver las dos envolventes → deshacer; en los dos
  idiomas y los dos temas, a 1366×768.

## Dudas abiertas

Resuelta con la propietaria el 2026-11-28: se crea el material
Mohr-Coulomb equivalente (RF-11 a RF-17).

- Resistencia a tracción del equivalente (la propietaria lo deja a
  criterio del agente, 2026-11-28): **0**, el valor por defecto de
  Mohr-Coulomb. El ajuste de Hoek et al. (2002) define solo c y φ en el
  rango σt < σ3 < σ3max; poner |σt| de Hoek-Brown mezclaría dos criterios
  y añadiría un corte a tracción que el ajuste no contiene. La barra de
  estado lo dice (RF-16) y el usuario puede escribir otro valor.

## Cambios tras la aprobación

- **Caso límite del dato fuera de rango** (2026-11-29, aprobado por la
  propietaria con el plan): decía «los grupos muestran el último
  resultado válido como hoy». No es lo que hace el programa ni lo que
  manda la spec 030 RF-5 («nunca los resultados de antes»): el panel dice
  que falta corregir los valores señalados y no muestra grupos.
- **Numeración de ecuaciones del contexto** (2026-11-29, ídem): decía
  «ec. 1–5 (mb, s, a), 7–8 (σc, σt)». En Hoek, Carranza-Torres y Corkum
  (2002) son las ec. 3–5 y las ec. 6 y 7. Sin efecto en los RF.
