# Prompt Cards – Trabajo 2: Desempeño de Sistemas (INFB8091)

Registro de los prompts usados para resolver el trabajo, en formato Prompt Card.

---

## v0.1 – Preparación del entorno

### PC-01: Preparación del entorno Python del proyecto

**Versión:** 1.1 – 28/11/2026
**Autor:** Wlvdi

#### Objetivo
Dejar listo el entorno de trabajo del proyecto: entorno virtual aislado, dependencias necesarias para simular colas con CIW y analizar resultados, y la estructura de carpetas del repositorio. Así todos los integrantes del grupo trabajan con las mismas versiones.

#### Prompt Base
> "Prepara el proyecto Python para el Trabajo 2: crea un entorno virtual
>    (.venv), un codigo/requirements.txt con ciw, numpy, pandas, matplotlib y
>    scipy, y las carpetas codigo/, docs/, resultados/, resultados/graficos/ y
>    prompts/. Instala las dependencias y verifica que 'import ciw'
>    funcione mostrando la version instalada."

#### Variables / Placeholders
No aplica

#### Ejemplo de Entrada
Repositorio git recién creado con README.md y .gitignore; Python 3.14 instalado en el sistema (Linux).

#### Ejemplo de Salida Esperada / Obtenida
- Entorno virtual `.venv/` creado (ignorado por git).
- `codigo/requirements.txt` con versiones fijadas: `ciw==3.2.7`, `numpy==2.5.5`, `pandas==3.1.1`, `matplotlib==3.11.2`, `scipy==1.18.1`.
- Carpetas `codigo/`, `docs/`, `resultados/`, `resultados/graficos/` y `prompts/` (con `.gitkeep` para versionarlas).
- Verificación: `import ciw` funciona → versión 3.2.7.

#### Guías de Estilo
- **Tono:** Técnico
- **Formato:** Comandos de terminal + resumen en viñetas
- **Longitud:** Breve

#### Casos de Prueba
- Caso 1: `.venv/bin/python -c "import ciw; print(ciw.__version__)"` → `3.2.7`
- Caso 2: Clonar el repo e instalar con `.venv/bin/pip install -r codigo/requirements.txt` → instala sin errores las mismas versiones

#### Iteraciones / Feedback
- Iteración 1: El prompt original creaba la carpeta `src/` y `requirements.txt` en la raíz. Se agregó fijar las versiones exactas para que todo el grupo use las mismas.
- Iteración 2: Se reorganizó el proyecto: el código pasa a la carpeta `codigo/` (con `requirements.txt` dentro), se agregó `docs/`, y el prompt se actualizó para reflejar la nueva estructura.

#### Metadatos
- **Fecha de creación:** 28/11/2026
- **Última modificación:** 28/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

---

## v1.0 – Modelado del problema

### PC-02: Propuesta y selección del proceso real a modelar

**Versión:** 1.3 – 28/11/2026
**Autor:** Wlvdi

#### Objetivo
Generar alternativas de procesos reales en Chile que puedan modelarse como red de colas cumpliendo los requisitos del enunciado (≥ 2 colas en serie, una estación con s ≥ 3, no resoluble con las fórmulas del ramo), evaluarlas y elegir el proceso a simular.

#### Prompt Base
> "Propon 4 procesos reales en Chile que se puedan modelar como red de
>    colas para el Trabajo 2. Cada uno debe tener al menos 2 colas en
>    serie, al menos una estacion con 3 o mas servidores, y alguna
>    caracteristica que impida resolverlo con formulas M/M/s simples
>    (tiempos de servicio no exponenciales, capacidad finita, prioridades,
>    reprocesos/derivaciones, llegadas que varian segun la hora, etc.).
>    Para cada uno indica: estaciones, flujo del cliente, por que no es
>    resoluble analiticamente, de donde se podrian sacar datos realistas
>    y como genera ingresos. Termina con tu recomendacion."

#### Variables / Placeholders
No aplica

#### Ejemplo de Entrada
Enunciado del Trabajo 2 (requisitos del modelo) y la cátedra "Teoría de Colas" (fórmulas vistas: M/M/1, M/M/s, M/M/1/k, Little).

#### Ejemplo de Salida Esperada / Obtenida
- Primera propuesta (4 opciones): Planta de Revisión Técnica, urgencia de clínica privada, comida rápida en patio de comidas, lavado de autos. Recomendación: PRT.
- Segunda propuesta (6 opciones más rebuscadas): centro de ski, centro de distribución en CyberDay, recepción de uva en vendimia, planta de salmón, aeropuerto SCL, banco de sangre. Tabla comparativa de originalidad, datos, economía y dificultad en CIW.
- Verificación de requisitos: tabla que confirma que las 6 opciones tienen ≥ 2 colas en serie y una estación con s ≥ 3, y tabla de características que rompen las fórmulas del ramo (servicio no exponencial, llegadas variables, prioridades, abandono, bloqueo, red cíclica, horarios, tipos de cliente).
- Tercera propuesta (temas de autos): taller de servicio técnico de concesionario (recomendado) y, como alternativa más rebuscada, terminal de autos importados.
- **Decisión final del grupo:** **Terminal de autos importados** (descarga Ro-Ro → inspección de daños → SAG ↔ lavado → patio con bloqueo → despacho en camión madrina). El modelo se define en PC-03.
- Decisión inicial (descartada): Banco de sangre (colecta y procesamiento): registro (s=2) → entrevista médica (s=3, con rechazo) → sillones de extracción (s=6) → recuperación → laboratorio. Características no analíticas: abandono por espera, rechazo en entrevista, dos tipos de donación (sangre total ~10 min vs. aféresis 60–90 min), llegadas variables por campañas.

#### Guías de Estilo
- **Tono:** Técnico, orientado a la toma de decisiones
- **Formato:** Secciones por opción + tablas comparativas
- **Longitud:** Extensa (una sección por proceso)

#### Casos de Prueba
- Caso 1: Opción propuesta → debe tener ≥ 2 colas en serie y una estación con s ≥ 3 (verificado para todas).
- Caso 2: Opción propuesta → debe tener al menos 2 características que impidan resolverla con M/M/1, M/M/s o M/M/1/k (verificado; el banco de sangre tiene servicio no exponencial, tipos de cliente, abandono y llegadas variables).

#### Iteraciones / Feedback
- Iteración 1: Las 4 opciones iniciales se consideraron poco originales → se pidió "dame más opciones más rebuscadas" y se propusieron 6 nuevas.
- Iteración 2: Se pidió verificar si las opciones cumplen los requisitos del enunciado → se revisó la cátedra de Teoría de Colas y se advirtió que colas en serie M/M/s con capacidad infinita se pueden resolver estación por estación (teorema de Burke), por lo que el modelo debe incluir en CIW al menos 2 características no analíticas.
- Iteración 3: Se eligió el banco de sangre como proceso a modelar.
- Iteración 4: Se descartó el banco de sangre (débil en lo económico) y se pidió "dame un tema de autos que sea weno" → se propuso el taller de concesionario y, como alternativa, el terminal de autos importados.
- Iteración 5: El grupo eligió el **terminal de autos importados** como proceso definitivo (ver PC-03).

#### Metadatos
- **Fecha de creación:** 28/11/2026
- **Última modificación:** 28/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

### PC-03: Definición del modelo de colas del terminal de autos importados

**Versión:** 1.1 – 28/11/2026
**Autor:** Wlvdi

#### Objetivo
Definir formalmente el modelo de colas del proceso elegido (terminal de vehículos importados): estaciones, servidores, disciplina, capacidades, ruteo y clases de cliente, expresado en notación de Kendall y con la justificación de por qué no se resuelve con las fórmulas vistas en el ramo. Es la base para los parámetros (Etapa 2) y la simulación en CIW (Etapa 3).

#### Prompt Base
> "Elegimos el proceso: terminal de autos importados. Define el modelo de colas
>    completo: lista de nodos/estaciones, numero de servidores (s) de cada
>    uno, disciplina de la cola (FIFO, prioridad, etc.), capacidad de cada
>    cola, matriz de ruteo entre estaciones (con probabilidades) y tipos
>    de clientes si los hay. Explica en notacion de Kendall cada estacion
>    y justifica por que el sistema completo no se resuelve facilmente con
>    las formulas vistas en el ramo. Guardalo en docs/modelo.md e incluye
>    un diagrama del flujo (Mermaid)."

#### Variables / Placeholders
- `{proceso elegido}` → Proceso real seleccionado en PC-02 (aquí: terminal de autos importados)

#### Ejemplo de Entrada
Proceso elegido (terminal de vehículos importados genérico en Chile), requisitos del enunciado y fórmulas de la cátedra (M/M/1, M/M/s, M/M/1/k).

#### Ejemplo de Salida Esperada / Obtenida
Archivo `docs/modelo.md` con:
- 7 estaciones: Descarga Ro-Ro (s=30) → Inspección de daños (s=6) → Taller (s=2, 3 %) → Control SAG (s=3) ↔ Lavado (s=2, retroalimentación) → Patio (K=3.500, capacidad de cola 0 → bloqueo) → Despacho en camión madrina (s=8, horario 08:00–20:00).
- 2 clases de cliente: livianos (90 %) y pesados (10 %) con ruteo y tiempos distintos.
- Llegadas en lote por buque (800–2.500 autos).
- Matrices de ruteo por clase, notación de Kendall por estación (M^X/G/30, G/LN/3500/3500, etc.) y diagrama Mermaid.
- 7 razones por las que no es resoluble con las fórmulas del ramo (lotes, servicio no exponencial, bloqueo, retroalimentación, clases, horarios, régimen transitorio) + no aplica teorema de Burke.
- Supuestos, indicadores clave para el negocio y fuentes de datos para la Etapa 2.
- Prototipo verificado en CIW 3.2.7: 20 días simulados, ~7.300 autos despachados en ~17 s.

#### Guías de Estilo
- **Tono:** Técnico
- **Formato:** Documento Markdown con tablas, diagrama Mermaid y viñetas
- **Longitud:** Extensa (documento de diseño completo)

#### Casos de Prueba
- Caso 1: Modelo definido → debe tener ≥ 2 colas en serie y una estación con s ≥ 3 (cumple: 5 colas en serie mínimo; s ≥ 3 en nodos 1, 2, 4, 6 y 7).
- Caso 2: Prototipo en CIW con los parámetros preliminares → debe ejecutarse sin errores y despachar vehículos (cumple: ~7.300 autos en 20 días, sin bloqueo en carga base).

#### Iteraciones / Feedback
- Iteración 1: El tema cambió dos veces antes de este prompt: banco de sangre → se pidió "un tema de autos que sea weno" (se propuso taller de concesionario) → se eligió "terminal de autos importados".
- Iteración 2: Al prototipar en CIW aparecieron dos errores: las probabilidades de ruteo deben ser `float` y `ciw.dists.Sequential` falla en Python 3.14 (se reemplazó por `Pmf`). Se documentaron en la sección 11 de `docs/modelo.md`.

#### Metadatos
- **Fecha de creación:** 28/11/2026
- **Última modificación:** 28/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

---

## v2.0 – Parámetros de entrada

### PC-04: Definición y justificación de los parámetros de entrada

**Versión:** 1.0 – 28/11/2026
**Autor:** Wlvdi

#### Objetivo
Definir todos los parámetros de entrada del modelo del terminal de autos importados (λ, distribuciones y tiempos de servicio μ, servidores s, horarios, T, warm-up y réplicas), justificándolos con datos reales del contexto chileno y mostrando los cálculos, para que la simulación sea creíble y defendible.

#### Prompt Base
> "Para el modelo de docs/modelo.md define los parametros de entrada:
>    tasa de llegada lambda (por hora, y si varia segun la franja
>    horaria), distribucion y tiempo medio de servicio de cada estacion
>    (mu), numero de servidores s, horario de funcionamiento y tiempo de
>    simulacion T, periodo de calentamiento (warm-up) y numero de
>    replicas. Justifica cada valor con fuentes o supuestos razonables
>    del contexto chileno y muestra los calculos. Guardalo en
>    docs/parametros.md."

#### Variables / Placeholders
No aplica

#### Ejemplo de Entrada
`docs/modelo.md` + búsqueda web de datos reales: vehículos descargados al año en un terminal de vehículos chileno (≈ 248.000 en 2025), ventas ANAC 2025, tamaño de los buques (hasta 6.338 autos), capacidad de descarga (2.500–3.000/día) y de retiro (≈ 1.200/día).

#### Ejemplo de Salida Esperada / Obtenida
- `docs/parametros.md` con:
  - λ = 28,3 veh/h (679/día), en lotes por buque: Pmf de 1.000 a 6.000 livianos y de 50 a 350 pesados (5 %); un buque cada 105,1 h (exponencial).
  - Tiempos de servicio por estación y clase (triangulares y lognormales) con su justificación, y servidores s.
  - Horario: 24/7, salvo el despacho (08:00–20:00).
  - Tabla de estabilidad: todas las estaciones con ρ < 1; el despacho (0,80) y el taller (0,73) son los más cargados.
  - T = 120 días, warm-up = 30 días, 10 réplicas piloto con semillas fijas.
  - Validación con un prototipo CIW de 60 días: 693 autos/día despachados frente a 679 reales.
- `docs/modelo.md` actualizado: inspección s = 8, patio K = 8.000, 5 % pesados y lotes de 1.000–6.300.

#### Guías de Estilo
- **Tono:** Técnico, con cálculos explícitos y fuentes enlazadas
- **Formato:** Tablas, fórmulas y un bloque de código resumen
- **Longitud:** Extensa

#### Casos de Prueba
- Caso 1: Parámetros definidos → λ debe reproducir el volumen anual real (cumple: 28,31 veh/h × 8.760 h ≈ 248.000).
- Caso 2: Todas las estaciones → ρ < 1 (cumple; máximo 0,80 en el despacho).
- Caso 3: Simulación de 60 días → el throughput debe ser cercano al real (cumple: 693 frente a 679 por día).

#### Iteraciones / Feedback
- Iteración 1: Los datos reales mostraron que los buques traen hasta 6.338 autos (no 2.500, como suponía el modelo), así que se ajustaron los lotes y el patio se amplió de 3.500 a 8.000 estacionamientos para que quepa el buque récord.
- Iteración 2: El cálculo de ρ mostró que el SAG (3 inspectores con 8 min por auto) quedaba inestable (ρ > 1), así que se redujo a una inspección visual de ~2 min para livianos. La inspección de daños subió de s = 6 a s = 8, y los pesados bajaron de 10 % a 5 % según los datos de ANAC.

#### Metadatos
- **Fecha de creación:** 28/11/2026
- **Última modificación:** 28/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

### PC-05: Análisis económico y factibilidad del negocio

**Versión:** 1.0 – 28/11/2026
**Autor:** Wlvdi

#### Objetivo
Demostrar que el terminal de vehículos es un negocio factible con los parámetros del modelo (λ = 679 veh/día): calcular el precio promedio por vehículo, los ingresos diarios y mensuales, los costos (personal, arriendo, maquinaria, insumos y servicios) y el margen, y ajustar los supuestos si el resultado no es realista. Responde a la recomendación económica del enunciado.

#### Prompt Base
> "Haz el analisis economico del modelo: precio promedio por cliente,
>    ingresos diarios y mensuales esperados segun lambda, costos (sueldos
>    en CLP de cada operario, arriendo, maquinaria, insumos, servicios) y
>    margen de ganancia. Verifica que el negocio sea factible y, si no lo
>    es, ajusta los parametros y explica por que. Incluye una tabla
>    resumen y agregalo a docs/parametros.md."

#### Variables / Placeholders
No aplica

#### Ejemplo de Entrada
`docs/parametros.md` (λ, servidores, probabilidades y estadía en patio) + búsqueda web de tarifas portuarias (no se encontraron tarifas públicas de vehículos en Chile) y de sueldos portuarios (estudio CAMPORT; Indeed y Computrabajo para conductores).

#### Ejemplo de Salida Esperada / Obtenida
- Sección 10 de `docs/parametros.md` con:
  - Precio promedio por vehículo: **$64.046** (servicio integral US$ 50/130, almacenaje extra, lavado y reparación).
  - Ingresos: **$43,5 M/día**, **$1.323,6 M/mes**.
  - Costos: personal $246,7 M (dotación calculada en FTE desde los servidores del modelo; conductores eventuales por turno) y otros $644,4 M (arriendo de 20 ha, canon, depreciación, maquinaria, insumos y servicios); **total $891,1 M/mes**.
  - **Margen operacional del 32,7 %**, margen neto del 23,9 %; punto de equilibrio de 152.551 veh/año (61,5 % del volumen).
  - Tabla que relaciona los indicadores de colas (Wq, bloqueo, ρ, throughput) con su impacto económico.

#### Guías de Estilo
- **Tono:** Técnico-financiero
- **Formato:** Tablas con cálculos explícitos y fuentes
- **Longitud:** Extensa

#### Casos de Prueba
- Caso 1: Ingresos − costos > 0 con el λ base → factible (cumple: utilidad de $432,5 M/mes).
- Caso 2: Margen dentro de un rango creíble para un terminal portuario (cumple: 32,7 % operacional, tras el ajuste).
- Caso 3: Punto de equilibrio menor que el volumen esperado (cumple: 61,5 % del volumen).

#### Iteraciones / Feedback
- Iteración 1: Con una tarifa de US$ 65/160 y sin canon ni depreciación, el margen daba 62 % (poco creíble) → se agregaron el canon de concesión variable (US$ 6/veh) y la depreciación de la infraestructura (US$ 40 M en 20 años), y se bajó la tarifa a US$ 50/130 → margen del 32,7 %.
- Iteración 2: Se corrigió el cálculo de la dotación: la jornada legal en 2026 es de 42 h (Ley 40 horas en transición), con 4,2 FTE por puesto 24/7 incluyendo ausentismo.

#### Metadatos
- **Fecha de creación:** 28/11/2026
- **Última modificación:** 28/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

### PC-06: Cálculo analítico de referencia con fórmulas M/M/s

**Versión:** 1.0 – 28/11/2026
**Autor:** Wlvdi

#### Objetivo
Calcular con las fórmulas del ramo una aproximación de ρ, L, Lq, W y Wq por estación, verificar la estabilidad (ρ < 1) y dejar una referencia para comparar con la simulación, demostrando que las fórmulas no capturan el comportamiento real del sistema.

#### Prompt Base
> "Calcula con las formulas del ramo (M/M/1, M/M/s, segun corresponda)
>    una aproximacion de rho, L, Lq, W y Wq para cada estacion por
>    separado, aclarando que es solo una referencia porque el sistema real
>    no cumple los supuestos. Verifica que rho < 1 en todas las
>    estaciones. Guardalo en codigo/analitico.py y en docs/parametros.md."

#### Variables / Placeholders
No aplica

#### Ejemplo de Entrada
Parámetros de `docs/parametros.md` (λ por clase, tiempos de servicio, servidores y probabilidades de ruteo).

#### Ejemplo de Salida Esperada / Obtenida
- Parámetros centralizados en el diccionario `CONFIG` de `codigo/modelo.py` (fuente única para el análisis y la simulación).
- `codigo/analitico.py`: M/M/s con Erlang C (recursión de Erlang B, estable con s grande), M/M/∞ para el patio y λ efectivo ×2 para el despacho; exporta `resultados/analitico.csv`.
- Sección 11 de `docs/parametros.md`: tabla de ρ, L, Lq, W y Wq; ρ < 1 en todas las estaciones (máximo 0,799 en el despacho); comparación con la simulación de prueba: las fórmulas subestiman Wq en 1–2 órdenes de magnitud (por ejemplo, despacho 0,03 h frente a 40 h simuladas).

#### Guías de Estilo
- **Tono:** Técnico
- **Formato:** Código Python comentado + tablas Markdown
- **Longitud:** Media

#### Casos de Prueba
- Caso 1: `python codigo/analitico.py` → imprime la tabla y "ρ < 1 en todas las estaciones: SÍ".
- Caso 2: Little → L = λ·W en cada estación (cumple por construcción; patio L = 28,31 × 72 = 2.038).

#### Iteraciones / Feedback
- Iteración 1: Para el patio (s = 8.000) la fórmula clásica de P0 con factoriales desborda → se usó M/M/∞ (es una estadía sin cola) y Erlang C por recursión para las demás estaciones.

#### Metadatos
- **Fecha de creación:** 28/11/2026
- **Última modificación:** 28/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

---

## v3.0 – Simulación base

### PC-07: Simulación con réplicas, indicadores e intervalos de confianza

**Versión:** 1.0 – 28/11/2026
**Autor:** Rodrigo

#### Objetivo
Ejecutar el modelo CIW del escenario base con varias réplicas independientes, descartar el período de calentamiento y obtener por estación y para el sistema completo los indicadores W, Wq, L, Lq, ρ, throughput, clientes atendidos, bloqueados y rechazados, cada uno con su intervalo de confianza del 95 %. Estos resultados son la línea base para la validación, las pruebas de carga y la comparación con las mejoras.

#### Prompt Base
> "Crea src/simular.py que ejecute el modelo con {N} replicas, descarte
>    el periodo de warm-up y calcule para cada estacion y para el sistema
>    completo: W, Wq, L, Lq, rho (utilizacion), throughput, clientes
>    atendidos, clientes rechazados/perdidos (si hay capacidad finita) y
>    el intervalo de confianza al 95%. Guarda los resultados en
>    resultados/base.csv e imprime una tabla resumen."

#### Variables / Placeholders
- `{N}`: número de réplicas → **10** (piloto definido en `docs/parametros.md`, sección 6).

#### Ejemplo de Entrada
`codigo/modelo.py` (red CIW y `CONFIG`) con T = 120 días, warm-up = 30 días y semillas 1 a 10.

#### Ejemplo de Salida Esperada / Obtenida
- `codigo/simular.py`:
  - Réplicas en paralelo con `multiprocessing` (réplica i → semilla `semilla_base + i`, para usar números aleatorios comunes con los escenarios de mejora).
  - W y Wq: promedio por vehículo, solo los que entraron después del warm-up. W de la estación = espera + servicio + bloqueo; W del sistema = salida del despacho − llegada a la descarga.
  - L y Lq: promedio temporal en la ventana [warm-up, T], incluyendo a los vehículos que siguen dentro al final (registros incompletos de CIW).
  - ρ: tiempo de servicio / (s × horas disponibles); en el despacho solo cuentan las horas de 08:00 a 20:00.
  - Bloqueados (patio lleno) y rechazados reportados por separado, porque el patio bloquea en vez de rechazar.
  - IC 95 % con t de Student y réplicas necesarias para una semi-amplitud ≤ 5 % de la media: n = n₀ · (h₀ / h)².
  - Opciones: `--replicas`, `--dias`, `--warmup-dias`, `--procesos`, `--salida`.
- `resultados/base.csv` (media, desviación, IC 95 %, semi-amplitud relativa y n requerido por estación e indicador) y `resultados/base_replicas.csv` (valor de cada réplica).
- Resultados obtenidos (10 réplicas, ~11 min en paralelo):
  - **Cuello de botella: despacho** → ρ = 0,76 ± 0,13, Wq = 93 ± 47 h, Lq = 3.084 ± 2.082 vehículos.
  - Taller: ρ = 0,70, Wq = 77 ± 30 h. Descarga: Wq = 22,6 ± 3,6 h (tiempo del buque en muelle).
  - Sistema: W = 205 ± 50 h (~8,5 días), throughput = 647 ± 120 veh/día; 0 bloqueos y 0 rechazos (el patio nunca se llenó).
  - Los IC son anchos (h/media entre 15 % y 68 %) porque las llegadas varían mucho entre réplicas (362 a 1.157 veh/día en 90 días, frente a 679 esperados). Cuando superan ~850 veh/día (capacidad del despacho), ρ llega a ~1 y Wq a 170–210 h.

#### Guías de Estilo
- **Tono:** Técnico
- **Formato:** Código Python comentado en español + tabla resumen en consola
- **Longitud:** Media

#### Casos de Prueba
- Caso 1: `python codigo/simular.py --replicas 3 --dias 30 --warmup-dias 8 --salida prueba` → corre en ~1 min e imprime la tabla con IC (cumple).
- Caso 2: Throughput del sistema ≈ 679 veh/día (λ de `docs/parametros.md`) → 647 ± 120, el IC contiene a 679 (cumple).
- Caso 3: Rechazados = 0, porque todas las colas son infinitas salvo el patio, que bloquea (cumple).

#### Iteraciones / Feedback
- Iteración 1: El prompt pedía `src/simular.py`; se creó en `codigo/simular.py` para respetar la estructura del repositorio.
- Iteración 2: `Series.clip(min=0)` falla en pandas 3 → se usó `np.clip`. La tabla impresa se arma directo desde el resumen (el `pivot_table` generaba filas duplicadas).
- Iteración 3: Con 10 réplicas no se alcanza la precisión de ±5 % (harían falta 100–1.800 réplicas). Pendiente de decidir: alargar T (por ejemplo a 1 año) para reducir la variabilidad de las llegadas entre réplicas.

#### Metadatos
- **Fecha de creación:** 28/11/2026
- **Última modificación:** 28/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

---

## v4.0 – Pruebas de carga

### PC-08: Pruebas de carga con λ creciente

**Versión:** 1.0 – 29/11/2026
**Autor:** Wlvdi

#### Objetivo
Aumentar progresivamente la tasa de llegada λ desde el valor base para medir cómo cambian W, Wq, L, Lq y ρ en cada estación, y encontrar el límite de carga del terminal (requisito del enunciado: *"pruebas de carga que busquen determinar límites máximos"*).

#### Prompt Base
> "Crea codigo/pruebas_carga.py que aumente lambda progresivamente desde el
>    valor base hasta {X} veces el valor base (en pasos de {paso}) y para
>    cada nivel calcule W, Wq, L, Lq, rho por estacion. Guarda los
>    resultados en resultados/carga.csv y genera graficos de Wq y rho vs
>    lambda en resultados/graficos/."

#### Variables / Placeholders
- `{X}` → **1,5** (λ hasta 1.019 veh/día). Se eligió porque el despacho se satura en teoría con λ ≈ 1,25 × base; así el rango cubre la zona estable, el límite y la zona saturada.
- `{paso}` → **0,1** (6 niveles: 1,0; 1,1; … 1,5). Con 0,05 el tiempo de cómputo se duplicaba; el script permite agregar niveles intermedios después (`--factores`).

#### Ejemplo de Entrada
Modelo corregido (`codigo/modelo.py`, patio con bloqueo y despacho por turnos) y `indicadores_replica` de `codigo/simular.py`. λ se aumenta haciendo que los buques lleguen más seguido (tiempo entre buques / factor), sin cambiar el tamaño de los lotes. 5 réplicas × 120 días (warm-up de 30) por nivel.

#### Ejemplo de Salida Esperada / Obtenida
- `codigo/pruebas_carga.py`: corridas en paralelo con guardado por (factor, réplica) para retomar si se interrumpe; opciones `--max`, `--paso`, `--factores`, `--replicas`, `--solo-graficos`.
- `resultados/carga.csv` (media e IC 95 % por factor, estación e indicador) y `carga_replicas.csv`.
- Gráficos `06_carga_wq.png` (Wq vs λ, escala log), `07_carga_rho.png` (ρ vs λ) y `08_carga_sistema.png` (W total y throughput vs λ).
- Resultados (37 min de cómputo):
  - **El throughput se estanca en ~800 veh/día** desde λ ≈ 880: lo que entra por encima de eso se acumula dentro del terminal.
  - El despacho pasa de ρ = 0,73 (base) a 0,89 con solo +10 % de λ, y se estabiliza en ~0,95; el taller sigue la misma curva (0,71 → 0,95).
  - El tiempo total en el terminal pasa de ~8 días (base) a ~13 días con +10 % y a ~20 días con +30 % o más.
  - Los autos bloqueados en el SAG (patio lleno) pasan de ~3.300 a ~13.900 en 90 días.
  - La descarga, la inspección y el lavado casi no cambian: el problema está aguas abajo.

#### Guías de Estilo
- **Tono:** Técnico
- **Formato:** Código Python comentado + CSV + gráficos PNG
- **Longitud:** Media

#### Casos de Prueba
- Caso 1: Factor 1,0 → debe reproducir el escenario base (cumple: ρ despacho = 0,73, Wq ≈ 67 h, igual que `base.csv`).
- Caso 2: Factor > capacidad del despacho → el throughput no puede seguir a λ (cumple: se estanca en ~800 veh/día).
- Caso 3: Interrumpir y relanzar → retoma sin repetir corridas (cumple, por el guardado por corrida).

#### Iteraciones / Feedback
- Iteración 1: Se usó como límite teórico 909 veh/día (solo livianos); el resultado mostró que la salida se estancaba antes → se corrigió a **851 veh/día** ponderando el 5 % de pesados (15 min por auto), es decir, saturación en λ ≈ 1,25 × base.
- Iteración 2: Las bandas de IC en escala log hacían ilegible el gráfico de Wq → se quitaron del gráfico (quedan en `carga.csv`) y se separaron las etiquetas directas que se superponían.
- Iteración 3: Con 5 réplicas los valores por nivel son ruidosos (por ejemplo, W a 1,3 × es mayor que a 1,4 ×), porque en la zona saturada el sistema no llega a un estado estable y depende de cómo se agrupan los buques. Se analiza en el paso 4.2.

#### Metadatos
- **Fecha de creación:** 29/11/2026
- **Última modificación:** 29/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

### PC-09: Límites del sistema y eventos especiales

**Versión:** 1.0 – 29/11/2026
**Autor:** Wlvdi

#### Objetivo
A partir de las pruebas de carga, determinar el λ máximo estable, el λ máximo que cumple un nivel de servicio, qué estación colapsa primero y por qué, y simular eventos especiales (hora punta / evento) para medir la fragilidad del terminal.

#### Prompt Base
> "Con resultados/carga.csv determina: el lambda maximo que soporta el
>    sistema antes de volverse inestable, el lambda maximo que cumple un
>    nivel de servicio aceptable (ej: Wq < {tiempo maximo aceptable}),
>    que estacion colapsa primero y por que. Simula tambien un escenario
>    de hora punta o evento especial. Guarda el analisis en
>    docs/pruebas_carga.md."

#### Variables / Placeholders
- `{tiempo maximo aceptable}` → **72 h de espera por camión** (Wq del despacho), porque la tarifa incluye 3 días de patio libres; más allá, el atraso es atribuible al terminal. Criterio complementario: W del sistema ≤ 10 días.

#### Ejemplo de Entrada
`resultados/carga.csv` y `carga_replicas.csv` (PC-08), más dos niveles nuevos (× 1,05 y × 1,15) para precisar los límites.

#### Ejemplo de Salida Esperada / Obtenida
- `codigo/limites.py`: estima los límites **réplica por réplica con el volumen real** que llegó (el número de buques es aleatorio y el λ nominal no basta). Gráfico `10_limites.png`.
- `codigo/escenarios_especiales.py` + eventos en `codigo/modelo.py` (`temporada_alta`, `paro_despacho`): temporada alta (30 días, λ × 1,5) y paro de camioneros (4 días sin despacho). Gráfico `09_eventos_especiales.png`.
- `docs/pruebas_carga.md` con:
  - **λ máximo estable ≈ 850 veh/día (1,25 × base):** simulado 847 ± 13 frente a 851 teórico.
  - **λ máximo con nivel de servicio ≈ 764 veh/día (1,12 × base);** con ~3 % de crecimiento anual se supera en ~4 años.
  - **Colapsa primero el despacho:** menor holgura (+25 %), horario de 12 h, demanda en olas, y colapso que se propaga hacia atrás (patio lleno → SAG bloqueado). El taller es el segundo.
  - **Eventos:** el paro de 4 días lleva el tiempo en el terminal a 16,2 días (normal: 6,8) y tarda ~23 días en recuperarse; la temporada alta lo lleva a 12 días, con el patio lleno ~730 h y sin recuperarse en 45 días.

#### Guías de Estilo
- **Tono:** Técnico-analítico
- **Formato:** Markdown con tablas, gráficos y conclusiones
- **Longitud:** Extensa

#### Casos de Prueba
- Caso 1: Capacidad simulada vs. teórica del despacho → deben coincidir (cumple: 847 ± 13 vs. 851).
- Caso 2: Eventos sin activar → el modelo debe dar registros idénticos al normal (cumple, verificado).
- Caso 3: Paro → ningún despacho dentro del paro y el atraso se despacha al reabrir (cumple: 0 despachos durante el paro; 435 autos el primer día tras reabrir).

#### Iteraciones / Feedback
- Iteración 1: Con el promedio por nivel, el × 1,15 parecía mejor que el × 1,10 (sus réplicas recibieron por azar menos buques) → se pasó a un análisis réplica por réplica con el volumen real.
- Iteración 2: El promedio por nivel sugería un techo de ~800 veh/día, pero mezclaba réplicas saturadas y no saturadas → con solo las saturadas el techo es 847, igual al teórico.
- Iteración 3: El gráfico de eventos tenía la leyenda desplazando los paneles → se movió a nivel de figura.

#### Metadatos
- **Fecha de creación:** 29/11/2026
- **Última modificación:** 29/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

---

## v5.0 – Mejoras

### PC-10: Simulación de los escenarios de mejora

**Versión:** 1.0 – 29/11/2026
**Autor:** Rodrigo

#### Objetivo
Simular cada mejora de `docs/mejoras.md` por separado y la propuesta combinada, con las mismas réplicas y semillas que el escenario base, para comparar sus indicadores con intervalos de confianza. Además, repetir las pruebas de carga con el mejor escenario para medir su nuevo λ máximo y evaluar la mejora flexible (M2) en eventos especiales.

#### Prompt Base
> "Implementa en src/simular_mejoras.py los escenarios de mejora de
>    docs/mejoras.md (cada uno por separado y uno combinado), con las
>    mismas replicas y semillas que la simulacion base. Repite tambien las
>    pruebas de carga para el mejor escenario. Guarda en
>    resultados/mejoras.csv."

#### Variables / Placeholders
No aplica

#### Ejemplo de Entrada
- `docs/mejoras.md`, propuesta elegida por el grupo: M1 (10 cuadrillas) + M3 (3 técnicos) de forma permanente, y M2 (despacho de 06:00 a 22:00) solo en temporada alta o después de un paro.
- Escenario base: `resultados/base_1anio_replicas.csv` (10 réplicas × 1 año + 30 días de warm-up, semillas 1–10).

#### Ejemplo de Salida Esperada / Obtenida
- `codigo/simular_mejoras.py` (el prompt pedía `src/`; se usó `codigo/` para respetar la estructura del repositorio), con checkpoint por corrida:
  - **Escenarios (1 año + 30 días de warm-up):** base, M1, M3 y C = M1 + M3. Usan **números aleatorios comunes**: la semilla *i* trae exactamente los mismos buques en todos los escenarios, así que cada mejora se compara réplica contra réplica con la base. 5 réplicas (semillas 1–5), y 10 para la base y M1 donde la validación lo pidió → `resultados/mejoras.csv` y `mejoras_replicas.csv`.
  - **Validación:** `resultados/mejoras_validez.csv`. Usa el cambio relativo pareado ln(mejora/base): un indicador es válido si el cambio es significativo (t pareado, p < 0,05) o si su IC 95 % es ≤ ±10 %. **Resultado: todos los indicadores clave son válidos.**
  - **Pruebas de carga de C:** λ × 1,2 a 1,8, 3 réplicas × 120 días → `resultados/carga_mejora.csv`.
  - **Eventos con los mismos buques:** base, C y C + M2 flexible en temporada alta y paro de camioneros, 3 réplicas × 120 días → `resultados/eventos_mejora_resumen.csv` y `eventos_mejora_series.csv`.
  - Gráficos `11_mejoras_comparacion.png`, `12_carga_mejora.png` y `13_eventos_mejora.png`.
- `codigo/modelo.py`:
  - `horario_extendido = (inicio, fin, (abre, cierra))`, para activar M2 solo dentro de una ventana de tiempo.
  - `rng_llegadas` (desactivado por defecto): buques y lotes con un generador propio por clase.
- `codigo/escenarios_especiales.py`: la medición de un evento se extrajo a `medir_evento(cfg, ...)`.
- **Resultados (cambio pareado respecto de la base, IC 95 %):**
  - **M1:** ρ del despacho 0,82 → 0,66; Wq del despacho 86 → 34 h (−60 %); Wq del SAG −71 %; bloqueos del SAG ~22.000 → ~130 al año; W del sistema 10,9 → 6,3 días (−39 %). No afecta al taller (+0,4 %, IC ±7 %).
  - **M3:** Wq del taller 114 → 20 h (−82 %). No cambia el despacho ni el W del sistema.
  - **C = M1 + M3:** suma ambos efectos. Wq del despacho −59 %, Wq del taller −82 %, W del sistema 6,5 días (−40 %).
  - **Carga de C:** capacidad simulada de 1.076 veh/día (teórica: 1.063). λ máximo con Wq del despacho ≤ 72 h ≈ 1.011 veh/día (base: 764).
  - **Eventos:** en temporada alta, el tiempo de los autos del evento baja de 12,3 días (base) a 7,0 (C) y 5,6 (C + M2), y las horas con el patio lleno de 650 a 52 y 22. Tras un paro, la recuperación baja de 33 días (base) a 22 (C) y **9 (C + M2)**.

#### Guías de Estilo
- **Tono:** Técnico
- **Formato:** Código Python comentado en español + tablas resumen en consola + gráficos
- **Longitud:** Extensa

#### Casos de Prueba
- Caso 1: `python codigo/simular_mejoras.py --prueba` → corre todas las partes en ~2 min sin errores (cumple).
- Caso 2: Sin `rng_llegadas`, el modelo reproduce exactamente la serie guardada del paro de camioneros, réplica 1 (cumple). Con `rng_llegadas`, la misma semilla trae los mismos 28.250 autos en la base, en C y con M2 (cumple).
- Caso 3: Capacidad simulada de C ≈ teórica (cumple: 1.076 vs. 1.063 veh/día). Throughput igual en todos los escenarios, porque llegan los mismos autos (cumple: cambio de +0,4 %, IC ±1,5 %).
- Caso 4: Las mejoras solo afectan a su estación (cumple: M1 no cambia el taller y M3 no cambia el despacho).

#### Iteraciones / Feedback
- Iteración 1: La primera versión simulaba también M4 y su sensibilidad (−10 % / −30 %), con ~2,5 h de cómputo → se quitaron, porque el grupo solo aplicará M1 + M3 y M2 en eventos.
- Iteración 2: Se pidió no pasar de ~30 min y usar el mínimo de corridas que dé resultados válidos → 5 réplicas por escenario con validación estadística, M2 evaluado solo en eventos, carga con 4 niveles × 3 réplicas y eventos con 3 réplicas. Todas las corridas van en un solo grupo de 8 procesos, de la más lenta a la más rápida (este PC tiene ~5 GB de RAM libre).
- Iteración 3: Con el generador único de CIW, la misma semilla traía buques distintos en cada escenario. El throughput variaba de 621 a 726 veh/día por azar y la validación pedía hasta 271 réplicas → se agregaron números aleatorios comunes (`rng_llegadas`) y la base se volvió a simular con ellos.
- Iteración 4: La prueba t sobre la diferencia en horas no captaba efectos proporcionales (el SAG bajaba en 5 de 5 réplicas, entre 20 % y 86 %, con p = 0,09) → se usó el cociente pareado en escala logarítmica. Solo faltaba acotar el efecto (nulo) de M1 sobre el taller → se agregaron las réplicas 6–10 solo para la base y M1 (10 corridas). Total: 47 corridas, ~25 min de cómputo.
- Iteración 5: En el gráfico de eventos, la curva base venía de los eventos antiguos (otros buques) → se simularon los eventos de la base con los mismos buques. También se separaron las etiquetas que se encimaban y se usó el formato numérico chileno.
- Iteración 6 (revisión de Wlvdi): el prompt pedía simular **cada mejora por separado** y faltaban M2 y M4 como mejoras permanentes → se simularon (5 réplicas cada una; M2 necesitó 10 para acotar su efecto nulo sobre el taller). Resultado: M2 da la menor espera (Wq del despacho −72 %, W = 5,8 días), pero deja ~4.500 bloqueos del SAG al año; M4 rinde como M1. Además: se verificó que la réplica 1 de la base da los mismos 80 indicadores en otro PC (reproducibilidad), se actualizó `docs/mejoras.md` (sección 5 con lo realmente simulado, nueva sección 6 con resultados y la explicación de por qué esta base difiere de `resultados_base.md`, y se quitó la referencia a San Antonio), se rehicieron los logs (el anterior mostraba una validación ya superada) y `--procesos` usa por defecto núcleos − 1.

#### Metadatos
- **Fecha de creación:** 29/11/2026
- **Última modificación:** 29/11/2026 (revisión)
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

---

## v3.0 – Simulación base (card agregada después)

### PC-11: Implementación del modelo de colas en CIW

**Versión:** 1.2 – 29/11/2026
**Autor:** Wlvdi

#### Objetivo
Traducir el modelo de `docs/modelo.md` a código ejecutable con la librería CIW, con todos los parámetros de `docs/parametros.md` centralizados en una configuración fácil de modificar, para usarlo en la simulación base, las pruebas de carga y las mejoras.

#### Prompt Base
> "Implementa en codigo/modelo.py la red de colas de docs/modelo.md con la
>    libreria ciw, usando los parametros de docs/parametros.md. Deja todos
>    los parametros en un diccionario/config al inicio para poder variarlos
>    facilmente. Usa semillas (ciw.seed) para reproducibilidad. Comenta el
>    codigo en espanol."

#### Variables / Placeholders
No aplica

#### Ejemplo de Entrada
`docs/modelo.md` (7 estaciones, 2 clases, ruteo, lotes por buque, patio con capacidad finita, horario del despacho) y `docs/parametros.md` (λ, tiempos de servicio, servidores, T, warm-up, réplicas).

#### Ejemplo de Salida Esperada / Obtenida
- `codigo/modelo.py` con:
  - `CONFIG`: diccionario al inicio con todos los parámetros, comentado en español.
  - `nueva_config(...)`: crea escenarios sin modificar el original (por ejemplo, `nueva_config(servidores__despacho=10)`).
  - `construir_red(cfg)`: red CIW con llegadas en lote (`Pmf`), dos clases, distribuciones triangular y lognormal, matrices de ruteo por clase, patio con capacidad 0 en cola (bloqueo) y despacho con `ciw.Schedule` de 08:00 a 20:00.
  - `simular(cfg, semilla)` con `ciw.seed` y `registros(q, warmup_h)` → DataFrame de pandas.
- `codigo/analitico.py` pasa a leer el mismo `CONFIG` (se eliminó `parametros.py` para tener una sola fuente de parámetros).
- Prueba de 40 días: el modelo corre y entrega Wq por estación (descarga ~22 h, despacho ~25 h, taller ~47 h).

#### Guías de Estilo
- **Tono:** Técnico
- **Formato:** Código Python comentado en español
- **Longitud:** Media (~300 líneas)

#### Casos de Prueba
- Caso 1: `python codigo/modelo.py` → corre 40 días sin errores e imprime el resumen por estación (cumple).
- Caso 2: Misma semilla → mismos resultados (cumple; verificado incluso entre dos PC distintos).
- Caso 3: Versión optimizada vs. CIW original → registros idénticos con la misma semilla (cumple, con y sin bloqueo).

#### Iteraciones / Feedback
- Iteración 1: El conteo de despachos por día daba 550 (esperado ~679) → se contaron los despachos ocurridos en la ventana medida y se comprobó que la diferencia era variabilidad entre semillas (pocos buques en 30 días).
- Iteración 2: El modelo era muy lento (1 año ≈ 20+ min por réplica) porque CIW recorre los 8.000 servidores del patio en cada evento → se agregaron `NodoRapido` (FIFO sin copiar la cola) y `NodoPatio` (heap de salidas): ~7 veces más rápido con resultados idénticos.
- Iteración 3: La serie de tiempo mostró que el patio real superaba los 8.000 puestos (los autos que esperan camión liberaban su estacionamiento) → el despacho pasó a tener cola 0 (el auto espera bloqueado en el patio) y se creó `NodoDespacho`, porque CIW no actualiza la capacidad ni libera bloqueados en los cambios de turno.
- Iteración 4: Se agregaron después los eventos especiales (`temporada_alta`, `paro_despacho`), el horario extendido y los números aleatorios comunes (`rng_llegadas`), todos desactivados por defecto.

#### Metadatos
- **Fecha de creación:** 28/11/2026
- **Última modificación:** 29/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5

---

## v5.0 – Mejoras (card agregada después)

### PC-12: Propuesta de mejoras

**Versión:** 1.1 – 29/11/2026
**Autor:** Rodrigo

#### Objetivo
A partir del diagnóstico de la simulación base y de las pruebas de carga, proponer mejoras concretas para los cuellos de botella del terminal, con su costo en CLP, su impacto esperado y la forma de modelarlas en CIW, para luego simularlas (paso 5.2).

#### Prompt Base
> "Con base en docs/resultados_base.md y docs/pruebas_carga.md propone
>    al menos 3 mejoras concretas (ej: agregar servidores en el cuello de
>    botella, reasignar personal, reducir tiempos de servicio con
>    tecnologia, cambiar disciplina de la cola, separar flujos por tipo de
>    cliente). Para cada una indica el costo estimado en CLP, el impacto
>    esperado y como se modela en ciw. Guardalo en docs/mejoras.md."

#### Variables / Placeholders
No aplica

#### Ejemplo de Entrada
`docs/resultados_base.md` (despacho como cuello de botella, taller como segundo punto crítico), `docs/pruebas_carga.md` (λ máximo estable ≈ 850 veh/día, λ máximo con servicio ≈ 764 veh/día, eventos) y supuestos de costos de `docs/parametros.md` (sección 10).

#### Ejemplo de Salida Esperada / Obtenida
- `docs/mejoras.md` con:
  - **Diagnóstico** de los 4 problemas a resolver (despacho, propagación del atraso al patio y al SAG, fragilidad ante eventos, taller).
  - **4 mejoras** con costo mensual, inversión, volumen necesario para pagarse, impacto esperado y código CIW: **M1** 10 cuadrillas de despacho ($10,4 M/mes), **M2** despacho de 06:00 a 22:00 ($14,8 M/mes), **M3** tercer técnico de taller ($7,1 M/mes) y **M4** agendamiento de camiones ($8,7 M/mes + $95 M).
  - **Propuesta C:** M1 + M3 permanentes y M2 solo en temporada alta o después de un paro (~$19,7 M/mes).
  - **Alternativas descartadas** y por qué (ampliar el patio, más inspectores SAG, prioridad a livianos, etc.).
  - Resumen comparativo y beneficios frente a costos (todas se pagan reteniendo menos del 2 % del volumen).

#### Guías de Estilo
- **Tono:** Técnico-económico
- **Formato:** Markdown con tablas de costos e impacto y bloques de código CIW
- **Longitud:** Extensa

#### Casos de Prueba
- Caso 1: Al menos 3 mejoras con costo en CLP, impacto y modelado en CIW (cumple: 4 mejoras + 1 combinada).
- Caso 2: Los escenarios se pueden construir con `nueva_config` sin errores (cumple: probados en una corrida corta de 12 días).
- Caso 3: Las estimaciones se confirman al simular (cumple en el paso 5.2: por ejemplo, Wq del despacho con M1 estimado ~30–45 h, simulado 34 h).

#### Iteraciones / Feedback
- Iteración 1: Se detectó que mejorar solo el despacho deja al taller como nuevo límite (~925 veh/día) → la propuesta combina el despacho con el tercer técnico (M3).
- Iteración 2 (revisión de Wlvdi): se quitó la referencia a San Antonio, se actualizó la sección 5 con lo realmente simulado y se agregó la sección 6 con los resultados del paso 5.2.
- Nota: el texto del Prompt Base corresponde al prompt definido en la guía del paso 5.1; confirmar con el autor si lo modificó al usarlo.

#### Metadatos
- **Fecha de creación:** 29/11/2026
- **Última modificación:** 29/11/2026
- **Contexto de uso:** Trabajo 2 – Desempeño de Sistemas (INFB8091), UTEM
- **Agente / Modelo usado:** Claude Code – Claude Opus 5.5
