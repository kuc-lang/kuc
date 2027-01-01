"""verifier_une_session.py : prendre un programme KuC et verifier que l'emulateur (detecteur de courses allume)
et le C donnent la meme chose.   Lancement : python verifier_une_session.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

import kuc

CORRECT = """
KERNEL chacun_sa_case(INT[] sortie, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        sortie[i] = i * i - 3 * i
    END
END
LAUNCH chacun_sa_case <<<(n + 255) / 256, 256>>> (sortie, n)
"""

FAUTIF = """
KERNEL sans_atomic(INT[] total)
    total[0] = total[0] + 1
END
LAUNCH sans_atomic <<<1, 4>>> (total)
"""

ok, rapport = kuc.comparer(CORRECT, dict(sortie=[0] * 1000, n=1000))
print("OK" if ok else "ECHEC", "noyau correct :", rapport)

ok, rapport = kuc.comparer(FAUTIF, dict(total=[0]))
print("OK" if not ok else "ECHEC", "noyau fautif (une course est attendue) :", rapport)
