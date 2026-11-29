"""
Comparación base vs. mejoras y análisis costo-beneficio (paso 5.3).

Lee los resultados ya simulados (no simula nada):
  resultados/mejoras.csv              escenarios de 1 año (mismos buques)
  resultados/carga.csv / carga_mejora.csv   límites simulados de la base y de C
  resultados/eventos_mejora_resumen.csv     eventos con base, C y C + M2

Calcula, por escenario:
  - Indicadores del sistema (W, Wq, L, Lq, throughput) y de las estaciones
    críticas (ρ y Wq del despacho y del taller).
  - λ máximo estable = capacidad de la estación más limitante (teórica).
  - λ máximo con nivel de servicio: simulado para base (764) y C; para el
    resto, estimado con la misma proporción observada en la base
    (764 / 851 = 0,898 de la capacidad de la estación limitante).
  - Costo-beneficio a 10 años: con un crecimiento del mercado del 3 % anual,
    el volumen que supera el límite de servicio se pierde (los importadores
    se van a otro puerto). Cada mejora sube el límite y captura ese volumen
    con un margen de contribución de $54.372 por vehículo. VAN al 10 % y año
    de recuperación de la inversión.
  - Ahorro para los clientes: capital inmovilizado de los autos que esperan.

Uso:   python codigo/comparacion.py
Salida: resultados/comparacion.csv, resultados/comparacion_flujos.csv,
        resultados/graficos/14_costo_vs_tiempo.png, 15_van_acumulado.png,
        16_lambda_max.png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from modelo import CLASES, CONFIG, lambda_clase, nueva_config, servicio_medio_h
from simular_mejoras import ESCENARIOS

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
GRAF = os.path.join(RES, "graficos")

# ---------------------------------------------------------------------------
# Supuestos económicos (docs/parametros.md sección 10 y docs/mejoras.md)
# ---------------------------------------------------------------------------
MARGEN_VEH = 54_372            # contribución por vehículo: $64.046 − $9.674 variables
CRECIMIENTO = 0.03             # crecimiento anual del mercado (ANAC/Forecast)
TASA = 0.10                    # tasa de descuento anual
HORIZONTE = 10                 # años
VOLUMEN_0 = 679                # veh/día actual
USD, VALOR_AUTO_USD, COSTO_CAPITAL = 950, 20_000, 0.10   # capital inmovilizado de clientes
LIM_SERVICIO_BASE = 764        # λ máx. con Wq despacho ≤ 72 h (docs/pruebas_carga.md)

# Costo mensual ($ M) e inversión inicial ($ M) — docs/mejoras.md, secciones 2 y 3
COSTOS = {
    "base": (0.0, 0.0),
    "M1": (10.4, 20.0),
    "M2": (14.8, 0.0),
    "M3": (7.1, 25.0),
    "M4": (8.7, 95.0),
    "C": (17.5 + 2.2, 45.0),        # M1 + M3 permanentes + M2 flexible en eventos (~$2,2 M/mes)
    "C2": (14.8 + 7.1, 25.0),       # M2 + M3 permanentes
}
NOMBRE = {"base": "Base", "M1": "M1 · 10 cuadrillas", "M2": "M2 · despacho 06–22 h",
          "M3": "M3 · 3 técnicos", "M4": "M4 · agendamiento",
          "C": "C · M1 + M3 (+ M2 en eventos)", "C2": "C2 · M2 + M3"}
ORDEN = ["base", "M1", "M2", "M3", "M4", "C", "C2"]


def capacidades(cfg):
    """Capacidad teórica (veh/día) del despacho y del taller para una configuración."""
    lam = {c: lambda_clase(cfg, c) for c in CLASES}
    tot = sum(lam.values())
    t_desp = sum(lam[c] * servicio_medio_h(cfg["servicio"][c]["despacho"]) for c in CLASES) / tot
    abre, cierra = cfg["horario_despacho"]
    cap_desp = cfg["servidores"]["despacho"] * (cierra - abre) / t_desp
    # Taller: horas de trabajo por vehículo que entra al sistema (solo los dañados lo usan)
    h_taller = sum(lam[c] / tot * cfg["p_dano"][c] * servicio_medio_h(cfg["servicio"][c]["taller"])
                   for c in CLASES)
    cap_taller = cfg["servidores"]["taller"] * 24 / h_taller
    return cap_desp, cap_taller


def limites():
    """λ máximo estable y con nivel de servicio por escenario."""
    cap_base, _ = capacidades(CONFIG)
    k = LIM_SERVICIO_BASE / cap_base                       # 0,898
    # λ máx. con servicio simulado para C (carga_mejora.csv, interpolación en Wq = 72 h)
    c = pd.read_csv(os.path.join(RES, "carga_mejora.csv"))
    s = c[(c.clave == "despacho") & (c.indicador == "Wq")].sort_values("factor")
    lam_c = np.interp(72, s.media.values, s.lambda_veh_dia.values)
    filas = []
    for e in ORDEN:
        cfg = CONFIG if e == "base" else nueva_config(**ESCENARIOS[e][1])
        cd, ct = capacidades(cfg)
        limitante = "despacho" if cd <= ct else "taller"
        if e == "base":
            serv, fuente = LIM_SERVICIO_BASE, "simulado"
        elif e == "C":
            serv, fuente = lam_c, "simulado"
        else:
            serv, fuente = k * min(cd, ct), "estimado"
        filas.append(dict(escenario=e, cap_despacho=cd, cap_taller=ct, lambda_max_estable=min(cd, ct),
                          estacion_limitante=limitante, lambda_max_servicio=serv, fuente_servicio=fuente))
    return pd.DataFrame(filas)


def indicadores():
    r = pd.read_csv(os.path.join(RES, "mejoras.csv"))
    def v(esc, est, ind, col="media"):
        x = r[(r.escenario == esc) & (r.estacion == est) & (r.indicador == ind)][col]
        return x.iloc[0] if len(x) else np.nan
    filas = []
    for e in ORDEN:
        if e not in set(r.escenario):
            continue
        filas.append(dict(
            escenario=e,
            W_dias=v(e, "Sistema completo", "W") / 24, W_h=v(e, "Sistema completo", "W", "semi_amplitud") / 24,
            Wq_dias=v(e, "Sistema completo", "Wq") / 24,
            L=v(e, "Sistema completo", "L"), Lq=v(e, "Sistema completo", "Lq"),
            throughput=v(e, "Sistema completo", "throughput"),
            rho_despacho=v(e, "Despacho madrina", "rho"), Wq_despacho=v(e, "Despacho madrina", "Wq"),
            rho_taller=v(e, "Taller", "rho"), Wq_taller=v(e, "Taller", "Wq"),
            bloqueados_sag=v(e, "Control SAG", "bloqueados"),
        ))
    return pd.DataFrame(filas)


def flujos(lim, escala=1.0, fraccion_perdida=1.0):
    """
    Flujo anual a 10 años de cada mejora frente a la base ($ M).
    escala: factor aplicado al límite de servicio de TODOS los escenarios
            (p. ej. 679/764 si el límite real de la base fuera el volumen actual).
    fraccion_perdida: parte del volumen sobre el límite que se pierde sin la mejora.
    """
    base_serv = escala * lim.set_index("escenario").loc["base", "lambda_max_servicio"]
    filas = []
    for _, f in lim.iterrows():
        e = f.escenario
        if e == "base":
            continue
        mensual, inversion = COSTOS[e]
        acum = -inversion
        filas.append(dict(escenario=e, anio=0, volumen=VOLUMEN_0, extra_veh_dia=0, beneficio=0,
                          costo=inversion, flujo=-inversion, flujo_desc=-inversion, van_acum=acum))
        for t in range(1, HORIZONTE + 1):
            d = VOLUMEN_0 * (1 + CRECIMIENTO) ** t
            extra = fraccion_perdida * max(0.0, min(d, escala * f.lambda_max_servicio) - min(d, base_serv))
            beneficio = extra * 365 * MARGEN_VEH / 1e6
            costo = mensual * 12
            flujo = beneficio - costo
            fd = flujo / (1 + TASA) ** t
            acum += fd
            filas.append(dict(escenario=e, anio=t, volumen=d, extra_veh_dia=extra, beneficio=beneficio,
                              costo=costo, flujo=flujo, flujo_desc=fd, van_acum=acum))
    return pd.DataFrame(filas)


def sensibilidad(lim, ind):
    """VAN y año de recuperación bajo supuestos alternativos."""
    k = VOLUMEN_0 / LIM_SERVICIO_BASE        # límites un 11 % menores: la base ya está en su límite
    casos = [("1. Central: la base pierde volumen desde 764 veh/día (año 4)", 1.0, 1.0),
             ("2. Central, pero solo se pierde el 50 % del exceso", 1.0, 0.5),
             ("3. La base ya está en su límite (679 veh/día, hoy)", k, 1.0),
             ("4. Ya en el límite y se pierde el 50 %", k, 0.5)]
    filas = []
    for nombre, esc, fr in casos:
        eco = resumen_economico(flujos(lim, esc, fr), ind)
        for _, f in eco.iterrows():
            filas.append(dict(caso=nombre, escenario=f.escenario, van_10_anios=f.van_10_anios,
                              anio_recuperacion=f.anio_recuperacion))
    return pd.DataFrame(filas)


def resumen_economico(fl, ind):
    filas = []
    lq_base = ind.set_index("escenario").loc["base", "Lq"]
    for e, x in fl.groupby("escenario", sort=False):
        mensual, inversion = COSTOS[e]
        van = x.van_acum.iloc[-1]
        positivos = x[(x.anio > 0) & (x.van_acum >= 0)]
        payback = int(positivos.anio.iloc[0]) if len(positivos) else None
        lq = ind.set_index("escenario").loc[e, "Lq"] if e in set(ind.escenario) else np.nan
        ahorro_clientes = (lq_base - lq) * VALOR_AUTO_USD * USD * COSTO_CAPITAL / 12 / 1e6
        filas.append(dict(escenario=e, costo_mensual=mensual, inversion=inversion,
                          veh_dia_para_pagarse=mensual * 1e6 / (MARGEN_VEH * 30.4),
                          van_10_anios=van, anio_recuperacion=payback,
                          ahorro_clientes_mensual=ahorro_clientes))
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Gráficos (paleta categórica validada, orden fijo por escenario)
# ---------------------------------------------------------------------------
COLOR = {"M1": "#257de0", "M2": "#f47230", "M3": "#00b894", "M4": "#f2a600",
         "C": "#6a4ce2", "C2": "#ec4647", "base": "#9a9a9a"}
TEXTO, TEXTO2, GRILLA = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": GRILLA, "axes.labelcolor": TEXTO2,
    "xtick.color": TEXTO2, "ytick.color": TEXTO2, "axes.titlecolor": TEXTO,
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.grid": True, "grid.color": GRILLA, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
})


def _guardar(fig, nombre):
    os.makedirs(GRAF, exist_ok=True)
    ruta = os.path.join(GRAF, nombre)
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  ", os.path.relpath(ruta, RAIZ))


def g_costo_vs_tiempo(ind):
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for _, f in ind.iterrows():
        e = f.escenario
        x = COSTOS[e][0]
        ax.errorbar(x, f.W_dias, yerr=f.W_h, fmt="o", color=COLOR[e], markersize=11,
                    markeredgecolor="white", markeredgewidth=2, ecolor=COLOR[e], elinewidth=1.5, capsize=4)
        dx, dy, ha = {"M4": (-10, -16, "right"), "M1": (10, 6, "left"),
                      "M2": (10, -14, "left")}.get(e, (10, 4, "left"))
        ax.annotate(NOMBRE[e], (x, f.W_dias), xytext=(dx, dy), textcoords="offset points",
                    color=TEXTO, fontsize=10, ha=ha)
    ax.set_xlabel("Costo mensual ($ millones; M4, M1, M3, C y C2 tienen además inversión inicial)")
    ax.set_ylabel("Días en el terminal (W del sistema)")
    ax.set_xlim(-1.5, 28)
    ax.set_ylim(0, None)
    ax.set_title("Costo mensual vs. tiempo en el terminal (media ± IC 95 %)")
    _guardar(fig, "14_costo_vs_tiempo.png")


def g_van(fl):
    fig, ax = plt.subplots(figsize=(10, 5.5))
    finales = []
    for e, x in fl.groupby("escenario", sort=False):
        ax.plot(x.anio, x.van_acum / 1000, color=COLOR[e], linewidth=2, marker="o", markersize=5)
        finales.append([x.anio.iloc[-1], x.van_acum.iloc[-1] / 1000, NOMBRE[e]])
    finales.sort(key=lambda f: f[1])
    sep = (ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.05
    for i in range(1, len(finales)):
        finales[i][1] = max(finales[i][1], finales[i - 1][1] + sep)
    for x, y, n in finales:
        ax.text(x + 0.2, y, n, color=TEXTO, fontsize=9, va="center")
    ax.axhline(0, color=TEXTO2, linewidth=1)
    ax.axvline(4, color=TEXTO2, linestyle=":", linewidth=1)
    ax.text(4.05, ax.get_ylim()[1], " año 4: la base rompe\n el nivel de servicio", color=TEXTO2,
            fontsize=9, va="top")
    ax.set_xlim(0, HORIZONTE + 3.2)
    ax.set_xticks(range(0, HORIZONTE + 1))
    ax.set_xlabel("Año")
    ax.set_ylabel("VAN acumulado ($ miles de millones)")
    ax.set_title("VAN acumulado de cada mejora frente a la base (10 % anual, mercado +3 % anual)")
    _guardar(fig, "15_van_acumulado.png")


def g_lambda(lim):
    fig, ax = plt.subplots(figsize=(10, 5))
    y = np.arange(len(lim))[::-1]
    ax.barh(y + 0.18, lim.lambda_max_estable, height=0.34, color="#257de0", label="λ máx. estable (capacidad)")
    ax.barh(y - 0.18, lim.lambda_max_servicio, height=0.34, color="#f47230",
            label="λ máx. con nivel de servicio (Wq despacho ≤ 72 h)")
    for yi, (_, f) in zip(y, lim.iterrows()):
        ax.text(f.lambda_max_estable + 8, yi + 0.18, f"{f.lambda_max_estable:,.0f} ({f.estacion_limitante})"
                .replace(",", "."), va="center", fontsize=9, color=TEXTO)
        ax.text(f.lambda_max_servicio + 8, yi - 0.18, f"{f.lambda_max_servicio:,.0f}"
                .replace(",", ".") + ("" if f.fuente_servicio == "simulado" else " (estimado)"),
                va="center", fontsize=9, color=TEXTO)
    ax.axvline(VOLUMEN_0, color=TEXTO2, linestyle=":", linewidth=1)
    ax.text(VOLUMEN_0, len(lim) - 0.35, " volumen actual 679", color=TEXTO2, fontsize=9)
    ax.set_yticks(y, [NOMBRE[e] for e in lim.escenario])
    ax.set_xlim(0, lim.lambda_max_estable.max() * 1.3)
    ax.set_xlabel("Vehículos por día")
    ax.grid(axis="y", visible=False)
    ax.set_title("Nuevo λ máximo por escenario", pad=30)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=9, borderaxespad=0.2)
    _guardar(fig, "16_lambda_max.png")


def main():
    ind = indicadores()
    lim = limites()
    fl = flujos(lim)
    eco = resumen_economico(fl, ind)
    tabla = ind.merge(lim, on="escenario").merge(eco, on="escenario", how="left")
    tabla.to_csv(os.path.join(RES, "comparacion.csv"), index=False)
    fl.to_csv(os.path.join(RES, "comparacion_flujos.csv"), index=False)
    sen = sensibilidad(lim, ind)
    sen.to_csv(os.path.join(RES, "comparacion_sensibilidad.csv"), index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 40):
        print(ind.round(2).to_string(index=False), "\n")
        print(lim.round(0).to_string(index=False), "\n")
        print(eco.round(1).to_string(index=False), "\n")
        print(fl[fl.anio.isin([4, 5, 6, 8, 10])].pivot_table(index="anio", columns="escenario",
                                                                values="van_acum").round(0).to_string())
        print("\nSensibilidad (VAN 10 años, $ M / año de recuperación):")
        sen["txt"] = sen.van_10_anios.round(0).astype(int).astype(str) + " / " + \
            sen.anio_recuperacion.map(lambda a: "—" if pd.isna(a) else f"año {int(a)}")
        print(sen.pivot(index="caso", columns="escenario", values="txt").to_string())
    print("\nGráficos:")
    g_costo_vs_tiempo(ind)
    g_van(fl)
    g_lambda(lim)


if __name__ == "__main__":
    main()
