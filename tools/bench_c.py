#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
"""
bench_c.py -- combien le C genere va-t-il plus vite que l'emulateur ?   (aucune dependance)

Lancer :   python bench_c.py
Il mesure deux kernels typés :
  A. addition de vecteurs  (peu de calcul par thread : on mesure surtout la memoire)
  B. une boucle de 100 tours par thread  (beaucoup de calcul : la ou le C brille)
L'emulateur est mesure sur peu de threads (sinon il faudrait attendre des minutes), le C sur
beaucoup. On compare le temps PAR THREAD. Le "calcul C" ne compte que le temps dans le
programme C ; le "total C" compte aussi le passage des listes Python vers le C et retour.
"""
import os
import sys
import time

# marche a plat (tout dans le meme dossier) comme dans le depot (tools/, tests/ a cote de kuc.py)
_ICI = os.path.dirname(os.path.abspath(__file__))
_RACINE = _ICI if os.path.exists(os.path.join(_ICI, 'kuc.py')) else os.path.dirname(_ICI)
for _d in (os.path.join(_RACINE, 'tools'), _RACINE, _ICI):
    if os.path.isdir(_d) and _d not in sys.path:
        sys.path.insert(0, _d)
import kuc as mc

VECADD = """
KERNEL k(INT[] a, INT[] b, INT[] c, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] + b[i]
    END
END
a = RANGE({n})
b = RANGE({n})
c = ZEROS({n})
LAUNCH k <<<{g}, 250>>> (a, b, c, {n})
PRINT c[{n} - 1]
"""

BOUCLE = """
KERNEL k(INT[] a, INT[] c, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        acc = a[i]
        j = 0
        WHILE j < 100
            acc = (acc * 31 + j) % 1000003
            j = j + 1
        END
        c[i] = acc
    END
END
a = RANGE({n})
c = ZEROS({n})
LAUNCH k <<<{g}, 250>>> (a, c, {n})
PRINT c[{n} - 1]
"""


def mesurer(modele, n, **options):
    src = modele.format(n=n, g=n // 250)
    sortie = []
    t0 = time.perf_counter()
    interp = mc.executer(src, sortie.append, courses=False, **options)
    total = time.perf_counter() - t0
    return total, sortie[-1], interp.stats, [l for l in sortie if isinstance(l, str) and '[C]' in l]


def ligne(nom, n_emu, n_c, modele):
    t_emu, res_emu, _, _ = mesurer(modele, n_emu)
    t_c, res_c, stats, notices = mesurer(modele, n_c, mode_c=True)
    if notices or not stats:
        print(f"{nom} : le C n'a pas ete utilise ({notices})")
        return
    st = stats[0]
    us_emu = t_emu / n_emu * 1e6
    us_tot = t_c / n_c * 1e6
    us_calc = max(st['calcul'], 1e-9) / n_c * 1e6
    print(f"{nom}")
    print(f"   emulateur : {n_emu:>9,} threads en {t_emu:8.3f} s  = {us_emu:10.3f} us/thread")
    print(f"   C (total) : {n_c:>9,} threads en {t_c:8.3f} s  = {us_tot:10.4f} us/thread"
          f"   (compilation {st['compile']:.2f} s comprise)")
    print(f"   C (calcul): {n_c:>9,} threads en {st['calcul']:8.4f} s  = {us_calc:10.5f} us/thread")
    print(f"   => le calcul C est {us_emu / us_calc:,.0f} fois plus rapide par thread ; "
          f"le total (avec copies) {us_emu / us_tot:,.0f} fois")
    # meme resultat ?
    print(f"   dernier resultat : emulateur {res_emu} / C pour {n_c:,} threads {res_c}")


def main():
    print(f"bench_c.py -- kuc v{mc.VERSION}, coeurs : {os.cpu_count()}")
    cc = mc.Interprete()._compilateur()
    print(f"compilateur : {cc or 'AUCUN (rien a mesurer)'}\n")
    if not cc:
        return 1
    ligne("A. addition de vecteurs", 20_000, 1_000_000, VECADD)
    print()
    ligne("B. boucle de 100 tours par thread", 2_000, 1_000_000, BOUCLE)
    print()
    t_seq, _, st1, _ = mesurer(BOUCLE, 1_000_000, mode_c=True)
    t_omp, _, st2, _ = mesurer(BOUCLE, 1_000_000, mode_c=True, omp=True)
    print(f"B avec OpenMP ({os.cpu_count()} coeurs) : calcul {st1[0]['calcul']:.4f} s -> "
          f"{st2[0]['calcul']:.4f} s  (mode : {st2[0]['mode']})")
    return 0


if __name__ == '__main__':
    sys.exit(main())
