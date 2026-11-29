# Pruebas de carga y límites del terminal

**Scripts:** `codigo/pruebas_carga.py` (λ creciente), `codigo/limites.py` (límites réplica por réplica) y `codigo/escenarios_especiales.py` (eventos).
**Resultados:** `resultados/carga.csv`, `carga_replicas.csv`, `limites.csv`, `eventos_resumen.csv` y `eventos_series.csv`.
**Gráficos:** `resultados/graficos/06` a `10`.

---

## 1. Método

- **Cómo se aumenta λ:** los buques llegan más seguido (tiempo medio entre buques ÷ factor); el tamaño de los lotes no cambia. Factor 1,0 = base (679 veh/día).
- **Niveles:** 1,00; 1,05; 1,10; 1,15; 1,20; 1,30; 1,40 y 1,50 (hasta 1.019 veh/día).
- **Corridas:** 5 réplicas × 120 días (warm-up de 30) por nivel = **40 corridas**, con el modelo corregido (patio con bloqueo y despacho con horario).
- **Volumen real vs. nominal:** el número de buques es aleatorio, así que cada réplica recibe un volumen real distinto del nominal (por ejemplo, con factor 1,15, nominal 781 veh/día, las 5 réplicas recibieron solo entre 522 y 684 veh/día). Por eso los **límites se estiman réplica por réplica con el volumen que realmente llegó** (sección 3), y no solo con el promedio por nivel.

---

## 2. Resultados por nivel de carga (promedio de 5 réplicas)

| Factor | λ nominal (veh/día) | ρ despacho | ρ taller | Wq despacho (h) | Wq taller (h) | Wq SAG (h) | W sistema (días) | Despachados/día | Bloqueados SAG (90 días) |
|---|---|---|---|---|---|---|---|---|---|
| 1,00 | 679 | 0,73 | 0,71 | 67 | 81 | 24 | 8,0 | 616 | 3.293 |
| 1,05 | 713 | 0,82 | 0,76 | 72 | 92 | 41 | 8,7 | 698 | 3.359 |
| 1,10 | 747 | 0,89 | 0,83 | 101 | 136 | 98 | 13,1 | 761 | 6.129 |
| 1,15 | 781 | 0,76* | 0,71* | 70* | 93* | 48* | 9,1* | 645* | 2.770* |
| 1,20 | 815 | 0,90 | 0,85 | 93 | 132 | 69 | 10,6 | 771 | 6.958 |
| 1,30 | 883 | 0,93 | 0,90 | 113 | 311 | 246 | 19,5 | 800 | 10.119 |
| 1,40 | 951 | 0,94 | 0,92 | 110 | 199 | 133 | 14,1 | 800 | 8.544 |
| 1,50 | 1.019 | **0,95** | **0,95** | 131 | 344 | 243 | 19,7 | 804 | 13.856 |

\* Las 5 réplicas del nivel 1,15 recibieron, por azar, menos buques que el nominal (despacharon 645 veh/día). El nivel parece "mejor" que 1,10, pero es ruido de muestreo; la sección 3 lo corrige usando el volumen real.

![Wq vs λ](../resultados/graficos/06_carga_wq.png)

![ρ vs λ](../resultados/graficos/07_carga_rho.png)

![Sistema vs λ](../resultados/graficos/08_carga_sistema.png)

**Lo que muestran:**
- **Despacho y taller** son las únicas estaciones que se acercan a ρ = 1. Con solo **+10 % de λ**, el despacho pasa de ρ = 0,73 a 0,89 y el tiempo en el terminal de 8 a 13 días.
- **Descarga, inspección y lavado** casi no cambian (ρ < 0,45 incluso con λ × 1,5): no son el problema.
- **El SAG** tiene ρ ≈ 0,5, pero su espera se dispara (24 h → 246 h): no colapsa por falta de inspectores, sino porque **el patio lleno no lo deja soltar autos** (colapso inducido aguas abajo).

---

## 3. Límites del sistema

![Límites](../resultados/graficos/10_limites.png)

*Cada punto es una réplica de 120 días (40 en total); en el eje x, el volumen que realmente llegó.*

### 3.1 λ máximo antes de volverse inestable

| Fuente | Capacidad del despacho |
|---|---|
| **Teórica:** 8 cuadrillas × 12 h ÷ servicio medio ponderado de 6,77 min (95 % livianos a 6,33 min y 5 % pesados a 15 min) | **851 veh/día** |
| **Simulada:** salida media de las 14 réplicas saturadas (ρ despacho ≥ 0,93) | **847 ± 13 veh/día** (máximo observado: 880) |

> **λ máximo estable ≈ 850 veh/día ≈ 1,25 × el volumen actual.**

Por sobre ese valor, **la salida queda fija en ~850 veh/día sin importar cuántos autos lleguen** (gráfico izquierdo: los puntos naranjos forman una línea horizontal). Todo el exceso se acumula: el patio se llena, el SAG queda bloqueado y los buques esperan cada vez más. El sistema ya no tiene estado estable, y W crece mientras dure la simulación.

### 3.2 λ máximo con nivel de servicio aceptable

**Criterio de servicio:** un auto que terminó sus trámites **no debe esperar más de 72 h (3 días) por un camión** (Wq del despacho ≤ 72 h).

**Justificación:** la tarifa incluye 3 días de patio libres (`docs/parametros.md`, sección 10). Más allá de eso, la espera es atribuible al terminal: no se puede cobrar almacenaje y el importador reclama.

Ajuste exponencial de Wq del despacho vs. volumen real (réplicas no saturadas; gráfico derecho):

> **λ máximo con nivel de servicio ≈ 764 veh/día ≈ 1,12 × el volumen actual.**

| Indicador | Valor |
|---|---|
| Wq del despacho con el volumen actual (679 veh/día) | ~63–67 h: **ya está cerca del límite de 72 h** |
| Holgura de servicio | **+12 %** de volumen |
| Crecimiento proyectado del mercado | ~3 % anual (ANAC/Forecast, 2026) |
| **Años hasta romper el nivel de servicio** | 1,03ⁿ = 1,12 → **n ≈ 4 años** |

Criterio complementario (tiempo total en el terminal ≤ 10 días): se cruza en ~870 veh/día, ya en la zona saturada. Es menos exigente que el criterio del despacho, por lo que **el límite que manda es el de 764 veh/día**.

> **Advertencia:** la dispersión es alta (correlación volumen–Wq = 0,54) porque la espera depende también de **cómo se agrupan los buques**: con el mismo volumen, dos buques grandes seguidos pueden producir 130 h de espera. El límite de 764 veh/día es un **promedio**; en años con buques muy agrupados el nivel de servicio se rompe antes.

---

## 4. ¿Qué estación colapsa primero y por qué?

| Estación | Capacidad máx. (veh/día) | Holgura sobre la base | ρ con λ × 1,1 | Orden de colapso |
|---|---|---|---|---|
| **Despacho madrina** | **~850** | **+25 %** | 0,89 | **1.º** |
| Taller | ~925 (2 técnicos; 1,47 erlangs con la base → 2 / 1,47 = 1,36 ×) | +36 % | 0,83 | 2.º |
| Control SAG | ~1.490 | +120 % | 0,50 | No colapsa por capacidad, pero **queda bloqueado** cuando el despacho colapsa |
| Descarga, inspección, lavado | > 2.000 | > +150 % | < 0,5 | No colapsan en el rango probado |

**El despacho colapsa primero** por cuatro razones que se refuerzan:

1. **Menor holgura de capacidad (+25 %):** es la estación con menor margen entre demanda y capacidad.
2. **Opera solo 12 de 24 horas:** su capacidad diaria es la mitad de la que tendría con el mismo personal en 3 turnos, mientras los buques se descargan 24/7.
3. **Recibe la demanda en olas:** el patio "devuelve" cada buque ~3 días después de llegar (estadía de 72 h). Un buque de 6.000 autos genera 1–2 días de demanda concentrada que el despacho tarda varios días en evacuar.
4. **Su colapso se propaga hacia atrás:** los autos que esperan camión ocupan el patio → el patio se llena → el SAG no puede soltar autos (de 3.300 a 13.900 bloqueos en 90 días) → crecen las colas de inspección y descarga, y los buques esperan más.

El **taller** es el segundo cuello de botella: con solo 2 técnicos y reparaciones de duración muy variable (lognormal), su espera pasa de 81 h a 344 h. Afecta solo al ~3 % de los autos, pero esos autos llegan a esperar más de 2 semanas.

---

## 5. Eventos especiales

Además de aumentar λ de forma permanente, se simularon dos eventos realistas para Chile sobre la operación normal (5 réplicas × 120 días; los eventos empiezan el día 45):

| Escenario | Descripción |
|---|---|
| **Temporada alta** | Durante **30 días** los buques llegan 50 % más seguido (λ × 1,5), como antes de Navidad y las vacaciones de verano |
| **Paro de camioneros** | Durante **4 días** el despacho no opera (paro de transporte); los buques siguen llegando y descargando |

![Eventos especiales](../resultados/graficos/09_eventos_especiales.png)

| Indicador (desde el inicio del evento) | Operación normal | Temporada alta | Paro de camioneros |
|---|---|---|---|
| **Días en el terminal** de los autos que llegan durante el evento | **6,8** | **12,0** (+77 %) | **16,2** (+139 %) |
| Horas con el patio lleno | 296 | **732** | 508 |
| Horas con el SAG bloqueado | 168 | **418** | 315 |
| Máximo de autos esperando camión | 5.525 | 5.213 | **6.437** |
| Máximo de autos esperando descarga (en el buque) | 7.080 | 7.411 | **8.320** |
| Autos dentro del terminal (pico, media diaria) | ~10.000 | **~17.000** | ~14.500 |
| **Días para volver a la normalidad** tras el evento | — | **> 45** (no se recupera antes del fin de la simulación) | **~23** |

*"Volver a la normalidad" = autos dentro del terminal ≤ operación normal + 10 % durante 3 días seguidos.*

**Interpretación:**

- **Paro de camioneros:** en solo 4 días los autos que esperan camión suben de ~3.000 a ~5.100. Como el despacho opera a ρ ≈ 0,73, solo tiene **~27 % de capacidad sobrante** para recuperar el atraso, así que **un paro de 4 días cuesta ~23 días de recuperación**. Los autos que llegaron durante el paro pasan **16 días** en el terminal, más del doble de lo normal.
- **Temporada alta:** durante 30 días llegan más autos que los ~850/día que puede sacar el despacho. El patio pasa **~730 horas lleno** (1 mes) y el atraso acumulado **no alcanza a evacuarse en los 45 días siguientes**. Para el importador significa que los autos pedidos para la venta de diciembre llegan a los concesionarios **en enero**.
- **En ambos casos el despacho es el cuello de botella:** la descarga sigue funcionando, pero el patio lleno termina frenando todo el sistema.

> **Nota:** CIW usa un único generador aleatorio, así que tras el evento la secuencia de buques de cada escenario deja de coincidir con la de la operación normal. Por eso, después del día ~75, parte de las diferencias entre curvas se debe al azar (por ejemplo, el pico del día ~80 en el escenario de paro). Las conclusiones se basan en los indicadores del período del evento y en la tendencia general.

---

## 6. Conclusiones

1. **λ máximo estable ≈ 850 veh/día (1,25 × la base):** es la capacidad del despacho; lo simulado (847 ± 13) coincide con lo teórico (851). Más allá, el terminal no puede sacar más autos y las colas crecen sin límite.
2. **λ máximo con nivel de servicio (espera por camión ≤ 72 h) ≈ 764 veh/día (1,12 × la base).** El terminal opera hoy muy cerca de ese límite; con el crecimiento esperado del mercado (~3 % anual), **lo superaría en ~4 años**.
3. **La primera estación en colapsar es el despacho**, por su menor holgura (+25 %), su horario de 12 h y la llegada de la demanda en olas. Su colapso **se propaga hacia atrás** (patio lleno → SAG bloqueado → buques esperando). El **taller** es el segundo punto débil.
4. **El sistema es frágil ante eventos:** un paro de 4 días cuesta ~23 días de recuperación, y una temporada alta de 30 días deja un atraso que tarda más de 45 días en evacuarse.
5. **Mejoras a evaluar en la Etapa 5** (por prioridad):
   - **Despacho:** más cuadrillas o un segundo turno (extender el horario), lo que aumenta directamente el techo de ~850 veh/día.
   - **Taller:** un tercer técnico.
   - **Patio:** más estacionamientos solo como colchón para eventos; no aumentan la capacidad de salida.
