#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
"""
bench_kuc.py -- mesure la VITESSE REELLE de l'emulateur kuc.py

Ce que ca mesure : une addition de vecteurs (le kernel de la demo 1) avec de plus en
plus de threads, detecteur de courses ALLUME puis ETEINT. Aucune dependance.

Lancer :   python bench_kuc.py                 (1 000, 10 000, 100 000 threads)
           python bench_kuc.py 5000 50000      (tes propres tailles)
           python bench_kuc.py --max=30        (s'arrete apres un essai > 30 s)
Le fichier doit etre dans le MEME dossier que kuc.py.

Important : ce banc mesure l'EMULATEUR (Python qui interprete), pas un GPU.
Un vrai GPU lance des millions de threads en quelques millisecondes.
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

try:
    import resource
except ImportError:  # pas disponible partout
    resource = None

PAR_BLOC = 256


def programme(n):
    blocs = (n + PAR_BLOC - 1) // PAR_BLOC
    return f"""
KERNEL addvec(a, b, c, n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] + b[i]
    END
END
a = RANGE({n})
b = RANGE({n})
c = ZEROS({n})
LAUNCH addvec <<<{blocs}, {PAR_BLOC}>>> (a, b, c, {n})
"""


def chrono(n, courses):
    src = programme(n)
    t0 = time.perf_counter()
    mc.executer(src, lambda *_: None, courses=courses)
    return time.perf_counter() - t0


def memoire_pic_mo():
    if resource is None:
        return None
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0  # Ko -> Mo (Linux/Android)


def main(argv):
    tailles = [int(a) for a in argv if a.isdigit()] or [1000, 10000, 100000]
    max_sec = 60.0
    for a in argv:
        if a.startswith('--max='):
            max_sec = float(a[6:])

    print(f"kuc v{mc.VERSION} -- banc de vitesse ({PAR_BLOC} threads par bloc)\n")
    print(f"{'threads':>9} | {'detecteur ON':>13} | {'detecteur OFF':>13} | {'us/thread ON':>12} | {'surcout':>7}")
    print("-" * 66)
    dernier = None
    for n in tailles:
        t_on = chrono(n, True)
        t_off = chrono(n, False)
        us = t_on / n * 1e6
        print(f"{n:>9} | {t_on:>11.2f} s | {t_off:>11.2f} s | {us:>12.1f} | x{t_on / t_off:>5.2f}")
        dernier = (n, t_on, t_off)
        if t_on > max_sec:
            print(f"(arret : un essai a depasse {max_sec:.0f} s)")
            break

    mem = memoire_pic_mo()
    if mem is not None:
        print(f"\nMemoire de pointe du processus : {mem:.0f} Mo")
    if dernier:
        n, t_on, t_off = dernier
        print("\nEstimation lineaire (pas une mesure) a partir du dernier essai :")
        for cible in (100_000, 1_000_000, 10_000_000):
            print(f"  {cible:>10} threads : ~{t_on / n * cible:>9.1f} s avec detecteur, "
                  f"~{t_off / n * cible:>9.1f} s sans")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
