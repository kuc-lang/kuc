#!/usr/bin/env python3
"""bench_gpu.py (kuc v2.19) : combien le GPU gagne-t-il sur le C, et sur l'emulateur ?
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC

    python bench_gpu.py                 (tailles 1 000 000 et 4 000 000)
    python bench_gpu.py 2000000         (une taille a toi)
    python bench_gpu.py court           (petites tailles, pour verifier que tout marche)

Mets kuc.py (v2.19) dans le meme dossier. Il faut gcc pour la partie C et un appareil
OpenCL pour la partie GPU (sinon cette partie est sautee, et le dit). Ne modifie rien.

Ce qui est mesure, pour chaque programme :
  * NOYAU SEUL : le temps du kernel lui-meme. C : mesure dans le programme C (il contient ses
    verifications : bornes, division par zero...). GPU : mesure par l'appareil (profilage OpenCL,
    sans aucune verification a l'execution). C'est le chiffre qui compare les calculateurs.
  * PROGRAMME ENTIER (hors compilation) : tout ce qu'on attend en vrai, y compris le passage des
    listes Python vers l'appareil et retour. Les copies Python <-> GPU pesent lourd : un gros
    gain de noyau peut disparaitre si on ne lance qu'UN kernel sur des donnees fraiches.
  * EMULATEUR : trop lent en grand : mesure sur une petite taille puis ESTIMEE (ligne marquee ~).
Les resultats imprimes par chaque mode sont compares : ils doivent etre identiques."""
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

BLOC = 256


def grille(n):
    return (n + BLOC - 1) // BLOC


def prog_saxpy(typ):
    def f(n):
        t = 'FLOAT32' if typ == 'FLOAT32' else 'FLOAT'
        c = (lambda x: f"FLOAT32({x})") if typ == 'FLOAT32' else (lambda x: x)
        return f"""KERNEL remplir({t}[] x, {t}[] y, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        x[i] = {t}(i % 1000) * {c('0.001')}
        y[i] = {t}(i % 777) * {c('0.002')}
    END
END
KERNEL saxpy({t} a, {t}[] x, {t}[] y, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        y[i] = a * x[i] + y[i]
    END
END
x = ZEROS({n})
y = ZEROS({n})
LAUNCH remplir <<<{grille(n)}, {BLOC}>>> (x, y, {n})
LAUNCH saxpy <<<{grille(n)}, {BLOC}>>> ({c('2.5')}, x, y, {n})
PRINT y[0]
PRINT y[{n // 2}]
PRINT y[{n - 1}]
"""
    return f


def prog_chauffer(n):
    return f"""KERNEL remplir(FLOAT32[] x, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        x[i] = FLOAT32(i % 1000) * FLOAT32(0.001)
    END
END
KERNEL chauffer(FLOAT32[] x, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        v = x[i]
        k = 0
        WHILE k < 256
            v = v * FLOAT32(1.0001) + FLOAT32(0.5)
            k = k + 1
        END
        x[i] = v
    END
END
x = ZEROS({n})
LAUNCH remplir <<<{grille(n)}, {BLOC}>>> (x, {n})
LAUNCH chauffer <<<{grille(n)}, {BLOC}>>> (x, {n})
PRINT x[0]
PRINT x[{n // 2}]
PRINT x[{n - 1}]
"""


def prog_somme(n):
    return f"""IMPORT reductions
x = RANGE({n})
p = ZEROS({grille(n)})
LAUNCH somme_blocs_i <<<{grille(n)}, {BLOC}>>> (x, p, {n})
PRINT p[0]
PRINT p[{grille(n) - 1}]
"""


def prog_matmul(n, noyau='matmul_f'):
    return f"""IMPORT matrices
KERNEL remplirm(FLOAT[] a, FLOAT[] b, INT m)
    i = blockIdx * blockDim + threadIdx
    IF i < m
        a[i] = FLOAT(i % 7) * 0.5
        b[i] = FLOAT(i % 5) * 0.25
    END
END
a = ZEROS({n * n})
b = ZEROS({n * n})
c = ZEROS({n * n})
LAUNCH remplirm <<<{grille(n * n)}, {BLOC}>>> (a, b, {n * n})
LAUNCH {noyau} <<<({n // 16}, {n // 16}), (16, 16)>>> (a, b, c, {n}, {n}, {n})
PRINT c[0]
PRINT c[{n * n // 2}]
PRINT c[{n * n - 1}]
"""


# (titre, constructeur, kernel mesure, taille de l'emulateur, exposant du travail, tailles)
BENCHS = [
    ("saxpy FLOAT32 (limite par la memoire)", prog_saxpy('FLOAT32'), 'saxpy', 4000, 1, 'n'),
    ("saxpy FLOAT double (limite par la memoire)", prog_saxpy('FLOAT'), 'saxpy', 4000, 1, 'n'),
    ("calcul intensif FLOAT32 (256 tours par thread)", prog_chauffer, 'chauffer', 1000, 1, 'n'),
    ("somme d'entiers par blocs (bibliotheque reductions)", prog_somme, 'somme_blocs_i', 8000, 1, 'n'),
    ("produit de matrices FLOAT, 512 x 512 (calcul intensif)", prog_matmul, 'matmul_f', 32, 3, 512),
    ("produit de matrices EN TUILES (SHARED), 512 x 512", lambda n: prog_matmul(n, 'matmul_tuiles_f'),
     'matmul_tuiles_f', 32, 3, 512),
]


def lancer(src, hote=None, **opts):
    """Renvoie (affichages, stats, secondes totales, secondes de compilation)."""
    sortie = []
    it = mc.Interprete(lambda v: sortie.append(str(v)), courses=False, **opts)
    if hote is not None:
        it.hote_reel = hote
    t0 = time.perf_counter()
    try:
        it.run(mc.Parser(mc.lexer(src)).programme())
    finally:
        it.nettoyer()
    total = time.perf_counter() - t0
    sorties = [l for l in sortie if not l.lstrip().startswith("[")]
    notices = [l for l in sortie if l.lstrip().startswith("[") and ("pas lance" in l or "emulateur utilise" in l)]
    comp = sum(s.get('compile', 0.0) for s in it.stats)
    return sorties, it.stats, total, comp, notices


def noyau(stats, nom):
    for s in reversed(stats):
        if s['kernel'] == nom:
            return s['calcul']
    return None


def fmt(t):
    if t is None:
        return "?"
    return f"{t * 1000:.2f} ms" if t < 1 else f"{t:.2f} s"


def main(argv):
    court = 'court' in argv
    tailles = [int(a) for a in argv if a.isdigit()] or ([20000] if court else [1000000, 4000000])
    print(f"bench_gpu de kuc v{mc.VERSION}  |  {os.cpu_count()} coeur(s) CPU")
    hote = None
    try:
        hote = mc.HoteOpenCL()
        hote.ouvrir()
        print(f"Appareil OpenCL : {hote.nom_appareil()}  ({hote.infos['unites']} unites de calcul)")
    except mc.ErreurOpenCL as e:
        print(f"Pas d'appareil OpenCL ({e}) : la partie GPU est sautee.")
        hote = None
    interp = mc.Interprete(print)
    if not interp._compilateur():
        print("Pas de compilateur C (gcc) : la partie C est sautee.")
    avec_c = bool(interp._compilateur())
    interp.nettoyer()
    resultats = []
    for titre, constr, kern, petit, expo, tailles_b in BENCHS:
        liste = tailles if tailles_b == 'n' else ([64] if court else [tailles_b])
        for n in liste:
            src = constr(n)
            print(f"\n=== {titre}   n = {n:,}".replace(",", " "))
            lignes = {}
            refs = None
            # emulateur : petite taille, estimation
            np_ = petit if tailles_b == 'n' else 32
            if court and tailles_b == 'n':
                np_ = min(np_, 2000)
            t0 = time.perf_counter()
            lancer(constr(np_))
            t_emu = time.perf_counter() - t0
            facteur = (n / np_) ** expo if tailles_b == 'n' else (n / np_) ** 3
            est = t_emu * facteur
            lignes['emulateur'] = (None, est, True)
            if avec_c:
                for nom, opt in (("C 1 coeur", dict(mode_c=True)), ("C OpenMP", dict(mode_c=True, omp=True))):
                    sor, st, tot, comp, notes = lancer(src, **opt)
                    if notes:
                        lignes[nom] = (None, None, False)
                        print(f"  ({nom} : repli emulateur, {notes[0].strip()[:90]})")
                        continue
                    lignes[nom] = (noyau(st, kern), tot - comp, False)
                    refs = refs or sor
                    if sor != refs:
                        print(f"  !!! {nom} : resultats DIFFERENTS de {refs} -> {sor}")
            if hote is not None:
                lancer(src, hote=hote, reel_seul=True)           # echauffement : compilation du pilote
                sor, st, tot, comp, notes = lancer(src, hote=hote, reel_seul=True)
                if notes:
                    print(f"  (GPU : {notes[0].strip()[:120]})")
                else:
                    lignes['GPU'] = (noyau(st, kern), tot - comp, False)
                    if refs is not None and sor != refs:
                        print(f"  !!! GPU : resultats DIFFERENTS de {refs} -> {sor}")
                    elif refs is not None:
                        print(f"  resultats identiques entre C et GPU : {sor}")
            for nom in ("emulateur", "C 1 coeur", "C OpenMP", "GPU"):
                if nom not in lignes:
                    continue
                k, tot, estim = lignes[nom]
                if estim:
                    print(f"  {nom:<10} programme entier ~ {fmt(tot)}  (estimation depuis n = {np_})")
                else:
                    print(f"  {nom:<10} noyau seul {fmt(k):>10}   programme entier {fmt(tot):>10}")
            if 'GPU' in lignes and 'C OpenMP' in lignes and lignes['GPU'][0] and lignes['C OpenMP'][0]:
                g, co = lignes['GPU'], lignes['C OpenMP']
                print(f"  --> noyau : le GPU est x{co[0] / g[0]:.1f} plus rapide que le C OpenMP"
                      + (f" (x{lignes['C 1 coeur'][0] / g[0]:.1f} que le C 1 coeur)" if 'C 1 coeur' in lignes and lignes['C 1 coeur'][0] else ""))
                print(f"  --> programme entier : GPU / C OpenMP = x{co[1] / g[1]:.2f}"
                      f"  ({'le GPU gagne' if g[1] < co[1] else 'les copies Python <-> GPU annulent le gain'})")
            if tailles_b != 'n':          # produits de matrices : debit en Gflops (2 n^3 operations)
                ops = 2.0 * n ** 3
                for nom in ("C 1 coeur", "C OpenMP", "GPU"):
                    if nom in lignes and lignes[nom][0]:
                        print(f"  {nom:<10} {ops / lignes[nom][0] / 1e9:8.1f} Gflops (noyau seul)")
            resultats.append((titre, n, lignes))
    gpu = {t: l['GPU'][0] for t, n, l in resultats if 'GPU' in l and l['GPU'][0] and 'produit de matrices' in t}
    if len(gpu) == 2:
        (_, naif), (_, tuile) = list(gpu.items())
        print(f"\nProduit de matrices sur GPU : en tuiles / naif = x{naif / tuile:.2f} "
              f"({'les tuiles gagnent' if tuile < naif else 'les tuiles ne gagnent pas ici'})")
    print("\nA retenir : le 'noyau seul' compare les calculateurs ; le 'programme entier' compare ce que "
          "tu vis. Les copies Python <-> GPU et la compilation ne sont pas gratuites : un GPU rentabilise "
          "ses copies quand on enchaine plusieurs kernels sur les memes donnees (garder les tampons sur l'appareil changerait le modele des tableaux : KuC ne le fait pas).")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
