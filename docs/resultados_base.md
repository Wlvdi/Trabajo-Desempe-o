# Resultados del escenario base

**Simulación:** `codigo/simular.py`, **10 réplicas × 1 año** (395 días con 30 de warm-up), semillas 1–10.
Resultados: `resultados/base_1anio.csv` (resumen con IC 95 %) y `resultados/base_1anio_replicas.csv` (cada réplica).
**Cálculo analítico:** `codigo/analitico.py` (M/M/s por estación), en `resultados/analitico.csv`.
**Gráficos:** `codigo/graficos_base.py` → `resultados/graficos/`.

> **Corrección del modelo (versión actual).** En la primera versión, el vehículo que terminaba su estadía en el patio **liberaba su estacionamiento** al pasar a la cola del despacho. En la realidad el auto **sigue estacionado** hasta que una cuadrilla lo sube al camión. La serie de tiempo mostró que, sumando esos autos, el patio real superaba los 8.000 puestos el 4,3 % del tiempo sin que el modelo lo registrara. Se corrigió: el despacho no tiene cola y **el auto espera bloqueado en su estacionamiento**. Así el patio se llena de verdad y bloquea al SAG. Para reportar, la espera por camión se atribuye al despacho (Wq del despacho) y el W del patio es solo la estadía.
>
> Se usa 1 año en lugar de 120 días porque reduce la semi-amplitud de los intervalos a menos de la mitad (por ejemplo, ρ del despacho de ±0,13 a ±0,05).

---

## 1. Comparación simulación vs. cálculo analítico (paso 3.3)

| Estación | ρ analítico | ρ simulado | Wq analítico (h) | **Wq simulado (h)** | Sim / analítico | Lq analítico | **Lq simulado** |
|---|---|---|---|---|---|---|---|
| Descarga Ro-Ro | 0,259 | 0,240 ± 0,015 | ≈ 0 | **19,2 ± 1,4** | ∞ | 0,0 | **505** |
| Inspección de daños | 0,323 | 0,299 ± 0,019 | 0,0001 | **7,5 ± 0,7** | ~80.000× | 0,003 | **197** |
| Taller | 0,733 | 0,679 ± 0,038 | 1,9 | **81,4 ± 19,1** | 43× | 1,7 | **68** |
| Control SAG | 0,455 | 0,426 ± 0,023 | 0,005 | **38,6 ± 26,9** | ~7.200× | 0,16 | **1.109** |
| Lavado | 0,416 | 0,392 ± 0,021 | 0,13 | **1,27 ± 0,19** | 10× | 0,18 | **1,6** |
| Patio (estadía) | 0,255 | 0,234 ± 0,016 | 0 | **0** | — | 0 | **0** |
| Despacho madrina | 0,799 | 0,733 ± 0,050 | 0,03 | **69,0 ± 15,3** | ~2.200× | 1,8 | **1.832** |
| **Sistema completo** | — | — | — | **W = 211 ± 44 h** (≈ 8,8 días) | | | |

**Conclusión principal:**
- **La utilización (ρ) coincide.** Depende solo de las tasas medias, y las fórmulas las calculan bien.
- **Las esperas y las colas no coinciden en absoluto.** El modelo analítico las subestima entre **10 y 80.000 veces**. Con M/M/s se concluiría que casi no hay colas; la simulación muestra que un vehículo pasa **~9 días** en el terminal.

### 1.1 ¿Por qué ocurren las diferencias? Supuestos de M/M/s que no se cumplen

| # | Supuesto de M/M/s | Realidad del terminal | Efecto | Estaciones |
|---|---|---|---|---|
| 1 | **Llegadas de a una (Poisson)** | Llegan **lotes de 1.000 a 6.350 autos** por buque | Es la causa dominante. Al llegar un buque se forma de golpe una cola de miles de autos, aunque ρ medio sea bajo (descarga: ρ = 0,24 y Wq ≈ 19 h) | Descarga, inspección |
| 2 | **Estado estacionario** | El sistema alterna picos (buque) y valles (~4 días sin buques) | Las esperas promedio las dominan los picos; M/M/s solo describe un promedio "suave" que nunca ocurre | Todas |
| 3 | **Estaciones independientes con entrada Poisson** (Burke) | La salida de la descarga (~115 autos/h en ráfaga) es la entrada de la inspección (~90 autos/h de capacidad) | Las ráfagas se **propagan** por la red | Inspección, SAG |
| 4 | **Capacidad infinita, sin bloqueo** | El patio tiene 8.000 puestos y los autos que esperan camión ocupan espacio | Cuando el patio se llena, **el SAG queda bloqueado** y su Wq sube de ~8 h a ~39 h. M/M/s (y M/M/1/k) no modela bloqueo entre estaciones | SAG |
| 5 | **Servidores disponibles 24 h** | El despacho opera de 08:00 a 20:00 | Los autos que terminan su estadía de noche esperan hasta las 08:00 | Despacho |
| 6 | **Llegadas suaves al despacho** | El patio "devuelve" el lote del buque ~3 días después: un buque de 6.000 autos genera 1–2 días de demanda concentrada, frente a ~909 autos/día de capacidad | Se acumulan **varios días de atraso** en el despacho | Despacho |
| 7 | **Servicio exponencial** | Triangular (baja variabilidad) y lognormal (cola larga) | La lognormal del taller produce reparaciones muy largas que ocupan a 1 de los 2 técnicos | Taller |
| 8 | **Volumen constante** | El volumen anual varía entre réplicas (529 a 687 veh/día) | Con ρ alto (despacho, taller), un año con más buques dispara la espera de forma **no lineal** (sección 3) | Despacho, taller |

**La única estación donde el analítico acierta es el patio en estadía** (W = 72 h vs. 71,8 h simulado): es una estadía pura (M/M/∞), donde el tiempo es igual al servicio, sin importar cómo lleguen los autos.

---

## 2. Verificación de coherencia del modelo

### 2.1 Ley de Little (L = λ·W)

Réplica por réplica, con λ = throughput / 24 h:

| Estación | L simulado | λ·W | Diferencia |
|---|---|---|---|
| Descarga | 512,6 | 512,0 | 0,1 % |
| Inspección de daños | 199,2 | 199,1 | 0,1 % |
| Taller | 69,4 | 69,2 | 0,3 % |
| Control SAG | 1.110,1 | 1.109,9 | 0,0 % |
| Lavado | 2,4 | 2,4 | 0,2 % |
| Patio (estadía) | 1.871,6 | 1.851,5 | 1,1 % |
| Despacho | 1.834,6 | 1.827,8 | 0,4 % |
| Sistema | 5.600,0 | 5.573,5 | 0,5 % |

✅ **Little se cumple en todas las estaciones (error ≤ 1,1 %).** L (promedio en el tiempo) y W (promedio por vehículo) se miden de forma independiente, así que su coincidencia valida los indicadores.

### 2.2 Conservación del flujo y ruteo

| Verificación | Esperado | Simulado | ✔ |
|---|---|---|---|
| Lo que entra ≈ lo que sale | Igual | 627,3 → 620,8 veh/día (la diferencia son autos aún dentro al cerrar) | ✅ |
| Fracción al taller | 0,95 × 3 % + 0,05 × 6 % = **3,15 %** | **3,14 %** | ✅ |
| Visitas al SAG por vehículo (con re-inspecciones) | 0,95/0,96 + 0,05/0,85 = **1,048** | **1,046** | ✅ |
| Fracción a lavado | **4,84 %** | **4,89 %** | ✅ |

### 2.3 Utilización vs. analítico

Escalando ρ analítico por el volumen simulado (621 / 679):

| Estación | Descarga | Inspección | Taller | SAG | Lavado | Patio | Despacho |
|---|---|---|---|---|---|---|---|
| ρ analítico escalado | 0,237 | 0,296 | 0,670 | 0,416 | 0,380 | 0,233 | 0,730 |
| ρ simulado | 0,240 | 0,299 | 0,679 | 0,426 | 0,392 | 0,234 | 0,733 |

✅ **Coinciden con error < 3 %**: tiempos de servicio, servidores y ruteo están bien implementados.

### 2.4 Otras verificaciones

| Verificación | Resultado | ✔ |
|---|---|---|
| Estadía en patio = parámetro (72 h) | 71,77 ± 0,08 h | ✅ |
| El patio nunca supera su capacidad | Máximo 8.000 (antes de la corrección llegaba a ~12.000) | ✅ |
| El despacho solo carga entre 08:00 y 20:00 | 0 despachos fuera de horario | ✅ |
| Volumen vs. dato real (679 veh/día) | 621 ± 45. Estas 10 semillas recibieron menos buques que el promedio (entrada media 627 veh/día). Con 10 réplicas el número de buques por año varía bastante (Poisson) | ⚠️ ver nota |
| Cuello de botella vs. realidad | El retiro en camiones (despacho) es el cuello de botella, igual que lo reporta la industria | ✅ |
| Optimizaciones del código vs. CIW original | Registros idénticos con la misma semilla (con y sin bloqueo) | ✅ |

> **Nota metodológica:** CIW usa un único generador de números aleatorios. Si el modelo cambia (por ejemplo, la corrección del patio), el orden de los eventos cambia y la misma semilla ya no produce exactamente los mismos buques. Al comparar escenarios (Etapa 5) se compararán intervalos de confianza, no réplica contra réplica.

---

## 3. Comportamiento no lineal: el sistema está cerca de su límite

Cada réplica simula un año con distinto número y tamaño de buques. Ordenadas por volumen:

| Volumen (veh/día) | 529 | 533 | 571 | 584 | 621 | 649 | 664 | 684 | 686 | **687** |
|---|---|---|---|---|---|---|---|---|---|---|
| ρ despacho | 0,63 | 0,63 | 0,67 | 0,70 | 0,74 | 0,77 | 0,78 | 0,81 | 0,80 | **0,80** |
| Wq despacho (h) | 66 | 46 | 54 | 37 | 55 | 72 | 81 | 95 | 83 | **102** |
| Wq taller (h) | 78 | 51 | 83 | 50 | 62 | 75 | 84 | 113 | 81 | **137** |
| Autos bloqueados en el SAG al año | 10.703 | 1.781 | 8.213 | 799 | 8.859 | 13.260 | 16.918 | 21.562 | 19.743 | **30.253** |
| Ocupación física media del patio | 3.107 | 2.623 | 3.102 | 2.644 | 3.249 | 3.951 | 4.242 | 4.756 | 4.423 | **4.936** |

- Con el **volumen real (~680 veh/día)**, el despacho pasa a ρ ≈ 0,80, la espera por camión sube a ~100 h y **los bloqueos se triplican** respecto de un año con 620 veh/día.
- Con el mismo volumen, la espera varía según **cómo se agrupan los buques**: dos buques grandes seguidos llenan el patio por días.
- Por eso el IC de Wq del despacho, del taller y del SAG sigue siendo ancho aun con 1 año: **es una característica del sistema, no un problema de la simulación**.

---

## 4. Interpretación de los indicadores en el proceso real (paso 3.4)

### 4.1 Qué significa cada indicador

| Indicador | Para el **cliente** (importador, naviera) | Para el **negocio** (terminal) |
|---|---|---|
| **W del sistema** = 211 h (8,8 días) | Tiempo desde que el auto baja del buque hasta que sale en camión. Del total, **solo ~75 h son necesarias** (descarga, inspecciones y 72 h de trámites); **~136 h (5,7 días) son espera**. El concesionario recibe el auto casi una semana más tarde | Plazo de entrega comprometido; es el indicador que miran los importadores para elegir puerto |
| **Wq de descarga** = 19 h | **El buque permanece ~19 h más en el muelle** esperando que se bajen sus autos (un buque de 6.000 autos tarda ~2,2 días) | Una nave atracada ocupa el sitio. Más tiempo de buque = menos recaladas posibles y riesgo de que la naviera prefiera otro puerto |
| **Wq del despacho** = 69 h | El auto ya está listo (trámites hechos), pero **espera ~3 días un camión** | Es tiempo **atribuible al terminal**: difícilmente se puede cobrar almacenaje por esos días, y genera reclamos |
| **Wq del taller** = 81 h | Un auto con daño leve espera **~3,4 días** para ser reparado (la reparación dura 1,5 h) | Atraso en ~3 % de las entregas; reclamos al seguro y al importador |
| **Wq del SAG** = 39 h | Espera antes de la revisión fitosanitaria, **causada por el patio lleno** (el SAG no puede soltar autos) | Síntoma, no causa: el problema está aguas abajo (despacho) |
| **L del sistema** = 5.600 autos | En promedio hay 5.600 autos de clientes dentro del terminal | Inventario ajeno en custodia (seguro, riesgo de daño) |
| **Lq del despacho** = 1.832 autos | 1.832 autos listos esperando camión en todo momento | **Ocupan ~23 % del patio** sin generar ingreso adicional |
| **Ocupación física del patio** = 3.703 (46 %) | — | En promedio sobra espacio, pero en los peaks **se llena** (réplica 1: lleno ~10 % del tiempo) y bloquea al SAG ~13.300 veces al año |
| **ρ del despacho** = 0,73 (0,80 con volumen real) | — | **Cuello de botella:** es la estación más cargada y la que controla la salida de todo el sistema |
| **ρ de la descarga** = 0,24 | — | Parece baja, pero **no es ineficiencia**: los conductores son eventuales y se pagan solo cuando hay buque (ver análisis económico) |
| **ρ del taller** = 0,68 | — | Con solo 2 técnicos, la variabilidad de las reparaciones genera esperas de días |

### 4.2 Cuello de botella: el despacho

![Tiempo por estación](../resultados/graficos/01_tiempo_por_estacion.png)

![Utilización](../resultados/graficos/02_utilizacion.png)

**El despacho es el cuello de botella** por tres razones que se ven en los gráficos:

1. **Mayor utilización** (ρ = 0,73; 0,80 con el volumen real) y **mayor espera de los vehículos listos** (69 h).
2. **Su efecto se propaga hacia atrás:** los autos que esperan camión ocupan el patio → el patio se llena en los peaks → el SAG queda bloqueado (su espera sube de ~8 h a ~39 h) → los autos se acumulan en la explanada de inspección.
3. **Opera solo 12 h al día:** de noche no sale ningún auto, pero los buques se siguen descargando 24 h.

![Colas en el tiempo](../resultados/graficos/04_colas_en_el_tiempo.png)

Cada buque genera **dos olas**: primero en la descarga (picos azules de hasta ~8.000 autos esperando bajar) y, ~3 días después, en el despacho (ola naranja de hasta ~5.500 autos esperando camión, que tarda semanas en vaciarse si llegan buques seguidos).

![Ocupación del patio](../resultados/graficos/05_ocupacion_patio.png)

En la réplica 1 el patio **se llena por completo** en varios peaks (por ejemplo, días 10–20 y ~330–365). En el último tramo quedan ~2.600 autos en trámites y **~5.400 esperando camión**: el patio está bloqueado por autos listos que no tienen cómo salir.

El **taller** es el segundo punto crítico (ρ = 0,68, Wq ≈ 81 h), pero afecta solo al ~3 % de los autos.

### 4.3 Sensibilidad al volumen

![Espera vs. volumen](../resultados/graficos/03_espera_vs_volumen.png)

La espera crece mucho más que proporcionalmente con el volumen: pasar de ~620 a ~687 veh/día (+11 %) casi **duplica la espera por camión** (55 h → 102 h) y **triplica los bloqueos**. El mercado proyecta un crecimiento de ~3 % anual en ventas de autos (ANAC/Forecast, 2026), así que **el terminal no tiene holgura para crecer** sin una mejora en el despacho.

### 4.4 Impacto en los ingresos

Base del análisis económico (`docs/parametros.md`, sección 10): ingreso promedio de **$64.046 por vehículo** y **$1.323,6 M/mes** con 679 veh/día.

| Efecto del cuello de botella | Estimación | Impacto |
|---|---|---|
| **Almacenaje no cobrable** | Los ~69 h (2,9 días) de espera por camión son responsabilidad del terminal. Si se cobraran a US$ 8/día serían 679 × 2,9 × 8 × 950 ≈ **$15 M/día ≈ $450 M/mes**, pero el importador no los pagaría (el auto está listo y el terminal no lo entrega) | Ingreso potencial que **no se puede capturar** y fuente de conflicto comercial |
| **Costo para los clientes** (capital inmovilizado) | ~3.700 autos esperando en promedio (Lq del sistema) × US$ 20.000 por auto (supuesto de valor CIF) = **US$ 74 M detenidos**. Con un costo de capital del 10 % anual: **US$ 7,4 M/año ≈ $585 M/mes** | Equivale a **~44 % de los ingresos mensuales del terminal**. Es un costo que los importadores perciben y que pone en riesgo el volumen |
| **Riesgo de perder volumen** | Si el 10 % del volumen se fuera a otro puerto: 68 veh/día × $64.046 × 30 | **−$130 M/mes** de ingreso; además el punto de equilibrio es el 61,5 % del volumen, así que una pérdida grande compromete la rentabilidad |
| **Buque en muelle** | ~19 h promedio esperando descarga; con buques grandes (6.000 autos), más de 2 días | Menos capacidad de recalar buques; con patio lleno, la descarga se frena aún más |
| **Crecimiento no capturable** | +3 % de volumen anual llevaría el despacho de ρ ≈ 0,80 a ≈ 0,83 con esperas y bloqueos aún mayores | El terminal no puede aceptar más carga sin mejorar el despacho |

**Contraste con el costo de una mejora:** una cuadrilla de despacho adicional cuesta ≈ **$5,0 M/mes** (2 personas × 2,1 FTE × $1,2 M). Extender el despacho a 24 h o agregar cuadrillas tiene un costo pequeño frente a los efectos anteriores. Esto se evalúa en la **Etapa 5 (mejoras)**.

---

## 5. Conclusiones

1. **El modelo es coherente:** cumple la ley de Little, conserva el flujo, reproduce las probabilidades de ruteo, la utilización teórica y la capacidad física del patio.
2. **Las fórmulas del ramo no sirven para este sistema:** aciertan en ρ, pero subestiman las esperas en órdenes de magnitud por las llegadas en lote, el bloqueo del patio, el horario del despacho y la propagación de ráfagas por la red.
3. **Cuello de botella: el despacho** (ρ = 0,73–0,80, ~3 días de espera por camión, ~1.800 autos ocupando el patio). Su efecto se propaga hacia atrás y bloquea al SAG ~13.000 veces al año.
4. **Un vehículo pasa ~8,8 días en el terminal, de los cuales ~5,7 son espera.**
5. **El sistema no tiene holgura:** un año con +11 % de volumen duplica las esperas y triplica los bloqueos.
6. **Impacto económico:** el atraso le cuesta a los clientes del orden de **$585 M/mes** en capital inmovilizado (≈ 44 % de los ingresos del terminal) y pone en riesgo el volumen, mientras que una cuadrilla adicional de despacho cuesta ~$5 M/mes.
