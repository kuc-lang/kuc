"""video_demo.py : fabrique une VIDEO (plasma colore + une note qui monte) dans plasma.avi.
Lancement :  python video_demo.py           (images brutes, toujours lisibles : VLC, MX Player...)
             python video_demo.py jpeg      (fichier plus leger ; demande PIL)
Chaque image est calculee par un kernel KuC (un thread par pixel) ; le son vient du module sons ;
le fichier est ecrit par kuc.ecrire_avi (aucun codec a installer)."""
import os
import sys
import time

# Le dossier du script d'abord, le parent ensuite : sinon un vieux kuc.py dans le parent ecrase le bon.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kuc

L, H, FPS, SECONDES = 160, 120, 20, 5
TAUX = 22050

IMAGE = """IMPORT maths
KERNEL plasma(INT[] rgb, INT larg, INT haut, FLOAT t)
    i = blockIdx * blockDim + threadIdx
    IF i < larg * haut
        x = i % larg
        y = i / larg
        v = sin_f(x * 0.09 + t) + sin_f(y * 0.07 - t * 0.7) + sin_f((x + y) * 0.05 + t * 0.5)
        rgb[3 * i] = INT(127.5 + 127.5 * sin_f(v * 1.6))
        rgb[3 * i + 1] = INT(127.5 + 127.5 * sin_f(v * 1.6 + 2.1))
        rgb[3 * i + 2] = INT(127.5 + 127.5 * sin_f(v * 1.6 + 4.2))
    END
END
LAUNCH plasma <<<(larg * haut + 255) / 256, 256>>> (rgb, larg, haut, t)
"""

SON = """IMPORT sons
LAUNCH son_sinus_f <<<(n + 255) / 256, 256>>> (a, n, 330.0, 22050.0, 0.4)
LAUNCH son_ajouter_sinus_f <<<(n + 255) / 256, 256>>> (a, n, 495.0, 22050.0, 0.2)
LAUNCH son_enveloppe_f <<<(n + 255) / 256, 256>>> (a, n, 2000, 8000)
"""


def main():
    jpeg = 80 if 'jpeg' in sys.argv[1:] else 0
    c = bool(kuc.Interprete()._compilateur())
    debut = time.time()
    images = []
    s = kuc.Session(IMAGE, mode_c=c, omp=False)
    for n in range(FPS * SECONDES):
        images.append(s.appeler(rgb=[0] * (L * H * 3), larg=L, haut=H, t=n / FPS * 2.0)['rgb'])
    s.fermer()
    nech = TAUX * SECONDES
    s = kuc.Session(SON, mode_c=c, omp=False)
    son = s.appeler(a=[0.0] * nech, n=nech)['a']
    s.fermer()
    kuc.ecrire_avi('plasma.avi', images, L, H, FPS, 3, son, TAUX, jpeg)
    print(f"plasma.avi ecrit : {len(images)} images {L}x{H}, {SECONDES} s, "
          f"{os.path.getsize('plasma.avi') / 1e6:.1f} Mo ({time.time() - debut:.1f} s de calcul)")


main()
