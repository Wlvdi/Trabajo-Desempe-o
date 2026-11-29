"""
Simulación de los escenarios de mejora de docs/mejoras.md (paso 5.2).

Partes (se pueden correr por separado con --partes):

  escenarios : la base, las mejoras permanentes por separado (M1, M3) y
               combinadas (C = M1 + M3), con la misma duración que el escenario
               base (1 año + 30 días de warm-up) y las mismas semillas (1..5).
               Se usan NÚMEROS ALEATORIOS COMUNES (cfg rng_llegadas): la semilla i
               trae exactamente los mismos buques en todos los escenarios, así que
               cada mejora se compara réplica contra réplica con la base. Por eso la
               base se vuelve a simular con esta opción (resultados/base_1anio_*
               usan el generador único de CIW y sus buques no coinciden). Tras
               simular se verifica la validez con la diferencia pareada y se indica
               si hacen falta más réplicas (--replicas N agrega las que falten).
               M2 (horario 06:00-22:00) y M4 (agendamiento) también se simulan como
               mejoras permanentes por separado, para compararlas con M1; en la
               propuesta C, M2 se usa solo en eventos (ver "eventos").
  carga      : pruebas de carga del mejor escenario (C), con el mismo método que
               codigo/pruebas_carga.py (λ x 1,2 a 1,8 en pasos de 0,2; 3 réplicas x 120
               días). El nivel 1,0 es el propio escenario C de 1 año.
  eventos    : temporada alta y paro de camioneros con la propuesta C, sin y con
               M2 flexible (despacho 06:00-22:00 solo mientras se necesita); 3 réplicas.
               Hasta el inicio del evento las corridas con y sin M2 son idénticas
               (misma semilla), así que la comparación es pareada.

Nota: con el generador único de CIW, al cambiar el modelo cambia el orden de los
eventos y la misma semilla no produce los mismos buques: el volumen de cada
réplica (529 a 687 veh/día en la base) pesaba más que el efecto de las mejoras.
Por eso escenarios y eventos usan números aleatorios comunes. Las pruebas de carga
no: se comparan con resultados/carga.csv (base), que tampoco los usa.

M4 (agendamiento) se simula con la reducción supuesta del 20 % en el tiempo de
carga; su sensibilidad (−10 % / −30 %) no se simula porque no forma parte de la
propuesta elegida (docs/mejoras.md, propuesta C).

Todas las corridas van en un solo grupo de procesos, de la más lenta a la más
rápida, para usar el mínimo de tiempo. Cada corrida se guarda en resultados/parcial/ apenas termina: si se interrumpe,
al volver a ejecutar se retoma donde quedó.

Uso:
    python codigo/simular_mejoras.py                       # todas las partes
    python codigo/simular_mejoras.py --partes escenarios carga
    python codigo/simular_mejoras.py --replicas 8          # si la validación pide más réplicas
    python codigo/simular_mejoras.py --solo-resumen        # rehace CSV y gráficos sin simular
    python codigo/simular_mejoras.py --prueba              # corrida corta para verificar
Salidas:
    resultados/mejoras.csv, mejoras_replicas.csv        escenarios
    resultados/mejoras_validez.csv                      diferencia pareada vs. base y validez
    resultados/carga_mejora.csv, carga_mejora_replicas.csv
    resultados/eventos_mejora_resumen.csv, eventos_mejora_series.csv
    resultados/graficos/11_mejoras_comparacion.png, 12_carga_mejora.png,
                        13_eventos_mejora.png
"""
import argparse
import math
import os
import time
from multiprocessing import Pool

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

import escenarios_especiales as ev
import pruebas_carga as pc
from modelo import CONFIG, NOMBRES, nueva_config
from simular import SISTEMA, indicadores_replica, resumir

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RAIZ, "resultados")
GRAF = os.path.join(RES, "graficos")

# Misma duración y semillas que el escenario base (docs/resultados_base.md).
# 5 réplicas por escenario: suficiente si pasa la validación (ver validar()).
DIAS, WARMUP, REPLICAS = 395, 30, 5
PRECISION = 0.10          # semi-amplitud aceptada del IC de la diferencia: ±10 % de la base
NAC = dict(rng_llegadas=True)   # números aleatorios comunes
BASE_REPLICAS = os.path.join(RES, "base_1anio_replicas.csv")


# (descripción, cambios sobre CONFIG) — ver docs/mejoras.md
ESCENARIOS = {
    "M1": ("10 cuadrillas de despacho", dict(servidores__despacho=10)),
    "M2": ("Despacho de 06:00 a 22:00", dict(horario_despacho=(6, 22))),
    "M3": ("3 técnicos de taller", dict(servidores__taller=3)),
    "M4": ("Agendamiento (carga −20 %)",
           dict(servicio__liv__despacho=("tri", 3, 5, 7), servicio__pes__despacho=("tri", 8, 12, 16))),
    "C": ("Propuesta: M1 + M3", dict(servidores__despacho=10, servidores__taller=3)),
    "C2": ("Alternativa: M2 + M3", dict(horario_despacho=(6, 22), servidores__taller=3)),
}
DESCRIPCION = {"base": "Escenario base", **{k: v[0] for k, v in ESCENARIOS.items()}}
# Duración relativa esperada de una corrida (para lanzar primero las más lentas):
# sin mejorar el despacho las colas son largas y CIW es más lento
LENTITUD = {"base": 4, "M3": 4, "M2": 1.3, "M1": 1, "M4": 1, "C": 1, "C2": 1}
MEJOR = "C"

# Pruebas de carga del mejor escenario (mismo método que pruebas_carga.py)
FACTORES = [1.2, 1.4, 1.6, 1.8]
CARGA_REPLICAS, CARGA_DIAS, CARGA_WARMUP = 3, 120, 30

# Eventos con la propuesta C, sin y con M2 flexible (ventanas en días)
EV0 = ev.EV_INI                                   # día 45
M2_TEMPORADA = (EV0 * 24, (EV0 + 30) * 24, (6, 22))          # activo durante los 30 días
M2_PARO = ((EV0 + 4) * 24, (EV0 + 14) * 24, (6, 22))         # 10 días tras el paro
# Los eventos "base_*" usan la configuración base (sin M1 ni M3) y los mismos
# buques que los de C, para comparar el evento con y sin la propuesta.
BASE_SIN_C = dict(servidores__despacho=CONFIG["servidores"]["despacho"],
                  servidores__taller=CONFIG["servidores"]["taller"])
EVENTOS = {
    "base_normal": ("Base · operación normal", dict(BASE_SIN_C), EV0 + 30),
    "base_temporada": ("Base · temporada alta",
                       dict(BASE_SIN_C, temporada_alta=(EV0 * 24, (EV0 + 30) * 24, 1.5)), EV0 + 30),
    "base_paro": ("Base · paro de camioneros",
                  dict(BASE_SIN_C, paro_despacho=(EV0 * 24, (EV0 + 4) * 24)), EV0 + 4),
    "C_normal": ("C · operación normal", dict(), EV0 + 30),
    "C_temporada": ("C · temporada alta", dict(temporada_alta=(EV0 * 24, (EV0 + 30) * 24, 1.5)), EV0 + 30),
    "C_temporada_M2": ("C + M2 · temporada alta",
                       dict(temporada_alta=(EV0 * 24, (EV0 + 30) * 24, 1.5),
                            horario_extendido=M2_TEMPORADA), EV0 + 30),
    "C_paro": ("C · paro de camioneros", dict(paro_despacho=(EV0 * 24, (EV0 + 4) * 24)), EV0 + 4),
    "C_paro_M2": ("C + M2 · paro de camioneros",
                  dict(paro_despacho=(EV0 * 24, (EV0 + 4) * 24), horario_extendido=M2_PARO), EV0 + 4),
}
EVENTOS_REPLICAS = 3


# =============================================================================
# Ejecución en paralelo con checkpoints
# =============================================================================
def _trabajo(tarea):
    """Una corrida. tarea = (tipo, clave, réplica, parámetros); guarda su CSV."""
    tipo, clave, rep, p = tarea
    t0 = time.time()
    if tipo == "escenario":
        cfg = nueva_config(t_sim_h=p["dias"] * 24, warmup_h=p["warmup"] * 24, **p["cambios"])
        res = indicadores_replica(cfg, cfg["semilla_base"] + rep)
        df = pd.DataFrame([dict(escenario=clave, replica=rep + 1, semilla=cfg["semilla_base"] + rep,
                                estacion=e, indicador=i, valor=v) for (e, i), v in res.items()])
        df.to_csv(p["ruta"], index=False, encoding="utf-8")
    elif tipo == "carga":
        cfg = nueva_config(tiempo_entre_buques_h=CONFIG["tiempo_entre_buques_h"] / p["factor"],
                           t_sim_h=p["dias"] * 24, warmup_h=p["warmup"] * 24, **p["cambios"])
        res = indicadores_replica(cfg, cfg["semilla_base"] + rep)
        df = pd.DataFrame([dict(escenario=clave, factor=p["factor"], replica=rep + 1,
                                semilla=cfg["semilla_base"] + rep, estacion=e, indicador=i, valor=v)
                           for (e, i), v in res.items()])
        df.to_csv(p["ruta"], index=False, encoding="utf-8")
    else:  # evento
        cambios = {**ESCENARIOS[MEJOR][1], **p["cambios"], **NAC}   # p["cambios"] puede anular C
        cfg = nueva_config(t_sim_h=ev.T_DIAS * 24, warmup_h=ev.WARMUP_DIAS * 24, **cambios)
        diaria, resumen = ev.medir_evento(cfg, clave, rep, p["fin_ventana"])
        diaria.to_csv(p["ruta"] + "_serie.csv", index=False)
        pd.DataFrame([resumen]).to_csv(p["ruta"] + "_resumen.csv", index=False)
    return tipo, clave, rep, p, time.time() - t0


def _hecha(t):
    ruta = t[3]["ruta"]
    return os.path.exists(ruta if t[0] != "evento" else ruta + "_resumen.csv")


def ejecutar(tareas, procesos):
    pendientes = [t for t in tareas if not _hecha(t)]
    print(f"{len(tareas)} corridas ({len(tareas) - len(pendientes)} ya guardadas, "
          f"{len(pendientes)} pendientes) · {procesos} procesos", flush=True)
    if not pendientes:
        return
    for t in pendientes:
        os.makedirs(os.path.dirname(t[3]["ruta"]), exist_ok=True)
    t0 = time.time()
    with Pool(min(procesos, len(pendientes))) as pool:
        for k, (tipo, clave, rep, p, seg) in enumerate(pool.imap_unordered(_trabajo, pendientes), 1):
            extra = f" λ×{p['factor']:.1f}" if tipo == "carga" else ""
            print(f"  {tipo:9s} {clave:15s}{extra:7s} réplica {rep + 1:>2}: {seg:6.0f} s"
                  f"   [{k}/{len(pendientes)}, {(time.time() - t0) / 60:5.1f} min]", flush=True)


# =============================================================================
# Parte 1: escenarios
# =============================================================================
def _carpeta(nombre, dias, warmup):
    return os.path.join(RES, "parcial", nombre, f"{dias:g}d_w{warmup:g}d")


def tareas_escenarios(claves, dias, warmup, replicas, incluir_base):
    defs = {**ESCENARIOS, "base": ("", {})}
    carpeta = _carpeta("mejoras_nac", dias, warmup)
    lista = claves + (["base"] if incluir_base else [])
    return [("escenario", k, r, dict(dias=dias, warmup=warmup, cambios={**defs[k][1], **NAC},
                                      ruta=os.path.join(carpeta, f"{k}_r{r + 1:02d}.csv")))
            for k in lista for r in range(replicas)]


def leer_escenarios(tareas):
    # Cada escenario puede tener distinto número de réplicas (se agregan solo donde
    # la validación lo pide); validar() compara con la base solo las semillas comunes.
    reps = pd.concat([pd.read_csv(t[3]["ruta"]) for t in tareas if _hecha(t)], ignore_index=True)
    orden = {e: i for i, e in enumerate(["base"] + list(ESCENARIOS))}
    reps = reps.sort_values(["escenario"], key=lambda c: c.map(orden), kind="stable")
    filas = []
    for esc, x in reps.groupby("escenario", sort=False):
        r = resumir(x)
        r.insert(0, "descripcion", DESCRIPCION.get(esc, esc))
        r.insert(0, "escenario", esc)
        filas.append(r)
    res = pd.concat(filas, ignore_index=True)
    # Diferencia contra la base (misma estación e indicador)
    base = res[res["escenario"] == "base"].set_index(["estacion", "indicador"])["media"]
    clave = list(zip(res["estacion"], res["indicador"]))
    res["media_base"] = [base.get(k, np.nan) for k in clave]
    res["cambio_vs_base_pct"] = 100 * (res["media"] / res["media_base"] - 1)
    return reps, res


# Indicadores clave para la tabla y los gráficos: (estación, indicador, etiqueta, escala)
CLAVES = [
    ("Despacho madrina", "rho", "ρ despacho", 1),
    ("Despacho madrina", "Wq", "Wq despacho (h)", 1),
    ("Taller", "rho", "ρ taller", 1),
    ("Taller", "Wq", "Wq taller (h)", 1),
    ("Control SAG", "Wq", "Wq SAG (h)", 1),
    ("Control SAG", "bloqueados", "Bloqueados SAG/año", 1),
    ("Patio", "ocupacion_fisica", "Ocupación patio", 1),
    ("Sistema completo", "W", "W sistema (días)", 1 / 24),
    ("Sistema completo", "throughput", "Despachados/día", 1),
]


def tabla_clave(res):
    filas = {}
    for _, f in res.iterrows():
        for est, ind, etq, esc in CLAVES:
            if f["estacion"] == est and f["indicador"] == ind:
                m, h = f["media"] * esc, (f["semi_amplitud"] or 0) * esc
                dec = 2 if ind == "rho" else (1 if abs(m) < 100 else 0)
                filas.setdefault(f["escenario"], {})[etq] = f"{m:.{dec}f} ± {h:.{dec}f}"
    return pd.DataFrame.from_dict(filas, orient="index")


# Indicadores con los que se juzga la validez: (estación, indicador, etiqueta)
VALIDAR = [("descarga", "Wq", "Wq descarga"), ("despacho", "rho", "ρ despacho"),
           ("despacho", "Wq", "Wq despacho"), ("taller", "Wq", "Wq taller"),
           ("sag", "Wq", "Wq SAG"), (SISTEMA, "W", "W sistema"),
           (SISTEMA, "throughput", "Despachados/día")]


def validar(reps):
    """
    Comparación PAREADA con la base (misma semilla = mismos buques), en escala
    relativa: r_i = ln(mejora_i / base_i) en cada réplica.

    Se usa el cociente y no la diferencia porque las esperas son positivas,
    muy asimétricas y varían mucho de un año a otro (según cuántos buques
    grandes llegan juntos): una mejora las reduce en PROPORCIÓN (p. ej. el SAG
    baja entre 20 % y 86 % según la réplica), y la diferencia en horas mezcla
    ese efecto con el tamaño del año.
      - cambio_pct e IC: exp(media de r) - 1, con IC 95 % (t de Student, n-1 g.l.).
      - p: test t pareado sobre r (¿el cambio es real o es azar?).
      - h_rel: semi-amplitud del IC del cambio relativo.
      - n_para_10pct: réplicas para h_rel <= PRECISION (n = n0 (h0/h)^2).
    VÁLIDO si el cambio es significativo (p < 0,05: el signo del efecto ya es
    seguro) o si su IC ya es <= ±10 % (el efecto, aunque sea nulo, está acotado).
    En ambos casos más réplicas no cambian la conclusión.
    """
    filas = []
    for esc in [e for e in reps["escenario"].unique() if e != "base"]:
        for clave, ind, etq in VALIDAR:
            def sel(e):
                return reps[(reps["escenario"] == e) & (reps["estacion"] == clave) &
                            (reps["indicador"] == ind)].set_index("semilla")["valor"]
            x, b = sel(esc), sel("base")
            par = pd.concat([x, b], axis=1, keys=["x", "b"]).dropna()
            par = par[(par["x"] > 0) & (par["b"] > 0)]
            r = np.log(par["x"] / par["b"])
            n = len(r)
            h = stats.t.ppf(0.975, n - 1) * r.std(ddof=1) / math.sqrt(n) if n > 1 else np.nan
            m = r.mean()
            h_rel = math.exp(h) - 1 if not np.isnan(h) else np.nan   # ± relativo del cambio
            p = stats.ttest_1samp(r, 0).pvalue if n > 1 else np.nan
            p = 1.0 if np.isnan(p) else p          # cambio idéntico en todas las réplicas
            n_nec = (max(n, math.ceil(n * (h / math.log(1 + PRECISION)) ** 2))
                     if not np.isnan(h) else np.nan)
            valido = bool((p < 0.05) or (h_rel <= PRECISION))
            filas.append(dict(escenario=esc, indicador=etq, replicas=n, media=par["x"].mean(),
                              media_base=par["b"].mean(), cambio_pct=100 * (math.exp(m) - 1),
                              ic95_cambio_inf=100 * (math.exp(m - h) - 1),
                              ic95_cambio_sup=100 * (math.exp(m + h) - 1),
                              h_rel=h_rel, p_pareado=p, n_para_10pct=n_nec, valido=valido))
    return pd.DataFrame(filas)


# =============================================================================
# Parte 2: pruebas de carga del mejor escenario
# =============================================================================
def tareas_carga(dias, warmup, replicas, factores):
    carpeta = _carpeta(f"carga_{MEJOR}", dias, warmup)
    return [("carga", MEJOR, r, dict(factor=f, dias=dias, warmup=warmup, cambios=ESCENARIOS[MEJOR][1],
                                      ruta=os.path.join(carpeta, f"f{f:.2f}_r{r + 1:02d}.csv")))
            for f in factores for r in range(replicas)]


def leer_carga(tareas):
    reps = pd.concat([pd.read_csv(t[3]["ruta"]) for t in tareas if _hecha(t)], ignore_index=True)
    res = pc.resumir(reps.drop(columns="escenario"))
    res.insert(0, "escenario", MEJOR)
    return reps, res


def limites_carga(res, cfg):
    """Capacidad teórica, salida máxima simulada y λ máximo con Wq despacho ≤ 72 h."""
    cap = pc.capacidad_despacho_dia(cfg)
    s = res[(res["clave"] == "despacho") & (res["indicador"] == "Wq")].sort_values("factor")
    lam, wq = s["lambda_veh_dia"].values, s["media"].values
    lam_srv = np.nan
    for i in range(1, len(lam)):
        if wq[i - 1] <= 72 < wq[i]:          # interpolación lineal en el cruce
            lam_srv = lam[i - 1] + (72 - wq[i - 1]) * (lam[i] - lam[i - 1]) / (wq[i] - wq[i - 1])
            break
    if np.isnan(lam_srv) and len(wq) and wq[-1] <= 72:
        lam_srv = np.inf                       # no se cruza en el rango probado
    thr = res[(res["clave"] == SISTEMA) & (res["indicador"] == "throughput")]
    return cap, lam_srv, thr["media"].max()


# =============================================================================
# Parte 3: eventos con la propuesta C (sin y con M2 flexible)
# =============================================================================
def tareas_eventos(replicas):
    carpeta = os.path.join(RES, "parcial", "eventos_mejora_nac")
    return [("evento", k, r, dict(cambios=v[1], fin_ventana=v[2],
                                   ruta=os.path.join(carpeta, f"{k}_r{r + 1}")))
            for k, v in EVENTOS.items() for r in range(replicas)]


def leer_eventos(tareas):
    hechas = [t for t in tareas if _hecha(t)]
    series = pd.concat([pd.read_csv(t[3]["ruta"] + "_serie.csv") for t in hechas], ignore_index=True)
    resumen = pd.concat([pd.read_csv(t[3]["ruta"] + "_resumen.csv") for t in hechas], ignore_index=True)
    tab = ev.tabla_resumen(resumen)
    # Días para volver a la normalidad: autos en el terminal ≤ operación normal de la
    # misma configuración (base o C) + 10 %, 3 días seguidos
    m = series.groupby(["escenario", "dia"]).en_terminal.mean().unstack(0)
    rec = {}
    for k, (_, _, fin) in EVENTOS.items():
        normal = "base_normal" if k.startswith("base") else "C_normal"
        if k.endswith("_normal") or k not in m or normal not in m:
            continue
        ok = m[k] <= m[normal] * 1.10
        dias = [d for d in m.index if d >= fin and len(ok.loc[d:d + 2]) == 3 and ok.loc[d:d + 2].all()]
        rec[k] = (dias[0] - fin) if dias else np.nan
    tab = pd.concat([tab, pd.DataFrame([dict(escenario=k, indicador="dias_recuperacion", media=v,
                                             semi_amplitud=np.nan) for k, v in rec.items()])])
    return series, tab


# =============================================================================
# Gráficos (paleta categórica validada con la skill dataviz, igual que pruebas_carga.py)
# =============================================================================
AZUL, NARANJO, VERDE = "#257de0", "#f47230", "#00b894"
GRIS = "#9a9a9a"
TEXTO, TEXTO2, GRILLA = pc.TEXTO, pc.TEXTO2, pc.GRILLA


def _guardar(fig, nombre):
    os.makedirs(GRAF, exist_ok=True)
    ruta = os.path.join(GRAF, nombre)
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  ", os.path.relpath(ruta, RAIZ))


def graficar_escenarios(res):
    orden = [e for e in ["base", "M1", "M2", "M3", "M4", "C", "C2"]
             if e in set(res["escenario"])]
    paneles = [("Despacho madrina", "Wq", "Espera por camión: Wq del despacho (h)", 1),
               ("Taller", "Wq", "Espera en el taller: Wq (h)", 1),
               ("Sistema completo", "W", "Tiempo en el terminal: W del sistema (días)", 1 / 24),
               ("Control SAG", "bloqueados", "Autos bloqueados en el SAG por patio lleno (al año)", 1)]
    fig, axs = plt.subplots(2, 2, figsize=(13, 10))
    for ax, (est, ind, titulo, esc) in zip(axs.flat, paneles):
        d = res[(res["estacion"] == est) & (res["indicador"] == ind)].set_index("escenario").reindex(orden)
        y = np.arange(len(orden))[::-1]
        m, h = d["media"].values * esc, d["semi_amplitud"].fillna(0).values * esc
        colores = [GRIS if e == "base" else AZUL for e in orden]
        ax.barh(y, m, height=0.62, color=colores, edgecolor="white", linewidth=2)
        ax.errorbar(m, y, xerr=h, fmt="none", ecolor=TEXTO, elinewidth=1.2, capsize=3)
        for yi, mi, hi in zip(y, m, h):
            ax.text(mi + hi + max(m + h) * 0.015, yi, f"{mi:,.0f}".replace(",", ".") if mi >= 100 else f"{mi:.1f}".replace(".", ","),
                    va="center", fontsize=9, color=TEXTO)
        ax.set_yticks(y, [f"{e} · {DESCRIPCION[e]}" if e != "base" else "Base" for e in orden], fontsize=9)
        ax.set_xlim(0, max(m + h) * 1.15)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
            lambda v, _: f"{v:,.0f}".replace(",", ".")))
        ax.grid(axis="y", visible=False)
        ax.set_title(titulo, fontsize=11)
    fig.suptitle("Mejoras vs. base (réplicas de 1 año con los mismos buques en cada escenario; barras = IC 95 %)",
                 x=0.01, ha="left", fontsize=13, fontweight="bold", color=TEXTO)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    _guardar(fig, "11_mejoras_comparacion.png")


def graficar_carga(res_c):
    base = pd.read_csv(os.path.join(RES, "carga.csv"))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))
    for df, color, nombre in [(base, AZUL, "Base"), (res_c, NARANJO, "Propuesta C")]:
        x, y, h = pc._serie(df, "despacho", "Wq")
        a1.plot(x, y, color=color, linewidth=2, marker="o", markersize=6)
        a1.text(x[-1] + 15, y[-1], nombre, color=TEXTO, fontsize=10, va="center")
        x, y, h = pc._serie(df, SISTEMA, "throughput")
        a2.plot(x, y, color=color, linewidth=2, marker="o", markersize=6)
        a2.text(x[-1] + 15, y[-1], nombre, color=TEXTO, fontsize=10, va="center")
    a1.axhline(72, color=TEXTO2, linestyle="--", linewidth=1)
    a1.text(a1.get_xlim()[1], 72, "nivel de servicio: 72 h ", color=TEXTO2, fontsize=9,
            va="top", ha="right")
    a1.set_title("Espera por camión vs. λ")
    a1.set_xlabel("λ (vehículos por día)")
    a1.set_ylabel("Wq del despacho (h)")
    x = np.array(sorted(set(base["lambda_veh_dia"]) | set(res_c["lambda_veh_dia"])))
    a2.plot(x, x, color=TEXTO2, linestyle=":", linewidth=1)
    a2.text(x[-1], x[-1], " lo que llega (λ)", color=TEXTO2, fontsize=9, va="bottom", ha="right")
    a2.set_title("Throughput: vehículos despachados por día")
    a2.set_xlabel("λ (vehículos por día)")
    a2.set_ylabel("Vehículos por día")
    for a in (a1, a2):
        a.set_xlim(None, a.get_xlim()[1] + 110)
        a.axvline(pc.LAMBDA_BASE_DIA, color=TEXTO2, linestyle=":", linewidth=1)
    fig.suptitle("Pruebas de carga: base (5 réplicas) vs. propuesta C (3 réplicas), 120 días por nivel",
                 x=0.01, ha="left", fontsize=13, fontweight="bold", color=TEXTO)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    _guardar(fig, "12_carga_mejora.png")


def graficar_eventos(series):
    paneles = [("Temporada alta (30 días, λ × 1,5)", "base_temporada", "C_temporada", "C_temporada_M2", 30),
               ("Paro de camioneros (4 días)", "base_paro", "C_paro", "C_paro_M2", 4)]
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.8), sharey=True)
    for ax, (titulo, eb, ec, ec2, dur) in zip(axs, paneles):
        fin = []
        for clave, color, nombre in [(eb, AZUL, "Base"), (ec, NARANJO, "C"), (ec2, VERDE, "C + M2")]:
            d = series[(series.escenario == clave) & (series.dia >= ev.WARMUP_DIAS)].groupby("dia").en_terminal.mean()
            ax.plot(d.index, d.values, color=color, linewidth=2)
            fin.append([d.index[-1] + 1, d.values[-1], nombre])
        # Las curvas terminan casi juntas (mismos buques): se separan las etiquetas
        # según la escala del eje
        ax.set_ylim(0, None)
        fin.sort(key=lambda f: f[1])
        sep = ax.get_ylim()[1] * 0.06
        for i in range(1, len(fin)):
            fin[i][1] = max(fin[i][1], fin[i - 1][1] + sep)
        for x, y, nombre in fin:
            ax.text(x, y, nombre, color=TEXTO, fontsize=10, va="center")
        ax.axvspan(EV0, EV0 + dur, color=TEXTO2, alpha=0.08, linewidth=0)
        ax.set_title(titulo)
        ax.set_xlabel("Día de simulación (evento desde el día 45)")
        ax.set_xlim(ev.WARMUP_DIAS, ev.T_DIAS + 14)
        ax.set_ylim(0, None)
    axs[0].set_ylabel("Autos dentro del terminal (media diaria)")
    fig.suptitle(f"Eventos especiales con los mismos buques: base vs. C, sin y con M2 flexible "
                 f"(media de {series.replica.nunique()} réplicas)",
                 x=0.01, ha="left", fontsize=13, fontweight="bold", color=TEXTO)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    _guardar(fig, "13_eventos_mejora.png")


# =============================================================================
# Programa principal
# =============================================================================
def main():
    ap = argparse.ArgumentParser(description="Simulación de los escenarios de mejora")
    ap.add_argument("--partes", nargs="*", default=["escenarios", "carga", "eventos"],
                    choices=["escenarios", "carga", "eventos"])
    ap.add_argument("--procesos", type=int, default=max(1, min(8, (os.cpu_count() or 2) - 1)),
                    help="procesos en paralelo (por defecto: núcleos - 1, máx. 8)")
    ap.add_argument("--replicas", type=int, default=REPLICAS, help="réplicas por escenario (1 año)")
    ap.add_argument("--escenarios", nargs="*", choices=list(ESCENARIOS),
                    help="simular solo estas mejoras (más la base), p. ej. para agregar "
                         "réplicas donde la validación lo pide")
    ap.add_argument("--solo-resumen", action="store_true", help="no simula; rehace CSV y gráficos")
    ap.add_argument("--prueba", action="store_true", help="corrida corta para verificar el código")
    a = ap.parse_args()

    dias, warmup, replicas = (DIAS, WARMUP, a.replicas)
    c_dias, c_warm, c_reps, factores = CARGA_DIAS, CARGA_WARMUP, CARGA_REPLICAS, FACTORES
    e_reps = EVENTOS_REPLICAS
    sufijo = ""
    if a.prueba:
        dias, warmup, replicas = 20, 5, 2
        c_dias, c_warm, c_reps, factores = 20, 5, 2, [1.0, 1.5]
        e_reps, sufijo = 1, "_prueba"

    claves = (a.escenarios or list(ESCENARIOS)) if "escenarios" in a.partes else []
    t_esc = tareas_escenarios(claves, dias, warmup, replicas, incluir_base=bool(claves))
    # Para resumir se leen todas las réplicas guardadas de todos los escenarios
    t_leer = (tareas_escenarios(list(ESCENARIOS), dias, warmup, 50, incluir_base=True)
              if claves else [])
    t_car = tareas_carga(c_dias, c_warm, c_reps, factores) if "carga" in a.partes else []
    t_eve = tareas_eventos(e_reps) if "eventos" in a.partes else []

    if not a.solo_resumen:
        # Un solo grupo de procesos, de la corrida más lenta a la más rápida
        # (años completos sin mejorar el despacho primero; luego carga y eventos de 120 días)
        def costo(t):
            if t[0] == "escenario":
                return t[3]["dias"] * LENTITUD.get(t[1], 1)
            if t[0] == "carga":
                return t[3]["dias"] * t[3]["factor"] ** 2
            return ev.T_DIAS
        t0 = time.time()
        ejecutar(sorted(t_esc + t_car + t_eve, key=costo, reverse=True), a.procesos)
        print(f"\nTiempo total de simulación: {(time.time() - t0) / 60:.1f} min")

    if t_leer and any(_hecha(t) for t in t_leer):
        reps, res = leer_escenarios(t_leer)
        reps.to_csv(os.path.join(RES, f"mejoras_replicas{sufijo}.csv"), index=False, encoding="utf-8")
        res.to_csv(os.path.join(RES, f"mejoras{sufijo}.csv"), index=False, encoding="utf-8")
        print("\nEscenarios (media ± semi-amplitud del IC 95 %):\n")
        with pd.option_context("display.width", 250, "display.max_columns", 20):
            print(tabla_clave(res).to_string())
        val = validar(reps)
        val.to_csv(os.path.join(RES, f"mejoras_validez{sufijo}.csv"), index=False, encoding="utf-8")
        print(f"\nValidez (cambio relativo pareado vs. base: significativo, p < 0,05, o IC ≤ ±{PRECISION:.0%}):\n")
        with pd.option_context("display.width", 250):
            print(val.round({"media": 2, "media_base": 2, "cambio_pct": 1, "ic95_cambio_inf": 1,
                             "ic95_cambio_sup": 1, "h_rel": 3, "p_pareado": 4}).to_string(index=False))
        faltan = val[~val["valido"]]
        if len(faltan):
            print(f"\nATENCIÓN: {len(faltan)} indicador(es) sin validar -> correr con "
                  f"--replicas {int(faltan['n_para_10pct'].max())}")
        else:
            print("\nTodos los indicadores clave son válidos con estas réplicas.")
        if not a.prueba:
            graficar_escenarios(res)

    if t_car and any(_hecha(t) for t in t_car):
        reps_c, res_c = leer_carga(t_car)
        reps_c.to_csv(os.path.join(RES, f"carga_mejora_replicas{sufijo}.csv"), index=False, encoding="utf-8")
        res_c.to_csv(os.path.join(RES, f"carga_mejora{sufijo}.csv"), index=False, encoding="utf-8")
        cfg = nueva_config(**ESCENARIOS[MEJOR][1])
        cap, lam_srv, thr_max = limites_carga(res_c, cfg)
        print(f"\nPruebas de carga de {MEJOR} ({DESCRIPCION[MEJOR]}):")
        t = res_c[res_c["indicador"].isin(["rho", "Wq"]) & res_c["clave"].isin(["despacho", "taller", "sag"])]
        piv = t.pivot_table(index="factor", columns=["clave", "indicador"], values="media").round(2)
        sis = res_c[(res_c["clave"] == SISTEMA) & res_c["indicador"].isin(["W", "throughput"])] \
            .pivot_table(index="factor", columns="indicador", values="media")
        sis["W"] = sis["W"] / 24
        out = pd.concat([piv, sis.round(1).rename(columns={"W": "W (días)"})], axis=1)
        out.insert(0, "λ nominal", (out.index * pc.LAMBDA_BASE_DIA).round(0))
        with pd.option_context("display.width", 250, "display.max_columns", 30):
            print(out.to_string())
        print(f"  Capacidad teórica del despacho: {cap:.0f} veh/día · salida máxima simulada: "
              f"{thr_max:.0f} veh/día · λ máx. con Wq despacho ≤ 72 h: "
              f"{'no se cruza en el rango' if np.isinf(lam_srv) else f'{lam_srv:.0f} veh/día'}")
        if not a.prueba:
            graficar_carga(res_c)

    if t_eve and any(_hecha(t) for t in t_eve):
        series, tab = leer_eventos(t_eve)
        series.to_csv(os.path.join(RES, f"eventos_mejora_series{sufijo}.csv"), index=False)
        tab.to_csv(os.path.join(RES, f"eventos_mejora_resumen{sufijo}.csv"), index=False)
        print("\nEventos con la propuesta C (media de réplicas):\n")
        piv = tab.pivot_table(index="indicador", columns="escenario", values="media")
        print(piv[[k for k in EVENTOS if k in piv.columns]].round(1).to_string())
        if not a.prueba:
            graficar_eventos(series)


if __name__ == "__main__":
    main()
