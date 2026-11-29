"""
Simulación del escenario base con N réplicas e intervalos de confianza al 95 %.

Para cada estación y para el sistema completo calcula:
    W, Wq, L, Lq, rho, throughput, clientes atendidos,
    clientes bloqueados (patio lleno) y clientes rechazados.

Definiciones (ventana de observación = [warm-up, T]):
    - W, Wq  : promedio por vehículo (horas). Solo vehículos que ENTRARON al
               sistema después del warm-up y que completaron la estación.
               W de una estación = espera + servicio + tiempo bloqueado.
               W del sistema = salida del despacho - llegada a la descarga;
               Wq del sistema = W - suma de los tiempos de servicio
               (todo lo que no es servicio: colas + bloqueo).
    - L, Lq  : promedio TEMPORAL del número de vehículos en la estación / en
               cola dentro de la ventana (incluye a los que siguen dentro al
               terminar la simulación).
    - rho    : tiempo de servicio / capacidad disponible (s x horas abiertas).
               En el despacho solo cuentan las horas de 08:00 a 20:00.
    - throughput : servicios terminados por día dentro de la ventana.
    - atendidos  : servicios terminados dentro de la ventana.
    - bloqueo    : horas promedio por vehículo retenido en la estación porque
                   la siguiente estaba llena (en el SAG = patio lleno).
    - bloqueados : vehículos que quedaron retenidos porque el patio estaba
                   lleno (el modelo bloquea en vez de rechazar).

Espera por camión: en el modelo el despacho no tiene cola; el vehículo que
terminó su estadía espera BLOQUEADO EN SU ESTACIONAMIENTO del patio hasta que
una cuadrilla lo toma (así ocupa espacio físico, como en la realidad). Para
reportar, ese tiempo se atribuye al despacho: Wq/Lq del despacho = espera por
camión; W/L del patio = solo la estadía (72 h).
    - rechazados : llegadas rechazadas por cola llena (0 si todas las colas
                   son infinitas; se reporta para dejarlo verificado).

El intervalo de confianza usa la t de Student con n-1 grados de libertad.
También se informa cuántas réplicas harían falta para que la semi-amplitud
sea <= 5 % de la media:  n = n0 * (h0 / h)^2  (docs/parametros.md, sección 6).

Las réplicas se ejecutan en paralelo (multiprocessing). La réplica i usa la
semilla semilla_base + i, igual que en las simulaciones de mejoras
(números aleatorios comunes).

Uso:
    python codigo/simular.py                       # 10 réplicas, 120 días, warm-up 30
    python codigo/simular.py --replicas 4 --dias 40 --warmup-dias 10   # prueba rápida
Salidas:
    resultados/base.csv           resumen: media, desviación, IC 95 % por indicador
    resultados/base_replicas.csv  valor de cada indicador en cada réplica
"""
import argparse
import math
import os
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy import stats

from modelo import CONFIG, NODOS, NOMBRES, nueva_config, simular

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SISTEMA = "sistema"

# (clave, unidad) en el orden en que se reportan
INDICADORES = [
    ("W", "h"),
    ("Wq", "h"),
    ("L", "veh"),
    ("Lq", "veh"),
    ("rho", "-"),
    ("bloqueo", "h"),
    ("throughput", "veh/día"),
    ("atendidos", "veh"),
    ("bloqueados", "veh"),
    ("ocupacion_fisica", "veh"),
    ("rechazados", "veh"),
]
UNIDADES = dict(INDICADORES)


# =============================================================================
# Indicadores de una réplica
# =============================================================================
def _solape(ini, fin, a, b):
    """Duración de la intersección de [ini, fin] con [a, b] (vectorizado)."""
    return np.clip(np.minimum(fin, b) - np.maximum(ini, a), 0, None)


def _horas_abiertas(abre, cierra, a, b):
    """Horas del despacho abiertas dentro de [a, b] (horario diario)."""
    total = 0.0
    for dia in range(int(a // 24), int(math.ceil(b / 24)) + 1):
        total += max(0.0, min(dia * 24 + cierra, b) - max(dia * 24 + abre, a))
    return total


def _a_dataframe(q):
    """Todos los registros (completos, incompletos y rechazos) como DataFrame."""
    filas = [{
        "tipo": r.record_type,
        "id": r.id_number,
        "nodo": r.node,
        "llegada": r.arrival_date,
        "espera": r.waiting_time,
        "inicio": r.service_start_date,
        "servicio": r.service_time,
        "fin": r.service_end_date,
        "bloqueo": r.time_blocked,
        "salida": r.exit_date,
    } for r in q.get_all_records(only=["service", "rejection"], include_incomplete=True)]
    # Columnas explícitas: si no llegó ningún buque, el DataFrame queda vacío pero válido
    df = pd.DataFrame(filas, columns=["tipo", "id", "nodo", "llegada", "espera", "inicio",
                                      "servicio", "fin", "bloqueo", "salida"])
    # CIW usa None en los registros incompletos -> NaN
    for col in ["llegada", "espera", "inicio", "servicio", "fin", "bloqueo", "salida"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def indicadores_replica(cfg, semilla):
    """Ejecuta una réplica y devuelve {(estacion, indicador): valor}."""
    T, w0 = cfg["t_sim_h"], cfg["warmup_h"]
    dur, dias = T - w0, (T - w0) / 24

    q = simular(cfg, semilla=semilla)
    df = _a_dataframe(q)

    rech = df[df["tipo"] == "rejection"]
    df = df[df["tipo"] != "rejection"].copy()

    # Momento de entrada al sistema de cada vehículo (llegada a la descarga)
    entrada = df[df["nodo"] == 1].groupby("id")["llegada"].min()
    df["entrada"] = df["id"].map(entrada)

    # Para los que siguen dentro al final: lo que no ocurrió se cierra en T
    inicio = df["inicio"].fillna(T)
    fin = df["fin"].fillna(T)
    salida = df["salida"].fillna(T)
    df["t_sistema"] = _solape(df["llegada"], salida, w0, T)   # en la estación
    df["t_cola"] = _solape(df["llegada"], inicio, w0, T)      # esperando
    df["t_servicio"] = _solape(inicio, fin, w0, T)            # siendo atendido
    df["t_bloqueo"] = _solape(fin, salida, w0, T)              # bloqueado (terminó, no puede salir)

    completos = df[df["tipo"] == "service"]
    obs = completos[completos["entrada"] >= w0]                  # para W y Wq
    terminados = completos[(completos["fin"] >= w0) & (completos["fin"] <= T)]

    s = cfg["servidores"]
    abre, cierra = cfg["horario_despacho"]
    res = {}
    for i, clave in enumerate(NODOS, start=1):
        o = obs[obs["nodo"] == i]
        en_nodo = df[df["nodo"] == i]
        horas_cap = _horas_abiertas(abre, cierra, w0, T) if clave == "despacho" else dur
        t = terminados[terminados["nodo"] == i]
        res[(clave, "W")] = (o["salida"] - o["llegada"]).mean()
        res[(clave, "Wq")] = o["espera"].mean()
        res[(clave, "L")] = en_nodo["t_sistema"].sum() / dur
        res[(clave, "Lq")] = en_nodo["t_cola"].sum() / dur
        res[(clave, "rho")] = en_nodo["t_servicio"].sum() / (s[clave] * horas_cap)
        res[(clave, "bloqueo")] = o["bloqueo"].mean()
        res[(clave, "throughput")] = len(t) / dias
        res[(clave, "atendidos")] = len(t)
        res[(clave, "bloqueados")] = int((t["bloqueo"] > 1e-9).sum())
        res[(clave, "rechazados")] = int(((rech["nodo"] == i) & (rech["llegada"] >= w0)).sum())

    # --- Espera por camión: bloqueo en el patio -> se reporta en el despacho ---
    ip, idp = NODOS.index("patio") + 1, NODOS.index("despacho") + 1
    o_p = obs[obs["nodo"] == ip]
    espera_camion = o_p["bloqueo"].mean()
    cola_camion = df[df["nodo"] == ip]["t_bloqueo"].sum() / dur
    res[("patio", "W")] -= espera_camion             # patio = solo estadía
    res[("patio", "L")] -= cola_camion
    res[("patio", "bloqueo")] = 0.0
    res[("despacho", "Wq")] += espera_camion
    res[("despacho", "W")] += espera_camion
    res[("despacho", "Lq")] += cola_camion
    res[("despacho", "L")] += cola_camion
    res[("despacho", "bloqueo")] = 0.0
    # Bloqueados por patio lleno: solo los retenidos ANTES del patio
    t_prev = terminados[terminados["nodo"] != ip]
    for i, clave in enumerate(NODOS, start=1):
        t_i = t_prev[t_prev["nodo"] == i]
        res[(clave, "bloqueados")] = int((t_i["bloqueo"] > 1e-9).sum())
    # Ocupación física del patio (estadía + esperando camión), promedio y máximo
    res[("patio", "ocupacion_fisica")] = df[df["nodo"] == ip]["t_sistema"].sum() / dur

    # --- Sistema completo ---
    # Vehículos que entraron después del warm-up y ya salieron por el despacho
    salieron = obs[obs["nodo"] == len(NODOS)].set_index("id")["salida"]
    w_veh = salieron - entrada.reindex(salieron.index)
    s_veh = obs[obs["id"].isin(salieron.index)].groupby("id")["servicio"].sum()
    desp = terminados[terminados["nodo"] == len(NODOS)]
    res[(SISTEMA, "W")] = w_veh.mean()
    res[(SISTEMA, "Wq")] = (w_veh - s_veh.reindex(w_veh.index)).mean()
    res[(SISTEMA, "L")] = sum(res[(c, "L")] for c in NODOS)
    res[(SISTEMA, "Lq")] = sum(res[(c, "Lq")] for c in NODOS)
    res[(SISTEMA, "rho")] = np.nan          # no aplica a la red completa
    res[(SISTEMA, "throughput")] = len(desp) / dias
    res[(SISTEMA, "atendidos")] = len(desp)
    obs_prev = obs[obs["nodo"] != ip]
    res[(SISTEMA, "bloqueados")] = int(obs_prev.groupby("id")["bloqueo"].sum().gt(1e-9).sum())
    res[(SISTEMA, "bloqueo")] = obs_prev.groupby("id")["bloqueo"].sum().mean()
    res[(SISTEMA, "rechazados")] = int((rech["llegada"] >= w0).sum())
    return res


def _trabajo(args):
    """Envoltura para multiprocessing: (cfg, replica) -> (replica, semilla, resultados, segundos)."""
    cfg, rep = args
    semilla = cfg["semilla_base"] + rep
    t0 = time.time()
    res = indicadores_replica(cfg, semilla)
    return rep, semilla, res, time.time() - t0


# =============================================================================
# Réplicas e intervalos de confianza
# =============================================================================
def correr_replicas(cfg, procesos=None, verbose=True, carpeta_parcial=None):
    """
    Ejecuta cfg['replicas'] réplicas en paralelo. Devuelve DataFrame largo.

    Si se indica carpeta_parcial, cada réplica se guarda en un CSV apenas
    termina (rep_XX.csv). Al volver a ejecutar, las réplicas ya guardadas se
    leen del disco y no se repiten: si el PC se apaga, se retoma donde quedó.
    """
    n = cfg["replicas"]
    partes, pendientes = [], []
    for r in range(n):
        ruta = os.path.join(carpeta_parcial, f"rep_{r + 1:02d}.csv") if carpeta_parcial else None
        if ruta and os.path.exists(ruta):
            partes.append(pd.read_csv(ruta))
        else:
            pendientes.append(r)
    if verbose and carpeta_parcial and len(partes):
        print(f"  {len(partes)} réplica(s) recuperada(s) de {os.path.relpath(carpeta_parcial, RAIZ)}; "
              f"faltan {len(pendientes)}", flush=True)
    if not pendientes:
        return pd.concat(partes).sort_values(["replica"]).reset_index(drop=True)

    procesos = procesos or min(len(pendientes), os.cpu_count() or 1)
    t0 = time.time()
    with Pool(procesos) as pool:
        for k, (rep, semilla, res, seg) in enumerate(
                pool.imap_unordered(_trabajo, [(cfg, r) for r in pendientes]), start=1):
            parte = pd.DataFrame([dict(replica=rep + 1, semilla=semilla, estacion=est,
                                       indicador=ind, valor=valor)
                                  for (est, ind), valor in res.items()])
            if carpeta_parcial:
                os.makedirs(carpeta_parcial, exist_ok=True)
                parte.to_csv(os.path.join(carpeta_parcial, f"rep_{rep + 1:02d}.csv"),
                             index=False, encoding="utf-8")
            partes.append(parte)
            if verbose:
                print(f"  réplica {rep + 1:>2}/{n} (semilla {semilla}) lista en {seg:6.1f} s"
                      f"   [{k}/{len(pendientes)}, {time.time() - t0:6.1f} s transcurridos]",
                      flush=True)
    return pd.concat(partes).sort_values(["replica"]).reset_index(drop=True)


def resumir(reps, precision_rel=0.05):
    """Media, desviación e IC 95 % (t de Student) por estación e indicador."""
    filas = []
    orden_est = NODOS + [SISTEMA]
    for est in orden_est:
        for ind, unidad in INDICADORES:
            x = reps[(reps["estacion"] == est) & (reps["indicador"] == ind)]["valor"].dropna()
            n = len(x)
            media = x.mean() if n else np.nan
            desv = x.std(ddof=1) if n > 1 else np.nan
            h = stats.t.ppf(0.975, n - 1) * desv / math.sqrt(n) if n > 1 else np.nan
            # Réplicas necesarias para h <= 5 % de la media
            if n > 1 and media and not np.isnan(h) and abs(media) > 1e-12:
                n_req = max(n, math.ceil(n * (h / (precision_rel * abs(media))) ** 2))
            else:
                n_req = np.nan
            filas.append(dict(
                nodo=NODOS.index(est) + 1 if est in NODOS else 0,
                estacion=NOMBRES.get(est, "Sistema completo"),
                indicador=ind, unidad=unidad, replicas=n,
                media=media, desv=desv,
                ic95_inf=media - h, ic95_sup=media + h,
                semi_amplitud=h,
                h_rel=h / abs(media) if media else np.nan,
                n_requerido=n_req,
            ))
    return pd.DataFrame(filas)


# =============================================================================
# Impresión
# =============================================================================
def _fmt(media, h, ind):
    if np.isnan(media):
        return "-"
    if ind in ("atendidos", "bloqueados", "rechazados"):
        dec = 0
    elif ind == "rho":
        dec = 3
    elif abs(media) >= 100:
        dec = 0
    else:
        dec = 2
    if np.isnan(h) or h == 0:
        return f"{media:.{dec}f}"
    return f"{media:.{dec}f} ± {h:.{dec}f}"


def imprimir_tabla(resumen):
    filas = {}
    for _, f in resumen.iterrows():          # resumen ya viene ordenado por estación
        etiqueta = f"{f['indicador']} ({f['unidad']})" if f["unidad"] != "-" else f["indicador"]
        filas.setdefault(f["estacion"], {})[etiqueta] = _fmt(f["media"], f["semi_amplitud"],
                                                            f["indicador"])
    out = pd.DataFrame.from_dict(filas, orient="index")
    out.index.name = "Estación"
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        print(out.to_string())


# =============================================================================
# Programa principal
# =============================================================================
def main():
    ap = argparse.ArgumentParser(description="Simulación base con réplicas e IC 95 %")
    ap.add_argument("--replicas", type=int, default=CONFIG["replicas"])
    ap.add_argument("--dias", type=float, default=CONFIG["t_sim_h"] / 24)
    ap.add_argument("--warmup-dias", type=float, default=CONFIG["warmup_h"] / 24)
    ap.add_argument("--procesos", type=int, default=None,
                    help="procesos en paralelo (por defecto: min(réplicas, núcleos))")
    ap.add_argument("--salida", default="base", help="nombre base del CSV en resultados/")
    args = ap.parse_args()

    cfg = nueva_config(replicas=args.replicas, t_sim_h=args.dias * 24,
                       warmup_h=args.warmup_dias * 24)

    print(f"Escenario base: {cfg['replicas']} réplicas x {args.dias:g} días "
          f"(warm-up {args.warmup_dias:g} días), semillas "
          f"{cfg['semilla_base']}..{cfg['semilla_base'] + cfg['replicas'] - 1}")
    t0 = time.time()
    # Checkpoint por réplica; el nombre incluye T y warm-up para no mezclar escenarios
    parcial = os.path.join(RAIZ, "resultados", "parcial",
                           f"{args.salida}_{args.dias:g}d_w{args.warmup_dias:g}d")
    reps = correr_replicas(cfg, procesos=args.procesos, carpeta_parcial=parcial)
    resumen = resumir(reps)
    print(f"Tiempo total: {time.time() - t0:.1f} s\n")

    print("Resultados (media ± semi-amplitud del IC 95 %)\n")
    imprimir_tabla(resumen)

    # Precisión de las estimaciones principales
    claves = resumen[resumen["indicador"].isin(["W", "Wq", "L", "Lq", "rho", "throughput"])]
    imprecisos = claves[claves["h_rel"] > 0.05].dropna(subset=["h_rel"])
    if len(imprecisos):
        print(f"\nIndicadores con semi-amplitud > 5 % de la media ({len(imprecisos)}):")
        for _, f in imprecisos.sort_values("h_rel", ascending=False).iterrows():
            print(f"  {f['estacion']:<18} {f['indicador']:<11} h/media = {f['h_rel']:6.1%}"
                  f"  -> réplicas requeridas ≈ {f['n_requerido']:.0f}")
    else:
        print("\nTodos los indicadores principales tienen semi-amplitud <= 5 % de la media.")

    os.makedirs(os.path.join(RAIZ, "resultados"), exist_ok=True)
    ruta = os.path.join(RAIZ, "resultados", f"{args.salida}.csv")
    ruta_reps = os.path.join(RAIZ, "resultados", f"{args.salida}_replicas.csv")
    resumen.to_csv(ruta, index=False, encoding="utf-8")
    reps.to_csv(ruta_reps, index=False, encoding="utf-8")
    print(f"\nGuardado en {os.path.relpath(ruta, RAIZ)} y {os.path.relpath(ruta_reps, RAIZ)}")


if __name__ == "__main__":
    main()
