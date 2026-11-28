# Parámetros de entrada – Terminal de vehículos importados

Unidad de tiempo del modelo: **horas**. Los tiempos de servicio se expresan en minutos en las tablas para facilitar la lectura y se convierten a horas en el código (÷ 60).

---

## 1. Datos reales de referencia

| Dato | Valor | Fuente |
|---|---|---|
| Vehículos descargados al año en el principal terminal de vehículos del país, 2025 | **≈ 248.000** (2024: 235.822; 2023: 227.601) | [El Dínamo, dic. 2025](https://www.eldinamo.cl/economia/dinero/2025/12/12/dp-world-san-antonio-recibe-la-mayor-descarga-de-vehiculos-en-la-historia-de-chile/) |
| Ventas de livianos y medianos nuevos en Chile, 2025 | **310.598** | [ANAC vía Diario Estrategia](https://www.diarioestrategia.cl/texto-diario/mostrar/5760985/anac-ano-2025-cierra-310-mil-autos-nuevos-vendidos) |
| Ventas de camiones nuevos, 2025 | **14.394** | Misma fuente |
| Descarga récord en un buque (M/N Morning Lily) | **6.338** vehículos | [El Dínamo](https://www.eldinamo.cl/economia/dinero/2025/12/12/dp-world-san-antonio-recibe-la-mayor-descarga-de-vehiculos-en-la-historia-de-chile/) |
| Otros buques en 2025 | 5.633 (Theben), 1.918 (BYD) | [Mundo Marítimo](https://mundomaritimo.cl/noticias/ian-taylor-coordina-desembarque-de-mas-de-5600-vehiculos-desde-el-car-carrier-theben-en-el-puerto-de-san-antonio) |
| Capacidad de descarga del terminal | **2.500–3.000 vehículos en 3 turnos** (≈ 105–125/h) | [Mundo Marítimo](https://mundomaritimo.cl/noticias/friend/41275) |
| Rendimiento de descarga en otro terminal Ro-Ro (Contecar) | 110–140 vehículos/h | [El Heraldo](https://www.elheraldo.co/economia/contecar-mueve-30-de-carga-de-vehiculos-en-el-pais-258797) |
| Retiro de autos en camiones | **≈ 1.200 por día** en operación normal (1.200–1.500 en contingencia); el retiro es el cuello de botella | [Mundo Marítimo](https://mundomaritimo.cl/noticias/friend/41275) |

---

## 2. Llegadas (λ)

### 2.1 Tasa media de llegada

$$\lambda = \frac{248.000 \text{ vehículos/año}}{8.760 \text{ h/año}} = \mathbf{28{,}3 \text{ vehículos/h}} \approx 679 \text{ vehículos/día}$$

### 2.2 Mezcla de clases

- Camiones: 14.394 / (310.598 + 14.394) ≈ 4,4 %. Sumando buses y maquinaria se aproxima a **5 % pesados** y **95 % livianos**.

### 2.3 Llegadas por buque (en lote)

Los autos **no llegan uno a uno**: llegan cuando recala un buque. Se modela:

**Tamaño del lote (vehículos por buque)**, con distribución discreta (`Pmf`) construida a partir de los buques reportados (de ~1.900 a 6.338):

| Livianos por buque | 1.000 | 2.000 | 3.000 | 4.500 | 6.000 |
|---|---|---|---|---|---|
| Probabilidad | 0,20 | 0,30 | 0,25 | 0,15 | 0,10 |

$E[\text{livianos}] = 1.000(0{,}2) + 2.000(0{,}3) + 3.000(0{,}25) + 4.500(0{,}15) + 6.000(0{,}1) = \mathbf{2.825}$

| Pesados por buque | 50 | 100 | 150 | 250 | 350 |
|---|---|---|---|---|---|
| Probabilidad | 0,20 | 0,30 | 0,25 | 0,15 | 0,10 |

$E[\text{pesados}] = \mathbf{150}$ → total medio por buque = **2.975 vehículos** (5 % pesados ✔).

**Tiempo entre buques:**

$$\text{Buques/año} = \frac{248.000}{2.975} = 83{,}4 \quad\Rightarrow\quad \text{tiempo medio entre buques} = \frac{8.760}{83{,}4} = \mathbf{105{,}1 \text{ h}} \;(\approx 4{,}4 \text{ días})$$

Distribución: **Exponencial** con media 105,1 h. Supuesto: los itinerarios de las navieras sufren atrasos frecuentes (clima, congestión en otros puertos), por lo que la llegada efectiva de buques se aproxima como un proceso de Poisson, supuesto habitual en modelos portuarios.

| Clase | Tasa de buques | Lote medio | λ resultante |
|---|---|---|---|
| Livianos | 1/105,1 por h | 2.825 | **26,88 veh/h** |
| Pesados | 1/105,1 por h | 150 | **1,43 veh/h** |
| **Total** | | | **28,31 veh/h** ✔ |

### 2.4 ¿Varía según la franja horaria?

- **Las llegadas no dependen de la hora:** el puerto opera 24/7 y un buque puede atracar a cualquier hora. La variabilidad está en el **tamaño del lote** y el **tiempo entre buques**.
- **Lo que sí depende de la hora es el despacho**, que opera solo de 08:00 a 20:00 (sección 4).
- **Variación estacional:** las ventas suben antes de diciembre y de las vacaciones. No se incluye en el escenario base; se usará en las **pruebas de carga** (Etapa 4) aumentando el tamaño de los lotes o la frecuencia de buques.

---

## 3. Tiempos de servicio (μ) y servidores (s)

### 3.1 Distribuciones usadas

- **Triangular (a, m, b):** para tareas manuales repetitivas con un mínimo, un valor típico y un máximo conocidos. Media = (a + m + b) / 3.
- **Lognormal (μ_LN, σ):** para tiempos con cola larga a la derecha (reparaciones, estadía en patio). En CIW los parámetros corresponden a la normal subyacente:
  $\mu_{LN} = \ln(\text{media}) - \sigma^2/2$

### 3.2 Tabla de parámetros por estación

| Nodo | Estación | s | Livianos | Pesados | Justificación |
|---|---|---|---|---|---|
| 1 | Descarga Ro-Ro | **30** conductores | Tri(10, 15, 22) min → media 15,7 min | Tri(20, 30, 45) min → media 31,7 min | Ciclo de un conductor: bajar el auto del buque al patio de pre-inspección (~6–8 min) y volver en furgón (~5 min) más esperas. Con s = 30: 30 × 60 / 15,7 = **115 autos/h**, dentro del rango real de 105–125/h. Los pesados son más lentos por tamaño y amarras. |
| 2 | Inspección de daños | **8** inspectores | Tri(4, 5, 7) min → 5,3 min | Tri(6, 8, 11) min → 8,3 min | Recorrido visual de la carrocería, foto y lectura de VIN con terminal portátil. |
| 3 | Taller reparación menor | **2** técnicos | Lognormal, media 1,5 h (μ = 0,2255; σ = 0,6) | Lognormal, media 3,0 h (μ = 0,9186; σ = 0,6) | Desabollado sin pintura o retoque: la mayoría tarda ~1 h, pero algunos casos tardan 4–5 h (cola larga → lognormal). |
| 4 | Control SAG | **3** inspectores | Tri(1,5, 2, 3) min → 2,2 min | Tri(8, 12, 18) min → 12,7 min | En autos nuevos el control es visual rápido (ruedas, bajos). Los pesados y la maquinaria traen más tierra y se revisan con más detalle. |
| 5 | Lavado / desinfección | **2** boxes | Tri(20, 30, 40) min → 30 min | Tri(45, 60, 90) min → 65 min | Lavado a presión de bajos y ruedas, más secado. |
| 6 | Patio (estadía) | **K = 8.000** | Lognormal, media 72 h (μ = 4,1517; σ = 0,5) | Igual | Tiempo para que el importador tramite la DIN, pague aranceles y programe el retiro (~3 días). La capacidad se fija para que quepa el buque récord (6.338) sumado a la ocupación media (~2.040). |
| 7 | Despacho en madrina | **8** cuadrillas (08:00–20:00) | Tri(4, 6, 9) min → 6,3 min | Tri(10, 15, 20) min → 15 min | Subir el auto a la rampa y trincarlo. Capacidad ≈ 8 × 60 / 6,3 × 12 h ≈ **909 autos/día**, frente al retiro real de ≈ 1.200/día en 24 h. |

### 3.3 Probabilidades de ruteo

| Ruteo | Livianos | Pesados | Justificación |
|---|---|---|---|
| Inspección → Taller (daño) | **3 %** | **6 %** | Supuesto conservador: incluye daños de transporte y detalles de pintura detectados en la tarja; los pesados se dañan más por su manipulación. |
| SAG → Lavado | **4 %** | **15 %** | Los autos nuevos llegan limpios; la maquinaria y los camiones con tierra en el chasis son observados con más frecuencia. |
| Lavado → SAG (re-inspección) | 100 % | 100 % | Tras el lavado, el SAG debe volver a revisar. |

---

## 4. Horario de funcionamiento

| Estación | Horario | Justificación |
|---|---|---|
| Descarga, inspección, taller, SAG, lavado, patio | **24/7 (3 turnos)** | El terminal opera en 3 turnos para liberar el muelle lo antes posible, porque cada hora de buque atracado cuesta. |
| Despacho en madrina | **08:00–20:00** | Los camiones de transporte operan de día y los concesionarios reciben en horario hábil. En CIW: `ciw.Schedule(numbers_of_servers=[0, 8, 0], shift_end_dates=[8, 20, 24])`. |

---

## 5. Verificación de estabilidad (ρ < 1)

Carga media en erlangs = Σ (λ de visitas × tiempo medio de servicio). En el SAG se incluyen las re-visitas: λ_visitas = λ / (1 − p_lavado).

| Estación | Carga (erlangs) | s | **ρ medio** | Comentario |
|---|---|---|---|---|
| Descarga | 7,77 | 30 | **0,26** | ρ es bajo en promedio, pero **cercano a 1 mientras hay un buque**: el resto del tiempo los conductores no tienen autos |
| Inspección | 2,59 | 8 | **0,32** | Durante la descarga llegan ~115/h y la capacidad es de ~90/h, así que se forma cola en ráfagas |
| Taller | 1,47 | 2 | **0,73** | Alto: candidato a mejora |
| SAG | 1,37 | 3 | **0,46** | |
| Lavado | 0,83 | 2 | **0,42** | |
| Patio | 2.038 | 8.000 | **0,25** | Ocupación media ≈ 2.040 autos (Little: L = λ·W = 28,3 × 72) |
| Despacho | 6,39 | 8 | **0,80** (sobre las 12 h abiertas) | **Cuello de botella**, coherente con lo que reporta el terminal real |

Todas las estaciones tienen ρ < 1, así que el sistema es estable en promedio. Las colas se forman por las **ráfagas** de llegada y por el **horario** del despacho, efectos que las fórmulas M/M/s no capturan.

---

## 6. Parámetros de simulación

| Parámetro | Valor | Justificación |
|---|---|---|
| **Tiempo de simulación T** | **120 días = 2.880 h** | Con ~1 buque cada 4,4 días se observan ~27 buques por réplica, incluidos buques grandes (6.000), que tienen probabilidad 0,10. |
| **Warm-up** | **30 días = 720 h** | El sistema parte vacío y el patio tarda varios ciclos de buque (~7) en llegar a su ocupación típica. Se descartan los vehículos que **llegan** antes de las 720 h. |
| **Réplicas** | **10** (piloto) | Con 10 réplicas se estima el intervalo de confianza del 95 % de cada indicador. Si la semi-amplitud h₀ es mayor que el 5 % de la media, se recalcula: n = n₀ · (h₀ / h)². |
| **Semillas** | 1 a 10 (`ciw.seed(i)`) | Reproducibilidad, y uso de las mismas semillas en el escenario base y en las mejoras (números aleatorios comunes, para una comparación justa). |

**Costo computacional:** el patio con 8.000 servidores hace lenta la simulación (60 días ≈ 2,3 min). Para 120 días × 10 réplicas (~45 min en serie) conviene ejecutar las réplicas **en paralelo** con `multiprocessing`.

---

## 7. Validación preliminar (prueba de 60 días, semilla 2, warm-up 15 días)

| Indicador | Simulado | Real / esperado |
|---|---|---|
| Vehículos despachados por día | **693** | 679 (248.000 / 365) ✔ |
| Bloqueos por patio lleno | 0 | Esperado en la carga base |
| Wq medio en la cola de descarga | 20 h | Un buque de 6.000 autos toma ~2,2 días en descargarse, coherente con los 2.500–3.000 autos/día reales |
| Estación con mayor Wq | Despacho (40 h) y taller (37 h) | Coherente con el reporte real de que el retiro es el cuello de botella |

---

## 8. Resumen de parámetros para CIW

```python
# Unidades: horas
LLEGADA_BUQUES   = Exponential(1/105.1)                                   # ambas clases
LOTE_LIVIANOS    = Pmf([1000, 2000, 3000, 4500, 6000], [.2, .3, .25, .15, .1])
LOTE_PESADOS     = Pmf([50, 100, 150, 250, 350],      [.2, .3, .25, .15, .1])
SERVIDORES       = [30, 8, 2, 3, 2, 8000, Schedule([0, 8, 0], [8, 20, 24])]
CAPACIDAD_COLA   = [inf, inf, inf, inf, inf, 0, inf]
P_DANO           = {'liv': 0.03, 'pes': 0.06}
P_LAVADO         = {'liv': 0.04, 'pes': 0.15}
T, WARMUP, REPLICAS = 2880, 720, 10
```

---

## 9. Supuestos y limitaciones de los parámetros

- Los tiempos de servicio son **supuestos razonados** a partir de la descripción de cada tarea y se calibraron con los datos agregados reales (descarga de 115/h y despacho de ~680/día). Idealmente se validarían con datos del terminal.
- Los lotes de livianos y de pesados llegan como **dos flujos independientes** con la misma tasa de buques (simplificación de CIW: cada clase tiene su propio proceso de llegada).
- Las probabilidades de daño y de lavado son supuestos; se incluirán en el **análisis de sensibilidad** de la Etapa 4.
- La parte económica (tarifas, sueldos y costos) se define en el paso 2.2.

---

## 10. Análisis económico

### 10.1 Supuestos base

| Supuesto | Valor | Justificación |
|---|---|---|
| Tipo de cambio | **USD 1 = CLP 950** | Valor de referencia; actualizar al momento de presentar |
| UF | **CLP 40.000** | Valor de referencia |
| Volumen | 248.000 veh/año → **20.667 veh/mes**, **679 veh/día** | Igual al λ del modelo (sección 2) |
| Mezcla | 95 % livianos, 5 % pesados | Sección 2.2 |
| Jornada 24/7 | **4,2 trabajadores (FTE) por puesto** | 168 h/semana ÷ 42 h (jornada legal vigente en 2026; la Ley 40 horas llega a 40 h en 2028) = 4,0, más ~5 % por vacaciones y licencias = 4,2 |
| Jornada de 12 h × 7 días | **2,1 FTE por puesto** | 84 h/semana ÷ 42 h = 2,0, más ~5 % = 2,1 |
| Costo empresa | Sueldo bruto + ~20–25 % (cotizaciones del empleador, seguro de cesantía, mutual, gratificación) | Ya incluido en los valores de la tabla 10.3 |

> **Nota:** no se encontraron tarifas públicas de servicios a vehículos Ro-Ro en terminales chilenos; los tarifarios públicos revisados (por ejemplo, DP World Lirquén) no detallan vehículos. Por eso **las tarifas son un supuesto razonado**, calibrado para que el margen sea comparable al de un operador portuario real (sección 10.6).

### 10.2 Ingresos (precio promedio por vehículo)

| Concepto | Tarifa | Frecuencia | **Ingreso medio por vehículo** |
|---|---|---|---|
| Servicio integral (descarga, tarja, 3 días de patio libres, carga en madrina) | US$ 50 liviano / US$ 130 pesado | 100 % | 0,95 × 50 + 0,05 × 130 = US$ 54 → **$51.300** |
| Almacenaje extra (después de 3 días) | US$ 8 por día | El 40 % de los autos supera los 3 días; promedio de **0,59 días extra** por auto (calculado con la lognormal de estadía, media 72 h y σ = 0,5) | 0,59 × 8 × 950 → **$4.496** |
| Lavado / desinfección SAG | US$ 45 por lavado | 4,0 % de los livianos y 15 % de los pesados (incluidas re-visitas) | **$2.069** |
| Reparación menor (se cobra a la naviera o a su seguro de transporte) | $180.000 liviano / $350.000 pesado | 3 % / 6 % | 0,95 × 0,03 × 180.000 + 0,05 × 0,06 × 350.000 → **$6.180** |
| **Precio promedio por vehículo** | | | **$64.046** (≈ US$ 67) |

| Período | Cálculo | **Ingreso** |
|---|---|---|
| **Diario** | 679 × $64.046 | **$43,5 millones** |
| **Mensual** | 20.667 × $64.046 | **$1.323,6 millones** |
| **Anual** | 248.000 × $64.046 | **$15.883 millones** |

### 10.3 Costos de personal (mensual, costo empresa)

| Puesto | Servidores del modelo | Dotación | Costo empresa unitario | **Costo mensual** |
|---|---|---|---|---|
| Conductores Ro-Ro | s = 30 (por turno de buque) | **Eventuales**, pagados por turno: 248.000 / 115 autos/h = 2.157 h de descarga/año ≈ **270 turnos/año** × 30 conductores | $65.000 por turno | **$43,8 M** |
| Inspectores de daños (tarja) | s = 8 | 8 × 4,2 = 33,6 FTE | $1.300.000 | **$43,7 M** |
| Técnicos de taller | s = 2 | 2 × 4,2 = 8,4 FTE | $1.600.000 | **$13,4 M** |
| Operarios de lavado | s = 2 | 2 × 4,2 = 8,4 FTE | $1.100.000 | **$9,2 M** |
| Personal de patio (controladores, movimiento interno) | — | 10 por turno × 4,2 = 42 FTE | $1.100.000 | **$46,2 M** |
| Cuadrillas de despacho | s = 8 (2 personas por cuadrilla) | 16 × 2,1 = 33,6 FTE | $1.200.000 | **$40,3 M** |
| Administración, supervisión, documental y comercial | — | 25 personas | $2.000.000 | **$50,0 M** |
| **Total personal** | | | | **$246,7 M** |

> Inspectores del SAG: son funcionarios públicos; **no son un costo del terminal**.
>
> Referencias de sueldos: el estudio de CAMPORT reporta ingresos promedio de $918.000/mes para trabajadores portuarios permanentes (CPPT) y $640.000 para eventuales regulares (datos de 2019, que se ajustaron al alza); los conductores ganan ~$695.000–$715.000 según Indeed y Computrabajo. Los valores usados son **costo empresa** (bruto más cargas sociales) y consideran turnos nocturnos.

### 10.4 Otros costos (mensual)

| Concepto | Cálculo | **Costo mensual** |
|---|---|---|
| Arriendo / concesión del terreno | Patio de 8.000 autos × ~25 m² (con pasillos) = 20 ha = 200.000 m² × 0,02 UF/m² × $40.000 | **$160,0 M** |
| Canon de concesión variable a la empresa portuaria | US$ 6 por vehículo × 20.667 × 950 | **$117,8 M** |
| Depreciación de infraestructura | Pavimentación, iluminación, edificios y lavado: US$ 40 M en 20 años | **$158,3 M** |
| Maquinaria y equipos (leasing o depreciación) | Furgones de traslado de conductores, equipos de lavado, herramientas de taller, terminales portátiles y TI | **$45,0 M** |
| Insumos | Variables: 30 % del ingreso por reparación (pintura, repuestos) = $38,3 M; fijos: agua, químicos de lavado y combustible = $15 M | **$53,3 M** |
| Servicios | Electricidad (20 ha iluminadas 24/7), seguridad, seguro de custodia de vehículos, sistemas y comunicaciones | **$110,0 M** |
| **Total otros costos** | | **$644,4 M** |

### 10.5 Resultado y margen

| Concepto | **Mensual (CLP)** | Por vehículo |
|---|---|---|
| Ingresos | **$1.323,6 M** | $64.046 |
| (−) Costos de personal | $246,7 M | $11.937 |
| (−) Otros costos | $644,4 M | $31.181 |
| **Costo total** | **$891,1 M** | **$43.119** |
| **Utilidad operacional** | **$432,5 M** | $20.927 |
| **Margen operacional** | **32,7 %** | |
| (−) Impuesto de primera categoría (27 %) | $116,8 M | |
| **Utilidad neta** | **$315,7 M** | |
| **Margen neto** | **23,9 %** | |

### 10.6 ¿Es factible el negocio?

**Sí, es factible.**

1. **Margen razonable:** un margen operacional del 32,7 % está en el rango de los terminales portuarios, que son negocios intensivos en capital con márgenes altos pero con mucha inversión fija.
2. **Punto de equilibrio:**
   - Costos variables por vehículo: conductores eventuales, insumos de reparación y canon variable = **$9.674/veh**.
   - Costos fijos: **$691,2 M/mes**.
   - Equilibrio = 691,2 M / (64.046 − 9.674) = **12.713 veh/mes ≈ 152.551 veh/año**.
   - **El terminal necesita al menos el 61,5 % del volumen actual para no perder dinero.** Es un colchón razonable frente a caídas de demanda (por ejemplo, un año malo de ventas de autos).
3. **Ajustes que se hicieron para que fuera realista** (iteración del análisis):
   - Con una tarifa inicial de US$ 65 y sin canon ni depreciación, el margen daba **62 %**, demasiado alto para ser creíble.
   - Se agregaron el **canon de concesión** y la **depreciación de la infraestructura**, que son costos reales de cualquier concesionario portuario, y se bajó la tarifa a **US$ 50**. Con eso el margen queda en 32,7 %.
4. **Diseño de costos coherente con el modelo de colas:**
   - Los **conductores son eventuales**: solo se pagan cuando hay buque. Por eso su baja utilización media (ρ = 0,26) **no es una ineficiencia económica**.
   - Los puestos fijos 24/7 (inspección, taller, lavado) sí se pagan aunque estén desocupados, así que su ρ impacta directamente en el costo por vehículo.

### 10.7 Relación entre economía e indicadores de colas

| Indicador de la simulación | Impacto económico |
|---|---|
| **Wq de descarga** (buque esperando) | Las navieras penalizan los días de buque en muelle. Un Wq alto pone en riesgo el contrato y el volumen |
| **Bloqueo por patio lleno** | Detiene la descarga, así que el buque espera más y el terminal deja de facturar |
| **Wq de despacho y estadía en patio** | Más días en patio aumentan el ingreso por almacenaje, pero ocupan capacidad y elevan el riesgo de bloqueo |
| **ρ del taller** (0,73) | Un taller saturado atrasa la entrega de autos con daño, lo que genera reclamos al importador |
| **Throughput** | Ingreso directo: cada vehículo despachado equivale a ~$64.000 |

Estas relaciones se usarán en la **Etapa 5** para evaluar las mejoras con un análisis costo-beneficio. Por ejemplo, una cuadrilla de despacho extra cuesta 2 × 2,1 × $1,2 M ≈ **$5,0 M/mes**.

### 10.8 Fuentes económicas

- Tarifario público de [DP World Lirquén 2025](https://www.dpworld.com/lirquen/-/media/tarifas-publicas-dpw-lirquen-2025_04-06.pdf?rev=-1), referencia de estructura tarifaria (sin línea de vehículos).
- [Radiografía del Sistema Laboral Portuario Chileno – CAMPORT](https://www.cnc.cl/wp-content/uploads/2019/07/Radiografía-del-Sistema-Laboral-Portuario-Chileno-Realizado-por-CAMPORT.pdf): ingresos de trabajadores portuarios.
- [Indeed – sueldo de conductor en Chile](https://cl.indeed.com/career/conductor/salaries) y [Computrabajo – sueldo de conductores](https://cl.computrabajo.com/salarios/conductoresas).
- [Diario Financiero – la mitad de los trabajadores ganó $680 mil (INE, 2025)](https://www.df.cl/economia-y-politica/laboral-personas/la-realidad-salarial-en-chile-la-mitad-de-los-trabajadores-gano-680-mil).

---

## 11. Cálculo analítico de referencia (M/M/s)

> ⚠️ **Solo es una referencia.** El sistema real **no cumple** los supuestos de M/M/s: las llegadas son en lote (no Poisson), los servicios no son exponenciales, el patio bloquea, hay retroalimentación y el despacho tiene horario. Aquí cada estación se analiza **por separado**, suponiendo llegadas Poisson con la tasa media de visitas.

Código: `codigo/analitico.py` (lee los parámetros del diccionario `CONFIG` de `codigo/modelo.py`). Resultados: `resultados/analitico.csv`.

### 11.1 Método

1. **Tasa de visitas λ por estación**, resolviendo el ruteo por clase:
   - Taller: λ × p_daño
   - SAG: λ / (1 − p_lavado), porque incluye las re-inspecciones
   - Lavado: λ_SAG × p_lavado
2. **Tiempo medio de servicio**: promedio de las dos clases ponderado por sus visitas; μ = 1 / tiempo medio.
3. **Fórmulas**:
   - Estaciones con cola: **M/M/s** (cátedra), con Pc (Erlang C), Lq = Pc · ρ / (1 − ρ), Wq = Lq / λ, W = Wq + 1/μ y L = λW (Little).
   - Patio: no tiene cola (es solo estadía), así que se usa **M/M/∞**: L = λ/μ y W = 1/μ.
   - Despacho: abre 12 de 24 h, por lo que la demanda diaria se concentra en ese horario: λ_efectivo = λ × 24/12.

### 11.2 Resultados

| Nodo | Estación | Modelo | λ (veh/h) | μ (veh/h) | **ρ** | Lq | L | Wq (h) | W (h) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Descarga Ro-Ro | M/M/30 | 28,31 | 3,642 | **0,259** | 0,000 | 7,77 | 0,0000 | 0,275 |
| 2 | Inspección de daños | M/M/8 | 28,31 | 10,940 | **0,323** | 0,003 | 2,59 | 0,0001 | 0,092 |
| 3 | Taller | M/M/2 | 0,89 | 0,608 | **0,733** | 1,705 | 3,17 | 1,912 | 3,556 |
| 4 | Control SAG | M/M/3 | 29,68 | 21,734 | **0,455** | 0,160 | 1,53 | 0,0054 | 0,051 |
| 5 | Lavado | M/M/2 | 1,37 | 1,647 | **0,416** | 0,175 | 1,01 | 0,127 | 0,734 |
| 6 | Patio | M/M/∞ (K = 8.000) | 28,31 | 0,014 | **0,255** | 0 | 2.038 | 0 | 72,0 |
| 7 | Despacho madrina | M/M/8 (horario abierto) | 56,61 | 8,862 | **0,799** | 1,801 | 8,19 | 0,032 | 0,145 |

✅ **ρ < 1 en todas las estaciones**: el sistema es estable en promedio.

### 11.3 Comparación con la simulación de prueba (60 días, sección 7)

| Estación | Wq M/M/s | Wq simulado | Diferencia |
|---|---|---|---|
| Descarga | ≈ 0 h | **20,0 h** | Llega un buque con ~3.000 autos de una vez; M/M/s supone que llegan de a uno |
| Inspección de daños | ≈ 0 h | **6,1 h** | Recibe ráfagas de ~115 autos/h durante la descarga, más que su capacidad de ~90/h |
| Taller | 1,9 h | **37,3 h** | Llegadas en ráfaga más la cola larga de la lognormal |
| Control SAG | ≈ 0 h | **4,3 h** | Mismo efecto ráfaga |
| Despacho | 0,03 h | **40,2 h** | Los autos que terminan su estadía de noche esperan a que abra a las 08:00 |

**Conclusión:** las fórmulas M/M/s **subestiman los tiempos de espera en uno o dos órdenes de magnitud**. Sirven para verificar estabilidad (ρ < 1) y la carga media, pero **no** para predecir el desempeño real del terminal. Esto justifica el uso de la simulación, que es requisito del enunciado: *"el modelo no debe ser fácilmente calculado en base a las fórmulas vistas en el ramo"*.

> Los valores simulados son de una sola corrida preliminar. La comparación definitiva se hará con 10 réplicas en la Etapa 3 (paso 3.3).
