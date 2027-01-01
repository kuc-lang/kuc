"""video_demo3.py : plasma dont la couleur suit la hauteur de la note.
La note monte d'une octave (330 -> 660 Hz en 5 s) et la teinte fait
un tour complet (0 -> 2 pi) en meme temps.
Lancement : python video_demo3.py [jpeg]"""

import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kuc

L, H, FPS, SECONDES = 160, 120, 20, 5
TAUX = 22050

IMAGE = """
IMPORT maths
KERNEL plasma(INT[] rgb, INT larg, INT haut, FLOAT t, FLOAT teinte)
    i = blockIdx * blockDim + threadIdx
    IF i < larg * haut
        x = i % larg
        y = i / larg
        v = sin_f(x * 0.09 + t) + sin_f(y * 0.07 - t * 0.7) + sin_f((x + y) * 0.05 + t * 0.5)
        rgb[3 * i] = INT(127.5 + 127.5 * sin_f(v * 1.6 + teinte))
        rgb[3 * i + 1] = INT(127.5 + 127.5 * sin_f(v * 1.6 + 2.1 + teinte))
        rgb[3 * i + 2] = INT(127.5 + 127.5 * sin_f(v * 1.6 + 4.2 + teinte))
    END
END
LAUNCH plasma <<<(larg * haut + 255) / 256, 256>>> (rgb, larg, haut, t, teinte)
"""

SON = """
IMPORT maths
IMPORT sons
KERNEL glissando_f(FLOAT[] a, INT n, FLOAT taux, FLOAT duree)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = i / taux
        phase = 6.283185307179586 * 330.0 * duree / 0.6931471805599453 * (exp_f(0.6931471805599453 * t / duree) - 1.0)
        a[i] = 0.4 * sin_f(phase) + 0.2 * sin_f(1.5 * phase)
    END
END
LAUNCH glissando_f <<<(n + 255) / 256, 256>>> (a, n, 22050.0, 5.0)
LAUNCH son_enveloppe_f <<<(n + 255) / 256, 256>>> (a, n, 2000, 8000)
"""

def main():
    jpeg = 80 if 'jpeg' in sys.argv[1:] else 0
    c = bool(kuc.Interprete()._compilateur())
    debut = time.time()

    images = []
    s = kuc.Session(IMAGE, mode_c=c, omp=False)
    for n in range(FPS * SECONDES):
        # teinte : 0 au debut, 2 pi a la fin, en suivant la montee
        teinte = 2.0 * math.pi * n / (FPS * SECONDES)
        images.append(s.appeler(rgb=[0] * (L * H * 3), larg=L, haut=H,
                                t=n / FPS * 2.0, teinte=teinte)['rgb'])
    s.fermer()

    nech = TAUX * SECONDES
    s = kuc.Session(SON, mode_c=c, omp=False)
    son = s.appeler(a=[0.0] * nech, n=nech)['a']
    s.fermer()

    kuc.ecrire_avi('plasma3.avi', images, L, H, FPS, 3, son, TAUX, jpeg)
    print(f"plasma3.avi ecrit : {len(images)} images {L}x{H}, {SECONDES} s, "
          f"{os.path.getsize('plasma3.avi') / 1e6:.1f} Mo "
          f"({time.time() - debut:.1f} s de calcul)")

main()