# Conclusiones

Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM.
Detalle de cada punto en: `docs/modelo.md`, `parametros.md`, `resultados_base.md`, `pruebas_carga.md`, `mejoras.md` y `comparacion.md`.

---

## 1. El problema

Chile no fabrica automóviles: los ~310.000 vehículos nuevos que se venden al año llegan por barco, concentrados en terminales portuarios especializados. Modelamos un **terminal de vehículos importados** que recibe ~679 autos al día (~248.000 al año) en buques *car carrier* que traen **lotes de 1.000 a 6.000 autos** cada ~4,4 días.

Cada vehículo recorre **7 estaciones en serie**: descarga Ro-Ro (30 conductores) → inspección de daños (8) → taller (2 técnicos, solo el ~3 % dañado) → control SAG (3) ↔ lavado (2) → patio (8.000 estacionamientos, ~3 días de trámites) → despacho en camión madrina (8 cuadrillas, de 08:00 a 20:00).

**Pregunta:** ¿cuánto esperan los autos, dónde se forman las colas, cuánto volumen soporta el terminal y qué mejoras convienen económicamente?

---

## 2. Hallazgos principales

### 2.1 El sistema no se puede analizar con las fórmulas del ramo

Las fórmulas M/M/s **aciertan en la utilización (ρ)**, con un error < 3 %, pero **subestiman las esperas entre 10 y 80.000 veces**: predicen esperas casi nulas, mientras la simulación muestra que un auto pasa **~8,8 días** en el terminal. Las causas son las llegadas en lote (un buque trae ~3.000 autos de una vez), el bloqueo del patio, el horario del despacho y la propagación de ráfagas por la red, que violan los supuestos de M/M/s (y del teorema de Burke). **La simulación era necesaria.**

### 2.2 El modelo es coherente

- Cumple la **ley de Little** en todas las estaciones (error ≤ 1,1 %).
- **Conserva el flujo** y reproduce las probabilidades de ruteo (taller 3,14 % vs. 3,15 % esperado).
- Su **capacidad de despacho simulada (847 ± 13 veh/día) coincide con la teórica (851)**.
- Reproduce lo que reporta la industria: **el retiro en camiones es el cuello de botella**.
- La optimización del código (~7 veces más rápido) da **registros idénticos** a CIW original, y los resultados son **reproducibles** entre computadores.

### 2.3 El despacho es el cuello de botella, y su efecto se propaga

| Indicador (base, 10 réplicas × 1 año) | Valor |
|---|---|
| Tiempo total en el terminal (W) | **8,8 días**, de los cuales **~5,7 son espera** |
| ρ del despacho | 0,73 (0,80 con el volumen real) |
| Espera por camión (Wq del despacho) | **~69 h** (~3 días) |
| Autos listos esperando camión | ~1.800, ocupando el patio |
| Bloqueos del SAG por patio lleno | ~13.300 al año |
| Taller (segundo punto crítico) | ρ = 0,68; Wq = **81 h** para una reparación de 1,5 h |

El despacho opera solo 12 de 24 horas y recibe cada buque "de golpe" ~3 días después de que llega. Sus autos en espera **llenan el patio**, el patio lleno **bloquea al SAG**, y el atraso llega hasta los buques. Las estaciones de descarga, inspección y lavado **no son el problema** (ρ < 0,45).

**Hallazgo metodológico:** la primera versión del modelo liberaba el estacionamiento cuando el auto pasaba a la cola del despacho. La serie de tiempo mostró que el patio real superaba su capacidad el 4,3 % del tiempo, y **corregirlo hizo aparecer los bloqueos** que antes no se veían. Validar el modelo contra la realidad física cambió las conclusiones.

### 2.4 El sistema es muy sensible al volumen

Un año con **~11 % más autos casi duplica la espera por camión** (55 → 102 h) y **triplica los bloqueos**. Con el mismo volumen, la espera también cambia según **cómo se agrupan los buques**. Por eso los intervalos de confianza de las esperas son anchos aun con 1 año simulado: **es una característica del sistema, no un problema de la simulación**.

---

## 3. Límites del sistema

| Límite | Valor | Holgura sobre el volumen actual |
|---|---|---|
| **λ máximo estable** (capacidad del despacho) | **~850 veh/día** | +25 % |
| **λ máximo con nivel de servicio** (espera por camión ≤ 72 h, los 3 días de patio libres de la tarifa) | **~764 veh/día** | **+12 %** |
| Años hasta romper el nivel de servicio (mercado +3 % anual) | **~4 años** | |

- **La primera estación en colapsar es el despacho** (menor holgura, horario de 12 h, demanda en olas); el **taller** es la segunda (~925 veh/día).
- **El terminal es frágil ante eventos:** un **paro de camioneros de 4 días** tarda **~23–33 días** en recuperarse (según la muestra de buques), y una **temporada alta de 30 días** (λ × 1,5) deja un atraso que tarda **más de un mes** en evacuarse.

---

## 4. Mejora recomendada y su justificación económica

### Propuesta C: 10 cuadrillas de despacho (antes 8) y 3 técnicos de taller (antes 2) de forma permanente, y extensión del despacho a 06:00–22:00 solo en temporada alta o después de un paro.

**Costo:** ~$19,7 M/mes y **$45 M de inversión inicial**, frente a ingresos del terminal de ~$1.324 M/mes (≈ 1,5 % de los ingresos).

**Resultados simulados** (comparación pareada con los mismos buques; todos los cambios son estadísticamente válidos):

| Indicador | Base* | Propuesta C | Cambio |
|---|---|---|---|
| Tiempo en el terminal (W) | 10,9 días | **6,5 días** | **−40 %** |
| Espera por camión (Wq del despacho) | 86 h | **36 h** | −59 % |
| Espera en el taller | 103 h | **21 h** | −82 % |
| Bloqueos del SAG al año | 22.091 | **170** | −99 % |
| Capacidad (λ máximo estable) | 851 veh/día | **1.063 veh/día** | +25 % |
| λ máximo con nivel de servicio | 764 veh/día | **~1.011 veh/día** | +32 % (**~13 años** de holgura) |
| Recuperación tras un paro de 4 días | 33 días | **9 días** (con M2 activado) | −73 % |

\* Base simulada con los mismos buques que la propuesta (~700 veh/día).

**Justificación económica:**

1. **Mayor VAN a 10 años de todas las alternativas: ~$3.091 M** (tasa del 10 %, crecimiento del mercado del 3 % anual), suponiendo que el volumen que supera el límite de servicio se pierde frente a otros puertos.
2. **Si el terminal ya está en su límite hoy** (en la base de comparación la espera por camión ya es de 86 h, sobre las 72 h), **la propuesta se paga en el primer año**, con un VAN de ~$11.100 M.
3. **Se paga reteniendo solo ~12 autos al día (1,8 % del volumen).**
4. **Para los clientes, reduce el capital inmovilizado en ~$500 M/mes** (25 veces su costo), que es el principal argumento comercial del terminal frente a otros puertos.
5. **Por qué combinada:** mejorar solo el despacho deja al **taller como nuevo límite** (927 veh/día, apenas +9 % de capacidad). La combinación con el tercer técnico eleva la capacidad un 25 %.
6. **Por qué M2 solo en eventos:** reduce la recuperación tras un paro de 22 a 9 días a ~$0,65 M por día activado, sin depender todo el año de que los transportistas operen de 06:00 a 22:00.

**Alternativa válida:** M2 + M3 permanentes (C2) da un tiempo en el terminal similar (5,9 días) con menos inversión, pero cuesta más al mes, deja ~5.500 bloqueos del SAG al año y depende de los transportistas.

---

## 5. Limitaciones del modelo y supuestos

### 5.1 Supuestos de datos

| Supuesto | Fuente / justificación | Riesgo |
|---|---|---|
| Volumen (~248.000 veh/año), tamaño de los buques y capacidades de descarga y retiro | Datos públicos de prensa portuaria y ANAC (2025) | Bajo |
| **Tiempos de servicio** de cada estación (triangulares y lognormales) | Supuestos razonados, calibrados para reproducir el volumen y las capacidades reales | **Medio**: idealmente se medirían en el terminal |
| Probabilidad de daño (3 % / 6 %) y de lavado SAG (4 % / 15 %) | Supuestos | Medio |
| Estadía en el patio (lognormal, media 72 h) | Supuesto: tiempo de trámites del importador | Medio |
| **Tarifas** (US$ 50 por auto liviano, almacenaje US$ 8/día) | **No se encontraron tarifas públicas de vehículos**; calibradas para un margen creíble (32,7 %) | Medio |
| Sueldos, arriendo, costos de las mejoras | Referencias de mercado (CAMPORT, portales de empleo) y supuestos | Medio |
| Valor del auto (US$ 20.000) y costo de capital (10 %) para los clientes | Supuestos | Medio |
| Tipo de cambio ($950) y UF ($40.000) | Valores de referencia | Bajo |

### 5.2 Simplificaciones del modelo

- **Llegadas de buques Poisson** e independientes para livianos y pesados (en la realidad hay itinerarios y llegan juntos en el mismo buque).
- **El camión madrina se carga auto por auto**, no en lotes de 8–10 con hora de salida.
- **Sin fallas de equipos, cierres de puerto por marejadas ni estacionalidad mensual** en la operación base (la estacionalidad se evaluó solo como evento).
- **La tramitación aduanera** se representa con el tiempo de estadía en el patio, no como una estación.
- **El SAG opera 24/7** con 3 inspectores.

### 5.3 Limitaciones del análisis

- **Los límites de servicio de varias mejoras son estimados** (proporción observada en la base); solo los de la base y la propuesta C son simulados.
- **El beneficio económico supone que el volumen sobre el límite se pierde.** Es el supuesto que más pesa: si se perdiera solo la mitad, las diferencias entre la propuesta C y las mejoras del despacho por sí solas se vuelven pequeñas.
- **Número de réplicas:** 5 a 10 por escenario (1 año) y 3 a 5 en pruebas de carga y eventos. Suficientes para las conclusiones (validación pareada), pero algunos efectos tienen intervalos amplios (por ejemplo, la mejora del SAG: −30 % a −86 %).
- **Dos muestras de la base:** la base de `resultados_base.md` (621 veh/día) y la de las mejoras (699 veh/día, mismos buques que cada mejora) dan esperas distintas por el volumen que recibió cada una; las comparaciones se hicieron siempre dentro de la misma muestra.

---

## 6. Trabajo futuro

1. **Medir los tiempos reales** de cada estación en un terminal (o pedir datos operacionales) para reemplazar los supuestos y recalibrar el modelo.
2. **Modelar los camiones madrina como lotes** (8–10 autos por camión, con horario de llegada), que podría cambiar la dinámica del despacho.
3. **Itinerarios reales de buques y estacionalidad mensual** (por ejemplo, el aumento previo a diciembre) en lugar de llegadas Poisson.
4. **Piloto del agendamiento de camiones (M4)** para medir la reducción real del tiempo de carga antes de invertir $95 M, con análisis de sensibilidad (−10 %, −20 %, −30 %).
5. **Optimizar la dotación**: buscar el número de cuadrillas y técnicos que maximiza el VAN, en vez de evaluar alternativas fijas.
6. **Fallas y cierres de puerto por marejadas** como eventos aleatorios.
7. **Más réplicas en las pruebas de carga** de las mejoras para simular (no estimar) su límite de servicio.

---

## 7. Conclusión final

El terminal funciona hoy **muy cerca de su límite**: los autos pasan ~9 días en él, más de la mitad esperando, y el cuello de botella es el **despacho en camiones**, cuyo atraso llena el patio y frena todo el sistema. Con solo un 12 % más de volumen rompe su nivel de servicio, y ante un paro o una temporada alta tarda semanas en recuperarse.

Las fórmulas del ramo no permiten ver nada de esto; **la simulación sí**, y además permitió probar soluciones antes de implementarlas. **La propuesta recomendada** (más cuadrillas de despacho, un tercer técnico y horario extendido solo en eventos) **reduce el tiempo en el terminal un 40 %, eleva la capacidad un 25 % y se justifica económicamente**: tiene el mayor VAN de las alternativas y su costo (~1,5 % de los ingresos) es pequeño frente al volumen que permite retener y al ahorro que genera a los clientes.
