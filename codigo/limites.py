"""
Límites del terminal a partir de las pruebas de carga, réplica por réplica.

Como el número de buques que llega es aleatorio, cada réplica recibe un volumen
real distinto del nominal (λ × factor). Aquí se usa el volumen REAL de cada
réplica (vehículos descargados por día) para estimar:
  1) el máximo que el sistema puede despachar (límite de estabilidad), y
  2) el volumen máximo que cumple el nivel de servicio (Wq despacho <= 72 h).

Uso:   python codigo/limites.py
Salida: resultados/limites.csv, resultados/graficos/10_limites.png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
NIVEL_WQ_H = 72          # nivel de servicio: espera por camión <= 3 días
NIVEL_W_DIAS = 10        # y tiempo total en el terminal <= 10 días

r = pd.read_csv(os.path.join(RES, "carga_replicas.csv"))
p = r.pivot_table(index=["factor", "replica"], columns=["estacion", "indicador"], values="valor")
d = pd.DataFrame({
    "factor": p.index.get_level_values(0),
    "entrada": p[("descarga", "throughput")].values,       # volumen real que llegó y se descargó
    "salida": p[("sistema", "throughput")].values,         # despachados
    "rho_despacho": p[("despacho", "rho")].values,
    "Wq_despacho": p[("despacho", "Wq")].values,
    "W_dias": p[("sistema", "W")].values / 24,
    "bloqueados": p[("sistema", "bloqueados")].values,
})
d.to_csv(os.path.join(RES, "limites.csv"), index=False)

# 1) Capacidad máxima de despacho: promedio de la salida en réplicas saturadas
sat = d[d.rho_despacho >= 0.93]
cap = sat.salida.mean()
print(f"Réplicas saturadas (ρ despacho ≥ 0,93): {len(sat)} · salida media = {cap:.0f} ± "
      f"{1.96 * sat.salida.std() / np.sqrt(len(sat)):.0f} veh/día (máx {sat.salida.max():.0f})")

# 2) Nivel de servicio: ajuste exponencial Wq = a·exp(b·entrada) en zona no saturada
ns = d[d.rho_despacho < 0.93]
b, ln_a = np.polyfit(ns.entrada, np.log(ns.Wq_despacho), 1)
v_wq = (np.log(NIVEL_WQ_H) - ln_a) / b
b2, ln_a2 = np.polyfit(ns.entrada, np.log(ns.W_dias), 1)
v_w = (np.log(NIVEL_W_DIAS) - ln_a2) / b2
print(f"Wq despacho = 72 h cuando el volumen real ≈ {v_wq:.0f} veh/día")
print(f"W sistema = 10 días cuando el volumen real ≈ {v_w:.0f} veh/día")
print(f"Correlación volumen–Wq (no saturadas): {np.corrcoef(ns.entrada, ns.Wq_despacho)[0,1]:.2f}")

# Gráfico
TEXTO, TEXTO2, GRILLA = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRILLA, "axes.labelcolor": TEXTO2,
                     "xtick.color": TEXTO2, "ytick.color": TEXTO2, "axes.titlecolor": TEXTO,
                     "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
                     "axes.grid": True, "grid.color": GRILLA, "axes.spines.top": False,
                     "axes.spines.right": False, "legend.frameon": False})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))
col = np.where(d.rho_despacho >= 0.93, "#f47230", "#257de0")
a1.scatter(d.entrada, d.salida, c=col, s=45, edgecolor="white", linewidth=1.5, zorder=3)
x = np.linspace(d.entrada.min(), d.entrada.max(), 2)
a1.plot(x, x, color=TEXTO2, linestyle=":", linewidth=1)
a1.text(x[1], x[1], " salida = entrada", color=TEXTO2, fontsize=9, va="bottom", ha="right")
a1.axhline(cap, color="#f47230", linestyle="--", linewidth=1)
a1.text(d.entrada.min(), cap, f" techo ≈ {cap:.0f} veh/día", color=TEXTO, fontsize=9, va="bottom")
a1.set_xlabel("Volumen real que llegó (veh/día)")
a1.set_ylabel("Vehículos despachados por día")
a1.set_title(f"Límite de estabilidad: la salida no supera ~{cap:.0f}/día")

xs = np.linspace(ns.entrada.min(), ns.entrada.max(), 50)
a2.scatter(d.entrada, d.Wq_despacho, c=col, s=45, edgecolor="white", linewidth=1.5, zorder=3)
a2.plot(xs, np.exp(ln_a + b * xs), color="#257de0", linewidth=2)
a2.axhline(NIVEL_WQ_H, color=TEXTO2, linestyle="--", linewidth=1)
a2.axvline(v_wq, color=TEXTO2, linestyle="--", linewidth=1)
a2.text(v_wq, a2.get_ylim()[1], f" {v_wq:.0f} veh/día", color=TEXTO, fontsize=9, va="top")
a2.text(a2.get_xlim()[0], NIVEL_WQ_H, " nivel de servicio: 72 h", color=TEXTO2, fontsize=9, va="bottom")
a2.set_xlabel("Volumen real que llegó (veh/día)")
a2.set_ylabel("Espera por camión, Wq despacho (h)")
a2.set_title("Nivel de servicio: espera por camión ≤ 3 días")
fig.text(0.01, -0.02, "Cada punto es una réplica de 120 días · naranjo = despacho saturado (ρ ≥ 0,93)",
         color=TEXTO2, fontsize=9)
fig.tight_layout()
ruta = os.path.join(RES, "graficos", "10_limites.png")
fig.savefig(ruta, dpi=150, bbox_inches="tight")
print("Gráfico:", os.path.relpath(ruta, RAIZ))
