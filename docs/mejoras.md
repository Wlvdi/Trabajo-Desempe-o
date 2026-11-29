# Propuesta de mejoras

Basado en `docs/resultados_base.md` (escenario base, 10 réplicas × 1 año) y `docs/pruebas_carga.md` (λ creciente, límites y eventos especiales). Los costos usan los supuestos del análisis económico (`docs/parametros.md`, sección 10).

> Los **impactos de las secciones 2 y 3 son estimaciones** hechas con la capacidad teórica de cada estación y con las relaciones observadas en las simulaciones base y de carga. Los **resultados simulados** (paso 5.2, `codigo/simular_mejoras.py`) están en la **sección 6**.

---

## 1. Diagnóstico: qué hay que resolver

| Problema | Evidencia | Consecuencia |
|---|---|---|
| **1. Despacho: cuello de botella** | ρ = 0,73–0,80, Wq = 69 h (~100 h con el volumen real), ~1.830 autos listos esperando camión | Capacidad máxima de **~850 veh/día** (+25 % sobre la base); el nivel de servicio (Wq ≤ 72 h) se rompe con **764 veh/día**, en **~4 años** con un crecimiento del mercado del 3 % anual |
| **2. El atraso del despacho se propaga** | Los autos que esperan camión ocupan el patio → patio lleno → **SAG bloqueado ~13.300 veces al año** (su Wq sube de ~8 h a ~39 h) | Los buques esperan más en el muelle |
| **3. Fragilidad ante eventos** | Un paro de 4 días tarda **~23 días** en recuperarse; una temporada alta de 30 días, **más de 45 días** | El despacho solo tiene ~27 % de capacidad sobrante para evacuar el atraso |
| **4. Taller: segundo punto crítico** | ρ = 0,68–0,73 con 2 técnicos; Wq = **81 h** para una reparación de 1,5 h | Atrasa ~3 % de las entregas. Con λ × 1,5 su espera sube a 344 h; su capacidad (~925 veh/día) sería **el siguiente cuello de botella** si se mejora el despacho |

**Conclusión del diagnóstico:** la prioridad es **aumentar la capacidad de salida (despacho)**. Agregar personal en la descarga, la inspección o el lavado no sirve, porque su ρ es menor a 0,45 incluso con λ × 1,5. Tampoco sirve agregar inspectores SAG: el SAG no colapsa por falta de inspectores, sino porque el patio lleno no lo deja soltar autos.

### Supuestos de costos

| Supuesto | Valor | Fuente |
|---|---|---|
| Costo empresa de un operario de despacho | $1.200.000/mes | `parametros.md`, tabla 10.3 |
| Costo empresa de un técnico de taller | $1.600.000/mes | Ídem |
| Costo empresa de un conductor de patio | $1.100.000/mes | Ídem (personal de patio) |
| Costo empresa de un supervisor | $2.000.000/mes | Ídem (administración y supervisión) |
| FTE por puesto de 12 h × 7 días | 2,1 | 84 h/semana ÷ 42 h + 5 % de ausentismo |
| FTE por puesto de 16 h × 7 días | 2,8 | 112 h/semana ÷ 42 h + 5 % |
| FTE por puesto 24/7 | 4,2 | 168 h/semana ÷ 42 h + 5 % |
| Inversiones | Se amortizan en **5 años (60 meses)** | Supuesto |
| Margen de contribución por vehículo | $64.046 − $9.674 (costos variables) = **$54.372** | `parametros.md`, sección 10.6 |
| **1 veh/día adicional (o retenido)** | $54.372 × 30,4 días = **$1,65 M/mes de contribución** | Se usa para calcular cuánto volumen debe ganar o retener cada mejora para pagarse |

---

## 2. Mejoras propuestas

### M1 – Agregar 2 cuadrillas de despacho (8 → 10)

**Qué es:** contratar 2 cuadrillas más (4 operarios por turno) en el horario actual de 08:00 a 20:00, y habilitar 2 posiciones de carga de camión adicionales.

**Costo estimado:**

| Concepto | Cálculo | Costo |
|---|---|---|
| Personal | 2 cuadrillas × 2 personas × 2,1 FTE × $1,2 M | **$10,1 M/mes** |
| 2 posiciones de carga (demarcación, rampas móviles, iluminación) | $20 M de inversión ÷ 60 meses | $0,3 M/mes |
| **Total** | | **$10,4 M/mes** (+ $20 M de inversión inicial) |
| Volumen que debe ganar o retener para pagarse | $10,4 M ÷ $1,65 M | **6,3 veh/día (0,9 % del volumen)** |

**Impacto esperado:**

| Indicador | Base | Con M1 | Cálculo |
|---|---|---|---|
| Capacidad del despacho | 851 veh/día | **1.064 veh/día** | 10 × 12 h × 60 ÷ 6,77 min |
| ρ del despacho (679 veh/día) | 0,80 | **0,64** | 679 ÷ 1.064 |
| Capacidad sobrante para evacuar olas | 172 veh/día | **385 veh/día (2,2×)** | Capacidad − 679 |
| Wq del despacho | 69–100 h | **~30–45 h** | En las réplicas base, Wq crece aproximadamente en proporción inversa a la capacidad sobrante (sección 3 de `resultados_base.md`). Con 2,2× de capacidad sobrante se espera reducirlo a la mitad o menos |
| λ máximo con nivel de servicio del despacho (Wq ≤ 72 h) | 764 veh/día | **~955 veh/día** | Suponiendo que se mantiene la proporción base (límite ≈ 90 % de la capacidad) |
| **Límite del sistema** | 764 veh/día (despacho) | **~925 veh/día (taller)** | Con el despacho mejorado, el taller (2 técnicos) colapsa antes; ver M3 |
| Años de crecimiento (3 % anual) | ~4 | **~10** | 1,03ⁿ = 925 / 679 |
| Recuperación tras un paro de 4 días | ~23 días | **~8–10 días** | El atraso (~2.700 autos) se evacúa con 2,2× de capacidad sobrante |

**Efectos indirectos:** menos autos esperando camión en el patio → menos bloqueos del SAG → menos tiempo de los buques en el muelle.

**Cómo se modela en CIW:** cambiar el número de servidores del nodo 7 dentro del `ciw.Schedule` del despacho.
```python
nueva_config(servidores__despacho=10)
# -> ciw.Schedule(numbers_of_servers=[0, 10, 0], shift_end_dates=[8, 20, 24])
```

---

### M2 – Extender el horario del despacho a 06:00–22:00 (12 h → 16 h)

**Qué es:** mantener las 8 cuadrillas y agregar 4 horas de operación diaria con un turno parcial (06:00–14:00 y 14:00–22:00). Los camiones cargados entre las 20:00 y las 22:00 viajan de noche y llegan a primera hora a los concesionarios de Santiago (~110 km desde el puerto).

**Costo estimado:**

| Concepto | Cálculo | Costo |
|---|---|---|
| Personal adicional | 16 puestos (8 cuadrillas × 2) × (2,8 − 2,1) FTE × $1,2 M | **$13,4 M/mes** |
| Supervisión del horario extendido | 0,7 FTE × $2,0 M | $1,4 M/mes |
| Iluminación | Ya incluida: el terminal opera e ilumina 24/7 (`parametros.md`, sección 10.4) | $0 |
| **Total** | | **$14,8 M/mes** (sin inversión) |
| Volumen que debe ganar o retener para pagarse | $14,8 M ÷ $1,65 M | **9,0 veh/día (1,3 % del volumen)** |

**Impacto esperado:**

| Indicador | Base | Con M2 | Cálculo |
|---|---|---|---|
| Capacidad del despacho | 851 veh/día | **1.135 veh/día** | 8 × 16 h × 60 ÷ 6,77 min |
| ρ del despacho (679 veh/día) | 0,80 | **0,60** | 679 ÷ 1.135 |
| Capacidad sobrante | 172 veh/día | **456 veh/día (2,7×)** | |
| Wq del despacho | 69–100 h | **~25–40 h** | Mayor capacidad sobrante que M1. Además, el cierre nocturno baja de 12 h a 8 h, así que los autos que terminan sus trámites de noche esperan menos |
| λ máximo con nivel de servicio del despacho | 764 veh/día | **~1.020 veh/día** | 90 % de la capacidad |
| **Límite del sistema** | 764 veh/día (despacho) | **~925 veh/día (taller)** | Igual que en M1: sin M3, el taller pasa a ser el límite |
| Años de crecimiento (3 % anual) | ~4 | **~10** (~14 si se combina con M3) | |
| Recuperación tras un paro de 4 días | ~23 días | **~6–8 días** | |

**M1 vs. M2:** las dos agregan horas de trabajo de cuadrilla al día (M1: +24 h; M2: +32 h) a un costo por hora similar. La diferencia es que M2 también **acorta el cierre nocturno**, que es una de las causas de la espera (sección 1.1 de `resultados_base.md`, supuesto n.º 5). La simulación mostrará si ese efecto justifica su mayor costo.

**Riesgo:** requiere que las empresas de transporte envíen camiones entre las 06:00 y las 22:00. Hay que coordinarlo con ellas, por ejemplo con un descuento por retirar fuera del horario punta.

**Cómo se modela en CIW:** cambiar los límites de los turnos del `ciw.Schedule`.
```python
nueva_config(horario_despacho=(6, 22))
# -> ciw.Schedule(numbers_of_servers=[0, 8, 0], shift_end_dates=[6, 22, 24])
```

---

### M3 – Tercer técnico de taller (2 → 3)

**Qué es:** contratar un tercer técnico de reparación menor (puesto 24/7) y equipar un tercer puesto de trabajo.

**Costo estimado:**

| Concepto | Cálculo | Costo |
|---|---|---|
| Personal | 1 puesto × 4,2 FTE × $1,6 M | **$6,7 M/mes** |
| Equipamiento del puesto (herramientas de desabollado sin pintura, compresor y retoque) | $25 M de inversión ÷ 60 meses | $0,4 M/mes |
| **Total** | | **$7,1 M/mes** (+ $25 M de inversión inicial) |
| Volumen que debe ganar o retener para pagarse | $7,1 M ÷ $1,65 M | **4,3 veh/día (0,6 % del volumen)** |

**Impacto esperado:**

| Indicador | Base | Con M3 | Cálculo |
|---|---|---|---|
| ρ del taller | 0,73 | **0,49** | 1,47 erlangs ÷ 3 |
| Wq del taller (analítico M/M/s) | 1,9 h | 0,24 h (−87 %) | `analitico.py` con s = 3 |
| **Wq del taller (simulado)** | **81 h** | **~10–20 h** | Las llegadas en ráfaga multiplican el valor analítico, pero con ρ = 0,49 un tercer técnico absorbe las reparaciones largas (lognormal) sin dejar la estación casi detenida |
| Capacidad máxima del taller | ~925 veh/día | **~1.390 veh/día** | 3 ÷ 1,47 × 679 |

**Por qué es necesaria junto con M1 o M2:** si el despacho sube a 1.064–1.135 veh/día, **el taller (~925 veh/día) pasa a ser el nuevo límite del sistema**. M3 lo deja por encima de la nueva capacidad del despacho. Por sí sola, M3 solo beneficia al ~3 % de los autos que llegan con daño, aunque reduce los reclamos al importador y a la naviera.

**Cómo se modela en CIW:**
```python
nueva_config(servidores__taller=3)   # nodo 3: number_of_servers = 3
```

---

### M4 – Tecnología: agendamiento de camiones + pre-posicionamiento de autos

**Qué es:**
- **Sistema de agendamiento de camiones** (*Truck Appointment System*): el transportista reserva una hora de retiro por la web y el terminal sabe con anticipación qué autos van en cada camión.
- **Pre-posicionamiento:** dos conductores de patio llevan esos autos a una zona junto a las rampas **antes** de que llegue el camión.
- **Lectura del VIN con escáner portátil** al cargar, sin papeleo.

Así la cuadrilla no pierde tiempo buscando y trayendo cada auto: solo lo sube y lo amarra.

**Costo estimado:**

| Concepto | Cálculo | Costo |
|---|---|---|
| Implementación (software, integración con el sistema del terminal, escáneres) | ~US$ 100.000 = $95 M de inversión ÷ 60 meses | $1,6 M/mes |
| Licencia y soporte | | $2,5 M/mes |
| 2 conductores de pre-posicionamiento | 2 × 2,1 FTE × $1,1 M | $4,6 M/mes |
| **Total** | | **$8,7 M/mes** (+ $95 M de inversión inicial) |
| Volumen que debe ganar o retener para pagarse | $8,7 M ÷ $1,65 M | **5,3 veh/día (0,8 % del volumen)** |

**Impacto esperado:**

| Indicador | Base | Con M4 | Cálculo |
|---|---|---|---|
| Tiempo de carga, liviano | Tri(4, 6, 9) → 6,3 min | **Tri(3, 5, 7) → 5,0 min** | Supuesto: el pre-posicionamiento elimina el traslado del auto dentro del ciclo de la cuadrilla (~20 %) |
| Tiempo de carga, pesado | Tri(10, 15, 20) → 15 min | **Tri(8, 12, 16) → 12 min** | Ídem |
| Tiempo medio ponderado | 6,77 min | **5,35 min (−21 %)** | 0,95 × 5,0 + 0,05 × 12 |
| Capacidad del despacho | 851 veh/día | **1.077 veh/día** | 8 × 12 h × 60 ÷ 5,35 |
| ρ del despacho | 0,80 | **0,63** | |
| Wq del despacho | 69–100 h | **~30–45 h** | Capacidad sobrante de 398 veh/día, similar a M1 |
| λ máximo con nivel de servicio del despacho | 764 veh/día | **~970 veh/día** | 90 % de la capacidad |
| **Límite del sistema** | 764 veh/día (despacho) | **~925 veh/día (taller)** | Igual que en M1 |

**Ventajas frente a M1:** casi la misma capacidad que agregar 2 cuadrillas, **sin habilitar nuevas posiciones de carga**. Además, el agendamiento **reparte la llegada de camiones** a lo largo del día y reduce la congestión en la puerta del terminal.
**Riesgo:** la reducción del 20 % es un **supuesto**. En el paso 5.2 conviene probar también −10 % y −30 % (análisis de sensibilidad).

**Cómo se modela en CIW:** cambiar la distribución de servicio del nodo 7 para cada clase.
```python
nueva_config(servicio__liv__despacho=("tri", 3, 5, 7),
             servicio__pes__despacho=("tri", 8, 12, 16))
```

---

### C – Propuesta recomendada: M1 + M3 permanentes y M2 solo cuando se necesite

**Qué es:**
- **Siempre:** 10 cuadrillas de despacho en el horario de 08:00 a 20:00 (M1) y 3 técnicos en el taller (M3).
- **Solo en temporada alta o después de un paro:** extender el despacho a 06:00–22:00 (M2) mientras dure el atraso.

**Por qué esta combinación:**
1. **M3 es imprescindible:** sin ella, al mejorar el despacho, el taller (~925 veh/día) pasa a ser el nuevo límite.
2. **M1 en vez de M2 como medida permanente:** cuestan lo mismo por hora de cuadrilla agregada, pero M1 depende solo del terminal y no de que las empresas de transporte envíen camiones de 06:00 a 22:00.
3. **M2 como medida flexible:** extender el horario no requiere inversión y se puede activar solo cuando hace falta. Son justamente los casos en que hoy el sistema no se recupera: temporada alta (> 45 días de atraso) y paros (~23 días).
4. **M4 queda para el mediano plazo:** la reducción del 20 % en el tiempo de carga es un supuesto que hay que validar antes de invertir $95 M.

**Costo estimado:**

| Concepto | Cálculo | Costo |
|---|---|---|
| M1 permanente | Sección M1 | $10,4 M/mes (+ $20 M de inversión) |
| M3 permanente | Sección M3 | $7,1 M/mes (+ $25 M de inversión) |
| **Total permanente** | | **$17,5 M/mes** (+ **$45 M** de inversión inicial) |
| M2 cuando se active | Con 10 cuadrillas: 20 personas × 4 h/día extra = 80 horas-persona/día, cubiertas con **personal eventual** pagado por turno ($65.000 por turno de 8 h, el mismo valor que los conductores, `parametros.md` 10.3) → 80 × $8.125 = $0,65 M/día | **~$20 M por cada mes activo** |
| M2 al año (supuesto: 30 días de temporada alta + ~10 días tras un paro) | 40 días × $0,65 M ≈ $26 M/año | ~$2,2 M/mes en promedio |
| **Total anualizado** | | **~$19,7 M/mes** |
| Volumen que debe ganar o retener para pagarse | $19,7 M ÷ $1,65 M | **~12 veh/día (1,8 % del volumen)** |

> Se usa personal eventual para M2 porque el Código del Trabajo permite como máximo **2 horas extraordinarias al día** (art. 31), y la extensión es de 4 horas. Además, así solo se paga en los días en que se usa.

**Impacto esperado:**

| Situación | Indicador | Base | Con la propuesta |
|---|---|---|---|
| **Operación normal** (M1 + M3) | Capacidad del despacho / del taller | 851 / 925 veh/día | **1.064 / 1.390 veh/día** |
| | ρ del despacho / del taller | 0,80 / 0,73 | **0,64 / 0,49** |
| | Wq del despacho / del taller | 69–100 h / 81 h | **~30–45 h / ~10–20 h** |
| | W del sistema | ~8,8 días | **~6,5–7,5 días** (~1,3 días menos de espera por camión y menos bloqueo del SAG) |
| | λ máximo con nivel de servicio | 764 veh/día | **~955 veh/día** (límite: despacho) |
| | Años de crecimiento (3 % anual) | ~4 | **~11** |
| **Temporada alta** (λ × 1,5 ≈ 1.019 veh/día durante 30 días) | ρ del despacho | > 1 (no da abasto) | Solo con M1: 0,96 (al borde). **Con M2 activado: 0,72** (capacidad de 1.419 veh/día) |
| | Recuperación | > 45 días | **Se evacúa durante el mismo evento** |
| **Paro de 4 días** (~2.700 autos atrasados) | Capacidad sobrante para evacuar | 172 veh/día | Solo con M1: 385 (~7 días). **Con M2 activado: 740 veh/día (~4 días)** |
| | Recuperación | ~23 días | **~4–5 días** |

**Cómo se modela en CIW:**
```python
# Operación normal: M1 + M3
nueva_config(servidores__despacho=10, servidores__taller=3)

# Eventos con M2 activado: además, horario 06:00-22:00 solo dentro de una ventana de tiempo
nueva_config(servidores__despacho=10, servidores__taller=3,
             temporada_alta=(t_ini, t_fin, 1.5),          # o paro_despacho=(t_ini, t_fin)
             horario_extendido=(t_ini, t_fin_atraso, (6, 22)))
```
`horario_extendido` está implementado en `modelo.py` (`_horario_despacho`): arma el calendario día por día, igual que con `paro_despacho`. Los días que empiezan dentro de la ventana el despacho opera de 06:00 a 22:00; fuera de ella, de 08:00 a 20:00.

---

## 3. Resumen comparativo

| Mejora | Costo mensual | Inversión inicial | Volumen para pagarse | Capacidad del sistema | ρ despacho | Wq despacho esperado | λ máx. con servicio | Años de crecimiento (3 %) |
|---|---|---|---|---|---|---|---|---|
| **Base** | — | — | — | 851 veh/día | 0,80 | 69–100 h | 764 | ~4 |
| **M1** 10 cuadrillas | $10,4 M | $20 M | 6,3 veh/día (0,9 %) | 925* | 0,64 | ~30–45 h | ~925* | ~10 |
| **M2** Horario 06–22 | $14,8 M | — | 9,0 veh/día (1,3 %) | 925* | 0,60 | ~25–40 h | ~925* | ~10 |
| **M3** 3 técnicos | $7,1 M | $25 M | 4,3 veh/día (0,6 %) | 851 | 0,80 | sin cambio | 764 | ~4 |
| **M4** Agendamiento | $8,7 M | $95 M | 5,3 veh/día (0,8 %) | 925* | 0,63 | ~30–45 h | ~925* | ~10 |
| **C** M1 + M3 (+ M2 en eventos) | $17,5 M (+ ~$2,2 M de M2) | $45 M | ~12 veh/día (1,8 %) | 1.064 | 0,64 | ~30–45 h | ~955 | ~11 |

\* Con M1, M2 o M4 por sí solas, el despacho deja de ser el límite y **el taller (~925 veh/día) pasa a ser la primera estación en colapsar**. Por eso conviene combinarlas con M3.

### ¿Valen la pena? Beneficios frente a los costos

| Beneficio | Estimación | Comparación |
|---|---|---|
| **Capturar el crecimiento del mercado** | Sin mejoras, el terminal rompe el nivel de servicio en ~4 años. Cada año de crecimiento (+3 % = ~20 veh/día) aporta 20 × $1,65 M ≈ **$34 M/mes de contribución** | **Un solo año de crecimiento** paga cualquiera de las mejoras, incluida la propuesta recomendada (~$19,7 M/mes) |
| **No perder volumen** | Si el 10 % de los importadores (68 veh/día) se fuera a otro puerto por los atrasos: **−$112 M/mes de contribución** | Basta con retener el 1–2 % del volumen para pagar cualquier mejora |
| **Capital inmovilizado de los clientes** | Hoy, ~$585 M/mes (`resultados_base.md`, sección 4.4). Baja aproximadamente en proporción a los autos que esperan; con el Wq del despacho a la mitad, **~$250–300 M/mes menos** | No es ingreso del terminal, pero es su principal argumento comercial frente a otros puertos |
| **Resiliencia ante eventos** | Un paro de 4 días pasa de ~23 días de recuperación a ~6–10 días; en temporada alta se evita que los autos de diciembre lleguen en enero | Reduce el riesgo de perder clientes en las fechas de más ventas |

**Conclusión preliminar:** todas las mejoras se pagan reteniendo o ganando **menos del 2 % del volumen**, mientras que sin ellas el terminal queda sin holgura en ~4 años. **Se recomienda la propuesta C:** M1 + M3 de forma permanente (~$17,5 M/mes) y M2 activada solo en temporada alta o después de un paro. Da ~11 años de holgura para crecer y reduce la recuperación tras un paro de ~23 a ~4–5 días. La recomendación se confirmará con la simulación (paso 5.2) y el análisis costo-beneficio (paso 5.3).

---

## 4. Mejoras evaluadas y descartadas

| Alternativa | Por qué se descarta |
|---|---|
| **Ampliar el patio** (+2.000 puestos) | Cuesta **~$40 M/mes** solo en arriendo (5 ha × 0,02 UF/m²) más la pavimentación, y **no aumenta la capacidad de salida**: los autos siguen saliendo a ~850 veh/día. Solo serviría como colchón ante eventos (`pruebas_carga.md`, sección 6) |
| **Más inspectores SAG** | El SAG tiene ρ ≈ 0,45; su espera se debe al **bloqueo por patio lleno**, no a falta de inspectores. Además, son funcionarios públicos y no los decide el terminal |
| **Más conductores, inspectores de daños o boxes de lavado** | ρ < 0,45 incluso con λ × 1,5: no están en la ruta crítica |
| **Prioridad a los livianos en el despacho** | Los livianos son el 95 % del flujo, así que darles prioridad casi no cambia la espera media y los pesados esperarían mucho más. Además, en el modelo los autos esperan bloqueados en el patio (el despacho no tiene cola) y CIW libera a los bloqueados en orden FIFO, así que habría que programar un nodo especial para modelarlo |

---

## 5. Simulación realizada (paso 5.2)

El plan original consideraba 10 réplicas por escenario y la sensibilidad de M4. Para limitar el tiempo de cómputo, se ajustó así sin perder validez estadística:

| Escenario | Cambio en `nueva_config` | Réplicas (1 año + 30 días de warm-up) |
|---|---|---|
| Base | — | 10 (semillas 1–10) |
| M1 | `servidores__despacho=10` | 10 |
| M2 | `horario_despacho=(6, 22)` | 5 |
| M3 | `servidores__taller=3` | 5 |
| M4 | `servicio__liv__despacho=("tri", 3, 5, 7)`, `servicio__pes__despacho=("tri", 8, 12, 16)` | 5 |
| C (operación normal) | `servidores__despacho=10`, `servidores__taller=3` | 5 |
| C en eventos | Temporada alta y paro, comparando base, C sin M2 y C con M2 activado (`horario_extendido`) | 3 por escenario, 120 días |
| Pruebas de carga de C | λ × 1,2; 1,4; 1,6 y 1,8 | 3 por nivel, 120 días |

**Cambios respecto del plan:**
- **Números aleatorios comunes** (`rng_llegadas=True`): la semilla *i* trae exactamente los mismos buques en todos los escenarios, así que cada mejora se compara **réplica contra réplica** con la base. Por eso la base se volvió a simular con esta opción (ver sección 6.1).
- **5 réplicas por escenario** en lugar de 10: la validación pareada (cambio relativo ln(mejora/base), prueba t) muestra que todos los indicadores clave ya son significativos (p < 0,05) o tienen un IC ≤ ±10 %, así que más réplicas no cambian las conclusiones. Solo M1 necesitó 10, para acotar su efecto (nulo) sobre el taller.
- **Sensibilidad de M4 (−10 % / −30 %) no simulada:** M4 no forma parte de la propuesta elegida; se simuló solo con el supuesto central (−20 %).


---

## 6. Resultados simulados (paso 5.2)

Resultados: `resultados/mejoras.csv`, `mejoras_validez.csv`, `carga_mejora.csv` y `eventos_mejora_resumen.csv`. Gráficos 11 a 13. Registro de las corridas: `resultados/mejoras.log` y `mejoras_resumen.log`.

### 6.1 ¿Por qué la base de esta sección no coincide con `resultados_base.md`?

| | `resultados_base.md` | Base de las mejoras |
|---|---|---|
| Generador de buques | Único de CIW | **Propio por clase (números aleatorios comunes)** |
| Volumen medio recibido | 621 veh/día | **699 veh/día** (más cerca del real: 679) |
| Wq del despacho | 69 h | **86 h** |
| W del sistema | 8,8 días | **10,9 días** |
| Recuperación tras un paro de 4 días | ~23 días | ~33 días |

**No es una contradicción:** el modelo es el mismo, pero las 10 réplicas recibieron **buques distintos**. Para comparar mejoras se necesita que cada escenario reciba **exactamente los mismos buques** (comparación pareada), así que la base se volvió a simular con un generador propio para los buques. Esa muestra recibió más autos (699 vs. 621 veh/día), y como el sistema es muy sensible al volumen (sección 3 de `resultados_base.md`), sus esperas son mayores. **Todas las comparaciones de esta sección son contra esta base**, nunca contra la de `resultados_base.md`.

La reproducibilidad se verificó entre computadores: la réplica 1 de la base simulada en dos PC distintos dio **los mismos 80 indicadores** (diferencia 0,0).

### 6.2 Mejoras en operación normal (1 año + 30 días de warm-up)

| Escenario | Costo mensual | Wq despacho (h) | ρ despacho | Wq taller (h) | Bloqueados SAG/año | **W sistema (días)** |
|---|---|---|---|---|---|---|
| **Base** | — | 85,8 ± 18,8 | 0,82 | 103 ± 28 | 22.091 | **10,9 ± 2,5** |
| **M1** 10 cuadrillas | $10,4 M | 33,9 ± 6,7 (**−60 %**) | 0,66 | 105 (sin cambio) | 130 | **6,3 ± 0,6** (−39 %) |
| **M2** Despacho 06–22 h | $14,8 M | **23,9 ± 5,3 (−72 %)** | 0,62 | 107 (sin cambio) | 4.522 | **5,8 ± 0,4** (−44 %) |
| **M3** 3 técnicos | $7,1 M | 86,4 (sin cambio) | 0,83 | **19,9 ± 5,1 (−82 %)** | 22.407 | 11,2 (sin cambio) |
| **M4** Agendamiento (−20 %) | $8,7 M (+ $95 M) | 33,6 ± 12,3 (−62 %) | 0,66 | 112 (sin cambio) | 163 | 6,4 ± 1,1 (−41 %) |
| **C** = M1 + M3 | $17,5 M | 35,8 ± 12,5 (−59 %) | 0,66 | **20,6 ± 7,1 (−82 %)** | 170 | **6,5 ± 1,1** (−40 %) |

*Media ± semi-amplitud del IC 95 %. Réplicas: base, M1 y M2: 10; M3, M4 y C: 5. Los cambios porcentuales son el cambio pareado respecto de la base, con la misma semilla y los mismos buques. Todos los indicadores clave son **válidos** (p < 0,05 o IC del cambio ≤ ±10 %; `mejoras_validez.csv`).*

![Comparación de mejoras](../resultados/graficos/11_mejoras_comparacion.png)

**Lectura:**
- **Cada mejora actúa solo sobre su estación:** M1, M2 y M4 no cambian el taller, y M3 no cambia el despacho. El volumen despachado es igual en todos los escenarios (~700 veh/día), porque llegan los mismos autos.
- **M2 es la mejora individual más efectiva en espera** (−72 % en Wq del despacho, W de 5,8 días), porque además de agregar horas **acorta el cierre nocturno**, que es una causa propia de la espera. Pero deja **~4.500 bloqueos del SAG al año** (M1: 130): con 8 cuadrillas atiende menos autos por hora en los peaks, y el patio igual se llena. También es la más cara ($14,8 M/mes) y depende de que los transportistas operen de 06:00 a 22:00.
- **M4 rinde casi igual que M1** a menor costo mensual, pero requiere $95 M de inversión y su efecto (−20 % en el tiempo de carga) es un **supuesto no validado**.
- **M3 por sí sola no mejora el tiempo total**, porque el taller solo atiende al ~3 % de los autos; pero reduce su espera de ~4 días a menos de 1.
- **C combina ambos efectos:** espera por camión −59 % y espera en taller −82 %. Su W (6,5 días) es igual al de M1 dentro del IC.
- **Precisión:** algunos cambios son significativos pero amplios. Por ejemplo, el Wq del SAG con C baja entre 30 % y 86 % (IC 95 %); conviene presentarlos como rango.

### 6.3 Pruebas de carga de la propuesta C (3 réplicas × 120 días por nivel)

| | Base | Propuesta C |
|---|---|---|
| Capacidad del despacho (teórica / simulada) | 851 / 847 veh/día | **1.063 / 1.076 veh/día** |
| λ máximo con Wq despacho ≤ 72 h | 764 veh/día | **~1.011 veh/día** |
| Años de holgura con un crecimiento del 3 % anual | ~4 | **~13** (1,03ⁿ = 1.011 / 679) |

![Carga de C](../resultados/graficos/12_carga_mejora.png)

> El límite de ~1.011 veh/día se obtuvo interpolando dos niveles con 3 réplicas cada uno; es una **aproximación** (en la base, la dispersión entre réplicas fue alta).

### 6.4 Eventos especiales con la propuesta C (3 réplicas × 120 días, mismos buques)

| Indicador | Base | C | **C + M2 flexible** |
|---|---|---|---|
| **Temporada alta** (30 días, λ × 1,5): días en el terminal de los autos del evento | 12,3 | 7,0 | **5,6** |
| Temporada alta: horas con el patio lleno | 650 | 52 | **22** |
| Temporada alta: días para volver a la normalidad | 32 | 9 | 9 |
| **Paro de camioneros** (4 días): días en el terminal de los autos del evento | 15,6 | 10,9 | **8,8** |
| Paro: horas con el patio lleno | 314 | 103 | **61** |
| Paro: días para volver a la normalidad | 33 | 22 | **9** |

![Eventos con mejoras](../resultados/graficos/13_eventos_mejora.png)

**Lectura:** la propuesta C reduce a la mitad el impacto de los eventos, y **activar M2 solo durante el evento** (06:00–22:00 durante la temporada alta o los 10 días posteriores a un paro) baja la recuperación tras un paro de **33 a 9 días**. Esto respalda usar M2 como medida flexible y no permanente.

### 6.5 Conclusión del paso 5.2

La simulación **confirma las estimaciones de la sección 2**: mejorar el despacho reduce la espera por camión entre 60 % y 72 % y el tiempo total en el terminal en ~40 %, y el tercer técnico elimina la espera del taller. La **propuesta C** (M1 + M3 permanentes y M2 en eventos) resuelve ambos cuellos de botella, eleva el límite de servicio de 764 a ~1.011 veh/día y reduce la recuperación tras un paro de 33 a 9 días.

**Alternativa a evaluar en el paso 5.3 (costo-beneficio):** M2 como medida **permanente** dio la menor espera (W = 5,8 días), pero cuesta más, depende de los transportistas y deja más bloqueos del SAG en los peaks.
