# Modelo de colas – Terminal de vehículos importados

## 1. Descripción del proceso real

Chile no fabrica automóviles: prácticamente todo el parque nuevo (310.598 livianos y medianos vendidos en 2025 según ANAC) llega **por barco**, concentrado en terminales portuarios especializados que reciben del orden de ~250.000 vehículos al año. Los buques *car carrier* (PCTC) descargan entre ~1.000 y ~6.300 vehículos por recalada.

Modelamos un **terminal de vehículos genérico en Chile** (los datos se justifican en `docs/parametros.md`) que recibe los autos desde el buque, los inspecciona, los guarda en un patio mientras el importador hace la tramitación aduanera, y finalmente los carga en camiones "madrina" hacia los concesionarios.

**Cliente del sistema:** cada vehículo.
**Unidad de tiempo del modelo:** horas.

---

## 2. Estaciones (nodos)

| Nodo | Estación | Qué ocurre | Servidores (s) | Capacidad de la cola | Disciplina |
|---|---|---|---|---|---|
| 1 | **Descarga Ro-Ro** | Conductores portuarios bajan cada auto del buque y lo llevan a la zona de inspección (vuelven en furgón) | **30 conductores** | Infinita (los autos esperan dentro del buque) | FIFO |
| 2 | **Inspección de daños (tarja)** | Se revisa carrocería, se registra VIN y daños de transporte | **8 inspectores** | Infinita (explanada de llegada) | FIFO |
| 3 | **Taller de reparación menor** | Autos con daño leve: abolladuras, rayas, pintura | **2 técnicos** | Infinita | FIFO |
| 4 | **Control fitosanitario SAG** | Revisión de tierra, semillas o insectos en carrocería, ruedas y chasis | **3 inspectores** | Infinita | FIFO |
| 5 | **Lavado / desinfección** | Autos observados por el SAG se lavan y **vuelven a inspección SAG** | **2 boxes** | Infinita | FIFO |
| 6 | **Patio de almacenamiento** | El auto espera mientras el importador tramita la DIN, paga aranceles y programa el retiro | **K = 8.000 estacionamientos** | **0** → si el patio está lleno, el auto **bloquea** la estación anterior | — (estadía) |
| 7 | **Despacho – carga en camión madrina** | Cuadrillas cargan los autos en camiones hacia concesionarios. **Solo opera de 08:00 a 20:00** | **8 cuadrillas** | **0** → el auto espera **en su estacionamiento del patio** (bloqueado) hasta que una cuadrilla lo toma | FIFO (orden de espera) |

> **Requisito "s ≥ 3":** se cumple en los nodos 1 (s=30), 2 (s=8), 4 (s=3), 6 (s=8.000) y 7 (s=8).
> **Requisito "≥ 2 colas en serie":** el recorrido mínimo de un vehículo pasa por 5 colas en serie (1 → 2 → 4 → 6 → 7).

---

## 3. Tipos de cliente

| Clase | Proporción | Diferencias |
|---|---|---|
| **Livianos** (autos, SUV, camionetas) | ~95 % | Tiempos de servicio base |
| **Pesados** (camiones, buses, maquinaria) | ~5 % | Descarga y despacho más lentos (~2–2,5×), mayor probabilidad de daño y de observación SAG (maquinaria trae más tierra) |

---

## 4. Llegadas

- Los vehículos **no llegan de a uno**: llegan **en lotes** cuando recala un buque.
- Tiempo entre buques: aleatorio (≈ 1 buque cada 4,4 días; ver `docs/parametros.md`).
- Tamaño del lote: aleatorio, entre ~1.000 y ~6.300 vehículos por buque.
- En CIW: `arrival_distributions` (tiempo entre buques) + `batching_distributions` (vehículos por buque).

---

## 5. Ruteo (matriz de transición)

Probabilidad de ir del nodo de la fila al nodo de la columna. Lo que falta para sumar 1 corresponde a **salir del sistema**.

### Livianos

| Desde \ Hacia | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Sale |
|---|---|---|---|---|---|---|---|---|
| 1 Descarga | 0 | **1** | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 Inspección daños | 0 | 0 | **0,03** | **0,97** | 0 | 0 | 0 | 0 |
| 3 Taller | 0 | 0 | 0 | **1** | 0 | 0 | 0 | 0 |
| 4 SAG | 0 | 0 | 0 | 0 | **0,04** | **0,96** | 0 | 0 |
| 5 Lavado | 0 | 0 | 0 | **1** | 0 | 0 | 0 | 0 |
| 6 Patio | 0 | 0 | 0 | 0 | 0 | 0 | **1** | 0 |
| 7 Despacho | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **1** |

### Pesados

Igual que livianos, excepto:
- 2 → 3 (daño): **0,06** y 2 → 4: **0,94**
- 4 → 5 (observación SAG): **0,15** y 4 → 6: **0,85**

> Las probabilidades se justifican en `docs/parametros.md`.

---

## 6. Diagrama del flujo

```mermaid
flowchart LR
    B([Buque car carrier<br/>lote de 1.000–6.300 autos]) --> N1
    N1["1. Descarga Ro-Ro<br/>s = 30"] --> N2
    N2["2. Inspección de daños<br/>s = 8"] -->|"3 % liv. / 6 % pes."| N3
    N2 -->|"97 % / 94 %"| N4
    N3["3. Taller reparación<br/>s = 2"] --> N4
    N4["4. Control SAG<br/>s = 3"] -->|"4 % liv. / 15 % pes."| N5
    N5["5. Lavado<br/>s = 2"] -->|"re-inspección"| N4
    N4 -->|"96 % / 85 %"| N6
    N6[("6. Patio<br/>K = 8.000<br/>bloquea si está lleno")] --> N7
    N7["7. Despacho madrina<br/>s = 8<br/>08:00–20:00"] --> S([Concesionarios])
```

---

## 7. Notación de Kendall por estación

| Nodo | Kendall | Explicación |
|---|---|---|
| 1 Descarga | **M^X / G / 30** | Llegadas en lote (X = tamaño del buque), servicio general (triangular) |
| 2 Inspección daños | **G / G / 8** | Llegadas en ráfagas desde la descarga, servicio casi constante |
| 3 Taller | **G / LN / 2** | Reparación con duración lognormal (muchas cortas, algunas muy largas) |
| 4 SAG | **G / G / 3** | Recibe flujo de 3 fuentes (inspección, taller y re-inspección desde lavado) |
| 5 Lavado | **G / G / 2** | Retroalimenta al nodo 4 |
| 6 Patio | **G / LN / 8000 / 8000** | Estadía lognormal (días); capacidad finita sin cola → **bloqueo** aguas arriba |
| 7 Despacho | **G / G / 8** con horario | Servidores disponibles solo 12 h al día |

---

## 8. ¿Por qué NO se resuelve con las fórmulas del ramo?

Las fórmulas vistas en la cátedra son **M/M/1, M/M/s y M/M/1/k**, que suponen llegadas Poisson individuales, servicio exponencial y una sola estación en régimen estacionario. Este sistema rompe esos supuestos en **siete puntos**:

1. **Llegadas en lote (M^X):** llegan en promedio ~3.000 autos de golpe, no uno a uno. Las fórmulas M/M/s no contemplan llegadas en bloque.
2. **Servicios no exponenciales:** descarga triangular, inspección casi constante, taller y patio lognormales.
3. **Capacidad finita con bloqueo entre estaciones:** si el patio se llena, los autos no pueden salir del SAG ni del lavado y esos servidores quedan "ocupados" sin trabajar. M/M/1/k solo modela rechazo en una estación aislada, no bloqueo en red.
4. **Retroalimentación:** lavado → re-inspección SAG.
5. **Dos clases de clientes** con tiempos y ruteos distintos.
6. **Servidores con horario:** el despacho funciona 12 h al día; de noche se acumula la cola.
7. **Régimen transitorio:** el sistema nunca llega a un estado estacionario "tranquilo"; vive entre picos (llegada de buque) y valles. Las fórmulas solo describen el estado estacionario.

Además, como las llegadas al nodo 2 no son Poisson (salen de la descarga en ráfagas), **no aplica el teorema de Burke**, así que tampoco se puede descomponer la red estación por estación con M/M/s.

**Conclusión:** la única forma de obtener W, Wq, L, Lq y ρ confiables es **simulando** (CIW).

---

## 9. Supuestos del modelo

- El buque se descarga completo antes de que llegue el siguiente (si no, los lotes se acumulan en la cola del nodo 1).
- Los autos que esperan camión **siguen ocupando su estacionamiento**: el despacho no tiene cola y el auto queda bloqueado en el patio hasta que una cuadrilla lo toma. Así la ocupación del patio incluye a los autos en trámites y a los que esperan camión (corrección aplicada tras detectar en la serie de tiempo que, sin ella, el patio real superaba su capacidad; ver `docs/resultados_base.md`).
- La tramitación aduanera (DIN, aforo documental, pago de aranceles) se representa con el tiempo de estadía en el patio, no como una estación separada.
- Cada camión madrina se modela como carga auto por auto (no como carga por lote de 8–10 unidades).
- No se modelan fallas de equipos ni cierres de puerto por marejadas (se puede agregar como escenario).

---

## 10. Indicadores clave para el negocio

| Indicador | Significado en el terminal |
|---|---|
| **W** total | Tiempo desde que el auto sale del buque hasta que sale en camión |
| **Wq** en descarga | Tiempo que el buque permanece en el muelle (cuesta dinero: tarifas por día de buque) |
| **ρ** del patio | Ocupación del patio; si se acerca a 1 hay bloqueo |
| **% de tiempo bloqueado** en SAG / lavado | Pérdida de capacidad por patio lleno |
| **Lq** en despacho | Autos listos que esperan camión |
| **Throughput** | Vehículos despachados al día → ingresos del terminal |

---

## 11. Factibilidad en CIW (prototipo verificado)

Se probó un prototipo del modelo en CIW 3.2.7 y **funciona**: 20 días simulados, ~7.300 vehículos despachados, en ~17 s. Funciones de CIW usadas:

| Elemento del modelo | Implementación en CIW |
|---|---|
| Buques con lotes de autos | `arrival_distributions` + `batching_distributions` con `ciw.dists.Pmf` |
| Livianos / pesados | Clases de cliente (`'liv'`, `'pes'`) con servicio y ruteo propios |
| Retroalimentación lavado → SAG | Matriz de ruteo por clase |
| Patio con bloqueo | `number_of_servers = 8000` y `queue_capacities = 0` en el nodo 6 |
| Horario de despacho | `ciw.Schedule(numbers_of_servers=[0, 8, 0], shift_end_dates=[8, 20, 24])` |

Notas técnicas: las probabilidades de ruteo deben ser `float` (no `0`/`1` enteros), y `ciw.dists.Sequential` falla en Python 3.14 (usar `Pmf`). Con los parámetros definitivos (patio de 8.000), 60 días simulados tardan ~2,3 min; ver `docs/parametros.md`.

---

## 12. Fuentes de datos a usar en la Etapa 2

- **ANAC:** ventas anuales de vehículos nuevos en Chile.
- **Prensa portuaria (Mundo Marítimo, etc.):** vehículos descargados por año, tamaño de buques y capacidades de descarga y retiro.
- **Servicio Nacional de Aduanas:** estadísticas de importación de vehículos.
- **SAG:** requisitos de inspección fitosanitaria de vehículos y maquinaria importada.
- **Tarifas públicas de terminales portuarios:** cobro por vehículo y almacenaje por día (base de los ingresos).
