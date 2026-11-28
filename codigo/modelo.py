"""
Modelo de colas del terminal de vehículos importados, implementado con CIW.

Red de 7 estaciones (ver docs/modelo.md):

    Buque (lote) -> 1 Descarga -> 2 Inspección daños -> [3 Taller] -> 4 SAG <-> 5 Lavado
                 -> 6 Patio (capacidad finita, bloquea) -> 7 Despacho madrina (08:00-20:00)

Dos clases de cliente: 'liv' (livianos) y 'pes' (pesados).
Unidad de tiempo: HORAS. Los parámetros están justificados en docs/parametros.md.

Uso rápido:
    python codigo/modelo.py              # corre una simulación corta de prueba
Uso desde otros scripts:
    from modelo import CONFIG, nueva_config, simular, registros
"""
import copy
import math

import ciw
import pandas as pd

# =============================================================================
# CONFIGURACIÓN (modificar aquí para crear escenarios)
# =============================================================================
CONFIG = {
    # --- Llegadas: buques que traen lotes de vehículos ---
    "tiempo_entre_buques_h": 105.1,      # media de la exponencial (≈ 4,4 días)
    "lote": {                            # vehículos por buque: (valores, probabilidades)
        "liv": ([1000, 2000, 3000, 4500, 6000], [0.20, 0.30, 0.25, 0.15, 0.10]),
        "pes": ([50, 100, 150, 250, 350],       [0.20, 0.30, 0.25, 0.15, 0.10]),
    },

    # --- Servidores por estación ---
    "servidores": {
        "descarga": 30,      # conductores Ro-Ro
        "inspeccion": 8,     # inspectores de daños (tarja)
        "taller": 2,         # técnicos
        "sag": 3,            # inspectores SAG
        "lavado": 2,         # boxes de lavado
        "patio": 8000,       # estacionamientos (capacidad K)
        "despacho": 8,       # cuadrillas de carga a camión madrina
    },
    "horario_despacho": (8, 20),         # el despacho solo opera entre estas horas

    # --- Tiempos de servicio ---
    # ("tri", a, m, b)        -> triangular en MINUTOS (mín, moda, máx)
    # ("logn", media_h, sigma) -> lognormal con media en HORAS
    "servicio": {
        "liv": {
            "descarga":   ("tri", 10, 15, 22),
            "inspeccion": ("tri", 4, 5, 7),
            "taller":     ("logn", 1.5, 0.6),
            "sag":        ("tri", 1.5, 2, 3),
            "lavado":     ("tri", 20, 30, 40),
            "patio":      ("logn", 72, 0.5),
            "despacho":   ("tri", 4, 6, 9),
        },
        "pes": {
            "descarga":   ("tri", 20, 30, 45),
            "inspeccion": ("tri", 6, 8, 11),
            "taller":     ("logn", 3.0, 0.6),
            "sag":        ("tri", 8, 12, 18),
            "lavado":     ("tri", 45, 60, 90),
            "patio":      ("logn", 72, 0.5),
            "despacho":   ("tri", 10, 15, 20),
        },
    },

    # --- Ruteo ---
    "p_dano":   {"liv": 0.03, "pes": 0.06},   # inspección -> taller
    "p_lavado": {"liv": 0.04, "pes": 0.15},   # SAG -> lavado (y vuelve a SAG)

    # --- Simulación ---
    "t_sim_h": 120 * 24,     # 120 días
    "warmup_h": 30 * 24,     # 30 días de calentamiento
    "replicas": 10,
    "semilla_base": 1,       # réplica i usa la semilla semilla_base + i
}

# Orden de los nodos en CIW (nodo 1 = índice 0)
NODOS = ["descarga", "inspeccion", "taller", "sag", "lavado", "patio", "despacho"]
NOMBRES = {
    "descarga": "Descarga Ro-Ro", "inspeccion": "Inspección daños", "taller": "Taller",
    "sag": "Control SAG", "lavado": "Lavado", "patio": "Patio", "despacho": "Despacho madrina",
}
CLASES = ["liv", "pes"]


# =============================================================================
# Utilidades de configuración
# =============================================================================
def nueva_config(**cambios):
    """
    Copia CONFIG y aplica cambios. Para claves anidadas usar '__':
        nueva_config(servidores__despacho=10, tiempo_entre_buques_h=80)
    """
    cfg = copy.deepcopy(CONFIG)
    for clave, valor in cambios.items():
        partes = clave.split("__")
        destino = cfg
        for p in partes[:-1]:
            destino = destino[p]
        if partes[-1] not in destino:
            raise KeyError(f"Parámetro desconocido: {clave}")
        destino[partes[-1]] = valor
    return cfg


def servicio_medio_h(spec):
    """Tiempo medio de servicio (horas) de una especificación."""
    if spec[0] == "tri":
        return (spec[1] + spec[2] + spec[3]) / 3 / 60
    if spec[0] == "logn":
        return spec[1]
    raise ValueError(f"Distribución desconocida: {spec}")


def lote_medio(cfg, clase):
    valores, probs = cfg["lote"][clase]
    return sum(v * p for v, p in zip(valores, probs))


def lambda_clase(cfg, clase):
    """Tasa media de llegada (vehículos/h) de una clase."""
    return lote_medio(cfg, clase) / cfg["tiempo_entre_buques_h"]


# =============================================================================
# Construcción de la red CIW
# =============================================================================
def _distribucion(spec):
    """Convierte una especificación del CONFIG en una distribución de CIW (horas)."""
    if spec[0] == "tri":
        _, a, m, b = spec
        return ciw.dists.Triangular(a / 60, m / 60, b / 60)
    if spec[0] == "logn":
        _, media, sigma = spec
        mu = math.log(media) - sigma ** 2 / 2   # parámetro de la normal subyacente
        return ciw.dists.Lognormal(mu, sigma)
    raise ValueError(f"Distribución desconocida: {spec}")


def _matriz_ruteo(cfg, clase):
    """Matriz de transición 7x7 (floats). Lo que falta para sumar 1 = salir."""
    pd_, pl = cfg["p_dano"][clase], cfg["p_lavado"][clase]
    m = [[0.0] * 7 for _ in range(7)]
    m[0][1] = 1.0                  # descarga -> inspección
    m[1][2] = pd_                  # inspección -> taller (daño)
    m[1][3] = 1.0 - pd_            # inspección -> SAG
    m[2][3] = 1.0                  # taller -> SAG
    m[3][4] = pl                   # SAG -> lavado
    m[3][5] = 1.0 - pl             # SAG -> patio
    m[4][3] = 1.0                  # lavado -> SAG (re-inspección)
    m[5][6] = 1.0                  # patio -> despacho
    return m                       # despacho -> sale (fila de ceros)


def construir_red(cfg=CONFIG):
    """Crea la red de CIW a partir de una configuración."""
    s = cfg["servidores"]
    abre, cierra = cfg["horario_despacho"]
    # Horario diario del despacho (se repite cada 24 h)
    horario = ciw.Schedule(numbers_of_servers=[0, s["despacho"], 0],
                           shift_end_dates=[abre, cierra, 24])

    llegadas, lotes, servicios, ruteo = {}, {}, {}, {}
    for c in CLASES:
        # Solo se llega al nodo 1 (descarga); el resto recibe flujo interno
        llegadas[c] = [ciw.dists.Exponential(1 / cfg["tiempo_entre_buques_h"])] + [None] * 6
        valores, probs = cfg["lote"][c]
        lotes[c] = [ciw.dists.Pmf(valores, probs)] + [ciw.dists.Deterministic(1)] * 6
        servicios[c] = [_distribucion(cfg["servicio"][c][n]) for n in NODOS]
        ruteo[c] = _matriz_ruteo(cfg, c)

    return ciw.create_network(
        arrival_distributions=llegadas,
        batching_distributions=lotes,
        service_distributions=servicios,
        routing=ruteo,
        number_of_servers=[s["descarga"], s["inspeccion"], s["taller"], s["sag"],
                           s["lavado"], s["patio"], horario],
        # El patio no tiene cola: si está lleno, el auto bloquea la estación anterior
        queue_capacities=[float("inf")] * 5 + [0, float("inf")],
    )


# =============================================================================
# Simulación
# =============================================================================
def simular(cfg=CONFIG, semilla=None, t_sim_h=None):
    """Ejecuta una réplica y devuelve el objeto Simulation de CIW."""
    if semilla is None:
        semilla = cfg["semilla_base"]
    ciw.seed(semilla)
    q = ciw.Simulation(construir_red(cfg))
    q.simulate_until_max_time(t_sim_h or cfg["t_sim_h"])
    return q


def registros(q, warmup_h=0.0):
    """
    Registros de servicio completados como DataFrame, descartando los de
    clientes que llegaron al sistema durante el warm-up.
    Tiempos en horas.
    """
    filas = []
    for r in q.get_all_records():
        filas.append({
            "id": r.id_number,
            "clase": r.customer_class,
            "nodo": r.node,
            "estacion": NODOS[r.node - 1],
            "llegada": r.arrival_date,
            "espera": r.waiting_time,          # Wq individual
            "servicio": r.service_time,
            "bloqueo": r.time_blocked,         # tiempo bloqueado por patio lleno
            "inicio": r.service_start_date,
            "fin": r.service_end_date,
            "salida": r.exit_date,
            "destino": r.destination,          # -1 = sale del sistema
        })
    df = pd.DataFrame(filas)
    # Momento en que cada vehículo entró al sistema (llegada al nodo 1)
    entrada = df[df["nodo"] == 1].set_index("id")["llegada"]
    df["entrada_sistema"] = df["id"].map(entrada)
    return df[df["entrada_sistema"] >= warmup_h].reset_index(drop=True)


# =============================================================================
# Prueba rápida
# =============================================================================
if __name__ == "__main__":
    import time

    dias, warmup_dias = 40, 10
    print(f"Simulación de prueba: {dias} días (warm-up {warmup_dias}), semilla 1")
    t0 = time.time()
    sim = simular(CONFIG, semilla=1, t_sim_h=dias * 24)
    df = registros(sim, warmup_h=warmup_dias * 24)
    print(f"Tiempo de cómputo: {time.time() - t0:.1f} s\n")

    resumen = df.groupby("estacion", sort=False).agg(
        atenciones=("id", "size"),
        Wq_media_h=("espera", "mean"),
        Wq_max_h=("espera", "max"),
        servicio_medio_h=("servicio", "mean"),
        bloqueo_total_h=("bloqueo", "sum"),
    ).reindex(NODOS).rename(index=NOMBRES)
    print(resumen.round(3).to_string())

    # Throughput: despachos OCURRIDOS después del warm-up (sin importar cuándo entró el auto)
    despachados = sum(1 for r in sim.get_all_records()
                      if r.node == 7 and r.service_end_date >= warmup_dias * 24)
    print(f"\nVehículos despachados por día: {despachados / (dias - warmup_dias):.0f}"
          f"  (esperado ≈ {sum(lambda_clase(CONFIG, c) for c in CLASES) * 24:.0f})")
