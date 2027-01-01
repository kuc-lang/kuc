"""lorenz_video.py : 3000 papillons de Lorenz calcules en parallele (IMPORT equadiff), ecrits en video AVI avec un son.

Au depart, les 3000 trajectoires sont dans une boule minuscule (rayon 0.001) autour du meme point. Pendant quelques
secondes on ne voit qu'un point ; puis le chaos les separe et elles se repartissent sur tout l'attracteur.
Le son : la note monte quand le nuage s'etale (sa hauteur suit l'ecart-type des x).

Lancement :  python lorenz_video.py            (ecrit lorenz.avi)
Chaque point laisse une traine qui s'efface ; la couleur = le numero de la trajectoire."""

import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kuc

L, H, FPS, SECONDES, TAUX = 240, 180, 24, 6, 22050
N = 3000                      # nombre de trajectoires
PAS_PAR_IMAGE = 25            # pas de temps (h = 0.01) entre deux images : 0.25 unite de temps par image

IMAGE = """
IMPORT maths
IMPORT equadiff
KERNEL fondu(INT[] rgb, INT m)
    i = blockIdx * blockDim + threadIdx
    IF i < m
        rgb[i] = rgb[i] * 92 / 100
    END
END
KERNEL tracer(INT[] rgb, FLOAT[] x, FLOAT[] z, INT n, INT larg, INT haut)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        px = INT((x[i] + 26.0) / 52.0 * larg)
        py = INT(haut - 1 - z[i] / 50.0 * haut)
        u = i * 6.283185307179586 / n
        r = INT(160.0 + 95.0 * sin_f(u))
        g = INT(160.0 + 95.0 * sin_f(u + 2.1))
        b = INT(160.0 + 95.0 * sin_f(u + 4.2))
        dy = 0
        WHILE dy < 2
            dx = 0
            WHILE dx < 2
                qx = px + dx
                qy = py + dy
                IF qx >= 0 AND qx < larg AND qy >= 0 AND qy < haut
                    p = 3 * (qy * larg + qx)
                    ATOMIC_MAX rgb[p], r
                    ATOMIC_MAX rgb[p + 1], g
                    ATOMIC_MAX rgb[p + 2], b
                END
                dx = dx + 1
            END
            dy = dy + 1
        END
    END
END
LAUNCH lorenz_rk4_f <<<(n + 255) / 256, 256>>> (x, y, z, n, 10.0, 28.0, 2.6666666666666665, 0.01, pas)
LAUNCH fondu <<<(larg * haut * 3 + 255) / 256, 256>>> (rgb, larg * haut * 3)
LAUNCH tracer <<<(n + 255) / 256, 256>>> (rgb, x, z, n, larg, haut)
"""

# une note par image, phase continue : phase[k] = phase au debut de l'image k, freq[k] = sa hauteur
SON = """
IMPORT maths
IMPORT sons
KERNEL note_par_image_f(FLOAT[] a, INT n, FLOAT taux, INT par_image, FLOAT[] freq, FLOAT[] phase)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        k = i / par_image
        t = (i - k * par_image) / taux
        p = phase[k] + 6.283185307179586 * freq[k] * t
        a[i] = 0.35 * sin_f(p) + 0.12 * sin_f(2.0 * p) + 0.06 * sin_f(1.5 * p)
    END
END
LAUNCH note_par_image_f <<<(n + 255) / 256, 256>>> (a, n, taux, par_image, freq, phase)
LAUNCH son_enveloppe_f <<<(n + 255) / 256, 256>>> (a, n, 2000, 8000)
"""


def ecart_type(v):
    m = sum(v) / len(v)
    return math.sqrt(sum((u - m) ** 2 for u in v) / len(v))


def main():
    c = bool(kuc.Interprete()._compilateur())
    if not c:
        print("Pas de compilateur C : l'emulateur sera lent (essaie de baisser N).")
    debut = time.time()
    hasard = random.Random(1)
    x = [1.0 + 0.001 * hasard.uniform(-1, 1) for _ in range(N)]
    y = [1.0 + 0.001 * hasard.uniform(-1, 1) for _ in range(N)]
    z = [1.0 + 0.001 * hasard.uniform(-1, 1) for _ in range(N)]
    s = kuc.Session(IMAGE, mode_c=c, omp=False)
    s.definir('rgb', [0] * (L * H * 3))
    s.definir('x', x)
    s.definir('y', y)
    s.definir('z', z)
    s.garder('rgb', 'x', 'y', 'z')      # ces tableaux restent dans le programme C d'une image a l'autre (voir mesure_video.py)
    n_img = FPS * SECONDES
    images, spread = [], []
    for k in range(n_img):
        s.appeler(n=N, larg=L, haut=H, pas=PAS_PAR_IMAGE)
        images.append(s.copier('rgb'))
        spread.append(ecart_type(s.copier('x')))
    s.fermer()

    # hauteur : 220 Hz quand le nuage est un point, jusqu'a ~ 440 Hz quand il couvre tout l'attracteur (lissee)
    freq, lisse = [], 0.0
    for e in spread:
        lisse = 0.85 * lisse + 0.15 * e
        freq.append(220.0 + 28.0 * lisse)
    par_image = TAUX // FPS
    phase, ph = [], 0.0
    for f in freq:
        phase.append(ph)
        ph += 2.0 * math.pi * f * par_image / TAUX
    nech = par_image * n_img
    s = kuc.Session(SON, mode_c=c, omp=False)
    son = s.appeler(a=[0.0] * nech, n=nech, taux=float(TAUX), par_image=par_image, freq=freq, phase=phase)['a']
    s.fermer()

    kuc.ecrire_avi('lorenz.avi', images, L, H, FPS, 3, son, TAUX, 80)
    print(f"lorenz.avi ecrit : {n_img} images {L}x{H}, {SECONDES} s, {os.path.getsize('lorenz.avi') / 1e6:.1f} Mo "
          f"({time.time() - debut:.1f} s) ; ecart-type des x : {spread[0]:.4f} au debut, {spread[-1]:.1f} a la fin")


main()
