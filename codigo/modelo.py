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
import heapq
import math
import random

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

    # --- Eventos especiales (None = operación normal) ---
    # Temporada alta: (hora_inicio, hora_fin, factor) -> buques factor veces más seguidos
    "temporada_alta": None,
    # Paro de transporte: (hora_inicio, hora_fin) -> el despacho no opera
    "paro_despacho": None,
    # Horario extendido temporal (mejora M2 flexible): (hora_inicio, hora_fin, (abre, cierra))
    # -> los días que empiezan dentro de la ventana el despacho opera con ese horario
    "horario_extendido": None,

    # --- Números aleatorios comunes ---
    # True: buques y lotes usan un generador propio derivado de la semilla, así
    # que la réplica i trae los mismos buques en todos los escenarios y se pueden
    # comparar réplica contra réplica (lo usa codigo/simular_mejoras.py).
    # False (por defecto): generador único de CIW, como en los resultados base.
    "rng_llegadas": False,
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


class LlegadaBuques(ciw.dists.Distribution):
    """
    Tiempo entre buques exponencial cuya media cambia en una ventana de tiempo
    (temporada alta). Fuera de la ventana es idéntica a Exponential(1/media).
    Por defecto usa el generador de CIW (random), así que respeta ciw.seed; con
    rng usa un generador propio (números aleatorios comunes, ver rng_llegadas).
    """

    def __init__(self, media_h, t_ini=None, t_fin=None, factor=1.0, rng=None):
        self.media_h, self.t_ini, self.t_fin, self.factor = media_h, t_ini, t_fin, factor
        self.rng = rng or random

    def sample(self, t=None, ind=None):
        media = self.media_h
        if self.t_ini is not None and t is not None and self.t_ini <= t < self.t_fin:
            media = self.media_h / self.factor
        return self.rng.expovariate(1 / media)

    def __repr__(self):
        return f"LlegadaBuques({self.media_h}, {self.t_ini}, {self.t_fin}, {self.factor})"


class LoteBuque(ciw.dists.Distribution):
    """Vehículos por buque (Pmf) con generador propio (números aleatorios comunes)."""

    def __init__(self, valores, probs, rng):
        self.valores, self.probs, self.rng = list(valores), list(probs), rng

    def sample(self, t=None, ind=None):
        return self.rng.choices(self.valores, weights=self.probs)[0]

    def __repr__(self):
        return f"LoteBuque({self.valores}, {self.probs})"


def _horario_despacho(cfg):
    """
    Horario del despacho. Normal: ciclo diario [0 | s | 0] con cambios a las
    abre/cierra/24 h. Con paro u horario extendido temporal: se arma el
    calendario completo día a día; los turnos que caen dentro del paro quedan
    con 0 cuadrillas y los días dentro de la ventana de horario extendido usan
    ese horario.
    """
    s = cfg["servidores"]["despacho"]
    abre, cierra = cfg["horario_despacho"]
    paro, ext = cfg.get("paro_despacho"), cfg.get("horario_extendido")
    if not paro and not ext:
        return ciw.Schedule(numbers_of_servers=[0, s, 0], shift_end_dates=[abre, cierra, 24])
    dias = int(math.ceil(cfg["t_sim_h"] / 24)) + 1
    numeros, fines = [], []
    for d in range(dias):
        b = d * 24
        a, c = abre, cierra
        if ext and ext[0] <= b < ext[1]:          # día dentro de la ventana extendida
            a, c = ext[2]
        abierto = not (paro and paro[0] < b + c and b + a < paro[1])  # turno toca el paro -> cerrado
        numeros += [0, s if abierto else 0, 0]
        fines += [b + a, b + c, b + 24]
    return ciw.Schedule(numbers_of_servers=numeros, shift_end_dates=fines)


def construir_red(cfg=CONFIG, semilla=None):
    """
    Crea la red de CIW a partir de una configuración. Con cfg["rng_llegadas"],
    los buques y sus lotes usan un generador propio por clase, derivado de la
    semilla: la misma semilla trae exactamente los mismos buques en todos los
    escenarios (números aleatorios comunes).
    """
    s = cfg["servidores"]
    abre, cierra = cfg["horario_despacho"]
    # Horario diario del despacho (se repite cada 24 h)
    horario = _horario_despacho(cfg)
    comunes = cfg.get("rng_llegadas") and semilla is not None

    llegadas, lotes, servicios, ruteo = {}, {}, {}, {}
    for k, c in enumerate(CLASES):
        # Solo se llega al nodo 1 (descarga); el resto recibe flujo interno
        ta = cfg.get("temporada_alta") or (None, None, 1.0)
        valores, probs = cfg["lote"][c]
        if comunes:
            # Un generador para los tiempos entre buques y otro para los lotes, por clase
            rng_t = random.Random(semilla * 1000 + 2 * k)
            rng_l = random.Random(semilla * 1000 + 2 * k + 1)
            dist = LlegadaBuques(cfg["tiempo_entre_buques_h"], *ta, rng=rng_t)
            lote = LoteBuque(valores, probs, rng_l)
        else:
            if cfg.get("temporada_alta"):
                dist = LlegadaBuques(cfg["tiempo_entre_buques_h"], *ta)
            else:
                dist = ciw.dists.Exponential(1 / cfg["tiempo_entre_buques_h"])
            lote = ciw.dists.Pmf(valores, probs)
        llegadas[c] = [dist] + [None] * 6
        lotes[c] = [lote] + [ciw.dists.Deterministic(1)] * 6
        servicios[c] = [_distribucion(cfg["servicio"][c][n]) for n in NODOS]
        ruteo[c] = _matriz_ruteo(cfg, c)

    return ciw.create_network(
        arrival_distributions=llegadas,
        batching_distributions=lotes,
        service_distributions=servicios,
        routing=ruteo,
        number_of_servers=[s["descarga"], s["inspeccion"], s["taller"], s["sag"],
                           s["lavado"], s["patio"], horario],
        # Patio sin cola: si está lleno, el auto bloquea la estación anterior (SAG).
        # Despacho sin cola: el auto que terminó su estadía ESPERA EN SU
        # ESTACIONAMIENTO (bloqueado en el patio) hasta que una cuadrilla lo toma.
        # Así la ocupación del patio = autos en estadía + autos esperando camión.
        queue_capacities=[float("inf")] * 5 + [0, 0],
    )


# =============================================================================
# Optimizaciones de rendimiento (mismos resultados, varias veces más rápido)
# =============================================================================
class NodoRapido(ciw.Node):
    """
    Nodo FIFO más rápido. CIW, para elegir al próximo cliente, arma una lista
    con TODA la cola y luego toma el primero. Con miles de autos en cola
    (llegada de un buque) eso es lento. Aquí se toma directamente al primero
    que no está siendo atendido: es exactamente lo que hace FIFO.
    """

    def choose_next_customer(self):
        for individuos in self.individuals:
            for ind in individuos:
                if not ind.server:
                    return ind
        return None


class NodoPatio(NodoRapido):
    """
    Nodo del patio (miles de servidores).

    CIW recalcula en cada evento cuál es el próximo vehículo en terminar su
    servicio recorriendo TODOS los servidores (8.000). Aquí se mantiene una
    cola de prioridad (heap) con la hora de salida de cada vehículo del patio,
    por lo que encontrar el próximo es inmediato.
    Validado: misma semilla -> registros idénticos a CIW sin optimizar.
    """

    def __init__(self, *args, **kwargs):
        self._heap = []          # (hora_fin_servicio, id_vehiculo, vehiculo)
        self._dentro = set()     # ids de vehículos actualmente en el patio
        super().__init__(*args, **kwargs)

    def accept(self, next_individual, *args, **kwargs):
        resultado = super().accept(next_individual, *args, **kwargs)
        if next_individual.server is not None:
            self._dentro.add(next_individual.id_number)
            heapq.heappush(self._heap, (next_individual.service_end_date,
                                        next_individual.id_number, next_individual))
        return resultado

    def release(self, next_individual, *args, **kwargs):
        self._dentro.discard(next_individual.id_number)
        return super().release(next_individual, *args, **kwargs)

    def _valido(self, entrada):
        fecha, ident, ind = entrada
        return (ident in self._dentro and not ind.is_blocked
                and ind.service_end_date == fecha and fecha >= self.now)

    def update_next_end_service_with_server(self):
        heap = self._heap
        while heap and not self._valido(heap[0]):
            heapq.heappop(heap)                  # descarta entradas obsoletas
        if not heap:
            return
        fecha = heap[0][0]
        # Empates exactos (muy raros): CIW los devuelve todos juntos
        iguales = []
        while heap and heap[0][0] == fecha:
            e = heapq.heappop(heap)
            if self._valido(e):
                iguales.append(e)
        for e in iguales:
            heapq.heappush(heap, e)
        self.possible_next_events["end_service"] = ([e[2] for e in iguales], fecha)


class _CapacidadPorTurno:
    """
    Corrige dos limitaciones de CIW en nodos con horario y capacidad finita:
      1) CIW fija la capacidad del nodo (cola + servidores) al inicio y no la
         actualiza en los cambios de turno. El despacho parte cerrado (0
         cuadrillas a las 00:00), así que quedaría con capacidad 0 para siempre.
      2) Al abrir un turno, CIW no libera a los vehículos bloqueados esperando
         entrar a este nodo.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._capacidad_cola = self.node_capacity - self.c

    def change_shift(self):
        super().change_shift()
        self.node_capacity = self._capacidad_cola + self.c
        # Al abrir: entran los que esperaban, en orden de llegada a la espera
        while self.len_blocked_queue > 0 and self.number_of_individuals < self.node_capacity:
            antes = self.len_blocked_queue
            self.release_blocked_individual()
            if self.len_blocked_queue == antes:
                break


class NodoDespacho(_CapacidadPorTurno, NodoRapido):
    """Despacho optimizado con capacidad que sigue el horario."""


class NodoDespachoCIW(_CapacidadPorTurno, ciw.Node):
    """Despacho con CIW original (para validar las optimizaciones)."""


# =============================================================================
# Simulación
# =============================================================================
def simular(cfg=CONFIG, semilla=None, t_sim_h=None, optimizado=True):
    """Ejecuta una réplica y devuelve el objeto Simulation de CIW."""
    if semilla is None:
        semilla = cfg["semilla_base"]
    ciw.seed(semilla)
    # Nodos optimizados (ver NodoRapido y NodoPatio); optimizado=False usa CIW puro
    if optimizado:
        tipos = [NodoRapido] * 5 + [NodoPatio, NodoDespacho]
    else:
        tipos = [ciw.Node] * 6 + [NodoDespachoCIW]
    q = ciw.Simulation(construir_red(cfg, semilla), node_class=tipos)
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
