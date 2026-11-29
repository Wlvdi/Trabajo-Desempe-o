"""
Pruebas de carga: aumenta λ progresivamente y mide W, Wq, L, Lq y ρ por estación.

λ se aumenta haciendo que los buques lleguen más seguido (el tiempo medio
entre buques se divide por el factor de carga), manteniendo el tamaño de los
lotes. Factor 1,0 = escenario base (679 veh/día).

Límite teórico: el despacho atiende como máximo ~851 veh/día (8 cuadrillas,
12 h, servicio medio ponderado 6,77 min: 95 % livianos a 6,33 min y 5 %
pesados a 15 min), así que se satura con λ ≈ 851 / 679 ≈ 1,25 × base.

Cada (factor, réplica) se guarda en resultados/parcial/carga/ apenas termina:
si se interrumpe, al volver a ejecutar se retoma donde quedó, y se pueden
agregar factores nuevos sin repetir los ya simulados.

Uso:
    python codigo/pruebas_carga.py                               # 1,0 a 1,5 en pasos de 0,1
    python codigo/pruebas_carga.py --max 1.5 --paso 0.05         # más detalle
    python codigo/pruebas_carga.py --factores 1.25 1.35          # factores puntuales
    python codigo/pruebas_carga.py --solo-graficos               # regraficar sin simular
Salidas:
    resultados/carga.csv            media e IC 95 % por factor, estación e indicador
    resultados/carga_replicas.csv   valor de cada réplica
    resultados/graficos/06..08_carga_*.png
"""
import argparse
import math
import os
import time
from multiprocessing import Pool

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from modelo import CONFIG, NODOS, NOMBRES, lambda_clase, nueva_config, CLASES
from simular import SISTEMA, indicadores_replica

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
PARCIAL = os.path.join(RES, "parcial", "carga")
GRAF = os.path.join(RES, "graficos")

LAMBDA_BASE_DIA = sum(lambda_clase(CONFIG, c) for c in CLASES) * 24   # ≈ 679


def capacidad_despacho_dia(cfg=CONFIG):
    """Máximo de vehículos/día que puede cargar el despacho (s × horas / servicio medio)."""
    from modelo import servicio_medio_h
    lam = {c: lambda_clase(cfg, c) for c in CLASES}
    t = sum(lam[c] * servicio_medio_h(cfg["servicio"][c]["despacho"]) for c in CLASES) / sum(lam.values())
    abre, cierra = cfg["horario_despacho"]
    return cfg["servidores"]["despacho"] * (cierra - abre) / t


CAP_DESPACHO = capacidad_despacho_dia()   # ≈ 851


def config_carga(factor, dias, warmup_dias):
    """Escenario con λ = factor × base (buques más frecuentes)."""
    return nueva_config(tiempo_entre_buques_h=CONFIG["tiempo_entre_buques_h"] / factor,
                        t_sim_h=dias * 24, warmup_h=warmup_dias * 24)


def _ruta(factor, rep, dias, warmup):
    # La carpeta incluye T y warm-up para no mezclar corridas de distinta duración
    return os.path.join(PARCIAL, f"{dias:g}d_w{warmup:g}d", f"f{factor:.2f}_r{rep + 1:02d}.csv")


def _trabajo(args):
    factor, rep, dias, warmup = args
    cfg = config_carga(factor, dias, warmup)
    semilla = cfg["semilla_base"] + rep
    t0 = time.time()
    res = indicadores_replica(cfg, semilla)
    filas = pd.DataFrame([dict(factor=factor, replica=rep + 1, semilla=semilla,
                               estacion=e, indicador=i, valor=v)
                          for (e, i), v in res.items()])
    ruta = _ruta(factor, rep, dias, warmup)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    filas.to_csv(ruta, index=False, encoding="utf-8")
    return factor, rep, time.time() - t0


def correr(factores, replicas, dias, warmup, procesos):
    """Ejecuta todas las combinaciones (factor, réplica) pendientes en paralelo."""
    pendientes = [(f, r, dias, warmup) for f in factores for r in range(replicas)
                  if not os.path.exists(_ruta(f, r, dias, warmup))]
    hechas = len(factores) * replicas - len(pendientes)
    print(f"{len(factores)} factores × {replicas} réplicas = {len(factores) * replicas} corridas "
          f"({hechas} ya guardadas, {len(pendientes)} pendientes)", flush=True)
    if pendientes:
        # Primero los factores altos (más lentos) para equilibrar los procesos
        pendientes.sort(key=lambda a: -a[0])
        t0 = time.time()
        with Pool(min(procesos, len(pendientes))) as pool:
            for k, (f, r, seg) in enumerate(pool.imap_unordered(_trabajo, pendientes), start=1):
                print(f"  factor {f:.2f} réplica {r + 1}: {seg:6.1f} s   "
                      f"[{k}/{len(pendientes)}, {time.time() - t0:6.0f} s]", flush=True)
    partes = [pd.read_csv(_ruta(f, r, dias, warmup)) for f in factores for r in range(replicas)]
    return pd.concat(partes, ignore_index=True)


def resumir(reps):
    filas = []
    for (f, e, i), x in reps.groupby(["factor", "estacion", "indicador"])["valor"]:
        x = x.dropna()
        n = len(x)
        media = x.mean() if n else np.nan
        h = stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / math.sqrt(n) if n > 1 else np.nan
        filas.append(dict(factor=f, lambda_veh_dia=f * LAMBDA_BASE_DIA,
                          estacion=NOMBRES.get(e, "Sistema completo"), clave=e,
                          indicador=i, replicas=n, media=media,
                          ic95_inf=media - h, ic95_sup=media + h, semi_amplitud=h))
    return pd.DataFrame(filas).sort_values(["factor", "clave", "indicador"])


# =============================================================================
# Gráficos
# =============================================================================
# Paleta categórica validada (skill dataviz, modo claro), en orden fijo por estación
COLOR = {"descarga": "#257de0", "inspeccion": "#f47230", "taller": "#00b894", "sag": "#f2a600",
         "lavado": "#ee7fac", "patio": "#008a17", "despacho": "#6a4ce2", SISTEMA: "#191919"}
TEXTO, TEXTO2, GRILLA = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": GRILLA, "axes.labelcolor": TEXTO2,
    "xtick.color": TEXTO2, "ytick.color": TEXTO2, "axes.titlecolor": TEXTO,
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.grid": True, "grid.color": GRILLA, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
})


def _serie(res, clave, ind):
    s = res[(res["clave"] == clave) & (res["indicador"] == ind)].sort_values("factor")
    return s["lambda_veh_dia"].values, s["media"].values, s["semi_amplitud"].fillna(0).values


def _limite(ax, abajo=False):
    lim = CAP_DESPACHO
    ax.axvline(LAMBDA_BASE_DIA, color=TEXTO2, linestyle=":", linewidth=1)
    ax.axvline(lim, color=TEXTO2, linestyle="--", linewidth=1)
    y = ax.get_ylim()
    yy, va = (y[0], "bottom") if abajo else (y[1], "top")
    ax.text(LAMBDA_BASE_DIA, yy, " base\n 679", color=TEXTO2, fontsize=9, va=va)
    ax.text(lim, yy, f" capacidad\n despacho\n ~{lim:.0f}", color=TEXTO2, fontsize=9, va=va)


def _etiquetas(ax, puntos, log=False, sep=None):
    """Etiquetas directas al final de cada línea, separadas para que no se monten."""
    tr = (lambda v: np.log10(v)) if log else (lambda v: v)
    inv = (lambda v: 10 ** v) if log else (lambda v: v)
    lo, hi = (tr(v) for v in ax.get_ylim())
    sep = sep or (hi - lo) * 0.05
    orden = sorted(puntos, key=lambda p: tr(p[1]))
    pos = []
    for _, y, _ in orden:
        v = tr(y)
        if pos and v - pos[-1] < sep:
            v = pos[-1] + sep
        pos.append(v)
    for (x, _, txt), v in zip(orden, pos):
        ax.text(x + 6, inv(v), txt, color=TEXTO, fontsize=9, va="center")


def _guardar(fig, nombre):
    os.makedirs(GRAF, exist_ok=True)
    ruta = os.path.join(GRAF, nombre)
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  ", os.path.relpath(ruta, RAIZ))


def graficar(res):
    claves = ["descarga", "inspeccion", "taller", "sag", "lavado", "despacho"]

    # --- Wq vs λ (escala logarítmica: las esperas van de 1 h a cientos de h) ---
    fig, ax = plt.subplots(figsize=(10, 5.2))
    fin = []
    for c in claves:
        x, y, h = _serie(res, c, "Wq")
        ax.plot(x, y, color=COLOR[c], linewidth=2, marker="o", markersize=6, label=NOMBRES[c])
        fin.append((x[-1], y[-1], NOMBRES[c]))
    ax.set_yscale("log")
    ax.set_xlabel("λ (vehículos por día)")
    ax.set_ylabel("Espera promedio en cola Wq (h, escala log)")
    ax.set_xlim(None, ax.get_xlim()[1] + 90)
    _limite(ax, abajo=True)
    _etiquetas(ax, fin, log=True, sep=0.09)
    ax.set_title("Espera en cola vs. λ por estación (media de 5 réplicas; IC en carga.csv)", pad=30)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=6, fontsize=9, borderaxespad=0.2)
    _guardar(fig, "06_carga_wq.png")

    # --- ρ vs λ ---
    fig, ax = plt.subplots(figsize=(10, 5.2))
    fin = []
    for c in claves + ["patio"]:
        x, y, h = _serie(res, c, "rho")
        ax.plot(x, y, color=COLOR[c], linewidth=2, marker="o", markersize=6, label=NOMBRES[c])
        fin.append((x[-1], y[-1], NOMBRES[c]))
    ax.axhline(1, color=TEXTO2, linewidth=1)
    ax.set_ylim(0, 1.1)
    _etiquetas(ax, fin, sep=0.045)
    ax.set_xlim(None, ax.get_xlim()[1] + 90)
    ax.set_xlabel("λ (vehículos por día)")
    ax.set_ylabel("Utilización ρ")
    _limite(ax)
    ax.set_title("Utilización vs. λ por estación", pad=30)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=7, fontsize=9, borderaxespad=0.2)
    _guardar(fig, "07_carga_rho.png")

    # --- Sistema: W total y throughput (dos gráficos, un eje cada uno) ---
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6))
    x, y, h = _serie(res, SISTEMA, "W")
    a1.plot(x, y / 24, color=COLOR["despacho"], linewidth=2, marker="o", markersize=6)
    a1.fill_between(x, (y - h) / 24, (y + h) / 24, color=COLOR["despacho"], alpha=0.15, linewidth=0)
    a1.set_xlabel("λ (vehículos por día)")
    a1.set_ylabel("Días en el terminal (W del sistema)")
    a1.set_title("Tiempo total en el terminal")
    _limite(a1)
    x, y, h = _serie(res, SISTEMA, "throughput")
    a2.plot(x, x, color=TEXTO2, linestyle=":", linewidth=1, label="Lo que llega (λ)")
    a2.plot(x, y, color=COLOR["descarga"], linewidth=2, marker="o", markersize=6, label="Lo que sale (despachados)")
    a2.set_xlabel("λ (vehículos por día)")
    a2.set_ylabel("Vehículos por día")
    a2.set_title("Throughput: el terminal deja de seguir a λ")
    a2.legend(loc="lower right")
    _limite(a2)
    _guardar(fig, "08_carga_sistema.png")


def main():
    ap = argparse.ArgumentParser(description="Pruebas de carga (λ creciente)")
    ap.add_argument("--max", type=float, default=1.5, help="factor máximo de λ ({X})")
    ap.add_argument("--paso", type=float, default=0.1, help="paso del factor ({paso})")
    ap.add_argument("--factores", type=float, nargs="*", help="factores adicionales")
    ap.add_argument("--replicas", type=int, default=5)
    ap.add_argument("--dias", type=float, default=CONFIG["t_sim_h"] / 24)
    ap.add_argument("--warmup-dias", type=float, default=CONFIG["warmup_h"] / 24)
    ap.add_argument("--procesos", type=int, default=5)
    ap.add_argument("--solo-graficos", action="store_true")
    a = ap.parse_args()

    if a.solo_graficos:
        res = pd.read_csv(os.path.join(RES, "carga.csv"))
    else:
        n = int(round((a.max - 1.0) / a.paso))
        factores = sorted({round(1.0 + k * a.paso, 2) for k in range(n + 1)} |
                          {round(f, 2) for f in (a.factores or [])})
        print(f"λ base = {LAMBDA_BASE_DIA:.0f} veh/día · factores: {factores}")
        print(f"T = {a.dias:g} días (warm-up {a.warmup_dias:g}) · {a.procesos} procesos")
        t0 = time.time()
        reps = correr(factores, a.replicas, a.dias, a.warmup_dias, a.procesos)
        res = resumir(reps)
        reps.to_csv(os.path.join(RES, "carga_replicas.csv"), index=False, encoding="utf-8")
        res.to_csv(os.path.join(RES, "carga.csv"), index=False, encoding="utf-8")
        print(f"Tiempo total: {time.time() - t0:.0f} s · guardado resultados/carga.csv")

    # Resumen en consola
    tabla = res[res["indicador"].isin(["rho", "Wq"]) & res["clave"].isin(["despacho", "taller", "sag", "descarga"])]
    piv = tabla.pivot_table(index="factor", columns=["clave", "indicador"], values="media")
    sis = res[(res["clave"] == SISTEMA) & res["indicador"].isin(["W", "throughput", "bloqueados"])] \
        .pivot_table(index="factor", columns="indicador", values="media")
    out = pd.concat([piv.round(2), sis.round(1)], axis=1)
    out.insert(0, "λ (veh/día)", (out.index * LAMBDA_BASE_DIA).round(0))
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(out.to_string())

    print("\nGráficos:")
    graficar(res)


if __name__ == "__main__":
    main()
