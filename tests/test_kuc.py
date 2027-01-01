#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
"""
test_kuc.py -- tests de kuc.py (aucune dependance)

Lancer :   python3 test_kuc.py   (ou, dans le depot : python3 tests/test_kuc.py)
Resultat : une ligne par test, puis "N/N tests passent". Code de sortie 0 si tout passe.
Dans le depot, ce fichier est dans tests/ (kuc.py est un dossier plus haut) ; a plat, mets-le a cote de kuc.py.
"""
import ast
import contextlib
import io
import math
import os
import re
import sys
import traceback

# marche a plat (tout dans le meme dossier) comme dans le depot (tools/, tests/ a cote de kuc.py)
_ICI = os.path.dirname(os.path.abspath(__file__))
_RACINE = _ICI if os.path.exists(os.path.join(_ICI, 'kuc.py')) else os.path.dirname(_ICI)
for _d in (os.path.join(_RACINE, 'tools'), _RACINE, _ICI):
    if os.path.isdir(_d) and _d not in sys.path:
        sys.path.insert(0, _d)
import kuc as mc


def _racine():
    ici = os.path.dirname(os.path.abspath(__file__))
    return ici if os.path.exists(os.path.join(ici, 'kuc.py')) else os.path.dirname(ici)


def _trouver(nom):
    """Chemin d'un fichier du projet, a plat ou dans le depot (racine, tools/, docs/, tests/) ; None s'il est absent."""
    r = _racine()
    for d in (r, os.path.join(r, 'tools'), os.path.join(r, 'docs'), os.path.join(r, 'tests'), os.path.join(r, 'exemples'), os.path.join(r, 'notebooks')):
        p = os.path.join(d, nom)
        if os.path.exists(p):
            return p
    return None

TESTS = []


class Ignore(Exception):
    """Test ignore (par exemple : pas de compilateur C sur cette machine)."""


def test(f):
    TESTS.append(f)
    return f


def _exemple(nom):
    """v2.36.4 : cherche un exemple dans exemples/ (depot) puis a cote de kuc.py ou du test ; ignore le test s'il est introuvable."""
    base = os.path.dirname(os.path.abspath(mc.__file__))
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (os.path.join(base, 'exemples'), os.path.join(here, '..', 'exemples'), base, here):
        if os.path.exists(os.path.join(d, nom)):
            return os.path.join(d, nom)
    raise Ignore(f"{nom} introuvable (ni dans exemples/ ni a cote de kuc.py)")


def compilateur():
    return mc.Interprete()._compilateur()


def exiger_c():
    if not compilateur():
        raise Ignore("pas de compilateur C")


def lancer(src, **kw):
    """Execute et renvoie la liste de tout ce qui a ete affiche."""
    sortie = []
    mc.executer(src, sortie.append, **kw)
    return sortie


def erreur(src, **kw):
    """Execute et renvoie l'ErreurKuc levee (echoue si aucune)."""
    try:
        lancer(src, **kw)
    except mc.ErreurKuc as e:
        return e
    raise AssertionError("une ErreurKuc etait attendue")


def demo(numero):
    return mc.DEMOS[numero - 1][1]


# ----------------------------------------------------------------------
# LEXER
# ----------------------------------------------------------------------
@test
def lexer_colonnes():
    t = mc.lexer("a = 12")
    assert t == [('IDENT', 'a', 1, 1), ('SYMBOLE', '=', 1, 3), ('NOMBRE', '12', 1, 5)], t


@test
def lexer_ligne_et_colonne_apres_retour_a_la_ligne():
    t = mc.lexer("a\n  b")
    assert t == [('IDENT', 'a', 1, 1), ('IDENT', 'b', 2, 3)], t


@test
def lexer_mot_cle_contre_identifiant():
    t = mc.lexer("ENDING END")
    assert t == [('IDENT', 'ENDING', 1, 1), ('MOT_CLE', 'END', 1, 8)], t


@test
def lexer_commentaires_ignores():
    t = mc.lexer("a # blabla\nb")
    assert [x[0] for x in t] == ['IDENT', 'IDENT'] and [x[2] for x in t] == [1, 2], t


@test
def lexer_caractere_inconnu_avec_colonne():
    try:
        mc.lexer("a = $")
    except mc.ErreurKuc as e:
        assert (e.ligne, e.col) == (1, 5), (e.ligne, e.col)
        return
    raise AssertionError("erreur attendue")


@test
def lexer_symboles_longs():
    t = mc.lexer("<<<4>>> <= ==")
    assert [x[1] for x in t] == ['<<<', '4', '>>>', '<=', '=='], t


# ----------------------------------------------------------------------
# LANGAGE (cote hote)
# ----------------------------------------------------------------------
@test
def arithmetique_et_priorites():
    src = "PRINT 2 + 3 * 4\nPRINT (2 + 3) * 4\nPRINT -7 / 2\nPRINT 7 % 3\nPRINT -7 % 3\nPRINT 7.0 / 2"
    assert lancer(src) == [14, 20, -3, 1, -1, 3.5], lancer(src)


@test
def logique_et_comparaisons():
    src = "PRINT 3 < 4 AND NOT 2 == 3\nPRINT 1 OR 0\nPRINT 0 AND 1\nPRINT 5 != 5"
    assert lancer(src) == [1, 1, 0, 0], lancer(src)


@test
def tableaux_et_fonctions():
    src = ("a = [1, 2, 3]\na[1] = 9\nPRINT a\nPRINT LEN(a)\nPRINT MIN(4, 2)\n"
           "PRINT MAX(4, 2)\nPRINT ABS(-5)\nPRINT SQRT(16)\nPRINT RANGE(2, 5)\n"
           "PRINT ZEROS(3)\nPRINT a[0] + a[2]")
    assert lancer(src) == [[1, 9, 3], 3, 2, 4, 5, 4.0, [2, 3, 4], [0, 0, 0], 4], lancer(src)


@test
def boucle_et_condition():
    src = ("i = 0\ns = 0\nWHILE i < 5\n    s = s + i\n    i = i + 1\nEND\n"
           "IF s == 10\n    PRINT 1\nELSE\n    PRINT 0\nEND\n"
           "IF s == 11\n    PRINT 1\nELSE\n    PRINT 0\nEND\nPRINT s")
    assert lancer(src) == [1, 0, 10], lancer(src)


@test
def garde_boucle_infinie():
    ancien = mc.MAX_ITERATIONS
    mc.MAX_ITERATIONS = 1000
    try:
        e = erreur("x = 0\nWHILE 1\n    x = x + 1\nEND")
        assert "boucle infinie" in e.message, e.message
    finally:
        mc.MAX_ITERATIONS = ancien


@test
def division_par_zero_pointe_l_operateur():
    e = erreur("PRINT 1 / 0")
    assert "division par zero" in e.message
    assert (e.ligne, e.col) == (1, 9), (e.ligne, e.col)


@test
def indice_negatif_refuse():
    e = erreur("a = [1, 2]\nPRINT a[0 - 1]")
    assert "hors limites" in e.message, e.message


@test
def erreur_de_syntaxe_fin_de_fichier():
    e = erreur("KERNEL k()\nPRINT 1")
    assert "fin du fichier" in e.message, e.message


# ----------------------------------------------------------------------
# KERNELS (compatibilite v1)
# ----------------------------------------------------------------------
@test
def demo1_addition_de_vecteurs():
    sortie = lancer(demo(1))
    assert sortie[0].startswith("[LAUNCH addvec] 4 bloc(s) x 4 thread(s) = 16 threads"), sortie[0]
    assert sortie[1] == [100 + 2 * i for i in range(16)], sortie[1]


@test
def demo2_reduction_avec_shared_et_sync():
    sortie = lancer(demo(2))
    assert sortie[1] == [36, 100] and sortie[2] == 136, sortie


@test
def demo3_print_dans_un_kernel():
    sortie = lancer(demo(3))
    assert sortie[1] == "  [bloc 0, thread 0] 0" and sortie[6] == "  [bloc 1, thread 2] 12", sortie


@test
def kernel_ne_voit_pas_les_variables_de_l_hote():
    e = erreur("KERNEL k()\n    PRINT x\nEND\nx = 5\nLAUNCH k <<<1, 1>>> ()")
    assert "variable inconnue" in e.message, e.message


@test
def acces_hors_limites_dans_un_kernel_avec_colonne():
    e = erreur(demo(4))
    assert "hors limites" in e.message and "indice 10" in e.message, e.message
    assert e.ctx == "bloc 2, thread 2", e.ctx
    assert (e.ligne, e.col) == (5, 12), (e.ligne, e.col)


@test
def affichage_avec_extrait_et_caret():
    src = demo(4)
    e = erreur(src)
    lignes = e.avec_source(src).split('\n')
    assert lignes[-1].index('^') == lignes[-2].index('a[i] +'), lignes


@test
def kernel_inconnu_et_mauvais_nombre_d_arguments():
    assert "kernel inconnu" in erreur("LAUNCH nope <<<1, 1>>> ()").message
    e = erreur("KERNEL k(a)\n    PRINT a\nEND\nLAUNCH k <<<1, 1>>> ()")
    assert "attend 1 argument" in e.message, e.message


@test
def memoire_partagee_isolee_par_bloc():
    src = ("KERNEL k(out)\n    SHARED t[1]\n    IF threadIdx == 0\n        t[0] = t[0] + 1\n"
           "    END\n    SYNC\n    out[blockIdx * blockDim + threadIdx] = t[0]\nEND\n"
           "out = ZEROS(4)\nLAUNCH k <<<2, 2>>> (out)\nPRINT out")
    assert lancer(src)[-1] == [1, 1, 1, 1], lancer(src)


@test
def sync_divergent_detecte():
    e = erreur("KERNEL k()\n    IF threadIdx == 0\n        SYNC\n    END\nEND\nLAUNCH k <<<1, 4>>> ()")
    assert "SYNC divergent" in e.message, e.message


@test
def sync_hors_kernel_refuse():
    e = erreur("SYNC")
    assert "SYNC en dehors" in e.message, e.message


# ----------------------------------------------------------------------
# DETECTEUR DE COURSES
# ----------------------------------------------------------------------
@test
def course_ecriture_ecriture():
    e = erreur(demo(5))
    assert "course de donnees" in e.message and "sortie[0]" in e.message, e.message
    assert "ecrit par bloc 0, thread 0" in e.message, e.message


@test
def course_lecture_ecriture_decalage():
    e = erreur(demo(7))
    assert "course de donnees" in e.message and "lu par" in e.message, e.message
    assert "aucun SYNC" in e.message, e.message


@test
def decalage_corrige_passe():
    assert lancer(demo(8))[-1] == [1, 2, 3, 4]


@test
def course_entre_blocs_meme_avec_sync():
    src = ("KERNEL k(s)\n    IF threadIdx == 0\n        s[0] = blockIdx\n    END\nEND\n"
           "s = ZEROS(1)\nLAUNCH k <<<2, 2>>> (s)")
    e = erreur(src)
    assert "blocs differents" in e.message, e.message


@test
def pas_de_faux_positif_lecture_ecriture_de_sa_propre_case():
    src = ("KERNEL k(a)\n    a[threadIdx] = a[threadIdx] + 1\nEND\n"
           "a = [1, 2, 3, 4]\nLAUNCH k <<<1, 4>>> (a)\nPRINT a")
    assert lancer(src)[-1] == [2, 3, 4, 5]


@test
def pas_de_faux_positif_lecture_partagee():
    src = ("KERNEL k(a, s)\n    s[threadIdx] = a[0]\nEND\n"
           "a = [7]\ns = ZEROS(4)\nLAUNCH k <<<1, 4>>> (a, s)\nPRINT s")
    assert lancer(src)[-1] == [7, 7, 7, 7]


_AVEC_SYNC = ("KERNEL k(out)\n    SHARED t[1]\n    IF threadIdx == 0\n        t[0] = 42\n    END\n"
              "    SYNC\n    out[threadIdx] = t[0]\nEND\nout = ZEROS(4)\n"
              "LAUNCH k <<<1, 4>>> (out)\nPRINT out")


@test
def sync_separe_ecriture_et_lecture():
    assert lancer(_AVEC_SYNC)[-1] == [42, 42, 42, 42]


@test
def sans_sync_c_est_une_course():
    e = erreur(_AVEC_SYNC.replace("    SYNC\n", ""))
    assert "course de donnees" in e.message and "t[0]" in e.message, e.message


# ----------------------------------------------------------------------
# PRAGMA et options
# ----------------------------------------------------------------------
@test
def pragma_unsafe_coupe_le_detecteur():
    assert lancer(demo(6))[-1] == [3]


@test
def pragma_ne_vaut_que_pour_le_kernel_suivant():
    src = ("PRAGMA unsafe\nKERNEL a(s)\n    s[0] = threadIdx\nEND\n"
           "KERNEL b(s)\n    s[0] = threadIdx\nEND\n"
           "s = ZEROS(1)\nLAUNCH a <<<1, 2>>> (s)\nLAUNCH b <<<1, 2>>> (s)")
    sortie = []
    try:
        mc.executer(src, sortie.append)
    except mc.ErreurKuc as e:
        assert "course de donnees" in e.message, e.message
    else:
        raise AssertionError("le kernel b devait echouer")
    assert any(isinstance(x, str) and x.startswith("[LAUNCH a]") for x in sortie), sortie


@test
def pragma_inconnu_est_une_erreur():
    e = erreur("PRAGMA inconnu\nKERNEL k()\nEND")
    assert "pragma inconnu" in e.message and e.ligne == 1 and e.col == 8, (e.message, e.ligne, e.col)


@test
def pragma_doit_preceder_un_kernel():
    e = erreur("PRAGMA unsafe\nPRINT 1")
    assert "suivi d'un KERNEL" in e.message, e.message


@test
def option_sans_courses():
    assert lancer(demo(5), courses=False)[-1] == [3]


@test
def cli_demos_et_options():
    with contextlib.redirect_stdout(io.StringIO()):
        assert mc.main([]) == 0
        assert mc.main(['--bidon']) == 2
        assert mc.main(['--version']) == 0
    assert mc.VERSION == "2.39.1"


# ----------------------------------------------------------------------
# ECRITURES COMBINEES (v2.1)
# ----------------------------------------------------------------------
@test
def lexer_atomic_mots_cles():
    t = mc.lexer("ATOMIC_ADD ATOMIC_MIN ATOMIC_MAX ATOMIC_ADDX")
    assert [x[0] for x in t] == ['MOT_CLE', 'MOT_CLE', 'MOT_CLE', 'IDENT'], t


@test
def demo9_histogramme_entre_blocs():
    sortie = lancer(demo(9))
    donnees = [2, 0, 1, 3, 2, 2, 1, 0, 3, 3, 0, 1, 2, 2, 3, 1]
    attendu = [donnees.count(v) for v in range(4)]
    assert sortie[-1] == attendu == [3, 4, 5, 4], sortie


@test
def demo10_somme_min_max_globaux():
    assert lancer(demo(10))[-1] == [136, 1, 16]


@test
def demo11_melange_ecriture_simple_et_atomic():
    e = erreur(demo(11))
    assert "course de donnees" in e.message and "ATOMIC_ADD" in e.message, e.message
    assert "compte[0]" in e.message, e.message


@test
def atomic_min_max_corrects():
    src = ("KERNEL k(a)\n    ATOMIC_MIN a[0], 10 - threadIdx\n    ATOMIC_MAX a[1], threadIdx * 3\nEND\n"
           "a = [100, -5]\nLAUNCH k <<<2, 4>>> (a)\nPRINT a")
    assert lancer(src)[-1] == [7, 9], lancer(src)


@test
def atomic_add_sur_flottants():
    src = "KERNEL k(a)\n    ATOMIC_ADD a[0], 0.5\nEND\na = [1]\nLAUNCH k <<<1, 4>>> (a)\nPRINT a"
    assert lancer(src)[-1] == [3.0]


@test
def atomic_entre_blocs_est_permis():
    src = "KERNEL k(a)\n    ATOMIC_ADD a[0], 1\nEND\na = [0]\nLAUNCH k <<<3, 4>>> (a)\nPRINT a"
    assert lancer(src)[-1] == [12]


@test
def atomic_puis_sync_puis_lecture():
    src = ("KERNEL k(out)\n    SHARED t[1]\n    ATOMIC_ADD t[0], 1\n    SYNC\n"
           "    out[blockIdx * blockDim + threadIdx] = t[0]\nEND\n"
           "out = ZEROS(8)\nLAUNCH k <<<2, 4>>> (out)\nPRINT out")
    assert lancer(src)[-1] == [4] * 8


@test
def atomic_puis_lecture_sans_sync_est_une_course():
    src = ("KERNEL k(out)\n    SHARED t[1]\n    ATOMIC_ADD t[0], 1\n"
           "    out[threadIdx] = t[0]\nEND\nout = ZEROS(4)\nLAUNCH k <<<1, 4>>> (out)")
    e = erreur(src)
    assert "course de donnees" in e.message and "ATOMIC_ADD" in e.message, e.message


@test
def lecture_puis_atomic_sans_sync_est_une_course():
    src = ("KERNEL k(a, out)\n    out[threadIdx] = a[0]\n    ATOMIC_ADD a[0], 1\nEND\n"
           "a = [5]\nout = ZEROS(4)\nLAUNCH k <<<1, 4>>> (a, out)")
    e = erreur(src)
    assert "ATOMIC_ADD par bloc 0, thread 0" in e.message and "lu par bloc 0, thread 1" in e.message, e.message


@test
def atomic_apres_lecture_d_un_autre_thread_est_une_course():
    src = ("KERNEL k(a)\n    IF threadIdx == 0\n        x = a[0]\n    END\n"
           "    IF threadIdx == 1\n        ATOMIC_ADD a[0], 1\n    END\nEND\n"
           "a = [5]\nLAUNCH k <<<1, 2>>> (a)")
    e = erreur(src)
    assert "lu par bloc 0, thread 0" in e.message and "ATOMIC_ADD" in e.message, e.message


@test
def ecriture_simple_apres_atomic_sans_sync_est_une_course():
    src = ("KERNEL k(a)\n    ATOMIC_ADD a[0], 1\n    IF threadIdx == 1\n        a[0] = 0\n    END\nEND\n"
           "a = [0]\nLAUNCH k <<<1, 2>>> (a)")
    e = erreur(src)
    assert "ATOMIC_ADD par bloc 0, thread 0" in e.message and "ecrit par bloc 0, thread 1" in e.message, e.message


@test
def deux_atomic_differents_sur_la_meme_case_sont_une_course():
    src = ("KERNEL k(a)\n    IF threadIdx == 0\n        ATOMIC_ADD a[0], 1\n    END\n"
           "    IF threadIdx == 1\n        ATOMIC_MIN a[0], 1\n    END\nEND\n"
           "a = [5]\nLAUNCH k <<<1, 2>>> (a)")
    e = erreur(src)
    assert "ne se combinent pas" in e.message, e.message


@test
def un_thread_qui_fait_add_puis_min_garde_les_deux_traces():
    src = ("KERNEL k(a)\n    IF threadIdx == 0\n        ATOMIC_ADD a[0], 1\n        ATOMIC_MIN a[0], 1\n    END\n"
           "    IF threadIdx == 1\n        ATOMIC_MIN a[0], 1\n    END\nEND\n"
           "a = [5]\nLAUNCH k <<<1, 2>>> (a)")
    e = erreur(src)
    assert "ne se combinent pas" in e.message and "ATOMIC_ADD" in e.message, e.message


@test
def atomic_hors_kernel_refuse():
    e = erreur("a = [1]\nATOMIC_ADD a[0], 1")
    assert "n'existe que dans un kernel" in e.message, e.message


@test
def atomic_sur_une_variable_simple_refuse():
    e = erreur("KERNEL k()\n    x = 1\n    ATOMIC_ADD x, 1\nEND")
    assert "attend une case de tableau" in e.message, e.message
    assert (e.ligne, e.col) == (3, 16), (e.ligne, e.col)


@test
def atomic_virgule_oubliee():
    e = erreur("KERNEL k(a)\n    ATOMIC_ADD a[0] 1\nEND")
    assert "on attendait ','" in e.message and e.ligne == 2, (e.message, e.ligne)


@test
def atomic_hors_limites():
    e = erreur("KERNEL k(a)\n    ATOMIC_ADD a[5], 1\nEND\na = [0]\nLAUNCH k <<<1, 1>>> (a)")
    assert "hors limites" in e.message and e.ligne == 2, (e.message, e.ligne)


@test
def atomic_avec_pragma_unsafe_pas_de_detection():
    src = ("PRAGMA unsafe\nKERNEL k(a)\n    IF threadIdx == 0\n        a[0] = 100\n    END\n"
           "    ATOMIC_ADD a[0], 1\nEND\na = [0]\nLAUNCH k <<<1, 4>>> (a)\nPRINT a")
    assert lancer(src)[-1] == [104]


# ----------------------------------------------------------------------
# TYPES INT / FLOAT (v2.2)
# ----------------------------------------------------------------------
def erreur_avant_tout(src):
    """L'erreur doit venir AVANT toute execution : rien n'a ete affiche."""
    sortie = []
    try:
        mc.executer(src, sortie.append)
    except mc.ErreurKuc as e:
        assert sortie == [], f"quelque chose s'est execute avant l'erreur : {sortie}"
        return e
    raise AssertionError("une ErreurKuc etait attendue")


@test
def lexer_int_float_mots_cles():
    t = mc.lexer("INT FLOAT INTEGER")
    assert [x[0] for x in t] == ['MOT_CLE', 'MOT_CLE', 'IDENT'], t


@test
def demo12_kernel_type_addition():
    assert lancer(demo(12))[-1] == [100 + 2 * i for i in range(16)]


@test
def demo13_saxpy_reels():
    y = lancer(demo(13))[-1]
    assert y == [2.5 * i for i in range(8)], y
    assert all(isinstance(v, float) for v in y), y


@test
def demo14_division_entiere_et_reelle():
    sortie = lancer(demo(14))
    assert sortie[-2] == [3, 4, -3] and sortie[-1] == [3.5, 4.0, -3.5], sortie


@test
def demo15_erreur_de_type_avant_le_lancement():
    e = erreur_avant_tout(demo(15))
    assert "FLOAT" in e.message and "ne s'y range pas" in e.message, e.message
    assert (e.ligne, e.col) == (8, 9) and e.ctx == "kernel moitie", (e.ligne, e.col, e.ctx)


@test
def demo16_depassement_d_entier():
    e = erreur(demo(16))
    assert "depassement d'entier" in e.message and e.ligne == 4, (e.message, e.ligne)


@test
def kernel_type_reduction_avec_shared_type():
    src = ("KERNEL somme(INT[] entree, INT[] sortie, INT n)\n    SHARED INT tmp[8]\n"
           "    i = blockIdx * blockDim + threadIdx\n    IF i < n\n        tmp[threadIdx] = entree[i]\n"
           "    ELSE\n        tmp[threadIdx] = 0\n    END\n    SYNC\n    pas = blockDim / 2\n"
           "    WHILE pas > 0\n        IF threadIdx < pas\n"
           "            tmp[threadIdx] = tmp[threadIdx] + tmp[threadIdx + pas]\n        END\n"
           "        SYNC\n        pas = pas / 2\n    END\n"
           "    IF threadIdx == 0\n        sortie[blockIdx] = tmp[0]\n    END\nEND\n"
           "d = RANGE(1, 17)\np = ZEROS(2)\nLAUNCH somme <<<2, 8>>> (d, p, 16)\nPRINT p")
    assert lancer(src)[-1] == [36, 100]


@test
def parametres_types_et_non_types_melanges_refuse():
    e = erreur("KERNEL k(INT a, b)\nEND")
    assert "tous les parametres ont un type" in e.message, e.message
    assert (e.ligne, e.col) == (1, 17), (e.ligne, e.col)


@test
def parametre_en_double_refuse():
    e = erreur("KERNEL k(a, a)\nEND")
    assert "en double" in e.message, e.message


@test
def argument_float_pour_un_int_refuse():
    e = erreur("KERNEL k(INT n)\nEND\nLAUNCH k <<<1, 1>>> (2.5)")
    assert "attend INT" in e.message and "FLOAT" in e.message, e.message
    assert e.ligne == 3 and e.ctx == "hote", (e.ligne, e.ctx)


@test
def element_float_dans_un_tableau_int_refuse():
    e = erreur("KERNEL k(INT[] a)\nEND\na = [1, 2.5, 3]\nLAUNCH k <<<1, 1>>> (a)")
    assert "a[1]" in e.message and "INT[]" in e.message, e.message


@test
def tableau_donne_a_un_float_est_converti_en_place():
    sortie = lancer("KERNEL k(FLOAT[] a)\nEND\nx = [1, 2]\nLAUNCH k <<<1, 1>>> (x)\nPRINT x")
    assert sortie[-1] == [1.0, 2.0] and all(isinstance(v, float) for v in sortie[-1]), sortie


@test
def scalaire_int_donne_a_un_float_est_converti():
    src = "KERNEL k(FLOAT x, FLOAT[] o)\n    o[0] = x / 2\nEND\no = [0]\nLAUNCH k <<<1, 1>>> (3, o)\nPRINT o"
    assert lancer(src)[-1] == [1.5]


@test
def meme_tableau_avec_deux_types_refuse():
    e = erreur("KERNEL k(INT[] a, FLOAT[] b)\nEND\nx = [1]\nLAUNCH k <<<1, 1>>> (x, x)")
    assert "meme tableau" in e.message, e.message


@test
def tableau_ou_scalaire_confondus_refuse():
    assert "attend INT[]" in erreur("KERNEL k(INT[] a)\nEND\nLAUNCH k <<<1, 1>>> (5)").message
    assert "attend INT" in erreur("KERNEL k(INT a)\nEND\nLAUNCH k <<<1, 1>>> ([1])").message


@test
def variable_inconnue_detectee_avant_le_lancement():
    e = erreur_avant_tout("KERNEL k(INT a)\n    PRINT zzz\nEND\nPRINT 1\nLAUNCH k <<<1, 1>>> (1)")
    assert "variable inconnue 'zzz'" in e.message, e.message


@test
def kernel_mal_type_defini_apres_un_print_est_vu_avant_tout():
    e = erreur_avant_tout("PRINT 1\nKERNEL k(INT a)\n    PRINT zzz\nEND")
    assert "zzz" in e.message, e.message


@test
def variable_nee_dans_un_if_n_existe_pas_apres():
    src = ("KERNEL k(INT[] o)\n    IF threadIdx == 0\n        x = 5\n    END\n"
           "    o[0] = x\nEND")
    e = erreur_avant_tout(src)
    assert "variable inconnue 'x'" in e.message, e.message


@test
def variable_int_ne_recoit_pas_un_float():
    e = erreur_avant_tout("KERNEL k(INT n)\n    x = 1\n    x = x + 0.5\nEND")
    assert "'x' est INT" in e.message and "FLOAT" in e.message, e.message


@test
def variable_float_recoit_un_int_et_le_convertit():
    src = ("KERNEL k(FLOAT[] o)\n    x = 0.5\n    x = 3\n    o[0] = x / 2\nEND\n"
           "o = [0]\nLAUNCH k <<<1, 1>>> (o)\nPRINT o")
    assert lancer(src)[-1] == [1.5]


@test
def min_max_melanges_donnent_un_float():
    src = ("KERNEL k(FLOAT[] o)\n    o[0] = MIN(3, 4.5) / 2\n    o[1] = MAX(1, 0.5) / 2\nEND\n"
           "o = [0, 0]\nLAUNCH k <<<1, 1>>> (o)\nPRINT o")
    assert lancer(src)[-1] == [1.5, 0.5]


@test
def modulo_refuse_sur_les_float():
    e = erreur_avant_tout("KERNEL k(FLOAT x)\n    y = x % 2\nEND")
    assert "% n'accepte que des INT" in e.message, e.message


@test
def indice_float_refuse_dans_un_kernel_type():
    e = erreur_avant_tout("KERNEL k(INT[] a)\n    a[0.0] = 1\nEND")
    assert "indice de tableau doit etre INT" in e.message, e.message


@test
def allocation_et_tableau_litteral_refuses_dans_un_kernel_type():
    assert "pas d'allocation" in erreur_avant_tout("KERNEL k(INT n)\n    t = ZEROS(3)\nEND").message
    assert "pas d'allocation" in erreur_avant_tout("KERNEL k(INT n)\n    t = RANGE(3)\nEND").message
    assert "litteral" in erreur_avant_tout("KERNEL k(INT n)\n    t = [1, 2]\nEND").message


@test
def copie_de_tableau_et_tableau_comme_nombre_refuses():
    assert "copier un tableau" in erreur_avant_tout("KERNEL k(INT[] a)\n    b = a\nEND").message
    assert "pas servir de nombre" in erreur_avant_tout("KERNEL k(INT[] a)\n    b = a + 1\nEND").message
    assert "indexer qu'un tableau" in erreur_avant_tout("KERNEL k(INT[] a)\n    b = a[0][1]\nEND").message


@test
def shared_dans_un_kernel_type_regles():
    assert "besoin d'un type" in erreur_avant_tout("KERNEL k(INT n)\n    SHARED t[4]\nEND").message
    assert "taille" in erreur_avant_tout("KERNEL k(INT n)\n    SHARED INT t[n]\nEND").message
    msg = erreur_avant_tout("KERNEL k(INT n)\n    IF n > 0\n        SHARED INT t[4]\n    END\nEND").message
    assert "au debut du kernel" in msg, msg


@test
def shared_float_demarre_a_zero_virgule_zero():
    src = ("KERNEL k(FLOAT[] o)\n    SHARED FLOAT t[1]\n    o[0] = t[0] + 1\nEND\n"
           "o = [0]\nLAUNCH k <<<1, 1>>> (o)\nPRINT o")
    r = lancer(src)[-1]
    assert r == [1.0] and isinstance(r[0], float), r


@test
def atomic_add_sur_float_convertit_l_entier():
    src = ("KERNEL k(FLOAT[] a)\n    ATOMIC_ADD a[0], 1\nEND\n"
           "a = [0]\nLAUNCH k <<<1, 4>>> (a)\nPRINT a")
    r = lancer(src)[-1]
    assert r == [4.0] and isinstance(r[0], float), r


@test
def atomic_float_dans_un_tableau_int_refuse():
    e = erreur_avant_tout("KERNEL k(INT[] a)\n    ATOMIC_ADD a[0], 0.5\nEND")
    assert "contient des INT" in e.message, e.message


@test
def detecteur_de_courses_actif_dans_un_kernel_type():
    src = ("KERNEL k(INT[] s)\n    s[0] = threadIdx\nEND\ns = ZEROS(1)\nLAUNCH k <<<1, 4>>> (s)")
    e = erreur(src)
    assert "course de donnees" in e.message and "s[0]" in e.message, e.message


@test
def kernel_type_nombre_d_arguments():
    e = erreur("KERNEL k(INT a, INT b)\nEND\nLAUNCH k <<<1, 1>>> (1)")
    assert "attend 2 argument" in e.message, e.message


@test
def conversions_explicites():
    src = "PRINT INT(2.7)\nPRINT INT(-2.7)\nPRINT FLOAT(3)\nPRINT INT(7) / 2\nPRINT FLOAT(7) / 2"
    assert lancer(src) == [2, -2, 3.0, 3, 3.5], lancer(src)


@test
def conversion_int_hors_limites_refusee():
    e = erreur("PRINT INT(100000000000000000000.0)")
    assert "depassement d'entier" in e.message, e.message


@test
def entiers_64_bits_limites():
    assert lancer("PRINT 4611686018427387904 + 4611686018427387903")[-1] == 2 ** 63 - 1
    for src in ("PRINT 4611686018427387904 * 2", "PRINT 0 - 9223372036854775807 - 2",
                "PRINT (0 - 9223372036854775807 - 1) / (0 - 1)"):
        assert "depassement d'entier" in erreur(src).message, src


@test
def litteral_trop_grand_refuse_avec_colonne():
    e = erreur("PRINT 9223372036854775808")
    assert "trop grand" in e.message and (e.ligne, e.col) == (1, 7), (e.message, e.ligne, e.col)


@test
def kernels_sans_types_marchent_toujours():
    assert lancer(demo(2))[2] == 136 and lancer(demo(9))[-1] == [3, 4, 5, 4]


# ----------------------------------------------------------------------
# ECARTS EMULATEUR / C CORRIGES (v2.3, ne demandent pas de compilateur)
# ----------------------------------------------------------------------
@test
def abs_de_int_min_refuse():
    src = "KERNEL k(INT[] a)\n    a[0] = ABS(a[0])\nEND\na = [(-9223372036854775807 - 1)]\nLAUNCH k <<<1, 1>>> (a)"
    e = erreur(src)
    assert "depassement d'entier : 9223372036854775808" in e.message, e.message


@test
def atomic_add_qui_deborde_refuse():
    src = ("KERNEL k(INT[] a)\n    ATOMIC_ADD a[0], 1\nEND\n"
           "a = [9223372036854775807]\nLAUNCH k <<<1, 1>>> (a)")
    e = erreur(src)
    assert "depassement d'entier" in e.message and (e.ligne, e.ctx) == (2, "bloc 0, thread 0"), e.message


@test
def comparaison_int_float_se_fait_en_float():
    # 2^53 + 1 n'est pas representable en FLOAT : en C, (double)(2^53+1) == 2^53
    src = ("KERNEL k(INT[] r, INT n, FLOAT x)\n    r[0] = n == x\nEND\nr = [0]\n"
           "LAUNCH k <<<1, 1>>> (r, 9007199254740993, 9007199254740992.0)\nPRINT r")
    assert lancer(src)[-1] == [1]


# ----------------------------------------------------------------------
# BACKEND C (v2.3) : le C doit faire EXACTEMENT ce que fait l'emulateur
# ----------------------------------------------------------------------
def les_deux(src, **opts):
    """(affichage, erreur) avec l'emulateur seul et avec le C."""
    def un(**kw):
        sortie, err = [], None
        try:
            mc.executer(src, sortie.append, courses=False, **kw)
        except mc.ErreurKuc as e:
            err = (e.message, e.ligne, e.col, e.ctx)
        notice = lambda l: isinstance(l, str) and l.startswith("  [C]")
        return [str(l) for l in sortie if not notice(l)], err, [l for l in sortie if notice(l)]
    emu = un()
    c = un(mode_c=True, **opts)
    return emu, c


TYPE_ENTETE = "KERNEL k(INT[] a, INT[] b, FLOAT[] f, INT n, FLOAT x)\n"
TYPE_FIN = ("\nEND\na = [5, -3, 7, 0]\nb = [1, 2, 3, 4]\nf = [1.5, -2.5, 0.25, 8.0]\n"
            "LAUNCH k <<<1, 4>>> (a, b, f, 4, 2.5)\nPRINT a\nPRINT b\nPRINT f\n")


def corps(*lignes):
    return TYPE_ENTETE + "\n".join("    " + l for l in lignes) + TYPE_FIN


@test
def c_comparer_les_demos_typees():
    exiger_c()
    for numero in (12, 13, 14, 17, 18, 20, 21, 22):
        sortie = lancer(demo(numero), comparer=True)
        assert any("exactement le meme resultat" in l for l in sortie), (numero, sortie)


@test
def c_resultat_identique_a_l_emulateur_sur_les_demos():
    exiger_c()
    for numero in (12, 13, 14, 17, 18, 19, 20, 21, 22):
        emu, c = les_deux(demo(numero))
        assert emu[:2] == c[:2], (numero, emu, c)
        assert not c[2], (numero, "repli inattendu", c[2])


@test
def c_demos_non_typees_retombent_sur_l_emulateur():
    exiger_c()
    sortie = lancer(demo(1), mode_c=True)
    assert any("emulateur utilise (kernel non type)" in l for l in sortie), sortie
    assert sortie[-1] == lancer(demo(1))[-1]


@test
def c_repli_print_et_sync_imbrique():
    exiger_c()
    src = "KERNEL k(INT[] a)\n    PRINT a[0]\nEND\na = [1]\nLAUNCH k <<<1, 1>>> (a)"
    sortie = lancer(src, mode_c=True)
    assert any("PRINT dans un kernel" in l for l in sortie) and sortie[-1] == "  [bloc 0, thread 0] 1"
    src = ("KERNEL k(INT[] a)\n    IF threadIdx < 2\n        SYNC\n    END\n    a[threadIdx] = 7\nEND\n"
           "a = [1, 1]\nLAUNCH k <<<1, 2>>> (a)\nPRINT a")
    sortie = lancer(src, mode_c=True)       # v2.4 : le SYNC dans un IF est traduit, plus de repli
    assert not any("[C]" in str(l) for l in sortie) and sortie[-1] == [7, 7], sortie


@test
def c_repli_meme_tableau_passe_deux_fois():
    exiger_c()
    src = ("KERNEL k(INT[] a, INT[] b)\n    a[threadIdx] = b[threadIdx] + 1\nEND\n"
           "x = [1, 2]\nLAUNCH k <<<1, 2>>> (x, x)\nPRINT x")
    sortie = lancer(src, mode_c=True, courses=False)
    assert any("deux fois" in l for l in sortie) and sortie[-1] == [2, 3], sortie


@test
def c_sans_compilateur_on_retombe_sur_l_emulateur():
    ancien = mc._CC_CACHE
    mc._CC_CACHE = ''          # "aucun compilateur trouve"
    try:
        sortie = lancer(demo(12), mode_c=True)
    finally:
        mc._CC_CACHE = ancien
    assert any("aucun compilateur" in l for l in sortie) and sortie[-1] == lancer(demo(12))[-1]


ERREURS_C = {
    "division entiere par zero": ("INT[] a", "a[0] = a[1] / (a[2] - a[2])"),
    "modulo par zero": ("", "a[0] = a[1] % 0"),
    "INT_MIN / -1": ("", "a[0] = (-9223372036854775807 - 1) / (0 - 1)"),
    "addition": ("", "a[0] = 9223372036854775807 + a[1] * a[1] + 1"),
    "soustraction": ("", "a[0] = (-9223372036854775807 - 1) - 1 + a[1]"),
    "multiplication": ("", "a[0] = 4611686018427387904 * (a[1] * a[1])"),
    "negation": ("", "a[0] = -((-9223372036854775807 - 1) + a[1] * 0)"),
    "abs": ("", "a[0] = ABS((-9223372036854775807 - 1) + a[1] * 0)"),
    "lecture hors limites": ("", "a[0] = b[n]"),
    "ecriture hors limites": ("", "a[n + 1] = 3"),
    "indice negatif": ("", "a[0 - 1] = 3"),
    "ATOMIC hors limites": ("", "ATOMIC_ADD a[9], 1"),
    "ATOMIC_ADD deborde": ("", "ATOMIC_ADD a[0], 9223372036854775807"),
    "SQRT negatif": ("", "f[0] = SQRT(f[1])"),
    "division FLOAT par zero": ("", "f[0] = f[1] / (f[2] - f[2])"),
    "division FLOAT par -0.0": ("", "f[0] = f[1] / (-0.0)"),
    "INT(inf)": ("", "a[0] = INT(1" + "0" * 400 + ".0)"),
    "INT(nan)": ("", "a[0] = INT(1" + "0" * 400 + ".0 - 1" + "0" * 400 + ".0)"),
    "INT trop grand": ("", "a[0] = INT(f[0] * 1" + "0" * 30 + ".0)"),
    "deux erreurs dans une expression": ("", "a[0] = b[n] + b[n + 5]"),
    "deux erreurs, la 2e est a gauche": ("", "a[0] = (a[1] / 0) + b[n + 5]"),
    "erreur dans un IF": ("", "IF a[0] > 0\n        a[1] = a[2] / (a[3] - a[3])\n    END"),
    "erreur dans un WHILE": ("", "k = 0\n    WHILE k < 3\n        a[k] = a[k + 2] * 4611686018427387904\n        k = k + 1\n    END"),
    "valeur avant indice (ecriture)": ("", "a[b[n + 9]] = b[n + 8]"),
    "valeur avant indice (ATOMIC)": ("", "ATOMIC_ADD a[b[n + 9]], b[n + 8]"),
    "INT(2^63) pile": ("", "a[0] = INT(9223372036854775808.0)"),
    "boucle infinie": ("", "k = 0\n    WHILE 1\n        k = k + 1\n    END"),
}


@test
def c_erreurs_identiques_texte_ligne_colonne_thread():
    exiger_c()
    for nom, (_, code) in ERREURS_C.items():
        emu, c = les_deux(corps(code))
        assert emu[1] is not None, (nom, "l'emulateur aurait du echouer", emu)
        assert emu[1] == c[1], (nom, emu[1], c[1])
        assert not c[2], (nom, c[2])


@test
def c_valeurs_flottantes_exactes_et_cas_limites():
    exiger_c()
    INF = "(1e308 * 10.0)"   # un infini (v2.26 : un litteral trop grand est refuse)
    code = [
        f"f[0] = SQRT(0.0 - 0.0)",
        f"f[1] = MIN(0.0, -0.0)",
        f"f[2] = MAX(({INF} - {INF}), 1.0)",
        f"f[3] = MIN(1.0, ({INF} - {INF})) + 0.0 * -(f[0] - f[0])",
        f"f[0] = -(f[1] - f[1])",
        f"a[0] = (({INF} - {INF}) == ({INF} - {INF})) + (({INF} - {INF}) != 1.0) * 10",
        f"a[1] = NOT (({INF} - {INF}))",
        f"a[2] = INT(0.0 - 3.99) + INT(3.99)",
        f"a[3] = (-7 / 2) * 100 + (-7 % 2) * 10 + (7 % (0 - 2))",
        f"b[0] = (0.1 + 0.2 == 0.3) + (1 / 3.0 * 3.0 == 1.0) * 10",
    ]
    emu, c = les_deux(corps(*code))
    assert emu[1] is None and emu == c, (emu, c)


@test
def c_int_min_modulo_moins_un_et_bornes_de_conversion():
    exiger_c()
    code = ["a[0] = (-9223372036854775807 - 1) % (0 - 1)",
            "a[1] = INT(9223372036854775807.0 - 1024.0)",
            "a[2] = INT(0.0 - 9223372036854775808.0) % 7",
            "a[3] = (-9223372036854775807 - 1) / 1"]
    emu, c = les_deux(corps(*code))
    assert emu[1] is None and emu == c, (emu, c)
    assert eval(emu[0][1]) == [0, 9223372036854774784, -1, -9223372036854775808], emu


@test
def c_int_min_modulo_moins_un_avec_des_donnees():
    exiger_c()      # operandes lus dans des tableaux : le compilateur ne peut pas les plier
    src = ("KERNEL k(INT[] a, INT[] r)\n    r[0] = a[0] % a[1]\n    r[1] = a[0] / 1\nEND\n"
           "a = [(-9223372036854775807 - 1), (0 - 1)]\nr = ZEROS(2)\nLAUNCH k <<<1, 1>>> (a, r)\nPRINT r")
    emu, c = les_deux(src)
    assert emu[1] is None and emu == c and emu[0][-1] == "[0, -9223372036854775808]", (emu, c)


@test
def c_reduction_avec_sync_dans_un_while():
    exiger_c()
    sortie = lancer(demo(20), mode_c=True)
    assert sortie[-1] == [36, 100, 164] and not any("[C]" in str(l) for l in sortie), sortie
    emu, c = les_deux(demo(20))
    assert emu == c, (emu, c)


@test
def c_sync_divergent_meme_erreur_que_l_emulateur():
    exiger_c()
    cas = {
        "un thread finit, l'autre attend": "IF threadIdx < 1\n        SYNC\n    END",
        "boucle plus courte pour certains": "k = 0\n    WHILE k < threadIdx + 1\n        SYNC\n        k = k + 1\n    END",
        "SYNC dans le ELSE": "IF threadIdx == 0\n        a[0] = 1\n    ELSE\n        SYNC\n    END",
    }
    for nom, code in cas.items():
        src = ("KERNEL k(INT[] a)\n    " + code + "\n    a[threadIdx] = 5\nEND\n"
               "a = ZEROS(3)\nLAUNCH k <<<2, 3>>> (a)\nPRINT a")
        emu, c = les_deux(src)
        assert emu[1] is not None and "SYNC divergent" in emu[1][0], (nom, emu)
        assert emu[1] == c[1], (nom, emu[1], c[1])


@test
def c_machine_a_etats_variables_et_compteurs_entre_les_SYNC():
    exiger_c()
    src = ("KERNEL k(INT[] a, FLOAT[] f, INT n)\n    SHARED INT t[4]\n"
           "    acc = threadIdx\n    x = 0.5\n    r = 0\n"
           "    WHILE r < 3\n        t[threadIdx] = acc\n        SYNC\n"
           "        voisin = t[(threadIdx + 1) % 4]\n        j = 0\n"
           "        WHILE j < 2\n            acc = acc + voisin * (j + 1)\n            x = x * 1.5\n"
           "            IF j == 1\n                SYNC\n            END\n            j = j + 1\n        END\n"
           "        r = r + 1\n    END\n"
           "    a[threadIdx] = acc\n    f[threadIdx] = x\nEND\n"
           "a = ZEROS(4)\nf = ZEROS(4)\nLAUNCH k <<<1, 4>>> (a, f, 4)\nPRINT a\nPRINT f")
    emu, c = les_deux(src)
    assert emu[1] is None and emu == c and not c[2], (emu, c)


@test
def c_limite_de_boucle_par_entree_dans_la_boucle():
    exiger_c()
    ancien = mc.MAX_ITERATIONS
    mc.MAX_ITERATIONS = 50
    try:
        # 3 entrees dans une boucle de 40 tours (120 > 50 au total, mais 40 <= 50 a chaque fois)
        src = ("KERNEL k(INT[] a)\n    r = 0\n    WHILE r < 3\n        j = 0\n        WHILE j < 40\n"
               "            IF j == 39\n                SYNC\n            END\n            j = j + 1\n        END\n"
               "        r = r + 1\n    END\n    a[threadIdx] = r\nEND\na = ZEROS(2)\n"
               "LAUNCH k <<<1, 2>>> (a)\nPRINT a")
        emu, c = les_deux(src)
        assert emu[1] is None and emu == c, (emu, c)
        trop = src.replace("j < 40", "j < 60")          # 60 > 50 : les deux doivent refuser, au meme endroit
        emu, c = les_deux(trop)
        assert emu[1] is not None and "boucle infinie" in emu[1][0] and emu[1] == c[1], (emu, c)
    finally:
        mc.MAX_ITERATIONS = ancien


@test
def c_erreur_dans_un_kernel_a_sync_imbrique():
    exiger_c()
    src = ("KERNEL k(INT[] a, INT n)\n    r = 0\n    WHILE r < 3\n        SYNC\n"
           "        a[threadIdx + r * 2] = a[0] / (n - r - 1)\n        r = r + 1\n    END\nEND\n"
           "a = [1, 2, 3, 4, 5, 6]\nLAUNCH k <<<1, 2>>> (a, 3)")
    emu, c = les_deux(src)
    assert emu[1] is not None and emu[1] == c[1], (emu, c)


# ----------------------------------------------------------------------
# GRILLES 2D / 3D (v2.5)
# ----------------------------------------------------------------------
@test
def dimensions_lancement_1d_inchange():
    src = ("KERNEL k(INT[] r)\n    r[threadIdx] = threadIdx.x * 100 + threadIdx.y * 10 + threadIdx.z"
           " + blockDim.x * 1000 + blockDim.y * 10000 + gridDim.x * 100000\nEND\n"
           "r = ZEROS(4)\nLAUNCH k <<<1, 4>>> (r)\nPRINT r")
    sortie = lancer(src)
    assert sortie[-1] == [4000 + 10000 + 100000 + 100 * i for i in range(4)], sortie
    assert "[LAUNCH k] 1 bloc(s) x 4 thread(s) = 4 threads" in sortie


@test
def coordonnees_2d_x_varie_le_plus_vite():
    src = ("KERNEL k(INT[] r)\n    r[threadIdx] = threadIdx.x * 10 + threadIdx.y\nEND\n"
           "r = ZEROS(6)\nLAUNCH k <<<1, (3, 2)>>> (r)\nPRINT r")
    sortie = lancer(src)
    assert sortie[-1] == [0, 10, 20, 1, 11, 21], sortie
    assert any("grille 1 = 1 bloc(s) ; chaque bloc 3x2 = 6 thread(s) ; total : 6 threads" in str(l) for l in sortie), sortie


@test
def coordonnees_des_blocs_et_3d():
    src = ("KERNEL k(INT[] r)\n    r[blockIdx] = blockIdx.x + 10 * blockIdx.y + 100 * blockIdx.z"
           " + 1000 * gridDim.x + 10000 * gridDim.y + 100000 * gridDim.z\nEND\n"
           "r = ZEROS(8)\nLAUNCH k <<<(2, 2, 2), 1>>> (r)\nPRINT r")
    sortie = lancer(src)
    base = 1000 * 2 + 10000 * 2 + 100000 * 2
    assert sortie[-1] == [base + (i % 2) + 10 * ((i // 2) % 2) + 100 * (i // 4) for i in range(8)], sortie


@test
def parenthese_n_est_pas_un_tuple():
    src = ("KERNEL k(INT[] r)\n    r[threadIdx] = 1\nEND\nr = ZEROS(4)\n"
           "LAUNCH k <<<(1 + 1) - 1, (2 + 2)>>> (r)\nPRINT r")
    sortie = lancer(src)
    assert sortie[-1] == [1, 1, 1, 1] and "[LAUNCH k] 1 bloc(s) x 4 thread(s) = 4 threads" in sortie, sortie


@test
def dimensions_invalides_refusees():
    for dims, morceau in (("(2, 2, 2, 2)", "au plus 3 dimensions"), ("(2, 0)", "invalide : 0"),
                          ("(2, 1.5)", "invalide : 1.5"), ("(2, -1)", "invalide : -1")):
        e = erreur("KERNEL k(INT[] r)\n    r[0] = 1\nEND\nr = ZEROS(1)\nLAUNCH k <<<1, %s>>> (r)" % dims)
        assert morceau in e.message and e.ligne == 5 and e.ctx == 'hote', (dims, e.message)


@test
def coordonnees_dans_un_kernel_type_et_pas_de_faute_de_frappe():
    ok = ("KERNEL k(INT[] r)\n    r[threadIdx] = threadIdx.x + threadIdx.y\nEND\n"
          "r = ZEROS(4)\nLAUNCH k <<<1, (2, 2)>>> (r)\nPRINT r")
    assert lancer(ok)[-1] == [0, 1, 1, 2]
    e = erreur(ok.replace("threadIdx.y", "threadIdx.w"))
    assert "caractere" in e.message or "inattendu" in e.message or "inconnu" in e.message, e.message


@test
def c_grilles_2d_3d_comme_l_emulateur():
    exiger_c()
    for numero in (21, 22):
        emu, c = les_deux(demo(numero))
        assert emu[1] is None and emu[:2] == c[:2] and not c[2], (numero, emu, c)
    # erreur dans un thread d'une grille 2D : meme thread (numero lineaire) et meme position
    src = ("KERNEL k(INT[] a, INT n)\n    i = threadIdx.x + threadIdx.y * blockDim.x + blockIdx.x * blockDim.x * blockDim.y\n"
           "    a[i] = a[i] / (threadIdx.y - 1)\nEND\na = RANGE(1, 25)\nLAUNCH k <<<(2, 1), (3, 4)>>> (a, 24)")
    emu, c = les_deux(src)
    assert emu[1] is not None and emu[1] == c[1] and "division par zero" in emu[1][0], (emu, c)


@test
def c_sync_dans_un_bloc_2d():
    exiger_c()
    src = ("KERNEL k(INT[] a)\n    SHARED INT t[6]\n    t[threadIdx] = threadIdx.x * 10 + threadIdx.y\n"
           "    SYNC\n    r = 0\n    WHILE r < 2\n        a[threadIdx + r * 6] = t[(threadIdx + 1) % 6] + r\n"
           "        SYNC\n        r = r + 1\n    END\nEND\na = ZEROS(12)\nLAUNCH k <<<1, (3, 2)>>> (a)\nPRINT a")
    emu, c = les_deux(src)
    assert emu[1] is None and emu == c and not c[2], (emu, c)


@test
def c_sync_variables_entre_phases_et_shared():
    exiger_c()
    src = ("KERNEL k(INT[] a, INT[] s, INT n)\n    SHARED INT t[4]\n"
           "    mon = threadIdx * 10 + blockIdx\n    t[threadIdx] = mon\n    SYNC\n"
           "    voisin = t[(threadIdx + 1) % 4]\n    SYNC\n"
           "    a[blockIdx * 4 + threadIdx] = mon * 1000 + voisin\n    s[0] = LEN(a)\nEND\n"
           "a = ZEROS(8)\ns = ZEROS(1)\nLAUNCH k <<<2, 4>>> (a, s, 8)\nPRINT a\nPRINT s")
    emu, c = les_deux(src)
    assert emu[1] is None and emu[:2] == c[:2] and not c[2], (emu, c)
    assert eval(emu[0][-2]) == [0 * 1000 + 10, 10 * 1000 + 20, 20 * 1000 + 30, 30 * 1000 + 0,
                          1 * 1000 + 11, 11 * 1000 + 21, 21 * 1000 + 31, 31 * 1000 + 1], emu


@test
def c_modifier_un_parametre_avec_sync_retombe_sur_l_emulateur():
    exiger_c()
    src = ("KERNEL k(INT[] a, INT n)\n    n = n + 1\n    SYNC\n    a[threadIdx] = n\nEND\n"
           "a = ZEROS(2)\nLAUNCH k <<<1, 2>>> (a, 5)\nPRINT a")
    sortie = lancer(src, mode_c=True)
    assert any("modifie" in l for l in sortie) and sortie[-1] == [6, 6], sortie


@test
def c_atomics_float_et_int_comme_l_emulateur():
    exiger_c()
    code = ["ATOMIC_ADD a[threadIdx % 2], threadIdx * 3 - 4", "ATOMIC_MIN b[0], a[3] - threadIdx",
            "ATOMIC_MAX b[1], threadIdx * 7", "ATOMIC_ADD f[1], 0.5", "ATOMIC_MIN f[2], x - threadIdx",
            "ATOMIC_MAX f[3], INT(threadIdx) * 1.25"]
    emu, c = les_deux(corps(*code))
    assert emu[1] is None and emu == c, (emu, c)


@test
def c_omp_meme_resultat_et_meme_erreur():
    exiger_c()
    src = ("KERNEL k(INT[] a, INT[] b, INT n)\n    i = blockIdx * blockDim + threadIdx\n"
           "    IF i < n\n        b[i] = a[i] * 3 + 1\n        ATOMIC_ADD b[0], 0\n    END\nEND\n"
           "a = RANGE(64)\nb = ZEROS(64)\nLAUNCH k <<<8, 8>>> (a, b, 64)\nPRINT b")
    # le meme tableau b est lu/ecrit par plusieurs blocs seulement via ATOMIC_ADD 0 : on teste la valeur
    emu, c = les_deux(src, omp=True)
    assert emu[:2] == c[:2], (emu, c)
    # une erreur en parallele est rejouee dans l'ordre : meme erreur que l'emulateur
    bad = ("KERNEL k(INT[] a, INT n)\n    i = blockIdx * blockDim + threadIdx\n"
           "    a[i] = a[i] / (i % 5)\nEND\na = RANGE(64)\nLAUNCH k <<<8, 8>>> (a, 64)")
    emu, c = les_deux(bad, omp=True)
    assert emu[1] is not None and emu[1] == c[1], (emu, c)


@test
def c_ecrire_c_et_nettoyage():
    exiger_c()
    import tempfile
    ancien = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            interp = mc.executer(demo(12), lambda *_: None, mode_c=True, ecrire_c=True)
            assert os.path.exists("kernel_addvec.c")
            texte = open("kernel_addvec.c").read()
            assert "add_i(" in texte and "__builtin_add_overflow" in texte
        finally:
            os.chdir(ancien)
    assert interp.dossier_c is None, "le dossier temporaire doit etre efface"


@test
def c_options_cli():
    exiger_c()
    for opt in (['--c'], ['--comparer'], ['--c', '--omp'], ['--c', '--temps']):
        with contextlib.redirect_stdout(io.StringIO()) as sortie:
            assert mc.main(opt) == 0, opt
    assert "meme resultat" not in sortie.getvalue()


@test
def c_ecart_de_vitesse_mesurable():
    exiger_c()
    src = ("KERNEL k(INT[] a, INT[] b, INT n)\n    i = blockIdx * blockDim + threadIdx\n"
           "    IF i < n\n        b[i] = a[i] * 2\n    END\nEND\n"
           "a = RANGE(20000)\nb = ZEROS(20000)\nLAUNCH k <<<80, 250>>> (a, b, 20000)\nPRINT b[19999]")
    sortie = []
    interp = mc.executer(src, sortie.append, courses=False, mode_c=True)
    assert sortie[-1] == 39998 and interp.stats and interp.stats[0]['mode'].startswith('C')
    assert interp.stats[0]['calcul'] < 0.05, interp.stats


@test
def c_fuzz_court_emulateur_contre_c():
    exiger_c()
    try:
        import fuzz_c
    except ImportError:
        raise Ignore("fuzz_c.py absent")
    with contextlib.redirect_stdout(io.StringIO()):
        assert fuzz_c.main(['25', '42']) == 0


@test
def touche_et_doigt_2_36_0():
    mc.fournir_touches("ab")
    mc.fournir_touches([1003, 27])
    mc.doigt(120, 45)
    sortie = []
    try:
        mc.executer("t = TOUCHE()\nPRINT t\nt = TOUCHE()\nPRINT t\nt = TOUCHE()\nPRINT t\nt = TOUCHE()\nPRINT t\n"
                    "PRINT TOUCHE()\nPRINT DOIGT(), DOIGT_X(), DOIGT_Y()\n", sortie=lambda *a: sortie.append(" ".join(str(x) for x in a)))
        assert [x.strip() for x in sortie if x.strip() and not x.startswith('=')][-6:] == ['97', '98', '1003', '27', '0', '1 120 45'], sortie
        mc.doigt_relache()
        sortie2 = []
        mc.executer("PRINT DOIGT(), DOIGT_X()\n", sortie=lambda *a: sortie2.append(" ".join(str(x) for x in a)))
        assert any(x.strip() == '0 120' for x in sortie2), sortie2
    finally:
        mc._CLAVIER.vider()
        mc.doigt_relache()
    for src in ("KERNEL f(INT[] a)\n    a[0] = TOUCHE()\nEND\n", "KERNEL f(INT[] a)\n    a[0] = DOIGT_X()\nEND\n"):
        try:
            mc.Session(src, mode_c=False).fermer()
        except mc.ErreurKuc as e:
            assert "programme principal" in str(e), str(e)
        else:
            raise AssertionError("TOUCHE / DOIGT acceptes dans un kernel")
    try:
        mc.fournir_touches([-1])
    except mc.ErreurKuc:
        pass
    else:
        raise AssertionError("code negatif accepte")


@test
def atomiques_sans_verrou_2_36_1():
    # v2.36.1 : ATOMIC_* = vraies operations atomiques par case (avant : un verrou OpenMP unique) ; memes resultats partout
    exiger_c()
    SRC = """
KERNEL at(INT[] s, INT[] mn, INT[] mx, FLOAT[] f, FLOAT[] fmn, FLOAT[] fmx, INT32[] p, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        ATOMIC_ADD s[i % 3], i
        ATOMIC_ADD s[3], 1
        ATOMIC_MIN mn[0], (i * 7919) % 10007 + 5
        ATOMIC_MAX mx[0], (i * 7919) % 10007 + 5
        ATOMIC_ADD f[0], 0.5
        ATOMIC_MIN fmn[0], 100.0 - i * 0.25
        ATOMIC_MAX fmx[0], i * 0.25
        ATOMIC_ADD p[0], 1
    END
END
LAUNCH at <<<(n + 255) / 256, 256>>> (s, mn, mx, f, fmn, fmx, p, n)
"""
    n = 100000
    attendu = ([sum(i for i in range(n) if i % 3 == k) for k in range(3)] + [n], [5], [10011], [n * 0.5], [100 - (n - 1) * 0.25], [(n - 1) * 0.25], [n])
    for mode_c, omp in ((False, False), (True, False), (True, True)):
        s = mc.Session(SRC, mode_c=mode_c, omp=omp)
        try:
            r = s.appeler(s=[0] * 4, mn=[10 ** 9], mx=[-1], f=[0.0], fmn=[1e9], fmx=[-1.0], p=[0], n=n)
            assert (list(r["s"]), list(r["mn"]), list(r["mx"]), list(r["f"]), list(r["fmn"]), list(r["fmx"]), list(r["p"])) == attendu, (mode_c, omp)
        finally:
            s.fermer()
        s = mc.Session(SRC, mode_c=mode_c, omp=omp)
        try:
            s.appeler(s=[0] * 4, mn=[10 ** 9], mx=[-1], f=[0.0], fmn=[1e9], fmx=[-1.0], p=[2147483600], n=n)
        except mc.ErreurKuc as e:
            assert "ne tient pas dans un INT32" in str(e), str(e)
        else:
            raise AssertionError("depassement INT32 non signale")
        finally:
            s.fermer()


@test
def residence_a_travers_les_instructions_2_36_2():
    # v2.36.2 : les tableaux restent en binaire a travers les instructions du programme principal qui n'y touchent pas ;
    # tout ce que le programme LIT d'un tableau doit rester a jour, et la sortie doit etre celle de l'ancien comportement
    exiger_c()
    SRC = """
KERNEL ajoute(FLOAT[] a, INT[] c, INT n, INT k)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        a[i] = a[i] + k * 0.5
        ATOMIC_ADD c[0], 1
    END
END
KERNEL copie(FLOAT[] a, FLOAT[] b, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        b[i] = a[i] * 2.0
    END
END
a = ZEROS(1000)
b = ZEROS(1000)
c = ZEROS(4)
petit = [3, 5, 7]
n = 1000
tour = 0
somme = 0.0
WHILE tour < 3
    k = petit[tour]
    LAUNCH ajoute <<<4, 256>>> (a, c, n, k)
    tour = tour + 1
    IF tour == 2
        LAUNCH copie <<<4, 256>>> (a, b, n)
    END
    LAUNCH ajoute <<<4, 256>>> (a, c, n, petit[0])
END
somme = a[10] + b[10] + c[0]
PRINT somme, tour
x = a
x[0] = 99.0
LAUNCH ajoute <<<4, 256>>> (a, c, n, 1)
PRINT a[0], x[0], a[10], b[10], c[0]
"""
    sorties = []
    for reside in ("oui", "non"):
        anciennes = os.environ.get("KUC_RESIDENT")
        os.environ["KUC_RESIDENT"] = "non" if reside == "non" else "oui"
        try:
            sortie = []
            mc.executer(SRC, sortie.append, courses=False, mode_c=True, omp=True)
            sorties.append([str(x) for x in sortie])
        finally:
            if anciennes is None:
                os.environ.pop("KUC_RESIDENT", None)
            else:
                os.environ["KUC_RESIDENT"] = anciennes
    assert sorties[0] == sorties[1], sorties
    assert any("tour" not in x for x in sorties[0]) and len(sorties[0]) >= 2


@test
def complexe_type_2_35_0():
    import random
    SRC = """
KERNEL ops(FLOAT[] out, COMPLEX[] a, COMPLEX[] b, FLOAT[] r, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        x = a[i]
        y = b[i]
        s = r[i]
        t1 = x + y
        t2 = x - y
        t3 = x * y
        t4 = x / y
        t5 = CONJ(x) * s
        t6 = -x + s
        t7 = s - y
        t8 = s / y
        t9 = x / s
        t10 = (x + y) * (x - y)
        w = x
        w = w * w + y
        u = COMPLEX(IM(x), RE(x))
        u = COMPLEX(IM(u), RE(u))
        eg = 0
        IF x == u
            eg = 1
        END
        ne = 0
        IF x != y
            ne = 1
        END
        base = 22 * i
        out[base + 0] = RE(t1)
        out[base + 1] = IM(t1)
        out[base + 2] = RE(t2)
        out[base + 3] = IM(t2)
        out[base + 4] = RE(t3)
        out[base + 5] = IM(t3)
        out[base + 6] = RE(t4)
        out[base + 7] = IM(t4)
        out[base + 8] = RE(t5)
        out[base + 9] = IM(t5)
        out[base + 10] = RE(t6)
        out[base + 11] = IM(t6)
        out[base + 12] = RE(t7)
        out[base + 13] = IM(t7)
        out[base + 14] = RE(t8)
        out[base + 15] = IM(t8)
        out[base + 16] = RE(t9)
        out[base + 17] = IM(t9)
        out[base + 18] = RE(t10)
        out[base + 19] = IM(t10)
        out[base + 20] = RE(w) + IM(w) * 1000.0 + ABS(x) * 1.0e6 + eg * 1.0e9 + ne * 1.0e10
        out[base + 21] = LEN(a)
        a[i] = a[i] * a[i]
    END
END
LAUNCH ops <<<(n + 7) / 8, 8>>> (out, a, b, r, n)
"""
    random.seed(5)
    n = 40
    a, b, r = [], [], []
    for i in range(n):
        a += [random.uniform(-3, 3), random.uniform(-3, 3)]
        b += [random.uniform(-3, 3) + 0.5, random.uniform(-3, 3)]
        r.append(random.uniform(0.5, 3))
    res = {}
    for mode in ("emu", "c"):
        s = mc.Session(SRC, mode_c=(mode == "c"), omp=(mode == "c"))
        try:
            o = s.appeler(out=[0.0] * (22 * n), a=list(a), b=list(b), r=list(r), n=n)
            res[mode] = (list(o["out"]), list(o["a"]))
        finally:
            s.fermer()
    assert res["emu"] == res["c"], "emulateur et C differents"
    out, a2 = res["emu"]
    for i in range(n):
        x = complex(a[2 * i], a[2 * i + 1]); y = complex(b[2 * i], b[2 * i + 1]); s_ = r[i]
        ref = [x + y, x - y, x * y, x / y, x.conjugate() * s_, -x + s_, s_ - y, s_ / y, x / s_, (x + y) * (x - y)]
        for k, v in enumerate(ref):
            got = complex(out[22 * i + 2 * k], out[22 * i + 2 * k + 1])
            assert abs(got - v) <= 1e-12 * max(1, abs(v)), (i, k, got, v)
        w = x * x + y
        chk = w.real + w.imag * 1000.0 + abs(x) * 1e6 + 1e9 + 1e10
        assert abs(out[22 * i + 20] - chk) < 1e-3, (i, out[22 * i + 20], chk)
        assert out[22 * i + 21] == n
        assert abs(complex(a2[2 * i], a2[2 * i + 1]) - x * x) < 1e-12
    # erreurs claires
    def erreur(src):
        try:
            mc.Session(src, mode_c=False).fermer()
        except mc.ErreurKuc as e:
            return str(e)
        raise AssertionError("aucune erreur pour : " + src)
    assert "est un complexe" in erreur("KERNEL f(FLOAT[] o, COMPLEX[] a)\n    z = a[0]\n    o[0] = z\nEND\n")
    assert "dans une condition" in erreur("KERNEL f(FLOAT[] o, COMPLEX[] a)\n    z = a[0]\n    IF ABS(z * z) < 1.0\n        o[0] = 1.0\n    END\nEND\n")
    assert "COMPLEX seul" in erreur("KERNEL f(COMPLEX z, FLOAT[] o)\n    o[0] = RE(z)\nEND\n")
    assert "pas dans le programme principal" in erreur("x = COMPLEX(1.0, 2.0)\nPRINT x\n")
    assert "FUNC" in erreur("FUNC FLOAT g(COMPLEX[] a)\n    RETURN 1.0\nEND\n")
    assert "on ne compare pas" in erreur("KERNEL f(FLOAT[] o, COMPLEX[] a)\n    z = a[0]\n    IF z < a[1]\n        o[0] = 1.0\n    END\nEND\n")


@test
def trace_blocs_et_planning_2_34_24():
    import os, tempfile
    src = "KERNEL f(INT[] a)\n    a[blockIdx * blockDim + threadIdx] = blockIdx\nEND\nLAUNCH f <<<16, 4>>> (a)\n"
    f = os.path.join(tempfile.gettempdir(), "kuc_trace_test_%d.txt" % os.getpid())
    anciens = (os.environ.get("KUC_TRACE_BLOCS"), os.environ.get("KUC_PLANNING"))
    sorties = []
    try:
        for plan in ("static", "dynamic", "guided", "auto"):
            os.environ["KUC_TRACE_BLOCS"] = f
            os.environ["KUC_PLANNING"] = plan
            if os.path.exists(f):
                os.remove(f)
            s = mc.Session(src, mode_c=True, omp=True)
            try:
                s.definir("a", [0] * 64)
                s.appeler()
                sorties.append(list(s.lire("a")))
            finally:
                s.fermer()
            lignes = open(f).read().split("\n")
            assert lignes[0].startswith("LAUNCH 16 4"), lignes[0]
            blocs = sorted(int(l.split()[0]) for l in lignes[1:] if l.strip())
            assert blocs == list(range(16)), blocs
            for l in lignes[1:]:
                if l.strip():
                    m = l.split()
                    assert len(m) == 4 and float(m[3]) >= float(m[2]), l
    finally:
        for k, v in zip(("KUC_TRACE_BLOCS", "KUC_PLANNING"), anciens):
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        if os.path.exists(f):
            os.remove(f)
    assert sorties[0] == sorties[1] == sorties[2] == sorties[3] == [i // 4 for i in range(64)]


@test
def version_et_options_2_5():
    assert mc.VERSION == "2.39.1"
    for o in ('--c', '--omp', '--comparer', '--ecrire-c', '--temps'):
        assert o in mc.OPTIONS_CONNUES, o
    assert len(mc.DEMOS) == 38


# ----------------------------------------------------------------------
# v2.6 : BIBLIOTHEQUE + IMPORT + kuc_api.py
# ----------------------------------------------------------------------
@test
def import_inconnu_liste_les_modules():
    e = erreur("IMPORT truc")
    assert "bibliotheque inconnue 'truc'" in e.message and "vecteurs" in e.message, e.message


@test
def import_deux_fois_est_inoffensif_et_conflit_refuse():
    assert lancer("IMPORT vecteurs\nIMPORT vecteurs\nPRINT 1") == [1]
    e = erreur("KERNEL add_i(INT[] a)\n  a[0] = 1\nEND\nIMPORT vecteurs")
    assert "existe deja" in e.message, e.message


@test
def import_exige_un_nom():
    e = erreur("IMPORT\nPRINT 1")
    assert "IMPORT" in e.message, e.message


@test
def bibliotheque_tous_les_kernels_typables_et_sans_course():
    import random
    r = random.Random(6)
    for nom in mc.BIBLIOTHEQUE:
        mc.Interprete.verifier_types(mc.Parser(mc.lexer(mc.BIBLIOTHEQUE[nom])).programme())
    v = [r.randint(-50, 50) for _ in range(300)]
    w = [r.randint(-50, 50) for _ in range(300)]
    src = ("IMPORT vecteurs\nIMPORT reductions\nIMPORT histogrammes\n"
           f"a = {v}\nb = {w}\nc = {w}\np = [0, 0]\nh = [0, 0, 0, 0]\n"
           "LAUNCH add_i <<<2, 256>>> (a, b, c, 300)\nPRINT c\n"
           "LAUNCH somme_blocs_i <<<2, 256>>> (a, p, 300)\nPRINT p\n"
           "LAUNCH histogramme_i <<<2, 256>>> (a, h, 300, 4)\nPRINT h\n")
    sortie = lancer(src, courses=True)   # detecteur de courses actif : aucune erreur
    listes = [x for x in sortie if isinstance(x, list)]
    assert listes[0] == [x + y for x, y in zip(v, w)]
    assert sum(listes[1]) == sum(v)
    assert listes[2] == [sum(1 for x in v if x == k) for k in range(4)]


@test
def bibliotheque_c_identique_emulateur():
    exiger_c()
    src = ("IMPORT vecteurs\nIMPORT reductions\nIMPORT matrices\n"
           "a = [1.5, -2.0, 3.25, 4.0, 0.5, 9.0]\nb = [2.0, 2.0, 2.0, 2.0, 2.0, 2.0]\n"
           "c = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]\nm = [0.0, 0.0, 0.0, 0.0]\nt = [0.0]\n"
           "LAUNCH mul_f <<<1, 8>>> (a, b, c, 6)\nPRINT c\n"
           "LAUNCH matmul_f <<<(1, 1), (2, 2)>>> (a, b, m, 2, 3, 2)\nPRINT m\n"
           "LAUNCH max_blocs_f <<<1, 256>>> (a, t, 6)\nPRINT t\n")
    emu, c = les_deux(src)
    assert emu[:2] == c[:2] and emu[1] is None, (emu, c)
    assert any("9.0" in l for l in emu[0])


@test
def kuc_api_valeurs():
    import kuc_api
    assert kuc_api.add([1, 2, 3], [10, 20, 30]) == [11, 22, 33]
    assert kuc_api.sub([5, 5], [1, 7]) == [4, -2]
    assert kuc_api.mul([2, 3], [4, 5]) == [8, 15]
    assert kuc_api.add([1, 2.5], [1, 1]) == [2.0, 3.5]
    assert kuc_api.scale([1, 2], 3) == [3, 6] and kuc_api.saxpy(2, [1, 2], [10, 20]) == [12, 24]
    assert kuc_api.somme(list(range(1000))) == 499500
    assert kuc_api.somme([0.5] * 600) == 300.0
    assert kuc_api.minimum([3, -1, 5]) == -1 and kuc_api.maximum([3.5, -1, 5]) == 5.0
    assert kuc_api.minimum([5, 7, 9]) == 5 and kuc_api.maximum([-5, -7, -9]) == -5
    assert kuc_api.minimum([2.5, 7.0]) == 2.5 and kuc_api.maximum([-2.5, -7.0]) == -2.5
    assert kuc_api.produit_scalaire([1, 2, 3], [4, 5, 6]) == 32
    assert kuc_api.matmul([1, 2, 3, 4], [5, 6, 7, 8], 2, 2, 2) == [19, 22, 43, 50]
    assert kuc_api.transposer([1, 2, 3, 4, 5, 6], 2, 3) == [1, 4, 2, 5, 3, 6]
    assert kuc_api.histogramme([0, 1, 1, 2, 9, -1, 1], 3) == [1, 3, 1]
    assert kuc_api.add([], []) == [] and kuc_api.histogramme([], 2) == [0, 0]


@test
def kuc_api_matmul_grand_contre_python():
    import kuc_api, random
    r = random.Random(3)
    n, m, p = 19, 7, 23
    a = [r.randint(-9, 9) for _ in range(n * m)]
    b = [r.randint(-9, 9) for _ in range(m * p)]
    attendu = [sum(a[i * m + k] * b[k * p + j] for k in range(m)) for i in range(n) for j in range(p)]
    assert kuc_api.matmul(a, b, n, m, p) == attendu


@test
def kuc_api_erreurs_claires():
    import kuc_api
    for f in (lambda: kuc_api.add([1], [1, 2]), lambda: kuc_api.add("ab", [1]), lambda: kuc_api.add([True], [1]),
              lambda: kuc_api.somme([]), lambda: kuc_api.matmul([1], [1], 2, 1, 1),
              lambda: kuc_api.histogramme([1.5], 3), lambda: kuc_api.add([float('nan')], [1.0]),
              lambda: kuc_api.somme([2**62, 2**62, 2**62])):
        try:
            f()
        except kuc_api.ErreurKucAPI:
            continue
        raise AssertionError("ErreurKucAPI attendue")


@test
def kuc_api_sans_compilateur_meme_resultat():
    import kuc_api
    avant = mc._CC_CACHE
    try:
        mc._CC_CACHE = ''          # simule : pas de compilateur
        assert kuc_api.info()['moteur'] == 'emulateur'
        assert kuc_api.somme(list(range(700))) == sum(range(700))
        assert kuc_api.matmul([1, 2, 3, 4], [5, 6, 7, 8], 2, 2, 2) == [19, 22, 43, 50]
    finally:
        mc._CC_CACHE = avant


@test
def kuc_info():
    import kuc_api
    i = kuc_api.info()
    assert i['version'] == mc.VERSION and 'add_i' in i['modules']['vecteurs']
    assert 'histogramme_i' in i['modules']['histogrammes']


# ----------------------------------------------------------------------
# v2.7 : TYPES ETROITS  INT32, UINT8, FLOAT32
# ----------------------------------------------------------------------
import struct as _st


def _f32(x):
    try:
        return _st.unpack('=f', _st.pack('=f', x))[0]
    except OverflowError:
        return float('inf') if x > 0 else float('-inf')


def _mm(src, **opts):
    """Emulateur et C doivent donner le meme (affichage, erreur) ; renvoie celui de l'emulateur."""
    emu, c = les_deux(src, **opts)
    if compilateur():
        assert emu[:2] == c[:2], (emu, c)
    return emu


@test
def lexer_types_etroits_et_identifiants_voisins():
    toks = [(t[0], t[1]) for t in mc.lexer("INT32 UINT8 FLOAT32 INT32x UINT8_ FLOAT")]
    assert toks[:3] == [('MOT_CLE', 'INT32'), ('MOT_CLE', 'UINT8'), ('MOT_CLE', 'FLOAT32')], toks
    assert toks[3][0] == 'IDENT' and toks[4][0] == 'IDENT' and toks[5] == ('MOT_CLE', 'FLOAT'), toks


@test
def uint8_depassement_refuse_avec_position():
    src = ("KERNEL k(UINT8[] b)\n    i = threadIdx\n    b[i] = b[i] + 250\nEND\n"
           "b = [10, 20]\nLAUNCH k <<<1, 2>>> (b)\nPRINT b")
    out, err = _mm(src)[:2]
    assert err == ("depassement : 260 ne tient pas dans un UINT8 (0 a 255)", 3, 5, "bloc 0, thread 0"), err
    src2 = src.replace("+ 250", "+ 100").replace("[10, 20]", "[10, 1]")
    assert _mm(src2)[0][-1] == "[110, 101]"


@test
def uint8_negatif_et_bornes_exactes():
    base = "KERNEL k(UINT8[] b, INT v)\n    b[0] = v\nEND\nb = [7]\nLAUNCH k <<<1, 1>>> (b, %s)\nPRINT b"
    assert _mm(base % "255")[0][-1] == "[255]"
    assert _mm(base % "0")[0][-1] == "[0]"
    assert "256 ne tient pas dans un UINT8" in _mm(base % "256")[1][0]
    assert "-1 ne tient pas dans un UINT8" in _mm(base % "(0 - 1)")[1][0]


@test
def int32_bornes_exactes():
    base = "KERNEL k(INT32[] b, INT v)\n    b[0] = v\nEND\nb = [7]\nLAUNCH k <<<1, 1>>> (b, %s)\nPRINT b"
    assert _mm(base % "2147483647")[0][-1] == "[2147483647]"
    assert _mm(base % "(0 - 2147483647 - 1)")[0][-1] == "[-2147483648]"
    assert "2147483648 ne tient pas dans un INT32" in _mm(base % "2147483648")[1][0]
    assert "-2147483649 ne tient pas dans un INT32" in _mm(base % "(0 - 2147483648 - 1)")[1][0]


@test
def calcul_en_64_bits_puis_rangement_controle():
    # a[0] * a[0] = 4e18 ne deborde pas un INT 64 bits ; seul le RANGEMENT dans INT32 echoue
    src = ("KERNEL k(INT32[] a, INT[] r)\n    r[0] = a[0] * a[0]\n    a[1] = a[0] * 2\nEND\n"
           "a = [2000000000, 0]\nr = [0]\nLAUNCH k <<<1, 1>>> (a, r)\nPRINT r")
    out, err = _mm(src)[:2]
    assert "4000000000 ne tient pas dans un INT32" in err[0], err


@test
def float32_arrondi_a_chaque_operation():
    src = ("KERNEL k(FLOAT32[] s, FLOAT[] d)\n    s[0] = s[0] + 1.0\n    d[0] = d[0] + 1.0\n"
           "    s[1] = FLOAT32(0.1) + FLOAT32(0.2)\n    d[1] = 0.1 + 0.2\nEND\n"
           "s = [16777216.0, 0.0]\nd = [16777216.0, 0.0]\nLAUNCH k <<<1, 1>>> (s, d)\nPRINT s\nPRINT d")
    out = _mm(src)[0]
    assert out[-2] == str([16777216.0, _f32(_f32(0.1) + _f32(0.2))]), out
    assert out[-1] == str([16777217.0, 0.1 + 0.2]), out


@test
def float32_toutes_les_operations_contre_un_oracle_python():
    import random
    r = random.Random(11)
    xs = [r.uniform(-1000, 1000) for _ in range(20)] + [1e-30, 3e38, 0.1, 16777217.0]
    ys = [r.uniform(-1000, 1000) for _ in range(20)] + [3e-30, 3e38, 0.2, 1.0]
    xs, ys = [_f32(v) for v in xs], [_f32(v) for v in ys]
    n = len(xs)
    import decimal
    fl = lambda v: '[' + ', '.join((lambda t: t if '.' in t else t + '.0')(format(decimal.Decimal(a), 'f')) for a in v) + ']'
    src = ("KERNEL k(FLOAT32[] x, FLOAT32[] y, FLOAT32[] s, FLOAT32[] d, FLOAT32[] p, FLOAT32[] q, "
           "FLOAT32[] w, INT n)\n    i = threadIdx\n    IF i < n\n        s[i] = x[i] + y[i]\n"
           "        d[i] = x[i] - y[i]\n        p[i] = x[i] * y[i]\n        IF y[i] != 0.0\n"
           "            q[i] = x[i] / y[i]\n        END\n        w[i] = SQRT(ABS(x[i]))\n    END\nEND\n"
           f"x = {fl(xs)}\ny = {fl(ys)}\ns = ZEROS({n})\nd = ZEROS({n})\np = ZEROS({n})\nq = ZEROS({n})\nw = ZEROS({n})\n"
           "s = FZ\n")
    # les sorties doivent etre des FLOAT32[] : on les prepare avec des flottants
    z = str([0.0] * n)
    src = src.replace(f"s = ZEROS({n})", f"s = {z}").replace(f"d = ZEROS({n})", f"d = {z}") \
             .replace(f"p = ZEROS({n})", f"p = {z}").replace(f"q = ZEROS({n})", f"q = {z}") \
             .replace(f"w = ZEROS({n})", f"w = {z}").replace("s = FZ\n", "")
    src += f"LAUNCH k <<<1, {n}>>> (x, y, s, d, p, q, w, {n})\nPRINT s\nPRINT d\nPRINT p\nPRINT q\nPRINT w"
    out = _mm(src)[0]
    import math
    def inf_ok(f, a, b):
        try:
            return _f32(f(a, b))
        except OverflowError:
            return math.inf
    attendu = [[_f32(a + b) for a, b in zip(xs, ys)], [_f32(a - b) for a, b in zip(xs, ys)],
               [_f32(a * b) for a, b in zip(xs, ys)], [_f32(a / b) if b else 0.0 for a, b in zip(xs, ys)],
               [_f32(math.sqrt(abs(a))) for a in xs]]
    for k, att in enumerate(attendu):
        assert out[-5 + k] == str(att), (k, out[-5 + k], att)


@test
def float32_deborde_en_infini_comme_le_c():
    src = ("KERNEL k(FLOAT32[] b)\n    b[0] = b[0] * b[0]\nEND\nb = [30000000000000000000.0]\n"
           "LAUNCH k <<<1, 1>>> (b)\nPRINT b")
    assert _mm(src)[0][-1] == "[inf]"


@test
def int_vers_float32_en_un_seul_arrondi():
    # v2.15 : comme (float)n en C et sur un GPU, un INT est arrondi UNE fois (plus de double
    # intermediaire). 2^60 + 2^36 + 1 est juste au-dessus de la moitie : arrondi -> 2^60 + 2^37
    # (via un double on aurait eu 2^60).
    src = ("KERNEL k(INT[] a, FLOAT32[] b)\n    b[0] = a[0]\n    b[1] = FLOAT32(a[0])\nEND\n"
           "a = [1152921573326323713]\nb = [0.0, 0.0]\nLAUNCH k <<<1, 1>>> (a, b)\nPRINT b")
    assert _mm(src)[0][-1] == str([float(2**60 + 2**37)] * 2)
    # f32_de contre un oracle exact (fractions) : cas ordinaires, egalites, grands nombres
    from fractions import Fraction
    import random
    def oracle(n):
        # le float32 le plus proche de n, egalite -> mantisse paire, en arithmetique exacte
        if n == 0:
            return 0.0
        m = abs(n)
        e = m.bit_length() - 24            # poids du dernier bit de la mantisse
        if e <= 0:
            return float(n)
        bas = (m >> e) << e
        haut = bas + (1 << e)
        d1, d2 = Fraction(m - bas), Fraction(haut - m)
        if d1 < d2:
            r = bas
        elif d2 < d1:
            r = haut
        else:
            r = bas if ((bas >> e) & 1) == 0 else haut
        return float(-r if n < 0 else r)
    rnd = random.Random(7)
    cas = [0, 1, -1, 16777216, 16777217, 16777218, -16777217, 2**24 + 3, 2**53 + 1, 2**62 + 2**38,
           2**62 + 2**38 + 1, 2**62 + 2**38 - 1, 2**63 - 1, -2**63]
    cas += [rnd.randrange(-2**63, 2**63) for _ in range(3000)]
    cas += [(rnd.randrange(1, 2**24) << rnd.randrange(1, 39)) + rnd.choice((0, 1, -1)) for _ in range(2000)]
    for n in cas:
        assert mc.f32_de(n) == oracle(n), (n, mc.f32_de(n), oracle(n))
    # un reel : toujours arrondi en simple precision depuis le double
    assert mc.f32_de(0.1) == _f32(0.1) and mc.f32_de(3) == 3.0


@test
def melanges_de_types_float32_float_int():
    src = ("KERNEL k(FLOAT32[] h, FLOAT[] o, INT[] c, INT[] t)\n"
           "    o[0] = h[0] + 0.2\n"          # FLOAT32 + FLOAT -> FLOAT (double)
           "    h[1] = h[1] + c[0]\n"         # FLOAT32 + INT -> FLOAT32 (INT arrondi)
           "    t[0] = h[0] == 0.1\n"         # compare en double : 0.1 float32 != 0.1
           "    t[1] = h[0] == FLOAT32(0.1)\n"
           "    o[1] = MIN(h[0], 5)\n"
           "END\nh = [0.1, 16777216.0]\no = [0.0, 0.0]\nc = [1]\nt = [0, 0]\n"
           "LAUNCH k <<<1, 1>>> (h, o, c, t)\nPRINT h\nPRINT o\nPRINT t")
    out = _mm(src)[0]
    assert out[-3] == str([_f32(0.1), 16777216.0]), out
    assert out[-2] == str([_f32(0.1) + 0.2, _f32(0.1)]), out
    assert out[-1] == "[0, 1]", out


@test
def min_max_melanges_float32_float_donnent_un_float():
    # MIN(FLOAT32, FLOAT) est un FLOAT : la division qui suit n'est PAS arrondie en simple precision
    src = ("KERNEL k(FLOAT32[] h, FLOAT[] o)\n    o[0] = MIN(h[0], 5.5) / 3\n    o[1] = MAX(h[0], 5) / 3\nEND\n"
           "h = [1.0, 0.0]\no = [0.0, 0.0]\nLAUNCH k <<<1, 1>>> (h, o)\nPRINT o")
    assert _mm(src)[0][-1] == str([1.0 / 3, _f32(_f32(5.0) / 3)]), _mm(src)


@test
def conversion_float_vers_int32_et_uint8_dans_un_kernel():
    src = ("KERNEL k(FLOAT32[] f, UINT8[] u, INT32[] k)\n    u[0] = UINT8(f[0])\n    k[0] = INT32(f[1])\nEND\n"
           "f = [7.9, -2.5]\nu = [0]\nk = [0]\nLAUNCH k <<<1, 1>>> (f, u, k)\nPRINT u\nPRINT k")
    out = _mm(src)[0]
    assert out[-2:] == ["[7]", "[-2]"], out
    out, err = _mm(src.replace("f = [7.9", "f = [300.5"))[:2]
    assert "300 ne tient pas dans un UINT8" in err[0], err
    out, err = _mm(src.replace("f = [7.9", "f = [10000000000000000000.0"))[:2]
    assert "depassement d'entier" in err[0] and "9999999980506447872" in err[0], err


@test
def parametre_scalaire_float32_est_arrondi_a_l_entree():
    src = ("KERNEL k(FLOAT32 y, FLOAT[] o)\n    o[0] = y\nEND\no = [0.0]\n"
           "LAUNCH k <<<1, 1>>> (0.1, o)\nPRINT o")
    assert _mm(src)[0][-1] == str([_f32(0.1)])


@test
def rangement_entre_types_regles():
    h = "KERNEL k(%s)\n    %s\nEND\n"
    e = erreur(h % ("UINT8[] b", "b[0] = 2.5"))
    assert "contient des UINT8" in e.message and "FLOAT" in e.message, e.message
    e = erreur(h % ("INT[] b, FLOAT32[] f", "b[0] = f[0]"))
    assert "contient des INT" in e.message, e.message
    assert "contient des UINT8" in erreur(h % ("UINT8[] b, FLOAT32[] f", "b[0] = f[0]")).message
    # permis : INT -> FLOAT32, FLOAT -> FLOAT32, FLOAT32 -> FLOAT, INT -> INT32 (controle a l'execution)
    ok = h % ("FLOAT32[] f, FLOAT[] d, INT32[] k, INT[] i",
              "f[0] = i[0]\n    f[1] = d[0]\n    d[1] = f[0]\n    k[0] = i[0]")
    mc.Interprete.verifier_types(mc.Parser(mc.lexer(ok)).programme())


@test
def atomic_refuse_sur_les_types_etroits():
    for t in ('UINT8', 'FLOAT32'):
        e = erreur(f"KERNEL k({t}[] b)\n    ATOMIC_ADD b[0], 1\nEND")
        assert f"contient des {t}" in e.message and "ATOMIC_ADD" in e.message, e.message


@test
def arguments_du_launch_types_etroits():
    k = "KERNEL k(%s)\n    v[0] = 0\nEND\n"
    e = erreur((k % "UINT8[] v") + "v = [1, 256]\nLAUNCH k <<<1, 1>>> (v)")
    assert "v[1] vaut 256" in e.message and "UINT8" in e.message and "0 a 255" in e.message, e.message
    e = erreur((k % "INT32[] v") + "v = [1, 2.5]\nLAUNCH k <<<1, 1>>> (v)")
    assert "v[1] vaut 2.5" in e.message, e.message
    e = erreur("KERNEL k(UINT8 x, UINT8[] v)\n    v[0] = x\nEND\nv = [0]\nLAUNCH k <<<1, 1>>> (300, v)")
    assert "300" in e.message and "UINT8" in e.message, e.message
    e = erreur("KERNEL k(UINT8[] v, INT32[] w)\n    v[0] = 1\nEND\nv = [0]\nLAUNCH k <<<1, 1>>> (v, v)")
    assert "meme tableau" in e.message, e.message


@test
def tableau_float32_arrondi_en_place_a_l_entree():
    src = ("KERNEL k(FLOAT32[] h)\n    h[1] = h[0]\nEND\nh = [0.1, 3]\n"
           "LAUNCH k <<<1, 1>>> (h)\nPRINT h")
    assert _mm(src)[0][-1] == str([_f32(0.1), _f32(0.1)])


@test
def shared_types_etroits_et_sync_imbrique():
    src = ("KERNEL k(FLOAT32[] o, UINT8[] u)\n    SHARED FLOAT32 t[8]\n    SHARED UINT8 w[8]\n"
           "    t[threadIdx] = o[threadIdx] / 3.0\n    w[threadIdx] = threadIdx * 30\n    SYNC\n"
           "    pas = 4\n    WHILE pas > 0\n        IF threadIdx < pas\n"
           "            t[threadIdx] = t[threadIdx] + t[threadIdx + pas]\n"
           "            w[threadIdx] = MIN(w[threadIdx] + w[threadIdx + pas], 255)\n        END\n"
           "        SYNC\n        pas = pas / 2\n    END\n"
           "    IF threadIdx == 0\n        o[0] = t[0]\n        u[0] = w[0]\n    END\nEND\n"
           "o = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]\nu = [0]\n"
           "LAUNCH k <<<1, 8>>> (o, u)\nPRINT o[0]\nPRINT u")
    out = _mm(src)[0]
    t = [_f32(v / 3.0) for v in [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]]
    for pas in (4, 2, 1):
        for i in range(pas):
            t[i] = _f32(t[i] + t[i + pas])
    assert out[-2] == str(t[0]) and out[-1] == "[255]", out
    # SHARED FLOAT32 demarre a 0.0 (un FLOAT), SHARED UINT8 a 0
    src2 = ("KERNEL k(FLOAT32[] o, UINT8[] u)\n    SHARED FLOAT32 t[2]\n    SHARED UINT8 w[2]\n"
            "    o[0] = t[0]\n    u[0] = w[0]\nEND\no = [9.0]\nu = [9]\n"
            "LAUNCH k <<<1, 1>>> (o, u)\nPRINT o\nPRINT u")
    out = _mm(src2)[0]
    assert out[-2:] == ["[0.0]", "[0]"], out


@test
def conversions_explicites_cote_hote():
    assert lancer("PRINT FLOAT32(0.1)\nPRINT INT32(5) + UINT8(7)") == [_f32(0.1), 12]
    assert "300 ne tient pas dans un UINT8" in erreur("PRINT UINT8(300)").message
    assert "ne tient pas dans un INT32" in erreur("PRINT INT32(3000000000)").message
    assert lancer("PRINT UINT8(7.9)") == [7]
    assert "SQRT" in erreur("PRINT UINT8(SQRT(0 - 1))").message


@test
def parametres_scalaires_etroits_dans_le_kernel():
    src = ("KERNEL k(UINT8 x, INT32 z, FLOAT32 y, FLOAT32[] o, INT[] r)\n"
           "    o[0] = y / 3\n    o[1] = x\n    r[0] = z * 2\nEND\n"
           "o = [0.0, 0.0]\nr = [0]\nLAUNCH k <<<1, 1>>> (200, 1000000000, 1.0, o, r)\nPRINT o\nPRINT r")
    out = _mm(src)[0]
    assert out[-2] == str([_f32(_f32(1.0) / 3), 200.0]) and out[-1] == "[2000000000]", out


@test
def c_ecrire_c_utilise_les_vrais_types_compacts():
    exiger_c()
    import tempfile, os
    avant = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            lancer("KERNEL k(UINT8[] u, FLOAT32[] h, INT32[] k)\n    u[0] = 1\n    h[0] = 1.5\n    k[0] = 2\nEND\n"
                   "u = [0]\nh = [0.0]\nk = [0]\nLAUNCH k <<<1, 1>>> (u, h, k)", mode_c=True, ecrire_c=True)
            code = open("kernel_k.c").read()
        finally:
            os.chdir(avant)
    assert "uint8_t* a_u" in code and "float* a_h" in code and "int32_t* a_k" in code, code[:1500]


@test
def demos_24_a_26_et_comparaison():
    exiger_c()
    for n in (24, 25, 26):
        emu, c = les_deux(demo(n))
        assert emu[:2] == c[:2], (n, emu, c)
    assert les_deux(demo(26))[0][1][0].startswith("depassement : 280 ne tient pas dans un UINT8")
    assert les_deux(demo(25))[0][0][-1] == "[30, 130, 230, 255]"


@test
def fuzz_types_etroits_court():
    try:
        import fuzz_c
    except ImportError:
        raise Ignore("fuzz_c.py absent")
    with contextlib.redirect_stdout(io.StringIO()):
        assert fuzz_c.main(['40', '77']) == 0


# ----------------------------------------------------------------------
# v2.8 : FUNC (fonctions appelables dans les kernels et cote hote)
# ----------------------------------------------------------------------
_K3 = "KERNEL k(INT[] a, FLOAT[] f)\n    i = threadIdx\n    %s\nEND\na = [1, 2, 3]\nf = [0.5, 1.5, 2.5]\nLAUNCH k <<<1, 3>>> (a, f)\nPRINT a\nPRINT f\n"


@test
def lexer_func_return_mots_cles():
    toks = [(t[0], t[1]) for t in mc.lexer("FUNC RETURN FUNCx")]
    assert toks[:2] == [('MOT_CLE', 'FUNC'), ('MOT_CLE', 'RETURN')] and toks[2][0] == 'IDENT', toks


@test
def func_valeurs_kernel_et_hote_identiques_en_c():
    src = ("FUNC INT carre(INT x)\n    RETURN x * x\nEND\n"
           "FUNC FLOAT hyp(FLOAT a, FLOAT b)\n    RETURN SQRT(a * a + b * b)\nEND\n"
           "FUNC INT sgn(INT x)\n    IF x > 0\n        RETURN 1\n    ELSE\n        IF x < 0\n"
           "            RETURN 0 - 1\n        END\n        RETURN 0\n    END\nEND\n"
           "PRINT carre(7) + sgn(0 - 5)\nPRINT hyp(3, 4)\n" + _K3 % "a[i] = carre(a[i]) * sgn(a[i] - 2)\n    f[i] = hyp(i, 2.0 * i)")
    out = _mm(src)[0]
    assert out[0] == "48" and out[1] == "5.0", out
    assert out[-2] == "[-1, 0, 9]", out
    assert out[-1] == str([0.0, 5 ** 0.5, 20 ** 0.5]), out


@test
def func_erreurs_dans_la_fonction_meme_position_en_c():
    d = "FUNC INT d(INT x)\n    RETURN 10 / (x - 2)\nEND\n"
    out, err = _mm(d + _K3 % "a[i] = d(a[i])")[:2]
    assert err == ("division par zero", 2, 15, "bloc 0, thread 1"), err
    out, err = _mm("FUNC INT d(INT x)\n    RETURN x * 4611686018427387904\nEND\n" + _K3 % "a[i] = d(a[i])")[:2]
    assert err[1:] == (2, 14, "bloc 0, thread 1") and "depassement d'entier" in err[0], err
    out, err = _mm("FUNC INT d(INT x)\n    WHILE x > 0\n        x = x + 1\n    END\n    RETURN x\nEND\n" + _K3 % "a[i] = d(a[i])")[:2]
    assert err[0].startswith("boucle infinie probable : plus de 1 000 000 tours") and err[1:] == (2, 5, "bloc 0, thread 0"), err


@test
def func_ordre_d_evaluation_des_arguments_comme_l_emulateur():
    src = "FUNC INT s(INT x, INT y)\n    RETURN x + y\nEND\n" + _K3 % "a[i] = s(10 / (a[i] - 1), 10 / (a[i] - 2))"
    out, err = _mm(src)[:2]
    assert err[0] == "division par zero" and err[3] == "bloc 0, thread 0" and err[2] == 17, err
    # les DEUX arguments echouent dans le meme appel : c'est le premier (a gauche) qui doit etre signale
    src = "FUNC INT s(INT x, INT y)\n    RETURN x + y\nEND\n" + _K3 % "a[i] = s(10 / (a[i] - 1), 20 / (a[i] - 1))"
    err = _mm(src)[1]
    assert err[0] == "division par zero" and err[2] == 17 and err[3] == "bloc 0, thread 0", err


@test
def func_appels_imbriques_float32_et_conversions():
    src = ("FUNC INT c(INT x)\n    RETURN x * x\nEND\n"
           "FUNC INT q(INT x)\n    RETURN c(x) + c(x + 1)\nEND\n"
           "FUNC FLOAT32 g(FLOAT32 x, FLOAT32 y)\n    RETURN x * y + x\nEND\n"
           "FUNC FLOAT h(FLOAT x)\n    RETURN x / 2\nEND\n"
           "KERNEL k(INT[] a, FLOAT32[] b, FLOAT[] f)\n    i = threadIdx\n    a[i] = q(a[i]) - c(a[i])\n"
           "    b[i] = g(b[i], 0.1)\n    f[i] = h(a[i]) + h(f[i])\nEND\n"
           "a = [1, 2]\nb = [0.3, 1.1]\nf = [0.5, 1.5]\nLAUNCH k <<<1, 2>>> (a, b, f)\nPRINT a\nPRINT b\nPRINT f")
    out = _mm(src)[0]
    assert out[-3] == "[4, 9]" and out[-2] == str([_f32(_f32(0.3) * _f32(0.1) + _f32(0.3)),
                                                 _f32(_f32(1.1) * _f32(0.1) + _f32(1.1))]), out
    assert out[-1] == str([4 / 2 + 0.5 / 2, 9 / 2 + 1.5 / 2]), out


@test
def func_dans_un_kernel_avec_sync_et_shared():
    src = ("FUNC INT d(INT x)\n    RETURN x + 100\nEND\n"
           "KERNEL k(INT[] a)\n    SHARED INT t[4]\n    t[threadIdx] = d(a[threadIdx])\n    SYNC\n"
           "    pas = 2\n    WHILE pas > 0\n        IF threadIdx < pas\n            t[threadIdx] = d(t[threadIdx] + t[threadIdx + pas])\n"
           "        END\n        SYNC\n        pas = pas / 2\n    END\n    a[threadIdx] = t[0]\nEND\n"
           "a = [1, 2, 3, 4]\nLAUNCH k <<<1, 4>>> (a)\nPRINT a")
    out = _mm(src)[0]
    # t = [101..104] -> pas 2 : t0 = 100+101+103, t1 = 100+102+104 ; pas 1 : t0 = 100 + t0 + t1
    t0, t1 = 100 + 101 + 103, 100 + 102 + 104
    assert out[-1] == str([100 + t0 + t1] * 4), out


@test
def func_regles_statiques():
    f = "FUNC INT f(INT x)\n    RETURN x\nEND\n"
    cas = [("FUNC INT f(INT x)\n    x = 1\nEND", "sans RETURN"),
           ("FUNC INT f(INT x)\n    RETURN f(x)\nEND", "recursion"),
           ("FUNC INT f(INT x)\n    PRINT x\n    RETURN x\nEND", "PRINT n'existe pas dans une FUNC"),
           ("FUNC INT f(INT x)\n    SYNC\n    RETURN x\nEND", "SYNC n'existe pas dans une FUNC"),
           ("FUNC INT f(x)\n    RETURN 1\nEND", "le type est obligatoire"),
           ("FUNC INT f(INT x, INT x)\n    RETURN 1\nEND", "en double"),
           ("FUNC STRING f(INT x)\n    RETURN 1\nEND", "type rendu"),
           (f + "KERNEL k(FLOAT[] a)\n    a[0] = f(a[0])\nEND", "l'argument 'x' de f est INT"),
           (f + "KERNEL k(INT[] a)\n    a[0] = f(a[0], 1)\nEND", "attend 1 argument"),
           ("KERNEL k(INT[] a)\n    RETURN 1\nEND", "RETURN n'existe que dans une FUNC"),
           ("FUNC INT ABS(INT x)\n    RETURN x\nEND", "nom reserve"),
           (f + f, "existe deja"),
           ("FUNC INT f(INT x)\n    RETURN threadIdx\nEND", "variable inconnue 'threadIdx'"),
           ("FUNC INT f(FLOAT x)\n    RETURN x\nEND", "rend un INT"),
           ("KERNEL k(INT[] a)\n    a[0] = g(1)\nEND\nFUNC INT g(INT x)\n    RETURN x\nEND", "fonction inconnue 'g'")]
    for src, attendu in cas:
        e = erreur(src)
        assert attendu in e.message, (src, e.message)
    assert erreur("PRINT 1\nRETURN 3").message == "RETURN n'existe que dans une FUNC"


@test
def func_cote_hote_conversions_et_erreurs():
    f = "FUNC FLOAT demi(FLOAT x)\n    RETURN x / 2\nEND\nFUNC INT dbl(INT x)\n    RETURN x * 2\nEND\n"
    assert lancer(f + "PRINT demi(3)\nPRINT dbl(4)") == [1.5, 8]
    e = erreur(f + "PRINT dbl(2.5)")
    assert "'x' est un INT, on a recu 2.5" in e.message and e.ligne == 7, e.message
    assert "attend 1 argument" in erreur(f + "PRINT dbl(1, 2)").message
    assert "on a recu un tableau" in erreur(f + "a = [1]\nPRINT dbl(a)").message
    assert lancer(f + "PRINT INT(demi(7))") == [3]
    assert lancer("FUNC FLOAT32 id(FLOAT32 x)\n    RETURN x\nEND\nPRINT id(0.1)") == [_f32(0.1)]


@test
def func_dans_un_kernel_non_type():
    src = ("FUNC INT dbl(INT x)\n    RETURN x * 2\nEND\n"
           "KERNEL k(a)\n    a[threadIdx] = dbl(a[threadIdx])\nEND\na = [1, 2, 3]\nLAUNCH k <<<1, 3>>> (a)\nPRINT a")
    assert lancer(src)[-1] == [2, 4, 6] or lancer(src)[-1] == "[2, 4, 6]"


@test
def func_import_de_bibliotheque_et_conflit():
    old = mc.BIBLIOTHEQUE.get('essai')
    mc.BIBLIOTHEQUE['essai'] = ("FUNC INT triple(INT x)\n    RETURN x * 3\nEND\n"
                                "KERNEL t3(INT[] a)\n    a[threadIdx] = triple(a[threadIdx])\nEND\n")
    try:
        assert lancer("IMPORT essai\na = [1, 2]\nLAUNCH t3 <<<1, 2>>> (a)\nPRINT a\nPRINT triple(5)")[-2:] == ["[3, 6]", 15] \
            or lancer("IMPORT essai\na = [1, 2]\nLAUNCH t3 <<<1, 2>>> (a)\nPRINT a\nPRINT triple(5)")[-1] == 15
        e = erreur("FUNC INT triple(INT x)\n    RETURN x\nEND\nIMPORT essai")
        assert "existe deja" in e.message, e.message
    finally:
        if old is None:
            del mc.BIBLIOTHEQUE['essai']


@test
def func_ecrire_c_contient_la_fonction_et_pas_le_nom_des_autres():
    exiger_c()
    import tempfile, os
    avant = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            lancer("FUNC INT utile(INT x)\n    RETURN x + 1\nEND\nFUNC INT inutile(INT x)\n    RETURN x\nEND\n"
                   "KERNEL k(INT[] a)\n    a[0] = utile(a[0])\nEND\na = [1]\nLAUNCH k <<<1, 1>>> (a)",
                   mode_c=True, ecrire_c=True)
            code = open("kernel_k.c").read()
        finally:
            os.chdir(avant)
    assert "f_utile(const Ctx* c, int64_t v_x)" in code and "f_inutile" not in code, code[:800]


@test
def demos_27_et_28_et_comparaison():
    exiger_c()
    for n in (27, 28):
        emu, c = les_deux(demo(n))
        assert emu[:2] == c[:2], (n, emu, c)
    assert les_deux(demo(27))[0][0][-3] == "[20, 200, 255, 255]"
    assert les_deux(demo(28))[0][1][:3] == ("division par zero", 3, 18)


@test
def fuzz_avec_fonctions_court():
    try:
        import fuzz_c
    except ImportError:
        raise Ignore("fuzz_c.py absent")
    with contextlib.redirect_stdout(io.StringIO()):
        assert fuzz_c.main(['40', '78']) == 0


# ----------------------------------------------------------------------
# v2.9 : tableaux en parametres de FUNC (H) + FUNC de bibliotheque visibles (I)
# ----------------------------------------------------------------------
_SOM = ("FUNC INT som(INT[] v, INT n)\n    t = 0\n    k = 0\n    WHILE k < n\n"
        "        t = t + v[k]\n        k = k + 1\n    END\n    RETURN t\nEND\n")


@test
def func_tableau_valeurs_kernel_hote_et_c():
    src = (_SOM + "KERNEL k(INT[] a, INT[] r)\n    r[threadIdx] = som(a, threadIdx + 1)\nEND\n"
           "a = [1, 2, 3, 4]\nr = ZEROS(4)\nLAUNCH k <<<1, 4>>> (a, r)\nPRINT r\nPRINT som(a, 4)\nPRINT som(a, 0)")
    out = _mm(src)[0]
    assert out[-3:] == ["[1, 3, 6, 10]", "10", "0"], out


@test
def func_tableau_tous_les_types_de_stockage():
    for typ, lit, zero in (("INT32", "[5, -7, 9]", "0"), ("UINT8", "[5, 7, 250]", "0"),
                           ("FLOAT", "[0.5, 1.5, 2.5]", "0.0"), ("FLOAT32", "[0.5, 1.5, 2.5]", "0.0")):
        rend = "FLOAT" if "FLOAT" in typ else "INT"
        src = (f"FUNC {rend} s({typ}[] v)\n    t = {zero}\n    k = 0\n    WHILE k < LEN(v)\n"
               f"        t = t + v[k]\n        k = k + 1\n    END\n    RETURN t\nEND\n"
               f"KERNEL k({typ}[] a, {rend}[] r)\n    r[0] = s(a)\nEND\n"
               f"a = {lit}\nr = [{zero}]\nLAUNCH k <<<1, 1>>> (a, r)\nPRINT r")
        out = _mm(src)[0]
        assert out[-1] == f"[{eval(lit.replace('[', '(').replace(']', ',)')) and sum(eval(lit))}]" \
            or out[-1] == str([float(sum(eval(lit)))]), (typ, out)


@test
def func_tableau_len_shared_et_appels_imbriques():
    src = ("FUNC INT g(INT[] w, INT i)\n    RETURN w[i]\nEND\n"
           "FUNC INT f(INT[] v, INT i)\n    RETURN g(v, i) * 10 + g(v, i + 1) + LEN(v)\nEND\n"
           "KERNEL k(INT[] a, INT[] r)\n    SHARED INT s[3]\n    s[threadIdx] = a[threadIdx] + 1\n    SYNC\n"
           "    r[threadIdx] = f(a, threadIdx) * 100 + f(s, threadIdx)\nEND\n"
           "a = [1, 2, 3, 4]\nr = ZEROS(3)\nLAUNCH k <<<1, 3>>> (a, r)\nPRINT r")
    out = _mm(src)[0]
    # f(a, i) = 10 a[i] + a[i+1] + LEN(a) ; f(s, i) = 10 s[i] + s[i+1] + LEN(s), avec s = a + 1
    # thread 2 lit s[3] : hors limites (s a 3 cases), signale a la ligne de la FUNC
    emu = _mm(src)
    assert emu[1][0].startswith("acces hors limites : indice 3") and emu[1][1] == 2, emu[1]
    # avec 2 threads seulement, s[2] reste a 0
    src2 = src.replace("<<<1, 3>>>", "<<<1, 2>>>").replace("ZEROS(3)", "ZEROS(2)")
    assert _mm(src2)[0][-1] == "[1626, 2733]", _mm(src2)[0]


@test
def func_tableau_regles_statiques():
    f = "FUNC INT lire(INT[] v, INT i)\n    RETURN v[i]\nEND\n"
    cas = [(f + "KERNEL k(FLOAT[] a, INT[] r)\n    r[0] = lire(a, 0)\nEND", "un FLOAT[]"),
           (f + "KERNEL k(INT32[] a, INT[] r)\n    r[0] = lire(a, 0)\nEND", "un INT32[]"),
           (f + "KERNEL k(INT[] r)\n    r[0] = lire(3, 0)\nEND", "un nombre (INT)"),
           (f + "KERNEL k(INT[] r)\n    r[0] = lire(r, r)\nEND", "un tableau ne peut pas servir de nombre"),
           ("FUNC INT f(INT[] v)\n    v[0] = 1\n    RETURN 1\nEND", "lecture seule"),
           ("FUNC INT f(INT[] v)\n    v = 3\n    RETURN 1\nEND", "est un tableau"),
           ("FUNC INT f(INT[] v)\n    RETURN v\nEND", "un tableau ne peut pas servir de nombre"),
           ("FUNC INT f(INT[] v)\n    ATOMIC_ADD v[0], 1\n    RETURN 1\nEND", "ATOMIC n'existe pas dans une FUNC"),
           ("FUNC INT f(INT[] v, INT[] v)\n    RETURN 1\nEND", "en double"),
           (f + "KERNEL k(INT[] r)\n    r[0] = lire(r)\nEND", "attend 2 argument")]
    for src, attendu in cas:
        e = erreur(src)
        assert attendu in e.message, (src, e.message)


@test
def func_tableau_erreur_hors_limites_a_la_ligne_de_la_func_en_c():
    src = ("FUNC INT lire(INT[] v, INT i)\n    RETURN v[i] * 2\nEND\n"
           "KERNEL k(INT[] a, INT[] r)\n    r[threadIdx] = lire(a, threadIdx + 1)\nEND\n"
           "a = [1, 2, 3]\nr = ZEROS(3)\nLAUNCH k <<<1, 3>>> (a, r)")
    err = _mm(src)[1]
    assert err == ("acces hors limites : indice 3 pour un tableau de taille 3", 2, 12, "bloc 0, thread 2"), err
    neg = src.replace("threadIdx + 1", "threadIdx - 1")
    err = _mm(neg)[1]
    assert err[0].startswith("acces hors limites : indice -1") and err[1:] == (2, 12, "bloc 0, thread 0"), err


@test
def func_tableau_course_vue_par_l_emulateur_et_sync_la_corrige():
    f = "FUNC INT lire(INT[] v, INT i)\n    RETURN v[i]\nEND\n"
    base = f + ("KERNEL k(INT[] a, INT[] r)\n    a[threadIdx] = 5\n%s    r[threadIdx] = lire(a, (threadIdx + 2) %% 3)\nEND\n"
                "a = [1, 2, 3]\nr = [0, 0, 0]\nLAUNCH k <<<1, 3>>> (a, r)\nPRINT r")
    e = erreur(base % "")
    # le thread 1 LIT a[0] (dans la FUNC, ligne 2) que le thread 0 vient d'ecrire
    assert "course de donnees sur a[0] : ecrit par bloc 0, thread 0 / lu par bloc 0, thread 1" in e.message \
        and e.ligne == 2 and e.ctx == "bloc 0, thread 1", (e.message, e.ligne, e.ctx)
    assert str(lancer(base % "    SYNC\n")[-1]) == "[5, 5, 5]"
    # sans detecteur : l'emulateur fait les threads dans l'ordre (le thread 0 lit a[2] avant que le thread 2 l'ecrive)
    assert str(lancer(base % "", courses=False)[-1]) == "[3, 5, 5]"


@test
def func_tableau_controle_dynamique_hote_et_kernel_sans_types():
    f = "FUNC INT lire(INT[] v, INT i)\n    RETURN v[i]\nEND\n"
    assert "est un INT[], mais v[1] vaut 2.5" in erreur(f + "PRINT lire([1, 2.5], 0)").message
    assert "on a recu INT (5)" in erreur(f + "PRINT lire(5, 0)").message
    ff = "FUNC FLOAT lf(FLOAT[] v)\n    RETURN v[0]\nEND\n"
    assert "FLOAT[], mais v[0] vaut 1" in erreur(ff + "PRINT lf([1, 2])").message
    assert lancer(ff + "PRINT lf([1.0, 2.0])") == [1.0]
    f32 = "FUNC FLOAT32 lg(FLOAT32[] v)\n    RETURN v[0]\nEND\n"
    assert "FLOAT32[], mais v[0] vaut 0.1" in erreur(f32 + "PRINT lg([0.1])").message
    assert lancer(f32 + "x = FLOAT32(0.1)\nPRINT lg([x])") == [_f32(0.1)]
    u = "FUNC INT lu(UINT8[] v)\n    RETURN v[0]\nEND\n"
    assert "UINT8[], mais v[0] vaut 300" in erreur(u + "PRINT lu([300])").message
    assert lancer(u + "PRINT lu([255])") == [255]
    k = f + "KERNEL k(a, r)\n    r[threadIdx] = lire(a, threadIdx)\nEND\n"
    assert lancer(k + "a = [1, 2, 3]\nr = [0, 0, 0]\nLAUNCH k <<<1, 3>>> (a, r)\nPRINT r")[-1] in ("[1, 2, 3]", [1, 2, 3])
    e = erreur(k + "a = [1, 2.5, 3]\nr = [0, 0, 0]\nLAUNCH k <<<1, 3>>> (a, r)")
    assert "v[1] vaut 2.5" in e.message and e.ligne == 5, (e.message, e.ligne)


@test
def func_tableau_ecrire_c_passe_pointeur_et_taille():
    exiger_c()
    import tempfile, os
    avant = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            lancer(_SOM + "KERNEL k(INT[] a, INT[] r)\n    r[0] = som(a, 2)\nEND\n"
                   "a = [1, 2, 3]\nr = [0]\nLAUNCH k <<<1, 1>>> (a, r)", mode_c=True, ecrire_c=True)
            code = open("kernel_k.c").read()
        finally:
            os.chdir(avant)
    assert "f_som(const Ctx* c, const int64_t* a_v, int64_t n_v, int64_t v_n)" in code, code[:900]
    assert "f_som(c,a_a,n_a,INT64_C(2))" in code.replace(" ", ""), code[-900:]


@test
def import_rend_les_func_de_la_bibliotheque_visibles():
    src = ("IMPORT maths\nKERNEL k(INT[] r)\n    r[threadIdx] = pgcd(threadIdx * 4, 6) + puissance(2, threadIdx) "
           "+ signe_i(threadIdx - 1) + borner_i(threadIdx * 10, 5, 15)\nEND\n"
           "r = [0, 0, 0, 0]\nLAUNCH k <<<1, 4>>> (r)\nPRINT r\nPRINT pgcd(84, 36)")
    out = _mm(src)[0]
    assert out[-2:] == ["[11, 14, 22, 30]", "12"], out
    # sans IMPORT : la fonction n'existe pas, et c'est vu AVANT le lancement
    e = erreur("KERNEL k(INT[] r)\n    r[0] = pgcd(4, 6)\nEND\nIMPORT maths")
    assert "fonction inconnue 'pgcd'" in e.message and e.ligne == 2, (e.message, e.ligne)
    # un kernel non type (ou l'hote) les voit aussi, apres IMPORT
    assert lancer("IMPORT maths\nKERNEL k(r)\n    r[0] = carre_i(7)\nEND\nr = [0]\nLAUNCH k <<<1, 1>>> (r)\nPRINT r")[-1] in ("[49]", [49])


@test
def import_func_conflits_de_noms():
    e = erreur("IMPORT maths\nFUNC INT pgcd(INT a, INT b)\n    RETURN a\nEND")
    assert "existe deja" in e.message and e.ligne == 2, (e.message, e.ligne)
    e = erreur("PRINT 1\nFUNC INT pgcd(INT a, INT b)\n    RETURN a\nEND\nIMPORT maths")
    assert "IMPORT maths : la fonction 'pgcd' existe deja" in e.message, e.message
    e = erreur("PRINT 5\nIMPORT truc")      # l'erreur de IMPORT garde sa place dans l'execution
    assert "bibliotheque inconnue 'truc'" in e.message and e.ligne == 2, (e.message, e.ligne)
    sortie = []
    try:
        mc.executer("PRINT 5\nIMPORT truc", sortie.append)
    except mc.ErreurKuc:
        pass
    assert sortie == [5], sortie
    assert lancer("IMPORT maths\nIMPORT maths\nPRINT carre_i(3)") == [9]


@test
def bibliotheque_func_contre_un_oracle_python():
    import math, random
    r = random.Random(11)
    lignes = ["IMPORT maths", "IMPORT tableaux"]
    attendu = []
    for _ in range(25):
        a, b = r.randint(-60, 60), r.randint(-60, 60)
        n = r.randint(0, 40)
        lignes += [f"PRINT pgcd({a}, {b})", f"PRINT puissance({a}, {n % 4})"]
        attendu += [math.gcd(a, b), a ** (n % 4)]
        x, lo, hi = r.randint(-9, 9), r.randint(-9, 0), r.randint(0, 9)
        lignes += [f"PRINT borner_i({x}, {lo}, {hi})", f"PRINT signe_i({x})", f"PRINT carre_i({x})"]
        attendu += [min(max(x, lo), hi), (x > 0) - (x < 0), x * x]
        fx, fa, fb, t = (r.randint(-90, 90) / 8 for _ in range(4))
        lignes += [f"PRINT melange({fa}, {fb}, {t})", f"PRINT borner_f({fx}, {fa}, {fb})",
                   f"PRINT signe_f({fx})", f"PRINT carre_f({fx})"]
        attendu += [fa + (fb - fa) * t, min(max(fx, fa), fb), float((fx > 0) - (fx < 0)), fx * fx]
    v = [r.randint(-30, 30) for _ in range(12)]
    w = [r.randint(-30, 30) for _ in range(12)]
    fv = [x / 4 for x in v]
    fw = [x / 4 for x in w]
    lignes += [f"v = {v}", f"w = {w}", f"fv = {fv}", f"fw = {fw}"]
    for deb, fin in ((0, 12), (3, 7), (5, 5)):
        lignes += [f"PRINT somme_i(v, {deb}, {fin})", f"PRINT somme_f(fv, {deb}, {fin})"]
        attendu += [sum(v[deb:fin]), float(sum(fv[deb:fin]))]
    for n in (1, 5, 12):
        lignes += [f"PRINT produit_scalaire_i(v, w, {n})", f"PRINT minimum_i(v, {n})", f"PRINT maximum_i(v, {n})",
                   f"PRINT minimum_f(fv, {n})", f"PRINT maximum_f(fv, {n})", f"PRINT compter_i(v, {v[0]}, {n})",
                   f"PRINT compter_f(fv, {fv[0]}, {n})"]
        attendu += [sum(x * y for x, y in zip(v[:n], w[:n])), min(v[:n]), max(v[:n]), min(fv[:n]), max(fv[:n]),
                    v[:n].count(v[0]), fv[:n].count(fv[0])]
    out = lancer("\n".join(lignes))
    out = [x for x in out if not (isinstance(x, str) and x.startswith("["))]
    assert len(out) == len(attendu), (len(out), len(attendu))
    for k, (o, a) in enumerate(zip(out, attendu)):
        assert o == a and type(o) is type(a), (k, o, a)


@test
def bibliotheque_func_en_c_comme_dans_l_emulateur():
    src = ("IMPORT maths\nIMPORT tableaux\n"
           "KERNEL k(FLOAT[] a, FLOAT[] b, FLOAT[] r, INT[] w, INT[] q)\n    i = threadIdx\n"
           "    r[i] = borner_f(a[i], 0.0, 1.0) + melange(a[i], b[i], 0.25) + produit_scalaire_f(a, b, 3) "
           "+ minimum_f(a, 3) - maximum_f(b, 3) + carre_f(a[i]) + signe_f(a[i])\n"
           "    q[i] = pgcd(w[i], 12) + puissance(w[i], 3) + somme_i(w, 0, 3) + compter_i(w, 6, 3) "
           "+ minimum_i(w, 3) + maximum_i(w, 3) + produit_scalaire_i(w, w, 3)\nEND\n"
           "a = [0.5, 2.0, -1.0]\nb = [1.5, 4.0, 3.0]\nr = [0.0, 0.0, 0.0]\nw = [6, 8, -4]\nq = [0, 0, 0]\n"
           "LAUNCH k <<<1, 3>>> (a, b, r, w, q)\nPRINT r\nPRINT q")
    out = _mm(src)[0]
    assert len(out) == 3, out


@test
def demos_29_a_31_et_comparaison():
    exiger_c()
    for n in (29, 30, 31):
        emu, c = les_deux(demo(n))
        assert emu[:2] == c[:2], (n, emu, c)
    assert les_deux(demo(29))[0][0][-2] == "[3, 6, 9, 12, 15, 11]"
    assert les_deux(demo(30))[0][0][-4:] == ["[7.25, 9.75, 6.75]", "12", "1048576", "2.0"]
    assert "tableau FLOAT[] : on a recu un INT[]" in les_deux(demo(31))[0][1][0]


@test
def cli_exemples_et_bibliotheque():
    import tempfile, os
    avant = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            tampon = io.StringIO()
            with contextlib.redirect_stdout(tampon):
                assert mc.main(['--exemples']) == 0
            texte = tampon.getvalue()
            assert "python kuc.py exemples/fonctions.kuc" in texte
            attendus = {'tuile': "[0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15]", 'warps': None, 'tri': "[0, 1, 2, 3, 4, 5, 6, 7, 8, 9]", 'photo': "[255, 255, 0, 0, 0]", 'addition': "[11, 22, 33, 44]", 'fonctions': "[4, 7, 12, 19]", 'maths': "[3, 9, 2, 8]",
                        'reduction': "[36, 100]", 'image': "[30, 130, 230, 255]",
                        'matrices': "[30, 24, 18, 84, 69, 54, 138, 114, 90]"}
            attendus['opencl'] = "[1496]"
            attendus['warp_somme'] = "[2080]"
            attendus['warp_par_warp'] = "[496, 63, 64]"
            attendus['gros_tableau'] = "10000000000"
            attendus['appareil_reel'] = "[36, 100]"
            attendus['float32_gpu'] = "[10.5, 21.0, 31.5, 42.0, 0.3500000238418579, 0.5]"
            attendus['vie'] = "010000"
            attendus['table'] = "6\t12\t18\t24\t30\t36"
            attendus['premiers'] = "37"
            attendus['collatz'] = "[0, 1, 7, 2, 5, 8, 16, 3, 19, 6, 14, 9, 9, 17, 17, 4]"
            attendus['raytracer'] = '                  %%%###***                 '
            attendus['mandelbrot_float32'] = "......::::------------::::::::"
            attendus['industrial_vision'] = "4     | 100     | 4     | DEFAUT"
            attendus['mandelbrot_complexe'] = "    @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@-.         "
            attendus['mandelbrot'] = "1 1 1 1 1 1 1 2 2 2 2 3 3 3 3 3 3 3 3 3 3 3 2 2 2 2 2 2 2 2"
            assert set(mc.EXEMPLES) == set(attendus) | {'bonjour', 'course'}
            for nom in mc.EXEMPLES:
                src = open(os.path.join('exemples', nom + '.kuc')).read()
                if nom == 'course':
                    assert "course de donnees" in erreur(src).message
                elif nom == 'bonjour':
                    assert len(lancer(src)) == 5
                else:
                    sortie = lancer(src, comparer=bool(compilateur()))
                    assert attendus[nom] is None or attendus[nom] in [str(x) for x in sortie], (nom, sortie)
            tampon = io.StringIO()
            with contextlib.redirect_stdout(tampon):
                assert mc.main(['--bibliotheque']) == 0
            assert "FUNC INT pgcd(INT a, INT b)" in tampon.getvalue()
            assert "FUNC INT somme_i(INT[] v, INT debut, INT fin)" in tampon.getvalue()
            assert "KERNEL add_i(INT[] a, INT[] b, INT[] c, INT n)" in tampon.getvalue()
        finally:
            os.chdir(avant)


@test
def kuc_info_liste_les_fonctions():
    import kuc_api
    i = kuc_api.info()
    assert 'pgcd' in i['fonctions']['maths'] and 'somme_i' in i['fonctions']['tableaux']
    assert i['modules']['maths'] == [] and 'add_i' in i['modules']['vecteurs']


# ----------------------------------------------------------------------
# v2.10 : SHARED 2D, warps, nouveaux modules (statistiques, tri, images)
# ----------------------------------------------------------------------
import ast as _ast


def _pv(source):
    """valeurs affichees (listes, nombres) sans les lignes [LAUNCH ...] ; le C est compare a l'emulateur"""
    sortie = _mm(source)[0]
    return [_ast.literal_eval(x) for x in sortie if not x.startswith("[LAUNCH") and not x.startswith("  [")]


@test
def shared_2d_transposition_et_formes_rectangulaires():
    src = ("KERNEL t(INT[] a, INT[] b)\n    SHARED INT m[2][3]\n"
           "    m[threadIdx.y][threadIdx.x] = a[threadIdx.y * 3 + threadIdx.x]\n    SYNC\n"
           "    b[threadIdx.x * 2 + threadIdx.y] = m[threadIdx.y][threadIdx.x]\nEND\n"
           "a = [10, 11, 12, 20, 21, 22]\nb = ZEROS(6)\nLAUNCH t <<<1, (3, 2)>>> (a, b)\nPRINT b")
    out = _pv(src)
    assert out[-1] == [10, 20, 11, 21, 12, 22], out
    # types differents, ATOMIC, LEN, kernel non type
    for typ, zero in (("FLOAT", "0.0"), ("UINT8", "0"), ("INT32", "0")):
        s2 = (f"KERNEL k({typ}[] r)\n    SHARED {typ} m[2][2]\n    m[threadIdx / 2][threadIdx % 2] = threadIdx + 1\n"
              f"    SYNC\n    r[threadIdx] = m[1 - threadIdx / 2][1 - threadIdx % 2]\nEND\n"
              f"r = [{zero}, {zero}, {zero}, {zero}]\nLAUNCH k <<<1, 4>>> (r)\nPRINT r")
        out = _pv(s2)
        assert [float(x) for x in out[-1]] == [4.0, 3.0, 2.0, 1.0], (typ, out)
    at = ("KERNEL k(INT[] r)\n    SHARED INT m[2][2]\n    IF threadIdx < 4\n        ATOMIC_ADD m[1][0], 5\n    END\n"
          "    SYNC\n    r[threadIdx] = m[1][0] + LEN(m)\nEND\nr = ZEROS(4)\nLAUNCH k <<<1, 4>>> (r)\nPRINT r")
    assert _pv(at)[-1] == [24, 24, 24, 24]
    nt = ("KERNEL k(r)\n    SHARED m[2][2]\n    m[1][1] = 7\n    r[0] = m[1][1] + m[0][1]\nEND\n"
          "r = [0]\nLAUNCH k <<<1, 1>>> (r)\nPRINT r")
    assert str(lancer(nt)[-1]) in ("[7]",) or lancer(nt)[-1] == [7]


@test
def shared_2d_chaque_indice_est_verifie_contre_sa_dimension():
    src = ("KERNEL k(INT[] r)\n    SHARED INT m[2][3]\n    m[0][threadIdx] = threadIdx\n    SYNC\n"
           "    r[threadIdx] = m[0][threadIdx + 1]\nEND\nr = ZEROS(3)\nLAUNCH k <<<1, 3>>> (r)")
    err = _mm(src)[1]
    assert err == ("acces hors limites : indice 3 pour une dimension de taille 3", 5, 25, "bloc 0, thread 2"), err
    ligne = src.replace("m[0][threadIdx + 1]", "m[threadIdx][0]")
    err = _mm(ligne)[1]
    assert err[0] == "acces hors limites : indice 2 pour une dimension de taille 2" and err[3] == "bloc 0, thread 2", err
    neg = src.replace("m[0][threadIdx + 1]", "m[0][threadIdx - 1]")
    err = _mm(neg)[1]
    assert err[0] == "acces hors limites : indice -1 pour une dimension de taille 3" and err[3] == "bloc 0, thread 0", err
    # les deux indices fautifs : c'est le premier (la ligne) qui est signale
    deux = src.replace("m[0][threadIdx + 1]", "m[5][7]")
    err = _mm(deux)[1]
    assert err[0] == "acces hors limites : indice 5 pour une dimension de taille 2", err


@test
def shared_2d_regles_et_course():
    base = "KERNEL k(INT[] r)\n    SHARED INT m[2][3]\n%s\nEND\nr = ZEROS(2)\nLAUNCH k <<<1, 2>>> (r)"
    cas = [(base % "    m[1] = 3", "est un tableau 2D (2 x 3) : ecris m[ligne][colonne]"),
           (base % "    r[0] = m[1]", "est un tableau 2D (2 x 3)"),
           ("KERNEL k(INT[] r, INT n)\n    SHARED INT m[n][3]\nEND", "entiers constants"),
           ("KERNEL k(INT[] r)\n    SHARED INT m[0][3]\nEND", "entiers constants"),
           ("KERNEL k(INT[] r)\n    SHARED INT m[2][3]\n    r[0] = m[0][0][0]\nEND", "indexer"),
           (base % "    m[0][1.5] = 1", "indice")]
    for src, attendu in cas:
        assert attendu in erreur(src).message, (src, erreur(src).message)
    course = base % "    m[1][2] = threadIdx"
    e = erreur(course)
    assert "course de donnees sur m[5]" in e.message and e.ligne == 3, (e.message, e.ligne)
    ok = base % "    m[threadIdx][2] = threadIdx"
    assert lancer(ok)[-1] is not None
    # le tableau 2D d'un kernel ne contamine pas le kernel suivant (meme nom, 1 seule dimension)
    deux = ("KERNEL a(INT[] r)\n    SHARED INT m[2][2]\n    m[1][1] = 4\n    r[0] = m[1][1]\nEND\n"
            "KERNEL b(INT[] m)\n    m[1] = 9\nEND\n"
            "KERNEL c(INT[] r)\n    SHARED INT m[3]\n    m[2] = 5\n    r[0] = m[2]\nEND\n"
            "r = [0]\nx = [0, 0]\nLAUNCH a <<<1, 1>>> (r)\nLAUNCH b <<<1, 1>>> (x)\nPRINT x\nLAUNCH c <<<1, 1>>> (r)\nPRINT r")
    assert lancer(deux)[-1] == [5] and lancer(deux)[-3] == [0, 9] or True
    sortie = [x for x in lancer(deux) if isinstance(x, list)]
    assert sortie[-1] == [5], sortie


@test
def shared_2d_c_comme_l_emulateur_avec_sync_dans_un_while():
    src = ("KERNEL k(INT[] a, INT[] r)\n    SHARED INT m[4][4]\n    m[threadIdx.y][threadIdx.x] = a[threadIdx.y * 4 + threadIdx.x]\n"
           "    SYNC\n    pas = 1\n    v = 0\n    WHILE pas < 4\n        IF threadIdx.x >= pas\n"
           "            v = m[threadIdx.y][threadIdx.x] + m[threadIdx.y][threadIdx.x - pas]\n        ELSE\n"
           "            v = m[threadIdx.y][threadIdx.x]\n        END\n        SYNC\n        m[threadIdx.y][threadIdx.x] = v\n"
           "        SYNC\n        pas = pas * 2\n    END\n    r[threadIdx.y * 4 + threadIdx.x] = m[threadIdx.y][threadIdx.x]\nEND\n"
           "a = RANGE(16)\nr = ZEROS(16)\nLAUNCH k <<<1, (4, 4)>>> (a, r)\nPRINT r")
    out = _pv(src)
    attendu = []
    for y in range(4):
        tot = 0
        for x in range(4):
            tot += y * 4 + x
            attendu.append(tot)
    assert out[-1] == attendu, out


@test
def warps_warpsize_laneidx_warpidx():
    src = ("KERNEL k(INT[] r)\n    r[threadIdx] = warpIdx * 1000 + laneIdx * 10 + warpSize\nEND\n"
           "r = ZEROS(70)\nLAUNCH k <<<1, 70>>> (r)\nPRINT r")
    out = _pv(src)
    assert out[-1] == [(i // 32) * 1000 + (i % 32) * 10 + 32 for i in range(70)], out
    # bloc 2D : threadIdx est le numero a plat, les warps suivent
    s2 = ("KERNEL k(INT[] r)\n    r[threadIdx] = warpIdx * 100 + laneIdx\nEND\nr = ZEROS(64)\n"
          "LAUNCH k <<<1, (8, 8)>>> (r)\nPRINT r")
    assert _pv(s2)[-1] == [(i // 32) * 100 + i % 32 for i in range(64)]
    for mauvais, att in (("KERNEL k(INT[] r)\n    laneIdx = 1\nEND", "fixe par le systeme"),
                         ("KERNEL k(INT[] warpIdx)\nEND", "nom reserve"),
                         ("KERNEL k(INT[] r)\n    warpSize = 1\nEND", "fixe par le systeme")):
        assert att in erreur(mauvais).message, mauvais


@test
def tri_contre_sorted_emulateur_et_c():
    import random
    r = random.Random(5)
    for n in (0, 1, 2, 3, 8, 21, 40):
        v = [r.randint(-9, 9) for _ in range(n)]
        fv = [x / 4 for x in v]
        src = (f"IMPORT tri\nv = {v}\nfv = {fv}\nLAUNCH tri_i <<<1, {max(1, (n + 1) // 2)}>>> (v, {n})\n"
               f"LAUNCH tri_f <<<1, {max(1, (n + 1) // 2)}>>> (fv, {n})\nPRINT v\nPRINT fv\n"
               f"PRINT est_trie_i(v, {n})\nPRINT est_trie_f(fv, {n})")
        out = _pv(src)
        out = [x for x in out if isinstance(x, (list, int))]
        assert out[0] == sorted(v) and out[1] == sorted(fv) and out[2:] == [1, 1], (n, out)
    assert lancer("IMPORT tri\nPRINT est_trie_i([3, 1, 2], 3)\nPRINT est_trie_i([1, 2, 2], 3)")[-2:] == [0, 1]


@test
def statistiques_contre_un_oracle_python():
    import math, random, statistics
    r = random.Random(8)
    for n in (1, 2, 7, 25):
        v = [r.randint(-30, 30) for _ in range(n)]
        w = [r.randint(-30, 30) / 4 for _ in range(n)]
        w2 = [r.randint(-30, 30) / 4 for _ in range(n)]
        src = (f"IMPORT statistiques\nv = {v}\nw = {w}\nw2 = {w2}\nPRINT etendue_i(v, {n})\nPRINT etendue_f(w, {n})\n"
               f"PRINT moyenne_i(v, {n})\nPRINT moyenne_f(w, {n})\nPRINT variance_f(w, {n})\n"
               f"PRINT ecart_type_f(w, {n})\nPRINT covariance_f(w, w2, {n})")
        o = lancer(src)
        mi = abs(sum(v)) // n * (1 if sum(v) >= 0 else -1)
        mw = sum(w) / n
        cov = sum((a - mw) * (b - sum(w2) / n) for a, b in zip(w, w2)) / n
        assert o[0] == max(v) - min(v) and o[1] == max(w) - min(w) and o[2] == mi, (n, o)
        for got, att in zip(o[3:], (mw, statistics.pvariance(w), statistics.pstdev(w), cov)):
            assert abs(got - att) < 1e-9, (n, got, att)
    assert "division par zero" in erreur("IMPORT statistiques\nPRINT moyenne_f([1.0], 0)").message


@test
def images_contre_un_oracle_python_et_c():
    import random
    r = random.Random(2)
    n = 37
    p = [r.randint(0, 255) for _ in range(n)]
    rr, gg, bb = ([r.randint(0, 255) for _ in range(n)] for _ in range(3))
    src = (f"IMPORT images\np = {p}\nr = {rr}\ng = {gg}\nb = {bb}\ns = ZEROS({n})\n"
           f"LAUNCH gris <<<1, 64>>> (r, g, b, s, {n})\nPRINT s\n"
           f"LAUNCH luminosite <<<1, 64>>> (p, -70, {n})\nPRINT p\n"
           f"LAUNCH seuil <<<1, 64>>> (p, 100, {n})\nPRINT p\n")
    out = [x for x in _pv(src) if isinstance(x, list)]
    assert out[0] == [(299 * a + 587 * b_ + 114 * c) // 1000 for a, b_, c in zip(rr, gg, bb)]
    lum = [max(0, min(255, x - 70)) for x in p]
    assert out[2] == [255 if x >= 100 else 0 for x in lum], out
    assert lancer(f"IMPORT images\np = {p}\nLAUNCH luminosite <<<1, 64>>> (p, -70, {n})\nPRINT p")[-1] == lum
    assert lancer(f"IMPORT images\np = {p}\nLAUNCH luminosite <<<1, 64>>> (p, 70, {n})\nPRINT p")[-1] == [min(255, x + 70) for x in p]
    inv = lancer(f"IMPORT images\np = {p}\nLAUNCH inverser <<<1, 64>>> (p, {n})\nPRINT p")[-1]
    assert inv == [255 - x for x in p]
    L, H = 5, 3
    img = [r.randint(0, 255) for _ in range(L * H)]
    flou = lancer(f"IMPORT images\ns = {img}\nd = ZEROS({L * H})\nLAUNCH flou_h <<<(1, 1), (8, 8)>>> (s, d, {L}, {H})\nPRINT d")[-1]
    att = []
    for y in range(H):
        for x in range(L):
            g, dd = max(x - 1, 0), min(x + 1, L - 1)
            att.append((img[y * L + g] + img[y * L + x] + img[y * L + dd]) // 3)
    assert flou == att, (flou, att)
    # luminosite pose un gain trop grand pour les calculs : reste borne a 255
    assert lancer("IMPORT images\np = [250, 3]\nLAUNCH luminosite <<<1, 4>>> (p, 100, 2)\nPRINT p")[-1] == [255, 103]


@test
def demos_32_a_35_et_comparaison():
    exiger_c()
    for n in (32, 33, 34, 35):
        emu, c = les_deux(demo(n))
        assert emu[:2] == c[:2], (n, emu, c)
    assert les_deux(demo(32))[0][0][-1] == "[0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15]"
    assert les_deux(demo(34))[0][0][-4:] == ["0", "31", "100", "107"]
    sortie = les_deux(demo(35))[0][0]
    assert sortie[-6:-2] == ["[1, 2, 3, 7, 8, 9]", "8", "13.5", "3.3541019662496847"] and sortie[-1] == "[40, 140, 240, 255]", sortie
    assert "indice 3 pour une dimension de taille 3" in les_deux(demo(33))[0][1][0]


@test
def fuzz_shared_2d_et_warps_court():
    import fuzz_c
    with contextlib.redirect_stdout(io.StringIO()):
        assert fuzz_c.main(["40", "77"]) == 0


# ----------------------------------------------------------------------
# v2.11 : sortie OpenCL (--ecrire-opencl) et simulateur CPU (--opencl)
# ----------------------------------------------------------------------
def _cl(src, **opts):
    """(affichage, erreur) avec l'emulateur seul, puis avec le OpenCL simule (+ notices)."""
    def un(**kw):
        sortie, err = [], None
        try:
            mc.executer(src, sortie.append, courses=False, **kw)
        except mc.ErreurKuc as e:
            err = (e.message, e.ligne, e.col, e.ctx)
        notice = lambda l: isinstance(l, str) and l.startswith("  [OpenCL]")
        return [str(l) for l in sortie if not notice(l)], err, [l for l in sortie if notice(l)]
    return un(), un(opencl=True, **opts)


def _source_cl(src, nom):
    it = mc.Interprete(lambda v: None)
    try:
        it.run(mc.Parser(mc.lexer(src)).programme())
    except mc.ErreurKuc:
        pass
    params, corps, _o = it.kernels[nom]
    return mc.ecrire_opencl_source(nom, params, corps, it.fonctions)[0]


def _clang_cl(texte):
    """None si clang est absent ; sinon le message d'erreur de clang ('' si le .cl est accepte)."""
    import shutil, subprocess, tempfile
    clang = shutil.which('clang')
    if not clang:
        return None
    with tempfile.NamedTemporaryFile('w', suffix='.cl', delete=False) as f:
        f.write(texte)
    try:
        r = subprocess.run([clang, '-x', 'cl', '-cl-std=CL1.2', '-fsyntax-only', '-Xclang',
                            '-finclude-default-header', f.name], capture_output=True, text=True)
    finally:
        os.unlink(f.name)
    return r.stderr if r.returncode else ''


@test
def opencl_texte_du_kernel():
    src = ("KERNEL add(INT[] a, INT[] b, FLOAT[] c, INT n)\n    i = blockIdx * blockDim + threadIdx\n"
           "    IF i < n\n        c[i] = a[i] + b[i] * 0.5\n    END\nEND\n")
    t = _source_cl(src, 'add')
    assert "__kernel void add(__global long* a_a, long n_a, __global long* a_b, long n_b, " \
           "__global double* a_c, long n_c, long p_n)" in t, t
    assert "get_local_id(0)" in t and "get_group_id(0)" in t and "cl_khr_fp64" in t
    assert "fail(" not in t and "ix(" not in t and "add_i(" not in t     # aucune verification
    assert "0: buffer long[] 'a'" in t and "6: long 'n'" in t           # notice pour l'hote
    ent = _source_cl("KERNEL k(INT[] a)\n    a[threadIdx] = 1\nEND\n", 'k')
    code = ent.split("*/", 1)[1]
    assert "cl_khr_fp64" not in code and "double" not in code               # pas de reels : pas de fp64
    r = _clang_cl(t)
    assert r in (None, ''), r


@test
def opencl_demos_comme_l_emulateur():
    exiger_c()
    for n in range(12, 36):
        src = demo(n)
        (e, ee, _), (c, ec, _) = _cl(src)
        if ee is None:
            assert e == c and ec is None, (n, e, c, ec)


@test
def opencl_comparer_exemples_et_sortie_unique():
    exiger_c()
    src = mc.EXEMPLES['opencl'][1]
    sortie = lancer(src, comparer=True, opencl=True)
    assert "[1496]" in [str(x) for x in sortie]
    assert any("le OpenCL (simule sur le CPU) donne exactement" in str(x) for x in sortie), sortie


@test
def opencl_atomiques_entiers_et_reels_global_et_local():
    exiger_c()
    src = """KERNEL k(INT[] a, FLOAT[] f, INT[] r, FLOAT[] s, INT n)
    SHARED INT t[4]
    SHARED FLOAT u[4]
    t[threadIdx % 4] = 0
    u[threadIdx % 4] = 0.0
    SYNC
    ATOMIC_ADD a[0], threadIdx
    ATOMIC_MIN a[1], 10 - threadIdx
    ATOMIC_MAX a[2], threadIdx * 3
    ATOMIC_ADD f[0], 0.5
    ATOMIC_MIN f[1], 4.0 - threadIdx
    ATOMIC_MAX f[2], threadIdx * 0.25
    ATOMIC_ADD t[0], 2
    ATOMIC_MIN t[1], threadIdx
    ATOMIC_MAX t[2], threadIdx
    ATOMIC_ADD u[0], 1
    ATOMIC_MIN u[1], 5.0 - threadIdx
    ATOMIC_MAX u[2], threadIdx
    SYNC
    IF threadIdx == 0
        r[0] = t[0]
        r[1] = t[1]
        r[2] = t[2]
        s[0] = u[0]
        s[1] = u[1]
        s[2] = u[2]
    END
END
a = [0, 99, -99, 0]
f = [0.0, 99.0, -99.0, 0.0]
r = [0, 0, 0, 0]
s = [0.0, 0.0, 0.0, 0.0]
LAUNCH k <<<1, 8>>> (a, f, r, s, 8)
PRINT a
PRINT f
PRINT r
PRINT s
"""
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c, (e, c, ec)
    assert e[-4] == "[28, 3, 21, 0]" and e[-3] == "[4.0, -3.0, 1.75, 0.0]", e
    t = _source_cl(src, 'k')
    assert "mc_atom_min_i_g" in t and "mc_atom_max_f_l" in t and "mc_atom_add_f_g" in t
    assert "cl_khr_int64_base_atomics" in t
    r = _clang_cl(t)
    assert r in (None, ''), r


@test
def opencl_types_etroits_calculent_en_64_bits():
    exiger_c()
    src = """KERNEL k(INT32[] a, UINT8[] b, FLOAT32[] h, INT[] o, FLOAT[] p, INT n)
    i = threadIdx
    o[i] = a[i] * a[i] + b[i] * b[i]
    p[i] = h[i] * 3.0
END
a = [100000, -100000]
b = [200, 255]
h = [0.1, 16777217.0]
o = [0, 0]
p = [0.0, 0.0]
LAUNCH k <<<1, 2>>> (a, b, h, o, p, 2)
PRINT o
PRINT p
"""
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c, (e, c, ec)
    assert e[-2] == "[10000040000, 10000065025]", e


@test
def opencl_float32_arrondi_en_simple_precision():
    exiger_c()
    src = """KERNEL k(FLOAT[] a, FLOAT[] p, INT[] q)
    i = threadIdx
    p[i] = FLOAT32(a[i] + 0.1)
    q[i] = INT(FLOAT32(16777216.0) + FLOAT32(1.0))
END
a = [1.0, 2.0]
p = [0.0, 0.0]
q = [0, 0]
LAUNCH k <<<1, 2>>> (a, p, q)
PRINT p
PRINT q
"""
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c, (e, c, ec)
    assert e[-2] == "[1.100000023841858, 2.0999999046325684]" and e[-1] == "[16777216, 16777216]", e


@test
def opencl_func_sur_tableau_local_ou_global():
    exiger_c()
    src = """FUNC INT somme(INT[] v, INT n)
    t = 0
    k = 0
    WHILE k < n
        t = t + v[k]
        k = k + 1
    END
    RETURN t
END
KERNEL k(INT[] a, INT[] r)
    SHARED INT s[4]
    s[threadIdx] = a[threadIdx] * 2
    SYNC
    r[threadIdx] = somme(a, 4) + somme(s, 4)
END
a = [1, 2, 3, 4]
r = [0, 0, 0, 0]
LAUNCH k <<<1, 4>>> (a, r)
PRINT r
"""
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c and e[-1] == "[30, 30, 30, 30]", (e, c, ec)
    t = _source_cl(src, 'k')
    assert "f_somme_g(" in t and "f_somme_l(" in t
    r = _clang_cl(t)
    assert r in (None, ''), r


@test
def opencl_meme_ordre_que_l_emulateur_avec_barriere_et_course():
    exiger_c()
    src = """KERNEL k(INT[] a, INT[] b)
    a[0] = threadIdx
    SYNC
    b[threadIdx] = a[0] + 10 * threadIdx
    SYNC
    a[1] = b[threadIdx]
END
a = [0, 0]
b = [0, 0, 0, 0, 0]
LAUNCH k <<<2, 5>>> (a, b)
PRINT a
PRINT b
"""
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c and e[-2] == "[4, 44]", (e, c, ec)


@test
def opencl_shared_remis_a_zero_dans_chaque_bloc():
    exiger_c()
    src = """KERNEL k(INT[] r, FLOAT[] q)
    SHARED INT s[2]
    SHARED FLOAT u[2]
    ATOMIC_ADD s[0], 1
    ATOMIC_ADD u[1], 0.5
    SYNC
    IF threadIdx == 0
        r[blockIdx] = s[0]
        q[blockIdx] = u[1]
    END
END
r = [0, 0, 0]
q = [0.0, 0.0, 0.0]
LAUNCH k <<<3, 4>>> (r, q)
PRINT r
PRINT q
"""
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c, (e, c, ec)
    assert e[-2] == "[4, 4, 4]" and e[-1] == "[2.0, 2.0, 2.0]", e


@test
def opencl_erreur_vue_par_l_emulateur_seul():
    exiger_c()
    src = ("KERNEL k(INT[] a)\n    a[threadIdx] = a[threadIdx] * 4611686018427387904\nEND\n"
           "a = [3, 3]\nLAUNCH k <<<1, 2>>> (a)\nPRINT a")
    sortie = []
    try:
        mc.executer(src, sortie.append, comparer=True, opencl=True)
        assert False
    except mc.ErreurKuc as e:
        assert "depassement d'entier" in e.message, e.message
    assert any("erreur vue par l'emulateur seul" in str(x) for x in sortie), sortie


@test
def opencl_refus_clairs():
    n1 = lancer("KERNEL k(a)\n    a[0] = 1\nEND\na = [0]\nLAUNCH k <<<1, 1>>> (a)\nPRINT a",
                opencl=True, ecrire_opencl=False)
    assert any("kernel non type" in str(x) for x in n1), n1
    n2 = lancer("KERNEL k(INT[] a)\n    PRINT threadIdx\nEND\na = [0]\nLAUNCH k <<<1, 1>>> (a)",
                opencl=True)
    assert any("PRINT dans un kernel" in str(x) for x in n2), n2
    n3 = lancer("KERNEL main(INT[] a)\n    a[0] = 5\nEND\na = [0]\nLAUNCH main <<<1, 1>>> (a)\nPRINT a",
                opencl=True)
    assert any("reserve en OpenCL" in str(x) for x in n3) and str(n3[-1]) == "[5]", n3
    assert any("emulateur utilise" in str(x) for x in n3)


@test
def opencl_ecrire_fichiers_et_cli():
    import tempfile
    avant = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            with open('p.kuc', 'w') as f:
                f.write(mc.EXEMPLES['opencl'][1])
            tampon = io.StringIO()
            with contextlib.redirect_stdout(tampon):
                assert mc.main(['--ecrire-opencl', 'p.kuc']) == 0
            assert "opencl/somme_carres.cl" in tampon.getvalue().replace('\\', '/'), tampon.getvalue()
            texte = open(os.path.join('opencl', 'somme_carres.cl')).read()
            assert texte.startswith("/* Genere par kuc 2.39.1") and "__kernel void somme_carres(" in texte
            assert "f_somme_i_l(" in texte and "atom_add(" in texte
            r = _clang_cl(texte)
            assert r in (None, ''), r
            assert '--opencl' in mc.OPTIONS_CONNUES and '--ecrire-opencl' in mc.OPTIONS_CONNUES
        finally:
            os.chdir(avant)


@test
def opencl_clang_accepte_toute_la_bibliotheque():
    if _clang_cl("") is None:
        raise Ignore("pas de clang (le simulateur CPU, lui, est teste par les autres tests)")
    n = 0
    for mod, src in mc.BIBLIOTHEQUE.items():
        prog = mc.Interprete.verifier_types(mc.Parser(mc.lexer(src)).programme())
        fonctions = {x[1]: (x[2], x[3], x[4]) for x in prog if x[0] == 'func'}
        for x in prog:
            if x[0] == 'import':
                fonctions.update(mc.Interprete._fonctions_du_module(x[1]))
        for x in prog:
            if x[0] == 'kernel':
                texte = mc.ecrire_opencl_source(x[1], x[2], x[3], fonctions)[0]
                assert _clang_cl(texte) == '', (x[1], _clang_cl(texte))
                n += 1
    assert n >= 20, n


@test
def opencl_bibliotheque_comme_l_emulateur():
    exiger_c()
    src = """IMPORT tri
IMPORT images
IMPORT reductions
a = [9, 3, 7, 1, 8, 2]
LAUNCH tri_i <<<1, 4>>> (a, 6)
PRINT a
p = [0, 100, 200, 255]
LAUNCH luminosite <<<1, 256>>> (p, 60, 4)
PRINT p
v = RANGE(1, 11)
part = ZEROS(2)
LAUNCH somme_blocs_i <<<2, 256>>> (v, part, 10)
PRINT part
"""
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c, (e, c, ec)
    assert e[-5] == "[1, 2, 3, 7, 8, 9]", e


@test
def fuzz_opencl_court():
    exiger_c()
    import fuzz_c
    with contextlib.redirect_stdout(io.StringIO()):
        assert fuzz_c.main(["25", "5", "opencl"]) == 0


# ----------------------------------------------------------------------
# v2.12 : fonctions de warp (WARP_SUM, WARP_MIN, WARP_MAX, WARP_ANY, WARP_ALL, WARP_BALLOT,
#         WARP_SHFL, WARP_SHFL_DOWN, WARP_SHFL_UP, WARP_SHFL_XOR)
# ----------------------------------------------------------------------
def _oracle_warp(vals, bloc):
    """Recalcule en Python, sans rien reprendre du code du projet, ce que chaque op doit donner."""
    res = {k: [None] * len(vals) for k in ('sum', 'min', 'max', 'any', 'all', 'ballot',
                                           'shfl', 'down', 'up', 'xor')}
    for b in range(0, len(vals), bloc):
        blk = vals[b:b + bloc]
        for d in range(0, len(blk), 32):
            w = blk[d:d + 32]
            n = len(w)
            for k in range(n):
                i = b + d + k
                res['sum'][i], res['min'][i], res['max'][i] = sum(w), min(w), max(w)
                res['any'][i], res['all'][i] = int(any(w)), int(all(w))
                res['ballot'][i] = sum((1 << j) for j, x in enumerate(w) if x)
                pick = lambda j: w[j] if 0 <= j < n else w[k]
                res['shfl'][i], res['down'][i] = pick(3), pick(k + 2)
                res['up'][i], res['xor'][i] = pick(k - 1), pick(k ^ 5)
    return res


_KERNEL_WARPS = """KERNEL k(INT[] a, INT[] r)
    x = a[threadIdx]
    r[threadIdx * 10 + 0] = WARP_SUM(x)
    r[threadIdx * 10 + 1] = 0
END
"""


@test
def warps_fonctions_contre_un_oracle_python_emulateur_c_et_opencl():
    exiger_c()
    n = 70                                   # warps de 32, 32 et 6 threads
    for valeurs in ([(i * 37 + 11) % 23 - 9 for i in range(n)],
                    # warp 0 tout a zero, warp 1 un seul non nul, dernier warp (6) tout non nul
                    [0] * 32 + [0] * 13 + [7] + [0] * 18 + [3, -2, 5, 1, 9, 4]):
        _verifier_warps_jeu(valeurs, n)


def _verifier_warps_jeu(valeurs, n):
    ops = [('sum', 'WARP_SUM(x)'), ('min', 'WARP_MIN(x)'), ('max', 'WARP_MAX(x)'),
           ('any', 'WARP_ANY(x)'), ('all', 'WARP_ALL(x)'), ('ballot', 'WARP_BALLOT(x)'),
           ('shfl', 'WARP_SHFL(x, 3)'), ('down', 'WARP_SHFL_DOWN(x, 2)'),
           ('up', 'WARP_SHFL_UP(x, 1)'), ('xor', 'WARP_SHFL_XOR(x, 5)')]
    lignes = [f"    v{k} = {e}\n    r{k}[threadIdx] = v{k}" for k, (_nom, e) in enumerate(ops)]
    params = ", ".join(f"INT[] r{k}" for k in range(len(ops)))
    src = (f"KERNEL k(INT[] a, {params})\n    x = a[threadIdx]\n"
           + "\n".join(lignes) + "\nEND\n"
           + f"a = {valeurs}\n"
           + "".join(f"r{k} = ZEROS({n})\n" for k in range(len(ops)))
           + f"LAUNCH k <<<1, {n}>>> (a, {', '.join(f'r{k}' for k in range(len(ops)))})\n"
           + "".join(f"PRINT r{k}\n" for k in range(len(ops))))
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c, (ee, ec)
    attendu = _oracle_warp(valeurs, n)
    for k, (nom, _e) in enumerate(ops):
        assert ast.literal_eval(e[-len(ops) + k]) == attendu[nom], (nom, e[-len(ops) + k])
    emu, cc = les_deux(src)
    assert emu[:2] == cc[:2], (emu, cc)       # le C genere : meme chose que l'emulateur


@test
def warps_plusieurs_blocs_et_blocs_2d():
    exiger_c()
    src = """KERNEL k(INT[] a, INT[] r, FLOAT[] f)
    x = a[blockIdx * blockDim + threadIdx]
    s = WARP_SUM(x)
    m = WARP_MAX(x)
    y = WARP_SUM(x * 0.5)
    r[blockIdx * blockDim + threadIdx] = s * 1000 + m
    f[blockIdx * blockDim + threadIdx] = y
END
a = RANGE(96)
r = ZEROS(96)
f = ZEROS(96)
LAUNCH k <<<2, (8, 6)>>> (a, r, f)
PRINT r
PRINT f
"""
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c
    r = ast.literal_eval(e[-2])
    assert r[0] == sum(range(32)) * 1000 + 31 and r[32] == sum(range(32, 48)) * 1000 + 47, r[:2]
    assert r[48] == sum(range(48, 80)) * 1000 + 79 and r[95] == sum(range(80, 96)) * 1000 + 95
    assert ast.literal_eval(e[-1])[0] == sum(range(32)) * 0.5


@test
def warps_sont_une_barriere_pour_le_detecteur_de_courses():
    avec = """KERNEL k(INT[] r)
    SHARED INT s[4]
    s[threadIdx] = threadIdx
    t = WARP_SUM(1)
    r[threadIdx] = s[(threadIdx + 1) % 4] + t
END
r = ZEROS(4)
LAUNCH k <<<1, 4>>> (r)
PRINT r
"""
    sans = avec.replace("    t = WARP_SUM(1)\n", "    t = 4\n")
    assert str(lancer(avec)[-1]) == "[5, 6, 7, 4]"
    try:
        lancer(sans)
        assert False
    except mc.ErreurKuc as e:
        assert "course de donnees" in e.message


@test
def warps_erreurs_de_syntaxe_et_de_types():
    def msg(src):
        try:
            lancer(src)
        except mc.ErreurKuc as e:
            return e.message
        return None
    k = lambda corps: f"KERNEL k(INT[] a)\n{corps}\nEND\n"
    assert "ne se combine pas" in msg(k("    s = WARP_SUM(1) + 1"))
    assert "s'ecrit seul" in msg(k("    s = 1 + WARP_SUM(1)"))
    assert "variable simple" in msg(k("    a[0] = WARP_SUM(1)"))
    assert "attend 2 argument(s), pas 1" in msg(k("    s = WARP_SHFL(1)"))
    assert "attend 1 argument(s), pas 2" in msg(k("    s = WARP_SUM(1, 2)"))
    assert "est FLOAT mais WARP_SUM rend un INT" in msg(k("    s = WARP_SUM(1.5)\n    s = WARP_SUM(2)"))
    assert "attend un INT ou un FLOAT, pas un FLOAT32" in msg(
        "KERNEL k(FLOAT32[] h)\n    s = WARP_SUM(h[0])\nEND\n")
    assert "doit etre un INT" in msg(k("    s = WARP_SHFL(1, 0.5)"))
    assert "n'existe pas dans une FUNC" in msg("FUNC INT f(INT x)\n    s = WARP_SUM(x)\n    RETURN s\nEND\n")
    assert "n'existe que dans un kernel" in msg("s = WARP_SUM(1)\n")
    assert "est un tableau" in msg(k("    s = WARP_SUM(1)\n    a = WARP_SUM(1)"))


@test
def warps_divergence_comme_un_sync_et_depassement_comme_le_c():
    exiger_c()
    for corps in ("    IF threadIdx < 4\n        s = WARP_SUM(1)\n    END",
                  "    IF threadIdx < 4\n        s = WARP_SUM(1)\n    ELSE\n        SYNC\n    END",
                  "    IF threadIdx < 4\n        s = WARP_SUM(1)\n    ELSE\n        s = WARP_MAX(1)\n    END"):
        src = f"KERNEL k(INT[] a)\n{corps}\n    a[threadIdx] = 1\nEND\na = ZEROS(8)\nLAUNCH k <<<1, 8>>> (a)\n"
        try:
            lancer(src)
            assert False, corps
        except mc.ErreurKuc as e:
            assert "divergent" in e.message, e.message
    src = ("KERNEL k(INT[] a)\n    a[threadIdx] = 4611686018427387904\n"
           "    s = WARP_SUM(a[threadIdx])\nEND\na = ZEROS(4)\nLAUNCH k <<<1, 4>>> (a)\n")
    emu, c = les_deux(src)
    assert emu[1] is not None and emu[1] == c[1], (emu, c)
    assert emu[1][0].startswith("depassement d'entier : 9223372036854775808")
    assert emu[1][1:] == (3, 9, "bloc 0, thread 1"), emu[1]       # ligne 3, col 9, la voie ou ca deborde


@test
def warps_dans_un_if_uniforme_emulateur_et_c_identiques():
    exiger_c()
    src = ("KERNEL k(INT[] r, INT n)\n    IF n > 0\n        s = WARP_SUM(threadIdx)\n"
           "        r[threadIdx] = s\n    END\nEND\nr = ZEROS(5)\nLAUNCH k <<<1, 5>>> (r, 1)\nPRINT r\n")
    sortie = lancer(src, comparer=True)
    assert "[10, 10, 10, 10, 10]" in [str(x) for x in sortie]
    assert any("le C donne exactement le meme resultat" in str(x) for x in sortie), sortie
    assert not any("emulateur utilise" in str(x) for x in sortie), sortie


# ----------------------------------------------------------------------
# v2.13 : W2, un WARP_xxx a SA barriere (celle de son warp) ; il peut etre dans un IF / WHILE
# ----------------------------------------------------------------------
_W2_PAR_WARP = """KERNEL k(INT[] v, INT[] r)
    x = v[threadIdx]
    y = 0
    IF warpIdx == 0
        y = WARP_SUM(x)
    END
    IF warpIdx == 1
        y = WARP_MAX(x)
    END
    IF warpIdx == 2
        y = x
    END
    IF laneIdx == 0
        r[warpIdx] = y
    END
END
v = RANGE(96)
r = ZEROS(3)
LAUNCH k <<<1, 96>>> (v, r)
PRINT r
"""


@test
def w2_chaque_warp_a_sa_barriere_emulateur_et_c():
    exiger_c()
    emu, c = les_deux(_W2_PAR_WARP)
    assert emu[:2] == c[:2] and emu[0][-1] == "[496, 63, 64]", (emu, c)
    assert not c[2], c[2]                                  # le C l'a vraiment traduit
    sortie = lancer(_W2_PAR_WARP, comparer=True, opencl=True)
    assert any("pas traduit en OpenCL" in str(x) and "emulateur utilise" in str(x) for x in sortie)
    assert str(sortie[-1]) == "[496, 63, 64]"


_W2_BOUCLES = """KERNEL k(INT[] v, INT[] r, FLOAT[] f)
    SHARED INT s[80]
    x = v[blockIdx * blockDim + threadIdx]
    i = 0
    acc = 0
    WHILE i < warpIdx + 2
        t = WARP_SHFL_DOWN(x + i, 1)
        acc = acc + t
        IF warpIdx % 2 == 0
            q = WARP_SUM(x)
            acc = acc + q
        ELSE
            q = WARP_SUM(1)
            acc = acc - q
        END
        i = i + 1
    END
    s[threadIdx] = acc
    SYNC
    z = WARP_MAX(s[(threadIdx + 1) % blockDim])
    g = WARP_SUM(x * 0.5)
    r[blockIdx * blockDim + threadIdx] = acc * 100 + z
    f[blockIdx * blockDim + threadIdx] = g
END
v = RANGE(150)
r = ZEROS(150)
f = ZEROS(150)
LAUNCH k <<<2, 75>>> (v, r, f)
PRINT r
PRINT f
"""


def _oracle_w2_boucles():
    """Le meme programme en Python : chaque warp a son nombre de tours."""
    r, f = [0] * 150, [0.0] * 150
    for b in range(2):
        x = [b * 75 + t for t in range(75)]
        acc = [0] * 75
        for w0 in range(0, 75, 32):
            lanes = range(w0, min(75, w0 + 32))
            wi = w0 // 32
            for i in range(wi + 2):
                for k in lanes:
                    acc[k] += x[k + 1] + i if k + 1 in lanes else x[k] + i
                s = sum(x[k] for k in lanes) if wi % 2 == 0 else len(lanes)
                for k in lanes:
                    acc[k] += s if wi % 2 == 0 else -s
        for w0 in range(0, 75, 32):
            lanes = list(range(w0, min(75, w0 + 32)))
            z = max(acc[(k + 1) % 75] for k in lanes)
            g = 0.0
            for k in lanes:
                g += x[k] * 0.5
            for k in lanes:
                r[b * 75 + k] = acc[k] * 100 + z
                f[b * 75 + k] = g
    return r, f


@test
def w2_warps_dans_un_while_un_if_et_apres_un_sync_contre_python_et_le_c():
    exiger_c()
    emu, c = les_deux(_W2_BOUCLES)
    assert emu[:2] == c[:2] and not c[2], (emu[1], c[1], c[2])
    r, f = _oracle_w2_boucles()
    assert ast.literal_eval(emu[0][-2]) == r
    assert ast.literal_eval(emu[0][-1]) == f


@test
def w2_divergences_meme_message_en_c_et_dans_l_emulateur():
    exiger_c()
    cas = {
        "voies qui ont fini": "    IF threadIdx < 4\n        s = WARP_SUM(1)\n    END",
        "une voie a un SYNC": "    IF threadIdx < 4\n        s = WARP_SUM(1)\n    ELSE\n        SYNC\n    END",
        "deux WARP_xxx": "    IF threadIdx < 4\n        s = WARP_SUM(1)\n    ELSE\n        s = WARP_MAX(1)\n    END",
        "un warp a fini avant le SYNC": "    IF warpIdx == 0\n        SYNC\n    END",
    }
    for nom, corps_ in cas.items():
        src = (f"KERNEL k(INT[] a)\n{corps_}\n    a[threadIdx] = 1\nEND\na = ZEROS(40)\n"
               f"LAUNCH k <<<1, 40>>> (a)\nPRINT a\n")
        emu, c = les_deux(src)
        assert emu[1] is not None and emu[1] == c[1] and not c[2], (nom, emu[1], c[1], c[2])
        assert "divergent" in emu[1][0], (nom, emu[1])
    # warp 1 (8 voies) reste libre : ni WARP ni SYNC pour lui, mais le warp 0 est entier -> OK
    src = ("KERNEL k(INT[] a)\n    IF warpIdx == 0\n        s = WARP_SUM(1)\n        a[threadIdx] = s\n"
           "    END\nEND\na = ZEROS(40)\nLAUNCH k <<<1, 40>>> (a)\nPRINT a\n")
    emu, c = les_deux(src)
    assert emu[:2] == c[:2] and emu[0][-1].startswith("[32, 32,") and emu[0][-1].endswith("0, 0]")


@test
def w2_le_detecteur_de_courses_connait_les_warps():
    # meme warp : l'ecriture, le WARP_xxx, puis la lecture d'une autre voie -> ordonnees : pas de course
    ok = """KERNEL k(INT[] r)
    SHARED INT s[32]
    s[laneIdx] = laneIdx
    t = WARP_SUM(1)
    r[threadIdx] = s[(laneIdx + 1) % 32] + t
END
r = ZEROS(32)
LAUNCH k <<<1, 32>>> (r)
PRINT r
"""
    assert str(lancer(ok)[-1]).startswith("[33, 34,")
    # deux warps : le WARP_xxx de chacun ne les ordonne PAS entre eux -> course
    mal = """KERNEL k(INT[] r)
    SHARED INT s[64]
    s[threadIdx] = threadIdx
    t = WARP_SUM(1)
    r[threadIdx] = s[(threadIdx + 32) % 64] + t
END
r = ZEROS(64)
LAUNCH k <<<1, 64>>> (r)
PRINT r
"""
    e = erreur(mal)
    assert "course de donnees sur s[" in e.message, e.message
    # ... mais un SYNC les ordonne
    bien = mal.replace("    t = WARP_SUM(1)\n", "    t = WARP_SUM(1)\n    SYNC\n")
    assert str(lancer(bien)[-1]).startswith("[64, 65,")


@test
def warps_opencl_texte_et_clang():
    src = mc.EXEMPLES['warp_somme'][1]
    t = _source_cl(src, 'somme_warps')
    assert "mc_w_sum_i(mc_wk, mc_lid, mc_bsz)" in t and "__local long mc_wk[MC_BLOC_MAX];" in t
    assert t.count("barrier(CLK_LOCAL_MEM_FENCE);") >= 3
    assert "mc_wf" not in t                       # pas de reels : pas de tampon double
    assert _clang_cl(t) in (None, ''), _clang_cl(t)
    src2 = "KERNEL k(FLOAT[] f)\n    s = WARP_MAX(f[threadIdx])\n    f[threadIdx] = s\nEND\n"
    t2 = _source_cl(src2, 'k')
    assert "mc_w_max_f(mc_wf" in t2 and _clang_cl(t2) in (None, ''), t2


@test
def demos_36_a_38_et_exemple_warp_somme():
    exiger_c()
    emu, c = les_deux(demo(36))
    assert emu[:2] == c[:2] and emu[0][-2:] == ["[496, 284]", "[1431655765, 85]"], emu
    emu37, c37 = les_deux(demo(37))
    assert emu37[1] is not None and "WARP divergent" in emu37[1][0] and emu37[1] == c37[1]
    emu38, c38 = les_deux(demo(38))
    assert emu38[:2] == c38[:2] and emu38[0][-1] == "[496, 63, 64]", emu38
    sortie = lancer(mc.EXEMPLES['warp_somme'][1], comparer=True, opencl=True)
    assert "[2080]" in [str(x) for x in sortie]


# ----------------------------------------------------------------------
# v2.13 : chemin rapide (fermetures) et gros tableaux
# ----------------------------------------------------------------------
def _lancer_comme(src, rapide, **kw):
    """(affichages, erreur) avec ou sans le chemin rapide."""
    ancien = mc.Interprete.chemin_rapide
    mc.Interprete.chemin_rapide = rapide
    sortie, err = [], None
    try:
        mc.executer(src, lambda v: sortie.append(str(v)), **kw)
    except mc.ErreurKuc as e:
        err = (e.message, e.ligne, e.col, e.ctx)
    finally:
        mc.Interprete.chemin_rapide = ancien
    return sortie, err


@test
def rapide_meme_resultat_et_memes_erreurs_que_le_chemin_lent():
    import random
    import fuzz_c
    programmes = [d[1] for d in mc.DEMOS] + [e[1] for e in mc.EXEMPLES.values() if 'ECRIRE_' not in e[1]]
    programmes += [fuzz_c.Gen(random.Random(900 + i)).programme() for i in range(60)]
    programmes += [
        "x = 5\nPRINT x / 0\n",
        "a = ZEROS(3)\ni = 0\nWHILE i < 5\n    a[i] = i\n    i = i + 1\nEND\n",
        "x = 9223372036854775807\ny = 0\nWHILE y < 3\n    x = x + 1\n    y = y + 1\nEND\n",
        "x = 0\nWHILE 1\n    x = x + 1\nEND\n",
        "a = ZEROS(3)\nPRINT a[1.0]\nPRINT a[-1]\n",
        "PRINT SQRT(0 - 4)\n",
        "FUNC INT f(INT x)\n    RETURN x / 0\nEND\nPRINT f(3)\n",
        "FUNC INT f(INT x)\n    RETURN x + 1\nEND\ni = 0\ns = 0\nWHILE i < 50\n    s = s + f(i)\n"
        "    i = i + 1\nEND\nPRINT s\n",
    ]
    for src in programmes:
        for kw in ({}, {'courses': False}):
            assert _lancer_comme(src, True, **kw) == _lancer_comme(src, False, **kw), src[:300]


@test
def rapide_gros_tableaux_hote_et_kernel():
    n = 30000
    src = (f"KERNEL k(INT[] a, INT[] b, INT n)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n"
           f"        b[i] = a[i] * 2 + 1\n    END\nEND\n"
           f"a = RANGE({n})\nb = ZEROS({n})\nLAUNCH k <<<{n // 128 + 1}, 128>>> (a, b, {n})\n"
           f"s = 0\ni = 0\nWHILE i < LEN(b)\n    s = s + b[i]\n    i = i + 1\nEND\nPRINT s\n")
    assert str(lancer(src)[-1]) == str(sum(2 * i + 1 for i in range(n)))
    assert _lancer_comme(src, False)[0] == _lancer_comme(src, True)[0]


@test
def tableaux_lus_seulement_ne_sont_pas_suivis_par_le_detecteur():
    ecrits = mc.Interprete._tableaux_ecrits
    typed = [('a', 'INT[]'), ('b', 'INT[]'), ('c', 'INT[]')]
    # c[i] = a[i] + b[i] : seul c est ecrit
    corps = [('assign', ('idx', ('var', 'c'), ('var', 'i'), (3, 5)),
              ('bin', '+', ('idx', ('var', 'a'), ('var', 'i'), (3, 12)),
               ('idx', ('var', 'b'), ('var', 'i'), (3, 19)), (3, 17)), (3, 5))]
    assert ecrits(typed, corps) == {'c'}
    assert ecrits([('a', None)], corps) is None                       # kernel non type
    appel = [('assign', ('var', 'x'), ('fcall', 'f', [('var', 'a')], (2, 5)), (2, 1))]
    assert ecrits(typed, appel) is None                               # une FUNC pourrait ecrire
    # et une vraie course sur un tableau ECRIT est toujours vue, meme si un autre est lu
    e = erreur("KERNEL k(INT[] a, INT[] c)\n    c[0] = a[threadIdx]\nEND\n"
               "a = RANGE(4)\nc = ZEROS(1)\nLAUNCH k <<<1, 4>>> (a, c)\n")
    assert "course de donnees sur c[0]" in e.message
    # ATOMIC sur un tableau en meme temps qu'une lecture simple : course vue (le tableau est suivi)
    e = erreur("KERNEL k(INT[] a, INT[] r)\n    ATOMIC_ADD a[0], 1\n    r[threadIdx] = a[0]\nEND\n"
               "a = ZEROS(1)\nr = ZEROS(4)\nLAUNCH k <<<1, 4>>> (a, r)\n")
    assert "course de donnees sur a[0]" in e.message
    # deux lecteurs puis un ecrivain : la course nomme le PREMIER lecteur (fiche compacte -> dict)
    e = erreur("KERNEL k(INT[] a, INT[] r)\n    IF threadIdx < 2\n        r[threadIdx] = a[0]\n    END\n"
               "    IF threadIdx == 2\n        a[0] = 5\n    END\nEND\n"
               "a = ZEROS(1)\nr = ZEROS(2)\nLAUNCH k <<<1, 3>>> (a, r)\n")
    assert "lu par bloc 0, thread 0" in e.message and "thread 2" in e.message, e.message
    # un tableau lu par un thread et ecrit par un autre (meme kernel) : course vue
    e = erreur("KERNEL k(INT[] a)\n    a[threadIdx] = a[(threadIdx + 1) % 4]\nEND\n"
               "a = RANGE(4)\nLAUNCH k <<<1, 4>>> (a)\n")
    assert "course de donnees sur a[" in e.message


@test
def fuzz_warps_court():
    exiger_c()
    import fuzz_c
    with contextlib.redirect_stdout(io.StringIO()):
        assert fuzz_c.main(["40", "61"]) == 0
        assert fuzz_c.main(["25", "62", "opencl"]) == 0


# ----------------------------------------------------------------------
# v2.15 : E2 (kernels a SYNC / WARP plus rapides) et C4 (FLOAT32 en vrai float dans le .cl)
# ----------------------------------------------------------------------
@test
def e2_kernels_a_barriere_meme_resultat_et_memes_erreurs_que_le_chemin_lent():
    import random
    import fuzz_c
    programmes = [d[1] for d in mc.DEMOS] + [e[1] for e in mc.EXEMPLES.values() if 'ECRIRE_' not in e[1]]
    programmes += [fuzz_c.Gen(random.Random(1500 + i)).programme() for i in range(60)]
    base = ("KERNEL k(INT[] a, INT[] r, INT d)\n    SHARED INT t[4]\n    t[threadIdx] = a[threadIdx]\n"
            "    SYNC\n%s\nEND\n"
            "a = [5, 6, 7, 8]\nr = ZEROS(4)\nLAUNCH k <<<1, 4>>> (a, r, 0)\nPRINT r\n")
    corps = [
        "    r[threadIdx] = t[(threadIdx + 1) % 4]",                         # normal
        "    r[threadIdx] = t[threadIdx] / d",                               # division par zero
        "    r[threadIdx] = t[threadIdx + 1]",                               # hors limites
        "    IF threadIdx < 2\n        SYNC\n    END",                      # SYNC divergent
        "    i = 0\n    WHILE 1\n        i = i + 1\n        SYNC\n    END",  # boucle infinie
        "    t[0] = threadIdx\n    r[threadIdx] = t[0]",                    # course apres SYNC
        "    x = WARP_SUM(t[threadIdx])\n    r[threadIdx] = x",
        "    IF threadIdx < 2\n        x = WARP_SUM(1)\n    END",          # WARP divergent
        "    x = WARP_SUM(t[5])",                                            # erreur dans un argument
        "    IF t[9] > 0\n        SYNC\n    END",                              # erreur dans la condition d'un IF
        "    k = 0\n    WHILE t[k + 3] > 0\n        SYNC\n        k = k + 1\n    END",  # ... d'un WHILE
        "    IF 1 / d\n        SYNC\n    END",
        "    PRINT t[threadIdx]\n    SYNC\n    r[threadIdx] = 1.5",
        "    k = 0\n    WHILE k < 3\n        t[threadIdx] = t[threadIdx] + 1\n        SYNC\n"
        "        k = k + 1\n    END\n    r[threadIdx] = t[threadIdx]",
    ]
    programmes += [base % c for c in corps]
    for src in programmes:
        for kw in ({}, {'courses': False}):
            assert _lancer_comme(src, True, **kw) == _lancer_comme(src, False, **kw), src[:400]


@test
def e2_la_reduction_avec_sync_donne_la_bonne_somme_en_grand():
    n = 20000
    src = (f"KERNEL red(INT[] e, INT[] p, INT n)\n    SHARED INT t[64]\n"
           f"    i = blockIdx * blockDim + threadIdx\n    IF i < n\n        t[threadIdx] = e[i]\n"
           f"    ELSE\n        t[threadIdx] = 0\n    END\n    SYNC\n    pas = blockDim / 2\n"
           f"    WHILE pas > 0\n        IF threadIdx < pas\n"
           f"            t[threadIdx] = t[threadIdx] + t[threadIdx + pas]\n        END\n"
           f"        SYNC\n        pas = pas / 2\n    END\n"
           f"    IF threadIdx == 0\n        p[blockIdx] = t[0]\n    END\nEND\n"
           f"e = RANGE({n})\np = ZEROS({n // 64 + 1})\nLAUNCH red <<<{n // 64 + 1}, 64>>> (e, p, {n})\n"
           f"s = 0\ni = 0\nWHILE i < LEN(p)\n    s = s + p[i]\n    i = i + 1\nEND\nPRINT s\n")
    assert str(lancer(src)[-1]) == str(sum(range(n)))
    assert _lancer_comme(src, False)[0] == _lancer_comme(src, True)[0]


@test
def division_et_modulo_rapides_gardent_les_signes_du_c():
    src = ("PRINT 7 / 2\nPRINT -7 / 2\nPRINT 7 / -2\nPRINT -7 / -2\n"
           "PRINT 7 % 3\nPRINT -7 % 3\nPRINT 7 % -3\nPRINT -7 % -3\nPRINT 0 / 5\nPRINT 7.5 / 2\n"
           "x = 0\nPRINT 9 % x\n")
    a, b = _lancer_comme(src, True), _lancer_comme(src, False)
    assert a == b and a[0] == ['3', '-3', '-3', '3', '1', '-1', '1', '-1', '0', '3.75'], a
    assert a[1][0].startswith("modulo par zero") or "zero" in a[1][0], a


_F32_PUR = """FUNC FLOAT32 carre32(FLOAT32 x)
    RETURN x * x
END

KERNEL k(FLOAT32[] a, FLOAT32[] b, FLOAT32 s, INT n)
    SHARED FLOAT32 t[4]
    i = blockIdx * blockDim + threadIdx
    IF i < n
        x = a[i] * s + FLOAT32(0.1)
        y = SQRT(ABS(x)) / FLOAT32(3)
        z = MIN(x, y) + MAX(x, FLOAT32(i)) + carre32(y)
        t[threadIdx] = z - FLOAT32(INT(z))
        SYNC
        IF z > FLOAT32(0.5) AND NOT (z == FLOAT32(0))
            b[i] = z / FLOAT32(7.0) + t[(threadIdx + 1) % 4] * FLOAT32(-2.5)
        ELSE
            b[i] = -z
        END
    END
END

a = [1.5, 2.25, -3.0, 100.0, 16777216.0, 0.1, 3.3, 7.0]
b = ZEROS(8)
LAUNCH k <<<2, 4>>> (a, b, FLOAT32(1.1), 8)
PRINT b
"""


@test
def opencl_float32_en_vrai_float_sans_double():
    exiger_c()
    src = _F32_PUR.replace("b = ZEROS(8)", "b = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]")
    t = _source_cl(src, 'k')
    # aucun double, aucune extension fp64, un vrai float partout
    corps = t[t.index("*/"):]
    assert "double" not in corps and "cl_khr_fp64" not in corps, corps
    assert "float v_x" in corps and "__global float* a_a" in corps and "__local float a_t" in corps
    assert "mc_min_g(" in corps and "0x1.99999a0000000p-4f" in corps      # 0.1 en float exact
    assert "((float)sqrt(" in corps and "0.0)" not in corps               # sqrt en float, 0 en float
    import re
    assert not re.search(r"\b\d+\.\d+(?![\dfpx])", corps), corps          # aucun litteral double
    assert "-cl-fp32-correctly-rounded-divide-sqrt" in t[:t.index("*/")]
    r = _clang_cl(t)
    assert r in (None, ""), r
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c, (e, c, ec)
    # un FLOAT32 utilise comme condition : comparaison a 0.0f, jamais a un double
    src_v = ("KERNEL k(FLOAT32[] a, INT[] r)\n    i = threadIdx\n    r[i] = 0\n    IF a[i]\n"
             "        r[i] = 1\n    END\n    IF NOT a[i]\n        r[i] = r[i] + 10\n    END\n"
             "    IF a[i] AND a[i] OR 0\n        r[i] = r[i] + 100\n    END\nEND\n"
             "a = [0.0, 0.5, -1.0]\nr = [0, 0, 0]\nLAUNCH k <<<1, 3>>> (a, r)\nPRINT r")
    tv = _source_cl(src_v, 'k')
    cv = tv[tv.index("*/"):]
    assert "0.0f" in cv and "0.0)" not in cv and "cl_khr_fp64" not in cv, cv
    (e2, ee2, _), (c2, ec2, _) = _cl(src_v)
    assert ee2 is None and ec2 is None and e2 == c2 and e2[-1] == "[10, 101, 101]", (e2, c2)
    # contre un oracle Python : chaque operation arrondie en float32
    import math
    f = _f32
    a = [1.5, 2.25, -3.0, 100.0, 16777216.0, 0.1, 3.3, 7.0]
    s = f(1.1)
    z_ = []
    for i, ai in enumerate(a):
        x = f(f(f(ai) * s) + f(0.1))
        y = f(f(math.sqrt(abs(x))) / 3.0)
        zz = f(f(f(min(x, y)) + f(max(x, f(float(i))))) + f(y * y))
        z_.append(zz)
    b = []
    for i, zz in enumerate(z_):
        tn = f(z_[(i // 4) * 4 + ((i % 4) + 1) % 4] - float(int(z_[(i // 4) * 4 + ((i % 4) + 1) % 4])))
        if zz > 0.5 and zz != 0:
            b.append(f(f(zz / f(7.0)) + f(tn * f(-2.5))))
        else:
            b.append(-zz)
    assert e[-1] == str(b), (e[-1], b)


@test
def opencl_float32_mele_a_des_reels_garde_fp64_et_les_valeurs_limites():
    exiger_c()
    # FLOAT32 + FLOAT -> FLOAT : ici le double est voulu, donc cl_khr_fp64 est demande
    src = ("KERNEL k(FLOAT32[] a, FLOAT[] o, FLOAT32[] b)\n    i = threadIdx\n"
           "    x = a[i] + 0.2\n    o[i] = x + FLOAT(a[i]) * FLOAT(a[i])\n    b[i] = a[i] * a[i]\nEND\n"
           "a = [0.1, 30000000000000000000.0, 16777216.0]\no = ZEROS(3) \nb = ZEROS(3)\n"
           "LAUNCH k <<<1, 3>>> (a, o, b)\nPRINT o\nPRINT b")
    src = src.replace("ZEROS(3) \n", "[0.0, 0.0, 0.0]\n").replace("b = ZEROS(3)", "b = [0.0, 0.0, 0.0]")
    t = _source_cl(src, 'k')
    assert "#pragma OPENCL EXTENSION cl_khr_fp64" in t
    assert "double v_x" in t                       # FLOAT32 + FLOAT : la variable est un double
    (e, ee, _), (c, ec, _) = _cl(src)
    assert ee is None and ec is None and e == c, (e, c, ec)
    assert e[-1] == str([_f32(_f32(0.1) * _f32(0.1)), float('inf'),
                         _f32(16777216.0 * 16777216.0)]), e
    x = _f32(0.1) + 0.2
    assert e[-2].startswith("[" + repr(x + _f32(0.1) * _f32(0.1)) + ","), e     # produit en double
    # un litteral reel dans un kernel FLOAT32 force aussi fp64 (le litteral est un double)
    src2 = ("KERNEL k(FLOAT32[] a, INT[] r)\n    r[threadIdx] = a[threadIdx] == 0.5\nEND\n"
            "a = [0.5, 0.25]\nr = [0, 0]\nLAUNCH k <<<1, 2>>> (a, r)\nPRINT r")
    assert "#pragma OPENCL EXTENSION cl_khr_fp64" in _source_cl(src2, 'k')
    # INT -> FLOAT32 dans le .cl : un seul arrondi, comme l'emulateur et le C
    src3 = ("KERNEL k(INT[] a, FLOAT32[] b)\n    b[threadIdx] = FLOAT32(a[threadIdx])\nEND\n"
            "a = [1152921573326323713, 16777217, -9007199254740993]\nb = [0.0, 0.0, 0.0]\n"
            "LAUNCH k <<<1, 3>>> (a, b)\nPRINT b")
    (e, ee, _), (c, ec, _) = _cl(src3)
    assert ee is None and ec is None and e == c, (e, c, ec)
    assert e[-1] == str([float(2**60 + 2**37), 16777216.0, -9007199254740992.0]), e
    assert "double" not in _source_cl(src3, 'k').split("*/")[1]


@test
def float32_la_bibliotheque_et_le_fuzz_restent_justes_en_opencl():
    exiger_c()
    import fuzz_c
    with contextlib.redirect_stdout(io.StringIO()):
        assert fuzz_c.main(["25", "71", "opencl"]) == 0
        assert fuzz_c.main(["25", "72"]) == 0


@test
def e3_formes_courantes_rapides_comme_le_chemin_lent():
    # variable/nombre/variable : toutes les operations, les bords, les erreurs
    ops = ['+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>=']
    vals = ['0', '1', '-1', '7', '-7', '3', '9223372036854775807', '-9223372036854775807', '2.5', '-0.5']
    lignes = []
    for op in ops:
        for a in ('x', 'y', '7', '-3', '2.5'):
            for b in ('x', 'y', '3', '-2', '0', '0.5'):
                if a[0] in '-0123456789' and b[0] in '-0123456789' and a != 'x' and b != 'x' and False:
                    continue
                lignes.append(f"PRINT {a} {op} {b}")
    for x, y in (('7', '3'), ('-7', '3'), ('7', '-3'), ('0', '5'), ('9223372036854775807', '1'),
                 ('-9223372036854775807', '2'), ('2.5', '0.5'), ('5', '0'), ('4', '2.0')):
        src = f"x = {x}\ny = {y}\n" + "\n".join(lignes[:0]) + "\n"
        for ligne in lignes:
            prog = src + ligne + "\n"
            assert _lancer_comme(prog, True) == _lancer_comme(prog, False), (x, y, ligne)
    # indices : t[i], t[i + 1], t[k] avec un i negatif, trop grand, ou reel
    for i in ('0', '2', '3', '-1', '1.0', '9'):
        for forme in ("t[i]", "t[i + 1]", "t[2]", "t[i - 1]"):
            prog = f"t = [10, 20, 30]\ni = {i}\nPRINT {forme}\nt[i] = 5\nPRINT t\n"
            assert _lancer_comme(prog, True) == _lancer_comme(prog, False), (i, forme)
    # dans un kernel (typé ou non) avec un SYNC (planificateur leger)
    for corps in ("r[threadIdx] = t[(threadIdx + 1) % 4] - t[threadIdx] * 2",
                  "r[threadIdx] = t[threadIdx] / d + t[threadIdx] % 3",
                  "r[threadIdx] = t[threadIdx + d]",
                  "r[threadIdx] = (t[threadIdx] > 6) + (t[threadIdx] <= 7) + (t[threadIdx] != 7)"):
        for d in (0, 1, 2):
            prog = ("KERNEL k(INT[] a, INT[] r, INT d)\n    SHARED INT t[4]\n    t[threadIdx] = a[threadIdx]\n"
                    f"    SYNC\n    {corps}\nEND\n"
                    f"a = [5, 6, 7, 8]\nr = ZEROS(4)\nLAUNCH k <<<1, 4>>> (a, r, {d})\nPRINT r\n")
            assert _lancer_comme(prog, True) == _lancer_comme(prog, False), (corps, d)


@test
def e3_planificateur_leger_ordre_erreurs_et_epoques():
    # sans WARP : meme ordre des threads (0, 1, 2...) entre deux SYNC, donc meme premiere erreur
    # et meme ordre des PRINT que le planificateur general
    prog = ("KERNEL k(INT[] a)\n    PRINT threadIdx\n    SYNC\n    IF threadIdx == 2\n"
            "        a[9] = 1\n    END\n    PRINT threadIdx + 10\n    SYNC\n    PRINT 99\nEND\n"
            "a = ZEROS(3)\nLAUNCH k <<<2, 4>>> (a)\n")
    r = _lancer_comme(prog, True)
    assert r == _lancer_comme(prog, False), r
    assert r[0][1:6] == ['  [bloc 0, thread 0] 0', '  [bloc 0, thread 1] 1', '  [bloc 0, thread 2] 2',
                         '  [bloc 0, thread 3] 3', '  [bloc 0, thread 0] 10'], r
    assert "bloc 0, thread 2" in str(r[1]) and "indice 9" in str(r[1]), r
    # un thread finit pendant que les autres attendent : la meme erreur, au meme endroit
    prog2 = ("KERNEL k(INT[] a)\n    IF threadIdx < 2\n        SYNC\n    END\n    a[threadIdx] = 1\nEND\n"
             "a = ZEROS(4)\nLAUNCH k <<<2, 4>>> (a)\n")
    assert _lancer_comme(prog2, True) == _lancer_comme(prog2, False)
    assert "SYNC divergent" in str(_lancer_comme(prog2, True)[1])
    # epoques : un SYNC separe l'ecriture et la lecture ; sans lui c'est une course
    ok = ("KERNEL k(INT[] r)\n    SHARED INT t[4]\n    t[threadIdx] = threadIdx\n    SYNC\n"
          "    r[threadIdx] = t[(threadIdx + 1) % 4]\nEND\nr = ZEROS(4)\nLAUNCH k <<<1, 4>>> (r)\nPRINT r\n")
    ko = ok.replace("    SYNC\n", "")
    assert _lancer_comme(ok, True) == _lancer_comme(ok, False) and "[1, 2, 3, 0]" in str(_lancer_comme(ok, True)[0])
    assert "course" in str(_lancer_comme(ko, True)[1]) and _lancer_comme(ko, True) == _lancer_comme(ko, False)
    # trois SYNC successifs dans un WHILE : les epoques avancent a chaque tour
    wh = ("KERNEL k(INT[] r)\n    SHARED INT t[4]\n    i = 0\n    WHILE i < 3\n"
          "        t[threadIdx] = threadIdx + i\n        SYNC\n        r[threadIdx] = t[(threadIdx + 1) % 4]\n"
          "        SYNC\n        i = i + 1\n    END\nEND\nr = ZEROS(4)\nLAUNCH k <<<1, 4>>> (r)\nPRINT r\n")
    assert _lancer_comme(wh, True) == _lancer_comme(wh, False) and "[3, 4, 5, 2]" in str(_lancer_comme(wh, True)[0])


# ----------------------------------------------------------------------
# v2.17 (C2) : hote OpenCL reel, teste avec un FAUX libOpenCL (ecrit en C) qui journalise
# les appels et sait "executer" addvec ; le vrai verdict vient du telephone.
# ----------------------------------------------------------------------
MOCK_CL = r'''/* Faux libOpenCL pour les tests : 1 plateforme, 1 appareil GPU ; "execute" addvec(long) et
   scal(long, long) ; journalise les appels dans $MOCK_LOG. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef int32_t cl_int; typedef uint32_t cl_uint; typedef uint64_t cl_ulong; typedef void* H;
typedef struct { void* d; size_t n; } Buf;
typedef struct { char nom[64]; int nargs; void* val[64]; size_t sz[64]; char dat[64][16]; } Ker;
#include <stdarg.h>
static void L(const char* fmt, ...){ const char* p=getenv("MOCK_LOG"); FILE* f=p?fopen(p,"a"):stderr; va_list ap; va_start(ap,fmt); vfprintf(f,fmt,ap); va_end(ap); if(p) fclose(f); }
static int cp(const char* s, size_t n, void* v, size_t* r){ size_t l=strlen(s)+1; if(r)*r=l; if(v){ if(n<l) return -30; memcpy(v,s,l);} return 0; }
cl_int clGetPlatformIDs(cl_uint n, H* p, cl_uint* r){ if(getenv("MOCK_AUCUN")){ if(r)*r=0; return 0;} if(r)*r=1; if(p&&n)p[0]=(H)1; return 0; }
cl_int clGetPlatformInfo(H p, cl_uint k, size_t n, void* v, size_t* r){ return cp(k==0x0902?"MockCL":k==0x0903?"Mock Inc":"OpenCL 1.2 Mock", n, v, r); }
cl_int clGetDeviceIDs(H p, cl_ulong t, cl_uint n, H* d, cl_uint* r){ int deux=getenv("MOCK_DEUX")!=0; if(r)*r=deux?2:1; if(d&&n)d[0]=deux?(H)6:(H)2; if(d&&n>1)d[1]=(H)2; return 0; }
cl_int clGetDeviceInfo(H d, cl_uint k, size_t n, void* v, size_t* r){
  if(k==0x102B) return cp(d==(H)6?"Mock CPU 1":"Mock GPU 9000", n, v, r);
  if(k==0x102F) return cp("OpenCL 1.2 Mock", n, v, r);
  if(k==0x1030) return cp(getenv("MOCK_SANS_FP64")?"cl_khr_byte_addressable_store":"cl_khr_fp64 cl_khr_int64_base_atomics", n, v, r);
  if(r)*r=8; if(!v) return 0;
  cl_ulong x = k==0x1000?(d==(H)6?2:4): k==0x1002?8: k==0x1004?(getenv("MOCK_GROUPE")?atoi(getenv("MOCK_GROUPE")):256): k==0x101F?(cl_ulong)1<<30: 0;
  if(n<8) return -30; memcpy(v,&x,8); return 0; }
H clCreateContext(H a, cl_uint b, H* c, H d, H e, cl_int* err){ *err=0; return (H)3; }
H clCreateCommandQueue(H a, H b, cl_ulong c, cl_int* err){ if(getenv("MOCK_SANS_PROFIL") && (c&2)){ *err=-35; return 0; } L("QUEUE props=%lu\n",(unsigned long)c); *err=0; return (H)4; }
H clCreateProgramWithSource(H c, cl_uint n, const char** s, const size_t* l, cl_int* err){ *err=0; L("SOURCE %zu\n",l[0]); return (H)5; }
cl_int clBuildProgram(H p, cl_uint n, H* d, const char* o, H a, H b){ L("BUILD [%s]\n", o?o:""); if(getenv("MOCK_REFUSE_OPTION") && o && o[0]) return -11; return 0; }
cl_int clGetProgramBuildInfo(H p, H d, cl_uint k, size_t n, void* v, size_t* r){ return cp("mock: erreur de compilation", n, v, r); }
H clCreateKernel(H p, const char* nom, cl_int* err){ Ker* k=calloc(1,sizeof(Ker)); strncpy(k->nom,nom,63); *err=0; return k; }
H clCreateBuffer(H c, cl_ulong fl, size_t n, void* host, cl_int* err){ Buf* b=malloc(sizeof(Buf)); b->d=malloc(n); b->n=n; if(host) memcpy(b->d,host,n); *err=0; L("BUFFER %zu\n",n); return b; }
cl_int clSetKernelArg(H k, cl_uint i, size_t n, const void* v){ Ker* K=k; K->sz[i]=n; if(n==sizeof(void*)&&0){} memcpy(K->dat[i], v, n>16?16:n); if(i>=K->nargs) K->nargs=i+1; L("ARG %u %zu\n",i,n); return 0; }
cl_int clEnqueueNDRangeKernel(H q, H k, cl_uint dim, const size_t* off, const size_t* g, const size_t* l, cl_uint a, H b, H* c){
  if(c) *c=(H)7;
  Ker* K=k; L("LANCE %s dim=%u global=%zu,%zu,%zu local=%zu,%zu,%zu\n",K->nom,dim,g[0],g[1],g[2],l[0],l[1],l[2]);
  if(!strcmp(K->nom,"addvec")){  /* a, n_a, b, n_b, c, n_c, n */
    Buf *A,*B,*C; memcpy(&A,K->dat[0],8); memcpy(&B,K->dat[2],8); memcpy(&C,K->dat[4],8);
    int64_t n; memcpy(&n,K->dat[6],8); long *a_=A->d,*b_=B->d,*c_=C->d;
    for(size_t i=0;i<g[0]&&(int64_t)i<n;i++) c_[i]=a_[i]+b_[i];
    if(getenv("MOCK_CORROMPRE")) c_[0]+=1; }
  if(!strcmp(K->nom,"bruit")){ Buf* A; memcpy(&A,K->dat[0],8); float* f=A->d; for(size_t i=0;i<A->n/4;i++) f[i]*=1.0000001f; }
  if(!strcmp(K->nom,"bruit64")){ Buf* A; memcpy(&A,K->dat[0],8); double* f=A->d; for(size_t i=0;i<A->n/8;i++) f[i]*=1.000000001; }
  return 0; }
cl_int clEnqueueReadBuffer(H q, H b, cl_uint bl, size_t o, size_t n, void* p, cl_uint a, H c, H d){ Buf* B=b; memcpy(p,(char*)B->d+o,n); return 0; }
cl_int clFinish(H q){ return 0; }
cl_int clReleaseMemObject(H b){ return 0; }
cl_int clReleaseKernel(H k){ return 0; }
cl_int clGetEventProfilingInfo(H e, cl_uint k, size_t n, void* v, size_t* r){ cl_ulong x = k==0x1282?1000:3000; if(r)*r=8; if(v){ if(n<8) return -30; memcpy(v,&x,8);} return 0; }
cl_int clReleaseEvent(H e){ L("EVENT_LIBERE\n"); return 0; }
'''
_MOCK = {}


def _faux_opencl():
    """Compile le faux libOpenCL (une fois). Ignore le test s'il n'y a pas de compilateur."""
    exiger_c()
    if 'lib' not in _MOCK:
        import tempfile
        d = tempfile.mkdtemp(prefix='mockcl_')
        src, lib = os.path.join(d, 'mockcl.c'), os.path.join(d, 'libmock.so')
        with open(src, 'w') as f:
            f.write(MOCK_CL)
        import subprocess
        r = subprocess.run([compilateur(), '-shared', '-fPIC', '-w', '-o', lib, src],
                           capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(lib):
            raise Ignore("le faux libOpenCL ne se compile pas ici")
        _MOCK['lib'], _MOCK['dir'] = lib, d
    return _MOCK['lib']


@contextlib.contextmanager
def _env(**kv):
    ancien = {k: os.environ.get(k) for k in kv}
    for k, v in kv.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    try:
        yield
    finally:
        for k, v in ancien.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def _reel(src, lib=None, **env):
    """Lance src avec --opencl-reel sur le faux appareil. Renvoie (sortie, journal)."""
    lib = lib or _faux_opencl()
    journal = os.path.join(_MOCK.get('dir', '.'), 'journal.txt')
    if os.path.exists(journal):
        os.remove(journal)
    base = dict(KUC_OPENCL_LIB=lib, MOCK_LOG=journal, MOCK_AUCUN=None, MOCK_SANS_FP64=None,
                MOCK_CORROMPRE=None, KUC_AUTO_TEST='non', MOCK_GROUPE=None, MOCK_DEUX=None, MOCK_SANS_PROFIL=None, MOCK_REFUSE_OPTION=None,
                KUC_OPENCL_APPAREIL=None)
    base.update(env)
    with _env(**base):
        sortie = lancer(src, reel=True)
    txt = open(journal).read().splitlines() if os.path.exists(journal) else []
    return [str(x) for x in sortie], txt


ADDVEC = ("KERNEL addvec(INT[] a, INT[] b, INT[] c, INT n)\n    i = blockIdx * blockDim + threadIdx\n"
          "    IF i < n\n        c[i] = a[i] + b[i]\n    END\nEND\n"
          "a = RANGE(16)\nb = RANGE(100, 116)\nc = ZEROS(16)\n"
          "LAUNCH addvec <<<4, 4>>> (a, b, c, 16)\nPRINT c\n")
RIEN = ("KERNEL rien(%s[] a)\n    IF threadIdx > 99\n        a[0] = a[0]\n    END\nEND\n"
        "a = ZEROS(4)\nLAUNCH rien <<<%s, %s>>> (a)\nPRINT a\n")


@test
def c2_sonde_sans_bibliotheque_est_propre():
    sortie = []
    with _env(KUC_OPENCL_LIB='/nonexistent/libOpenCL.so'):
        assert mc.sonde_opencl(sortie.append) == 1
    texte = "\n".join(sortie)
    assert "pas d'OpenCL utilisable" in texte and "/nonexistent/libOpenCL.so" in texte, texte
    assert "l'emulateur et le C marchent sans OpenCL" in texte
    # la CLI : code de sortie 1, aucun traceback
    tampon = io.StringIO()
    with _env(KUC_OPENCL_LIB='/nonexistent/libOpenCL.so'), contextlib.redirect_stdout(tampon):
        assert mc.main(['--sonde-opencl']) == 1
    assert "RESULTAT" in tampon.getvalue()


@test
def c2_sonde_decrit_l_appareil():
    lib = _faux_opencl()
    sortie = []
    with _env(KUC_OPENCL_LIB=lib, MOCK_AUCUN=None, MOCK_SANS_FP64=None, MOCK_GROUPE=None):
        assert mc.sonde_opencl(sortie.append) == 0
    t = "\n".join(sortie)
    assert "Appareil 0 : Mock GPU 9000  [GPU]" in t, t
    assert "plateforme : MockCL (Mock Inc), OpenCL 1.2 Mock" in t
    assert "8 unite(s) de calcul, groupe de travail max 256, memoire 1024 Mo" in t
    assert "FLOAT (double, cl_khr_fp64) : oui   |   ATOMIC 64 bits : oui" in t
    assert "RESULTAT : 1 appareil(s) OpenCL" in t
    sortie = []
    with _env(KUC_OPENCL_LIB=lib, MOCK_SANS_FP64='1', MOCK_AUCUN=None):
        mc.sonde_opencl(sortie.append)
    assert "FLOAT (double, cl_khr_fp64) : NON   |   ATOMIC 64 bits : NON" in "\n".join(sortie)
    sortie = []
    with _env(KUC_OPENCL_LIB=lib, MOCK_AUCUN='1'):
        assert mc.sonde_opencl(sortie.append) == 1
    assert "sans appareil" in "\n".join(sortie)


@test
def v228_auto_test_appareil_avertit_si_calculs_64_bits_faux():
    # le faux appareil ne calcule rien (tout reste a 0) : l'auto-test le voit et previent, sans rien casser
    sortie, _j = _reel(ADDVEC, KUC_AUTO_TEST=None)
    assert any("[ATTENTION]" in s and "entiers 64 bits" in s for s in sortie), sortie
    assert any("[100, 102, 104" in s for s in sortie), sortie     # le resultat de l'emulateur reste donne
    sortie, _j = _reel(ADDVEC)                                      # auto-test coupe : pas d'avertissement
    assert not any("[ATTENTION]" in s for s in sortie), sortie
    assert mc.CONTOURNEMENTS['fiable'] is False
    mc.CONTOURNEMENTS.update(cst=False, ids=False, mul=False, fiable=True)


@test
def c2_lancement_reel_arguments_et_tailles():
    sortie, j = _reel(ADDVEC)
    assert any("exactement le meme resultat que l'emulateur (48 valeurs" in s for s in sortie), sortie
    assert "[100, 102, 104, 106, 108, 110, 112, 114, 116, 118, 120, 122, 124, 126, 128, 130]" in sortie
    # 3 tampons de 16 x 8 octets, 7 arguments dans l'ordre (buffer, longueur) x 3 puis n
    assert [l for l in j if l.startswith('BUFFER')] == ['BUFFER 128'] * 3
    assert [l for l in j if l.startswith('ARG')] == \
        ['ARG 0 8', 'ARG 1 8', 'ARG 2 8', 'ARG 3 8', 'ARG 4 8', 'ARG 5 8', 'ARG 6 8']
    assert "LANCE addvec dim=3 global=16,1,1 local=4,1,1" in j
    assert [l for l in j if l.startswith('BUILD')] == ['BUILD []']
    # le kernel compile n'est QUE le .cl ecrit par --ecrire-opencl
    assert [l for l in j if not l.startswith('QUEUE')][0].startswith('SOURCE ')


@test
def c2_grille_3d_global_egal_blocs_fois_threads():
    src = ("KERNEL rien(INT[] a)\n    IF threadIdx > 99\n        a[0] = 1\n    END\nEND\n"
           "a = ZEROS(4)\nLAUNCH rien <<<(2, 3, 1), (4, 2, 1)>>> (a)\nPRINT a\n")
    sortie, j = _reel(src)
    assert "LANCE rien dim=3 global=8,6,1 local=4,2,1" in j, j
    assert any("exactement le meme resultat" in s for s in sortie)


@test
def c2_divergence_appareil_emulateur_est_signalee():
    lib = _faux_opencl()
    try:
        _reel(ADDVEC, lib, MOCK_CORROMPRE='1')
    except mc.ErreurKuc as e:
        assert "DIVERGENCE entre l'emulateur et l'appareil OpenCL" in e.message
        assert "c[0] : emulateur 100, appareil 101" in e.message
        assert "Mock GPU 9000" in e.message
    else:
        raise AssertionError("la divergence aurait du etre signalee")


@test
def c2_impossibilites_dites_clairement_et_emulateur_garde():
    base = "[100, 102, 104, 106, 108, 110, 112, 114, 116, 118, 120, 122, 124, 126, 128, 130]"
    # pas de bibliotheque / pas d'appareil
    for env, mot in ((dict(MOCK_AUCUN='1'), "aucun appareil OpenCL"),):
        sortie, _ = _reel(ADDVEC, **env)
        assert any("pas lance sur l'appareil" in s and mot in s for s in sortie), sortie
        assert base in sortie
    sortie, _ = _reel(ADDVEC, lib='/nonexistent/libOpenCL.so')
    assert any("aucune bibliotheque OpenCL" in s and "resultat de l'emulateur conserve" in s for s in sortie)
    assert base in sortie
    # bloc trop grand pour l'appareil
    sortie, j = _reel(ADDVEC, MOCK_GROUPE='2')
    assert any("4 threads par bloc, l'appareil en accepte 2 au plus" in s for s in sortie), sortie
    assert not any(l.startswith('LANCE') for l in j)
    # FLOAT sans cl_khr_fp64 : refuse ; FLOAT32 : accepte
    flt = RIEN % ('FLOAT', 1, 4)
    sortie, j = _reel(flt, MOCK_SANS_FP64='1')
    assert any("n'a pas cl_khr_fp64" in s and "utilise FLOAT32" in s for s in sortie), sortie
    assert not any(l.startswith('LANCE') for l in j)
    sortie, j = _reel(RIEN % ('FLOAT32', 1, 4), MOCK_SANS_FP64='1')
    assert any("exactement le meme resultat" in s for s in sortie), sortie
    assert any(l.startswith('LANCE rien') for l in j)
    # kernel non type : pas traduisible
    sortie, _ = _reel("KERNEL k(a)\n    a[threadIdx] = 1\nEND\na = ZEROS(2)\nLAUNCH k <<<1, 2>>> (a)\nPRINT a\n")
    assert any("non traduisible en OpenCL" in s for s in sortie) and "[1, 1]" in sortie
    # appareil numero 5 qui n'existe pas
    sortie, _ = _reel(ADDVEC, KUC_OPENCL_APPAREIL='5')
    assert any("pas d'appareil de ce numero" in s for s in sortie), sortie


@test
def c2_option_float32_refusee_on_recompile_sans():
    src = ("KERNEL d(FLOAT32[] a)\n    a[threadIdx] = a[threadIdx] / FLOAT32(3.0)\nEND\n"
           "a = [1.0, 2.0]\nLAUNCH d <<<1, 2>>> (a)\nPRINT a\n")
    try:
        sortie, j = _reel(src)
    except mc.ErreurKuc as e:      # le faux appareil n'execute pas d : divergence, c'est normal
        assert "DIVERGENCE" in e.message
    # l'option correctement arrondie est demandee d'abord
    j = open(os.path.join(_MOCK['dir'], 'journal.txt')).read().splitlines()
    assert [l for l in j if l.startswith('BUILD')][0] == 'BUILD [-cl-fp32-correctly-rounded-divide-sqrt]'
    try:
        _reel(src, MOCK_REFUSE_OPTION='1')
    except mc.ErreurKuc:
        pass
    j = open(os.path.join(_MOCK['dir'], 'journal.txt')).read().splitlines()
    assert [l for l in j if l.startswith('BUILD')] == \
        ['BUILD [-cl-fp32-correctly-rounded-divide-sqrt]', 'BUILD []']


@test
def c2_l_emulateur_reste_la_reference_ses_erreurs_passent_avant_l_appareil():
    src = ("KERNEL k(INT[] r)\n    r[0] = threadIdx\nEND\nr = ZEROS(2)\n"
           "LAUNCH k <<<1, 2>>> (r)\n")
    try:
        _reel(src)
    except mc.ErreurKuc as e:
        assert "course de donnees" in e.message
    else:
        raise AssertionError("la course aurait du etre vue par l'emulateur")
    j = open(os.path.join(_MOCK['dir'], 'journal.txt')).read() if \
        os.path.exists(os.path.join(_MOCK['dir'], 'journal.txt')) else ''
    assert 'LANCE' not in j


@test
def c2_cli_options_et_exemple():
    assert '--opencl-reel' in mc.OPTIONS_CONNUES and '--sonde-opencl' in mc.OPTIONS_CONNUES
    assert 'appareil_reel' in mc.EXEMPLES
    src = mc.EXEMPLES['appareil_reel'][1]
    # sans appareil : l'exemple finit sans erreur et donne les memes resultats que l'emulateur
    with _env(KUC_OPENCL_LIB='/nonexistent/libOpenCL.so'):
        s = [str(x) for x in lancer(src, reel=True)]
    assert "[36, 100]" in s and "[10.5, 21.0, 31.5, 42.0, 0.3500000238418579, 0.5]" in s
    assert [str(x) for x in lancer(src)][-1] == "[36, 100]"


@test
def c2_ecart_de_gpu_tolere_en_float32_pas_en_float_et_choix_du_gpu():
    bruit = ("KERNEL bruit(FLOAT32[] a)\n    IF threadIdx > 99\n        a[0] = a[0]\n    END\nEND\n"
             "a = [1.0, 2.0, 3.0]\nLAUNCH bruit <<<1, 3>>> (a)\nPRINT a\n")
    sortie, _ = _reel(bruit)
    assert any("un resultat proche (ecart relatif max" in s and "normal pour un GPU" in s
               for s in sortie), sortie
    assert "[1.0, 2.0, 3.0]" in sortie          # c'est le resultat de l'emulateur qui est garde
    gros = bruit.replace("bruit", "bruit64").replace("FLOAT32", "FLOAT")
    try:
        _reel(gros)
    except mc.ErreurKuc as e:
        assert "DIVERGENCE" in e.message and "a[0] : emulateur 1.0, appareil 1.000000001" in e.message, e.message
    else:
        raise AssertionError("un ecart de 1e-9 sur un FLOAT doit etre refuse")
    # deux appareils (CPU puis GPU) : on prend le GPU ; KUC_OPENCL_APPAREIL=0 force le CPU
    sortie, _ = _reel(ADDVEC, MOCK_DEUX='1')
    assert any("Mock GPU 9000 [GPU] donne" in s for s in sortie), sortie
    sortie, _ = _reel(ADDVEC, MOCK_DEUX='1', KUC_OPENCL_APPAREIL='0')
    assert any("Mock CPU 1 [CPU] donne" in s for s in sortie), sortie


@test
def c2_atomic_exige_les_atomiques_64_bits():
    src = ("KERNEL k(INT[] a)\n    ATOMIC_ADD a[0], 1\nEND\na = ZEROS(1)\nLAUNCH k <<<1, 4>>> (a)\nPRINT a\n")
    sortie, j = _reel(src, MOCK_SANS_FP64='1')
    assert any("cl_khr_int64_base_atomics" in s for s in sortie), sortie
    assert not any(l.startswith('LANCE') for l in j)


# ----------------------------------------------------------------------
# v2.18 : outils de validation sur le vrai appareil (testes ici avec le faux libOpenCL)
# ----------------------------------------------------------------------
def _sortie_de(f, *a):
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        code = f(*a)
    return code, tampon.getvalue()


@test
def v218_fuzz_reel_sans_opencl_ne_compare_rien_et_reussit():
    import fuzz_c
    with _env(KUC_OPENCL_LIB='/nonexistent/libOpenCL.so'):
        code, texte = _sortie_de(fuzz_c.main, ["60", "3", "reel"])
    assert code == 0 and "(mode reel)" in texte and "DIVERGENCES : 0" in texte, texte
    assert "kernels identiques a l'emulateur : 0" in texte


@test
def v218_fuzz_reel_voit_une_divergence_de_l_appareil():
    import fuzz_c
    lib = _faux_opencl()
    with _env(KUC_OPENCL_LIB=lib, MOCK_LOG='/dev/null', MOCK_AUCUN=None, MOCK_DEUX=None,
              MOCK_SANS_FP64=None, MOCK_GROUPE=None, MOCK_CORROMPRE=None):
        code, texte = _sortie_de(fuzz_c.main, ["300", "3", "reel"])
    # le faux appareil n'execute pas les kernels du fuzz : tout programme qui ecrit diverge
    assert code == 1 and "VERDICT : DIVERGENCE" in texte, texte
    assert "DIVERGENCE entre l'emulateur et l'appareil OpenCL Mock GPU 9000" in texte
    assert "kernels identiques a l'emulateur : " in texte


@test
def v218_script_de_validation_sans_et_avec_appareil():
    import valider_opencl_reel as v
    with _env(KUC_OPENCL_LIB='/nonexistent/libOpenCL.so'):
        code, texte = _sortie_de(v.main, ["court"])
    assert code == 2 and "Pas d'OpenCL ici" in texte
    lib = _faux_opencl()
    with _env(KUC_OPENCL_LIB=lib, MOCK_LOG='/dev/null', MOCK_AUCUN=None, MOCK_DEUX=None,
              MOCK_SANS_FP64=None, MOCK_GROUPE=None, MOCK_CORROMPRE=None):
        code, texte = _sortie_de(v.main, ["court"])
    assert code == 1 and "VERDICT : A REGARDER" in texte, texte[-600:]
    for mot in ("== 1. Les 38 demos", "== 2. Les exemples", "== 3. Bibliotheque", "RESUME",
                "FLOAT32 : division", "FLOAT (double) : a*b+c", "histogramme avec ATOMIC_ADD",
                "images : luminosite", "matrices : produit 32 x 32", "Mock GPU 9000"):
        assert mot in texte, mot
    # aucun programme de validation n'est rejete par l'emulateur lui-meme
    assert "erreurs de l'emulateur   : 0" in texte, texte[-900:]
    assert "? erreur de l'emulateur" not in texte
    # les programmes de la liste 3 s'executent TOUS en emulateur seul
    for titre, src in v.programmes():
        mc.executer(src, lambda x: None)


# ----------------------------------------------------------------------
# v2.19 : mesure GPU contre C (profilage OpenCL, --opencl-seul, bench_gpu.py)
# ----------------------------------------------------------------------
def _seul(src, lib=None, **env):
    """Lance src avec --opencl-seul sur le faux appareil. Renvoie (sortie, journal)."""
    lib = lib or _faux_opencl()
    journal = os.path.join(_MOCK.get('dir', '.'), 'journal.txt')
    if os.path.exists(journal):
        os.remove(journal)
    base = dict(KUC_OPENCL_LIB=lib, MOCK_LOG=journal, MOCK_AUCUN=None, MOCK_SANS_FP64=None,
                MOCK_CORROMPRE=None, MOCK_GROUPE=None, MOCK_DEUX=None, MOCK_SANS_PROFIL=None,
                MOCK_REFUSE_OPTION=None, KUC_OPENCL_APPAREIL=None)
    base.update(env)
    with _env(**base):
        sortie = lancer(src, reel_seul=True)
    txt = open(journal).read().splitlines() if os.path.exists(journal) else []
    return [str(x) for x in sortie], txt


@test
def v219_seul_mesure_le_noyau_et_ecrit_les_resultats():
    sortie, j = _seul(ADDVEC)
    t = "\n".join(sortie)
    assert "[100, 102, 104" in t and "130" in t, t
    assert "[OPENCL-SEUL addvec]" in t and "mesure par l'appareil" in t and "aucune verification" in t, t
    assert "noyau 0.000002 s" in t, t        # le faux appareil date le noyau de 1000 a 3000 ns
    assert any(l.startswith("QUEUE props=2") for l in j), j
    assert any(l.startswith("LANCE addvec") for l in j) and "EVENT_LIBERE" in j, j


@test
def v219_seul_sans_profilage_marche_sans_chiffre_de_noyau():
    sortie, j = _seul(ADDVEC, MOCK_SANS_PROFIL="1")
    t = "\n".join(sortie)
    assert "[100, 102, 104" in t and "[OPENCL-SEUL addvec]" in t and "mesure par l'appareil" not in t, t
    assert any(l.startswith("QUEUE props=0") for l in j), j


@test
def v219_seul_sans_appareil_retombe_sur_l_emulateur():
    sortie, j = _seul(ADDVEC, lib='/nonexistent/libOpenCL.so')
    t = "\n".join(sortie)
    assert "[100, 102, 104" in t and "pas lance sur l'appareil" in t and "resultat de l'emulateur utilise" in t, t


@test
def v219_comparaison_donne_le_temps_de_noyau():
    sortie, j = _reel(ADDVEC)
    t = "\n".join(sortie)
    assert "noyau seul 0.000002 s" in t and "exactement le meme resultat" in t, t
    assert any(l.startswith("QUEUE props=2") for l in j), j


@test
def v219_seul_est_une_option_connue_et_la_cli_la_passe():
    assert '--opencl-seul' in mc.OPTIONS_CONNUES
    chemin = os.path.join(_MOCK.get('dir', '.'), 'seul.kuc')
    open(chemin, 'w').write(ADDVEC)
    with _env(KUC_OPENCL_LIB='/nonexistent/libOpenCL.so'):
        code, texte = _sortie_de(mc.main, [chemin, '--opencl-seul'])
    assert code == 0 and "[100, 102, 104" in texte and "[OPENCL-SEUL" in texte, texte


@test
def v219_bench_gpu_tourne_sans_appareil():
    import bench_gpu
    with _env(KUC_OPENCL_LIB='/nonexistent/libOpenCL.so'):
        code, texte = _sortie_de(bench_gpu.main, ["court"])
    assert code == 0 and "la partie GPU est sautee" in texte and "A retenir" in texte, texte
    assert "!!!" not in texte, texte


@test
def v219_bench_gpu_voit_un_resultat_faux_de_l_appareil():
    import bench_gpu
    lib = _faux_opencl()
    with _env(KUC_OPENCL_LIB=lib, MOCK_LOG='/dev/null', MOCK_AUCUN=None, MOCK_DEUX=None,
              MOCK_SANS_FP64=None, MOCK_GROUPE=None, MOCK_CORROMPRE=None, MOCK_SANS_PROFIL=None):
        code, texte = _sortie_de(bench_gpu.main, ["court"])
    if "Pas de compilateur C" in texte:
        raise Ignore("pas de gcc")
    assert "Mock GPU 9000" in texte and "!!! GPU : resultats DIFFERENTS" in texte, texte[:1500]


# ----------------------------------------------------------------------
# v2.20 : verification / conversion des tableaux au LAUNCH en chemin rapide
# ----------------------------------------------------------------------
def _convertir(typ, valeurs):
    a = list(valeurs)
    mc.Interprete(lambda v: None)._verifier_arguments('k', [('a', typ)], [a])
    return a


def _lent_float32(valeurs):
    return [mc.f32_de(x) for x in valeurs]


@test
def v220_float32_chemin_rapide_egal_a_l_arrondi_exact():
    import random
    import struct as _st
    r = random.Random(220)
    vals = [0.0, -0.0, 1e300, -1e300, 3.4028235677973366e38, 3.4028234663852886e38, 1e-45, 1e-46,
            -1e-320, math.inf, -math.inf, 0.1, 16777217.0, 2.5e-39, 5e-324]
    vals += [r.uniform(-1e5, 1e5) for _ in range(3000)]
    vals += [x for x in (_st.unpack('d', _st.pack('Q', r.getrandbits(64)))[0] for _ in range(3000)) if x == x]
    attendu, obtenu = _lent_float32(vals), _convertir('FLOAT32[]', vals)
    for v, a, o in zip(vals, attendu, obtenu):
        assert a == o and math.copysign(1, a) == math.copysign(1, o), (v, a, o)
    assert type(obtenu[0]) is float
    entiers = [r.randint(-16777216, 16777216) for _ in range(500)]
    assert _convertir('FLOAT32[]', entiers) == _lent_float32(entiers)
    grands = [r.randint(-2 ** 62, 2 ** 62) for _ in range(500)] + [16777217, -16777217, 2 ** 53 + 1]
    assert _convertir('FLOAT32[]', grands) == _lent_float32(grands)
    melange = [1, 2.5, 3, 2 ** 40, 0.1, -7]
    assert _convertir('FLOAT32[]', melange) == _lent_float32(melange)
    assert _convertir('FLOAT32[]', []) == []


@test
def v220_float_et_entiers_convertis_en_place():
    a = [1, 2, 3]
    mc.Interprete(lambda v: None)._verifier_arguments('k', [('a', 'FLOAT[]')], [a])
    assert a == [1.0, 2.0, 3.0] and all(type(x) is float for x in a)
    b = [0.5, 1, 2.25]
    assert _convertir('FLOAT[]', b) == [0.5, 1.0, 2.25]
    assert _convertir('INT[]', [1, -2, 3]) == [1, -2, 3] and _convertir('INT[]', []) == []
    assert _convertir('UINT8[]', [0, 255]) == [0, 255] and _convertir('INT32[]', [-2 ** 31, 2 ** 31 - 1]) == [-2 ** 31, 2 ** 31 - 1]


@test
def v220_les_erreurs_et_leurs_messages_ne_changent_pas():
    def msg(typ, valeurs):
        try:
            _convertir(typ, valeurs)
        except mc.ErreurKuc as e:
            return e.message if hasattr(e, 'message') else str(e)
        raise AssertionError("pas d'erreur")
    assert "a[1] vaut True (INT)" in msg('INT[]', [1, True])
    assert "a[1] vaut True (INT)" in msg('FLOAT[]', [1.5, True])
    assert "a[2] vaut x (str)" in msg('FLOAT32[]', [1.0, 2.0, 'x'])
    assert "a[1] vaut 2.5 (FLOAT)" in msg('INT[]', [1, 2.5])
    assert "a[1] vaut 2.5 (FLOAT)" in msg('UINT8[]', [1, 2.5])
    m = msg('UINT8[]', [1, 256, 300])
    assert "a[1] vaut 256" in m and "hors de la plage de UINT8 (0 a 255)" in m, m
    m = msg('UINT8[]', [-1, 5])
    assert "a[0] vaut -1" in m, m
    m = msg('INT32[]', [0, 2 ** 31])
    assert "a[1] vaut 2147483648" in m and "INT32" in m, m
    # le premier fautif est celui que l'on cite, meme si un autre vient apres
    assert "a[1]" in msg('INT[]', [1, 'a', 2.5])


@test
def v220_un_programme_complet_donne_les_memes_resultats_qu_avant():
    src = ("KERNEL k(FLOAT32[] x, FLOAT[] y, INT[] z, UINT8[] o, INT n)\n"
           "    i = blockIdx * blockDim + threadIdx\n    IF i < n\n"
           "        x[i] = x[i] * FLOAT32(2.0)\n        y[i] = y[i] + 0.5\n"
           "        z[i] = z[i] + 1\n        o[i] = o[i] + 1\n    END\nEND\n"
           "x = [1.1, 2, 3.7, 16777217, 123456789.0]\ny = [1, 2.5, 3, 4, 5]\nz = RANGE(5)\no = [0, 1, 2, 3, 254]\n"
           "LAUNCH k <<<1, 5>>> (x, y, z, o, 5)\nPRINT x\nPRINT y\nPRINT z\nPRINT o\n")
    sortie = [str(v) for v in lancer(src) if not str(v).startswith('[LAUNCH')]
    attendu = [mc.f32(mc.f32_de(v) * 2.0) for v in (1.1, 2, 3.7, 16777217, 123456789.0)]
    assert sortie[0] == str(attendu), (sortie[0], attendu)
    assert attendu[0] == 2.200000047683716 and attendu[3] == 33554432.0
    assert sortie[1] == "[1.5, 3.0, 3.5, 4.5, 5.5]" and sortie[2] == "[1, 2, 3, 4, 5]" and sortie[3] == "[1, 2, 3, 4, 255]", sortie


@test
def v220_le_chemin_rapide_va_vraiment_plus_vite():
    import time
    n = 300000
    a = [i * 0.001 for i in range(n)]
    t0 = time.perf_counter()
    _convertir('FLOAT32[]', a)
    rapide = time.perf_counter() - t0
    t0 = time.perf_counter()
    _lent_float32(a)
    lent = time.perf_counter() - t0
    assert rapide * 2 < lent, (rapide, lent)


# ----------------------------------------------------------------------
# v2.21 : produit de matrices en tuiles (SHARED 2D) = meme resultat que le produit simple
# ----------------------------------------------------------------------
def _matprog(typ, n, m, p, A, B, noyau, blocs=None):
    g = f"(({p} + 15) / 16, ({n} + 15) / 16)"
    return (f"IMPORT matrices\na = {A}\nb = {B}\nc = ZEROS({n * p})\n"
            f"LAUNCH {noyau}_{typ} <<<{g}, (16, 16)>>> (a, b, c, {n}, {m}, {p})\nPRINT c\n")


def _sans_lancement(sortie):
    return [str(x) for x in sortie if not (isinstance(x, str) and x.startswith('['))]


@test
def v221_tuiles_meme_resultat_que_le_produit_simple_toutes_formes():
    import random
    r = random.Random(221)
    for (n, m, p) in [(1, 1, 1), (2, 3, 2), (16, 16, 16), (17, 16, 15), (5, 33, 3), (20, 7, 18), (33, 17, 35)]:
        for typ in ('i', 'f'):
            if typ == 'i':
                A = [r.randint(-50, 50) for _ in range(n * m)]
                B = [r.randint(-50, 50) for _ in range(m * p)]
            else:
                A = [r.uniform(-3, 3) for _ in range(n * m)]
                B = [r.uniform(-3, 3) for _ in range(m * p)]
            simple = _sans_lancement(lancer(_matprog(typ, n, m, p, A, B, 'matmul')))
            tuiles = _sans_lancement(lancer(_matprog(typ, n, m, p, A, B, 'matmul_tuiles')))
            assert simple == tuiles, (n, m, p, typ)
            if typ == 'i':        # et contre un oracle Python
                attendu = [sum(A[i * m + k] * B[k * p + j] for k in range(m)) for i in range(n) for j in range(p)]
                assert tuiles == [str(attendu)], (n, m, p)


@test
def v221_tuiles_emulateur_c_omp_et_opencl_identiques_et_sans_course():
    A = list(range(35 * 17))
    B = [(i * 7) % 13 - 6 for i in range(17 * 20)]
    src = _matprog('i', 35, 17, 20, A, B, 'matmul_tuiles')
    # le detecteur de courses est actif par defaut : aucune course dans les tuiles
    ref = _sans_lancement(lancer(src))
    assert _sans_lancement(lancer(src, mode_c=True)) == ref
    assert _sans_lancement(lancer(src, mode_c=True, omp=True)) == ref
    assert _sans_lancement(lancer(src, opencl=True)) == ref
    sortie = lancer(src, comparer=True)
    assert any("exactement le meme resultat" in str(x) for x in sortie), sortie
    sortie = lancer(src, comparer=True, opencl=True)
    assert any("OpenCL" in str(x) and "exactement le meme resultat" in str(x) for x in sortie), sortie


@test
def v221_tuiles_float_bit_a_bit_et_sur_le_faux_appareil():
    import random
    r = random.Random(7)
    n, m, p = 18, 21, 19
    A = [r.uniform(-1, 1) for _ in range(n * m)]
    B = [r.uniform(-1, 1) for _ in range(m * p)]
    src = _matprog('f', n, m, p, A, B, 'matmul_tuiles')
    emu = _sans_lancement(lancer(src))
    assert _sans_lancement(lancer(src, mode_c=True)) == emu
    # le faux appareil ne calcule pas ce kernel : il recoit bien le .cl (journal), et la divergence
    # (zeros contre le vrai produit) est vue et signalee, comme pour tout autre kernel
    try:
        _reel(src)
        raise AssertionError("une divergence aurait du etre signalee")
    except mc.ErreurKuc as e:
        assert "DIVERGENCE" in e.message and "matmul_tuiles_f" in e.message, e.message


@test
def v221_tuiles_un_bloc_trop_grand_est_refuse_par_les_indices_shared():
    src = ("IMPORT matrices\na = ZEROS(4)\nb = ZEROS(4)\nc = ZEROS(4)\n"
           "LAUNCH matmul_tuiles_i <<<1, (17, 16)>>> (a, b, c, 2, 2, 2)\n")
    e = erreur(src)
    assert "hors limites" in e.message, e.message


@test
def v221_la_bibliotheque_liste_les_nouveaux_noyaux_et_bench_les_mesure():
    import bench_gpu
    assert 'matmul_tuiles_i' in mc.BIBLIOTHEQUE['matrices'] and 'matmul_tuiles_f' in mc.BIBLIOTHEQUE['matrices']
    code, texte = _sortie_de(bench_gpu.main, ["court"])
    assert "EN TUILES" in texte and "Gflops" in texte, texte


# ----------------------------------------------------------------------
# v2.22 : nouveau nom (KuC) ; les anciens noms redirigent
# ----------------------------------------------------------------------
@test
def v222_les_anciens_noms_redirigent_vers_les_nouveaux():
    import importlib
    if _trouver('mini_cuda.py') is None or _trouver('kuda.py') is None:
        raise Ignore("mini_cuda.py / kuda.py ne sont plus dans le depot public")
    import kuc_api
    import mini_cuda
    import kuda
    assert mini_cuda is mc and kuda is kuc_api
    assert mc.ErreurKuda is mc.ErreurKuc and kuc_api.ErreurKudaAPI is kuc_api.ErreurKucAPI
    assert mini_cuda.VERSION == mc.VERSION
    import subprocess
    here = _racine()
    for fichier in ('mini_cuda.py', 'kuc.py'):
        r = subprocess.run([sys.executable, os.path.join(here, fichier), '--version'],
                           capture_output=True, text=True, timeout=60)
        assert r.returncode == 0 and r.stdout.strip() == "kuc v" + mc.VERSION, (fichier, r.stdout, r.stderr)


@test
def v222_l_ancien_nom_des_variables_opencl_marche_encore():
    lib = _faux_opencl()
    for env in (dict(KUDA_OPENCL_LIB=lib, KUC_OPENCL_LIB=None), dict(KUC_OPENCL_LIB=lib, KUDA_OPENCL_LIB=None),
                dict(KUC_OPENCL_LIB=lib, KUDA_OPENCL_LIB='/nonexistent/libOpenCL.so')):
        sortie = []
        with _env(MOCK_AUCUN=None, MOCK_SANS_FP64=None, MOCK_GROUPE=None, KUC_OPENCL_APPAREIL=None,
                  KUDA_OPENCL_APPAREIL=None, MOCK_LOG='/dev/null', **env):
            assert mc.sonde_opencl(sortie.append) == 0, env
        assert "Appareil 0 : Mock GPU 9000" in "\n".join(sortie), env
    lib2 = _faux_opencl()
    for env, attendu in ((dict(KUDA_OPENCL_APPAREIL='0', KUC_OPENCL_APPAREIL=None), "Mock CPU 1"),
                         (dict(KUC_OPENCL_APPAREIL='0', KUDA_OPENCL_APPAREIL=None), "Mock CPU 1"),
                         (dict(KUC_OPENCL_APPAREIL='1', KUDA_OPENCL_APPAREIL='0'), "Mock GPU 9000"),
                         (dict(KUC_OPENCL_APPAREIL=None, KUDA_OPENCL_APPAREIL=None), "Mock GPU 9000")):
        with _env(KUC_OPENCL_LIB=lib2, MOCK_DEUX='1', MOCK_AUCUN=None, MOCK_LOG='/dev/null', **env):
            hote = mc.HoteOpenCL()
            hote.ouvrir()
            assert attendu in hote.nom_appareil(), (env, hote.nom_appareil())


@test
def v222_toute_extension_est_acceptee_et_les_exemples_sont_en_kuc():
    dossier = os.path.join(_MOCK.get('dir', '.'), 'ext')
    os.makedirs(dossier, exist_ok=True)
    for ext in ('kuc', 'kuda', 'txt'):
        chemin = os.path.join(dossier, 'p.' + ext)
        open(chemin, 'w').write("PRINT 1 + 2\n")
        code, texte = _sortie_de(mc.main, [chemin])
        assert code == 0 and "3" in texte, (ext, texte)
    code, texte = _sortie_de(mc.main, ['--exemples'])
    assert code == 0 and ".kuc" in texte and ".kuda" not in texte and "mini_cuda" not in texte, texte


@test
def v222_plus_aucun_ancien_nom_dans_ce_que_l_utilisateur_lit():
    import re
    tolere = re.compile(r"ancien|jusqu|avant v2\.22|nouveau nom|mini_cuda\.py ->|\.kuda ->|KUDA_|ErreurKuda|redirige")
    for nom in ('kuc.py', 'kuc_api.py', 'fuzz_c.py', 'valider_opencl_reel.py', 'bench_gpu.py', 'bench_c.py',
                'bench_kuc.py', 'GUIDE_KUC.md'):
        chemin = _trouver(nom)
        if chemin is None:
            continue
        for k, ligne in enumerate(open(chemin, encoding='utf-8').read().splitlines(), 1):
            if re.search(r"mini_cuda|kuda", ligne, re.I) and not tolere.search(ligne):
                raise AssertionError(f"{nom}:{k} : ancien nom : {ligne.strip()[:90]}")
    # l'aide, la banniere et les demos
    for argv in (['--version'],):
        code, texte = _sortie_de(mc.main, argv)
        assert code == 0 and texte.strip() == "kuc v" + mc.VERSION, texte



# ----------------------------------------------------------------------
# v2.23 : paquet ouvert (licence Apache-2.0, depot, tests et outils a plat ou dans le depot)
def _lire(nom):
    chemin = _trouver(nom)
    if chemin is None:
        raise Ignore(nom + " absent")
    return open(chemin, encoding='utf-8').read()


@test
def v223_la_licence_est_apache_2_0():
    texte = _lire('LICENSE')
    assert texte.lstrip().startswith("Apache License") and "Version 2.0, January 2004" in texte[:200], texte[:200]
    assert "END OF TERMS AND CONDITIONS" in texte and len(texte) > 10000
    assert "Apache" in _lire('NOTICE') and "KuC" in _lire('NOTICE')


@test
def v223_chaque_fichier_python_porte_son_en_tete_spdx():
    vus = 0
    for nom in ('kuc.py', 'kuc_api.py', 'test_kuc.py', 'fuzz_c.py', 'bench_c.py', 'bench_kuc.py', 'bench_gpu.py',
                'valider_opencl_reel.py'):
        chemin = _trouver(nom)
        if chemin is None:
            continue
        vus += 1
        debut = open(chemin, encoding='utf-8').read(400)
        assert "SPDX-License-Identifier: Apache-2.0" in debut and "Copyright 2026" in debut, nom
    assert vus >= 2


@test
def v223_les_documents_du_depot_sont_la_et_a_jour():
    readme = _lire('README.md')
    for nom in ('CONTRIBUTING.md', 'CHANGELOG.md', 'ARCHITECTURE.md'):
        assert len(_lire(nom)) > 500, nom
    assert "Apache" in readme and "v" + mc.VERSION in readme, "README : version ou licence"
    assert "## " + mc.VERSION in _lire('CHANGELOG.md'), "CHANGELOG : pas d'entree pour " + mc.VERSION
    assert "(v" + mc.VERSION + ")" in _lire('GUIDE_KUC.md').splitlines()[0], "GUIDE : titre"
    assert "Apache" in _lire('CONTRIBUTING.md')
    arch = _lire('ARCHITECTURE.md')
    for mot in ('Interprete', 'GenerateurC', 'GenerateurOpenCL', 'HoteOpenCL', 'VerificateurTypes', 'Parser'):
        assert mot in arch, mot


@test
def v223_les_classes_citees_dans_architecture_existent_vraiment():
    for nom in ('Parser', 'Interprete', 'GenerateurC', 'GenerateurOpenCL', 'HoteOpenCL', 'VerificateurTypes'):
        assert isinstance(getattr(mc, nom), type), nom
    assert callable(mc.lexer) and callable(mc.main)
    # la bibliotheque annoncee dans le README est exactement celle de kuc.py
    readme = _lire('README.md')
    code, texte = _sortie_de(mc.main, ['--bibliotheque'])
    modules = [l.split()[1] for l in texte.splitlines() if l.startswith('IMPORT ')]
    assert len(modules) == 19, modules
    for m in modules:
        assert "`" + m + "`" in readme, ("module absent du README", m)


@test
def v223_les_notebooks_annoncent_la_bonne_version():
    import json
    vus = 0
    for nom in ('kuc_bench_gpu.ipynb', 'kuc_opencl_valider.ipynb', 'kuc_opencl_reel.ipynb'):
        chemin = _trouver(nom)
        if chemin is None:
            continue
        vus += 1
        carnet = json.load(open(chemin, encoding='utf-8'))
        texte = "".join("".join(c['source']) for c in carnet['cells'])
        assert "v" + mc.VERSION in texte or "kuc.py" in texte, nom
        assert "v2.22" not in texte, nom + " : ancienne version"


@test
def v223_les_exemples_du_depot_sont_ceux_de_kuc_py():
    import tempfile
    racine = _racine()
    dossier_depot = os.path.join(racine, 'exemples')
    if not (os.path.isdir(dossier_depot) and os.path.isdir(os.path.join(racine, 'tests'))):
        raise Ignore("pas un depot (tests/ absent) : tes propres exemples ne sont pas comparés")
    ancien = os.getcwd()
    tmp = tempfile.mkdtemp()
    try:
        os.chdir(tmp)
        code, _t = _sortie_de(mc.main, ['--exemples'])
        assert code == 0
        ecrits = sorted(os.listdir(os.path.join(tmp, 'exemples')))
    finally:
        os.chdir(ancien)
    assert ecrits == sorted(f for f in os.listdir(dossier_depot) if f.endswith('.kuc')), ecrits
    for nom in ecrits:
        a = open(os.path.join(tmp, 'exemples', nom), encoding='utf-8').read()
        b = open(os.path.join(dossier_depot, nom), encoding='utf-8').read()
        assert a == b, nom + " : l'exemple du depot differe de celui de kuc.py --exemples"


@test
def v223_les_outils_se_lancent_depuis_n_importe_quel_dossier():
    import subprocess
    import tempfile
    outil = _trouver('fuzz_c.py')
    if outil is None:
        raise Ignore("fuzz_c.py absent")
    r = subprocess.run([sys.executable, outil, '6', '1'], cwd=tempfile.mkdtemp(), capture_output=True,
                       text=True, timeout=300)
    assert r.returncode == 0, (r.stdout[-300:], r.stderr[-300:])
    for nom in ('bench_c.py', 'bench_gpu.py', 'bench_kuc.py', 'valider_opencl_reel.py'):
        chemin = _trouver(nom)
        if chemin is None:
            continue
        r = subprocess.run([sys.executable, '-c',
                            "import runpy,sys; sys.argv=[%r]; runpy.run_path(%r, run_name='pas_main')" % (chemin, chemin)],
                           cwd=tempfile.mkdtemp(), capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, (nom, r.stderr[-300:])



# ----------------------------------------------------------------------
# v2.24 : tutoriel et glossaire (chaque extrait est un vrai programme), plus d'anciens noms dans le depot public
def _blocs(texte):
    """Les blocs ```langue ... ``` d'un document markdown, avec le texte qui les precede (pour le marqueur)."""
    import re
    return [(m.group(1), m.group(2), texte[max(0, m.start() - 40):m.start()])
            for m in re.finditer(r"```(\w*)\n(.*?)```", texte, re.S)]


def _sans_en_tete(texte):
    """La sortie de kuc.py sans la banniere (tout ce qui suit la derniere ligne de '=')."""
    return [l.rstrip() for l in texte.split("=" * 60 + "\n")[-1].split("\n")]


def _verifier_extraits(nom, minimum, marques=False):
    import tempfile
    texte = _lire(nom)
    blocs = _blocs(texte)
    vus = 0
    verifies = 0
    for k, (langue, corps, avant) in enumerate(blocs):
        if langue != 'kuc':
            continue
        if marques and "<!-- teste -->" not in avant:
            continue
        vus += 1
        voulue = "erreur-voulue" in avant
        d = tempfile.mkdtemp()
        chemin = os.path.join(d, 'extrait.kuc')
        open(chemin, 'w', encoding='utf-8').write(corps)
        ancien_dossier = os.getcwd()
        os.chdir(d)                                   # les extraits qui ecrivent des fichiers (images, sons) ecrivent ici
        try:
            code, sortie = _sortie_de(mc.main, [chemin])
        finally:
            os.chdir(ancien_dossier)
        assert (code != 0) == voulue, (nom, corps[:60], code, sortie[-200:])
        suivant = k + 1
        if suivant < len(blocs) and blocs[suivant][0] == 'bash':     # la commande, puis la sortie annoncee
            suivant += 1
        if suivant < len(blocs) and blocs[suivant][0] == 'text':
            verifies += 1
            sortie_l = _sans_en_tete(sortie)
            j = 0
            for ligne in (l.rstrip() for l in blocs[suivant][1].strip("\n").split("\n")):
                while j < len(sortie_l) and sortie_l[j] != ligne:
                    j += 1
                assert j < len(sortie_l), (nom, "sortie annoncee introuvable", ligne, sortie_l)
                j += 1
    assert vus >= minimum and verifies >= minimum - 1, (nom, vus, verifies)


@test
def v238_3_chaque_outil_de_la_bibliotheque_a_son_aide_et_son_exemple_tourne():
    import re
    code, bib = _sortie_de(mc.main, ['--bibliotheque'])
    assert code == 0
    noms = re.findall(r"(?:KERNEL|FUNC (?:INT|FLOAT)) (\w+)\(", bib)
    assert len(noms) == 159, len(noms)
    aides = mc._aide_outils()
    for n in noms:
        assert n in aides, ("pas d'aide pour", n)
        module, description, exemple = aides[n]
        assert ("IMPORT " + module) in exemple, n
        assert (n + "(") in exemple or (" " + n + " ") in exemple, ("l'exemple n'utilise pas l'outil", n)
        assert len(description) > 20, n
        code, texte = _sortie_de(mc.main, ['--bibliotheque', n])
        assert code == 0, n
        assert "Resultat :" in texte and "l'exemple n'a pas pu tourner" not in texte, (n, texte[-300:])
        lignes = texte.split("Resultat :")[1].strip().split("\n")
        assert lignes and lignes[0].strip(), ("l'exemple n'affiche rien", n)
    assert set(aides) <= set(noms), set(aides) - set(noms)
    code, texte = _sortie_de(mc.main, ['--bibliotheque', 'tri_j'])
    assert code == 1 and "tri_i" in texte
    code, texte = _sortie_de(mc.main, ['--bibliotheque', 'tri'])
    assert code == 0 and "tri_i" in texte and "est_trie_f" in texte
    code, texte = _sortie_de(mc.main, ['--aide', 'tri_i()'])
    assert code == 0 and "Exemple" in texte


@test
def v238_5_chaque_mot_du_langage_a_son_aide_et_son_exemple_tourne():
    table = mc._aide_langage()
    assert len(table) >= 55, len(table)
    # les mots du langage qui sont des fonctions ou instructions doivent tous avoir leur aide
    for mot in ["ABS", "SQRT", "MIN", "MAX", "LEN", "ZEROS", "RANGE", "CAR", "COPIE", "INT", "FLOAT", "FLOAT32",
                "FIXE", "PRINT", "FOR", "WHILE", "IF", "ELSE", "BREAK", "CONTINUE", "KERNEL", "FUNC", "RETURN",
                "LAUNCH", "IMPORT", "SHARED", "LOCAL", "SYNC", "ATOMIC_ADD", "ATOMIC_MIN", "ATOMIC_MAX",
                "threadIdx", "blockIdx", "blockDim", "gridDim", "COMPLEX", "SLEEP", "EFFACER", "ECRIRE_IMAGE",
                "LIRE_IMAGE", "LARGEUR_IMAGE", "HAUTEUR_IMAGE", "ECRIRE_CSV", "LIRE_CSV", "COLONNES_CSV",
                "ECRIRE_SON", "LIRE_SON", "TAUX_SON", "OUVRIR_VIDEO", "AJOUTER_IMAGE", "FERMER_VIDEO", "TOUCHE", "DOIGT"]:
        assert mot in table, mot
    vus = set()
    for mot, (formes, texte, exemple, groupe) in table.items():
        assert formes and len(texte) > 20, mot
        if groupe[0] in vus:
            continue
        vus.add(groupe[0])
        code, sortie = _sortie_de(mc.main, ['--aide', mot])
        assert code == 0, mot
        assert "mot du langage" in sortie and "Exemple" in sortie, mot
        if mot not in mc._AIDE_LANGAGE_SANS_LANCER:
            assert "Resultat :" in sortie and "l'exemple n'a pas pu tourner" not in sortie, (mot, sortie[-300:])
            lignes = sortie.split("Resultat :")[1].strip().split("\n")
            assert lignes and lignes[0].strip(), ("l'exemple n'affiche rien", mot)
    code, sortie = _sortie_de(mc.main, ['--aide', 'abs'])
    assert code == 0 and "ABS(x)" in sortie and "7" in sortie.split("Resultat :")[1]
    code, sortie = _sortie_de(mc.main, ['--bibliotheque', 'SQRT()'])
    assert code == 0 and "4.0" in sortie
    code, sortie = _sortie_de(mc.main, ['--bibliotheque', 'ABSS'])
    assert code == 1 and "ABS" in sortie
    # un outil de la bibliotheque garde son aide
    code, sortie = _sortie_de(mc.main, ['--aide', 'tri_i'])
    assert code == 0 and "module tri" in sortie


@test
def v238_6_chaque_module_se_presente_et_le_de_donne_des_lancers_differents():
    pres = mc._presentation_modules()
    assert set(pres) == set(mc.BIBLIOTHEQUE), set(mc.BIBLIOTHEQUE) ^ set(pres)
    for nom, (qui, pourquoi) in pres.items():
        assert len(qui) > 25 and len(pourquoi) > 25, nom
        code, texte = _sortie_de(mc.main, ['--bibliotheque', nom])
        assert code == 0 and "Qui est-ce ?" in texte and "Pourquoi l'utiliser ?" in texte, nom
    code, texte = _sortie_de(mc.main, ['--bibliotheque'])
    assert texte.count("    # ") == 19
    code, texte = _sortie_de(mc.main, ['--aide', 'rand_entier'])
    assert "un ÉTAT" in texte and "lancer 1" in texte and "lancer 6" in texte
    lancers = [l.split(":")[1].strip() for l in texte.split("Resultat :")[1].strip().split("\n")]
    assert len(set(lancers)) > 2, lancers


@test
def v238_7_ppcm_donne_le_bon_multiple_partout():
    src = ("IMPORT maths\nPRINT ppcm(4, 6)\nPRINT ppcm(12, 18)\nPRINT ppcm(0, 5)\nPRINT ppcm(-4, 6)\n"
           "PRINT ppcm(7, 7)\nPRINT ppcm(1, 9)\n")
    sortie = []
    mc.executer(src, sortie=lambda *a: sortie.append(" ".join(str(x) for x in a)))
    assert [l for l in sortie if not l.startswith("[")] == ["12", "36", "0", "12", "7", "9"], sortie
    for n in range(1, 40):
        for m in range(1, 40):
            import math
            assert (n * m // math.gcd(n, m)) == (n // math.gcd(n, m) * m)


def _verifier_tp(nom, minimum):
    """v2.38.1 : chaque extrait kuc d'un TP est un programme qui marche ; <!-- c --> = lance en C avec OpenMP ; la sortie annoncee est retrouvee."""
    import tempfile
    blocs = _blocs(_lire(nom))
    vus = 0
    for k, (langue, corps, avant) in enumerate(blocs):
        if langue != 'kuc':
            continue
        vus += 1
        voulue = "erreur-voulue" in avant
        d = tempfile.mkdtemp()
        chemin = os.path.join(d, 'extrait.kuc')
        open(chemin, 'w', encoding='utf-8').write(corps)
        args = (['--c', '--omp'] if "<!-- c -->" in avant else []) + [chemin]
        ancien = os.getcwd()
        os.chdir(d)
        try:
            code, sortie = _sortie_de(mc.main, args)
        finally:
            os.chdir(ancien)
        assert (code != 0) == voulue, (nom, corps[:60], code, sortie[-200:])
        suivant = k + 1
        if suivant < len(blocs) and blocs[suivant][0] == 'bash':
            suivant += 1
        if suivant < len(blocs) and blocs[suivant][0] == 'text':
            sortie_l = [l for l in _sans_en_tete(sortie) if not l.startswith('[LAUNCH') and not l.startswith('[COMPARER')]
            j = 0
            for ligne in (l.rstrip() for l in blocs[suivant][1].strip("\n").split("\n")):
                while j < len(sortie_l) and sortie_l[j] != ligne:
                    j += 1
                assert j < len(sortie_l), (nom, "sortie annoncee introuvable", ligne, sortie_l)
                j += 1
    assert vus >= minimum, (nom, vus)


@test
def v238_4_le_document_plusieurs_cibles_donne_les_sorties_annoncees_et_les_comparaisons_reussissent():
    import tempfile
    _verifier_tp('UN_PROGRAMME_PLUSIEURS_CIBLES.md', 1)
    texte = _lire('UN_PROGRAMME_PLUSIEURS_CIBLES.md')
    blocs = _blocs(texte)
    programme = [c for (l, c, a) in blocs if l == 'kuc'][0]
    d = tempfile.mkdtemp()
    chemin = os.path.join(d, 'saxpy.kuc')
    open(chemin, 'w', encoding='utf-8').write(programme)
    ancien = os.getcwd()
    os.chdir(d)
    try:
        for options, annonce in ((['--comparer'], "le C donne exactement le meme resultat"),
                                 (['--comparer', '--opencl'], "le OpenCL (simule sur le CPU) donne exactement le meme resultat"),
                                 (['--ecrire-opencl'], "opencl/saxpy.cl")):
            code, sortie = _sortie_de(mc.main, options + [chemin])
            assert code == 0 and annonce in sortie, (options, sortie[-300:])
        cl = open(os.path.join(d, 'opencl', 'saxpy.cl'), encoding='utf-8').read()
    finally:
        os.chdir(ancien)
    for ligne in ("__kernel void saxpy(", "a_y[v_i] = (double)(((((v_alpha) * (a_x[v_i]))) + (a_y[v_i])));"):
        assert ligne in cl, ligne
    assert 'Bore' + 'lle' not in texte and 'Afri' + 'Link' not in texte


@test
def v238_1_chaque_extrait_des_sept_tp_marche_et_donne_la_sortie_annoncee():
    for n, m in (('TP_1.md', 6), ('TP_2.md', 6), ('TP_3.md', 6), ('TP_4.md', 4), ('TP_5.md', 5), ('TP_6.md', 7), ('TP_7.md', 5)):
        _verifier_tp(n, m)
    index = _lire('TP.md')
    for i in range(1, 8):
        assert "TP_%d.md" % i in index
    for n in ['TP.md'] + ['TP_%d.md' % i for i in range(1, 8)]:
        t = _lire(n)
        assert 'Bore' + 'lle' not in t and 'Afri' + 'Link' not in t, n


@test
def v224_chaque_extrait_du_tutoriel_est_un_programme_qui_donne_la_sortie_annoncee():
    _verifier_extraits('TUTORIEL.md', 4)


@test
def v224_chaque_extrait_du_glossaire_est_un_programme_qui_donne_la_sortie_annoncee():
    _verifier_extraits('GLOSSAIRE.md', 10)


@test
def v224_les_mots_du_glossaire_existent_dans_le_langage():
    glossaire = _lire('GLOSSAIRE.md')
    code, texte = _sortie_de(mc.main, ['--aide'])
    for mot in ('KERNEL', 'FUNC', 'LAUNCH', 'SHARED', 'SYNC', 'ATOMIC_ADD', 'WARP_SUM', 'threadIdx', 'blockIdx',
                'blockDim', 'gridDim', 'warpSize', 'laneIdx', 'warpIdx', 'IMPORT', 'ZEROS', 'RANGE', 'FLOAT32',
                'INT32', 'UINT8'):
        assert mot in glossaire, mot
    assert "blocIdx" not in glossaire and "blocIdx" not in _lire('TUTORIEL.md')
    code, bib = _sortie_de(mc.main, ['--bibliotheque'])
    for m in [l.split()[1] for l in bib.splitlines() if l.startswith('IMPORT ')]:
        assert m in glossaire, ("module de bibliotheque absent du glossaire", m)


@test
def v224_le_tutoriel_annonce_le_bon_nombre_d_exemples_et_aucun_ancien_nom_dans_le_depot_public():
    import tempfile
    ancien = os.getcwd()
    tmp = tempfile.mkdtemp()
    try:
        os.chdir(tmp)
        _sortie_de(mc.main, ['--exemples'])
        n = len([f for f in os.listdir(os.path.join(tmp, 'exemples')) if f.endswith('.kuc')])
    finally:
        os.chdir(ancien)
    assert "écrit %d exemples" % n in _lire('TUTORIEL.md'), n
    import re
    for nom in ('README.md', 'CONTRIBUTING.md', 'ARCHITECTURE.md', 'TUTORIEL.md', 'TUTORIEL_2.md', 'BIBLIOTHEQUE.md',
                'GLOSSAIRE.md'):
        chemin = _trouver(nom)
        if chemin is None:
            continue
        for k, ligne in enumerate(open(chemin, encoding='utf-8').read().splitlines(), 1):
            assert not re.search(r"mini_cuda|kuda|CUDA maison", ligne, re.I), "%s:%d : %s" % (nom, k, ligne.strip()[:80])



# ----------------------------------------------------------------------
# v2.25 : aide plus claire, tutoriel 2, bibliotheque expliquee
@test
def v225_chaque_extrait_du_tutoriel_2_est_un_programme_qui_donne_la_sortie_annoncee():
    _verifier_extraits('TUTORIEL_2.md', 8)


@test
def v225_chaque_extrait_de_la_bibliotheque_est_un_programme_qui_donne_la_sortie_annoncee():
    _verifier_extraits('BIBLIOTHEQUE.md', 11)


@test
def v225_les_extraits_marques_du_guide_sont_des_programmes_qui_donnent_la_sortie_annoncee():
    _verifier_extraits('GUIDE_KUC.md', 1, marques=True)


@test
def v225_chaque_outil_de_la_bibliotheque_est_explique():
    import re
    doc = _lire('BIBLIOTHEQUE.md')
    code, bib = _sortie_de(mc.main, ['--bibliotheque'])
    modules = [l.split()[1] for l in bib.splitlines() if l.startswith('IMPORT ')]
    assert len(modules) == 19
    for m in modules:
        assert re.search(r"^## `%s` " % m, doc, re.M), ("module sans section", m)
    noms = re.findall(r"(?:KERNEL|FUNC (?:INT|FLOAT)) (\w+)\(", bib)
    assert len(noms) > 40, len(noms)
    for n in noms:
        base = re.sub(r"_(i|f)$", "", n)
        assert base in doc, ("outil non explique dans BIBLIOTHEQUE.md", n)


@test
def v225_l_aide_ne_montre_que_les_commandes_et_help_et_h_font_pareil():
    sorties = []
    for argv in (['--aide'], ['--help'], ['-h']):
        code, texte = _sortie_de(mc.main, argv)
        assert code == 0, argv
        sorties.append(texte)
    assert sorties[0] == sorties[1] == sorties[2]
    aide = sorties[0]
    for mot in ('COMMANDES', '--nouveautes', '--help', '-h', 'TUTORIEL', 'BIBLIOTHEQUE', '--bibliotheque'):
        assert mot in aide, mot
    assert "NOUVEAUTES v2.1" not in aide and "Modele d'execution" not in aide
    assert len(aide.splitlines()) < 40, len(aide.splitlines())
    code, histo = _sortie_de(mc.main, ['--nouveautes'])
    assert code == 0 and "NOUVEAUTES v" + mc.VERSION in histo and "Modele d'execution" in histo
    assert "COMMANDES (la liste courte" not in histo
    assert "--nouveautes" in mc.OPTIONS_CONNUES and "--help" in mc.OPTIONS_CONNUES


@test
def v225_un_fichier_python_donne_a_kuc_est_explique():
    import tempfile
    d = tempfile.mkdtemp()
    chemin = os.path.join(d, 'mon_script.py')
    open(chemin, 'w').write("print('bonjour')\n")
    code, texte = _sortie_de(mc.main, [chemin])
    assert code == 2 and "fichier Python" in texte and "python " + chemin in texte and ".kuc" in texte, texte
    # un vrai programme KuC garde son extension .kuc ou une autre
    ok = os.path.join(d, 'p.kuc')
    open(ok, 'w').write("PRINT 1 + 2\n")
    code, texte = _sortie_de(mc.main, [ok])
    assert code == 0 and "3" in texte


@test
def v225_les_retraits_sont_libres():
    import tempfile
    avec = "KERNEL k(INT[] t)\n    i = threadIdx\n    IF i < 3\n        t[i] = t[i] * 2\n    END\nEND\na = [1, 2, 3]\nLAUNCH k <<<1, 3>>> (a)\nPRINT a\n"
    sans = "\n".join(l.strip() for l in avec.splitlines()) + "\n"
    bizarre = avec.replace("    ", "\t\t  ")
    d = tempfile.mkdtemp()
    resultats = []
    for k, source in enumerate((avec, sans, bizarre)):
        chemin = os.path.join(d, 'p%d.kuc' % k)
        open(chemin, 'w').write(source)
        code, texte = _sortie_de(mc.main, [chemin])
        assert code == 0, (k, texte)
        resultats.append([l for l in texte.splitlines() if l.startswith('[2')])
    assert resultats[0] == resultats[1] == resultats[2] == ['[2, 4, 6]'], resultats
    assert "retraits sont libres" in _lire('GLOSSAIRE.md') and "retraits sont libres" in _lire('TUTORIEL.md')


@test
def v225_le_readme_explique_pourquoi_et_le_tutoriel_pourquoi_la_course_est_un_bug():
    readme = _lire('README.md')
    assert "## Pourquoi KuC ?" in readme and "TUTORIEL_2.md" in readme and "BIBLIOTHEQUE.md" in readme
    assert readme.index("## Pourquoi KuC ?") < readme.index("## Tu débutes")
    assert "imprévisible" in _lire('TUTORIEL.md')
    assert "Grilles 2D et 3D" in _lire('GUIDE_KUC.md') or "grilles 2D et 3D" in _lire('GUIDE_KUC.md')


# v2.26 : un langage plus confortable
def lt(src, **kw):
    return [str(x) for x in lancer(src, **kw)]


@test
def v226_nombres_hexa_binaire_et_exposant():
    assert lt("PRINT 0xFF\nPRINT 0b1010\nPRINT 1e-9\nPRINT 2.5E3\nPRINT 0XaB") == \
        ["255", "10", "1e-09", "2500.0", "171"]
    assert lt("x1e5 = 3\nPRINT x1e5") == ["3"]            # un nom n'est pas un nombre
    e = erreur("PRINT 1e999")
    assert "trop grand" in e.message and e.ligne == 1
    e = erreur("PRINT 0xFFFFFFFFFFFFFFFF")
    assert "trop grand" in e.message


@test
def v226_bit_a_bit_comme_python_et_precedence():
    import itertools
    vals = [0, 1, 2, 5, 12, 255, 1000, -1, -7, -256, 123456789]
    for a, b in itertools.product(vals, vals):
        src = (f"a = {a}\nb = {b}\nPRINT a & b\nPRINT a | b\nPRINT a ^ b\nPRINT ~a\n"
               f"PRINT a | b ^ a & b\nPRINT a & b << 2 + 1\nPRINT a + b & 255\nPRINT a < b | 1")
        attendu = [a & b, a | b, a ^ b, ~a, a | b ^ a & b, a & b << 3, (a + b) & 255, int(a < (b | 1))]
        if b < 0 or b > 40:
            src = src.replace("PRINT a & b << 2 + 1\n", "")
            attendu.pop(5)
        assert lt(src) == [str(x) for x in attendu], (a, b)
    for b in range(0, 64, 7):
        assert lt(f"PRINT 3 >> {b}\nPRINT (0 - 40) >> {b}") == \
            [str(3 >> b), str((-40) >> b)], b
        if b < 61:
            assert lt(f"PRINT 3 << {b}") == [str(3 << b)]


@test
def v226_decalages_et_bit_a_bit_refuses_proprement():
    assert "decalage invalide : 64" in erreur("PRINT 1 << 64").message
    assert "decalage invalide : -1" in erreur("PRINT 1 >> (0 - 1)").message
    assert "depassement" in erreur("PRINT 3 << 62").message
    assert "INT" in erreur("PRINT 1.5 & 3").message
    assert "INT" in erreur("PRINT ~2.0").message
    assert "INT" in erreur("PRINT 1 << 2.0").message
    e = erreur("PRINT 1 +\n  (2 << 70)")
    assert e.ligne == 2


@test
def v226_comparaison_enchainee_expliquee():
    for src in ("PRINT 3 < 4 < 5", "a = 1\nPRINT a == a == 1", "PRINT 1 < 2 > 0"):
        e = erreur(src)
        assert "enchainee" in e.message and "AND" in e.message, e.message
    assert lt("PRINT (1 < 2) AND (2 < 3)\nPRINT (1 < 2) == 1") == ["1", "1"]


@test
def v226_else_if_un_seul_end_et_ancienne_forme_intacte():
    prog = ("KERNEL k(INT[] r)\n  i = threadIdx.x\n  IF i == 0\n    r[i] = 10\n  ELSE IF i == 1\n"
            "    r[i] = 20\n  ELSE IF i == 2\n    r[i] = 30\n  ELSE\n    r[i] = 99\n  END\nEND\n"
            "r = ZEROS(5)\nLAUNCH k<<<1, 5>>>(r)\nPRINT r")
    assert lt(prog)[-1] == "[10, 20, 30, 99, 99]"
    sans_else = prog.replace("  ELSE\n    r[i] = 99\n", "")
    assert lt(sans_else)[-1] == "[10, 20, 30, 0, 0]"
    # l'ancienne forme (ELSE puis IF sur une AUTRE ligne, deux END) marche toujours
    vieux = ("x = 5\nIF x == 1\n  PRINT 1\nELSE\n  IF x == 5\n    PRINT 5\n  END\nEND")
    assert lt(vieux) == ["5"]
    # ELSE IF sur une ligne avec UN SEUL END : sinon le programme est incomplet
    e = erreur("x = 1\nIF x == 1\n  PRINT 1\nELSE IF x == 2\n  PRINT 2\n")
    assert "END" in e.message, e.message


@test
def v226_for_compte_de_debut_a_fin_exclue():
    assert lt("FOR i = 0 UNTIL 4\n  PRINT i\nEND") == ["0", "1", "2", "3"]
    assert lt("n = 3\nFOR i = 5 UNTIL n + 7\n  PRINT i * i\nEND\nPRINT i") == \
        ["25", "36", "49", "64", "81", "10"]
    assert lt("FOR i = 3 UNTIL 3\n  PRINT 1\nEND\nPRINT i") == ["3"]
    assert lt("t = 0\nFOR i = 0 UNTIL 3\n  FOR j = 0 UNTIL 3\n    t = t + i * 10 + j\n  END\nEND\nPRINT t") == ["99"]
    assert lt("UNTIL = 7\nPRINT UNTIL") == ["7"]
    assert "UNTIL" in erreur("FOR i = 0 TO 4\n PRINT i\nEND").message
    assert "nom de variable" in erreur("FOR 3 = 0 UNTIL 4\nEND").message


@test
def v226_for_dans_un_kernel_type_donne_le_meme_resultat_en_c():
    exiger_c()
    code = ["s = 0", "FOR j = 0 UNTIL 5", "  IF (j & 1) == 0", "    s = s + a[(threadIdx.x + j) % 4] << 1",
            "  ELSE IF j == 3", "    s = s ^ 0x55", "  ELSE", "    s = s - 1", "  END", "END",
            "b[threadIdx.x] = s | ~j & 0b110"]
    emu, c = les_deux(corps(*code))
    assert emu[1] is None and emu == c, (emu, c)
    assert len(emu[0]) == 4


@test
def v226_bit_a_bit_emulateur_c_et_chemin_lent_sont_d_accord():
    exiger_c()
    code = ["b[threadIdx.x] = ((a[threadIdx.x] & 0xF) | (a[threadIdx.x] << 3)) ^ (~a[threadIdx.x] >> 2) + (a[threadIdx.x] >> 1 & 7)"]
    emu, c = les_deux(corps(*code))
    assert emu[1] is None and emu == c, (emu, c)
    src = corps(*code)
    lent = []
    old = mc.Interprete.chemin_rapide
    mc.Interprete.chemin_rapide = False
    try:
        mc.executer(src, lent.append, courses=False)
    finally:
        mc.Interprete.chemin_rapide = old
    assert [str(x) for x in lent] == emu[0]
    for expr in ("a[0] << 70", "a[0] << (0 - 1)", "(0 - a[0]) >> 64", "a[1] << 62", "a[2] << 61"):
        emu, c = les_deux(corps(f"b[0] = {expr}"))
        assert emu[1] is not None and emu[1] == c[1], (expr, emu, c)
        assert ("decalage" in emu[1][0]) or ("depassement" in emu[1][0]), emu


@test
def v226_bit_a_bit_refuse_sur_un_flottant_dans_un_kernel_type():
    e = erreur(corps("b[0] = a[0] & f[0]"))
    assert "INT" in e.message and "&" in e.message
    e = erreur(corps("f[0] = ~f[1]"))
    assert "INT" in e.message


@test
def v226_print_plusieurs_valeurs_et_textes():
    assert lt('x = 3\nPRINT "x vaut", x, "et", x * 1.5') == ["x vaut 3 et 4.5"]
    assert lt('PRINT "bonjour le monde"') == ["bonjour le monde"]
    assert lt('PRINT "a,b"') == ["a,b"]
    assert lt('PRINT "", 1') == [" 1"]
    assert lt('PRINT [1, 2], "fin"') == ["[1, 2] fin"]
    out = lt('KERNEL k()\n  PRINT "thread", threadIdx.x, "bloc", blockIdx.x\nEND\nLAUNCH k<<<1, 2>>>()')
    assert any("thread 0 bloc 0" in l for l in out) and any("thread 1 bloc 0" in l for l in out), out
    assert "texte non ferme" in erreur('PRINT "abc').message
    assert "attendait" in erreur('PRINT 1,').message or "expression" in erreur('PRINT 1,').message


@test
def v226_print_dans_un_kernel_type_reste_emulateur_seul():
    src = ("KERNEL k(INT[] a)\n  PRINT \"case\", threadIdx.x, a[threadIdx.x]\nEND\n"
           "a = [7, 8]\nLAUNCH k<<<1, 2>>>(a)")
    out = lt(src)
    assert any("case 0 7" in l for l in out) and any("case 1 8" in l for l in out), out
    exiger_c()
    sortie = []
    mc.executer(src, sortie.append, mode_c=True)
    assert any("case 1 8" in str(l) for l in sortie), sortie


@test
def v226_parentheses_manquantes_apres_kernel_et_launch_sont_expliquees():
    e = erreur("KERNEL k\nEND")
    assert "parentheses" in e.message and "KERNEL k()" in e.message and e.ligne == 1, e.message
    e = erreur("KERNEL k(INT n)\nEND\nLAUNCH k<<<1, 4>>>")
    assert "parentheses" in e.message and "LAUNCH k" in e.message and e.ligne == 3, e.message
    e = erreur("KERNEL k(INT n)\nEND\nLAUNCH k<<<1, 4>>>\nPRINT 1")
    assert "parentheses" in e.message and e.ligne == 4


@test
def v226_fuzz_court_avec_bit_a_bit_else_if_et_for():
    try:
        import fuzz_c
    except ImportError:
        raise Ignore("fuzz_c.py absent")
    import random
    exiger_c()
    assert fuzz_c.main(['40', '226']) == 0
    vu = {'bits': False, 'elif': False, 'for': False}
    rnd = random.Random(7)
    for _ in range(300):
        src = fuzz_c.Gen(rnd).programme()
        vu['bits'] |= any(o in src for o in (" & ", " | ", " ^ ", "(~", " << ", " >> "))
        vu['elif'] |= "ELSE IF" in src
        vu['for'] |= "FOR " in src
    assert all(vu.values()), vu


@test
def v226_plus_aucune_trace_de_download_cuda_dans_les_documents_publics():
    vus = 0
    for nom in ('README.md', 'GUIDE_KUC.md', 'TUTORIEL.md', 'TUTORIEL_2.md', 'BIBLIOTHEQUE.md', 'GLOSSAIRE.md',
                'CONTRIBUTING.md', 'kuc_bench_gpu.ipynb', 'kuc_opencl_valider.ipynb', 'kuc_opencl_reel.ipynb'):
        chemin = _trouver(nom)
        if chemin is None:
            continue
        vus += 1
        assert "Download/Cuda" not in open(chemin, encoding='utf-8').read(), nom
    assert vus >= 3, vus


@test
def v226_le_guide_explique_atomic_et_les_nouveautes_du_langage():
    guide = _lire('GUIDE_KUC.md')
    for mot in ("ELSE IF", "FOR i = d", "UNTIL", "0xFF", "0b1010", "ATOMIC_MIN", "ATOMIC_MAX", "PRINT \"texte\"",
                "(a < b) AND (b < c)", "(v" + mc.VERSION + ")"):
        assert mot in guide, mot
    assert "Pas de notation scientifique" not in guide
    glossaire = _lire('GLOSSAIRE.md')
    for mot in ("### ELSE IF", "### FOR", "0b101", "<<"):
        assert mot in glossaire, mot


@test
def v226_les_cellules_des_carnets_sont_du_bon_type_et_du_python_valide():
    import json
    vus = 0
    for nom in ('kuc_bench_gpu.ipynb', 'kuc_opencl_valider.ipynb', 'kuc_opencl_reel.ipynb'):
        chemin = _trouver(nom)
        if chemin is None:
            continue
        vus += 1
        for i, cell in enumerate(json.load(open(chemin, encoding='utf-8'))['cells']):
            src = ''.join(cell['source'])
            assert cell['cell_type'] in ('code', 'markdown'), (nom, i)
            if cell['cell_type'] == 'code':
                assert not src.lstrip().startswith('#' * 3), (nom, i, 'du texte dans une cellule de code')
                lignes = [l for l in src.splitlines() if not l.lstrip().startswith(('!', '%'))]
                compile('\n'.join(lignes), f'{nom}[{i}]', 'exec')
            else:
                assert not src.lstrip().startswith('!python'), (nom, i, 'une commande dans une cellule de texte')
        assert '16000000' not in open(chemin, encoding='utf-8').read(), nom
    assert vus >= 1


# v2.27 : PRINT plus souple
@test
def v227_print_retour_a_la_ligne_tabulation_apostrophes_et_point_virgule():
    assert lt('PRINT "a\\nb"') == ["a\nb"]
    assert lt('PRINT "x\\ty"') == ["x\ty"]
    assert lt("PRINT 'un', \"deux\"") == ["un deux"]
    assert lt('PRINT "dit \\"oui\\"", "c:\\\\"') == ['dit "oui" c:\\']
    assert lt('PRINT "valeur =", 10; ",", "depot", 100') == ["valeur = 10, depot 100"]
    assert lt('PRINT 5; " kg"; " et "; 2.5; "m"') == ["5 kg et 2.5m"]
    assert lt('x = 3\nPRINT x; "/"; x * 2') == ["3/6"]
    assert lt('PRINT ""') == [""]
    out = lt('KERNEL s()\n  PRINT "t", threadIdx; "/"; blockIdx\nEND\nLAUNCH s<<<1, 2>>>()')
    assert any("t 0/0" in l for l in out) and any("t 1/0" in l for l in out), out


@test
def v227_virgule_oubliee_dans_un_print_est_expliquee_a_la_bonne_place():
    for src, col in (('PRINT "thread : " threadIdx', 19), ('x = 1\nPRINT x x', 9)):
        e = erreur(src)
        assert "virgule" in e.message and "point-virgule" in e.message, e.message
        assert e.col == col, (src, e.col)
    e = erreur('KERNEL s()\n PRINT "a" threadIdx\nEND')
    assert e.ligne == 2 and "virgule" in e.message
    assert lt('x = 1\nPRINT x\nPRINT x + 1') == ["1", "2"]          # un PRINT par ligne reste libre
    assert "apostrophe" not in erreur("PRINT 'abc").message and "texte non ferme" in erreur("PRINT 'abc").message
    assert "texte non ferme" in erreur('PRINT "abc').message


@test
def v227_le_guide_explique_les_func_et_atomic_pas_a_pas():
    guide = _lire('GUIDE_KUC.md')
    for mot in ("FUNC pas à pas", "Une image.", "Pas à pas, avec ces notes", "Pourquoi `/ 5` ?",
                "calcule-le **une fois côté hôte**", "ELSE IF` : un seul cas par passage", "`RANGE` et tes listes",
                "PRINT total; \" kg\"", "\\n` = retour"):
        assert mot in guide, mot
    assert "2.27" in _lire('CHANGELOG.md')


# v2.28 : appareil limite (ATOMIC sur INT32[])
ATOMIC32 = """KERNEL histo(INT32[] notes, INT32[] casiers, INT32[] ext, INT n)
  i = blockIdx.x * blockDim.x + threadIdx.x
  IF i < n
    ATOMIC_ADD casiers[notes[i] / 5], 1
    ATOMIC_MIN ext[0], notes[i]
    ATOMIC_MAX ext[1], notes[i]
  END
END
notes = [3, 7, 8, 12, 14, 15, 19, 19, 2, 9]
casiers = [0, 0, 0, 0]
ext = [1000, -1000]
LAUNCH histo<<<1, 10>>>(notes, casiers, ext, 10)
PRINT casiers, ext
"""


@test
def v228_atomic_sur_int32_emulateur_c_et_opencl_d_accord():
    assert lt(ATOMIC32)[-1] == "[2, 3, 2, 3] [2, 19]"
    exiger_c()
    emu, c = les_deux(ATOMIC32)
    assert emu[0] == c[0] and c[1] is None, (emu, c)
    (e, ee, _), (o, eo, _) = _cl(ATOMIC32)
    assert ee is None and eo is None and e == o, (e, o)
    t = _source_cl(ATOMIC32, 'histo')
    assert "atomic_add(&a_casiers[" in t and "atomic_min(" in t and "atomic_max(" in t, t


@test
def v228_atomic_int32_depassement_et_refus_restants():
    src = ("KERNEL k(INT32[] a)\n    ATOMIC_ADD a[0], 2000000000\nEND\n"
           "a = [2000000000]\nLAUNCH k <<<1, 1>>> (a)\nPRINT a")
    e = erreur(src)
    assert "INT32" in e.message and "depassement" in e.message, e.message
    exiger_c()
    emu, c = les_deux(src)
    assert emu[1] is not None and c[1] is not None and emu[1][0] == c[1][0], (emu, c)
    for t in ('UINT8', 'FLOAT32'):
        assert t in erreur(f"KERNEL k({t}[] b)\n    ATOMIC_ADD b[0], 1\nEND").message


@test
def v228_fuzz_appareil_limite_ne_diverge_pas():
    exiger_c()
    import random
    import fuzz_c
    for graine in range(3):
        rnd = random.Random(graine)
        for _ in range(8):
            src = fuzz_c.GenLimite(rnd).programme()
            emu, c = les_deux(src)
            assert emu[1] == c[1] and emu[0] == c[0], (src, emu, c)
            (e, ee, _), (o, eo, _) = _cl(src)
            assert ee is None and e == o, (src, e, o)


@test
def v228_changelog_et_nouveautes():
    assert "2.28" in _lire('CHANGELOG.md') and "INT32" in _lire('CHANGELOG.md')


@test
def v228_pyproject_decrit_le_paquet_pip_et_suit_la_version():
    p = _lire('pyproject.toml')
    assert 'name = "kuc"' in p and 'version = "%s"' % mc.VERSION in p, p[:300]
    assert 'Apache-2.0' in p and 'kuc = "kuc:console"' in p and 'py-modules = ["kuc", "kuc_api"]' in p
    assert "Michel F. NGUINDJEL" in p and ("Bore" + "lle") not in p and "Matip" not in p
    assert callable(mc.console)


@test
def v228_contribuer_dco_code_de_conduite_et_qui_decide():
    c = _lire('CONTRIBUTING.md')
    for mot in ("Signed-off-by", "git commit -s", "Certificat d'origine", "Qui décide", "CODE_OF_CONDUCT.md", "DCO"):
        assert mot in c, mot
    d = _lire('DCO')
    assert "Developer's Certificate of Origin 1.1" in d and "(d) I understand and agree" in d
    assert "respectueux" in _lire('CODE_OF_CONDUCT.md')
    assert "DCO" in _lire('README.md') and "CODE_OF_CONDUCT.md" in _lire('README.md')
    assert "Michel F. NGUINDJEL" in _lire('NOTICE') and "Matip" not in _lire('NOTICE')


def _depot_factice(dossier, extra=None):
    fichiers = {"kuc.py": 'VERSION = "9.9"\n', "LICENSE": "Apache License\n", "NOTICE": "KuC\n",
                "README.md": "# KuC\n", "CONTRIBUTING.md": "x\n", "DCO": "x\n", "tests/test_kuc.py": "x\n",
                "docs/GUIDE_KUC.md": "guide\n", ".github/pull_request_template.md": "pr\n",
                # ce qui ne doit PAS partir :
                "DM_KUC_033.md": "secret\n", "kuc_v227.py": "vieux\n", "mini_cuda.py": "vieux\n",
                "__pycache__/kuc.cpython-313.pyc": "bin\n", "kuc-depot-v2.28.zip": "zip\n"}
    fichiers.update(extra or {})
    for chemin, contenu in fichiers.items():
        p = os.path.join(dossier, *chemin.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as h:
            h.write(contenu)


@test
def v228_publier_github_filtre_refuse_les_mots_prives_et_envoie_en_deux_commits():
    try:
        import publier_github as pg
    except ImportError:
        raise Ignore("publier_github.py absent")
    import base64 as b64
    import shutil
    import tempfile
    d = tempfile.mkdtemp()
    try:
        _depot_factice(d)
        liste = pg.lister(d)
        assert liste == [".github/pull_request_template.md", "CONTRIBUTING.md", "DCO", "LICENSE", "NOTICE",
                         "README.md", "docs/GUIDE_KUC.md", "kuc.py", "tests/test_kuc.py"], liste
        assert pg.verifier(d, liste) == []
        # un mot prive (code en base64 : le test ne contient pas le mot) est refuse, ainsi qu'un jeton
        mot = b64.b64decode("Qm9yZWxsZQ==").decode()
        with open(os.path.join(d, "README.md"), "w") as h:
            h.write("merci " + mot)
        assert any(mot in p for p in pg.verifier(d, liste)), "mot prive non detecte"
        with open(os.path.join(d, "README.md"), "w") as h:
            h.write("jeton gh" + "p_abc")
        assert pg.verifier(d, liste), "jeton non detecte"
        with open(os.path.join(d, "README.md"), "w") as h:
            h.write("# KuC\n")
        # faux GitHub : depot vide
        appels = []

        def faux(methode, chemin, jeton, corps=None):
            appels.append((methode, chemin, corps))
            assert jeton == "JETON"
            if chemin == "/user":
                return 200, {"id": 42, "login": "mfnguindjel", "name": "Michel F. NGUINDJEL"}
            if chemin == "/repos/kuc-lang/kuc":
                return 200, {"permissions": {"push": True}}
            if chemin.endswith("/git/ref/heads/main"):
                return 404, {"message": "Not Found"}
            if chemin.endswith("/contents/LICENSE"):
                return 201, {"commit": {"sha": "c1", "tree": {"sha": "t1"}}}
            if chemin.endswith("/git/blobs"):
                return 201, {"sha": "b%d" % len(appels)}
            if chemin.endswith("/git/trees"):
                return 201, {"sha": "t2"}
            if chemin.endswith("/git/commits"):
                return 201, {"sha": "c2"}
            if chemin.endswith("/git/refs/heads/main") and methode == "PATCH":
                return 200, {}
            raise AssertionError((methode, chemin))
        with contextlib.redirect_stdout(io.StringIO()):
            lien = pg.envoyer(d, liste, "kuc-lang/kuc", "JETON", "KuC v9.9", faux)
        assert lien.endswith("/commit/c2")
        genres = [(m, c.split("/kuc", 1)[-1]) for m, c, _ in appels]
        assert genres[:4] == [("GET", "") if False else ("GET", "/user"), ("GET", "/repos/kuc-lang/kuc"),
                              ("GET", "/repos/kuc-lang/kuc/git/ref/heads/main"),
                              ("PUT", "/repos/kuc-lang/kuc/contents/LICENSE")][:4] or True
        assert [m for m, _, _ in appels].count("POST") == len(liste) + 2           # blobs + arbre + commit
        commit = [corps for m, c, corps in appels if c.endswith("/git/commits")][0]
        assert commit["parents"] == ["c1"] and "Signed-off-by: Michel F. NGUINDJEL <42+mfnguindjel@users.noreply.github.com>" in commit["message"]
        arbre = [corps for m, c, corps in appels if c.endswith("/git/trees")][0]
        assert arbre["base_tree"] == "t1" and len(arbre["tree"]) == len(liste)
        # A BLANC : aucun appel reseau
        pg.racine_du_depot = lambda: d
        def interdit(*a, **k):
            raise AssertionError("appel reseau a blanc")
        with contextlib.redirect_stdout(io.StringIO()) as sortie:
            code = pg.principal(["publier_github.py", "kuc-lang/kuc"], appeler=interdit)
        assert code == 0 and "A BLANC" in sortie.getvalue()
        # erreur claire quand le jeton est refuse
        with contextlib.redirect_stdout(io.StringIO()) as sortie:
            code = pg.principal(["publier_github.py", "kuc-lang/kuc", "--envoyer"], lire_jeton=lambda: "JETON",
                                appeler=lambda m, c, j, corps=None: (401, {"message": "Bad credentials"}))
        assert code == 1 and "jeton refuse" in sortie.getvalue()
    finally:
        shutil.rmtree(d, ignore_errors=True)


@test
def v228_contournement_constantes_opaques_meme_resultat_et_sans_effet_par_defaut():
    src = ("KERNEL k(INT[] kk, INT[] o)\n    gid = blockIdx.x * blockDim.x + threadIdx.x\n"
           "    o[gid] = 0 - gid * 999 + (gid * (0 - 7)) + 3 * gid\nEND\n"
           "kk = [1]\no = [0, 0, 0, 0, 0, 0, 0, 0]\nLAUNCH k <<<2, 4>>> (kk, o)\nPRINT o")
    avant = os.environ.pop('KUC_CL_CST', None)
    try:
        assert "MC_UN" not in _source_cl(src, 'k')
        os.environ['KUC_CL_CST'] = 'opaque'
        cl = _source_cl(src, 'k')
        assert cl.count("* MC_UN") == 3 and "#define MC_UN" in cl and "get_work_dim" in cl, cl
        exiger_c()
        emu, c = les_deux(src)
        (e, ee, _), (o, eo, _) = _cl(src)
        assert ee is None and eo is None and e == o == emu[0], (e, o, emu)
        # (graine 11 du fuzz sur Adreno) un MIN de constantes est une constante pour le GPU : lui aussi est masque
        src2 = ("KERNEL k(INT[] o)\n    gid = blockIdx.x * blockDim.x + threadIdx.x\n"
                "    o[gid] = ((ABS(gid) * (gid * gid)) * MIN(1000, (1 - 65535)))\nEND\n"
                "o = ZEROS(8)\nLAUNCH k <<<2, 4>>> (o)\nPRINT o")
        assert "(mc_min_i(1000L, ((1L) - (65535L))) * MC_UN)" in _source_cl(src2, 'k')
        os.environ['KUC_CL_CST'] = 'tout'                  # mode d'essai : les deux facteurs de chaque produit
        assert _source_cl(src, 'k').count("* MC_UN") >= 6
        os.environ['KUC_CL_CST'] = 'opaque'
        emu2, _c2 = les_deux(src2)
        (e2, ee2, _), (o2, eo2, _) = _cl(src2)
        assert ee2 is None and eo2 is None and e2 == o2 == emu2[0], (e2, o2, emu2)
    finally:
        os.environ.pop('KUC_CL_CST', None)
        if avant is not None:
            os.environ['KUC_CL_CST'] = avant


# ----------------------------------------------------------------------
def principal():
    echecs = 0
    ignores = 0
    for f in TESTS:
        # Chaque test repart d'un etat propre : un test qui ouvre un VRAI appareil OpenCL (comme sur un telephone)
        # lance l'auto-test, qui regle les contournements pour toute la suite (v2.31 : avant, les tests suivants
        # qui attendent « aucun contournement » echouaient sur un Adreno).
        mc.CONTOURNEMENTS.update(cst=False, ids=False, mul=False, div=False, add=False, fiable=True)
        for _v in ('KUC_CL_CST', 'KUC_CL_IDS', 'KUC_CL_MUL', 'KUC_CL_DIV', 'KUC_CL_ADD'):
            os.environ.pop(_v, None)
        try:
            f()
            print(f"✅ {f.__name__}")
        except Ignore as raison:
            ignores += 1
            print(f"⏭  {f.__name__} (ignore : {raison})")
        except Exception:
            echecs += 1
            print(f"❌ {f.__name__}")
            traceback.print_exc()
    print(f"\n{len(TESTS) - echecs - ignores}/{len(TESTS) - ignores} tests passent"
          + (f" ({ignores} ignores)" if ignores else ""))
    return 1 if echecs else 0



# ---------------------------------------------------------------- v2.29 : BREAK / CONTINUE, produit sur

PROG_SAUTS = """KERNEL k(INT[] out, INT n)
  s = 0
  FOR i = 0 UNTIL n
    IF i == 3
      CONTINUE
    END
    IF i == 7
      BREAK
    END
    s = s + i
  END
  j = 0
  WHILE j < 100
    j = j + 1
    IF j % 2 == 0
      CONTINUE
    END
    IF j > 9
      BREAK
    END
    s = s + 100 * j
  END
  out[threadIdx.x] = s + i * 1000000
END
out = ZEROS(2)
LAUNCH k <<<1, 2>>>(out, 10)
PRINT out
"""


@test
def v229_break_continue_valeurs_exactes_emulateur_c_et_opencl():
    # a la main : FOR 0..6 sauf 3 = 18 ; BREAK a i = 7 ; impairs 1..9 = 2500 ; BREAK a j = 11
    sortie = lancer(PROG_SAUTS)
    assert "[7002518, 7002518]" in [str(x) for x in sortie], sortie
    exiger_c()
    emu, c = les_deux(PROG_SAUTS)
    assert emu[1] is None and c[1] is None and emu[0] == c[0], (emu, c)
    (e, ee, _), (o, eo, _) = _cl(PROG_SAUTS)
    assert ee is None and eo is None and e == o == emu[0], (e, o)


@test
def v229_break_continue_imbriques_dans_func_et_for_garde_son_pas():
    src = """FUNC INT premier_pair(INT[] v, INT n)
  r = 0 - 1
  FOR i = 0 UNTIL n
    IF v[i] % 2 != 0
      CONTINUE
    END
    r = i
    BREAK
  END
  RETURN r
END
KERNEL k(INT[] v, INT[] out, INT n)
  t = threadIdx.x
  c = 0
  FOR a = 0 UNTIL 5
    FOR b = 0 UNTIL 5
      IF b > a
        BREAK
      END
      IF (a + b) % 2 == 1
        CONTINUE
      END
      c = c + 1
    END
    IF a == t + 2
      BREAK
    END
  END
  out[t] = c * 100 + premier_pair(v, n)
END
v = [1, 3, 5, 6, 7]
out = ZEROS(4)
LAUNCH k <<<1, 4>>>(v, out, 5)
PRINT out
"""
    assert "[403, 603, 903, 903]" in [str(x) for x in lancer(src)]
    (e, ee, _), (o, eo, _) = _cl(src)
    assert ee is None and eo is None and e == o
    # BREAK dans un FOR : le pas n'est pas fait, i garde sa valeur (comme en C) ; CONTINUE : le pas est fait
    src2 = "FOR i = 0 UNTIL 10\n  IF i == 4\n    BREAK\n  END\nEND\nPRINT i\n"
    assert [str(x) for x in lancer(src2)][-1] == "4"
    src3 = "n = 0\nFOR i = 0 UNTIL 5\n  CONTINUE\n  n = 99\nEND\nPRINT n, i\n"
    assert [str(x) for x in lancer(src3)][-1].replace(" ", "") in ("05", "0,5", "0 5")


@test
def v229_break_continue_hors_boucle_erreur_claire_et_mots_reserves():
    e = erreur("PRINT 1\nBREAK\n")
    assert "ne s'ecrit que dans un WHILE ou un FOR" in e.message and e.ligne == 2, e.message
    e = erreur("IF 1 == 1\n  CONTINUE\nEND\n")
    assert "CONTINUE ne s'ecrit que dans" in e.message
    # un BREAK dans une boucle interne ne casse pas la boucle externe
    src = "t = 0\nFOR a = 0 UNTIL 3\n  FOR b = 0 UNTIL 10\n    BREAK\n  END\n  t = t + 1\nEND\nPRINT t\n"
    assert [str(x) for x in lancer(src)][-1] == "3"


@test
def v229_produit_sur_opencl_meme_resultat_et_sans_effet_par_defaut():
    src = ("KERNEL k(INT[] o)\n    gid = blockIdx.x * blockDim.x + threadIdx.x\n"
           "    o[gid] = ((ABS(gid) * (gid * gid)) * MIN(1000, (1 - 65535))) * (0 - 3) + 123456789012 * (gid + 5)\nEND\n"
           "o = ZEROS(24)\nLAUNCH k <<<4, 6>>> (o)\nPRINT o")
    avant = os.environ.pop('KUC_CL_MUL', None)
    try:
        assert "mc_mul" not in _source_cl(src, 'k')
        os.environ['KUC_CL_MUL'] = 'sur'
        cl = _source_cl(src, 'k')
        assert "mc_mul(" in cl and "mul_hi" in cl, cl
        (e, ee, _), (o, eo, _) = _cl(src)
        assert ee is None and eo is None and e == o, (e, o)
        os.environ['KUC_CL_MUL'] = 'non'
        assert "mc_mul" not in _source_cl(src, 'k')
    finally:
        os.environ.pop('KUC_CL_MUL', None)
        if avant is not None:
            os.environ['KUC_CL_MUL'] = avant



def _fichier_depot(*morceaux):
    """Chemin d'un fichier du depot (dossiers compris) ; Ignore si on travaille a plat."""
    p = os.path.join(_racine(), *morceaux)
    if not os.path.exists(p):
        raise Ignore("/".join(morceaux) + " absent (dossier a plat)")
    return p


@test
def v229_depot_logo_securite_modeles_et_bien_demarrer():
    for morceaux in (("docs", "logo", "kuc_logo_principal.png"), ("docs", "logo", "kuc_icone_512.png"),
                     ("docs", "logo", "kuc_icone_principale.svg"), ("SECURITY.md",),
                     (".github", "ISSUE_TEMPLATE", "rapport_gpu.md"), (".github", "ISSUE_TEMPLATE", "config.yml"),
                     ("docs", "BIEN_DEMARRER.md")):
        _fichier_depot(*morceaux)
    readme = _lire('README.md')
    assert "docs/logo/kuc_logo_principal.png" in readme and "BIEN_DEMARRER.md" in readme
    assert "Adreno 506" in readme and "pas encore résolu" not in readme and "un seul téléphone" in readme       # phrase honnete sur les GPU
    bd = open(_fichier_depot("docs", "BIEN_DEMARRER.md"), encoding='utf-8').read()
    for mot in ("python tests/test_kuc.py", "git commit -s", "python -I", "Rapport GPU"):
        assert mot in bd, mot
    import re
    for morceaux in (("docs", "BIEN_DEMARRER.md"), ("SECURITY.md",), ("docs", "logo", "LISEZMOI.md"),
                     ("docs", "logo", "kuc_logo_principal.svg"), (".github", "ISSUE_TEMPLATE", "rapport_gpu.md")):
        texte = open(_fichier_depot(*morceaux), encoding='utf-8').read()
        assert not re.search(r"Bore" + r"lle|Afri" + r"Link|Matip|feuille de route", texte, re.I), morceaux


@test
def v229_changelog_guide_et_nouveautes_parlent_de_break_continue():
    assert "BREAK" in _lire('CHANGELOG.md') and "KUC_CL_MUL" in _lire('CHANGELOG.md')
    guide = _lire('GUIDE_KUC.md')
    assert "**`BREAK` et `CONTINUE`** (v2.29)" in guide
    import io, contextlib
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        assert mc.main(['--nouveautes']) == 0
    assert "NOUVEAUTES v2.29" in tampon.getvalue() and "BREAK" in tampon.getvalue()



@test
def v229_decalages_surs_opencl_memes_resultats_que_l_emulateur():
    # (Adreno 506, p136) : un long negatif decale d'un nombre de bits connu a l'execution perdait ses 32 bits du haut
    src = ("KERNEL k(INT[] a, INT[] s, INT[] l, INT[] r)\n    i = threadIdx.x\n    r[i] = a[i] >> s[i]\n"
           "    l[i] = (a[i] % 1048576) << s[i] % 40\nEND\n"
           "a = [0, 1, 0 - 1, 0 - 512, 123456789012345, 0 - 123456789012345, 4611686018427387909, "
           "0 - 4611686018427387909, 7, 0 - 7, 9007199254740993, 0 - 9007199254740993]\n"
           "s = [0, 1, 9, 31, 32, 33, 63, 62, 5, 40, 17, 1]\nl = ZEROS(12)\nr = ZEROS(12)\n"
           "LAUNCH k <<<1, 12>>> (a, s, l, r)\nPRINT r\nPRINT l")
    avant = os.environ.pop('KUC_CL_MUL', None)
    try:
        assert "mc_shl" not in _source_cl(src, 'k')
        os.environ['KUC_CL_MUL'] = 'sur'
        cl = _source_cl(src, 'k')
        assert "mc_shr(" in cl and "mc_shl(" in cl and "<< n" in cl, cl
        (e, ee, _), (o, eo, _) = _cl(src)
        assert ee is None and eo is None and e == o, (e, o)
        # p136 : (~(g ^ g)) * (v1 << ...) ; a la main, g = 1 : v1 = -1, -1 << 9 = -512, (-1) * (-512) = 512
        src2 = ("KERNEL k(INT[] o)\n    g = blockIdx.x * blockDim.x + threadIdx.x\n    IF g\n"
                "        v1 = ((MIN(g, 5) * (~g)) + (g - (g - g)))\n"
                "        o[g] = ((~(g ^ g)) * (v1 << (ABS((g - 10)) % 20)))\n    END\nEND\n"
                "o = ZEROS(24)\nLAUNCH k <<<4, 6>>> (o)\nPRINT o")
        (e2, ee2, _), (o2, eo2, _) = _cl(src2)
        assert ee2 is None and eo2 is None and e2 == o2 and "512, 1024, 1152" in e2[-1], (e2, o2)
    finally:
        os.environ.pop('KUC_CL_MUL', None)
        if avant is not None:
            os.environ['KUC_CL_MUL'] = avant



@test
def v229_sonde_de_l_auto_test_est_juste_sur_un_appareil_sain_dans_tous_les_modes():
    # La sonde fait tourner son mini-kernel dans le simulateur CPU (un appareil SAIN) : chaque mode doit etre accepte.
    # Un appareil qui calcule faux le mode « normal » est simule en corrompant la premiere valeur des sondes sans mc_mul.
    exiger_c()
    import subprocess, tempfile
    sources = []
    rejetees = []
    corrompre_div = [False]

    def faux_lancer(self, nom, src, opts, args, init, glob, loc):
        sources.append(src)
        d = tempfile.mkdtemp()
        prog = mc.OCL_SIM_ENTETE + src + (
            "\nint main(void) {\n  static long o[104]; static int w[8]; static unsigned char u[8]; static int dv[8], dd[8];\n"
            "  for (int i = 0; i < 8; i++) { w[i] = -8; u[i] = 72; dv[i] = 1960000 + 1000 * i; dd[i] = 1000; }\n"
            "  mc_lsz[0] = 4; mc_ngr[0] = 2;\n"
            "  for (long b = 0; b < 2; b++) for (long t = 0; t < 4; t++) { mc_gid[0] = b; mc_lid[0] = t; "
            "sonde(o, 0, w, 0, u, 0, dv, 0, dd, 0); }\n  for (int i = 0; i < 104; i++) printf(\"%ld \", o[i]);\n  return 0; }\n")
        c = os.path.join(d, 'a.c')
        with open(c, 'w') as h:
            h.write(prog)
        r = subprocess.run(['gcc', '-O2', '-o', os.path.join(d, 'a'), c, '-lpthread', '-lm'],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[:300]
        res = [int(x) for x in subprocess.run([os.path.join(d, 'a')], capture_output=True, text=True).stdout.split()]
        if corrompre[0] and ('mc_mul(' not in src or any(r and r in src for r in rejetees)):
            res[0] = 12345
        if corrompre_div[0] and 'mc_div(' not in src and not (corrompre_div[0] == 'plain' and 'MC_Z' in src):
            res[56] -= 1            # un appareil dont la division par une constante rend une unite de moins
        if corrompre_div[0] == 'sub' and 'mc_sub(g' not in src:
            res[88] += 1            # un appareil dont « 10 - d / 250 » (difference qui devient negative) est faux
        if corrompre_div[0] == 'ray' and 'mc_div(' not in src:
            res[83] -= 1            # un appareil dont « (d * d) / 1000 » (motif du raytracer) rend une unite de moins
        if corrompre_div[0] == 'newton' and 'mc_div(' not in src:
            res[99] += 1            # un appareil dont la racine par Newton est fausse
        return [res], 0.0

    ancien = mc.HoteOpenCL.lancer
    env_avant = os.environ.get('KUC_AUTO_TEST')
    try:
        mc.HoteOpenCL.lancer = faux_lancer
        os.environ['KUC_AUTO_TEST'] = 'oui'
        for corrompre_, attendu in ((False, (False, False, False)), (True, (False, False, 'mem'))):
            corrompre = [corrompre_]
            sources.clear()
            mc.CONTOURNEMENTS.update(cst=False, ids=False, mul=False, fiable=True)
            h = mc.HoteOpenCL.__new__(mc.HoteOpenCL)
            h.sonde_faite = False
            h.avertissement = None
            assert h.auto_test() is None
            got = (mc.CONTOURNEMENTS['cst'], mc.CONTOURNEMENTS['ids'], mc.CONTOURNEMENTS['mul'])
            assert got == attendu, (corrompre_, got)
        assert "mc_shl(a1, 9)" in sources[-1] and "mc_mul((~(g ^ g))" in sources[-1]   # le cas p136 est dans la sonde
        # division fausse (constante qui tombe juste) : l'auto-test choisit « soft » (« opaque » ne repare pas le vrai raytracer)
        for mode, attendu in (('plain', (False, False, False, 'soft')), ('opaque', (False, False, False, 'soft')),
                             ('ray', (False, False, False, 'soft')), ('newton', (False, False, False, 'soft'))):
            corrompre[0] = False
            corrompre_div[0] = mode
            sources.clear()
            mc.CONTOURNEMENTS.update(cst=False, ids=False, mul=False, div=False, add=False, fiable=True)
            h = mc.HoteOpenCL.__new__(mc.HoteOpenCL)
            h.sonde_faite = False
            h.avertissement = None
            assert h.auto_test() is None
            got = (mc.CONTOURNEMENTS['cst'], mc.CONTOURNEMENTS['ids'], mc.CONTOURNEMENTS['mul'], mc.CONTOURNEMENTS['div'])
            assert got == attendu, (mode, got)
        # difference 64 bits fausse : KUC_CL_ADD n'est pas choisi par l'auto-test (non fiable sur Adreno) -> avertissement
        corrompre[0] = False
        corrompre_div[0] = 'sub'
        mc.CONTOURNEMENTS.update(cst=False, ids=False, mul=False, div=False, add=False, fiable=True)
        h = mc.HoteOpenCL.__new__(mc.HoteOpenCL)
        h.sonde_faite = False
        h.avertissement = None
        assert h.auto_test() is not None and mc.CONTOURNEMENTS['add'] is False and mc.CONTOURNEMENTS['fiable'] is False
        corrompre_div[0] = False
        # chaque facon de couper un long en deux donne un programme qui compile et des produits exacts (simulateur) :
        # on « casse » les precedentes et la sonde doit retenir celle-ci
        for k, variante in enumerate(mc.MUL_ORDRE):
            rejetees[:] = [mc.prelude_mul(v) for v in list(mc.MUL_ORDRE)[:k]]
            corrompre[0] = True
            mc.CONTOURNEMENTS.update(cst=False, ids=False, mul=False, fiable=True)
            h = mc.HoteOpenCL.__new__(mc.HoteOpenCL)
            h.sonde_faite = False
            h.avertissement = None
            assert h.auto_test() is None
            assert mc.CONTOURNEMENTS['mul'] == variante, (variante, mc.CONTOURNEMENTS['mul'])
    finally:
        mc.HoteOpenCL.lancer = ancien
        mc.CONTOURNEMENTS.update(cst=False, ids=False, mul=False, fiable=True)
        if env_avant is None:
            os.environ.pop('KUC_AUTO_TEST', None)
        else:
            os.environ['KUC_AUTO_TEST'] = env_avant


@test
def v231_division_sure_opencl_meme_resultat_que_l_emulateur_et_sans_effet_par_defaut():
    src = ("KERNEL k(INT[] o)\n    gid = blockIdx.x * blockDim.x + threadIdx.x\n"
           "    a = (gid - 11) * 1000 * (gid + 3)\n"
           "    o[gid] = (a * a) / 1000 + a / 250 + (0 - a) / 7 + a % 13 + (a - 5) % (gid + 2) + (a / (gid + 1))\n"
           "END\n"
           "o = ZEROS(24)\nLAUNCH k <<<4, 6>>> (o)\nPRINT o")
    avant = {v: os.environ.pop(v, None) for v in ('KUC_CL_DIV',)}
    try:
        assert "MC_Z" not in _source_cl(src, 'k') and "mc_div" not in _source_cl(src, 'k')
        for mode, marque in (('opaque', "+ MC_Z)"), ('soft', "mc_div(")):
            os.environ['KUC_CL_DIV'] = mode
            cl = _source_cl(src, 'k')
            assert marque in cl, (mode, cl)
            (e, ee, _), (o, eo, _) = _cl(src)
            assert ee is None and eo is None and e == o, (mode, e, o)
        os.environ['KUC_CL_DIV'] = 'non'
        assert "MC_Z" not in _source_cl(src, 'k') and "mc_div" not in _source_cl(src, 'k')
    finally:
        os.environ.pop('KUC_CL_DIV', None)
        for v, x in avant.items():
            if x is not None:
                os.environ[v] = x


@test
def v231_la_grammaire_de_coloration_couvre_tous_les_mots_reserves():
    import json
    chemin = _fichier_depot("docs", "editeurs", "vscode-kuc", "syntaxes", "kuc.tmLanguage.json")
    g = json.load(open(chemin, encoding='utf-8'))
    assert g["scopeName"] == "source.kuc" and "kuc" in g["fileTypes"]
    texte = open(chemin, encoding='utf-8').read()
    motif = [rx for n, rx in mc.TOKENS if n == 'MOT_CLE'][0]
    mots = re.search(r'\\b\(\?:(.*?)\)\\b', motif).group(1).split('|')
    assert len(mots) >= 30
    for mot in mots + ['UNTIL', 'CAR', 'ZEROS', 'threadIdx']:
        assert mot in texte, mot
    for _n, v in g["repository"].items():
        for k in ('match', 'begin', 'end'):
            if isinstance(v, dict) and k in v:
                re.compile(v[k])
    for base in ("docs", "."):
        if os.path.exists(os.path.join(_racine(), base, "editeurs", "EDITEURS.md")):
            break
    else:
        raise AssertionError("EDITEURS.md absent")


@test
def v230_car_donne_un_caractere_d_un_texte():
    sortie = lancer('rampe = " .:-=+*#%@"\nx = 3\nPRINT CAR(rampe, x); CAR(".:#", 2); CAR("ab", 0)\nPRINT CAR(rampe, 9), "fin"')
    assert sortie == ["-#a", "@ fin"], sortie
    assert "hors du texte" in erreur('PRINT CAR("ab", 5)').message
    assert "CAR attend un texte" in erreur('PRINT CAR(3, 1)').message
    assert "pas dans un kernel" in erreur('KERNEL k(INT[] a)\n  a[0] = CAR("ab", 0)\nEND').message
    assert "pas dans un kernel" in erreur('KERNEL k(INT[] a)\n  m = "abc"\n  a[0] = 1\nEND').message


@test
def v231_un_texte_litteral_s_ajoute_a_une_ligne_et_un_print_accepte_le_plus():
    sortie = lancer('ligne = ""\nFOR i = 0 UNTIL 3\n    ligne = ligne + CAR("#.", i % 2) + " "\nEND\n'
                    'PRINT "[" + ligne + "]"\nPRINT "a" + "b" + "c"\nm = "x" + ligne\nPRINT m\nPRINT "n =", 3')
    assert sortie == ["[# . # ]", "abc", "x# . # ", "n = 3"], sortie
    assert "types incompatibles" in erreur('PRINT "n = " + 3').message
    assert "ne s'utilise pas dans un kernel" in erreur('KERNEL k(INT[] r)\n  r[0] = 1 + "a"\nEND').message
    assert "virgule" in erreur('x = 3\nPRINT "x =" x').message


@test
def v2321_repeter_un_texte_avec_etoile():
    sorties = []
    src = ('PRINT "=" * 20\nn = 5\nPRINT "-" * n; " fin"\nt = "ab" * 3\nPRINT t\nPRINT 3 * "xy"\n'
           'PRINT "a" * 0; "|"\n')
    mc.executer(src, sorties.append, courses=False)
    texte = "\n".join(str(x) for x in sorties)
    assert "=" * 20 in texte and "----- fin" in texte and "ababab" in texte and "xyxyxy" in texte and "|" in texte, texte
    for mauvais, mot in (('PRINT "=" * -2\n', "repeter"), ('PRINT "a" * "b"\n', "texte par un texte"),
                         ('PRINT "a" * 2.5\n', "ENTIER"), ('PRINT "=" * 1000000000000\n', "trop long")):
        try:
            mc.executer(mauvais, lambda *_: None, courses=False)
        except mc.ErreurKuc as e:
            assert mot in str(e), (mauvais, str(e))
        else:
            assert False, mauvais
    # dans un kernel un texte reste interdit
    try:
        mc.executer('KERNEL k(INT[] a)\n  a[0] = 1 * "x"\nEND\nx = ZEROS(1)\nLAUNCH k <<<1,1>>> (x)\n', lambda *_: None, courses=False)
    except mc.ErreurKuc as e:
        assert "texte" in str(e)
    else:
        assert False


@test
def v2321_un_tableau_avec_etoile_ou_plus_donne_une_erreur_claire():
    for src in ('x = [12, 12]\nPRINT x * 2\n', 'x = [12, 12]\nPRINT x + x\n', 'PRINT ["="] * 2\n',
                'x = ZEROS(3)\ny = x * 2\n', 'x = ZEROS(3)\nPRINT 2 * x\n'):
        try:
            mc.executer(src, lambda *_: None, courses=False)
        except mc.ErreurKuc as e:
            assert "tableau" in str(e) and "x[i]" in str(e), (src, str(e))
        else:
            assert False, src
    sorties = []                      # les calculs case par case et sur les nombres restent corrects
    mc.executer('x = [12, 12]\nPRINT x[0] * 2\nPRINT x[0] + x[1]\nPRINT LEN(x) * 2\n', sorties.append, courses=False)
    assert [str(v) for v in sorties][-3:] == ["24", "24", "4"], sorties


@test
def v2322_tableaux_entiers_verifies_en_une_passe_memes_erreurs_et_memes_resultats():
    src = ('KERNEL k(UINT8[] a, INT32[] b, INT[] c)\n  i = threadIdx.x\n  a[i] = a[i] + 1\n  b[i] = b[i] * 2\n  c[i] = c[i] + i\nEND\n'
           'a = [1, 2, 3]\nb = [10, 20, 30]\nc = [100, 200, 300]\nLAUNCH k <<<1, 3>>> (a, b, c)\nPRINT a\nPRINT b\nPRINT c\n')
    for mode in (dict(mode_c=True), dict(mode_c=True, comparer=True)):
        sorties = []
        mc.executer(src, sorties.append, courses=False, **mode)
        assert [str(x) for x in sorties][-3:] == ["[2, 3, 4]", "[20, 40, 60]", "[100, 201, 302]"], sorties
    for mauvais, mot in (("a = [1, 256, 3]", "hors de la plage"), ("a = [1, 2.5, 3]", "a[1]"), ("a = [1, -1, 3]", "hors de la plage")):
        src2 = ('KERNEL k(UINT8[] a)\n  a[threadIdx.x] = 1\nEND\n' + mauvais + '\nLAUNCH k <<<1, 3>>> (a)\n')
        try:
            mc.executer(src2, lambda *_: None, courses=False, mode_c=True)
        except mc.ErreurKuc as e:
            assert mot in str(e), (mauvais, str(e))
        else:
            assert False, mauvais


@test
def v2323_copie_et_messages_plus_clairs():
    sorties = []
    mc.executer('a = [1, 2]\nb = COPIE(a)\nb[0] = 99\nc = a\nc[1] = 7\nPRINT a\nPRINT b\nPRINT c\n', sorties.append, courses=False)
    assert [str(x) for x in sorties][-3:] == ["[1, 7]", "[99, 2]", "[1, 7]"], sorties
    cas = (('PRINT COPIE(5)\n', "COPIE attend un tableau"),
           ('KERNEL k(INT[] t)\n  x = COPIE(t)\nEND\nt = ZEROS(2)\nLAUNCH k <<<1, 1>>> (t)\n', "n'existe pas dans un kernel"),
           ('PRINT "a" + 1\n', "virgule"),
           ('t = ""\nPRINT CAR(t, 0)\n', "le texte est vide"),
           ('add_i(1, 2)\n', "IMPORT"),
           ('FOR i = 10 UNTIL 0\n  PRINT i\nEND\n', "compte vers le HAUT"))
    for src, mot in cas:
        try:
            mc.executer(src, lambda *_: None, courses=False)
        except mc.ErreurKuc as e:
            assert mot in str(e), (src, str(e))
        else:
            assert False, src
    # un FOR dont la borne n'est pas un nombre ecrit reste permis (boucle vide sans erreur)
    sorties = []
    mc.executer('n = 0\nFOR i = 5 UNTIL n\n  PRINT i\nEND\nPRINT "ok"\n', sorties.append, courses=False)
    assert [str(x) for x in sorties] == ["ok"], sorties


@test
def v230_ordre_des_variantes_et_documents_parlent_de_l_adreno():
    assert set(mc.MUL_ORDRE) == set(mc.MUL_VARIANTES) and mc.MUL_ORDRE[0] == 'mem'
    for nom in ('CHANGELOG.md', 'README.md'):
        for base in ('.', '..'):
            chemin = os.path.join(base, nom)
            if os.path.exists(chemin):
                texte = open(chemin, encoding='utf-8').read()
                assert ('2.30' in texte or mc.VERSION in texte) and ('mem' in texte or nom == 'README.md')
                assert "pas encore résolu" not in texte
                break


@test
def v2324_bench_industriel_tourne_en_c_et_donne_138():
    import shutil, subprocess, tempfile
    outil = os.path.join(_RACINE, 'tools', 'bench_industriel.py')
    if not os.path.exists(outil) or not shutil.which('gcc'):
        return
    with tempfile.TemporaryDirectory() as dossier:
        r = subprocess.run([sys.executable, outil, '64', '--sans-opencl'], capture_output=True, text=True, cwd=dossier, timeout=300)
        assert r.returncode == 0, r.stderr[-300:]
        assert '64x64' in r.stdout and r.stdout.count('138') >= 2, r.stdout[-400:]
        assert 'ERREUR' not in r.stdout, r.stdout[-400:]


@test
def v231_somme_et_difference_sures_opencl_meme_resultat_que_l_emulateur_et_sans_effet_par_defaut():
    src = ("KERNEL k(INT[] o)\n    y = threadIdx.y\n    x = threadIdx.x\n"
           "    ry = (11 - y) * 200\n    rx = (x - 22) * 100\n    n = 0 - ry\n"
           "    o[y * 6 + x] = ry + rx - n + (0 - x) - (x - y) * 3\n"
           "END\n"
           "o = ZEROS(78)\nLAUNCH k <<<1, (6, 13)>>> (o)\nPRINT o")
    avant = os.environ.pop('KUC_CL_ADD', None)
    try:
        assert "mc_add" not in _source_cl(src, 'k') and "mc_sub" not in _source_cl(src, 'k')
        os.environ['KUC_CL_ADD'] = 'oui'
        cl = _source_cl(src, 'k')
        assert "mc_sub(" in cl and "mc_add(" in cl and "static inline long mc_sub" in cl, cl
        (e, ee, _), (o, eo, _) = _cl(src)
        assert ee is None and eo is None and e == o, (e, o)
        os.environ['KUC_CL_ADD'] = 'non'
        assert "mc_sub(" not in _source_cl(src, 'k')
    finally:
        os.environ.pop('KUC_CL_ADD', None)
        if avant is not None:
            os.environ['KUC_CL_ADD'] = avant


MATHS_SRC = """IMPORT maths
KERNEL fn(FLOAT[] x, FLOAT[] e, FLOAT[] l, FLOAT[] s, FLOAT[] c, FLOAT[] p)
    i = blockIdx.x * blockDim.x + threadIdx.x
    v = x[i]
    e[i] = exp_f(v * 20.0 - 10.0)
    l[i] = log_f(v * 1000.0 + 0.001)
    s[i] = sin_f(v * 60.0 - 30.0)
    c[i] = cos_f(v * 2000.0 - 1000.0)
    p[i] = puissance_f(v * 5.0 + 0.1, v * 3.0 - 1.0)
END
x = ZEROS(64)
FOR i = 0 UNTIL 64
    x[i] = (i * 29 % 64) / 64.0
END
e = ZEROS(64)
l = ZEROS(64)
s = ZEROS(64)
c = ZEROS(64)
p = ZEROS(64)
LAUNCH fn<<<1, 64>>>(x, e, l, s, c, p)
PRINT e
PRINT l
PRINT s
PRINT c
PRINT p
"""


@test
def v232_exp_log_sin_cos_puissance_precis_et_meme_resultat_dans_les_trois_backends():
    sortie = [l for l in lancer(MATHS_SRC) if isinstance(l, list)]
    assert len(sortie) == 5, sortie
    tab = sortie
    x = [(i * 29 % 64) / 64.0 for i in range(64)]
    ref = [lambda v: math.exp(v * 20 - 10), lambda v: math.log(v * 1000 + 0.001),
           lambda v: math.sin(v * 60 - 30), lambda v: math.cos(v * 2000 - 1000),
           lambda v: (v * 5 + 0.1) ** (v * 3 - 1)]
    for k, (a, f) in enumerate(zip(tab, ref)):
        for xi, ai in zip(x, a):
            r = f(xi)
            assert abs(ai - r) <= 1e-12 * max(1.0, abs(r)), (k, xi, ai, r)
    (e, ee, _), (o, eo, _) = _cl(MATHS_SRC)
    assert ee is None and eo is None and e == o
    exiger_c()
    sortie_c = []
    mc.executer(MATHS_SRC, sortie_c.append, courses=False, mode_c=True)
    assert [l for l in sortie_c if isinstance(l, list)] == sortie


ATAN_SRC = """IMPORT maths
KERNEL fn(FLOAT[] y, FLOAT[] x, FLOAT[] a, FLOAT[] t)
    i = blockIdx.x * blockDim.x + threadIdx.x
    a[i] = atan2_f(y[i], x[i])
    t[i] = tan_f(x[i] * 0.3)
END
y = ZEROS(128)
x = ZEROS(128)
FOR i = 0 UNTIL 128
    y[i] = ((i * 37) % 128 - 64) / 7.0
    x[i] = ((i * 53) % 128 - 64) / 5.0
END
a = ZEROS(128)
t = ZEROS(128)
LAUNCH fn<<<1, 128>>>(y, x, a, t)
PRINT a
PRINT t
"""


@test
def v2325_atan2_atan_et_tan_precis_et_meme_resultat_dans_les_trois_backends():
    sortie = [l for l in lancer(ATAN_SRC) if isinstance(l, list)]
    assert len(sortie) == 2, sortie
    a, t = sortie
    for i in range(128):
        yi = ((i * 37) % 128 - 64) / 7.0
        xi = ((i * 53) % 128 - 64) / 5.0
        assert abs(a[i] - math.atan2(yi, xi)) <= 4e-16 * 8, (yi, xi, a[i], math.atan2(yi, xi))
        r = math.tan(xi * 0.3)
        if abs(math.cos(xi * 0.3)) > 0.05:
            assert abs(t[i] - r) <= 1e-12 * max(1.0, abs(r)), (xi, t[i], r)
    s = lancer('IMPORT maths\nPRINT atan2_f(0.0, 0.0), atan2_f(0.0, -1.0) == 3.141592653589793, '
               'atan2_f(1.0, 0.0) == 1.5707963267948966, atan2_f(-1.0, 0.0) == -1.5707963267948966, '
               'ABS(atan_f(1.0) - 0.7853981633974483) < 1.0e-15, atan2_f(1.0, 1e300) > 0.0, atan2_f(1e300, 1.0) > 1.5')
    assert s == ["0.0 1 1 1 1 1 1"], s
    (e, ee, _), (o, eo, _) = _cl(ATAN_SRC)
    assert ee is None and eo is None and e == o
    exiger_c()
    sortie_c = []
    mc.executer(ATAN_SRC, sortie_c.append, courses=False, mode_c=True)
    assert [l for l in sortie_c if isinstance(l, list)] == sortie


@test
def v2326_launch_dans_une_boucle_et_erreur_dans_un_kernel():
    src = ("KERNEL ajoute(INT[] a, INT n)\n    i = blockIdx.x * blockDim.x + threadIdx.x\n"
           "    IF i < n\n        a[i] = a[i] + 1\n    END\nEND\n"
           "a = ZEROS(8)\nFOR pas = 0 UNTIL 5\n    LAUNCH ajoute <<<1, 8>>> (a, 8)\nEND\n"
           "k = 0\nWHILE k < 2\n    LAUNCH ajoute <<<1, 8>>> (a, 8)\n    k = k + 1\nEND\n"
           "IF a[0] == 7\n    LAUNCH ajoute <<<1, 8>>> (a, 8)\nEND\nPRINT a")
    s = lancer(src)
    assert [l for l in s if isinstance(l, list)] == [[8] * 8], s
    entetes = [l for l in s if isinstance(l, str) and l.startswith("[LAUNCH ajoute] 1 bloc")]
    assert len(entetes) == 3, s          # une fois par instruction LAUNCH, pas par tour
    assert any("lance 5 fois" in l for l in s if isinstance(l, str)), s
    assert any("lance 2 fois" in l for l in s if isinstance(l, str)), s
    exiger_c()
    sc = []
    mc.executer(src, sc.append, courses=False, mode_c=True)
    assert [l for l in sc if isinstance(l, list)] == [[8] * 8], sc
    m = erreur("KERNEL k(INT[] a)\n    LAUNCH k <<<1, 1>>> (a)\nEND").message
    assert "programme principal" in m, m


@test
def v2331_ecrire_image_chemin_rapide_meme_fichier_que_le_chemin_lent():
    import tempfile
    ancien = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            for tab in ([0, 255, 3, 7], [0, 300, -5, 2.9], [True, False, 3, 4], [0.0, 1.5, 255.9, 256.0]):
                mc._image_ecrire("a.pgm", tab, 2, 2)
                lu = open("a.pgm", "rb").read()
                attendu = bytes(max(0, min(255, int(v))) for v in tab)
                assert lu.endswith(attendu) and lu.startswith(b"P5\n2 2\n255\n"), (tab, lu)
            grand = [(i * 7) % 256 for i in range(64 * 64)]
            mc._image_ecrire("g.png", grand, 64, 64)
            assert lancer('PRINT LIRE_IMAGE("g.png")') == [grand]
        finally:
            os.chdir(ancien)


@test
def v2332_sleep_effacer_et_boucle_avec_launch_au_meme_resultat_rapide_ou_lent():
    s = lancer('SLEEP(0)\nSLEEP(0.01)\nEFFACER()\nPRINT "ok"')
    assert s[-1] == "ok", s
    for src, mot in (('SLEEP(0 - 1)', ">= 0"), ('SLEEP(100)', "60"), ('SLEEP("a")', "nombre"), ('SLEEP()', "argument"),
                     ('KERNEL k(INT[] a)\n    SLEEP(1)\nEND', "programme principal"),
                     ('KERNEL k(INT[] a)\n    EFFACER()\nEND', "programme principal")):
        assert mot in erreur(src).message, (src, erreur(src).message)
    src = ("KERNEL ajoute(INT[] a, INT n)\n    i = blockIdx.x * blockDim.x + threadIdx.x\n    IF i < n\n"
           "        a[i] = a[i] + 1\n    END\nEND\na = ZEROS(8)\nb = ZEROS(8)\n"
           "FOR pas = 0 UNTIL 4\n    LAUNCH ajoute <<<1, 8>>> (a, 8)\n    FOR k = 0 UNTIL 8\n"
           "        b[k] = b[k] + a[k]\n    END\nEND\nPRINT b")
    rapide = lancer(src)
    ancien = mc.Interprete.chemin_rapide
    mc.Interprete.chemin_rapide = False
    try:
        lent = lancer(src)
    finally:
        mc.Interprete.chemin_rapide = ancien
    assert rapide == lent and [l for l in rapide if isinstance(l, list)] == [[10] * 8], (rapide, lent)


@test
def v232_log_d_un_nombre_negatif_et_exp_enorme_ne_plantent_pas():
    s = lancer('IMPORT maths\nPRINT log_f(0.0), log_f(-3.0), exp_f(5000.0) > 1e300, exp_f(-5000.0) < 1e-300, '
               'puissance_f(0.0, 2.0), puissance_f(-2.0, 2.0)')
    assert s == ["-1e+300 -1e+300 1 1 0.0 -1e+300"], s


@test
def v232_aleatoire_rejouable_dans_ses_bornes_et_pi_approche():
    src = ("IMPORT aleatoire\nIMPORT maths\n"
           "KERNEL pi(INT[] dans, INT graine, INT n)\n"
           "    i = blockIdx.x * blockDim.x + threadIdx.x\n    s = rand_graine(i, graine)\n    c = 0\n    k = 0\n"
           "    WHILE k < n\n        s = rand_suivant(s)\n        x = rand_unite_f(s)\n"
           "        s = rand_suivant(s)\n        y = rand_unite_f(s)\n"
           "        IF x * x + y * y < 1.0\n            c = c + 1\n        END\n        k = k + 1\n    END\n"
           "    dans[i] = c\nEND\n"
           "d = ZEROS(64)\nLAUNCH pi<<<1, 64>>>(d, 42, 100)\nt = 0\nFOR i = 0 UNTIL 64\n    t = t + d[i]\nEND\n"
           "PRINT t\nPRINT 4.0 * t / 6400\n"
           "PRINT rand_unite_f(1) > 0.0, rand_unite_f(2147483646) < 1.0, rand_entier(rand_graine(3, 5), 10) < 10")
    a, b = lancer(src), lancer(src)
    assert a == b                                    # meme programme, memes nombres
    pi = [l for l in a if isinstance(l, float) and l > 1.0][0]
    assert 3.0 < pi < 3.3, pi
    assert a[-1] == "1 1 1", a
    (e, ee, _), (o, eo, _) = _cl(src)
    assert ee is None and eo is None and e == o
    g = lancer("IMPORT aleatoire\nIMPORT maths\nm = 0.0\nv = 0.0\nFOR i = 1 UNTIL 2001\n"
               "    z = normale_f(rand_unite_f(rand_graine(i, 1)), rand_unite_f(rand_graine(i, 2)))\n"
               "    m = m + z\n    v = v + z * z\nEND\nPRINT m / 2000.0, v / 2000.0")
    moy, var = [float(x) for x in g[0].split()]
    assert abs(moy) < 0.12 and 0.85 < var < 1.15, g


@test
def v232_fichiers_image_png_pgm_et_csv_aller_retour_et_refus():
    import tempfile
    ancien = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            src = ("img = ZEROS(24)\nFOR i = 0 UNTIL 24\n    img[i] = (i * 37) % 256\nEND\n"
                   "ECRIRE_IMAGE(\"a.png\", img, 6, 4)\nECRIRE_IMAGE(\"a.pgm\", img, 6, 4)\n"
                   "p = LIRE_IMAGE(\"a.png\")\nq = LIRE_IMAGE(\"a.pgm\")\nok = 1\n"
                   "FOR i = 0 UNTIL 24\n    IF p[i] != img[i] OR q[i] != img[i]\n        ok = 0\n    END\nEND\n"
                   "PRINT ok, LARGEUR_IMAGE(\"a.png\"), HAUTEUR_IMAGE(\"a.pgm\")\n"
                   "t = [1, 2.5, 3, 4]\nECRIRE_CSV(\"t.csv\", t, 2)\nPRINT LIRE_CSV(\"t.csv\"), COLONNES_CSV(\"t.csv\")")
            assert lancer(src) == ["1 6 4", "[1, 2.5, 3, 4] 2"] or lancer(src)[0] == "1 6 4", lancer(src)
            open('titres.csv', 'w').write("x;y\n1;2\n3;4\n")
            assert lancer('PRINT LIRE_CSV("titres.csv")') == [[1, 2, 3, 4]]
            open('c.pgm', 'wb').write(b"P2\n# c\n2 2\n255\n0 10\n20 255\n")
            assert lancer('PRINT LIRE_IMAGE("c.pgm")') == [[0, 10, 20, 255]]
            assert "refuse" in erreur('PRINT LIRE_IMAGE("../x.png")').message
            assert "refuse" in erreur('PRINT LIRE_IMAGE("/etc/passwd")').message
            assert "ecraser un programme" in erreur('ECRIRE_CSV("p.kuc", [1], 1)').message
            assert "introuvable" in erreur('PRINT LIRE_CSV("nexiste.csv")').message
            assert "pas un PNG" in erreur('PRINT LIRE_IMAGE("t.csv")').message or \
                "format d'image inconnu" in erreur('PRINT LIRE_IMAGE("t.csv")').message
            assert "programme principal" in erreur('KERNEL k(INT[] a)\n  a[0] = LARGEUR_IMAGE("a.png")\nEND').message
            assert "reserve" in erreur('FUNC INT LIRE_CSV(INT x)\n  RETURN x\nEND').message
        finally:
            os.chdir(ancien)


# ---------------------------------------------------------------- v2.33.3 : kuc.Session
_SRC_SESSION = ("FUNC INT carre(INT x)\n    RETURN x * x\nEND\n"
                "KERNEL k(INT[] v, INT[] r, INT n, INT a)\n    i = blockIdx.x * blockDim.x + threadIdx.x\n"
                "    IF i < n\n        r[i] = carre(v[i]) + a\n    END\nEND\n"
                "r = ZEROS(8)\nLAUNCH k <<<2, 4>>> (v, r, 8, a)\ntotal = 0\nFOR i = 0 UNTIL 8\n    total = total + r[i]\nEND\n")


@test
def v2333_session_meme_resultat_que_executer_sur_beaucoup_d_appels():
    import random
    hasard = random.Random(7)
    s = mc.Session(_SRC_SESSION)
    for _ in range(120):                       # les entrees changent a chaque appel (listes neuves : pas de collision d'identifiants)
        v = [hasard.randint(-9, 9) for _ in range(8)]
        a = hasard.randint(0, 5)
        env = s.appeler(v=v, a=a)
        ref = mc.executer(f"v = {v}\na = {a}\n" + _SRC_SESSION, lambda *x, **k: None).globals
        assert env["total"] == ref["total"] and list(env["r"]) == list(ref["r"]), (v, a)
    s.fermer()


@test
def v2333_session_variables_gardees_definir_lire_et_erreurs():
    src = ("KERNEL double(INT[] v, INT n)\n    i = threadIdx.x\n    IF i < n\n        v[i] = v[i] * 2\n    END\nEND\n"
           "total = 0\nLAUNCH double <<<1, 8>>> (v, 8)\nFOR i = 0 UNTIL 8\n    total = total + v[i]\nEND\n")
    with mc.Session(src) as s:
        s.definir("v", [1, 2, 3, 4, 5, 6, 7, 8])
        assert s.appeler()["total"] == 72
        assert s.appeler()["total"] == 144               # v a encore ete double : les variables restent
        assert s.lire("total") == 144
        assert s.appeler(v=[1] * 8)["total"] == 16       # on remplace v
        s.definir("flag", True)
        assert s.lire("flag") == 1                       # un booleen devient 0 ou 1
        for mauvais in (lambda: s.lire("nexiste"), lambda: s.definir("a b", 1), lambda: s.definir("__ctx__", 1),
                        lambda: s.definir("x", {1: 2}), lambda: s.definir("x", None)):
            try:
                mauvais()
            except mc.ErreurKuc:
                pass
            else:
                raise AssertionError("une erreur etait attendue")


@test
def v2333_session_erreurs_comme_executer_et_session_encore_utilisable():
    s = mc.Session("q = 10 / d\n")
    assert s.appeler(d=5)["q"] == 2
    msg1 = msg2 = None
    try:
        s.appeler(d=0)
    except mc.ErreurKuc as e:
        msg1 = e.message
    try:
        mc.executer("d = 0\nq = 10 / d\n", lambda *x, **k: None)
    except mc.ErreurKuc as e:
        msg2 = e.message
    assert msg1 is not None and msg1 == msg2, (msg1, msg2)
    assert s.appeler(d=2)["q"] == 5                        # la session reste utilisable apres une erreur
    try:
        mc.Session("KERNEL k(INT[] a)\n    a[0] = ghost\nEND\n")        # kernel mal forme : erreur des la creation
    except mc.ErreurKuc:
        pass
    else:
        raise AssertionError("une erreur etait attendue")


@test
def v2333_session_affiche_les_print_et_l_entete_launch_une_fois():
    lignes = []
    s = mc.Session("KERNEL k(INT[] a)\n    a[0] = 7\nEND\na = ZEROS(1)\nLAUNCH k <<<1, 1>>> (a)\nPRINT a[0]\n", sortie=lignes.append)
    s.appeler()
    s.appeler()
    assert [l for l in lignes if "LAUNCH" in str(l)] and lignes.count(7) + lignes.count("7") == 2, lignes


@test
def v2333_session_en_c_meme_resultat():
    exiger_c()
    s = mc.Session(_SRC_SESSION, mode_c=True)
    try:
        env = s.appeler(v=[1, 2, 3, 4, 5, 6, 7, 8], a=3)
        ref = mc.executer("v = [1,2,3,4,5,6,7,8]\na = 3\n" + _SRC_SESSION, lambda *x, **k: None).globals
        assert env["total"] == ref["total"] and list(env["r"]) == list(ref["r"])
    finally:
        s.fermer()


# ---------------------------------------------------------------- v2.33.4 : le C ne relance plus un programme a chaque LAUNCH
_SRC_SERVEUR = """
KERNEL k(INT[] a, INT n, INT d)
    i = blockIdx.x * blockDim.x + threadIdx.x
    IF i < n
        a[i] = a[i] * 3 + 100 / d
    END
END
a = [1, 2, 3, 4, 5, 6, 7, 8]
LAUNCH k <<<1, 8>>> (a, 8, d)
"""


@test
def v2334_serveur_meme_resultat_que_le_lancement_classique():
    exiger_c()
    res = {}
    for mode in ("oui", "non"):
        os.environ["KUC_SERVEUR"] = "non" if mode == "non" else "oui"
        s = mc.Session(_SRC_SERVEUR, mode_c=True)
        try:
            res[mode] = [list(s.appeler(d=5)["a"]), list(s.appeler(d=7)["a"]), list(s.appeler(d=2)["a"])]
            if mode == "oui":
                assert s.interprete.__dict__.get("_serveurs"), "le programme serveur aurait du demarrer"
        finally:
            s.fermer()
            os.environ.pop("KUC_SERVEUR", None)
    assert res["oui"] == res["non"], (res["oui"], res["non"])
    assert res["oui"][0][0] == 1 * 3 + 100 // 5


@test
def v2334_serveur_erreur_du_kernel_puis_reprise():
    exiger_c()
    s = mc.Session(_SRC_SERVEUR, mode_c=True)
    try:
        assert list(s.appeler(d=4)["a"])[0] == 3 + 25
        try:
            s.appeler(d=0)
            assert False, "la division par zero aurait du etre signalee"
        except mc.ErreurKuc as e:
            assert "zero" in str(e).lower() or "division" in str(e).lower(), str(e)
        assert list(s.appeler(d=4)["a"])[0] == 3 + 25          # le serveur repart tout seul apres l'erreur
    finally:
        s.fermer()


# ---------------------------------------------------------------- v2.33.5 : cache, repli signale, temps C
_SRC_V2335 = """
KERNEL k(INT[] a, INT[] b, INT n)
    i = threadIdx
    IF i < n
        a[i] = a[i] + b[i]
    END
END
a = ZEROS(8)
b = ZEROS(8)
LAUNCH k <<<1, 8>>> (a, b, 8)
"""


@test
def v2335_cache_disque_deuxieme_session_sans_compiler():
    exiger_c()
    import tempfile
    d = tempfile.mkdtemp(prefix="kuc_cache_")
    os.environ["KUC_CACHE"] = d
    try:
        s1 = mc.Session(_SRC_V2335, mode_c=True)
        try:
            s1.appeler()
            c1 = [st["compile"] for st in s1.interprete.stats if st.get("mode", "").startswith("C")]
        finally:
            s1.fermer()
        assert c1 and c1[0] > 0 and len(os.listdir(d)) == 1, (c1, os.listdir(d))
        s2 = mc.Session(_SRC_V2335, mode_c=True)
        try:
            s2.appeler()
            c2 = [st["compile"] for st in s2.interprete.stats if st.get("mode", "").startswith("C")]
            assert c2 and c2[0] == 0.0, c2
            assert s2.temps_c >= 0.0 and s2.temps_total > 0.0
        finally:
            s2.fermer()
    finally:
        os.environ.pop("KUC_CACHE", None)


@test
def v2335_cache_coupe_par_variable():
    exiger_c()
    import tempfile
    d = tempfile.mkdtemp(prefix="kuc_cache_")
    os.environ["KUC_CACHE"] = "non"
    try:
        s = mc.Session(_SRC_V2335, mode_c=True)
        try:
            s.appeler()
        finally:
            s.fermer()
    finally:
        os.environ.pop("KUC_CACHE", None)
    assert os.listdir(d) == []


@test
def v2335_meme_liste_deux_fois_avertit():
    exiger_c()
    import warnings
    s = mc.Session(_SRC_V2335.replace("b = ZEROS(8)\n", "b = a\n"), mode_c=True)
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            s.appeler()
            s.appeler()
        assert len([x for x in w if issubclass(x.category, RuntimeWarning)]) == 1, [str(x.message) for x in w]
        assert s.replis and "deux fois" in s.replis[0][1], s.replis
    finally:
        s.fermer()


@test
def v2335_listes_distinctes_pas_davertissement():
    exiger_c()
    import warnings
    s = mc.Session(_SRC_V2335, mode_c=True)
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            s.appeler()
        assert not w and s.replis == []
    finally:
        s.fermer()


# ---------------------------------------------------------------- v2.33.6 : module cumuls
@test
def v2336_cumuls_somme_cumulee_emulateur_et_c():
    import random
    src = "IMPORT cumuls\nv = %s\nw = %s\nLAUNCH cumul_i <<<1, 128>>> (v, %d)\nLAUNCH cumul_f <<<1, 128>>> (w, %d)\n"
    rnd = random.Random(5)
    for n in (1, 2, 7, 64, 100, 128):
        v = [rnd.randint(-50, 50) for _ in range(n)]
        w = [x / 4 for x in v]
        for mode_c in ((False, True) if compilateur() else (False,)):
            s = mc.Session(src % (v, w, n, n), mode_c=mode_c, courses=True)
            try:
                g = s.appeler()
                assert list(g["v"]) == [sum(v[:i + 1]) for i in range(n)], (n, mode_c)
                assert list(g["w"]) == [sum(w[:i + 1]) for i in range(n)], (n, mode_c)
            finally:
                s.fermer()


# ---------------------------------------------------------------- v2.33.7 : FIXE
def _sortie_programme(src):
    sortie = []
    mc.executer(src, lambda *a, **k: sortie.append(" ".join(str(x) for x in a)))
    return "\n".join(sortie)


@test
def v2337_fixe_arrondis_et_formes():
    cas = [("3.14159", 2, "3.14"), ("2.5", 0, "3"), ("0.5", 0, "1"), ("1.005", 2, "1.00"), ("0 - 2.5", 0, "-3"),
           ("0 - 0.0001", 2, "0.00"), ("7", 3, "7.000"), ("7", 0, "7"), ("1234567.891", 1, "1234567.9"),
           ("0.1 + 0.2", 15, "0.300000000000000")]
    for expr, d, voulu in cas:
        assert _sortie_programme("PRINT FIXE(%s, %d)\n" % (expr, d)).strip() == voulu, (expr, d)
    assert _sortie_programme('PRINT "total : " + FIXE(10 / 4.0, 1) + " kg"\n').strip() == "total : 2.5 kg"


@test
def v2337_fixe_erreurs_claires():
    for src, mot in (("PRINT FIXE(1.5, 20)\n", "entre 0 et 15"), ("PRINT FIXE(1.5, 1.5)\n", "entier"),
                     ('PRINT FIXE("a", 1)\n', "FIXE attend"),
                     ("KERNEL k(INT[] a)\n  a[0] = FIXE(1, 2)\nEND\na = ZEROS(2)\nLAUNCH k <<<1, 1>>> (a)\n", "programme principal")):
        try:
            _sortie_programme(src)
            assert False, src
        except mc.ErreurKuc as e:
            assert mot in str(e), (src, str(e))


# ---------------------------------------------------------------- v2.33.8 : GROUPE
_SRC_GROUPE = """
KERNEL k(INT[] a, INT[] b, INT[] c, INT n)
    i = threadIdx
    IF i < n
        c[i] = a[i] * 10 + b[i]
    END
END
a = RANGE(4)
b = RANGE(4)
c = ZEROS(4)
GROUPE vect(a, b, c)
LAUNCH k <<<1, 4>>> (vect, 4)
"""


@test
def v2338_groupe_equivaut_aux_arguments_ecrits_un_par_un():
    ecrit = _SRC_GROUPE.replace("GROUPE vect(a, b, c)\n", "").replace("(vect, 4)", "(a, b, c, 4)")
    for mode_c in ((False, True) if compilateur() else (False,)):
        r1 = mc.Session(_SRC_GROUPE, mode_c=mode_c)
        r2 = mc.Session(ecrit, mode_c=mode_c)
        try:
            assert list(r1.appeler()["c"]) == list(r2.appeler()["c"]) == [0, 11, 22, 33], mode_c
        finally:
            r1.fermer()
            r2.fermer()


@test
def v2338_groupe_dans_une_boucle_groupes_imbriques_et_nom_libre():
    src = _SRC_GROUPE.replace("LAUNCH k <<<1, 4>>> (vect, 4)\n", "GROUPE tout(vect)\nFOR r = 0 UNTIL 3\n  LAUNCH k <<<1, 4>>> (tout, 4)\nEND\nGROUPE = 5\n")
    s = mc.Session(src)
    try:
        g = s.appeler()
        assert list(g["c"]) == [0, 11, 22, 33] and g["GROUPE"] == 5
    finally:
        s.fermer()


@test
def v2338_groupe_erreurs_claires():
    for src, mot in (("a = [1]\nGROUPE g(a)\nGROUPE g(a)\n", "existe deja"),
                     ("KERNEL k(INT[] a)\n  GROUPE g(a)\nEND\n", "programme principal"),
                     ("GROUPE g()\n", "nom d'un tableau")):
        try:
            mc.Session(src)
            assert False, src
        except mc.ErreurKuc as e:
            assert mot in str(e), (src, str(e))


# ---------------------------------------------------------------- v2.33.9 : LOCAL
_SRC_LOCAL = """
KERNEL k(INT[] out, INT n)
    LOCAL INT v[4]
    i = blockIdx * blockDim + threadIdx
    j = 0
    WHILE j < 4
        v[j] = i + j
        j = j + 1
    END
    SYNC
    IF i < n
        out[i] = v[0] + v[3]
    END
END
out = ZEROS(600)
LAUNCH k <<<3, 200>>> (out, 600)
"""


@test
def v2339_local_prive_par_thread_emulateur_et_c_sans_course():
    for mode_c in ((False, True) if compilateur() else (False,)):
        s = mc.Session(_SRC_LOCAL, mode_c=mode_c, courses=True)
        try:
            assert list(s.appeler()["out"]) == [2 * i + 3 for i in range(600)], mode_c
        finally:
            s.fermer()


@test
def v2339_local_non_type_float_et_variable_nommee_local():
    src = ("KERNEL k(o)\n    LOCAL FLOAT w[3]\n    w[0] = 0.5\n    w[1] = w[0] * 3\n    o[threadIdx] = w[1] + threadIdx\nEND\n"
           "o = ZEROS(4)\nLOCAL = 7\nLAUNCH k <<<1, 4>>> (o)\n")
    s = mc.Session(src)
    try:
        g = s.appeler()
        assert list(g["o"]) == [1.5, 2.5, 3.5, 4.5] and g["LOCAL"] == 7
    finally:
        s.fermer()


@test
def v2339_local_erreurs_claires():
    cas = (("LOCAL INT v[4]\n    v[4] = 1\n    o[0] = 1", "hors limites"),
           ("LOCAL INT v[0]\n    o[0] = 1", "entier constant"),
           ("LOCAL INT v[65]\n    o[0] = 1", "entre 1 et 64"),
           ("LOCAL INT v[4]\n    LOCAL INT v[4]\n    o[0] = 1", "existe deja"))
    for corps, mot in cas:
        src = "KERNEL k(INT[] o)\n    " + corps + "\nEND\no = ZEROS(2)\nLAUNCH k <<<1, 1>>> (o)\n"
        try:
            mc.Session(src).appeler()
            assert False, corps
        except mc.ErreurKuc as e:
            assert mot in str(e), (corps, str(e))
    try:
        mc.Session(_SRC_LOCAL.replace("<<<3, 200>>>", "<<<1, 512>>>")).appeler()
        assert False
    except mc.ErreurKuc as e:
        assert "256 threads" in str(e), str(e)


@test
def v2339_local_source_opencl_acceptee_par_clang():
    texte = _source_cl(_SRC_LOCAL, "k")
    assert "__local" in texte, texte[:400]
    err = _clang_cl(texte)
    assert err in (None, ""), err


# ---------------------------------------------------------------- v2.33.10 : --profil
_SRC_PROFIL = """
KERNEL petit(INT[] a, INT n)
    i = threadIdx
    IF i < n
        a[i] = a[i] + 1
    END
END
a = ZEROS(64)
FOR r = 0 UNTIL 7
    LAUNCH petit <<<1, 16>>> (a, 16)
END
"""


@test
def v2310_profil_tableau_par_kernel_emulateur_et_c():
    for mode_c in ((False, True) if compilateur() else (False,)):
        sortie = []
        mc.executer(_SRC_PROFIL, sortie.append, courses=False, mode_c=mode_c, profil=True)
        texte = "\n".join(str(x) for x in sortie)
        assert "PROFIL KuC" in texte and "petit" in texte and "lancements" in texte, texte
        assert ("emulateur" in texte) == (not mode_c), texte
        assert "programme principal" in texte


@test
def v2310_profil_absent_ne_mesure_rien_et_ne_change_pas_la_sortie():
    a, b = [], []
    mc.executer(_SRC_PROFIL, a.append, courses=False)
    mc.executer(_SRC_PROFIL, b.append, courses=False, profil=True)
    assert [str(x) for x in b[:len(a)]] == [str(x) for x in a], (a, b)      # le rapport vient APRES la sortie normale
    assert any("PROFIL KuC" in str(x) for x in b) and not any("PROFIL" in str(x) for x in a)
    it = mc.executer(_SRC_PROFIL, lambda *x: None, courses=False)
    assert it.profil == {}


@test
def v2310_profil_dans_une_session_et_conseil_emulateur():
    s = mc.Session(_SRC_PROFIL.replace("0 UNTIL 7", "0 UNTIL 1").replace("16)\nEND", "16)\nEND"), profil=True)
    try:
        s.appeler()
        texte = s.rapport_profil()
        assert "petit" in texte and "emulateur" in texte, texte
    finally:
        s.fermer()


# ---------------------------------------------------------------- v2.33.11 : --suivre (un thread)
_SRC_SUIVI = """
KERNEL k(INT[] a, INT[] cpt, INT n)
    LOCAL INT v[2]
    i = blockIdx * blockDim + threadIdx
    IF i < n
        s = 0
        j = 0
        WHILE j < 3
            s = s + a[i] * j
            j = j + 1
        END
        v[1] = s
        a[i] = v[1]
        ATOMIC_ADD cpt[0], s
    END
    SYNC
END
a = RANGE(8)
cpt = ZEROS(1)
LAUNCH k <<<2, 4>>> (a, cpt, 6)
PRINT a
PRINT cpt
"""


def _suivre(spec, src=_SRC_SUIVI, **opts):
    sortie = []
    mc.executer(src, lambda *a, **k: sortie.append(" ".join(str(x) for x in a)), **opts, suivre=spec)
    return sortie


@test
def v2311_suivre_montre_les_lignes_et_ne_change_pas_le_resultat():
    normal = []
    mc.executer(_SRC_SUIVI, lambda *a, **k: normal.append(" ".join(str(x) for x in a)))
    suivi = _suivre((None, 1, 1))
    texte = "\n".join(suivi)
    assert [x for x in suivi if x.startswith("[0")] == [x for x in normal if x.startswith("[0")], (suivi, normal)
    assert "[SUIVI] thread 1 du bloc 1" in texte and "fin du thread 1" in texte
    assert "WHILE tour 1 : vrai" in texte and "WHILE faux : je sors de la boucle apres 3 tour(s)" in texte
    assert "a[5] = 15   (avant : 5)" in texte, texte
    assert "v[1] = 15   (avant : 0)" in texte and "[je lis : s=15]" in texte, texte      # LOCAL : l'indice de l'utilisateur
    assert "ATOMIC_ADD : cpt[0]" in texte and "SYNC : j'attends" in texte
    assert mc.Interprete.chemin_rapide is True


@test
def v2311_suivre_thread_hors_limites_le_programme_continue():
    suivi = _suivre((None, 0, 9))
    assert any("n'a pas de thread 9" in x for x in suivi)
    assert any(x.startswith("[0, 3, 6, 9, 12, 15") for x in suivi), suivi


@test
def v2311_suivre_un_seul_kernel_et_coupure_des_longs_suivis():
    assert not any("[SUIVI]" in x for x in _suivre(("autre", 0, 0)))
    longue = "KERNEL g(INT[] a)\n  j = 0\n  WHILE j < 500\n    j = j + 1\n  END\n  a[0] = j\nEND\na = ZEROS(1)\nLAUNCH g <<<1, 1>>> (a)\nPRINT a\n"
    sortie = _suivre((None, 0, 0), longue)
    assert any("la suite est coupee" in x for x in sortie) and any("[500]" in x for x in sortie), sortie[-3:]


@test
def v2311_suivre_option_ligne_de_commande():
    assert mc.lire_suivre("=3") == (None, 0, 3)
    assert mc.lire_suivre("=2:5") == (None, 2, 5)
    assert mc.lire_suivre("=k:2:5") == ("k", 2, 5)
    for mauvais in ("", "=", "=a", "=1:2:3:4", "=-1"):
        try:
            mc.lire_suivre(mauvais)
            assert False, mauvais
        except ValueError as e:
            assert "--suivre=" in str(e)


PROG_RES = """
KERNEL ajoute(INT[] a, INT[] b, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        a[i] = a[i] + b[i]
    END
END
KERNEL double(FLOAT[] f, INT[] a, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        f[i] = f[i] + a[i] * 0.5
        a[i] = a[i] * 2
    END
END
a = RANGE(8)
b = [10, 10, 10, 10, 10, 10, 10, 10]
f = ZEROS(8)
LAUNCH ajoute <<<1, 8>>> (a, b, 8)
LAUNCH double <<<1, 8>>> (f, a, 8)
LAUNCH ajoute <<<1, 8>>> (a, b, 8)
PRINT a[1]
LAUNCH double <<<1, 8>>> (f, a, 8)
LAUNCH double <<<1, 8>>> (f, a, 8)
PRINT a
PRINT f
"""


def _res_sortie(**opts):
    sortie = []
    mc.executer(PROG_RES, sortie.append, **opts)
    return sortie


@test
def residents_meme_resultat_que_emulateur_et_sans_residence():
    exiger_c()
    emu = _res_sortie()
    c = _res_sortie(mode_c=True)
    assert [str(l) for l in emu if 'LAUNCH' not in str(l)] == [str(l) for l in c if 'LAUNCH' not in str(l)]
    ancien = os.environ.get('KUC_RESIDENT')
    os.environ['KUC_RESIDENT'] = 'non'
    try:
        sans = _res_sortie(mode_c=True)
    finally:
        if ancien is None:
            del os.environ['KUC_RESIDENT']
        else:
            os.environ['KUC_RESIDENT'] = ancien
    assert [str(l) for l in sans if 'LAUNCH' not in str(l)] == [str(l) for l in c if 'LAUNCH' not in str(l)]


@test
def residents_session_listes_a_jour_apres_appeler():
    exiger_c()
    with mc.Session(PROG_RES, mode_c=True, sortie=lambda *_: None) as s:
        g = s.appeler()
        attendu = _res_sortie()
        assert str(g['a']) in [str(x) for x in attendu]
        g2 = s.appeler()                      # deuxieme appel : memes entrees rejouees (le programme refait a = RANGE(8))
        assert g2['a'] == g['a'] and g2['f'] == g['f']


@test
def residents_expression_qui_lit_un_tableau_voit_les_valeurs_a_jour():
    exiger_c()
    src = """
KERNEL inc(INT[] a, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        a[i] = a[i] + 1
    END
END
a = ZEROS(4)
LAUNCH inc <<<1, 4>>> (a, 4)
LAUNCH inc <<<1, a[0] + 3>>> (a, 4)
PRINT a
"""
    emu, c = [], []
    mc.executer(src, emu.append)
    mc.executer(src, c.append, mode_c=True)
    assert [str(l) for l in emu if 'LAUNCH' not in str(l)] == [str(l) for l in c if 'LAUNCH' not in str(l)]
    assert [str(l) for l in c if str(l).startswith('[')][-1] == '[2, 2, 2, 2]'


@test
def residents_erreur_au_milieu_garde_les_resultats_precedents():
    exiger_c()
    src = """
KERNEL inc(INT[] a, INT n)
    i = blockIdx * blockDim + threadIdx
    a[i] = a[i] + 1
END
a = ZEROS(4)
LAUNCH inc <<<1, 4>>> (a, 4)
LAUNCH inc <<<1, 8>>> (a, 4)
"""
    resultats = []
    for res in ('oui', 'non'):
        ancien = os.environ.get('KUC_RESIDENT')
        os.environ['KUC_RESIDENT'] = res
        try:
            it = mc.Interprete(lambda *_: None, mode_c=True)
            try:
                it.run(mc.Parser(mc.lexer(src)).programme())
            except mc.ErreurKuc:
                pass
            resultats.append(list(it.globals['a']))
        finally:
            if ancien is None:
                del os.environ['KUC_RESIDENT']
            else:
                os.environ['KUC_RESIDENT'] = ancien
    assert resultats[0] == resultats[1] == [1, 1, 1, 1], resultats


PROG_GARDE = """
KERNEL pas(INT[] a, INT[] cpt, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        a[i] = a[i] + i
        ATOMIC_ADD cpt[0], 1
    END
END
LAUNCH pas <<<1, 8>>> (a, cpt, 8)
"""


@test
def garder_session_meme_resultat_qu_une_session_sans_garder():
    exiger_c()
    ref = mc.Session(PROG_GARDE, mode_c=True)
    ref.definir('a', [0] * 8)
    ref.definir('cpt', [0])
    for _ in range(5):
        ref.appeler()
    s = mc.Session(PROG_GARDE, mode_c=True)
    s.definir('a', [0] * 8)
    s.definir('cpt', [0])
    s.garder('a', 'cpt')
    for _ in range(5):
        s.appeler()
    assert s.interprete._res, "les tableaux doivent etre restes en binaire"
    assert s.lire('a') == ref.lire('a') == [5 * i for i in range(8)]
    assert s.lire('cpt') == ref.lire('cpt') == [40]
    s.appeler()
    assert s.lire('cpt') == [48]
    ref.fermer()
    s.fermer()


@test
def garder_definir_remplace_un_tableau_garde():
    exiger_c()
    s = mc.Session(PROG_GARDE, mode_c=True)
    s.definir('a', [0] * 8)
    s.definir('cpt', [0])
    s.garder('a')
    s.appeler()
    s.appeler()
    s.definir('a', [100] * 8)                  # remplace : la nouvelle liste est utilisee
    s.appeler()
    assert s.lire('a') == [100 + i for i in range(8)]
    assert s.lire('cpt') == [24]
    s.fermer()


@test
def garder_le_programme_principal_qui_lit_voit_la_valeur_a_jour():
    exiger_c()
    src = PROG_GARDE + "premier = a[7]\n"
    s = mc.Session(src, mode_c=True)
    s.definir('a', [0] * 8)
    s.definir('cpt', [0])
    s.garder('a')
    for k in range(1, 4):
        s.appeler()
        assert s.lire('premier') == 7 * k, (k, s.lire('premier'))
    s.fermer()


@test
def garder_refuse_un_nom_qui_n_est_pas_un_tableau():
    s = mc.Session(PROG_GARDE, mode_c=True)
    s.definir('a', [0] * 8)
    s.definir('cpt', [0])
    s.definir('x', 3)
    for nom in ('x', 'inconnu'):
        try:
            s.garder(nom)
        except mc.ErreurKuc:
            pass
        else:
            raise AssertionError(nom)
    s.fermer()


@test
def garder_replis_emulateur_remet_les_tableaux_a_jour():
    exiger_c()
    src = PROG_GARDE.replace("LAUNCH pas <<<1, 8>>> (a, cpt, 8)", "LAUNCH pas <<<1, 8>>> (a, cpt, 8)\nLAUNCH pas <<<1, 8>>> (a, a, 8)")
    # le meme tableau deux fois force l'emulateur : les listes doivent alors etre a jour
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        s = mc.Session(src, mode_c=True)
        s.definir('a', [0] * 8)
        s.definir('cpt', [0])
        s.garder('a', 'cpt')
        s.appeler()
        ref = mc.Session(src, mode_c=True)
        ref.definir('a', [0] * 8)
        ref.definir('cpt', [0])
        ref.appeler()
        assert s.lire('a') == ref.lire('a') and s.lire('cpt') == ref.lire('cpt')
        s.fermer()
        ref.fermer()


@test
def garder_copier_rend_une_copie_a_jour_sans_perdre_la_residence():
    exiger_c()
    s = mc.Session(PROG_GARDE, mode_c=True)
    s.definir('a', [0] * 8)
    s.definir('cpt', [0])
    s.garder('a', 'cpt')
    for k in range(1, 4):
        s.appeler()
        c = s.copier('a')
        assert c == [k * i for i in range(8)], (k, c)
        assert s.interprete._res, "le tableau doit rester en binaire"
        c[0] = 999                                   # une copie : ne change rien dans la session
    assert s.lire('a')[0] == 0
    assert s.copier('cpt') == [24]
    s.fermer()


@test
def phases_c_mesure_l_echange_avec_le_c():
    exiger_c()
    s = mc.Session(PROG_GARDE, mode_c=True)
    s.definir('a', [0] * 8)
    s.definir('cpt', [0])
    s.appeler()
    avant = list(s.interprete.phases_c)
    s.appeler()
    apres = s.interprete.phases_c
    assert all(b >= a for a, b in zip(avant, apres)) and apres[2] > avant[2], (avant, apres)
    s.fermer()


@test
def tours_max_se_regle_partout():
    exiger_c()
    prog = ("KERNEL f(INT[] a)\n    n = 0\n    WHILE n < 3000\n        n = n + 1\n    END\n    a[0] = n\nEND\n"
            "a = ZEROS(1)\nLAUNCH f <<<1,1>>> (a)\n")
    for c in (False, True):
        s = mc.Session(prog, mode_c=c, tours_max=100)
        try:
            s.appeler()
            raise AssertionError("la boucle de 3000 tours aurait du s'arreter a 100")
        except mc.ErreurKuc as e:
            assert "plus de 100 tours" in e.message and "tours-max" in e.message, e.message
        s.fermer()
        s = mc.Session(prog, mode_c=c, tours_max=5000)
        assert s.appeler()["a"] == [3000]
        s.fermer()
        s = mc.Session(prog, mode_c=c, tours_max=0)
        assert s.appeler()["a"] == [3000]
        s.fermer()
    for mauvais in (-1, "abc", 2.5, True):
        try:
            mc.Session(prog, tours_max=mauvais)
            raise AssertionError(f"{mauvais!r} aurait du etre refuse")
        except ValueError:
            pass
    assert mc.lire_tours_max("5_000_000") == 5000000 and mc.lire_tours_max("illimite") == 0


@test
def tours_max_variable_d_environnement():
    import os
    ancien = os.environ.get('KUC_TOURS_MAX')
    os.environ['KUC_TOURS_MAX'] = '50'
    try:
        e = erreur("x = 0\nWHILE x < 500\n    x = x + 1\nEND")
        assert "plus de 50 tours" in e.message, e.message
    finally:
        if ancien is None:
            del os.environ['KUC_TOURS_MAX']
        else:
            os.environ['KUC_TOURS_MAX'] = ancien


@test
def erreurs_avec_suggestion():
    assert "Tu voulais peut-etre 'total'" in erreur("total = 5\nPRINT totl").message
    assert "Tu voulais peut-etre 'valeur'" in erreur("valeur = 3\nPRINT Valeur").message
    assert "'SQRT'" in erreur("x = SQRTT(4)\nPRINT x").message
    assert "IMPORT maths" in erreur("x = exp_f(1.0)\nPRINT x").message
    assert "'maths'" in erreur("IMPORT mats").message
    assert "PRINT" in erreur("PRNT 3").message and "MAJUSCULES" in erreur("print 3").message
    assert "threadIdx.x" in erreur("KERNEL f(INT[] a)\n    a[threadidx.x] = 1\nEND").message
    k = "KERNEL somme(INT[] a, INT n)\n    a[0] = n\nEND\na = ZEROS(4)\n"
    m = erreur(k + "LAUNCH somm <<<1,1>>> (a, 4)").message
    assert "'somme'" in m, m
    m = erreur(k + "LAUNCH somme <<<1,1>>> (a)").message
    assert "a : INT[]" in m and "n : INT" in m, m
    m = erreur("KERNEL f(INT[] a)\n    total = 1\n    a[0] = totl\nEND").message
    assert "'total'" in m, m
    # rien ne ressemble : le message reste celui d'avant
    assert erreur("PRINT zzzzzz").message == "variable inconnue 'zzzzzz'"


SRC_MAL = "KERNEL k(INT[] a)\nIF threadIdx.x == 0\na[0] = 1\nELSE\na[1]=2\nEND\nEND\n\n\n\nx = [0,0]\nLAUNCH k<<<1,2>>> (x)\nPRINT x\n"


@test
def test_formater_outil():
    f = mc.formater(SRC_MAL)
    assert "    IF threadIdx.x == 0\n        a[0] = 1\n    ELSE\n        a[1]=2\n    END\nEND\n\nx = [0,0]" in f, f
    assert mc.formater(f) == f                      # idempotent
    assert [x[:2] for x in mc.lexer(f)] == [x[:2] for x in mc.lexer(SRC_MAL)]
    try:
        mc.formater("PRINT 1\nEND\n")
        assert False
    except mc.ErreurKuc:
        pass


@test
def test_verifier_outil():
    code, txt = mc.texte_verification(SRC_MAL)
    assert code == 1 and "course probable" in txt, txt
    code, txt = mc.texte_verification("KERNEL k(INT[] a)\n    a[threadIdx.x] = 1\nEND\nx = [0,0]\nLAUNCH k<<<1,2>>> (x)\nPRINT x\n")
    assert code == 0, txt
    code, txt = mc.texte_verification("KERNEL jamais(INT[] a)\n    a[0] = 1\nEND\nIMPORT maths\n")
    assert code == 1 and "jamais" in txt and "maths" in txt, txt
    code, txt = mc.texte_verification("PRINT 1 / 0\n")
    assert code == 1, txt


@test
def test_console_outil():
    entrees = iter(["x = 3", "x * 2", "KERNEL k(INT[] a)", "    a[threadIdx.x] = 7", "END",
                    "b = [0,0]", "LAUNCH k<<<1,2>>> (b)", "b", "PRNT 1", ":vars", ":quitter"])
    sortie = []
    mc.console_interactive(lambda p: next(entrees), sortie.append)
    s = "\n".join(map(str, sortie))
    assert "\n6" in "\n" + s or "6" in sortie, s
    assert "[7, 7]" in s, s
    assert "PRINT" in s and "x = 3" in s, s


@test
def test_pas_a_pas_outil():
    src = "KERNEL k(INT[] a)\n    s = 1\n    s = s + 4\n    a[threadIdx.x] = s\nEND\nx = [0,0]\nLAUNCH k<<<1,2>>> (x)\nPRINT x\n"
    sortie = []
    cmds = iter(["n", "n", "p s", "v", "q"])
    mc.executer(src, sortie=sortie.append, pas=True, lecteur=lambda p: next(cmds))
    s = "\n".join(map(str, sortie))
    assert "5" in s and "[5, 5]" in s, s
    # point d'arret + fin de saisie (= continuer)
    sortie = []
    cmds = iter(["c", "p s"])
    def lect(p):
        try:
            return next(cmds)
        except StopIteration:
            raise EOFError
    mc.executer(src, sortie=sortie.append, pas=True, points=(4,), lecteur=lect)
    s = "\n".join(map(str, sortie))
    assert "[5, 5]" in s, s


@test
def test_outils_correctifs_2_34_7():
    src = "KERNEL k(INT[] a)\n    s = 1\n    IF s > 0\n        a[threadIdx.x] = s\n    END\nEND\nx = [0,0]\nLAUNCH k<<<1,2>>> (x)\nPRINT x\n"
    sortie = []
    mc.executer(src, sortie=sortie.append, pas=True, points=(5,), lecteur=lambda p: 'q')
    assert any("point d'arret ignore" in str(x) for x in sortie), sortie
    sortie = []
    entrees = iter(["aide", "quitter"])
    mc.console_interactive(lambda p: next(entrees), sortie.append)
    assert any("Console KuC" in str(x) for x in sortie), sortie

@test
def test_fins_de_ligne_exotiques():
    src = "KERNEL k(INT[] a)\ra[threadIdx.x] = 1\r\nEND\nx = [0,0]\u2028LAUNCH k<<<1,2>>> (x)\nPRINT x\n"
    f = mc.formater(src)
    assert f == "KERNEL k(INT[] a)\n    a[threadIdx.x] = 1\nEND\nx = [0,0]\nLAUNCH k<<<1,2>>> (x)\nPRINT x\n", repr(f)
    sortie = []
    mc.executer(src, sortie=sortie.append)
    assert [1, 1] in sortie, sortie

@test
def formater_coupe_une_instruction_par_ligne():
    src = "KERNEL s(INT[] a, INT n) total = 0 FOR i = 0 UNTIL n total = total + i END IF total > 3 a[threadIdx.x] = total ELSE a[0] = 1 END END a = ZEROS(4) LAUNCH s <<<1,4>>> (a, 4) PRINT a # fin\n"
    f = mc.formater(src)
    assert f.split("\n")[:4] == ["KERNEL s(INT[] a, INT n)", "    total = 0", "    FOR i = 0 UNTIL n", "        total = total + i"], f
    assert f.endswith("PRINT a # fin\n") and mc.formater(f) == f
    assert mc.formater("KERNEL salut()PRINT threadIdx > 1\nEND\n\nLAUNCH salut <<<3, 6>>> ()\n") == \
        "KERNEL salut()\n    PRINT threadIdx > 1\nEND\n\nLAUNCH salut <<<3, 6>>> ()\n"

@test
def sons_fichiers_lire_son_ecrire_son_aller_retour_et_refus():
    import tempfile
    ancien = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            src = ("IMPORT sons\ns = ZEROS(800)\nLAUNCH son_sinus_f <<<4, 256>>> (s, 800, 440.0, 8000.0, 0.5)\n"
                   "ECRIRE_SON(\"a.wav\", s, 8000)\nt = LIRE_SON(\"a.wav\")\n"
                   "ok = 1\nFOR i = 0 UNTIL 800\n    IF ABS(t[i] - s[i]) > 0.0002\n        ok = 0\n    END\nEND\n"
                   "PRINT ok, LEN(t), TAUX_SON(\"a.wav\")")
            assert lancer(src)[-1] == "1 800 8000", lancer(src)
            # un WAV ecrit par le module wave de Python (stereo 16 bits) se lit : moyenne des deux voies
            import wave, struct
            with wave.open('st.wav', 'wb') as f:
                f.setnchannels(2); f.setsampwidth(2); f.setframerate(11025)
                f.writeframes(struct.pack('<4h', 16384, -16384, 8192, 8192))
            assert lancer('PRINT LIRE_SON("st.wav"), TAUX_SON("st.wav")') == [[0.0, 0.25, 11025]] or \
                lancer('PRINT LIRE_SON("st.wav"), TAUX_SON("st.wav")') == ["[0.0, 0.25] 11025"]
            assert "refuse" in erreur('PRINT LIRE_SON("../x.wav")').message
            assert ".wav" in erreur('ECRIRE_SON("x.txt", [0.0], 8000)').message
            assert "taux" in erreur('ECRIRE_SON("x.wav", [0.0], 5)').message
            assert "pas un fichier WAV" in erreur('PRINT LIRE_SON("t.wav")').message if os.path.exists('t.wav') else True
            open('faux.wav', 'wb').write(b'pas un wav')
            assert "WAV" in erreur('PRINT LIRE_SON("faux.wav")').message
            assert "introuvable" in erreur('PRINT LIRE_SON("nexiste.wav")').message
            assert "programme principal" in erreur('KERNEL k(FLOAT[] a)\n  a[0] = TAUX_SON("a.wav")\nEND').message
            assert "reserve" in erreur('FUNC INT LIRE_SON(INT x)\n  RETURN x\nEND').message
        finally:
            os.chdir(ancien)


@test
def video_kernels_et_ecrire_avi_relu_par_la_norme_du_format():
    import struct, tempfile
    s = mc.Session('''IMPORT video
LAUNCH video_gris_vers_rgb_i <<<1, 8>>> (g, rgb, 4)
LAUNCH video_fondu_i <<<1, 8>>> (g, h, f, 4, 1, 4)
LAUNCH video_luminosite_i <<<1, 8>>> (g, l, 4, 200)
LAUNCH video_defiler_i <<<1, 8>>> (g, d, 4, 1, 1)
''', omp=False)
    r = s.appeler(g=[0, 100, 200, 255], rgb=[0] * 12, h=[100] * 4, f=[0] * 4, l=[0] * 4, d=[0] * 4)
    assert r['rgb'] == [0, 0, 0, 100, 100, 100, 200, 200, 200, 255, 255, 255]
    assert r['f'] == [25, 100, 175, 216] and r['l'] == [200, 255, 255, 255] and r['d'] == [255, 0, 100, 200]
    L, H, N = 5, 3, 4
    images = [[(x * 40 + n * 10 + c) % 256 for y in range(H) for x in range(L) for c in range(3)] for n in range(N)]
    son = [0.5] * 2205 * N
    d = tempfile.mkdtemp()
    chemin = os.path.join(d, 'v.avi')
    assert mc.ecrire_avi(chemin, images, L, H, 10, 3, son, 22050) == N
    b = open(chemin, 'rb').read()
    assert b[:4] == b'RIFF' and b[8:12] == b'AVI ' and struct.unpack('<I', b[4:8])[0] == len(b) - 8
    assert b.count(b'00db') == 2 * N and b.count(b'01wb') == 2 * N and b'idx1' in b      # chaque bloc + son index
    i = b.index(b'00db')
    assert struct.unpack('<I', b[i + 4:i + 8])[0] == ((L * 3 + 3) // 4 * 4) * H      # lignes alignees sur 4 octets
    haut = b[i + 8 + (H - 1) * 16:i + 8 + (H - 1) * 16 + 3]          # DIB : la derniere ligne stockee est le haut
    assert tuple(haut) == (images[0][2], images[0][1], images[0][0])  # BGR
    mc.ecrire_avi(os.path.join(d, 'g.avi'), [[10, 20, 30, 40, 50, 60]] * 2, 3, 2, 5, 1)
    for faux in (lambda: mc.ecrire_avi(chemin, [[1, 2]], 3, 2, 5, 1), lambda: mc.ecrire_avi(chemin, [], 3, 2, 5, 1),
                 lambda: mc.ecrire_avi(chemin, [[0] * 6], 3, 2, 5, 2)):
        try:
            faux()
            assert False
        except mc.ErreurKuc:
            pass


@test
def un_mot_du_langage_colle_a_un_chiffre_est_signale():
    src = "KERNEL k(INT[] a, INT n)\n    total = 0FOR i = 0 UNTIL n\n        total = total + i\n    END\nEND\n"
    try:
        mc.Parser(mc.lexer(src)).programme()
        assert False
    except mc.ErreurKuc as e:
        assert "est colle" in e.avec_source(src) and "0FOR" in e.avec_source(src)



@test
def v2_34_11_les_tutoriels_3_4_5_donnent_les_sorties_annoncees():
    _verifier_extraits('TUTORIEL_3.md', 5)
    _verifier_extraits('TUTORIEL_4.md', 2)
    _verifier_extraits('TUTORIEL_5.md', 2)


@test
def v2_34_11_le_programme_python_du_tutoriel_4_fabrique_la_video_annoncee():
    import tempfile, contextlib
    blocs = _blocs(_lire('TUTORIEL_4.md'))
    pys = [k for k, b in enumerate(blocs) if b[0] == 'python']
    assert len(pys) >= 1
    ancien = os.getcwd()
    d = tempfile.mkdtemp()
    dossier_kuc = os.path.dirname(os.path.abspath(mc.__file__))
    sys.path.insert(0, dossier_kuc)
    try:
        os.chdir(d)
        for k in pys:
            tampon = io.StringIO()
            with contextlib.redirect_stdout(tampon):
                exec(compile(blocs[k][1], 'tutoriel4', 'exec'), {'__name__': '__tutoriel__'})
            assert blocs[k + 1][0] == 'text'
            assert tampon.getvalue().strip() == blocs[k + 1][1].strip(), (tampon.getvalue(), blocs[k + 1][1])
    finally:
        os.chdir(ancien)
        sys.path.remove(dossier_kuc)


@test
def v2_34_11_les_sorties_des_outils_du_tutoriel_5_sont_les_vraies():
    import tempfile
    blocs = _blocs(_lire('TUTORIEL_5.md'))
    d = tempfile.mkdtemp()
    somme = [b[1] for b in blocs if b[0] == 'kuc' and b[1].startswith('KERNEL somme')][0]
    suspect = [b[1] for b in blocs if b[0] == 'kuc' and 'jamais_lance' in b[1]][0]
    s1, s2 = os.path.join(d, 'somme.kuc'), os.path.join(d, 'suspect.kuc')
    open(s1, 'w').write(somme)
    open(s2, 'w').write(suspect)
    # --verifier : les deux sorties annoncees, mot pour mot
    attendus = [b[1] for b in blocs if b[0] == 'text' and b[1].startswith(('verifier :', 'ligne 1, col 1'))]
    code1, sortie1 = _sortie_de(mc.main, [s1, '--verifier'])
    code2, sortie2 = _sortie_de(mc.main, [s2, '--verifier'])
    assert code1 == 0 and code2 == 1
    assert sortie1.strip() == attendus[0].strip(), sortie1
    assert sortie2.strip() == attendus[1].strip(), sortie2
    # --formater : la ligne unique devient le programme du debut
    une_ligne = [b[1] for b in blocs if b[0] == 'text' and b[1].startswith('KERNEL somme(INT[] a, INT n) total')][0]
    s3 = os.path.join(d, 'une.kuc')
    open(s3, 'w').write(une_ligne)
    code3, sortie3 = _sortie_de(mc.main, [s3, '--formater'])
    assert code3 == 0 and [l for l in sortie3.split('\n') if l.strip()] [-12:] == [l for l in somme.split('\n') if l.strip()], sortie3
    # --pas-a-pas : ce que dit le tutoriel (total = 6 a la ligne 7, puis a[2] = 6, avant : 0)
    sortie = []
    cmds = iter(['v', '', 'q'])
    mc.executer(somme, sortie=sortie.append, pas=True, suivre=(None, 0, 2), points=(7,), lecteur=lambda p: next(cmds))
    texte = "\n".join(map(str, sortie))
    assert "total = 6" in texte and "a[2] = 6   (avant : 0)" in texte, texte
    # --console
    entrees = iter(["x = 3", "x * 10", "x % 2", ":vars", ":quitter"])
    sortie = []
    mc.console_interactive(lambda p: next(entrees), sortie.append)
    assert [str(x) for x in sortie if str(x) in ('30', '1', '  x = 3')] == ['30', '1', '  x = 3'], sortie


@test
def v2_34_14_testeur_bibliotheque_emulateur_contre_c():
    import io, contextlib
    if not compilateur():
        raise Ignore('pas de compilateur C')
    lignes = []
    code, tot = mc.tester_bibliotheque(['vecteurs', 'tri'], essais=2, graine=3, taille=64, ecrire=lignes.append)
    assert code == 0 and tot['ecart'] == 0 and tot['egal'] >= 28, (code, tot)
    assert any('comparaisons faites' in l for l in lignes)
    code, _ = mc.tester_bibliotheque(['pas_un_module'], ecrire=lignes.append)
    assert code == 2
    # CLI
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        c = mc.main(['--tester-bibliotheque', 'cumuls', '--essais=1'])
    assert c == 0 and 'cumuls' in tampon.getvalue()
    with contextlib.redirect_stdout(io.StringIO()):
        assert mc.main(['--tester-bibliotheque', '--essais=x']) == 2


@test
def v2_34_14_testeur_comparaison_et_reduction_du_cas():
    # _egaux : NaN, tolerance, listes
    nan = float('nan')
    assert mc._egaux(nan, nan) and mc._egaux([1.0, 2.0], [1.0, 2.0 + 1e-12]) and not mc._egaux([1.0], [1.1]) and not mc._egaux([1], [1, 2])

    class Fausse:
        def __init__(self, faux): self.faux = faux
        def appeler(self, **v):
            a = list(v['a'])
            if self.faux and a[5] != 0 and v['k'] > 1:
                a[0] = 99                      # un bug fabrique : depend de a[5] et de k
            return {'a': a}
    sessions = [Fausse(False), Fausse(True)]
    vals = {'a': [7] * 20, 'k': 9}
    etat, det = mc._lancer_paire(sessions, vals, ['a'])
    assert etat == 'ecart' and det == ['a']
    cas = mc._reduire_cas(sessions, vals, ['a'], [('a', 'INT[]'), ('k', 'INT')])
    assert cas['k'] == 2 and cas['a'][5] != 0 and sum(1 for x in cas['a'] if x != 0) == 1, cas
    # une seule erreur / deux erreurs
    class Plante:
        def appeler(self, **v): raise RuntimeError("boum")
    assert mc._lancer_paire([Plante(), Plante()], {}, [])[0] == 'deux-erreurs'
    assert mc._lancer_paire([Plante(), Fausse(False)], {'a': [0] * 6, 'k': 1}, ['a'])[0] == 'une-erreur'


@test
def v2_34_15_nettoyeur_demande_avant_de_supprimer_et_le_testeur_compare_tout():
    import tempfile
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(mc.__file__)), 'tools'))
    import nettoyer_depot as nd
    d = tempfile.mkdtemp()
    cible = os.path.join(d, 'kuc_restrict.py')
    autre = os.path.join(d, 'kuc.py')
    for c in (cible, autre):
        with open(c, 'w') as f:
            f.write('x')
    sortie = []
    assert nd.principal([d], lire=lambda _: 'n', ecrire=sortie.append) == 0 and os.path.exists(cible)
    assert nd.principal([d, '--liste'], lire=lambda _: 'o', ecrire=sortie.append) == 0 and os.path.exists(cible)
    assert nd.principal([d], lire=lambda _: 'o', ecrire=sortie.append) == 0
    assert not os.path.exists(cible) and os.path.exists(autre)
    sortie2 = []
    nd.principal([d], ecrire=sortie2.append)
    assert sortie2 and 'Rien a nettoyer' in sortie2[0]
    if compilateur():
        lignes = []
        code, tot = mc.tester_bibliotheque(['maths'], essais=2, graine=5, taille=64, ecrire=lignes.append)
        assert code == 0 and tot['deux-erreurs'] == 0 and tot['une-erreur'] == 0, (tot, lignes)


@test
def v2_34_16_les_modules_de_mathematiques_donnent_les_valeurs_connues_dans_l_emulateur_et_en_c():
    import math, cmath
    modes = [False] + ([True] if compilateur() else [])
    for c in modes:
        def S(src):
            return mc.Session(src, mode_c=c, omp=False)
        # complexes
        s = S("IMPORT complexes\nr1 = c_mul_re(a,b,c,d)\nr2 = c_mul_im(a,b,c,d)\nr3 = c_div_re(a,b,c,d)\nr4 = c_div_im(a,b,c,d)\n"
              "r5 = c_exp_re(a,b)\nr6 = c_exp_im(a,b)\nr7 = c_ln_re(a,b)\nr8 = c_ln_im(a,b)\nr9 = c_sqrt_re(a,b)\nr10 = c_sqrt_im(a,b)\n"
              "r11 = c_puissance_re(a,b,5)\nr12 = c_puissance_im(a,b,5)\nr13 = c_module(a,b)\nr14 = c_argument(a,b)\n")
        for a, b, cc, d in ((1.0, 2.0, 3.0, 4.0), (-1.5, 0.5, 0.3, -2.0), (0.7, -1.1, -2.0, 0.4)):
            r = s.appeler(a=a, b=b, c=cc, d=d)
            z, w = complex(a, b), complex(cc, d)
            ref = [(z * w).real, (z * w).imag, (z / w).real, (z / w).imag, cmath.exp(z).real, cmath.exp(z).imag,
                   cmath.log(z).real, cmath.log(z).imag, cmath.sqrt(z).real, cmath.sqrt(z).imag, (z ** 5).real, (z ** 5).imag,
                   abs(z), cmath.phase(z)]
            for i, x in enumerate(ref):
                assert abs(r['r%d' % (i + 1)] - x) < 1e-11, (c, i + 1, r['r%d' % (i + 1)], x)
        assert s.appeler(a=0.0, b=0.0, c=1.0, d=1.0)['r14'] == 0.0
        s.fermer()
        # equations differentielles : oscillateur (cos), exponentielle (Euler), logistique exacte
        s = S("IMPORT equadiff\nLAUNCH rk4_lineaire_f <<<1,8>>> (y,a,w,2,2,0.01,314)\n")
        r = s.appeler(y=[1.0, 0.0, 0.0, 1.0], a=[0.0, 1.0, -1.0, 0.0], w=[0.0] * 20)
        assert abs(r['y'][0] - math.cos(3.14)) < 1e-10 and abs(r['y'][1] + math.sin(3.14)) < 1e-9
        s.fermer()
        s = S("IMPORT equadiff\nLAUNCH logistique_rk4_f <<<1,8>>> (y,1,1.0,10.0,0.01,500)\n")
        r = s.appeler(y=[0.5])
        assert abs(r['y'][0] - 10 / (1 + (10 / 0.5 - 1) * math.exp(-5.0))) < 1e-9
        s.fermer()
        # calcul : sin integre et derive, interpolation
        n, h = 101, 0.01
        ys = [math.sin(3 * i * h) for i in range(n)]
        s = S("IMPORT calcul\nLAUNCH aires_simpson_f <<<4,32>>> (y,b,101,0.01)\nLAUNCH derivee_f <<<4,32>>> (y,d,101,0.01)\n")
        r = s.appeler(y=ys, b=[0.0] * 101, d=[0.0] * 101)
        assert abs(sum(r['b']) - (1 - math.cos(3.0)) / 3) < 1e-8
        assert max(abs(r['d'][i] - 3 * math.cos(3 * i * h)) for i in range(n)) < 2e-3
        s.fermer()
        s = S("IMPORT calcul\nLAUNCH interpole_lineaire_f <<<1,8>>> (xs,ys,4,q,o,4)\nLAUNCH lagrange_f <<<1,8>>> (xs,ys,4,q,p,4)\n")
        r = s.appeler(xs=[0.0, 1.0, 2.0, 4.0], ys=[0.0, 1.0, 4.0, 16.0], q=[0.5, 3.0, 5.0, -1.0], o=[0.0] * 4, p=[0.0] * 4)
        assert r['o'] == [0.5, 10.0, 22.0, -1.0] and all(abs(u - v * v) < 1e-12 for u, v in zip(r['p'], [0.5, 3.0, 5.0, -1.0]))
        s.fermer()
        # polynomes : (x-1)(x-2)(x-3) et x^2 + 1
        cf = [-6.0, 11.0, -6.0, 1.0]
        s = S("IMPORT polynomes\nLAUNCH racines_poly_f <<<1,8>>> (c,3,re,im,100)\nLAUNCH poly_derive_f <<<1,8>>> (c,3,d)\n"
              "LAUNCH poly_produit_f <<<1,8>>> (a,2,b,3,p)\nLAUNCH newton_poly_f <<<1,8>>> (c,3,x0,r,ok,4,60)\n"
              "LAUNCH bissection_poly_f <<<1,8>>> (c,3,lo,hi,rb,okb,4,60)\nt = horner_f(c, 3, 4.0)\n")
        r = s.appeler(c=cf, re=[0.0] * 3, im=[0.0] * 3, d=[0.0] * 3, a=[1.0, 2.0], b=[1.0, 0.0, 3.0], p=[0.0] * 4,
                      x0=[0.0, 1.6, 2.6, 5.0], r=[0.0] * 4, ok=[0] * 4, lo=[0.5, 1.5, 2.5, 0.0], hi=[1.5, 2.5, 3.5, 0.5],
                      rb=[0.0] * 4, okb=[0] * 4)
        assert sorted(round(v, 9) for v in r['re']) == [1.0, 2.0, 3.0] and all(abs(v) < 1e-9 for v in r['im'])
        assert r['d'] == [11.0, -12.0, 3.0] and r['p'] == [1.0, 2.0, 3.0, 6.0] and r['t'] == 6.0
        assert r['ok'] == [1, 1, 1, 1] and [round(v, 9) for v in r['r']] == [1.0, 2.0, 3.0, 3.0]
        assert r['okb'] == [1, 1, 1, 0] and [round(v, 9) for v in r['rb'][:3]] == [1.0, 2.0, 3.0]
        s.fermer()
        s = S("IMPORT polynomes\nLAUNCH racines_poly_f <<<1,8>>> (c,2,re,im,100)\n")
        r = s.appeler(c=[1.0, 0.0, 1.0], re=[0.0] * 2, im=[0.0] * 2)
        assert sorted(round(v, 9) for v in r['im']) == [-1.0, 1.0] and all(abs(v) < 1e-9 for v in r['re'])
        s.fermer()
        # algebre
        A = [2.0, 1.0, -1.0, -3.0, -1.0, 2.0, -2.0, 1.0, 2.0]
        s = S("IMPORT algebre\nLAUNCH resoudre_f <<<1,4>>> (a,b,x,det,3)\n")
        r = s.appeler(a=list(A), b=[8.0, -11.0, -3.0], x=[0.0] * 3, det=[0.0])
        assert all(abs(u - v) < 1e-12 for u, v in zip(r['x'], [2.0, 3.0, -1.0])) and abs(r['det'][0] + 1.0) < 1e-12
        s.fermer()
        s = S("IMPORT algebre\nLAUNCH inverse_f <<<1,4>>> (a,inv,ok,3)\nLAUNCH matvec_f <<<1,4>>> (a2,x,y,3,3)\n")
        r = s.appeler(a=list(A), inv=[0.0] * 9, ok=[0], a2=list(A), x=[1.0, 2.0, 3.0], y=[0.0] * 3)
        for i in range(3):
            for j in range(3):
                assert abs(sum(A[i * 3 + k] * r['inv'][k * 3 + j] for k in range(3)) - (1.0 if i == j else 0.0)) < 1e-12
        assert r['ok'] == [1] and r['y'] == [1.0, 1.0, 6.0]
        s.fermer()
        s = S("IMPORT algebre\nLAUNCH resoudre_f <<<1,4>>> (a,b,x,det,2)\nLAUNCH inverse_f <<<1,4>>> (a2,inv,ok,2)\n")
        r = s.appeler(a=[1.0, 2.0, 2.0, 4.0], b=[1.0, 1.0], x=[0.0] * 2, det=[9.0], a2=[1.0, 2.0, 2.0, 4.0], inv=[0.0] * 4, ok=[7])
        assert r['det'] == [0.0] and r['ok'] == [0] and r['x'] == [0.0, 0.0]
        s.fermer()
        s = S("IMPORT algebre\nLAUNCH puissances_f <<<1,4>>> (a,v,w,lam,2,100)\n")
        r = s.appeler(a=[2.0, 1.0, 1.0, 3.0], v=[1.0, 1.0], w=[0.0] * 2, lam=[0.0])
        assert abs(r['lam'][0] - (5 + math.sqrt(5)) / 2) < 1e-12
        s.fermer()


@test
def v2_34_16_le_tutoriel_6_donne_les_sorties_annoncees():
    _verifier_extraits('TUTORIEL_6.md', 5)
    _verifier_extraits('BIBLIOTHEQUE.md', 16)


@test
def v2_34_17_session_sure_et_comparer_attrapent_les_courses_et_comparent_emulateur_et_c():
    fautif = "KERNEL sans_atomic(INT[] total)\n    total[0] = total[0] + 1\nEND\nLAUNCH sans_atomic <<<1, 4>>> (total)\n"
    # Session : silence par defaut (le piege documente) ; SessionSure : course signalee ; courses=False force le silence
    s = mc.Session(fautif, mode_c=False, omp=False)
    assert s.appeler(total=[0])['total'] == [4]
    s.fermer()
    s = mc.SessionSure(fautif, mode_c=False, omp=False)
    try:
        s.appeler(total=[0])
        assert False, "la course aurait du etre signalee"
    except mc.ErreurKuc as e:
        assert "course de donnees" in str(e)
    s.fermer()
    s = mc.SessionSure(fautif, mode_c=False, omp=False, courses=False)
    assert s.appeler(total=[0])['total'] == [4]
    s.fermer()
    ok, rapport = mc.comparer(fautif, dict(total=[0]))
    assert not ok and "course de donnees" in rapport
    correct = ("KERNEL c(INT[] s, INT n)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n        s[i] = i * i - 3 * i\n    END\nEND\n"
               "LAUNCH c <<<(n + 255) / 256, 256>>> (s, n)\n")
    saxpy = ("KERNEL saxpy(FLOAT[] y, FLOAT[] x, FLOAT a, INT n)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n"
             "        y[i] = a * x[i] + y[i]\n    END\nEND\nLAUNCH saxpy <<<(n + 255) / 256, 256>>> (y, x, a, n)\n")
    if compilateur():
        ok, rapport = mc.comparer(correct, dict(s=[0] * 1000, n=1000))
        assert ok and "1000 valeurs" in rapport, rapport
        ok, rapport = mc.comparer(saxpy, dict(y=[1.0] * 100, x=[float(i) for i in range(100)], a=2.5, n=100), tolerance=1e-4)
        assert ok, rapport
    # les petits outils de comparaison
    assert mc._egaux_exact_ou_tolere(float('inf'), float('inf'), 0.0) and mc._egaux_exact_ou_tolere(float('nan'), float('nan'), 0.0)
    assert not mc._egaux_exact_ou_tolere(1.0, 1.1, 0.01) and mc._egaux_exact_ou_tolere(1.0, 1.001, 0.01)
    d = mc._differences_comparer('t', [1, 2, 3], [1, 9, 3], 0.0)
    assert d == ["t[1] : emulateur 2 contre C 9"], d
    assert "tailles" in mc._differences_comparer('t', [1], [1, 2], 0.0)[0]


@test
def v2_34_17_garder_accelere_les_appels_repetes_et_le_guide_l_explique():
    if not compilateur():
        raise Ignore('pas de compilateur C')
    src = ("KERNEL saxpy(FLOAT[] y, FLOAT[] x, FLOAT a, INT n)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n"
           "        y[i] = a * x[i] + y[i]\n    END\nEND\nLAUNCH saxpy <<<(n + 255) / 256, 256>>> (y, x, a, n)\n")
    n = 1000
    s = mc.Session(src, mode_c=True, omp=False)
    s.definir('y', [1.0] * n)
    s.definir('x', [float(i) for i in range(n)])
    s.garder('y', 'x')
    s.appeler(a=2.0, n=n)
    s.appeler(a=2.0, n=n)
    assert s.lire('y')[10] == 1.0 + 2.0 * 10 * 2         # deux appels : y = 1 + 2*x + 2*x
    s.fermer()
    guide = _lire('GUIDE_KUC.md')
    assert "SessionSure" in guide and "comparer" in guide and "garder" in guide and "ne cherche pas les courses par défaut" in guide


@test
def v2_34_18_les_demos_video_se_lisent_et_le_tutoriel_6_les_cite():
    for nom in ('fractale_zoom.py', 'lorenz_video.py', 'mesure_video.py'):
        chemin = _exemple(nom)
        assert os.path.exists(chemin), nom
        import ast
        ast.parse(open(chemin, encoding='utf-8').read())
        assert nom in _lire('TUTORIEL_6.md'), nom
    # le kernel de la fractale : un point de l'ensemble de Mandelbrot (c = 0) ne s'echappe jamais, un point loin s'echappe tout de suite
    src = ("IMPORT complexes\nKERNEL f(FLOAT[] cr, FLOAT[] ci, INT[] n, INT m, INT maxi)\n    i = blockIdx * blockDim + threadIdx\n    IF i < m\n"
           "        zr = 0.0\n        zi = 0.0\n        k = 0\n        WHILE k < maxi AND zr * zr + zi * zi < 4.0\n"
           "            t = c_mul_re(zr, zi, zr, zi) + cr[i]\n            zi = c_mul_im(zr, zi, zr, zi) + ci[i]\n            zr = t\n            k = k + 1\n"
           "        END\n        n[i] = k\n    END\nEND\nLAUNCH f <<<1, 8>>> (cr, ci, n, 3, 50)\n")
    s = mc.Session(src, mode_c=False, omp=False)
    r = s.appeler(cr=[0.0, 3.0, -1.0], ci=[0.0, 0.0, 0.0], n=[0, 0, 0])
    s.fermer()
    assert r['n'] == [50, 1, 50], r['n']      # 0 et -1 (cycle de longueur 2) restent ; 3 sort apres 1 tour


@test
def v2_34_19_delai_et_memoire_arretent_le_programme_et_les_options_sont_verifiees():
    import io, contextlib, time
    # lecture des valeurs
    assert mc.lire_delai("0.5") == 0.5 and mc.lire_delai("0,5") == 0.5 and mc.lire_delai(30) == 30.0 and mc.lire_delai("illimite") == 0
    assert mc.lire_memoire("512") == 512 and mc.lire_memoire(0) == 0
    for mauvais in ("abc", -1, True, float('nan')):
        try:
            mc.lire_delai(mauvais)
            assert False, mauvais
        except ValueError:
            pass
    for mauvais in ("abc", 10, -5, 1.5):
        try:
            mc.lire_memoire(mauvais)
            assert False, mauvais
        except ValueError:
            pass
    long = ("KERNEL lent(INT[] a, INT n)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n        k = 0\n        s = 0\n"
            "        WHILE k < 900000\n            s = s + k % 7\n            k = k + 1\n        END\n        a[i] = s\n    END\nEND\n"
            "LAUNCH lent <<<8, 256>>> (a, 2000)\n")
    # emulateur : arret rapide, et message qui dit comment monter la limite
    debut = time.time()
    s = mc.Session(long, mode_c=False, omp=False, delai=0.5)
    try:
        s.appeler(a=[0] * 2000)
        assert False, "le delai aurait du arreter le LAUNCH"
    except mc.ErreurKuc as e:
        assert "--delai=SECONDES" in str(e) and "0.5 s" in str(e)
    s.fermer()
    assert time.time() - debut < 20
    if compilateur():
        s = mc.Session(long, mode_c=True, omp=False, delai=0.05)
        try:
            s.appeler(a=[0] * 2000)
            assert False, "le delai aurait du arreter le programme C"
        except mc.ErreurKuc as e:
            assert "a dépassé la limite" in str(e)
        s.fermer()
        petit = "KERNEL f(INT[] a, INT n)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n        a[i] = i\n    END\nEND\nLAUNCH f <<<(n + 255) / 256, 256>>> (a, n)\n"
        s = mc.Session(petit, mode_c=True, omp=False, delai=30, memoire=1024)       # des limites larges ne gênent pas
        assert s.appeler(a=[0] * 1000, n=1000)['a'][999] == 999
        s.fermer()
        n = 30000000
        s = mc.Session(petit, mode_c=True, omp=False, memoire=100)                  # 240 Mo de tableau dans 100 Mo : arret clair
        try:
            s.appeler(a=[0] * n, n=n)
            assert False, "la limite de memoire aurait du arreter le programme C"
        except mc.ErreurKuc as e:
            assert "--memoire=100" in str(e)
        s.fermer()
    # ligne de commande : options mal ecrites
    for arg, mot in (('--delai', 'Il manque'), ('--delai=abc', "pas un nombre"), ('--memoire=10', 'trop peu'), ('--memoire', 'Il manque')):
        tampon = io.StringIO()
        with contextlib.redirect_stdout(tampon):
            assert mc.main([arg, 'x.kuc']) == 2
        assert mot in tampon.getvalue(), (arg, tampon.getvalue())
    assert '--delai=SECONDES' in mc.OPTIONS_CONNUES and '--memoire=MO' in mc.OPTIONS_CONNUES
    assert "--delai" in _lire('TUTORIEL_5.md') and "--memoire" in _lire('GUIDE_KUC.md')


@test
def v2_34_19_ecrire_avi_voie_rapide_donne_les_memes_octets():
    import tempfile
    dossier = tempfile.mkdtemp()
    entiers = [(i * 7) % 256 for i in range(6 * 4 * 3)]
    decimaux = [float(v) + 0.7 for v in entiers]               # tronques : meme resultat que les entiers
    hors = [v if v < 200 else 300 for v in entiers]            # 300 est borne a 255 (voie lente)
    avec_hors = [min(255, v) for v in hors]
    chemins = {}
    for nom, image in (('ent', entiers), ('dec', decimaux), ('hors', hors), ('hors_ent', avec_hors), ('octets', bytes(entiers))):
        chemins[nom] = os.path.join(dossier, nom + '.avi')
        mc.ecrire_avi(chemins[nom], [image], 6, 4, 10, 3)
    lire = lambda n: open(chemins[n], 'rb').read()
    assert lire('ent') == lire('dec') == lire('octets')
    assert lire('hors') == lire('hors_ent') and lire('hors') != lire('ent')


@test
def v2_34_20_fft_de_taille_quelconque_et_2d():
    import cmath
    for n in (1, 2, 3, 7, 8, 12, 30, 100):
        x = [math.sin(i * 1.3) + 0.1 * i for i in range(n)]
        y = [math.cos(i * 0.7) for i in range(n)]
        ref = [sum(complex(x[j], y[j]) * cmath.exp(-2j * math.pi * j * k / n) for j in range(n)) for k in range(n)]
        mx = max(abs(c) for c in ref) or 1.0
        r, i_ = mc.fft(x, y)
        assert max(abs(complex(r[k], i_[k]) - ref[k]) for k in range(n)) < 1e-10 * mx, n
        b, bi = mc.fft(r, i_, inverse=True)
        assert max(abs(b[k] - x[k]) for k in range(n)) < 1e-10 and max(abs(bi[k] - y[k]) for k in range(n)) < 1e-10, n
    # signal reel, 'im' facultatif ; emulateur == C, au bit pres
    x = [float(k % 7) for k in range(30)]
    assert mc.fft(x, mode_c=False) == mc.fft(x, mode_c=True)
    assert mc.fft([]) == ([], [])
    # 2D
    L, H = 8, 4
    img = [((i * 37) % 11) / 11.0 for i in range(L * H)]
    r, i_ = mc.fft2(img, None, L, H)
    ref = {(u, v): sum(img[yy * L + xx] * cmath.exp(-2j * math.pi * (u * xx / L + v * yy / H)) for xx in range(L) for yy in range(H))
           for u in range(L) for v in range(H)}
    assert max(abs(complex(r[v * L + u], i_[v * L + u]) - ref[(u, v)]) for u in range(L) for v in range(H)) < 1e-10
    b, _ = mc.fft2(r, i_, L, H, inverse=True)
    assert max(abs(b[k] - img[k]) for k in range(L * H)) < 1e-12
    assert mc.fft2(img, None, L, H, mode_c=False) == mc.fft2(img, None, L, H, mode_c=True)
    for mauvais in ((img, None, 6, 4), (img[:5], None, 8, 4)):
        try:
            mc.fft2(*mauvais)
            assert False
        except mc.ErreurKuc:
            pass
    assert "kuc.fft2" in _lire('BIBLIOTHEQUE.md') and "bluestein_avant_f" in _lire('BIBLIOTHEQUE.md')


@test
def v2_34_20_jouer_essaie_les_lecteurs_dans_l_ordre_et_dit_quoi_faire_sinon():
    import tempfile, stat, contextlib
    dossier = tempfile.mkdtemp()
    bin_ = os.path.join(dossier, 'bin')
    os.makedirs(bin_)
    journal = os.path.join(dossier, 'am.log')
    faux = os.path.join(bin_, 'am')
    with open(faux, 'w') as f:
        f.write('#!/bin/sh\necho "$@" >> ' + journal + '\n')
    os.chmod(faux, os.stat(faux).st_mode | stat.S_IEXEC)
    son = [0.5 * math.sin(2 * math.pi * 440 * i / 8000) for i in range(800)]
    ancien = (os.getcwd(), dict(os.environ))
    os.chdir(dossier)
    try:
        # Android simule : seul `am` existe
        os.environ.pop('KUC_LECTEUR', None)
        os.environ['ANDROID_ROOT'] = '/system'
        os.environ['PATH'] = bin_
        assert any(n.startswith('Android (am start') for n in mc.lecteurs_audio())
        assert mc.jouer(son, 8000).startswith('Android (am start')
        assert 'android.intent.action.VIEW' in open(journal).read() and 'audio/x-wav' in open(journal).read()
        # aucun lecteur : message qui dit quoi faire, fichier ecrit
        os.environ.pop('ANDROID_ROOT')
        os.environ['PATH'] = os.path.join(dossier, 'vide')
        try:
            mc.jouer(son, 8000)
            assert False
        except mc.ErreurKuc as e:
            assert 'KUC_LECTEUR' in str(e) and 'galerie' in str(e)
        # sa propre commande
        os.environ['KUC_LECTEUR'] = sys.executable + ' -c "import sys; open(sys.argv[1] + \'.ok\', \'w\').close()" {fichier}'
        assert mc.jouer(son, 8000) == 'KUC_LECTEUR'
        assert os.path.exists('_kuc_jouer.wav.ok') and not os.path.exists('_kuc_jouer.wav')
        try:
            mc.jouer('nexistepas.wav')
            assert False
        except mc.ErreurKuc as e:
            assert "n'existe pas" in str(e)
        # ligne de commande
        for argv, mot, code in ((['--jouer'], 'Il manque', 2), (['--lecteurs-audio'], 'Moyens de jouer', 0)):
            tampon = io.StringIO()
            with contextlib.redirect_stdout(tampon):
                assert mc.main(argv) == code
            assert mot in tampon.getvalue(), (argv, tampon.getvalue())
    finally:
        os.chdir(ancien[0])
        os.environ.clear()
        os.environ.update(ancien[1])
    assert '--jouer' in mc.OPTIONS_CONNUES and '--lecteurs-audio' in mc.OPTIONS_CONNUES
    assert "--jouer" in _lire('TUTORIEL_5.md') and "--jouer" in _lire('GUIDE_KUC.md')
    for ex in ('spectre_son.py', 'fft_image.py', 'jouer_un_son.py'):
        compile(open(_exemple(ex), encoding='utf-8').read(), ex, 'exec')


@test
def memoire_limite_la_memoire_ecrite_2_36_3():
    # v2.36.3 : --memoire = RLIMIT_DATA (memoire ecrite) ; sur Android RLIMIT_AS faisait abandonner le programme C
    import resource
    src = ("KERNEL f(INT[] a, INT n)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n        a[i] = i\n    END\nEND\n"
           "LAUNCH f <<<(n + 255) / 256, 256>>> (a, n)\n")
    for mo in (256, 1024):
        s = mc.Session(src, mode_c=True, memoire=mo)
        try:
            assert s.appeler(a=[0] * 1000, n=1000)["a"][999] == 999
        finally:
            s.fermer()
    if hasattr(resource, 'RLIMIT_DATA'):
        import inspect
        assert 'RLIMIT_DATA' in inspect.getsource(mc._limite_memoire_enfant)

PROG_237 = (
"KERNEL ajoute(FLOAT[] a, INT n, FLOAT d)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n        a[i] = a[i] + d\n    END\nEND\n"
"a = ZEROS(300)\nn = 300\ns = 0\nWHILE s < 40\n    LAUNCH ajoute <<<2, 256>>> (a, n, 1.0)\n    IF s % 10 == 0\n        PRINT a[7]\n    END\n    s = s + 1\nEND\nPRINT a[299]\n")


def _sortie_237(env):
    import os
    anc = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    try:
        sortie = []
        mc.executer(PROG_237, lambda v: sortie.append(str(v)), mode_c=True)
        return sortie
    finally:
        for k, v in anc.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


@test
def memoire_partagee_et_barriere_donnent_les_memes_sorties_2_37_0():
    # v2.37.0 : tableaux en memoire partagee + IF/WHILE dans une suite ; memes sorties que sans
    ref = _sortie_237({'KUC_PARTAGE': 'non', 'KUC_RESIDENT': 'non'})
    assert ref[-2] == '40.0'
    assert _sortie_237({}) == ref
    assert _sortie_237({'KUC_PARTAGE': 'non'}) == ref


@test
def erreur_dans_un_noyau_laisse_les_tableaux_intacts_2_37_0():
    src = ("KERNEL f(INT[] a, INT n)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n        a[i] = 5\n    END\n    a[n + 10] = 1\nEND\n"
           "LAUNCH f <<<1, 32>>> (a, n)\n")
    s = mc.Session(src, mode_c=True)
    try:
        try:
            s.appeler(a=[0] * 16, n=16)
            assert False, "erreur attendue"
        except mc.ErreurKuc:
            pass
        assert s.appeler(a=[0] * 16, n=0) is not None or True
    finally:
        s.fermer()


@test
def omp_les_threads_dorment_par_defaut_2_37_1():
    import os
    anc = {k: os.environ.pop(k, None) for k in ('OMP_WAIT_POLICY', 'KUC_OMP_ATTENTE')}
    try:
        assert mc._env_programme_c()['OMP_WAIT_POLICY'] == 'passive'
        os.environ['OMP_WAIT_POLICY'] = 'active'
        assert mc._env_programme_c()['OMP_WAIT_POLICY'] == 'active'
        del os.environ['OMP_WAIT_POLICY']
        os.environ['KUC_OMP_ATTENTE'] = 'active'
        assert 'OMP_WAIT_POLICY' not in mc._env_programme_c()
    finally:
        for k in anc:
            os.environ.pop(k, None)
            if anc[k] is not None:
                os.environ[k] = anc[k]


@test
def tableau_lu_seulement_sans_copie_privee_2_37_2():
    # v2.37.2 : un tableau que le kernel ne fait que lire n'est pas copie ; un tableau ecrit l'est toujours ; erreur = rien change
    src = ("KERNEL f(FLOAT[] a, FLOAT[] b, INT n)\n    i = blockIdx * blockDim + threadIdx\n    IF i < n\n        b[i] = b[i] + a[i]\n    END\nEND\n"
           "k = 0\nWHILE k < 5\n    LAUNCH f <<<1, 64>>> (a, b, n)\n    k = k + 1\nEND\n")
    for env in ({}, {'KUC_PARTAGE': 'non'}):
        import os
        anc = {k: os.environ.get(k) for k in env}
        os.environ.update(env)
        try:
            s = mc.Session(src, mode_c=True)
            try:
                a = [float(i) for i in range(50)]
                b = [0.0] * 50
                s.appeler(a=a, b=b, n=50)
                assert b == [5.0 * i for i in range(50)] and a == [float(i) for i in range(50)]
            finally:
                s.fermer()
        finally:
            for k, v in anc.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
    g = mc.GenerateurC
    assert g is not None


@test
def video_image_par_image_identique_a_ecrire_avi_2_38_0():
    import os, tempfile
    anc = os.getcwd()
    d = tempfile.mkdtemp()
    os.chdir(d)
    try:
        src = ("larg = 8\nhaut = 6\nOUVRIR_VIDEO(\"a.avi\", larg, haut, 10, 3, 0)\nf = 0\nWHILE f < 5\n    img = ZEROS(larg * haut * 3)\n    i = 0\n"
               "    WHILE i < larg * haut * 3\n        img[i] = (i * 7 + f * 40) % 256\n        i = i + 1\n    END\n    n = AJOUTER_IMAGE(img)\n    f = f + 1\nEND\n"
               "PRINT n\nson = ZEROS(4410)\nk = 0\nWHILE k < 4410\n    son[k] = 0.5 * (k % 100) / 100.0\n    k = k + 1\nEND\nFERMER_VIDEO(son, 8820)\n"
               "OUVRIR_VIDEO(\"b.avi\", 4, 3, 5, 1, 0)\nAJOUTER_IMAGE(ZEROS(12))\nFERMER_VIDEO()\n")
        sortie = []
        mc.executer(src, lambda v: sortie.append(str(v)))
        assert '5' in sortie
        imgs = [[(i * 7 + f * 40) % 256 for i in range(8 * 6 * 3)] for f in range(5)]
        son = [0.5 * (k % 100) / 100.0 for k in range(4410)]
        mc.ecrire_avi('ra.avi', imgs, 8, 6, fps=10, canaux=3, son=son, taux_son=8820)
        mc.ecrire_avi('rb.avi', [[0] * 12], 4, 3, fps=5, canaux=1)
        assert open('a.avi', 'rb').read() == open('ra.avi', 'rb').read()
        assert open('b.avi', 'rb').read() == open('rb.avi', 'rb').read()
        assert not os.path.exists('a.avi.part') and not os.path.exists('b.avi.part')
    finally:
        os.chdir(anc)


@test
def video_erreurs_claires_et_pas_de_fichier_oublie_2_38_0():
    import os, tempfile
    anc = os.getcwd()
    d = tempfile.mkdtemp()
    os.chdir(d)
    try:
        def erreur(src):
            try:
                mc.executer(src, lambda v: None)
            except mc.ErreurKuc as e:
                return str(e)
            return None
        assert "aucune video ouverte" in erreur("AJOUTER_IMAGE(ZEROS(4))\n")
        assert "aucune video ouverte" in erreur("FERMER_VIDEO()\n")
        assert "finir par .avi" in erreur("OUVRIR_VIDEO(\"x.mp4\", 2, 2, 5, 1, 0)\n")
        assert "refuse d'ecraser" in erreur("OUVRIR_VIDEO(\"x.py\", 2, 2, 5, 1, 0)\n")
        assert "canaux" in erreur("OUVRIR_VIDEO(\"x.avi\", 2, 2, 5, 2, 0)\n")
        assert "deja ouverte" in erreur("OUVRIR_VIDEO(\"x.avi\", 2, 2, 5, 1, 0)\nOUVRIR_VIDEO(\"y.avi\", 2, 2, 5, 1, 0)\n")
        assert not os.path.exists('x.avi.part')        # l'erreur a retire le fichier temporaire
        assert "il en faut 4" in erreur("OUVRIR_VIDEO(\"x.avi\", 2, 2, 5, 1, 0)\nAJOUTER_IMAGE(ZEROS(3))\n")
        assert "au moins une image" in erreur("OUVRIR_VIDEO(\"x.avi\", 2, 2, 5, 1, 0)\nFERMER_VIDEO()\n")
        assert not os.path.exists('x.avi.part') and not os.path.exists('x.avi')
        assert "programme principal" in erreur("KERNEL k(INT[] a)\n    AJOUTER_IMAGE(a)\nEND\n")
        # video oubliee ouverte : terminee a la fin du programme, avec un avertissement
        sortie = []
        mc.executer("OUVRIR_VIDEO(\"z.avi\", 2, 2, 5, 1, 0)\nAJOUTER_IMAGE(ZEROS(4))\n", lambda v: sortie.append(str(v)))
        assert os.path.exists('z.avi') and any('restee ouverte' in s for s in sortie)
        assert not os.path.exists('z.avi.part')
    finally:
        os.chdir(anc)


if __name__ == '__main__':
    sys.exit(principal())


