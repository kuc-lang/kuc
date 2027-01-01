# jouer_un_son.py (v2.34.24) : joue accord.wav (ou un autre WAV) avec KuC.
# PYDROID3 : lance ce fichier avec le bouton ▶ de l'editeur (PAS dans le Terminal) ; la ligne « import pygame » ci-dessous est
# VOLONTAIRE : Pydroid3 la cherche pour donner acces au son. (Teste sur un Tecno Camon 19 : le son joue.)
# PC / Linux / Mac : python jouer_un_son.py marche avec les lecteurs habituels. Si rien ne joue, le WAV reste ecrit : ouvre-le avec ton lecteur.
import os
import sys

try:
    import pygame      # noqa : voulu, voir plus haut
except ImportError:
    pass

NOM = "accord.wav"      # pour un autre son, change ce nom

ici = os.path.dirname(os.path.abspath(__file__))
os.chdir(ici)
sys.path.insert(0, ici)
import kuc

if not os.path.exists(NOM):
    import math
    kuc.ecrire_wav(NOM, [0.4 * math.sin(2 * math.pi * 440 * i / 8000) for i in range(8000)], 8000)
    print(NOM, "n'existait pas : j'ai ecrit un la de 1 seconde")
try:
    print("je joue", NOM, "...")
    print("fini, joue avec :", kuc.jouer(NOM))
except kuc.ErreurKuc as e:
    print(e)
