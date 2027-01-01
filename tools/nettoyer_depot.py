#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
"""
nettoyer_depot.py -- cherche les vieux fichiers inutiles de KuC et propose de les supprimer.

Lancer :   python nettoyer_depot.py                (cherche dans le dossier ou tu es et dans le dossier au-dessus)
           python nettoyer_depot.py /chemin/dossier  (cherche ailleurs)
           python nettoyer_depot.py --liste          (montre seulement, ne supprime jamais)

Fichiers cherches : kuc_restrict.py (une vieille copie de la v2.34.3, jamais utilisee) et ses copies compilees
(__pycache__/kuc_restrict*.pyc). Rien n'est supprime sans ta reponse « o » (oui) apres avoir vu la liste exacte.
"""
import os
import sys

CIBLES = ('kuc_restrict.py',)
PROFONDEUR_MAX = 5


def chercher(racines, profondeur_max=PROFONDEUR_MAX):
    trouves = []
    vus = set()
    for racine in racines:
        racine = os.path.abspath(racine)
        if not os.path.isdir(racine):
            continue
        base_niveau = racine.rstrip(os.sep).count(os.sep)
        for dossier, sous, fichiers in os.walk(racine):
            if dossier.count(os.sep) - base_niveau >= profondeur_max:
                sous[:] = []
            sous[:] = [d for d in sous if not d.startswith('.')]
            for f in fichiers:
                chemin = os.path.join(dossier, f)
                est_cible = f in CIBLES or (f.startswith('kuc_restrict') and f.endswith('.pyc'))
                if est_cible and chemin not in vus:
                    vus.add(chemin)
                    trouves.append(chemin)
    return sorted(trouves)


def principal(argv, lire=input, ecrire=print):
    liste_seule = '--liste' in argv
    dossiers = [a for a in argv if not a.startswith('--')]
    racines = dossiers or [os.getcwd(), os.path.dirname(os.getcwd())]
    trouves = chercher(racines)
    if not trouves:
        ecrire("Rien a nettoyer : kuc_restrict.py n'est pas dans " + ", ".join(racines) + ".")
        return 0
    ecrire("J'ai trouve :")
    for c in trouves:
        try:
            ecrire(f"  {c}   ({os.path.getsize(c)} octets)")
        except OSError:
            ecrire(f"  {c}")
    if liste_seule:
        ecrire("(--liste : rien n'est supprime)")
        return 0
    reponse = lire("Supprimer ces fichiers ? (o = oui, autre chose = non) : ").strip().lower()
    if reponse not in ('o', 'oui'):
        ecrire("D'accord, je n'ai rien supprime.")
        return 0
    echecs = 0
    for c in trouves:
        try:
            os.remove(c)
            ecrire(f"  supprime : {c}")
        except OSError as e:
            echecs += 1
            ecrire(f"  impossible : {c} ({e.strerror})")
    return 1 if echecs else 0


if __name__ == '__main__':
    sys.exit(principal(sys.argv[1:]))
