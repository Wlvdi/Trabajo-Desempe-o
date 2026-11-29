"""
Gráficos del escenario base (interpretación de resultados, paso 3.4).

Lee resultados/base_1anio.csv y base_1anio_replicas.csv, y ejecuta UNA réplica
(semilla 1, 1 año) para graficar la evolución en el tiempo de las colas.

Uso:  python codigo/graficos_base.py
Salida: resultados/graficos/*.png  y  resultados/serie_tiempo_base.csv
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from modelo import CONFIG, NODOS, NOMBRES, nueva_config, simular

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
GRAF = os.path.join(RES, "graficos")

# Paleta categórica validada (skill dataviz, modo claro) + tintas de texto
AZUL, NARANJA = "#257de0", "#f47230"
TEXTO, TEXTO2, GRILLA, FONDO = "#191919", "#666666", "#e6e6e6", "#ffffff"
plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": GRILLA, "axes.labelcolor": TEXTO2,
    "xtick.color": TEXTO2, "ytick.color": TEXTO2, "axes.titlecolor": TEXTO,
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "figure.facecolor": FONDO, "axes.facecolor": FONDO, "axes.grid": True,
    "grid.color": GRILLA, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
})


def guardar(fig, nombre):
    os.makedirs(GRAF, exist_ok=True)
    ruta = os.path.join(GRAF, nombre)
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  ", os.path.relpath(ruta, RAIZ))


def valor(res, est, ind, col="media"):
    return res[(res["estacion"] == est) & (res["indicador"] == ind)][col].iloc[0]


# -----------------------------------------------------------------------------
def g1_tiempo_por_estacion(res):
    """Barras apiladas horizontales: espera (Wq) + servicio (W - Wq), en horas."""
    ests = [NOMBRES[n] for n in NODOS]
    wq = np.array([valor(res, e, "Wq") for e in ests])
    w = np.array([valor(res, e, "W") for e in ests])
    serv = w - wq
    y = np.arange(len(ests))[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.barh(y, serv, height=0.55, color=AZUL, label="Servicio / estadía", edgecolor=FONDO, linewidth=2)
    ax.barh(y, wq, left=serv, height=0.55, color=NARANJA, label="Espera en cola (Wq)",
            edgecolor=FONDO, linewidth=2)
    for yi, tot, q in zip(y, w, wq):
        ax.text(tot + 2, yi, f"{tot:.0f} h" + (f"  (espera {q:.0f} h)" if q >= 5 else ""),
                va="center", color=TEXTO, fontsize=10)
    ax.set_yticks(y, ests)
    ax.set_xlabel("Horas promedio por vehículo")
    ax.set_xlim(0, max(w) * 1.45)
    ax.grid(axis="y", visible=False)
    ax.set_title("¿Dónde pasa el tiempo un vehículo? (W por estación)", pad=28)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, borderaxespad=0.2)
    guardar(fig, "01_tiempo_por_estacion.png")


def g2_utilizacion(res):
    ests = [NOMBRES[n] for n in NODOS]
    rho = np.array([valor(res, e, "rho") for e in ests])
    h = np.array([valor(res, e, "rho", "semi_amplitud") for e in ests])
    y = np.arange(len(ests))[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    colores = [NARANJA if r >= 0.65 else AZUL for r in rho]
    ax.barh(y, rho, height=0.55, color=colores, xerr=h, ecolor=TEXTO2, capsize=3)
    for yi, r in zip(y, rho):
        ax.text(r + 0.07, yi, f"{r:.2f}", va="center", color=TEXTO, fontsize=10)
    ax.axvline(1, color=TEXTO2, linewidth=1, linestyle="--")
    ax.text(0.99, -0.45, "ρ = 1 (saturación) ", color=TEXTO2, fontsize=9, ha="right", va="center")
    ax.set_yticks(y, ests)
    ax.set_xlim(0, 1.15)
    ax.set_xlabel("Utilización ρ (media ± IC 95 %)   ·   naranjo = ρ ≥ 0,65")
    ax.grid(axis="y", visible=False)
    ax.set_title("Utilización por estación: despacho y taller son los más cargados")
    guardar(fig, "02_utilizacion.png")


def g3_no_linealidad(reps):
    p = reps.pivot_table(index="replica", columns=["estacion", "indicador"], values="valor")
    vol = p[("sistema", "throughput")]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.scatter(vol, p[("despacho", "Wq")], s=70, color=NARANJA, label="Despacho madrina",
               edgecolor=FONDO, linewidth=2, zorder=3)
    ax.scatter(vol, p[("taller", "Wq")], s=70, color=AZUL, label="Taller", marker="s",
               edgecolor=FONDO, linewidth=2, zorder=3)
    i = vol.idxmax()
    ax.annotate(f"Año con {vol[i]:.0f} veh/día\nρ despacho = {p[('despacho', 'rho')][i]:.2f}"
                f"\nespera ≈ {p[('despacho', 'Wq')][i] / 24:.0f} días",
                (vol[i], p[("despacho", "Wq")][i]), xytext=(-175, -45), textcoords="offset points",
                color=TEXTO, fontsize=9, arrowprops=dict(arrowstyle="-", color=TEXTO2))
    ax.axvline(679, color=TEXTO2, linestyle="--", linewidth=1)
    ax.text(677, ax.get_ylim()[0] + 0.03 * (ax.get_ylim()[1] - ax.get_ylim()[0]),
            "volumen real 679 veh/día ", color=TEXTO2, fontsize=9, ha="right", va="bottom")
    ax.set_xlabel("Volumen de la réplica (vehículos despachados por día)")
    ax.set_ylabel("Espera promedio en cola Wq (h)")
    ax.set_title("Más volumen → la espera crece mucho más que proporcionalmente")
    ax.legend(loc="upper left")
    guardar(fig, "03_espera_vs_volumen.png")


def serie_tiempo(semilla=1):
    """Ejecuta 1 réplica y reconstruye, hora a hora, colas y ocupación."""
    T, w0 = 395 * 24, 30 * 24      # mismo horizonte que base_1anio
    print(f"  simulando réplica {semilla} para la serie de tiempo...")
    q = simular(nueva_config(t_sim_h=T), semilla=semilla)
    recs = q.get_all_records(only=["service"], include_incomplete=True)
    df = pd.DataFrame([dict(nodo=r.node, llegada=r.arrival_date, inicio=r.service_start_date,
                            fin=r.service_end_date, salida=r.exit_date) for r in recs])
    for c in ["llegada", "inicio", "fin", "salida"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(np.inf)
    t = np.arange(w0, T, 1.0)

    def contar(ini, fin):          # nº de intervalos [ini, fin) que contienen cada t
        return (np.searchsorted(np.sort(ini), t, side="right")
                - np.searchsorted(np.sort(fin), t, side="right"))

    d = df[df.nodo == 1]; desc = contar(d.llegada.values, d.inicio.values)
    p = df[df.nodo == 6]
    estadia = contar(p.llegada.values, p.fin.values)     # en estadía (trámites)
    desp = contar(p.fin.values, p.salida.values)        # terminó estadía, espera camión
    s = df[df.nodo == 4]; sag_bloq = contar(s.fin.values, s.salida.values)  # patio lleno
    serie = pd.DataFrame({"hora": t, "dia": (t - w0) / 24, "cola_descarga": desc,
                          "patio_estadia": estadia, "cola_despacho": desp,
                          "ocupacion_fisica_patio": estadia + desp,
                          "bloqueados_sag": sag_bloq})
    serie.to_csv(os.path.join(RES, "serie_tiempo_base.csv"), index=False)
    return serie


def g4_serie(serie):
    v = serie[serie.dia <= 120]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(v.dia, v.cola_descarga, color=AZUL, linewidth=2, label="Autos esperando descarga (buque)")
    ax.plot(v.dia, v.cola_despacho, color=NARANJA, linewidth=2, label="Autos esperando camión (despacho)")
    ax.set_xlabel("Día (después del warm-up)")
    ax.set_ylabel("Vehículos en cola")
    ax.set_title("Cada buque genera una ola: primero en la descarga y ~3 días después en el despacho",
                 pad=28)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, borderaxespad=0.2)
    ax.set_ylim(0, None)
    guardar(fig, "04_colas_en_el_tiempo.png")

    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.plot(serie.dia, serie.ocupacion_fisica_patio, color=NARANJA, linewidth=1.5,
            label="Ocupación total (estadía + esperando camión)")
    ax.plot(serie.dia, serie.patio_estadia, color=AZUL, linewidth=1.5, label="En estadía (trámites)")
    k = CONFIG["servidores"]["patio"]
    ax.axhline(k, color=TEXTO2, linestyle="--", linewidth=1)
    ax.text(0, k, f" capacidad {k:,} estacionamientos".replace(",", "."), color=TEXTO2,
            fontsize=9, va="bottom")
    ax.set_xlabel("Día (después del warm-up)")
    ax.set_ylabel("Vehículos en el patio")
    ax.set_ylim(0, k * 1.3)
    ax.set_title("Ocupación del patio durante un año (réplica 1): se llena en los peaks", pad=28)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, borderaxespad=0.2)
    guardar(fig, "05_ocupacion_patio.png")


def main():
    res = pd.read_csv(os.path.join(RES, "base_1anio.csv"))
    reps = pd.read_csv(os.path.join(RES, "base_1anio_replicas.csv"))
    print("Generando gráficos:")
    g1_tiempo_por_estacion(res)
    g2_utilizacion(res)
    g3_no_linealidad(reps)
    serie = serie_tiempo(semilla=1)
    g4_serie(serie)
    print("\nOcupación física del patio (réplica 1):")
    print(f"  media {serie.ocupacion_fisica_patio.mean():.0f}  |  p95 "
          f"{serie.ocupacion_fisica_patio.quantile(.95):.0f}  |  máx {serie.ocupacion_fisica_patio.max():.0f}"
          f"  |  % del tiempo lleno (>= 7.990): {(serie.ocupacion_fisica_patio >= 7990).mean():.1%}")
    print(f"  autos bloqueados en el SAG: máx {serie.bloqueados_sag.max():.0f}, "
          f"% del tiempo con bloqueo {(serie.bloqueados_sag > 0).mean():.1%}")
    print(f"  cola despacho: media {serie.cola_despacho.mean():.0f}, máx {serie.cola_despacho.max():.0f}")
    print(f"  cola descarga: máx {serie.cola_descarga.max():.0f}")


if __name__ == "__main__":
    main()
