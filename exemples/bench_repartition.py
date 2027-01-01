# bench_repartition.py : FIXE contre DYNAMIQUE contre GUIDEE sur des noyaux dont tous les blocs coutent PAREIL
# (et un cas ou les blocs sont minuscules). Sert a decider si 'dynamic' peut devenir le defaut. Lance : python bench_repartition.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kuc

CAS = [
    # nom, travail par thread, threads par bloc, nombre de blocs
    ("blocs lourds et egaux  ", 400, 256, 256),
    ("blocs moyens et egaux  ", 40, 128, 2048),
    ("blocs minuscules       ", 1, 32, 16384),
    ("blocs INEGAUX (fractale)", -1, 256, 256),
]
PLANS = ("static", "dynamic", "guided", "auto")


def noyau(travail, b, g):
    if travail < 0:    # coût inégal : les blocs du milieu sont 10 fois plus lourds
        return f"""
KERNEL charge(FLOAT[] sortie, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = 40
        IF blockIdx > {g // 3} AND blockIdx < {2 * g // 3}
            t = 400
        END
        x = 0.5
        FOR k = 0 UNTIL t
            x = x * 0.999 + 0.001 * (i % 7)
        END
        sortie[i] = x
    END
END
LAUNCH charge <<<{g}, {b}>>> (sortie, n)
"""
    return f"""
KERNEL charge(FLOAT[] sortie, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        x = 0.5
        FOR k = 0 UNTIL {travail}
            x = x * 0.999 + 0.001 * (i % 7)
        END
        sortie[i] = x
    END
END
LAUNCH charge <<<{g}, {b}>>> (sortie, n)
"""


def mesurer(plan, travail, b, g):
    ancien = os.environ.get("KUC_PLANNING")
    os.environ["KUC_PLANNING"] = plan
    try:
        n = b * g
        s = kuc.Session(noyau(travail, b, g), mode_c=True, omp=True)
        try:
            s.definir("sortie", [0.0] * n)
            s.garder("sortie")
            s.appeler(n=n)
            ts = []
            for _ in range(7):
                s.appeler(n=n)
                ts.append(s.temps_c)
            ts.sort()
            return ts[len(ts) // 2], list(s.copier("sortie"))
        finally:
            s.fermer()
    finally:
        if ancien is None:
            os.environ.pop("KUC_PLANNING", None)
        else:
            os.environ["KUC_PLANNING"] = ancien


print(f"kuc {kuc.VERSION}, {os.cpu_count()} coeurs. Temps median de 7 essais, en ms (plus petit = mieux)")
print(f"{'cas':26s}" + "".join(f"{p:>10s}" for p in PLANS) + "   dyn/static  auto/static")
for nom, tr, b, g in CAS:
    res = {p: mesurer(p, tr, b, g) for p in PLANS}
    memes = res["static"][1] == res["dynamic"][1] == res["guided"][1] == res["auto"][1]
    r = res["dynamic"][0] / res["static"][0]
    ra = res["auto"][0] / res["static"][0]
    print(f"{nom:26s}" + "".join(f"{res[p][0] * 1000:10.2f}" for p in PLANS) + f"   x{r:.2f}      x{ra:.2f}" + ("" if memes else "  RESULTATS DIFFERENTS !"))
print("x1.00 = pareil ; moins de 1 = le dynamique est plus rapide ; plus de 1 = il est plus lent.")
