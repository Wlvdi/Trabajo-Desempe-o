"""
Escenarios de evento especial (paso 4.2), comparados con la operación normal.

  - base            : operación normal.
  - temporada_alta  : durante 30 días (días 45 a 75) los buques llegan 50 % más
                      seguido (λ × 1,5), como antes de Navidad / vacaciones.
  - paro_camioneros : durante 4 días (días 45 a 49) el despacho no opera
                      (paro de transporte); los buques siguen llegando.

Cada escenario: 5 réplicas × 120 días (warm-up 30), semillas 1..5. Para cada
réplica se guarda la serie diaria de ocupación del patio, autos esperando
camión, autos esperando descarga, autos bloqueados en el SAG y autos dentro
del terminal, más indicadores resumen.

Uso:   python codigo/escenarios_especiales.py [--replicas 5] [--procesos 5] [--solo-graficos]
Salida: resultados/eventos_series.csv, resultados/eventos_resumen.csv,
        resultados/graficos/09_evento_*.png
"""
import argparse
import os
import time
from multiprocessing import Pool

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from modelo import CONFIG, nueva_config, simular

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
PARCIAL = os.path.join(RES, "parcial", "eventos")
GRAF = os.path.join(RES, "graficos")

T_DIAS, WARMUP_DIAS = 120, 30
EV_INI = 45                     # día de inicio de los eventos
K = CONFIG["servidores"]["patio"]

ESCENARIOS = {
    "base": dict(),
    "temporada_alta": dict(temporada_alta=(EV_INI * 24, (EV_INI + 30) * 24, 1.5)),
    "paro_camioneros": dict(paro_despacho=(EV_INI * 24, (EV_INI + 4) * 24)),
}
NOMBRE = {"base": "Operación normal", "temporada_alta": "Temporada alta (30 días, λ × 1,5)",
          "paro_camioneros": "Paro de camioneros (4 días)"}
FIN_EVENTO = {"base": EV_INI, "temporada_alta": EV_INI + 30, "paro_camioneros": EV_INI + 4}


def _contar(t, ini, fin):
    """Nº de intervalos [ini, fin) que contienen cada instante t."""
    return (np.searchsorted(np.sort(ini), t, side="right")
            - np.searchsorted(np.sort(fin), t, side="right"))


def _trabajo(args):
    esc, rep = args
    cfg = nueva_config(t_sim_h=T_DIAS * 24, warmup_h=WARMUP_DIAS * 24, **ESCENARIOS[esc])
    t0 = time.time()
    fin_ventana = FIN_EVENTO[esc] if esc != "base" else EV_INI + 30
    diaria, resumen = medir_evento(cfg, esc, rep, fin_ventana)
    os.makedirs(PARCIAL, exist_ok=True)
    diaria.to_csv(os.path.join(PARCIAL, f"{esc}_r{rep + 1}_serie.csv"), index=False)
    pd.DataFrame([resumen]).to_csv(os.path.join(PARCIAL, f"{esc}_r{rep + 1}_resumen.csv"), index=False)
    return esc, rep, time.time() - t0


def medir_evento(cfg, esc, rep, fin_ventana_dia):
    """
    Simula una réplica y mide la serie diaria y el resumen desde el inicio del
    evento (día EV_INI). Los "autos del evento" son los que entran entre EV_INI
    y fin_ventana_dia (mínimo 4 días). Reutilizable por otros scripts
    (por ejemplo, simular_mejoras.py).
    """
    semilla = cfg["semilla_base"] + rep
    T_DIAS = cfg["t_sim_h"] / 24
    q = simular(cfg, semilla=semilla)
    R = q.get_all_records(only=["service"], include_incomplete=True)
    df = pd.DataFrame([dict(id=r.id_number, nodo=r.node, llegada=r.arrival_date,
                            inicio=r.service_start_date, fin=r.service_end_date,
                            salida=r.exit_date) for r in R])
    for c in ["llegada", "inicio", "fin", "salida"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(np.inf)

    T = T_DIAS * 24
    t = np.arange(0, T, 1.0)
    n = lambda i: df[df.nodo == i]
    patio = _contar(t, n(6).llegada.values, n(6).salida.values)
    camion = _contar(t, n(6).fin.values, n(6).salida.values)
    descarga = _contar(t, n(1).llegada.values, n(1).inicio.values)
    sag_bloq = _contar(t, n(4).fin.values, n(4).salida.values)
    entrada = n(1).groupby("id").llegada.min()
    salida = n(7).groupby("id").salida.max().reindex(entrada.index).fillna(np.inf)
    dentro = _contar(t, entrada.values, salida.values)

    serie = pd.DataFrame(dict(hora=t, patio=patio, esperando_camion=camion,
                              esperando_descarga=descarga, bloqueados_sag=sag_bloq,
                              en_terminal=dentro))
    serie["dia"] = (serie.hora // 24).astype(int)
    diaria = serie.groupby("dia").mean(numeric_only=True).drop(columns="hora").reset_index()
    diaria["patio_lleno_h"] = serie.assign(lleno=serie.patio >= K - 5).groupby("dia").lleno.sum().values
    diaria.insert(0, "replica", rep + 1)
    diaria.insert(0, "escenario", esc)

    # Resumen desde el inicio del evento hasta el final de la simulación
    v = serie[serie.hora >= EV_INI * 24]
    w_ini, w_fin = EV_INI * 24, fin_ventana_dia * 24
    ent_ev = entrada[(entrada >= w_ini) & (entrada < max(w_fin, w_ini + 4 * 24))]
    sal_ev = salida.reindex(ent_ev.index)
    hechos = sal_ev[np.isfinite(sal_ev)]
    resumen = dict(
        escenario=esc, replica=rep + 1, semilla=semilla,
        patio_max=int(v.patio.max()),
        horas_patio_lleno=int((v.patio >= K - 5).sum()),
        max_esperando_camion=int(v.esperando_camion.max()),
        max_esperando_descarga=int(v.esperando_descarga.max()),
        horas_sag_bloqueado=int((v.bloqueados_sag > 0).sum()),
        W_dias_autos_del_evento=float((hechos - ent_ev.reindex(hechos.index)).mean() / 24) if len(hechos) else np.nan,
        autos_del_evento_sin_salir=int((~np.isfinite(sal_ev)).sum()),
        autos_dentro_al_final=int(serie.en_terminal.iloc[-1]),
    )
    return diaria, resumen


def correr(replicas, procesos):
    tareas = [(e, r) for e in ESCENARIOS for r in range(replicas)
              if not os.path.exists(os.path.join(PARCIAL, f"{e}_r{r + 1}_resumen.csv"))]
    print(f"{len(ESCENARIOS) * replicas} corridas ({len(tareas)} pendientes)", flush=True)
    if tareas:
        t0 = time.time()
        with Pool(min(procesos, len(tareas))) as pool:
            for k, (e, r, seg) in enumerate(pool.imap_unordered(_trabajo, tareas), 1):
                print(f"  {e:16s} réplica {r + 1}: {seg:6.1f} s  [{k}/{len(tareas)}, {time.time() - t0:5.0f} s]",
                      flush=True)
    series = pd.concat([pd.read_csv(os.path.join(PARCIAL, f"{e}_r{r + 1}_serie.csv"))
                        for e in ESCENARIOS for r in range(replicas)], ignore_index=True)
    resumen = pd.concat([pd.read_csv(os.path.join(PARCIAL, f"{e}_r{r + 1}_resumen.csv"))
                         for e in ESCENARIOS for r in range(replicas)], ignore_index=True)
    return series, resumen


def tabla_resumen(resumen):
    filas = []
    for (e, col), x in resumen.drop(columns=["replica", "semilla"]).melt(
            id_vars="escenario").groupby(["escenario", "variable"])["value"]:
        x = x.dropna()
        h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan
        filas.append(dict(escenario=e, indicador=col, media=x.mean(), semi_amplitud=h))
    return pd.DataFrame(filas)


def recuperacion(series):
    """Días desde el fin del evento hasta que el escenario vuelve a la normalidad
    (autos en el terminal ≤ operación normal + 10 %, por 3 días seguidos)."""
    m = series.groupby(["escenario", "dia"]).en_terminal.mean().unstack(0)
    out = {}
    for e in ["temporada_alta", "paro_camioneros"]:
        ok = (m[e] <= m["base"] * 1.10)
        dias = [d for d in m.index if d >= FIN_EVENTO[e] and ok.loc[d:d + 2].all() and len(ok.loc[d:d + 2]) == 3]
        out[e] = (dias[0] - FIN_EVENTO[e]) if dias else None
    return out


# =============================================================================
# Gráficos
# =============================================================================
COL = {"base": "#257de0", "temporada_alta": "#f47230", "paro_camioneros": "#00b894"}
TEXTO, TEXTO2, GRILLA = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": GRILLA, "axes.labelcolor": TEXTO2,
    "xtick.color": TEXTO2, "ytick.color": TEXTO2, "axes.titlecolor": TEXTO,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.grid": True, "grid.color": GRILLA, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
})


def graficar(series):
    m = series[series.dia >= WARMUP_DIAS].groupby(["escenario", "dia"]).mean(numeric_only=True).reset_index()
    paneles = [("patio", "Ocupación del patio (autos)"),
               ("esperando_camion", "Autos listos esperando camión"),
               ("esperando_descarga", "Autos esperando descarga (en el buque)"),
               ("en_terminal", "Autos dentro del terminal (L del sistema)")]
    fig, axs = plt.subplots(2, 2, figsize=(13, 8), sharex=True)
    for ax, (col, titulo) in zip(axs.flat, paneles):
        for e in ESCENARIOS:
            d = m[m.escenario == e]
            ax.plot(d.dia, d[col], color=COL[e], linewidth=2, label=NOMBRE[e])
        ax.axvspan(EV_INI, EV_INI + 30, color=COL["temporada_alta"], alpha=0.07, linewidth=0)
        ax.axvspan(EV_INI, EV_INI + 4, color=COL["paro_camioneros"], alpha=0.15, linewidth=0)
        if col == "patio":
            ax.axhline(K, color=TEXTO2, linestyle="--", linewidth=1)
            ax.text(WARMUP_DIAS, K, " capacidad 8.000", color=TEXTO2, fontsize=9, va="bottom")
        ax.set_title(titulo)
        ax.set_ylim(0, None)
    for ax in axs[1]:
        ax.set_xlabel("Día de simulación (eventos desde el día 45)")
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.suptitle("Eventos especiales vs. operación normal (media de 5 réplicas por día)",
                 x=0.01, ha="left", y=0.995, fontsize=14, fontweight="bold", color=TEXTO)
    fig.legend(h, l, loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=3, frameon=False)
    fig.tight_layout(rect=[0, 0, 1, 0.91])
    os.makedirs(GRAF, exist_ok=True)
    ruta = os.path.join(GRAF, "09_eventos_especiales.png")
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  ", os.path.relpath(ruta, RAIZ))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--replicas", type=int, default=5)
    ap.add_argument("--procesos", type=int, default=5)
    a = ap.parse_args()
    t0 = time.time()
    series, resumen = correr(a.replicas, a.procesos)
    series.to_csv(os.path.join(RES, "eventos_series.csv"), index=False)
    tab = tabla_resumen(resumen)
    tab.to_csv(os.path.join(RES, "eventos_resumen.csv"), index=False)
    print(f"Tiempo total: {time.time() - t0:.0f} s\n")
    piv = tab.pivot_table(index="indicador", columns="escenario", values="media")[list(ESCENARIOS)]
    print(piv.round(1).to_string())
    print("\nDías para volver a la normalidad tras el evento:", recuperacion(series))
    print("\nGráficos:")
    graficar(series)


if __name__ == "__main__":
    main()
