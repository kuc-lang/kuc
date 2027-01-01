"""fractale_zoom.py : zoom dans la fractale de Mandelbrot (ou animation de Julia), calcule avec IMPORT complexes,
ecrit en video AVI avec un son qui monte pendant la descente.

Lancement :  python fractale_zoom.py              (zoom de Mandelbrot, 10 s, ecrit fractale_zoom.avi)
             python fractale_zoom.py julia        (Julia : la constante c tourne, ecrit fractale_julia.avi)

Chaque pixel est un complexe z ; on repete z = z * z + c et on compte combien de tours avant de
s'echapper (|z| > 2). Le produit de deux complexes vient de la bibliotheque : c_mul_re / c_mul_im.
Le calcul tourne en C s'il y a un compilateur (sinon l'emulateur : compte plusieurs minutes)."""

import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kuc

L, H, FPS, SECONDES, TAUX = 160, 120, 20, 10, 22050
JULIA = 'julia' in sys.argv[1:]

# mode 0 : Mandelbrot (z part de 0, c = le pixel) ; mode 1 : Julia (z = le pixel, c fixe)
IMAGE = """
IMPORT maths
IMPORT complexes
KERNEL fractale(INT[] rgb, INT larg, INT haut, FLOAT cx, FLOAT cy, FLOAT largeur, INT mode, FLOAT cr, FLOAT ci, INT maxi, FLOAT teinte)
    i = blockIdx * blockDim + threadIdx
    IF i < larg * haut
        px = i % larg
        py = i / larg
        x = cx + (px - larg / 2.0) * largeur / larg
        y = cy + (py - haut / 2.0) * largeur / larg
        zr = x
        zi = y
        kr = x
        ki = y
        IF mode == 0
            zr = 0.0
            zi = 0.0
        ELSE
            kr = cr
            ki = ci
        END
        n = 0
        mini = 1000.0
        WHILE n < maxi AND zr * zr + zi * zi < 4.0
            IF zr * zr + zi * zi < mini
                mini = zr * zr + zi * zi
            END
            t = c_mul_re(zr, zi, zr, zi) + kr
            zi = c_mul_im(zr, zi, zr, zi) + ki
            zr = t
            n = n + 1
        END
        IF n == maxi
            # l'interieur de la fractale : colore par la plus petite distance a 0 atteinte pendant les tours (anneaux doux)
            u = SQRT(mini) * 7.0 + teinte
            rgb[3 * i] = INT(60.0 + 45.0 * sin_f(u))
            rgb[3 * i + 1] = INT(50.0 + 35.0 * sin_f(u + 2.1))
            rgb[3 * i + 2] = INT(110.0 + 60.0 * sin_f(u + 4.2))
        ELSE
            # compte lisse : n + 1 - log2(log |z|), pour des couleurs sans marches
            lisse = n + 1.0 - log_f(log_f(SQRT(zr * zr + zi * zi))) / 0.6931471805599453
            u = lisse * 0.11 + teinte
            rgb[3 * i] = INT(150.0 + 105.0 * sin_f(u))
            rgb[3 * i + 1] = INT(150.0 + 105.0 * sin_f(u + 2.1))
            rgb[3 * i + 2] = INT(150.0 + 105.0 * sin_f(u + 4.2))
        END
    END
END
LAUNCH fractale <<<(larg * haut + 255) / 256, 256>>> (rgb, larg, haut, cx, cy, largeur, mode, cr, ci, maxi, teinte)
"""

# note qui monte de 220 a 880 Hz (deux octaves, exponentiel) : a chaque instant la hauteur suit la profondeur du zoom
SON = """
IMPORT maths
IMPORT sons
KERNEL montee_f(FLOAT[] a, INT n, FLOAT taux, FLOAT duree, FLOAT f0)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = i / taux
        k = 1.3862943611198906 / duree
        phase = 6.283185307179586 * f0 / k * (exp_f(k * t) - 1.0)
        a[i] = 0.35 * sin_f(phase) + 0.15 * sin_f(2.0 * phase) + 0.08 * sin_f(3.0 * phase)
    END
END
LAUNCH montee_f <<<(n + 255) / 256, 256>>> (a, n, taux, duree, f0)
LAUNCH son_enveloppe_f <<<(n + 255) / 256, 256>>> (a, n, 2000, 8000)
"""


def main():
    c = bool(kuc.Interprete()._compilateur())
    if not c:
        print("Pas de compilateur C : l'emulateur sera TRES lent (utilise moins d'images).")
    nom = 'fractale_julia.avi' if JULIA else 'fractale_zoom.avi'
    debut = time.time()
    n_img = FPS * SECONDES
    s = kuc.Session(IMAGE, mode_c=c, omp=False)
    images = []
    for k in range(n_img):
        p = k / (n_img - 1)
        if JULIA:
            # la constante c fait un tour de cercle de rayon 0.7885 : la forme se transforme
            a = 2.0 * math.pi * p
            args = dict(cx=0.0, cy=0.0, largeur=3.2, mode=1, cr=0.7885 * math.cos(a), ci=0.7885 * math.sin(a),
                        maxi=80, teinte=2.0 * math.pi * p)
        else:
            # zoom exponentiel vers la « vallee des hippocampes » : largeur 3.0 -> 0.0003 (x 10 000).
            # Depart et arrivee en douceur (q = progression adoucie) ; le centre de la vue glisse du centre de la fractale
            # (-0.5, 0) vers la cible en meme temps que le zoom : la cible se rapproche du milieu de l'ecran sans a-coup.
            q = p * p * (3.0 - 2.0 * p)
            largeur = 3.0 * math.exp(math.log(1e-4) * q)
            s_ = largeur / 3.0
            cible_x, cible_y = -0.743643887037151, 0.131825904205330
            args = dict(cx=cible_x + (-0.5 - cible_x) * s_ * s_, cy=cible_y + (0.0 - cible_y) * s_ * s_, largeur=largeur,
                        mode=0, cr=0.0, ci=0.0, maxi=int(60 + 220 * q), teinte=2.0 * math.pi * p)
        images.append(s.appeler(rgb=[0] * (L * H * 3), larg=L, haut=H, **args)['rgb'])
    s.fermer()
    nech = TAUX * SECONDES
    s = kuc.Session(SON, mode_c=c, omp=False)
    son = s.appeler(a=[0.0] * nech, n=nech, taux=float(TAUX), duree=float(SECONDES), f0=220.0)['a']
    s.fermer()
    kuc.ecrire_avi(nom, images, L, H, FPS, 3, son, TAUX, 80)
    print(f"{nom} ecrit : {n_img} images {L}x{H}, {SECONDES} s, {os.path.getsize(nom) / 1e6:.1f} Mo "
          f"({time.time() - debut:.1f} s de calcul)")


main()
