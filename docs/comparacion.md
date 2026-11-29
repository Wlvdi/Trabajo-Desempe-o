# Comparación de escenarios y análisis costo-beneficio

**Script:** `codigo/comparacion.py` (no simula: usa los resultados del paso 5.2).
**Resultados:** `resultados/comparacion.csv`, `comparacion_flujos.csv` y `comparacion_sensibilidad.csv`.
**Gráficos:** `resultados/graficos/11` y `14` a `16`.

> **Base de comparación:** la base simulada con **los mismos buques** que cada mejora (números aleatorios comunes, `docs/mejoras.md` sección 6.1): ~700 veh/día, W = 10,9 días. No es la base de `resultados_base.md` (621 veh/día, W = 8,8 días), que recibió otros buques.

---

## 1. Escenarios comparados

| Escenario | Qué cambia | Costo mensual | Inversión inicial |
|---|---|---|---|
| **Base** | — | — | — |
| **M1** | 10 cuadrillas de despacho (antes 8) | $10,4 M | $20 M |
| **M2** | Despacho de 06:00 a 22:00 (antes 08:00–20:00) | $14,8 M | — |
| **M3** | 3 técnicos de taller (antes 2) | $7,1 M | $25 M |
| **M4** | Agendamiento de camiones (tiempo de carga −20 %, supuesto) | $8,7 M | $95 M |
| **C** | M1 + M3 permanentes + M2 solo en temporada alta o después de un paro | $19,7 M ($17,5 M + ~$2,2 M de M2 en eventos) | $45 M |
| **C2** | M2 + M3 permanentes (alternativa) | $21,9 M | $25 M |

Costos detallados en `docs/mejoras.md`, secciones 2 y 3. **C2** se agregó en este paso porque M2 dio la menor espera de las mejoras individuales y había que compararla combinada con el tercer técnico.

---

## 2. Tabla comparativa de indicadores

*Simulación de 1 año + 30 días de warm-up, mismos buques en todos los escenarios. Réplicas: base, M1 y M2: 10; M3, M4, C y C2: 5. Todos los cambios respecto de la base son estadísticamente válidos (`resultados/mejoras_validez.csv`).*

### 2.1 Sistema completo

| Escenario | **W** (días en el terminal) | **Wq** (días de espera) | **L** (autos dentro) | **Lq** (autos esperando) | **Throughput** (veh/día) |
|---|---|---|---|---|---|
| Base | **10,9 ± 2,5** | 7,8 | 7.769 | 5.657 | 699 |
| M1 | 6,3 ± 0,6 | 3,3 | 4.505 | 2.387 | 702 |
| M2 | **5,8 ± 0,4** | **2,8** | **4.094** | **1.977** | 702 |
| M3 | 11,2 ± 4,6 | 8,2 | 7.969 | 5.841 | 704 |
| M4 | 6,4 ± 1,1 | 3,4 | 4.552 | 2.418 | 707 |
| **C** | 6,5 ± 1,1 | 3,5 | 4.608 | 2.472 | 707 |
| **C2** | 5,9 ± 0,8 | 2,8 | 4.160 | 2.024 | 707 |

*El throughput es igual en todos los escenarios porque llegan los mismos autos: las mejoras no cambian cuántos autos salen al año, sino **cuánto esperan** y **cuánto volumen adicional se podría aceptar** (sección 3).*

### 2.2 Estaciones críticas

| Escenario | ρ despacho | Wq despacho (h) | ρ taller | Wq taller (h) | Autos bloqueados en el SAG al año |
|---|---|---|---|---|---|
| Base | **0,82** | **85,8** | **0,76** | **103** | **22.091** |
| M1 | 0,66 | 33,9 | 0,76 | 105 | 130 |
| M2 | 0,62 | 23,9 | 0,76 | 107 | 4.522 |
| M3 | 0,83 | 86,4 | 0,51 | 19,9 | 22.407 |
| M4 | 0,66 | 33,6 | 0,76 | 112 | 163 |
| **C** | 0,66 | 35,8 | **0,51** | **20,6** | 170 |
| **C2** | 0,62 | 25,9 | 0,51 | 20,3 | 5.484 |

![Comparación de mejoras](../resultados/graficos/11_mejoras_comparacion.png)

**Lectura:**
- Las mejoras del **despacho** (M1, M2, M4) reducen el tiempo en el terminal ~40 %, de 10,9 a ~6 días. Las del **taller** (M3) eliminan la espera de los autos dañados, de ~4 días a menos de 1. Cada una actúa solo sobre su estación.
- Solo **C y C2** resuelven **los dos** cuellos de botella.
- **M2 y C2** dan la menor espera, porque además de agregar horas acortan el cierre nocturno, pero dejan **~4.500–5.500 bloqueos del SAG al año**. M1 y C dejan ~150: con 10 cuadrillas atienden más autos por hora en los peaks y el patio no se llena.

---

## 3. Nuevo λ máximo

| Escenario | Capacidad del despacho | Capacidad del taller | **λ máx. estable** | **λ máx. con nivel de servicio** (Wq despacho ≤ 72 h) |
|---|---|---|---|---|
| Base | 851 | 927 | **851** (despacho) | **764** (simulado) |
| M1 | 1.063 | 927 | 927 (**taller**) | ~832 (estimado) |
| M2 | 1.134 | 927 | 927 (**taller**) | ~832 (estimado) |
| M3 | 851 | 1.390 | 851 (despacho) | ~764 (estimado) |
| M4 | 1.076 | 927 | 927 (**taller**) | ~832 (estimado) |
| **C** | 1.063 | 1.390 | **1.063** (despacho) | **~1.011** (simulado) |
| **C2** | 1.134 | 1.390 | **1.134** (despacho) | ~1.019 (estimado) |

*Capacidades teóricas en veh/día. "Estimado" = 0,898 × la capacidad de la estación limitante (la proporción observada en la base, 764 / 851). Para C se usó el límite simulado en sus pruebas de carga (`docs/mejoras.md`, sección 6.3).*

![λ máximo](../resultados/graficos/16_lambda_max.png)

**Hallazgo clave:** si se mejora **solo el despacho** (M1, M2 o M4), **el taller pasa a ser el límite del sistema** (927 veh/día): la capacidad sube apenas un 9 %. Para aprovechar la mejora del despacho **hay que combinarla con el tercer técnico** (C o C2), lo que lleva la capacidad a 1.063–1.134 veh/día (+25–33 %).

---

## 4. Análisis costo-beneficio

### 4.1 Método

- **Beneficio para el terminal: capturar el crecimiento.** El mercado crece ~3 % anual (ANAC/Forecast, 2026). Se supone que **el volumen que supera el límite de servicio se pierde**: si los autos esperan más de 3 días por un camión, los importadores llevan carga a otro puerto. Cada mejora sube ese límite, y el volumen adicional que puede atender genera un **margen de contribución de $54.372 por vehículo** ($64.046 de ingreso − $9.674 de costos variables; `parametros.md`, sección 10).
- **Costos:** costo mensual de la mejora × 12, más la inversión inicial en el año 0.
- **Horizonte de 10 años y tasa de descuento del 10 % anual** → VAN y año de recuperación de la inversión (primer año con VAN acumulado ≥ 0).
- **Beneficio para los clientes** (no es ingreso del terminal, pero es su principal argumento comercial): capital inmovilizado de los autos que esperan (Lq del sistema × US$ 20.000 por auto × 10 % anual).

### 4.2 Resultados (caso central)

| Escenario | Costo mensual | Inversión | Volumen para pagarse | **VAN 10 años** | **Recuperación de la inversión** | Ahorro mensual para los clientes |
|---|---|---|---|---|---|---|
| M1 | $10,4 M | $20 M | 6,3 veh/día | $2.441 M | año 6 | $518 M |
| M2 | $14,8 M | — | 9,0 veh/día | $2.136 M | año 6 | $583 M |
| M3 | $7,1 M | $25 M | 4,3 veh/día | **−$549 M** | no se recupera | −$29 M (sin cambio) |
| M4 | $8,7 M | $95 M | 5,3 veh/día | $2.491 M | año 6 | $513 M |
| **C** | $19,7 M | $45 M | 11,9 veh/día | **$3.091 M** | año 7 | $504 M |
| **C2** | $21,9 M | $25 M | 13,2 veh/día | $2.949 M | año 7 | $575 M |

![VAN acumulado](../resultados/graficos/15_van_acumulado.png)

![Costo vs. tiempo en el terminal](../resultados/graficos/14_costo_vs_tiempo.png)

**Lectura:**
- **Los primeros 4 años todas las mejoras pierden dinero:** la base todavía no rompe su nivel de servicio (764 veh/día) y no hay volumen extra que capturar; solo se pagan los costos.
- **M1, M2 y M4 se recuperan antes (año 6)**, pero a partir del año ~8 quedan topadas por el taller (~832 veh/día) y dejan de capturar crecimiento.
- **C tiene el mayor VAN a 10 años ($3.091 M)**, porque es la que más eleva el límite: a partir del año 9 supera a todas.
- **M3 por sí sola no se paga** (no aumenta la capacidad del sistema), pero es **imprescindible** dentro de C y C2.
- **Para los clientes, cualquier mejora del despacho ahorra ~$500–580 M/mes** en capital inmovilizado, **25 a 50 veces su costo**.

### 4.3 Sensibilidad: el supuesto que más pesa

El resultado depende sobre todo de **cuándo empieza la base a perder volumen**. En la base de este paso (~700 veh/día) la espera por camión ya es de **86 h, sobre el límite de 72 h**, así que es plausible que el terminal **ya esté en su límite hoy**, y no recién en 4 años.

| Caso | C | C2 | M1 | M2 | M4 | M3 |
|---|---|---|---|---|---|---|
| **1. Central:** la base pierde volumen desde 764 veh/día (año 4) | **$3.091 M / año 7** | $2.949 M / año 7 | $2.441 M / año 6 | $2.136 M / año 6 | $2.491 M / año 6 | −$549 M |
| **2.** Central, pero solo se pierde el 50 % del exceso | $797 M / año 9 | $655 M / año 9 | $827 M / año 7 | $522 M / año 8 | **$877 M / año 7** | −$549 M |
| **3.** La base ya está en su límite (hoy) | **$11.139 M / año 1** | $11.049 M / año 1 | $5.549 M / año 1 | $5.244 M / año 1 | $5.599 M / año 1 | −$549 M |
| **4.** Ya en el límite y se pierde el 50 % | **$4.821 M / año 2** | $4.704 M / año 2 | $2.381 M / año 1 | $2.076 M / año 1 | $2.431 M / año 2 | −$549 M |

*VAN a 10 años / año de recuperación de la inversión. En los casos 3 y 4, los límites de servicio de todos los escenarios se reducen en la misma proporción (679 / 764).*

**Conclusión de la sensibilidad:**
- **C tiene el mayor VAN en 3 de los 4 casos**, y en el caso restante (2) queda muy cerca de M1 y M4 (~$800 M frente a ~$850 M).
- **Si el terminal ya está en su límite (lo que sugieren las 86 h de espera), C se paga en el primer año** y su VAN duplica al de las mejoras que solo atacan el despacho.
- **Ninguna mejora pierde dinero en ningún caso, salvo M3 sola.**

---

## 5. Eventos especiales: tiempo de recuperación

*3 réplicas × 120 días con los mismos buques (`docs/mejoras.md`, sección 6.4).*

| Evento | Indicador | Base | C | **C + M2 activado** |
|---|---|---|---|---|
| **Temporada alta** (30 días, λ × 1,5) | Días en el terminal de los autos del evento | 12,3 | 7,0 | **5,6** |
| | Horas con el patio lleno | 650 | 52 | **22** |
| | Días para volver a la normalidad | 32 | 9 | 9 |
| **Paro de camioneros** (4 días) | Días en el terminal de los autos del evento | 15,6 | 10,9 | **8,8** |
| | Horas con el patio lleno | 314 | 103 | **61** |
| | **Días para volver a la normalidad** | **33** | 22 | **9** |

![Eventos con mejoras](../resultados/graficos/13_eventos_mejora.png)

Activar M2 **solo durante el evento** (costo de ~$0,65 M por día) reduce la recuperación tras un paro de **33 a 9 días**. Por eso en C, M2 se usa como medida **flexible** y no permanente.

---

## 6. Recomendación

### Se recomienda la propuesta C: 10 cuadrillas de despacho y 3 técnicos de taller de forma permanente, y extender el despacho a 06:00–22:00 solo en temporada alta o después de un paro.

**Por qué C:**

1. **Resuelve los dos cuellos de botella.** Las mejoras individuales del despacho quedan topadas por el taller (927 veh/día). C lleva la capacidad a **1.063 veh/día** y el límite de servicio de 764 a **~1.011 veh/día**: ~13 años de holgura con un crecimiento del 3 % anual, frente a ~4 de la base.
2. **Tiene el mayor VAN a 10 años** en 3 de los 4 casos de sensibilidad: **$3.091 M en el caso central**, y **se paga en el primer año** si el terminal ya está en su límite.
3. **Reduce el tiempo en el terminal de 10,9 a 6,5 días (−40 %)**, la espera por camión de 86 a 36 h y la del taller de 103 a 21 h, y casi elimina los bloqueos del SAG (22.091 → 170 al año).
4. **Es más robusta ante eventos:** con M2 activado, la recuperación tras un paro baja de 33 a 9 días, y en temporada alta el patio pasa de 650 a 22 horas lleno.
5. **Depende solo del terminal:** las 10 cuadrillas trabajan en el horario actual, y la extensión horaria, que requiere coordinar con los transportistas, se usa solo cuando hace falta.

**Alternativa válida: C2 (M2 + M3 permanentes).** Da un tiempo en el terminal algo menor (5,9 frente a 6,5 días, dentro del margen de error) y requiere menos inversión ($25 M frente a $45 M). Pero cuesta más al mes ($21,9 M frente a $19,7 M), deja **~5.500 bloqueos del SAG al año** (C: 170) y **depende de que los transportistas operen todos los días de 06:00 a 22:00**. Su VAN es similar (~$140 M menor). Si los transportistas se comprometieran a ese horario, C2 sería igualmente recomendable.

**No recomendadas:**
- **M1, M2 o M4 solas:** se recuperan antes, pero el taller las limita a ~927 veh/día; en el mediano plazo capturan menos crecimiento que C.
- **M4:** su efecto (−20 % en el tiempo de carga) es un **supuesto no validado** y requiere $95 M de inversión. Se sugiere un **piloto** antes de considerarla como complemento futuro de C.
- **M3 sola:** no aumenta la capacidad; solo tiene sentido combinada.

### Limitaciones del análisis

- **Los límites de servicio de M1, M2, M3, M4 y C2 son estimados** (proporción observada en la base); solo los de la base y C son simulados.
- **El beneficio supone que el volumen sobre el límite se pierde.** Es el supuesto que más pesa (sección 4.3); con una pérdida del 50 %, las diferencias entre C, M1 y M4 se vuelven pequeñas.
- **Los costos de las mejoras y el costo de capital de los clientes** (US$ 20.000 por auto, 10 % anual) son supuestos razonados (`docs/mejoras.md` y `parametros.md`).
- **Eventos:** 3 réplicas por escenario; sus cifras indican tendencias más que valores exactos.
