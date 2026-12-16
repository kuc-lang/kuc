#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
"""
bench_industriel.py -- mesure le MEME programme (controle qualite de 6 images, comme
exemples/industrial_vision.kuc) a plusieurs tailles, dans plusieurs modes.

    python tools/bench_industriel.py                 (256, 512, 1024, 2048)
    python tools/bench_industriel.py 256 512         (tes propres tailles)
    python tools/bench_industriel.py --sans-opencl   (seulement le C)

Modes : C ; C avec OpenMP ; GPU seul (--opencl-seul : pas d'emulateur, seulement si un appareil
OpenCL est present ; sinon le mode est saute et le dit). Le resultat attendu est le meme partout (138).

Deux temps sont donnes :
  * total    : le programme entier (listes Python, copies, conversions comprises) ;
  * noyaux   : la somme des temps de noyau mesures par l'appareil (colonne remplie en mode GPU seul).
Sur un GPU, le total est en general dominé par l'hote Python, pas par les noyaux : c'est la limite actuelle.
Une seule machine, un seul programme : ne generalise pas. Ecrit aussi bench_industriel.txt.
"""
import os, re, subprocess, sys, tempfile, time, platform

_ICI = os.path.dirname(os.path.abspath(__file__))
_RACINE = _ICI if os.path.exists(os.path.join(_ICI, "kuc.py")) else os.path.dirname(_ICI)
KUC = os.path.join(_RACINE, "kuc.py")

KERNELS = '# Industrial Vision : controle qualite sur des images (v2.32)\n# Une chaine de fabrication produit des pieces. Pour chacune on compare la photo a un modele de reference,\n# on repere les defauts, on classe la piece (OK / suspecte / DEFAUT) et on ecrit un rapport.\n# Les photos sont fabriquees ici (une piece avec un trou, du bruit, des defauts tires au hasard) :\n# pour tes vraies photos, remplace la fabrication par LIRE_IMAGE("ma_photo.png").\nIMPORT aleatoire\n\n# modele de reference : fond sombre, piece claire texturee, trou rond au centre\nKERNEL modele(UINT8[] ref, INT larg)\n    x = blockIdx.x * blockDim.x + threadIdx.x\n    y = blockIdx.y * blockDim.y + threadIdx.y\n    v = 40\n    IF x >= 8 AND x < larg - 8 AND y >= 8 AND y < larg - 8\n        v = 150 + (x * 3 + y * 5) % 16\n        dx = x - larg / 2\n        dy = y - larg / 2\n        IF dx * dx + dy * dy < 36\n            v = 40\n        END\n    END\n    ref[y * larg + x] = v\nEND\n\n# photos : le modele + un peu de bruit (rand) + un defaut carre (position et taille donnees)\nKERNEL photos(UINT8[] ref, UINT8[] pieces, INT[] defx, INT[] defy, INT[] taille, INT larg)\n    x = blockIdx.x * blockDim.x + threadIdx.x\n    y = blockIdx.y * blockDim.y + threadIdx.y\n    n = blockIdx.z\n    s = rand_graine((n * larg + y) * larg + x, 2026)\n    v = ref[y * larg + x] + rand_entier(s, 7) - 3\n    IF x >= defx[n] AND x < defx[n] + taille[n] AND y >= defy[n] AND y < defy[n] + taille[n]\n        v = v - 70\n    END\n    pieces[n * larg * larg + y * larg + x] = MAX(0, v)\nEND\n\n# comparaison : un pixel est defectueux si la photo s\'ecarte du modele de plus que le seuil\nKERNEL comparer(UINT8[] ref, UINT8[] pieces, UINT8[] carte, INT32[] zones, INT larg, INT seuil, INT zn)\n    x = blockIdx.x * blockDim.x + threadIdx.x\n    y = blockIdx.y * blockDim.y + threadIdx.y\n    n = blockIdx.z\n    d = ABS(pieces[n * larg * larg + y * larg + x] - ref[y * larg + x])\n    carte[n * larg * larg + y * larg + x] = 0\n    IF d > seuil\n        carte[n * larg * larg + y * larg + x] = 255\n        ATOMIC_ADD zones[n * zn + (y / 8) * (larg / 8) + x / 8], 1\n    END\nEND\n\n'

def programme(L):
    g = L // 8
    return KERNELS + f"""larg = {L}
nb = 6
zn = {g * g}
ref = ZEROS(larg * larg)
pieces = ZEROS(nb * larg * larg)
carte = ZEROS(nb * larg * larg)
zones = ZEROS(nb * zn)
taille = [0, 2, 0, 5, 10, 3]
defx = ZEROS(nb)
defy = ZEROS(nb)
FOR n = 0 UNTIL nb
    defx[n] = 12 + rand_entier(rand_graine(n, 11), 36)
    defy[n] = 12 + rand_entier(rand_graine(n, 12), 36)
END
LAUNCH modele <<<({g}, {g}), (8, 8)>>> (ref, larg)
LAUNCH photos <<<({g}, {g}, nb), (8, 8)>>> (ref, pieces, defx, defy, taille, larg)
LAUNCH comparer <<<({g}, {g}, nb), (8, 8)>>> (ref, pieces, carte, zones, larg, 25, zn)
tot = 0
FOR z = 0 UNTIL nb * zn
    tot = tot + zones[z]
END
PRINT "pixels defectueux (total) :", tot
"""

def lancer(fichier, options, delai=900):
    cmd = [sys.executable, KUC, fichier] + options
    t = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=delai)
        sortie = (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return None, "TEMPS DEPASSE"
    return time.time() - t, sortie

def resultat(sortie):
    for l in sortie.splitlines():
        if "pixels defectueux" in l:
            return l.split(":")[-1].strip()
    return "ERREUR : " + (sortie.splitlines()[-1][:110] if sortie else "aucune sortie")

def noyaux(sortie):
    v = [float(x) for x in re.findall(r"noyau ([0-9.]+) s \(mesure par l'appareil", sortie)]
    return sum(v) if v else None

def gpu_present():
    r = subprocess.run([sys.executable, KUC, "--sonde-opencl"], capture_output=True, text=True)
    t = r.stdout + r.stderr
    return ("appareil(s) OpenCL" in t) and ("sans appareil" not in t)

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    tailles = [int(a) for a in args] or [256, 512, 1024, 2048]
    avec_cl = "--sans-opencl" not in sys.argv and gpu_present()
    lignes = []
    def dire(t=""):
        print(t, flush=True); lignes.append(t)
    dire("BENCH industrial_vision (6 pieces) - " + time.strftime("%Y-%m-%d %H:%M"))
    dire("python " + platform.python_version() + " | " + platform.machine() + " | cpus " + str(os.cpu_count()))
    dire(subprocess.run([sys.executable, KUC, "--version"], capture_output=True, text=True).stdout.strip())
    if "--sans-opencl" not in sys.argv and not avec_cl:
        dire("(pas d'appareil OpenCL : mode GPU saute)")
    dire("")
    dire("%-10s %-10s %10s %12s   %s" % ("taille", "mode", "total (s)", "noyaux (s)", "resultat"))
    with tempfile.TemporaryDirectory() as dossier:
        for L in tailles:
            f = os.path.join(dossier, "bench_%d.kuc" % L)
            open(f, "w", encoding="utf-8").write(programme(L))
            modes = [("C", ["--c"]), ("C OpenMP", ["--c", "--omp"])]
            if avec_cl:
                modes.append(("GPU seul", ["--opencl-seul"]))
            for nom, opts in modes:
                meilleur, res, ker = None, "", None
                for _ in range(2):
                    t, sortie = lancer(f, opts)
                    if t is None:
                        res = sortie; break
                    res = resultat(sortie)
                    if nom == "GPU seul" and "pas lance sur l'appareil" in sortie:
                        res = "GPU NON UTILISE (emulateur) : ce temps n'est PAS celui du GPU"
                    k = noyaux(sortie)
                    ker = k if ker is None or (k is not None and k < ker) else ker
                    meilleur = t if meilleur is None else min(meilleur, t)
                dire("%-10s %-10s %10s %12s   %s" % ("%dx%d" % (L, L), nom,
                     ("%.2f" % meilleur) if meilleur else "-", ("%.4f" % ker) if ker else "-", res))
    open("bench_industriel.txt", "w", encoding="utf-8").write("\n".join(lignes) + "\n")

main()
