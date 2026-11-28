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
- Tercera propuesta (temas de autos): taller de servicio técnico de concesionario (recomendado) y, como alternativa más rebuscada, terminal de autos importados en el Puerto de San Antonio.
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
Proceso elegido (terminal de vehículos inspirado en el Puerto de San Antonio), requisitos del enunciado y fórmulas de la cátedra (M/M/1, M/M/s, M/M/1/k).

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
