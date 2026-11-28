# Tareas 030 — Precisión de lo escrito y validación de GSI, mi, D y σci

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde.

- [x] **T1** Rangos de σci, GSI, mi y D con motivos fijos en `ghb_problems`
  (pico y residual, según el modo) — RF-4, RF-7
  - Hecho cuando: `test_input_ranges_*` en verde (dentro, bordes, fuera; residuales solo sin «igual a pico»; σci en los dos modos) y la API rechaza GSI = 0 con su motivo.
- [ ] **T2** Campo numérico exacto: decimales al máximo de Qt, presentación de la 025e intacta; se retira el apaño de la 028 — RF-1, RF-2, RF-3
  - Hecho cuando: escribir con el teclado e⁻¹⁵ en EN y ES guarda el `double` exacto, lo mostrado no cambia, y el valor llega igual a `_params()`, al `.ogrdata` y al portapapeles; σt (ec. 7) a 1e-12; los tests de la 028 y la 029 siguen en verde.
- [ ] **T3** Ventana: nota bajo σci, GSI, mi, D (y residuales) fuera de rango; sin envolvente ni resultados viejos — RF-4, RF-5
  - Hecho cuando: test offscreen EN/ES con GSI = 0: nota traducida bajo GSI, panel sin resultados, y al corregir vuelve todo.
- [ ] **T4** «Definir por» que no puede cambiar: motivos traducidos en la barra de estado — RF-6
  - Hecho cuando: test offscreen en español con D = 2: el modo no cambia y el mensaje está en español.
- [ ] **T5** Validación final — todos los RF
  - Hecho cuando: tabla RF → test, lista UX marcada, redibujado < 400 ms medido, capturas EN/ES en los dos temas, suite entera en verde; la carpeta pasa a `spec/completed/`.
