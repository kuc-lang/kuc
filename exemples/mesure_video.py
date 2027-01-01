"""mesure_video.py : ou passe le temps quand on fait une video ? (pour voir ce qui vaut la peine d'etre accelere)

On fabrique 90 images 160x120 (le plasma de video_demo3.py), et on mesure SEPAREMENT :
  - le calcul pur en C (ce que le kernel fait vraiment),
  - l'appel complet de la session (calcul + transfert des tableaux vers le programme C + conversions),
  - le meme avec Session.garder() : le tableau d'image reste dans le programme C,
  - l'ecriture de l'AVI : brut, puis JPEG.
Lancement :  python mesure_video.py          (ecrit mesure_video_brut.avi et mesure_video_jpeg.avi)"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kuc

L, H, N = 160, 120, 90

IMAGE = """
IMPORT maths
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


def phase(nom, secondes, detail=''):
    print(f"  {nom:<46} {secondes * 1000:9.1f} ms   {secondes * 1000 / N:7.2f} ms par image  {detail}")


def main():
    if not kuc.Interprete()._compilateur():
        print("Pas de compilateur C : cette mesure compare des modes C ; rien a mesurer ici.")
        return
    print(f"kuc v{kuc.VERSION} : {N} images {L}x{H}\n")

    # 1) session normale : on rend l'image a chaque appel (comme video_demo3.py)
    t0 = time.time()
    s = kuc.Session(IMAGE, mode_c=True, omp=False)
    s.appeler(rgb=[0] * (L * H * 3), larg=L, haut=H, t=0.0)          # le 1er appel compile : on le compte a part
    phase("preparation (analyse + compilation + 1er appel)", time.time() - t0)
    calcul_c = 0.0
    t0 = time.time()
    images = []
    for n in range(N):
        images.append(s.appeler(rgb=[0] * (L * H * 3), larg=L, haut=H, t=n * 0.1)['rgb'])
        calcul_c += s.temps_c
    total = time.time() - t0
    s.fermer()
    phase("appel complet, sans garder", total)
    phase("   dont calcul pur en C", calcul_c)
    phase("   dont tout le reste (transfert, listes)", total - calcul_c)

    # 2) avec garder : le tableau reste dans le C ; on le recopie une fois par image avec copier()
    s = kuc.Session(IMAGE, mode_c=True, omp=False)
    s.definir('rgb', [0] * (L * H * 3))
    s.garder('rgb')
    s.appeler(larg=L, haut=H, t=0.0)
    t0 = time.time()
    copies = []
    for n in range(N):
        s.appeler(larg=L, haut=H, t=n * 0.1)
        copies.append(s.copier('rgb'))
    avec = time.time() - t0
    s.fermer()
    phase("appel + copier(), AVEC garder", avec)
    if copies != images:
        print("  ATTENTION : les images avec garder ne sont pas identiques")

    # 3) ecriture de l'AVI
    t0 = time.time()
    kuc.ecrire_avi('mesure_video_brut.avi', images, L, H, 20, 3, None, 22050, 0)
    phase("ecrire_avi brut (sans codec)", time.time() - t0, f"{os.path.getsize('mesure_video_brut.avi') / 1e6:.1f} Mo")
    t0 = time.time()
    kuc.ecrire_avi('mesure_video_jpeg.avi', images, L, H, 20, 3, None, 22050, 80)
    phase("ecrire_avi JPEG (PIL)", time.time() - t0, f"{os.path.getsize('mesure_video_jpeg.avi') / 1e6:.1f} Mo")

    print("\nA lire : la plus grosse ligne est celle qui vaut la peine d'etre acceleree. Si c'est « tout le reste »,")
    print("garder() aide ; si c'est l'ecriture JPEG, c'est PIL (le C n'y change rien) ; si c'est la preparation, c'est la")
    print("compilation (une seule fois par programme).")


main()
