# essai_touche.py (v1.0, kuc 2.36.0 ou plus) : essaie TOUCHE() dans ton terminal.       Lance avec : python essai_touche.py
# TOUCHE() rend TOUT DE SUITE le code de la touche pressee, ou 0 s'il n'y en a pas.
# Appuie sur des touches pendant 15 secondes (a, b, une fleche, Entree...) ; Echap ou q arrete.
# Codes : 'a' = 97, Entree = 10, Echap = 27, fleches : haut 1001, bas 1002, droite 1003, gauche 1004.
# Si ton terminal ne laisse pas lire une touche seule, KuC attend l'appui sur Entree apres chaque touche (c'est dit a la fin).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kuc

PROGRAMME = """
PRINT "Appuie sur des touches (15 secondes). Echap ou q : arret."
tours = 0
fini = 0
WHILE tours < 300 AND fini == 0
    t = TOUCHE()
    IF t > 0
        PRINT "code", t
        IF t == 27 OR t == 113
            fini = 1
        END
    END
    SLEEP(0.05)
    tours = tours + 1
END
PRINT "termine"
"""

kuc.executer(PROGRAMME)
print("(mode de lecture :", {"brut": "touche seule", "ligne": "il faut appuyer sur Entree apres la touche",
                             "aucun": "aucune lecture possible ici", None: "aucune touche demandee"}[kuc._CLAVIER.mode] + ")")
