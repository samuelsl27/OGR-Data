# Spec 031 — Rango de tensiones por aplicación: General, Túnel y Talud a la vista

> Estado: hecha (2026-11-28). Aprobada el mismo día.

## Contexto y objetivo

La spec 009 añadió el selector «Application» (Personalizado | Túnel |
Talud): con Túnel o Talud se piden el peso específico del macizo y la
profundidad del túnel o la altura del talud, y σ3max se calcula con Hoek,
Carranza-Torres y Corkum (2002), ecuaciones 18 y 19. La propietaria lo
probó el 2026-11-28 y no pudo introducir ni la profundidad ni el peso
específico. La causa, comprobada en la ventana:

1. El criterio de un material nuevo es Mohr-Coulomb. Con él, al elegir
   Túnel o Talud el selector vuelve a «Personalizado» **sin decir nada**:
   los campos nunca aparecen. La razón (σ3max por aplicación necesita
   σcm, que solo tiene la familia Hoek-Brown) no se ve en ningún sitio.
   Es una opción que no hace nada (regla 7, U9) e información escondida
   (patrón prohibido).
2. Con Hoek-Brown sí funciona, pero el σ3max calculado queda en gris y
   **sin etiqueta**: un número suelto.
3. El peso específico se pide en MN/m³ (0,026), cuando la unidad del
   proyecto y de la API es kN/m³ (26).

Además falta la opción «General» del programa de referencia (σ3max =
σci/4), el intervalo sobre el que Hoek et al. (2002, ec. 17) definen la
resistencia global σcm, y con la que ese programa arranca.

Objetivo: que las cuatro opciones estén a la vista, que la que no se
puede usar diga por qué, que σ3max calculado se lea como calculado, y que
lo que se escribe sea lo que el geotécnico usa (kN/m³).

Referencias: Hoek, E., Carranza-Torres, C. y Corkum, B. (2002),
*Hoek-Brown failure criterion – 2002 edition*, ec. 17–19; Marinos, P. y
Hoek, E. (2000), §2.2; ORMAS V2.0 (capturas en
`../Referencias/Ejemplos/ORMAS_analisis/capturas/`); capturas del
programa de referencia en `../Referencias/Doc_Guia/`.

## Usuarios / actores

- Geotécnico que estima los parámetros de un macizo rocoso para un túnel
  o un talud y necesita c y φ equivalentes en el rango de tensiones de
  su obra.
- Agente que usa la API o el servidor MCP.

## Historias de usuario

- H1: Como geotécnico quiero elegir Túnel y escribir la profundidad y el
  peso específico para que σ3max y el ajuste de Mohr-Coulomb correspondan
  a mi obra.
- H2: Como geotécnico quiero saber por qué no puedo elegir Túnel con un
  criterio que no es Hoek-Brown, en vez de ver que el selector no me hace
  caso.
- H3: Como geotécnico quiero la opción General (σci/4) para obtener los
  mismos c y φ que publican Hoek et al. (2002) y los programas habituales
  sin calcular σ3max a mano.
- H4: Como geotécnico quiero ver claramente que σ3max está calculado y no
  es editable mientras la aplicación lo fija.

## Requisitos funcionales (EARS)

**Opciones del selector**

- **RF-1** (ubicuo): EL SISTEMA ofrecerá en el selector de aplicación
  cuatro opciones en este orden: «Custom» / «Personalizado», «General»,
  «Tunnel» / «Túnel» y «Slope» / «Talud».
- **RF-2** (estado): MIENTRAS el criterio del material no sea de la
  familia Hoek-Brown (Hoek-Brown o Hoek-Brown generalizado), EL SISTEMA
  mostrará «General», «Túnel» y «Talud» desactivadas en el selector, con
  un tooltip que diga que necesitan un criterio Hoek-Brown y por qué
  (σci o σcm).
- **RF-3** (estado): MIENTRAS el criterio sea de la familia Hoek-Brown,
  EL SISTEMA permitirá elegir cualquiera de las cuatro opciones.

**General**

- **RF-4** (estado): MIENTRAS la aplicación sea «General», EL SISTEMA
  fijará σ3max = σci/4, siendo σci la resistencia a compresión simple de
  la roca intacta del material.
- **RF-5** (evento): CUANDO cambie σci de un material en «General», EL
  SISTEMA recalculará σ3max y redibujará las envolventes y los resultados
  en menos de 400 ms.

**Túnel y Talud**

- **RF-6** (estado): MIENTRAS la aplicación sea «Túnel» o «Talud», EL
  SISTEMA mostrará los campos «Unit weight» / «Peso específico» y
  «Tunnel depth» / «Profundidad del túnel» o «Slope height» / «Altura del
  talud», según la opción.
- **RF-7** (estado): MIENTRAS la aplicación sea «Túnel» o «Talud», EL
  SISTEMA calculará σ3max con Hoek et al. (2002), ec. 18 (túnel) o ec. 19
  (talud), y lo recalculará al cambiar cualquier dato del que dependa.
- **RF-8** (ubicuo): EL SISTEMA mostrará y pedirá el peso específico en
  kN/m³, sea cual sea la unidad de tensión de la pantalla.

**σ3max calculado**

- **RF-9** (estado): MIENTRAS la aplicación sea «General», «Túnel» o
  «Talud», EL SISTEMA mostrará σ3max con su etiqueta, como valor de solo
  lectura, en la unidad de tensión de la pantalla, e indicará que está
  calculado y de dónde sale (σci/4 o la ecuación de Hoek et al. 2002).
- **RF-10** (estado): MIENTRAS la aplicación sea «Personalizado», EL
  SISTEMA permitirá escribir σ3max.
- **RF-11** (evento): CUANDO el usuario pase de «General», «Túnel» o
  «Talud» a «Personalizado», EL SISTEMA conservará como valor de partida
  el último σ3max calculado.

**Cambio de criterio**

- **RF-12** (evento): CUANDO el usuario cambie el criterio de un material
  en «General», «Túnel» o «Talud» a uno que no es de la familia
  Hoek-Brown, EL SISTEMA pondrá la aplicación en «Personalizado»,
  conservará el último σ3max y dirá en la barra de estado qué ha cambiado
  y por qué.
- **RF-13** (evento): CUANDO un material en «Personalizado» vuelva a un
  criterio de la familia Hoek-Brown, EL SISTEMA lo dejará en
  «Personalizado» con su σ3max.

**Valores por defecto**

- **RF-14** (evento): CUANDO el usuario cree un material nuevo con un
  criterio de la familia Hoek-Brown desde una plantilla o desde la base
  de datos de materiales, EL SISTEMA lo creará en «General».
- **RF-15** (ubicuo): EL SISTEMA propondrá por defecto un peso específico
  de 26 kN/m³ y una profundidad o altura de 50 m (los valores por defecto
  de ORMAS V2.0, 0,026 MN/m³ y 50 m).

**Errores**

- **RF-16** (no deseado): SI el peso específico o la profundidad/altura
  escritos no son positivos, ENTONCES EL SISTEMA lo dirá junto al campo,
  con el valor admitido, y conservará el último σ3max válido.

**Un solo lugar para la regla, ficheros, informe y API**

- **RF-17** (ubicuo): EL SISTEMA aplicará las reglas de RF-2, RF-4, RF-7 y
  RF-12 igual en la ventana, en la API y en el servidor MCP.
- **RF-18** (ubicuo): EL SISTEMA guardará y leerá la aplicación «General»
  en el fichero de proyecto, y los ficheros guardados antes de esta spec
  abrirán con la misma aplicación, peso específico, profundidad y σ3max.
- **RF-19** (ubicuo): EL SISTEMA aceptará «general» como modo de
  aplicación en la API y en el servidor MCP, y lo listará en su catálogo.
- **RF-20** (ubicuo): EL SISTEMA mostrará en el informe la aplicación,
  y para Túnel o Talud el peso específico en kN/m³ y la profundidad o
  altura, junto a σ3max.

## Requisitos no funcionales

- **Validación numérica (regla 1)**, contra referencias externas:
  - General: σci = 30 MPa, GSI 50, mi 10, D 0 → σ3max = 7,5 MPa,
    c = 1,4941 MPa, φ = 30,52° (ORMAS V2.0 con σ3max = 7,5 MPa, captura
    `01_ormas_default.png`; mismos valores en el programa de referencia,
    c = 1,494 MPa, φ = 30,52°). Tolerancia 0,5 %.
  - Túnel y Talud: los dos casos ya validados en la spec 009 (γ = 26
    kN/m³, H = 50 m → σ3max 0,6642 MPa, c 0,3669 MPa, φ 49,98° en túnel;
    c 0,4608 MPa, φ 46,50° en talud), ahora escribiendo 26 kN/m³.
- Respuesta < 400 ms al editar (U17).
- Inglés y español (spec 024), con los términos del glosario.
- Formato `.ogrdata`: «general» es un modo nuevo. Antes de implementar
  se actualiza la spec del formato (011) (AGENTS.md, «No hagas»).

## UX

Reglas aplicadas: U7 (error junto al campo, tras escribir), U8 (σ3max,
kN/m³), U9 (los valores por defecto con fuente; cada opción mueve el
número; nada cambia sin verse), U10/U2 (los campos de la aplicación junto
al selector, en «Rango de tensiones»), U11 (tooltips con definición,
unidad y fuente), U13 (cada campo con su *buddy*; una opción desactivada
sigue siendo legible y su motivo se alcanza con el teclado), U14 (mismos
términos en ventana, informe y API), U16 (la barra de estado dice el
cambio automático de RF-12). Patrones prohibidos que evita: preselección
que cambia resultados sin verse, información escondida.

- [x] U1 El resultado principal se ve sin desplazar a 1366×768. (capturas a 1366×768: el panel «Resultados» y las gráficas a la vista)
- [x] U2 Controles agrupados por significado; nada de proyecto/programa entre los del material. (γ, H y σ3max dentro de «Rango de tensiones», junto al selector)
- [x] U3 No añade un menú de una sola entrada. (no aplica: ningún menú nuevo)
- [x] U4 Atajos y nombres de la plataforma; `QDialogButtonBox`; Esc e Intro. (no aplica: ningún diálogo nuevo)
- [x] U5 Lo destructivo se deshace; solo se confirma lo irreversible. (`test_window_criterion_change_to_custom`: Ctrl+Z devuelve Túnel con γ y H)
- [x] U6 Cada vista vacía dice cómo llenarla. (no aplica: ninguna vista nueva)
- [x] U7 Validación en línea, tras actuar, con cómo arreglarlo. (`test_window_unit_weight_depth_notes`: la nota bajo el campo al escribir 0)
- [x] U8 Símbolos, unidades y decimales correctos; ninguna clave interna en pantalla. (σ3max con símbolo, γ en kN/m³, decimales de la spec 025e)
- [x] U9 Valores por defecto con fuente; cada ajuste mueve el número (test). (26 kN/m³ y 50 m de ORMAS; `test_every_mode_moves_the_number`)
- [x] U10 Lo avanzado plegado, lo frecuente expuesto. (γ y H solo con Túnel o Talud)
- [x] U11 Tooltips con definición, unidad y fuente. (`test_window_in_spanish`: ayuda de γ con unidad y fuente; la de H sigue al modo)
- [x] U12 Acción frecuente en sitio fijo y visible. (no aplica)
- [x] U13 Teclado, foco, *buddies*, contraste AA, tema oscuro completo. (cada campo con *buddy*; el motivo de las opciones desactivadas en el tooltip y la descripción accesible del selector; tema oscuro en las capturas)
- [x] U14 Términos iguales en EN/ES, menús, informe y API. («General» igual en ventana, informe, API y MCP)
- [x] U15 Sin *nagging*, red ni telemetría; progreso y cancelar si tarda. (sin avisos repetidos: el de RF-12 solo cuando el usuario cambia el criterio)
- [x] U16 Mensaje final de qué se hizo. (mensaje de RF-12 en la barra de estado)
- [x] U17 Respuesta < 400 ms o indicador de trabajo. (`test_window_computed_sig3max`: < 400 ms al cambiar σci en General)
- [x] Ningún patrón prohibido. (General preseleccionado en una roca nueva cambia c y φ, pero a la vista: la línea «Calculado: σci/4» bajo σ3max)

## Casos límite

- Hoek-Brown generalizado definido por mb, s y a (spec 028): General usa
  su σci; Túnel y Talud su σcm, igual que hoy.
- Material en General al que se le cambia σci a un valor fuera de rango
  (spec 030): se mantiene el último σ3max válido, como el resto de
  resultados.
- Cambiar la unidad de tensión de la pantalla (kPa ↔ MPa): σ3max cambia
  de unidad; el peso específico sigue en kN/m³.
- Deshacer (spec 023): elegir aplicación, cambiar γ o la profundidad y el
  paso automático de RF-12 se deshacen como un paso cada uno.
- Materiales que llegan del portapapeles, de un `.roc`, del clasificador
  USCS o de la calibración: conservan el σ3max que traen, en
  «Personalizado».
- Un fichero con «general» abierto en una versión anterior del programa
  abre en «Personalizado» con el σ3max guardado (comportamiento actual
  ante un modo desconocido).

## Fuera de alcance

- Agrupar los resultados por tipo (Clasificación, Criterio, Ajuste MC,
  Parámetros del macizo): spec 032.
- Compactar el panel lateral, secciones plegables y quitar las flechas:
  spec 033.
- σ3max por aplicación para criterios que no son Hoek-Brown.
- Peso específico en otras unidades (imperiales, MN/m³ como opción).
- Rangos «típicos» del peso específico o de la profundidad: solo se exige
  que sean positivos.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Los tres casos de validación externa en verde (General, Túnel, Talud).
- Demostración manual: material nuevo de roca → General; cambiar a Túnel
  y escribir γ y H; cambiar el criterio a Mohr-Coulomb y ver el aviso; en
  los dos idiomas y los dos temas.

## Dudas abiertas

Resueltas con la propietaria el 2026-11-28:

- Se añade «General» (σci/4).
- Al pasar a un criterio que no es Hoek-Brown: Personalizado, se conserva
  σ3max y se avisa (no se recuerda la aplicación anterior).
- Peso específico siempre en kN/m³.
- Un material nuevo de Hoek-Brown arranca en General. Con el σci por
  defecto (100 MPa), σ3max de un material nuevo pasa de 7,5 a 25 MPa y
  cambian sus c y φ; los ficheros guardados no cambian.
