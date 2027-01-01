"""accordeur.py : dit quelle note contient un fichier WAV (FFT du module fourier).
Lancement : python accordeur.py melodie.wav
(ou n'importe quel WAV mono/stereo 8 ou 16 bits).
Le son est coupe en fenetres de 4096 echantillons ; pour chacune, KuC
applique une fenetre de Hann, calcule le spectre, et affine le pic par
interpolation parabolique. Tout le calcul est dans le programme KuC
ci-dessous, sans toucher a kuc.py.
(Version amelioree par un utilisateur de KuC : fenetre de Hann + interpolation du pic.)"""

import math
import os
import sys

# Le dossier du script d'abord, le parent ensuite :
# sinon un vieux kuc.py dans le parent ecrase le bon.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kuc

N = 4096
NOMS = ['la', 'la#', 'si', 'do', 'do#', 're', 're#', 'mi', 'fa', 'fa#', 'sol', 'sol#']

PROGRAMME = """
IMPORT maths
IMPORT sons
IMPORT fourier

KERNEL fenetre_hann_f(FLOAT[] re, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        re[i] = re[i] * 0.5 * (1.0 - cos_f(6.283185307179586 * i / (n - 1)))
    END
END

FUNC FLOAT pic_affine_f(FLOAT[] mo, INT k_min, FLOAT taux)
    k = k_min
    FOR i = k_min + 1 UNTIL 2047
        IF mo[i] > mo[k]
            k = i
        END
    END
    IF mo[k - 1] <= 0.0
        RETURN k * taux / 4096.0
    END
    IF mo[k] <= 0.0
        RETURN k * taux / 4096.0
    END
    IF mo[k + 1] <= 0.0
        RETURN k * taux / 4096.0
    END
    a = log_f(mo[k - 1])
    b = log_f(mo[k])
    c = log_f(mo[k + 1])
    denominateur = a - 2.0 * b + c
    IF denominateur == 0.0
        RETURN k * taux / 4096.0
    END
    delta = 0.5 * (a - c) / denominateur
    IF delta > 0.5
        delta = 0.5
    END
    IF delta < -0.5
        delta = -0.5
    END
    RETURN (k + delta) * taux / 4096.0
END

LAUNCH fenetre_hann_f <<<16, 256>>> (re, 4096)
LAUNCH fft_f <<<1, 256>>> (re, im, 4096, 1)
LAUNCH spectre_f <<<16, 256>>> (re, im, mo, 4096)
f = pic_affine_f(mo, k_min, taux)
"""


def nom_de_note(f):
    demi = round(12 * math.log2(f / 440.0))
    return f"{NOMS[demi % 12]}{4 + (demi + 9) // 12}"


def main():
    if len(sys.argv) < 2:
        print("usage : python accordeur.py fichier.wav")
        return
    taux, son = kuc.lire_wav(sys.argv[1])
    k_min = max(1, int(50.0 * N / taux))        # on ignore ce qui est sous 50 Hz
    session = kuc.Session(PROGRAMME, mode_c=bool(kuc.Interprete()._compilateur()), omp=False)
    precedent = None
    for debut in range(0, len(son) - N + 1, N):
        fenetre = son[debut:debut + N]
        niveau = max(abs(x) for x in fenetre)
        if niveau < 0.02:
            ligne = "silence"
        else:
            r = session.appeler(re=list(fenetre), im=[0.0] * N, mo=[0.0] * N, k_min=k_min, taux=float(taux))
            ligne = f"{r['f']:8.1f} Hz {nom_de_note(r['f'])}"
        if ligne != precedent:
            print(f"{debut / taux:6.2f} s : {ligne}")
            precedent = ligne
    session.fermer()


main()
