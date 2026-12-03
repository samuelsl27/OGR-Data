# Spec 037 — El informe sin parámetros que no se usan ni claves internas

> Estado: hecha (2026-12-03). Aprobada, con la ampliación RF-6 y RF-7 (campos
> sin uso) aprobada el mismo día junto con el plan.

## Contexto y objetivo

Al renderizar el informe HTML para las capturas del README (2026-12-03)
salieron dos cosas que engañan a quien lo lee, y al planificar apareció
una tercera:

1. **Parámetros residuales que ningún cálculo usa.** Con «Set Residual to
   Peak» = «Yes», el informe lista igualmente los parámetros residuales
   del criterio con sus valores por defecto. Ejemplo medido: un macizo
   Hoek-Brown generalizado con GSI 55, mi 29 y D 0 sale en el informe con
   «GSI Residual 50», «mi Residual 10» y «D Residual 0», aunque la
   resistencia residual que se calcula es la de pico. Pasa en los cuatro
   criterios que tienen esa opción (Mohr-Coulomb, Hoek-Brown, Hoek-Brown
   generalizado y Drucker-Prager), en las vistas de gráficas y en la
   sección «Defined Material Models». El informe ya quita los campos que
   no usa el modo «Define by» (spec 028), pero no estos. En la ventana el
   bloque «Residual» plegado ya dice «igual que el pico» (spec 033).
2. **La clave interna del criterio en lugar de su nombre.** Las vistas
   creadas por la API (`report_generate` con `views`) llevan en su
   subtítulo `generalized_hoek_brown` en lugar de «Generalized Hoek Brown»
   / «Hoek Brown generalizado». Las vistas creadas desde la ventana («Add
   View To Report») ya muestran el nombre.
3. **Campos que ningún cálculo lee.** (Encontrado al planificar,
   2026-12-03.) El informe escribe también los 12 campos que el registro
   marca como no usados (spec 026) y que la ventana ya desactiva con el
   aviso «OGR Data todavía no usa este valor en ningún cálculo»:
   Hoek-Brown generalizado «Tensile Cutoff Type»; Power Curve sus cinco
   parámetros residuales y «Dilation Ratio»; Barton-Bandis «Residual
   Dilation» y «Residual Strength»; NorSand «Initial Consolidation
   Condition», «Cap Softening» y «Fluid Bulk Modulus». Ejemplo medido: un
   material Power Curve por defecto sale en el informe con esas seis filas.

Un informe es lo que se entrega a terceros: un dato que no se usó, o un
identificador de programa, no debe aparecer como si fuera un resultado.

## Usuarios / actores

- Quien firma o revisa un informe generado con OGR Data.
- Un agente de IA que genera el informe por la API o el MCP.

## Historias de usuario

- H1: Como revisor de un informe quiero ver solo los parámetros que
  intervienen en el cálculo, para no dar por buenos unos residuales que
  no se usaron.
- H2: Como usuario de la API quiero que el informe que genero diga lo
  mismo que el de la ventana, para no tener que retocarlo a mano.

## Requisitos funcionales (EARS)

- **RF-1** (estado): MIENTRAS «Set Residual to Peak» sea «Yes» en un
  material, EL SISTEMA omitirá sus parámetros residuales de la tabla de
  parámetros de las vistas de gráficas y de la de «Defined Material
  Models», y dejará la fila «Set Residual to Peak: Yes» («Residual igual
  a pico: Sí»). (Decisión de la propietaria, 2026-12-03, frente a una
  fila «igual que el pico» o repetir los valores de pico.)
- **RF-2** (estado): MIENTRAS «Set Residual to Peak» sea «No», EL SISTEMA
  seguirá mostrando todos los parámetros residuales del material con sus
  valores, como hoy.
- **RF-3** (ubicuo): EL SISTEMA aplicará RF-1 y RF-2 a todos los
  criterios que tienen la opción «Set Residual to Peak» (hoy Mohr-Coulomb,
  Hoek-Brown, Hoek-Brown generalizado y Drucker-Prager), junto con la
  regla de la spec 028 para los campos que no usa el modo «Define by».
- **RF-4** (ubicuo): EL SISTEMA mostrará en el subtítulo de cada vista de
  gráficas el nombre del criterio en el idioma del informe, tanto si la
  vista se creó desde la ventana como desde la API o el MCP.
- **RF-5** (no deseado): SI una vista lleva guardada la clave interna del
  criterio en lugar de su nombre, ENTONCES EL SISTEMA mostrará igualmente
  el nombre del criterio en el idioma del informe.
- **RF-6** (ubicuo): EL SISTEMA omitirá de la tabla de parámetros de las
  vistas de gráficas y de la de «Defined Material Models» los campos que
  ningún cálculo usa (los que la ventana desactiva con su aviso, spec
  026), sea cual sea su valor. (Ampliación pedida por la propietaria,
  2026-12-03.)
- **RF-7** (evento): CUANDO un campo deje de estar marcado como no usado
  (porque un cálculo pase a leerlo), EL SISTEMA lo volverá a escribir en el
  informe sin ningún otro cambio.

## Requisitos no funcionales

- Ningún número calculado cambia: solo qué filas se escriben y qué texto
  lleva el subtítulo. Los tests de validación numérica no se tocan.
- Idiomas: el informe en inglés y en español (spec 024); toda fila o
  texto nuevo con su traducción.
- API/MCP: el informe generado por la API es igual al de la ventana en
  estas dos cosas.
- El formato `.ogrdata` y el contrato del portapapeles no cambian.

## UX

Toca un documento de salida, no la ventana. Reglas que aplican:

- U8 Notación técnica correcta (el nombre del criterio, no una clave).
- U14 Una palabra por concepto (el mismo nombre del criterio en la
  ventana y en el informe).

Lista de comprobación (se marca al validar):

- [ ] U8 Ninguna clave interna en el texto del informe.
- [ ] U14 Los nombres del informe son los de la interfaz, en los dos idiomas.

## Casos límite

- Hoek-Brown generalizado definido por «mb, s, a» con «Set Residual to
  Peak» = «Yes»: no aparecen ni los residuales de GSI/mi/D (spec 028) ni
  los de mb/s/a (RF-1).
- Una vista añadida con «Set Residual to Peak» = «No» que se vuelve «Yes»
  después: la vista es una instantánea y conserva lo que se mostraba al
  añadirla (como hoy con el resto de valores); la sección «Defined Material
  Models» sigue el estado actual.
- Criterios sin la opción «Set Residual to Peak» (Barton-Bandis, Power
  Curve, Cam-Clay, NorSand…): RF-1 no les afecta; solo pierden los campos
  sin uso de RF-6. Los residuales de Power Curve salen del informe por
  RF-6, no por RF-1.
- Un campo sin uso con un valor distinto del de por defecto (un `.roc`
  importado, un proyecto editado a mano): tampoco se escribe; el valor
  sigue guardado en el proyecto y viaja en el portapapeles.

## Fuera de alcance

- La ventana: el panel lateral ya pliega el bloque «Residual» con el
  resumen «igual que el pico» y los campos siguen editables para cuando se
  quite la casilla.
- La salida de `material_get` en la API (sigue devolviendo todos los
  parámetros guardados).
- Hacer que algún cálculo use los campos sin uso, o quitarlos del
  registro, del proyecto o del portapapeles.
- El texto de los pies de figura de las vistas creadas por la API
  («sigma1 - sigma3», «shear - normal stress»).
- Cualquier otro cambio de contenido o diseño del informe.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Un informe generado por la ventana y otro por la API para el mismo
  material, en inglés y en español, revisados a ojo: sin residuales que no
  se usan, sin campos sin uso y con el nombre del criterio.

## Dudas abiertas

Ninguna. (RF-1 resuelta el 2026-12-03: se omiten.)
