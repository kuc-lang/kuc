# spectre_son.py (v2.34.20) : fabrique un accord, le JOUE, puis cherche les notes qu'il contient avec la FFT.
# 8000 echantillons par seconde pendant 1 seconde : 8000 n'est PAS une puissance de 2, et c'est voulu :
# kuc.fft() accepte n'importe quelle taille, donc chaque case du spectre vaut exactement 1 Hz.
# Pydroid3 : lance-le avec le bouton ▶ de l'editeur pour ENTENDRE l'accord (dans le Terminal, le son n'est pas possible).
# Lancer :  python spectre_son.py          (ajoute  sans-son  pour ne pas jouer : python spectre_son.py sans-son)
import sys

try:
    import pygame      # noqa : voulu. Pydroid3 (bouton ▶) cherche cette ligne pour donner acces au son
except ImportError:
    pass
import kuc

TAUX = 8000
src = """IMPORT sons
a = ZEROS(8000)
LAUNCH son_sinus_f <<<125, 64>>> (a, 8000, 440.0, 8000.0, 0.3)
LAUNCH son_ajouter_sinus_f <<<125, 64>>> (a, 8000, 554.0, 8000.0, 0.3)
LAUNCH son_ajouter_sinus_f <<<125, 64>>> (a, 8000, 659.0, 8000.0, 0.3)
"""
s = kuc.Session(src)
s.appeler()
accord = s.lire('a')
s.fermer()
kuc.ecrire_wav("accord.wav", accord, TAUX)
print("accord.wav ecrit (1 s, la + do# + mi, a peu pres : un accord de la majeur)")

re, im = kuc.fft(accord)                         # n = 8000, pas une puissance de 2
mod = [(re[k] ** 2 + im[k] ** 2) ** 0.5 for k in range(TAUX // 2)]
fort = max(mod)
pics = [k for k in range(1, len(mod) - 1) if mod[k] > 0.3 * fort and mod[k] >= mod[k - 1] and mod[k] >= mod[k + 1]]
print("frequences trouvees par la FFT :", ", ".join(f"{k} Hz" for k in pics))
for k in pics:
    barre = "#" * int(40 * mod[k] / fort)
    print(f"{k:4d} Hz |{barre}")

if "sans-son" not in sys.argv:
    try:
        print("je joue l'accord... (avec :", kuc.jouer("accord.wav") + ")")
    except kuc.ErreurKuc as e:
        print(e)
