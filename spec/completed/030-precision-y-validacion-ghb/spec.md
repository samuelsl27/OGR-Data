# Spec 030 — Precisión de lo escrito y validación de GSI, mi, D y σci

> Estado: **hecha** (2026-11-28; validación en `tasks.md`)

## Contexto y objetivo

Dos anomalías encontradas al validar la spec 028 (anotadas en su
`tasks.md`), comprobadas el 2026-11-28 en la ventana:

- **Precisión.** Un campo numérico guarda como mucho 10 decimales. Al
  escribir s = 1,23456·10⁻⁷ (macizo muy malo, Hoek et al. 2002, ec. 4 con
  GSI bajo y D alto), el programa guarda y usa 1,235·10⁻⁷: pierde cifras
  significativas. Contradice la spec 025e (RF-5: «guardará y usará el
  valor escrito, no el redondeado»). Afecta a todos los campos numéricos;
  donde se nota es en los valores muy pequeños (s del Hoek-Brown
  generalizado y del clásico, sus residuales).
- **Validación de GSI, mi, D y σci.** Con un valor fuera de rango (por
  ejemplo GSI = 0) el cálculo falla sin que la ventana lo diga: la
  gráfica se vacía, el panel de resultados **sigue mostrando los
  resultados anteriores** y el error solo aparece en la consola. Cuando el
  fallo impide cambiar «Definir por» (spec 028), la barra de estado da el
  motivo en inglés aunque la interfaz esté en español.

## Usuarios / actores

- Geotécnico que introduce parámetros de macizos de muy mala calidad.
- Geotécnico que trabaja con la interfaz en español.

## Historias de usuario

- H1: Como geotécnico quiero que un valor muy pequeño que escribo se
  guarde tal cual, para que los resultados no dependan de un redondeo que
  no veo.
- H2: Como geotécnico quiero saber, junto al campo y en mi idioma, por qué
  un valor no vale, en vez de ver resultados viejos.

## Requisitos funcionales (EARS)

- **RF-1** (evento): CUANDO el usuario escriba un número en cualquier campo
  numérico, EL SISTEMA guardará y usará el valor escrito con todas sus
  cifras significativas (al menos 15), cualquiera que sea su magnitud.
- **RF-2** (ubicuo): EL SISTEMA mostrará esos valores con la notación de la
  spec 025e (hasta 6 cifras significativas, notación científica para los
  muy pequeños), sin que lo mostrado cambie el valor guardado.
- **RF-3** (ubicuo): EL SISTEMA guardará en el proyecto, copiará al
  portapapeles y pasará a la API el valor con todas sus cifras (spec 025e
  RF-4), también para los valores de RF-1.
- **RF-4** (no deseado): SI σci, GSI, mi o D (de pico o residuales) del
  Hoek-Brown generalizado quedan fuera de su rango, ENTONCES EL SISTEMA
  dirá el motivo debajo de ese campo, en el idioma de la interfaz, tras
  editarlo, como hace con mb, s y a (spec 028 RF-8).
- **RF-5** (no deseado): SI un valor de RF-4 está fuera de rango, ENTONCES
  EL SISTEMA no mostrará resultados ni envolvente de ese material, y el
  panel de resultados dirá que falta corregir los valores señalados
  (nunca los resultados de antes).
- **RF-6** (no deseado): SI «Definir por» no puede cambiar porque GSI, mi
  o D están fuera de rango, ENTONCES EL SISTEMA lo dirá en el idioma de la
  interfaz.
- **RF-7** (ubicuo): EL SISTEMA usará para RF-4 los rangos que ya aplica el
  cálculo: σci > 0, 1 ≤ GSI ≤ 100, mi > 0, 0 ≤ D ≤ 1.

## Requisitos no funcionales

- Validación numérica (regla 1): RF-1 se comprueba con valores de s de
  Hoek et al. (2002), ec. 4, para GSI 10 y D 1 (s ≈ 3·10⁻⁷), escritos con
  más de 10 decimales: el valor guardado y los resultados (σt, ec. 7)
  coinciden con los calculados aparte a 1e-12.
- Idiomas EN/ES; los motivos nuevos con su español.
- La API ya rechaza estos valores (spec 028); sus mensajes siguen en
  inglés, como el resto de la API.
- Sin cambios en el formato `.ogrdata` ni en el portapapeles.

## UX

- **U7**: el motivo junto al campo, tras editarlo, en frase normal.
- **U8**: la notación de pantalla de la spec 025e no cambia.
- **U1**: el panel de resultados nunca muestra resultados que no
  corresponden a lo que hay en el formulario.

Lista de comprobación (marcada al validar, 2026-11-28):

- [x] U1 El panel nunca enseña resultados que no son los del formulario.
- [x] U2 Sin cambios de agrupación.
- [x] U3 Sin menús nuevos.
- [x] U4 Sin diálogos nuevos.
- [x] U5 Nada destructivo nuevo.
- [x] U6 El panel sin resultados dice qué corregir.
- [x] U7 Motivo bajo el campo, tras editarlo, traducido.
- [x] U8 Notación de pantalla de la 025e intacta; σci con su símbolo.
- [x] U9 Sin valores por defecto nuevos.
- [x] U10 Sin opciones nuevas.
- [x] U11 Ayuda de los campos sin cambios.
- [x] U12 Sin acciones nuevas.
- [x] U13 Notas en los dos temas (capturas).
- [x] U14 Motivos iguales en la ventana (ES/EN) y en la API (EN).
- [x] U15 Sin avisos repetidos ni red.
- [x] U16 Sin flujos nuevos que cerrar.
- [x] U17 Redibujar al cambiar GSI: mediana 162 ms, máximo 188 ms.
- [x] Ningún patrón prohibido.

## Casos límite

- s = 0 escrito a mano: se guarda 0, sin notación rara.
- Valores grandes (σci en kPa de 10⁶): sin pérdida ni cambio de lo mostrado.
- Un valor con más cifras de las que la pantalla muestra, editado después
  solo en otra cifra: se guarda lo que queda escrito.
- Varios campos fuera de rango a la vez: cada uno con su motivo.
- Residuales con «Residual igual a pico» marcado: no se validan (no se usan).

## Fuera de alcance

- Los mensajes de error de los demás criterios (otra spec si hacen falta).
- Traducir los mensajes de la API y del servidor MCP.
- Cambiar los rangos aceptados.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Capturas en los dos idiomas y los dos temas de un campo fuera de rango.

## Dudas abiertas

- Ninguna (alcance decidido por la propietaria el 2026-11-28: traducir y
  explicar junto al campo GSI, mi, D y σci).
