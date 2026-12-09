#!/usr/bin/env python3
"""valider_opencl_reel.py (kuc v2.18) : passe un grand nombre de kernels sur le VRAI appareil
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
OpenCL (--opencl-reel) et compte : identiques / proches / divergences / non lances.

    python valider_opencl_reel.py            (tout : demos, exemples, bibliotheque, FLOAT32 en gros, fuzz)
    python valider_opencl_reel.py court      (sans le fuzz)

Mets kuc.py, fuzz_c.py et kuc_api.py dans le meme dossier. Ne modifie rien."""
import io
import os
import random
import re
import sys
import time

# marche a plat (tout dans le meme dossier) comme dans le depot (tools/, tests/ a cote de kuc.py)
_ICI = os.path.dirname(os.path.abspath(__file__))
_RACINE = _ICI if os.path.exists(os.path.join(_ICI, 'kuc.py')) else os.path.dirname(_ICI)
for _d in (os.path.join(_RACINE, 'tools'), _RACINE, _ICI):
    if os.path.isdir(_d) and _d not in sys.path:
        sys.path.insert(0, _d)
import kuc as mc


def lister(tab, n=8):
    return "[" + ", ".join(str(x) for x in tab) + "]"


def programmes():
    rnd = random.Random(2018)
    N = 5000
    B = (N + 255) // 256
    ai = [rnd.randint(-1000, 1000) for _ in range(N)]
    bi = [rnd.randint(-1000, 1000) for _ in range(N)]
    af = [rnd.uniform(-100, 100) for _ in range(N)]
    bf = [rnd.uniform(0.5, 100) for _ in range(N)]
    cf = [rnd.uniform(-100, 100) for _ in range(N)]
    pos = [rnd.uniform(0.001, 1e6) for _ in range(N)]
    px = [rnd.randint(0, 255) for _ in range(N)]
    P = []
    P.append(("vecteurs entiers (n=5000)", f"""IMPORT vecteurs
a = {lister(ai)}
b = {lister(bi)}
c = ZEROS({N})
LAUNCH add_i <<<{B}, 256>>> (a, b, c, {N})
PRINT c[0]
LAUNCH sub_i <<<{B}, 256>>> (a, b, c, {N})
LAUNCH mul_i <<<{B}, 256>>> (a, b, c, {N})
LAUNCH scale_i <<<{B}, 256>>> (a, c, 7, {N})
LAUNCH saxpy_i <<<{B}, 256>>> (3, a, b, {N})
PRINT b[0]
"""))
    P.append(("vecteurs reels FLOAT (n=5000)", f"""IMPORT vecteurs
a = {lister(af)}
b = {lister(bf)}
c = ZEROS({N})
LAUNCH add_f <<<{B}, 256>>> (a, b, c, {N})
LAUNCH sub_f <<<{B}, 256>>> (a, b, c, {N})
LAUNCH mul_f <<<{B}, 256>>> (a, b, c, {N})
LAUNCH scale_f <<<{B}, 256>>> (a, c, 0.37, {N})
LAUNCH saxpy_f <<<{B}, 256>>> (1.25, a, b, {N})
PRINT b[0]
"""))
    P.append(("FLOAT32 : division (5000 valeurs)", f"""KERNEL div32(FLOAT32[] a, FLOAT32[] b, FLOAT32[] c, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] / b[i]
    END
END
a = {lister(af)}
b = {lister(bf)}
c = ZEROS({N})
LAUNCH div32 <<<{B}, 256>>> (a, b, c, {N})
PRINT c[0]
"""))
    P.append(("FLOAT32 : racine carree (5000 valeurs)", f"""KERNEL rac32(FLOAT32[] a, FLOAT32[] c, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = SQRT(a[i])
    END
END
a = {lister(pos)}
c = ZEROS({N})
LAUNCH rac32 <<<{B}, 256>>> (a, c, {N})
PRINT c[0]
"""))
    P.append(("FLOAT32 : suite d'operations (a*b+c)/(b+1,5)", f"""KERNEL suite32(FLOAT32[] a, FLOAT32[] b, FLOAT32[] c, FLOAT32[] d, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        d[i] = (a[i] * b[i] + c[i]) / (b[i] + FLOAT32(1.5))
    END
END
a = {lister(af)}
b = {lister(bf)}
c = {lister(cf)}
d = ZEROS({N})
LAUNCH suite32 <<<{B}, 256>>> (a, b, c, d, {N})
PRINT d[0]
"""))
    P.append(("FLOAT (double) : a*b+c (la fusion FMA changerait le dernier bit)", f"""KERNEL madd(FLOAT[] a, FLOAT[] b, FLOAT[] c, FLOAT[] d, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        d[i] = a[i] * b[i] + c[i]
    END
END
a = {lister(af)}
b = {lister(bf)}
c = {lister(cf)}
d = ZEROS({N})
LAUNCH madd <<<{B}, 256>>> (a, b, c, d, {N})
PRINT d[0]
"""))
    P.append(("FLOAT (double) : racine et division", f"""KERNEL rd(FLOAT[] a, FLOAT[] b, FLOAT[] d, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        d[i] = SQRT(a[i]) / b[i]
    END
END
a = {lister(pos)}
b = {lister(bf)}
d = ZEROS({N})
LAUNCH rd <<<{B}, 256>>> (a, b, d, {N})
PRINT d[0]
"""))
    P.append(("reductions entiers et reels (blocs de 256)", f"""IMPORT reductions
e = {lister(ai)}
p = ZEROS({B})
LAUNCH somme_blocs_i <<<{B}, 256>>> (e, p, {N})
LAUNCH min_blocs_i <<<{B}, 256>>> (e, p, {N})
LAUNCH max_blocs_i <<<{B}, 256>>> (e, p, {N})
f = {lister(af)}
q = ZEROS({B})
LAUNCH somme_blocs_f <<<{B}, 256>>> (f, q, {N})
LAUNCH min_blocs_f <<<{B}, 256>>> (f, q, {N})
LAUNCH max_blocs_f <<<{B}, 256>>> (f, q, {N})
PRINT q[0]
"""))
    P.append(("histogramme avec ATOMIC_ADD (5000 valeurs, 16 cases)", f"""IMPORT histogrammes
v = {lister([rnd.randint(-2, 18) for _ in range(N)])}
h = ZEROS(16)
LAUNCH histogramme_i <<<{B}, 256>>> (v, h, {N}, 16)
PRINT h
"""))
    P.append(("tri (256 valeurs, un bloc)", f"""IMPORT tri
a = {lister([rnd.randint(-500, 500) for _ in range(256)])}
LAUNCH tri_i <<<1, 128>>> (a, 256)
PRINT a[0]
b = {lister([rnd.uniform(-5, 5) for _ in range(256)])}
LAUNCH tri_f <<<1, 128>>> (b, 256)
PRINT b[0]
"""))
    P.append(("images : luminosite, inverser, seuil, gris, flou (64 x 48)", f"""IMPORT images
p = {lister(px)}
LAUNCH luminosite <<<{B}, 256>>> (p, 40, {N})
LAUNCH inverser <<<{B}, 256>>> (p, {N})
LAUNCH seuil <<<{B}, 256>>> (p, 100, {N})
r = {lister(px)}
v = {lister(px[::-1])}
b = {lister(px[100:] + px[:100])}
g = ZEROS({N})
LAUNCH gris <<<{B}, 256>>> (r, v, b, g, {N})
img = {lister([rnd.randint(0, 255) for _ in range(64 * 48)])}
out = ZEROS({64 * 48})
LAUNCH flou_h <<<(4, 3), (16, 16)>>> (img, out, 64, 48)
PRINT out[0]
"""))
    P.append(("matrices : produit 32 x 32 (entiers et reels), transposition", f"""IMPORT matrices
a = {lister([rnd.randint(-9, 9) for _ in range(1024)])}
b = {lister([rnd.randint(-9, 9) for _ in range(1024)])}
c = ZEROS(1024)
LAUNCH matmul_i <<<(2, 2), (16, 16)>>> (a, b, c, 32, 32, 32)
t = ZEROS(1024)
LAUNCH transpose_i <<<(2, 2), (16, 16)>>> (a, t, 32, 32)
x = {lister([rnd.uniform(-2, 2) for _ in range(1024)])}
y = {lister([rnd.uniform(-2, 2) for _ in range(1024)])}
z = ZEROS(1024)
LAUNCH matmul_f <<<(2, 2), (16, 16)>>> (x, y, z, 32, 32, 32)
PRINT z[0]
"""))
    return P


FORME = re.compile(r"\[OPENCL-REEL ([^\]]+)\] (.*)")


def passer(titre, source, tally, details, out):
    t0 = time.time()
    lignes = []
    try:
        mc.executer(source, lambda v: lignes.append(str(v)), reel=True)
    except mc.ErreurKuc as e:
        if "DIVERGENCE" in e.message:
            tally['divergences'] += 1
            details.append((titre, e.message))
            out(f"  ✗ DIVERGENCE : {titre}")
            out(f"      {e.message}")
            return
        tally['erreurs'] += 1
        details.append((titre, e.message))
        out(f"  ? erreur de l'emulateur : {titre} : {e.message}")
        return
    vus = 0
    for l in lignes:
        m = FORME.search(l)
        if not m:
            continue
        vus += 1
        quoi = m.group(2)
        if "exactement le meme" in quoi:
            tally['identiques'] += 1
        elif "resultat proche" in quoi:
            tally['proches'] += 1
            e = re.search(r"max ([0-9.e+-]+)", quoi)
            if e:
                tally['ecart_max'] = max(tally['ecart_max'], float(e.group(1)))
            details.append((titre, "proche : " + quoi))
        elif "pas lance" in quoi:
            tally['non_lances'] += 1
            details.append((titre, quoi))
        else:
            tally['autres'] += 1
            details.append((titre, quoi))
    etat = "ok" if vus else "?"
    out(f"  ✓ {titre} ({vus} kernel(s), {time.time() - t0:.1f} s)")


def main(argv):
    court = 'court' in argv
    sortie = print
    try:
        hote = mc.HoteOpenCL()
        apps = hote.lister()
    except mc.ErreurOpenCL as e:
        print(f"Pas d'OpenCL ici : {e}")
        return 2
    if not apps:
        print("OpenCL present mais aucun appareil.")
        return 2
    for l in hote.sonde():
        print(l)
    print()
    tally = dict(identiques=0, proches=0, divergences=0, non_lances=0, erreurs=0, autres=0,
                 ecart_max=0.0)
    details = []
    t0 = time.time()

    print("== 1. Les 38 demos (kernels typés seulement sont lances sur l'appareil)")
    for titre, source, attendue in mc.DEMOS:
        if attendue:
            continue
        passer(titre[:60], source, tally, details, print)

    print("\n== 2. Les exemples de --exemples")
    for nom, (desc, source) in mc.EXEMPLES.items():
        if nom == 'course':
            continue
        passer(nom, source, tally, details, print)

    print("\n== 3. Bibliotheque, FLOAT32 en gros, FLOAT, atomiques, images, matrices")
    for titre, source in programmes():
        passer(titre, source, tally, details, print)

    code_fuzz = 0
    if not court:
        print("\n== 4. Fuzz : 4000 programmes aleatoires (seuls les ~8 % sans course ni erreur partent sur l appareil)")
        import fuzz_c
        tampon = io.StringIO()
        old = sys.stdout
        sys.stdout = tampon
        try:
            code_fuzz = fuzz_c.main(["4000", "2018", "reel"])
        finally:
            sys.stdout = old
        print(tampon.getvalue().rstrip())

    print("\n" + "=" * 60)
    print(f"RESUME ({time.time() - t0:.0f} s) sur l'appareil : {hote.lister()[0][2]['appareil']}")
    print(f"  identiques a l'emulateur : {tally['identiques']}")
    print(f"  proches (ecart tolere)   : {tally['proches']}   (ecart relatif max {tally['ecart_max']:.2e})")
    print(f"  DIVERGENCES              : {tally['divergences']}")
    print(f"  non lances (voulu)       : {tally['non_lances']}")
    print(f"  erreurs de l'emulateur   : {tally['erreurs']}   autres : {tally['autres']}")
    for titre, d in details:
        if "pas lance" in d:
            continue
        print(f"  - {titre} : {d[:300]}")
    ok = tally['divergences'] == 0 and tally['erreurs'] == 0 and code_fuzz == 0
    print("VERDICT : " + ("l'appareil et l'emulateur sont d'accord sur tout ce qui a ete lance."
                          if ok else "A REGARDER : colle-moi tout cet affichage."))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
