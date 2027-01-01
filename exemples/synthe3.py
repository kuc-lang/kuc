"""synthe3.py : meme melodie, timbre flute (fondamentale presque seule, harmoniques tres faibles, attaque douce).
Lancement : python synthe3.py -> ecrit melodie3.wav (idee et reglages d'un utilisateur de KuC)."""
import os
import sys

# Le dossier du script d'abord, le parent ensuite : sinon un vieux kuc.py dans le parent ecrase le bon.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kuc

TAUX = 22050
# (demi-tons par rapport au la 440 Hz, duree en secondes) ; None = silence
MELODIE = [(3, .3), (3, .3), (3, .3), (5, .3), (7, .6), (5, .6), (3, .3), (7, .3), (5, .3), (5, .3), (3, .9)]

PROGRAMME = """IMPORT sons
LAUNCH son_sinus_f <<<(n + 255) / 256, 256>>> (nt, n, f, taux, 0.60)
LAUNCH son_ajouter_sinus_f <<<(n + 255) / 256, 256>>> (nt, n, 2.0 * f, taux, 0.08)
LAUNCH son_ajouter_sinus_f <<<(n + 255) / 256, 256>>> (nt, n, 3.0 * f, taux, 0.02)
LAUNCH son_ajouter_sinus_f <<<(n + 255) / 256, 256>>> (nt, n, 1.001 * f, taux, 0.05)
LAUNCH son_enveloppe_f <<<(n + 255) / 256, 256>>> (nt, n, 2500, 3000)
"""


def main():
    session = kuc.Session(PROGRAMME, mode_c=bool(kuc.Interprete()._compilateur()), omp=False)
    son = []
    for demi, duree in MELODIE:
        n = int(TAUX * duree)
        if demi is None:
            son += [0.0] * n
            continue
        r = session.appeler(n=n, nt=[0.0] * n, f=2.0 ** (demi / 12.0) * 440.0, taux=float(TAUX))
        son += list(r['nt'])
    session.fermer()
    # echo : un quart de seconde plus tard, deux fois moins fort
    echo = kuc.Session("IMPORT sons\nLAUNCH son_echo_f <<<(n + 255) / 256, 256>>> (e, s, n, retard, 0.5)\n",
                       mode_c=bool(kuc.Interprete()._compilateur()), omp=False)
    # on ajoute du silence a la fin : la queue de l'echo a la place pour sonner
    # jusqu'au bout (sinon elle est coupee net et on entend un claquement)
    son = son + [0.0] * (TAUX // 4 * 2)
    n = len(son)
    r = echo.appeler(n=n, e=son, s=[0.0] * n, retard=TAUX // 4)
    echo.fermer()
    sortie = r['s']
    pic = max(abs(v) for v in sortie)
    sortie = [v / pic * 0.9 for v in sortie]
    kuc.ecrire_wav('melodie3.wav', sortie, TAUX)
    print(f"melodie3.wav ecrit : {len(sortie)} echantillons, {len(sortie) / TAUX:.1f} s")


main()
