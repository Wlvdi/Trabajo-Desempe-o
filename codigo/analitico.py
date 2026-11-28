"""
Cálculo analítico de REFERENCIA con las fórmulas del ramo (M/M/s y M/M/inf).

IMPORTANTE: es solo una aproximación. El sistema real NO cumple los supuestos
de M/M/s (llegadas en lote, servicio no exponencial, bloqueo por patio,
retroalimentación, horario del despacho). Cada estación se trata de forma
aislada, con llegadas Poisson de tasa igual a la tasa media de visitas.
Los resultados reales se obtienen por simulación (codigo/simular.py).
Los parámetros se leen del CONFIG de codigo/modelo.py.

Uso:  python codigo/analitico.py
"""
import csv
import math
import os

from modelo import CONFIG, NODOS, NOMBRES, CLASES, lambda_clase, servicio_medio_h

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def mms(lam, mu, s):
    """
    Modelo M/M/s (fórmulas de la cátedra). Devuelve rho, P0, Lq, L, Wq, W.
    Pc (Erlang C) se calcula por recursión de Erlang B para evitar
    desbordes numéricos con s grande.
    """
    a = lam / mu                    # carga ofrecida (erlangs)
    rho = a / s
    if rho >= 1:
        return dict(rho=rho, P0=0, Pc=1, Lq=math.inf, L=math.inf, Wq=math.inf, W=math.inf)
    b = 1.0                         # Erlang B recursivo
    for k in range(1, s + 1):
        b = a * b / (k + a * b)
    pc = b / (1 - rho * (1 - b))    # probabilidad de esperar (Erlang C)
    lq = pc * rho / (1 - rho)
    wq = lq / lam
    w = wq + 1 / mu
    L = lam * w                     # Little
    # P0 por la fórmula clásica (solo informativo; con s grande es ~0)
    try:
        suma = sum(a ** n / math.factorial(n) for n in range(s))
        p0 = 1 / (suma + a ** s / (math.factorial(s) * (1 - rho)))
    except OverflowError:
        p0 = 0.0
    return dict(rho=rho, P0=p0, Pc=pc, Lq=lq, L=L, Wq=wq, W=w)


def mminf(lam, mu):
    """M/M/inf: no hay cola. L = lam/mu, W = 1/mu."""
    return dict(rho=None, P0=math.exp(-lam / mu), Pc=0, Lq=0, L=lam / mu, Wq=0, W=1 / mu)


def tasas_visita(cfg):
    """Tasa de visitas (veh/h) por clase a cada nodo, resolviendo el ruteo."""
    v = {}
    for c in CLASES:
        lam = lambda_clase(cfg, c)
        sag = lam / (1 - cfg["p_lavado"][c])     # SAG incluye re-inspecciones
        v[c] = [lam, lam, lam * cfg["p_dano"][c], sag, sag * cfg["p_lavado"][c], lam, lam]
    return v


def calcular(cfg=CONFIG):
    v = tasas_visita(cfg)
    filas = []
    for i, clave in enumerate(NODOS):
        nombre = NOMBRES[clave]
        lam = sum(v[c][i] for c in CLASES)
        # tiempo medio de servicio ponderado por visitas de cada clase
        t = sum(v[c][i] * servicio_medio_h(cfg["servicio"][c][clave]) for c in CLASES) / lam
        mu = 1 / t
        s = cfg["servidores"][clave]
        nota = ""
        if clave == "despacho":
            # Abre 12 de 24 h: toda la demanda diaria se atiende en ese horario
            h_abierto = cfg["horario_despacho"][1] - cfg["horario_despacho"][0]
            lam = lam * 24 / h_abierto
            nota = f"lambda x24/{h_abierto} (solo horario abierto)"
        if clave == "patio":
            r = mminf(lam, mu)
            r["rho"] = lam / mu / s
            modelo = "M/M/inf"
            nota = f"estadía sin espera; ocupación L vs K={s}"
        else:
            r = mms(lam, mu, s)
            modelo = f"M/M/{s}"
        filas.append(dict(nodo=i + 1, estacion=nombre, modelo=modelo, s=s,
                          lam=lam, mu=mu, **r, nota=nota))
    return filas


def fmt(x, d=3):
    if x is None:
        return "-"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:.{d}f}"


def main():
    filas = calcular()
    print("Aproximación analítica (REFERENCIA, no cumple supuestos M/M/s)\n")
    enc = f"{'Nodo':<4} {'Estación':<18} {'Modelo':<9} {'λ (/h)':>8} {'μ (/h)':>8} {'ρ':>6} " \
          f"{'Lq':>8} {'L':>9} {'Wq (h)':>8} {'W (h)':>8}"
    print(enc)
    print("-" * len(enc))
    for f in filas:
        print(f"{f['nodo']:<4} {f['estacion']:<18} {f['modelo']:<9} {f['lam']:8.2f} {f['mu']:8.3f} "
              f"{f['rho']:6.3f} {fmt(f['Lq']):>8} {fmt(f['L'], 2):>9} {fmt(f['Wq'], 4):>8} {fmt(f['W'], 3):>8}")
    estables = all(f["rho"] < 1 for f in filas)
    print("\nρ < 1 en todas las estaciones:", "SÍ" if estables else "NO")

    os.makedirs(os.path.join(RAIZ, "resultados"), exist_ok=True)
    ruta = os.path.join(RAIZ, "resultados", "analitico.csv")
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print("Guardado en", os.path.relpath(ruta, RAIZ))


if __name__ == "__main__":
    main()
