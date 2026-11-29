# Trabajo 2 – Desempeño de Sistemas (INFB8091) · UTEM

**Simulación de un terminal portuario de vehículos importados como red de colas**, con la librería [CIW](https://github.com/CiwPython/Ciw) de Python: diagnóstico, límites de capacidad, propuesta de mejoras y análisis costo-beneficio.

---

## 1. El problema

Chile no fabrica automóviles: los ~310.000 vehículos nuevos que se venden al año llegan por barco. Modelamos un **terminal de vehículos importados** que recibe **~679 autos al día** (~248.000 al año) en buques *car carrier* que traen **lotes de 1.000 a 6.000 autos** cada ~4,4 días.

Cada vehículo recorre **7 estaciones**:

```
Buque (lote) → 1. Descarga Ro-Ro (30 conductores) → 2. Inspección de daños (8 inspectores)
            → 3. Taller (2 técnicos, solo el ~3 % dañado) → 4. Control SAG (3) ↔ 5. Lavado (2)
            → 6. Patio (8.000 estacionamientos, ~3 días de trámites; bloquea si se llena)
            → 7. Despacho en camión madrina (8 cuadrillas, solo de 08:00 a 20:00)
```

Dos clases de vehículo (livianos 95 % y pesados 5 %), llegadas en lote, servicios no exponenciales, bloqueo por capacidad finita, retroalimentación y servidores con horario: **un sistema que las fórmulas M/M/s del ramo no pueden analizar**, por lo que se simula.

**Preguntas:** ¿cuánto esperan los autos y dónde?, ¿cuánto volumen soporta el terminal?, ¿qué mejoras convienen económicamente?

---

## 2. Resumen de resultados

### Diagnóstico (escenario base, 10 réplicas × 1 año)

| Indicador | Resultado |
|---|---|
| Tiempo total en el terminal (W) | **8,8 días**, de los cuales **~5,7 son espera** |
| Cuello de botella | **Despacho en camión**: ρ = 0,73–0,80; los autos listos esperan **~3 días** por un camión |
| Efecto en cadena | Los autos que esperan camión llenan el patio → el patio **bloquea al SAG ~13.300 veces al año** |
| Fórmulas M/M/s vs. simulación | Aciertan en ρ (error < 3 %), pero **subestiman las esperas entre 10 y 80.000 veces** |

![Tiempo por estación](resultados/graficos/01_tiempo_por_estacion.png)

![Colas en el tiempo](resultados/graficos/04_colas_en_el_tiempo.png)

### Límites del sistema (pruebas de carga)

| Límite | Valor |
|---|---|
| λ máximo estable (capacidad del despacho) | **~850 veh/día** (+25 % sobre el volumen actual) |
| λ máximo con nivel de servicio (espera por camión ≤ 72 h) | **~764 veh/día** (+12 %): con el mercado creciendo un 3 % anual, se supera en **~4 años** |
| Paro de camioneros de 4 días | **23–33 días** de recuperación |

![Límites](resultados/graficos/10_limites.png)

### Mejoras y recomendación

| Escenario | Costo mensual | Días en el terminal | λ máx. con servicio | VAN 10 años |
|---|---|---|---|---|
| Base* | — | 10,9 | 764 | — |
| M1: 10 cuadrillas de despacho | $10,4 M | 6,3 | ~832 | $2.441 M |
| M2: despacho de 06:00 a 22:00 | $14,8 M | 5,8 | ~832 | $2.136 M |
| M3: 3 técnicos de taller | $7,1 M | 11,2 | ~764 | −$549 M |
| M4: agendamiento de camiones | $8,7 M + $95 M | 6,4 | ~832 | $2.491 M |
| **C: M1 + M3 (+ M2 solo en eventos)** ⭐ | **$19,7 M + $45 M** | **6,5** | **~1.011** | **$3.091 M** |
| C2: M2 + M3 | $21,9 M + $25 M | 5,9 | ~1.019 | $2.949 M |

\* Base simulada con los mismos buques que las mejoras (~700 veh/día), para una comparación pareada.

**Recomendación: propuesta C.**
- Reduce el tiempo en el terminal un **40 %** y eleva la capacidad un **25 %**.
- Lleva la recuperación tras un paro de **33 a 9 días**.
- Tiene el **mayor VAN a 10 años**, y se paga en el primer año si el terminal ya está en su límite.

Mejorar solo el despacho no basta: **el taller pasa a ser el nuevo límite**.

![Comparación de mejoras](resultados/graficos/11_mejoras_comparacion.png)

![VAN acumulado](resultados/graficos/15_van_acumulado.png)

---

## 3. Estructura del repositorio

```
├── codigo/                     # Código Python (CIW)
│   ├── modelo.py               # Red de colas: CONFIG, construcción de la red, simulación
│   ├── analitico.py            # Referencia con fórmulas M/M/s
│   ├── simular.py              # Escenario base: réplicas, indicadores e IC 95 %
│   ├── graficos_base.py        # Gráficos 01–05 (escenario base)
│   ├── pruebas_carga.py        # λ creciente (gráficos 06–08)
│   ├── limites.py              # Límites réplica por réplica (gráfico 10)
│   ├── escenarios_especiales.py# Temporada alta y paro de camioneros (gráfico 09)
│   ├── simular_mejoras.py      # Mejoras M1–M4, C y C2; carga y eventos con mejoras (11–13)
│   ├── comparacion.py          # Comparación y costo-beneficio (14–16)
│   └── requirements.txt
├── docs/                       # Documentación del trabajo (leer en este orden)
│   ├── modelo.md               # 1. Modelo de colas, Kendall, por qué no es analítico
│   ├── parametros.md           # 2. Parámetros justificados y análisis económico
│   ├── resultados_base.md      # 3. Simulación base, validación e interpretación
│   ├── pruebas_carga.md        # 4. Límites del sistema y eventos especiales
│   ├── mejoras.md              # 5. Propuesta de mejoras y resultados simulados
│   ├── comparacion.md          # 6. Comparación y análisis costo-beneficio
│   └── conclusiones.md         # 7. Conclusiones, limitaciones y trabajo futuro
├── resultados/                 # CSV, logs y gráficos generados
│   └── graficos/               # 01–16
├── prompts/
│   ├── PROMPT_CARDS.md         # Registro de prompts usados (Prompt Cards)
│   └── Prompt Card.docx        # Plantilla
└── material/
    └── Enunciado Trabajo 2.pdf
```

---

## 4. Instalación

Requiere **Python 3.12 o superior** (probado con 3.14).

```bash
python3 -m venv .venv

# Linux / macOS
.venv/bin/pip install -r codigo/requirements.txt

# Windows
.venv\Scripts\pip install -r codigo\requirements.txt
```

Dependencias (versiones fijas): `ciw 3.2.7`, `numpy`, `pandas`, `matplotlib`, `scipy`.

---

## 5. Cómo ejecutar cada script

Ejecutar desde la raíz del repositorio con el Python del entorno virtual (`.venv/bin/python` en Linux/macOS o `.venv\Scripts\python` en Windows). Los tiempos son aproximados en un PC de 6 núcleos.

| Paso | Comando | Qué hace | Tiempo |
|---|---|---|---|
| Prueba del modelo | `python codigo/modelo.py` | Simula 40 días y muestra un resumen por estación | ~1 min |
| Referencia analítica | `python codigo/analitico.py` | Calcula ρ, L, Lq, W y Wq con M/M/s → `resultados/analitico.csv` | segundos |
| Base, 120 días | `python codigo/simular.py` | 10 réplicas con IC 95 % → `resultados/base.csv` | ~6 min |
| **Base, 1 año** | `python codigo/simular.py --dias 395 --warmup-dias 30 --salida base_1anio` | Resultado principal → `resultados/base_1anio.csv` | ~25 min |
| Gráficos de la base | `python codigo/graficos_base.py` | Gráficos 01–05 (requiere `base_1anio.csv`) | ~8 min |
| Pruebas de carga | `python codigo/pruebas_carga.py --factores 1.05 1.15` | λ × 1,0 a 1,5 → `resultados/carga.csv`, gráficos 06–08 | ~45 min |
| Límites | `python codigo/limites.py` | λ máximo estable y con servicio → gráfico 10 (requiere `carga_replicas.csv`) | segundos |
| Eventos especiales | `python codigo/escenarios_especiales.py` | Temporada alta y paro → gráfico 09 | ~12 min |
| Mejoras | `python codigo/simular_mejoras.py` | Escenarios M1–M4, C y C2 (1 año), carga de C y eventos con mejoras → gráficos 11–13 | ~1–1,5 h |
| Comparación | `python codigo/comparacion.py` | Tablas, VAN, sensibilidad → `resultados/comparacion*.csv`, gráficos 14–16 | segundos |

**Opciones útiles:**
- `--procesos N`: número de réplicas en paralelo (por defecto, según los núcleos del PC).
- `--solo-graficos` / `--solo-resumen`: rehacer gráficos y tablas sin volver a simular.
- `python codigo/simular_mejoras.py --prueba`: corrida corta (~2 min) para verificar que todo funciona.
- **Si una simulación se interrumpe**, basta con volver a ejecutar el mismo comando: cada réplica se guarda en `resultados/parcial/` apenas termina y se retoma desde ahí.

**Cambiar un parámetro o crear un escenario:** todos los parámetros están en el diccionario `CONFIG` al inicio de `codigo/modelo.py`. Desde otro script:

```python
from modelo import nueva_config, simular
cfg = nueva_config(servidores__despacho=10, horario_despacho=(6, 22))
q = simular(cfg, semilla=1)
```

---

## 6. Registro de prompts

El trabajo se desarrolló con un agente de IA (Claude Code – Claude Opus 5.5). Los prompts usados, con su objetivo, salida obtenida, casos de prueba e iteraciones, están en formato **Prompt Card** en:

**[prompts/PROMPT_CARDS.md](prompts/PROMPT_CARDS.md)**

---

## 7. Autores

- Wladimir Gallardo
- Rodrigo Donoso
- Leonardo Solis

INFB8091 Desempeño de Sistemas · Segundo semestre de 2026 · Universidad Tecnológica Metropolitana (UTEM).
