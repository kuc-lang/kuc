#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
"""
kuc.py -- KuC (Kernel Unified Compiler) : un langage de kernels paralleles, en Python pur (open-source).
Un meme programme tourne dans l'emulateur (qui detecte les courses), en C (gcc) et en OpenCL (GPU).
(Jusqu'a la v2.21 ce fichier s'appelait mini_cuda.py et l'API Python kuda.py ; extension .kuda -> .kuc)

COMMANDES (la liste courte ; le detail est dans GUIDE_KUC.md)
    python kuc.py                      les 38 demos integrees
    python kuc.py --exemples           ecrit des exemples a lancer dans le dossier exemples/
    python kuc.py prog.kuc            lance ton programme (emulateur : le plus sur)
    python kuc.py --c prog.kuc        idem en C (beaucoup plus vite, kernels types)
    python kuc.py --comparer prog.kuc emulateur ET C, verifie qu'ils sont d'accord
    python kuc.py --ecrire-opencl prog.kuc   ecrit opencl/<kernel>.cl (OpenCL C pour GPU)
    python kuc.py --comparer --opencl prog.kuc   le .cl tourne sur le CPU, meme resultat ?
    python kuc.py --bibliotheque       liste les modules IMPORT (kernels et FUNC, avec types)
    python kuc.py --bibliotheque tri_i l'aide d'un outil avec un exemple et son resultat (aussi : un module, ex. tri)
    python kuc.py --aide ABS           l'aide d'un mot du langage (ABS, FOR, LAUNCH, ECRIRE_SON...) ; marche aussi pour un outil
    python kuc.py --aide               ce texte   (aussi : --help, -h)
    python kuc.py --nouveautes         l'historique detaille de chaque version (pour les curieux)
    python test_kuc.py                 les tests ;  python fuzz_c.py 300 10 : le fuzzer
    python kuc_api.py                           affiche ce que la bibliotheque Python propose

POUR APPRENDRE (dans le dossier docs/ du depot)
    TUTORIEL.md (10 minutes), TUTORIEL_2.md (ATOMIC, SYNC, SHARED, warps, grilles 2D), BIBLIOTHEQUE.md (les IMPORT),
    GLOSSAIRE.md (chaque mot), GUIDE_KUC.md (tout le langage)

NOUVEAUTES v2.39.1 (correction : le film du TP 7 demandait la qualite JPEG 75, donc plantait sur une machine sans PIL (comme celle des tests GitHub) ; il laisse maintenant KuC choisir : JPEG si PIL est la, images brutes sinon).
NOUVEAUTES v2.39 (quinze jours de travail reunis : de la 2.33.1 a la 2.38.8, jamais publiees a part) : le langage ecrit du son et des VIDEOS, a le type COMPLEX, TOUCHE() et DOIGT() ; 19 modules et 159 outils, chacun avec son aide (python kuc.py --bibliotheque tri_i ; python kuc.py --aide ABS) ; un moteur plus rapide (tableaux gardes entre les LAUNCH, vrais atomiques, repartition auto) ; sept TP guides (docs/TP.md) ; et de nouveaux outils pour developper. Le detail de chaque etape est plus bas.
NOUVEAUTES v2.38.8 (fait partie de la 2.39) : la ligne [LAUNCH ...] d'un LAUNCH en 2D/3D est plus claire : [LAUNCH cube] grille 1 = 1 bloc(s) ; chaque bloc 2x2x2 = 8 thread(s) ; total : 8 threads (le 'x' entre deux nombres voulait dire fois, et dans 2x2x2 il separe les dimensions).
NOUVEAUTES v2.38.7 (fait partie de la 2.39) : IMPORT maths gagne ppcm(a, b) (le pgcd existait deja) ; l'aide de rand_graine dit que la graine est un nombre quelconque (42, 7, 2026 : une annee n'a rien de special).
NOUVEAUTES v2.38.6 (fait partie de la 2.39) : chaque module de la bibliotheque dit qui il est et pourquoi l'utiliser (python kuc.py --bibliotheque aleatoire, et une ligne par module dans la liste) ; l'aide de rand_entier / rand_unite_f explique que le premier argument est un etat (il faut le faire avancer avec rand_suivant avant chaque tirage).
NOUVEAUTES v2.38.5 (fait partie de la 2.39) : l'aide des mots du langage : python kuc.py --aide ABS (ou --bibliotheque ABS) donne la forme, ce que ca fait, un exemple et son resultat, pour les fonctions (ABS, SQRT, LEN, ZEROS...), les instructions (PRINT, FOR, IF, LAUNCH...), les mots de kernel (threadIdx, SHARED, SYNC, ATOMIC_ADD...) et les fichiers (images, CSV, sons, videos). TP 5 (drapeau en couleur avant le degrade) et TP 6 (repris depuis zero) refaits pour les debutants.
NOUVEAUTES v2.38.4 (fait partie de la 2.39) : docs/UN_PROGRAMME_PLUSIEURS_CIBLES.md : le meme kernel dans l'emulateur, en C et en OpenCL (--comparer, --ecrire-opencl, --comparer --opencl), avec ce qui est verifie et ce qui ne l'est pas ; l'exemple est lance par les tests.

NOUVEAUTES v2.38.3 (fait partie de la 2.39) : l'aide de chaque outil de la bibliotheque : python kuc.py --bibliotheque tri_i affiche la signature, ce que fait l'outil, un programme d'exemple et son vrai resultat (158 outils ; python kuc.py --bibliotheque tri liste un module). Chaque exemple est lance par les tests.

NOUVEAUTES v2.38.2 (fait partie de la 2.39) : le TP 3 est refait pour les debutants (dimension 1 contre dimension 2, colonne/ligne, larg = largeur, haut = hauteur, case = y * larg + x et son inverse, equipes en 2D, centre explicite) ; la bibliotheque, le tutoriel 6, le README et le glossaire parlent maintenant du type COMPLEX, des videos et du son dans le langage.

NOUVEAUTES v2.38.1 (fait partie de la 2.39) : sept Travaux Pratiques guides (docs/TP.md) : on ecrit ses programmes pas a pas, de PRINT a un petit film personnel avec titre et musique ; chaque extrait est execute par les tests.

NOUVEAUTES v2.38.0 (fait partie de la 2.39) : le langage ecrit des VIDEOS, image par image : OUVRIR_VIDEO("film.avi", largeur, hauteur, images_par_seconde, canaux), AJOUTER_IMAGE(tableau) dans la boucle, FERMER_VIDEO() ou FERMER_VIDEO(son, taux) ; gris ou couleur, son facultatif ; la memoire ne retient pas les images.
NOUVEAUTES v2.37.2 (fait partie de la 2.39) : le programme C ne copie plus les tableaux que le kernel ne fait que lire (lecture directe du fichier partage) ; resultats identiques.
NOUVEAUTES v2.37.1 (fait partie de la 2.39) : les threads OpenMP dorment entre deux LAUNCH (OMP_WAIT_POLICY=passive par defaut ; KUC_OMP_ATTENTE=active = ancien comportement) ; resultats identiques.
NOUVEAUTES v2.37.0 (fait partie de la 2.39) : les tableaux restent dans la memoire du programme C (memoire partagee) entre les LAUNCH, et une boucle WHILE / un IF qui ne touchent pas aux tableaux ne coupent plus la suite de LAUNCH ; les resultats sont les memes. Repli : KUC_PARTAGE=non.
NOUVEAUTES v2.36.4 (fait partie de la 2.39) : --memoire refuse tout de suite un LAUNCH dont les tableaux depassent la limite (controle fait par kuc, independant du noyau) ; la limite du noyau reste en filet.
NOUVEAUTES v2.36.3 (fait partie de la 2.39) : --memoire plafonne la memoire reellement ecrite (RLIMIT_DATA) au lieu de la memoire virtuelle : sur Android le programme C s'arretait meme avec 8192 Mo.
NOUVEAUTES v2.36.2 (fait partie de la 2.39) : les tableaux restent en binaire d'un LAUNCH a l'autre a travers les instructions qui n'y touchent pas (decision du moteur : la mienne)
    Mesure : image_medicale.kuc 201 s sur le Tecno de Michel dont 14 s de calcul en C ; les 930 LAUNCH reconvertissaient chaque tableau. Meme sortie, KUC_RESIDENT=non = ancien comportement.

NOUVEAUTES v2.36.1 (fait partie de la 2.39) : ATOMIC_ADD / ATOMIC_MIN / ATOMIC_MAX sans verrou global (decision du moteur : la mienne)
    Mesure sur le Tecno de Michel : analytique.kuc (7 ATOMIC_ADD par operation) mettait 51,8 s ; le C+OpenMP faisait passer TOUS les ATOMIC_*
    du programme par une seule zone critique OpenMP. Maintenant chaque ATOMIC_* est une operation atomique du processeur sur sa case.
    Resultats identiques (entiers) et controles de depassement conserves. Les ADD sur FLOAT gardent l'ordre non fixe de toujours.

NOUVEAUTES v2.36.0 (fait partie de la 2.39) : TOUCHE() et DOIGT() (decision de langage : la sienne, 26 dec.)
    Programme principal seulement (jamais dans un KERNEL). t = TOUCHE() rend TOUT DE SUITE le code de la touche pressee (97 pour 'a',
    10 Entree, 27 Echap, fleches 1001 haut / 1002 bas / 1003 droite / 1004 gauche) ou 0 s'il n'y en a pas. DOIGT() (1 si le doigt touche),
    DOIGT_X(), DOIGT_Y() : valeurs donnees par le programme Python hote avec kuc.doigt(x, y) ; seul, un .kuc de terminal n'a pas de doigt (0).
    kuc.fournir_touches("abc") pour les tests et le rejeu. Exemple : exemples/essai_touche.py. Rien ne change pour les anciens programmes.

NOUVEAUTES v2.35.0 (fait partie de la 2.39) : LE TYPE COMPLEX (decision de langage : la sienne, 26 dec.)
    Dans un KERNEL : COMPLEX[] z (paires entrelacees [re0, im0, re1, im1, ...]), z = COMPLEX(a, b), + - * / et - unaire, == et !=,
    un reel se melange a un complexe, RE(z) IM(z) CONJ(z) ABS(z). Exemple : exemples/mandelbrot_complexe.kuc ; GUIDE section 6undecies.
    Le programme est reecrit en FLOAT avant l'emulateur, le C et l'OpenCL : memes resultats partout. Pas encore : FUNC, SHARED, ATOMIC, PRINT, programme principal.
    Les programmes sans COMPLEX ne changent pas du tout.

NOUVEAUTES v2.34.26 (fait partie de la 2.39)
    Mode C avec OpenMP : KUC_TRACE_BLOCS=fichier ecrit quel coeur a execute chaque bloc, de quand a quand ; KUC_PLANNING=static|dynamic|guided choisit la
    repartition des blocs entre les coeurs (static par defaut, comme avant). Exemple kuc_de_linterieur.py : video de la repartition fixe contre dynamique.

NOUVEAUTES v2.34.23 (fait partie de la 2.39)
    Lecture audio sur Android, resultat de ses essais : dans le Terminal de Pydroid3 aucun moyen ne marche ; avec le bouton ▶ de l'editeur et un programme dont
    une ligne est `import pygame`, pygame.mixer JOUE (confirme par lui sur son telephone : il a entendu l'accord). Le message d'erreur donne maintenant
    cette consigne (et n'a plus de double point). Nouvel exemple jouer_un_son.py ; spectre_son.py a la ligne `import pygame` voulue.

NOUVEAUTES v2.34.22 (fait partie de la 2.39)
    Lecture audio : sur son telephone, pyjnius repond « No JNIEnv available in Terminal » meme avec le bouton ▶ de Pydroid3 (AudioTrack et MediaPlayer
    inutilisables) et `am start` est refuse par Android. Ajout de pygame.mixer (essaye s'il est installe) ; le message d'erreur le conseille dans ce cas.
    Limite dite : pas essaye sur un vrai Android avant la livraison.

NOUVEAUTES v2.34.21 (fait partie de la 2.39)
    Lecture audio sur Android : son test sur son telephone (Pydroid3) : pyjnius existe mais MediaPlayer plante (RuntimeError). Ajout d'AudioTrack (pyjnius),
    essaye en premier : il recoit les echantillons directement. Le message d'erreur de chaque moyen est maintenant affiche en entier (type + texte).
    Limite dite : AudioTrack n'a pas pu etre essaye sur un vrai Android avant la livraison.

NOUVEAUTES v2.34.20 (fait partie de la 2.39)
    FFT de TAILLE QUELCONQUE et en 2 DIMENSIONS, et lecture AUDIO directe. kuc.fft(re, im=None, inverse=False) : transformee de Fourier de n'importe quel n
    (puissance de 2 : fft_f ; autre n : algorithme de Bluestein ecrit en KuC, memes chiffres dans l'emulateur et en C ; erreur relative mesuree 8e-14 pour
    1000 cases). kuc.fft2(re, im, largeur, hauteur, inverse=False) : FFT 2D (cotes en puissances de 2). Module fourier : + fft_lignes_f (une FFT par ligne),
    transposer_complexe_f, bluestein_avant_f, bluestein_apres_f, puissance_de_deux_sup_i. kuc.jouer("a.wav") ou kuc.jouer(liste, taux) joue un son ;
    kuc.lecteurs_audio() et python kuc.py --lecteurs-audio disent quels moyens existent ; python kuc.py --jouer a.wav. Moyens essayes : KUC_LECTEUR (ta commande),
    puis Android (pyjnius/MediaPlayer, termux-media-player, `am start`), winsound, afplay, paplay, aplay, play, ffplay, mpv, cvlc. Limite dite : les moyens Android
    n'ont pas pu etre essayes sur un vrai Android avant la livraison (essais avec un faux lecteur). Exemples : spectre_son.py, fft_image.py.

NOUVEAUTES v2.34.19 (fait partie de la 2.39)
    Bac a sable : --delai=SECONDES (temps maximum d'UN LAUNCH, dans l'emulateur ET en C : le programme est arrete avec un message qui dit
    comment monter la limite) et --memoire=MO (memoire maximale du programme C, au moins 64 Mo, sous Android/Linux) ; aussi KUC_DELAI,
    KUC_MEMOIRE et Session(..., delai=, memoire=) / kuc.executer(..., delai=, memoire=). 0 = aucune limite, et c'est le defaut : rien ne change
    si tu n'en parles pas. Limites dites : le delai compte UN LAUNCH (pas le programme entier), la compilation gcc n'est pas limitee,
    la memoire limitee est celle du programme C (pas celle de Python). Mesure de sa video : ecrire_avi etait le plus gros poste (2,7 s pour 90 images
    sur son telephone, une conversion valeur par valeur en Python) : voie rapide, 5 fois plus vite chez moi, memes fichiers. Demos : fractale_zoom.py
    plus claire, centre qui glisse en douceur, 10 s ; lorenz_video.py utilise garder().

NOUVEAUTES v2.34.18 (fait partie de la 2.39)
    Trois exemples : fractale_zoom.py (zoom de Mandelbrot x 10 000 ou Julia animee, calcules avec IMPORT complexes, AVI JPEG avec une note qui monte
    de deux octaves), lorenz_video.py (3000 trajectoires de Lorenz en parallele avec IMPORT equadiff ; un point d'abord, puis le chaos les
    repartit ; la note suit l'etalement : 220 Hz -> 440 Hz, verifie par comptage des passages a zero) et mesure_video.py (ou passe le temps
    quand on fabrique une video : calcul en C, transfert des tableaux, garder(), AVI brut ou JPEG). Aucun changement du moteur.

NOUVEAUTES v2.34.17 (fait partie de la 2.39)
    Verifier un programme depuis Python : kuc.SessionSure (comme Session, mais detecteur de courses ALLUME en emulateur : Session le laisse
    eteint, donc une faute comme total[0] = total[0] + 1 y passe sans bruit) et kuc.comparer(programme, valeurs) (emulateur avec detecteur
    contre C ; dit s'il y a une course, une erreur, une difference, ou un repli du C sur l'emulateur). Idee et premiere version : les scripts
    session_sure.py et comparer_session.py d'un utilisateur. Le guide explique aussi Session.garder() (mesure : saxpy de 1 million de cases,
    0,128 s par appel sans garder, 0,016 s avec : le cout est le transfert des tableaux vers le C, pas la conversion des listes).
    Exemple : exemples/verifier_une_session.py.

NOUVEAUTES v2.34.16 (fait partie de la 2.39)
    Cinq nouveaux modules de mathematiques, SANS changer le langage : complexes (un complexe = deux FLOAT, une liste = deux tableaux re/im ;
    produit, quotient, exp, ln, racine, puissance, module, angle, sur un nombre ou sur des vecteurs), equadiff (y' = A y par Euler et Runge-Kutta 4
    pour n'importe quelle matrice ; logistique, pendule, Lotka-Volterra, Lorenz ; un thread = une condition initiale), calcul (trapezes, Simpson,
    derivees premiere et seconde, interpolation lineaire, Lagrange), polynomes (Horner, derivee, produit, Newton, bissection, TOUTES les racines
    reelles et complexes par Durand-Kerner), algebre (A x = b par Gauss avec determinant, inverse, valeurs propres par la methode des puissances).
    Verifies contre des valeurs connues (Lorenz et Lotka-Volterra contre un RK4 ecrit en Python, sin contre son integrale exacte, racines de x^2+1,
    inverse, determinant, valeur propre (5+racine de 5)/2) ; emulateur et C identiques au bit pres. Tutoriel 6 (chaque extrait est un programme teste).
    Le testeur de bibliotheque accepte les kernels a un seul bloc et les tableaux de forme precise, et ne confond plus inf avec un ecart.

NOUVEAUTES v2.34.15 (fait partie de la 2.39)
    Controle de sante de KuC (autopsie). Fuzzer : nouveau mode `python tools/fuzz_c.py 300 5 sain` qui fabrique des programmes qui TOURNENT
    (avant, 138 programmes sur 150 s'arretaient tous sur la meme erreur : on comparait surtout des messages d'erreur ; maintenant 94 sur 100
    sont de vrais calculs comparables). Testeur de bibliotheque : puissance et normale_f recoivent des entrees de leur domaine, donc elles
    sont enfin comparees (les 105 elements le sont tous). Nettoyage : tools/nettoyer_depot.py cherche la vieille copie kuc_restrict.py
    (v2.34.3, jamais utilisee) et la supprime SEULEMENT apres ta reponse « o ». Le nom d'un utilisateur n'apparait plus dans les exemples
    ni dans les textes. Les 13 « except ... pass » ont ete relus : nettoyage de fin, affichage et choix du compilateur, aucun ne cache un calcul.

NOUVEAUTES v2.34.14 (fait partie de la 2.39)
    Testeur automatique de la bibliotheque : python kuc.py --tester-bibliotheque [module ...] [--essais=N] [--graine=S]. Pour chaque kernel et
    chaque FUNC des 19 modules : entrees au hasard (graine fixe, donc refaisable), meme calcul dans l'emulateur et dans le C, comparaison
    (exacte pour les entiers, 1e-9 pres pour les decimaux). Un ecart est affiche avec un cas REDUIT (les entrees les plus simples qui
    montrent encore la difference). Limite : des entrees au hasard cherchent des ecarts, elles ne prouvent rien ; les cas ou les deux
    cotes s'arretent (FFT hors puissance de 2, entier trop grand) sont comptes a part. Echo des exemples de son : du silence est ajoute
    a la fin pour que l'echo sonne jusqu'au bout (plus de claquement final).

NOUVEAUTES v2.34.13 (fait partie de la 2.39)
    Nouveau logo officiel : KuC avec KERNEL UNIFIED COMPILER dessous, aligne pile (sans l'icone K). Essais video : VLC lit l'AVI brut et
    l'AVI JPEG, une galerie de telephone seulement le JPEG (conseil ajoute aux docs). Exemple video_demo3.py (plasma dont la teinte suit
    la montee du son), idee d'un utilisateur de KuC.

NOUVEAUTES v2.34.12 (fait partie de la 2.39)
    Trois nouveaux tutoriels, dont chaque extrait est un programme qui donne la sortie annoncee (verifie par les tests) :
    TUTORIEL_3 (le son, les notes, la FFT), TUTORIEL_4 (images animees et video), TUTORIEL_5 (--verifier, --formater, --pas-a-pas, --console), TUTORIEL_6 (complexes, equations differentielles, racines, systemes). Pour apprendre en ecrivant : docs/TP.md (7 Travaux Pratiques, jusqu'a un film).
    Les tutoriels 1 et 2 pointent vers eux.

NOUVEAUTES v2.34.11 (fait partie de la 2.39)
    Video : IMPORT video (gris vers couleur, fondu enchaine, luminosite, defilement) ; depuis Python kuc.ecrire_avi(...) ecrit un AVI avec
    du son, sans codec a installer (images brutes ou JPEG avec PIL) et kuc.ecrire_gif(...) un GIF anime. Exemple : exemples/video_demo.py
    (plasma colore + note, ~2 s de calcul pour 100 images). Une erreur de lecture signale un mot du langage colle a un chiffre (0FOR).

NOUVEAUTES v2.34.10 (fait partie de la 2.39)
    Le langage lit et ecrit les sons : LIRE_SON("a.wav"), TAUX_SON("a.wav"), ECRIRE_SON("b.wav", tableau, taux) (programme principal, comme
    les images ; WAV mono 16 bits en ecriture ; les fonctions Python kuc.lire_wav / kuc.ecrire_wav restent). --formater explique pourquoi
    il refuse un programme qui ne se lit pas (et signale un mot colle comme « 0FOR »). Exemples : synthe3.py (timbre de flute) et un
    accordeur.py avec fenetre de Hann et pic affine, idees et reglages d'un utilisateur de KuC.

NOUVEAUTES v2.34.9 (fait partie de la 2.39)
    Nouveau module IMPORT sons : generateurs (sinus, carre, scie, triangle, bruit, notes), effets (gain, melange, echo, enveloppe, limiteur),
    filtres (moyenne mobile, passe-bas, passe-haut), mesures (crete, niveau, frequence du pic d'un spectre), conversion en entiers 16 bits.
    Fichiers WAV depuis Python : kuc.ecrire_wav(chemin, echantillons, taux) et kuc.lire_wav(chemin). Aucun changement du langage.

NOUVEAUTES v2.34.8 (fait partie de la 2.39)
    Nouveau module IMPORT fourier : fft_f (transformee de Fourier rapide, directe et inverse, n = puissance de 2, un bloc), spectre_f,
    dft_f (lente, n'importe quel n), produit_complexe_f (convolution), puissance_de_deux_i. Un signal = deux tableaux FLOAT (re, im).
    --formater met maintenant UNE INSTRUCTION PAR LIGNE (un fichier ecrit « KERNEL salut()PRINT x » est range correctement).
    Un module de la bibliotheque peut maintenant en importer un autre (fourier charge maths tout seul). Aucun programme existant ne change.

NOUVEAUTES v2.34.7 (fait partie de la 2.39)
    Correctifs des outils : --point=LIGNE sur une ligne sans instruction (END, ELSE, vide) est signale au lieu d'etre ignore sans rien dire ;
    Fins de ligne : un fichier dont les lignes finissent par un simple retour chariot (certains editeurs de telephone) ou par \u2028 est lu comme
    un fichier normal (numeros de ligne justes ; --formater remet chaque ligne a sa place).
    dans --console, aide, quitter, quit, exit, vars, kernels, effacer, version marchent aussi sans les deux-points.

NOUVEAUTES v2.34.6 (fait partie de la 2.39)
    Quatre outils pour developper : --pas-a-pas[=THREAD] (debogueur : Entree = ligne suivante, v variables, p expression, b N / d N points d'arret,
    c continuer, q quitter, h aide ; option --point=LIGNE pour poser un point d'arret au depart), --verifier (cherche kernels jamais lances,
    variables inutiles, courses probables, SYNC dans un IF de thread, division par zero : des soupcons, pas des preuves),
    --formater (affiche le programme reindente) et --formater-ecrire (reecrit le fichier, ancien dans fichier.avant), --console (tape du KuC
    ligne par ligne, :aide :vars :kernels :effacer :charger :quitter). Aucun programme existant ne change.

NOUVEAUTES v2.34.5 (fait partie de la 2.39)
    1) La limite de tours d'une boucle WHILE (1 000 000 par defaut, garde-fou contre les boucles infinies) se regle : --tours-max=NOMBRE,
    ou la variable d'environnement KUC_TOURS_MAX=NOMBRE, ou Session(source, tours_max=NOMBRE) / kuc.executer(..., tours_max=NOMBRE).
    0 = aucune limite. Le message d'une boucle arretee dit combien de tours et comment changer la limite.
    2) Messages d'erreur avec suggestion : variable, fonction, kernel ou bibliotheque mal ecrits (« Tu voulais peut-etre 'total' ? »),
    fonction ou kernel d'une bibliotheque non importee (« Ajoute IMPORT maths »), mot du langage mal ecrit (PRNT, print, WHIL),
    threadidx.x sans la bonne majuscule, nombre et noms des arguments attendus par un kernel. Aucun programme valide ne change.

NOUVEAUTES v2.34.4 (fait partie de la 2.39)
    Les kernels avec SYNC tournent environ 30 % plus vite en C (tableaux __restrict, compilation en -O3). Aucun resultat ne change.

NOUVEAUTES v2.34.3 (fait partie de la 2.39)
    L'echange avec le C ne vide plus et ne supprime plus de fichier a chaque appel (in.bin et out.bin reecrits en place).
    Aucun resultat ne change.

NOUVEAUTES v2.34.2 (fait partie de la 2.39)
    Chronometrage par phase de l'echange avec le programme C (Interprete.phases_c : construire le tampon, ecrire in.bin,
    aller-retour avec le C, lire out.bin) pour les outils de mesure (mouchard). Ne change aucun resultat.

NOUVEAUTES v2.34.1 (fait partie de la 2.39)
    Session.garder("a", "b") : ces tableaux restent en binaire dans le C d'un appeler() a l'autre ; Session.copier(nom) rend une
    copie a jour sans les perdre, Session.lire(nom) remet la liste a jour. Fourmiliere : 40 -> 4 ms par appel (bac a sable).

NOUVEAUTES v2.34.0 (fait partie de la 2.39)
    Tableaux residents : des LAUNCH qui se suivent dans le programme principal (rien entre eux) gardent les tableaux en binaire
    au lieu de les recopier en liste Python entre deux kernels ; les listes sont remises a jour a la fin de la suite (ou avant toute
    expression qui lit un tableau, ou avant l'emulateur). Meme resultat, plus rapide (8 kernels sur 100 000 cases : 34 -> 13 ms).
    KUC_RESIDENT=non desactive. --suivre : plus de doublons dans « [je lis : ...] ». Aucun changement du langage.

NOUVEAUTES v2.33.11 (fait partie de la 2.39)
    --suivre=THREAD : montre, ligne par ligne, ce que fait UN thread du kernel (valeurs des variables, tests IF/WHILE vrai ou faux,
    ancienne et nouvelle valeur de chaque case ecrite). Aussi --suivre=BLOC:THREAD et --suivre=KERNEL:BLOC:THREAD.
    Dans un programme Python : kuc.executer(source, suivre=(None, 0, 3)). Aucun changement du langage.

NOUVEAUTES v2.33.10 (fait partie de la 2.39)
    --profil : a la fin du programme, un tableau par kernel (lancements, mode, temps total / moyen / pire, preparation des tableaux,
    compilation, calcul, echange avec le C) et des CONSEILS (repli sur l'emulateur, preparation trop lourde, kernel trop petit...).
    Dans un programme Python : Session(source, mode_c=True, profil=True) puis s.rapport_profil().

NOUVEAUTES v2.33.9 (fait partie de la 2.39)
    LOCAL INT v[8] (dans un KERNEL) : un petit tableau PRIVE a chaque thread, zeros au depart, taille constante 1 a 64 ;
    v[i] est verifie contre la taille. Au plus 256 threads par bloc. Emulateur, C et OpenCL : meme comportement.

NOUVEAUTES v2.33.8 (fait partie de la 2.39)
    GROUPE agents(ax, ay, ad) (programme principal) : un NOM pour une liste de tableaux ; LAUNCH k <<<1, 64>>> (agents, n) se lit
    LAUNCH k <<<1, 64>>> (ax, ay, ad, n). Simple abreviation faite a l'analyse : le moteur, le C et l'OpenCL ne changent pas.

NOUVEAUTES v2.33.7 (fait partie de la 2.39)
    FIXE(x, d) : le nombre x ecrit avec d decimales (0 a 15), arrondi au plus proche ; PRINT "pi =", FIXE(3.14159, 2) ecrit pi = 3.14.
    Programme principal seulement (comme CAR). Rend un texte : on peut l'ajouter a un autre texte avec +.

NOUVEAUTES v2.33.6 (fait partie de la 2.39)
    Nouveau module IMPORT cumuls : cumul_i / cumul_f = somme cumulee sur place (un bloc, n <= 1024). Aucun changement du langage.

NOUVEAUTES v2.33.5 (fait partie de la 2.39)
    1) Cache sur disque des programmes C compiles (~/.cache/kuc, KUC_CACHE=non pour couper) : le meme kernel n'est compile qu'une fois,
       meme d'un lancement de jeu a l'autre (sur un telephone la compilation coute ~1,4 s).
    2) Un repli silencieux sur l'emulateur (20 a 200 fois plus lent, par ex. la meme liste passee deux fois dans un LAUNCH) devient un
       avertissement Python (RuntimeWarning) dans une Session, et la liste s.replis le garde.
    3) Session.temps_c = secondes de calcul en C du dernier appeler() ; Session.temps_total = secondes totales. La difference est
       l'attente + le Python. Aucun changement du langage.

NOUVEAUTES v2.33.4 (fait partie de la 2.39)
    Le programme C de chaque kernel n'est plus relance a chaque LAUNCH : il est lance une seule fois (mode serveur) et recoit
    les LAUNCH suivants. Sur un telephone Android, lancer un programme coute 20 a 90 ms meme a vide ; les jeux n'attendent plus.
    Memes resultats, memes erreurs. KUC_SERVEUR=non pour revenir a l'ancien lancement. Aucun changement du langage.

NOUVEAUTES v2.33.3 (fait partie de la 2.39)
    kuc.Session : charger un programme UNE fois, puis l'appeler autant de fois qu'on veut (jeux, simulations image par image).
    s = kuc.Session(source) ; s.appeler(px=3, py=4) ecrit les entrees, rejoue le programme principal et rend les variables ;
    s.definir(nom, valeur) / s.lire(nom). Les KERNEL et FUNC sont analyses et enregistres une seule fois ; les variables du
    programme principal restent d'un appel a l'autre. Memes resultats que executer() (verifie : 3D, Tetris, plateforme).
    Mesure (4 jeux tactiles, ma machine) : de 3 a 11 fois moins de temps par appel (Tetris 3,6 -> 0,3 ms, plateforme 3,5 -> 0,3 ms,
    lancer de rayons 10,7 -> 2,6 ms). Aucun changement du langage.

NOUVEAUTES v2.33.2 (fait partie de la 2.39)
    SLEEP(secondes) attend (0 a 60 s, entier ou flottant) et EFFACER() efface l'ecran du terminal : de quoi animer un dessin
    ou un petit jeu (on dessine, SLEEP, EFFACER, on redessine). Programme principal seulement ; dans un KERNEL ou une FUNC :
    erreur claire. Aucun effet sur les resultats (memes sorties en emulateur, C et --comparer).
    Boucles du programme principal qui contiennent un LAUNCH : elles passent maintenant par le chemin rapide comme les
    autres (avant, tout le corps de la boucle etait interprete a l'ancienne) ; meme resultat, beaucoup plus vite
    (exemple : une simulation d'onde 128 x 128, 80 pas, en C : 3,3 s -> 1,4 s ; 256 x 256, 200 pas : plus de 2 min -> 33 s).

NOUVEAUTES v2.33.1 (fait partie de la 2.39)
    ECRIRE_IMAGE beaucoup plus rapide sur les grandes images : quand le tableau ne contient que des entiers de 0 a 255, les octets sont
    copies d'un seul coup (avant : un pixel apres l'autre). Meme fichier, octet pour octet. Mesure (industrial_vision en C, 6 images de
    1024 x 1024) : 10,2 s -> 1,9 s. Flottants, negatifs et valeurs > 255 sont toujours bornes comme avant.

NOUVEAUTES v2.33
    Cette version rassemble les etapes 2.32.1 a 2.32.6 (detaillees plus bas). L'essentiel : LAUNCH dans un FOR, un WHILE
    ou un IF du programme principal ; atan2_f, atan_f, tan_f dans IMPORT maths ; "=" * 20 ; COPIE(a) ; messages plus clairs ;
    LAUNCH en C plus rapide cote hote.

NOUVEAUTES v2.32.6 (fait partie de la 2.33)
    LAUNCH dans une boucle : un LAUNCH peut maintenant se trouver dans un FOR, un WHILE ou un IF du programme principal
    (avant : "instruction inattendue : 'LAUNCH'"). Utile pour les simulations qui repetent N pas. L'en-tete
    [LAUNCH nom] n'est ecrit qu'a la premiere fois ; a la fin, une ligne dit combien de fois il a ete lance.
    Un LAUNCH a l'interieur d'un KERNEL ou d'une FUNC reste interdit (message clair).

NOUVEAUTES v2.32.5 (fait partie de la 2.33)
    IMPORT maths : atan2_f(y, x) (angle du point (x, y), de -pi a pi, comme atan2), atan_f(x) et tan_f(x). Ecrites en
    KuC (+ - * / et SQRT) : memes resultats dans l'emulateur, en C et en OpenCL. Mesure : atan2_f a moins de 5e-16 pres
    (2000 points). tan_f(x) = sin / cos : fiable loin des multiples impairs de pi/2 ; tout pres, elle rend +-1e300.

NOUVEAUTES v2.32.4 (fait partie de la 2.33)
    Aucun changement du langage ni des resultats. tools/bench_industriel.py : le meme programme (controle qualite de 6
    images) a plusieurs tailles, en C, en C avec OpenMP et sur GPU sans emulateur (temps total et temps des noyaux).
    README : mesures honnetes (le temps du programme entier est domine par l'hote Python) et nombre de lignes corrige.

NOUVEAUTES v2.32.3 (fait partie de la 2.33)
    COPIE(a) : un vrai double d'un tableau (b = a ne copie pas : b et a sont le meme tableau). Messages plus clairs :
    un texte + un nombre (avec la solution : virgule ou point-virgule), CAR sur un texte vide, un appel de fonction
    sans IMPORT, et FOR i = 10 UNTIL 0 (bornes litterales qui ne font aucun tour : refuse, avec le bon modele).

NOUVEAUTES v2.32.2 (fait partie de la 2.33)
    Plus rapide au LAUNCH en C : la verification et la conversion des tableaux d'entiers (INT, INT32, UINT8) se font en
    moins de passes (mesure : 1024 x 1024 de 2,3 s a 1,6 s ; resultats identiques).

NOUVEAUTES v2.32.1 (fait partie de la 2.33)
    Repeter un texte : PRINT "=" * 20  ou  ligne = "-" * n  (aussi 20 * "="). Le nombre doit etre un entier >= 0 ;
    le resultat ne depasse pas 1 million de caracteres. Dans un kernel, un texte reste interdit (comme avant).
    Un tableau avec « * » ou « + » (x * 2, x + y) donne maintenant une erreur claire : avant, Python repetait ou collait
    la liste en silence ([12, 12] * 2 donnait [12, 12, 12, 12]).

NOUVEAUTES v2.32 (maths, hasard, fichiers, et un exemple complet de controle qualite)
    IMPORT maths : exp_f, log_f, puissance_f, sin_f, cos_f, normale_f (loi normale) ; et depuis la 2.32.5 tan_f, atan_f, atan2_f. Ecrites en KuC avec + - * / seulement :
    EXACTEMENT les memes resultats dans l'emulateur, en C et en OpenCL (precision d'environ 1e-15). log_f(0.0) et
    log_f(-3.0) rendent -1e300 (valeur d'alerte) ; exp_f borne son argument a [-700, 700] ; sin_f et cos_f sont precis a
    environ |x| * 1e-16 (radians).
    IMPORT aleatoire : rand_graine(id, graine) donne un etat de depart a chaque thread, rand_suivant(s) l'etat suivant,
    rand_unite_f(s) un FLOAT entre 0 et 1 (exclus), rand_entier(s, n) un entier de 0 a n - 1. Meme programme, memes
    nombres (un test doit etre rejouable). Aucun depassement 64 bits : memes resultats partout.
    Fichiers (programme principal seulement) : LIRE_IMAGE("a.png" ou "a.pgm"), LARGEUR_IMAGE, HAUTEUR_IMAGE,
    ECRIRE_IMAGE("sortie.png", tableau, largeur, hauteur), LIRE_CSV, COLONNES_CSV, ECRIRE_CSV("t.csv", tableau, colonnes),
    LIRE_SON("a.wav"), TAUX_SON("a.wav"), ECRIRE_SON("b.wav", tableau, taux)   (sons : tableaux FLOAT de -1.0 a 1.0, voir IMPORT sons).
    PNG 8 bits (gris, couleur) et PGM en lecture, PNG ou PGM gris en ecriture. Par securite : nom relatif au dossier du
    programme (pas de chemin absolu, pas de ..) et jamais d'ecrasement d'un .kuc ou d'un .py.
    Animation (programme principal seulement) : SLEEP(0.5) attend une demi-seconde (0 a 60 s) ; EFFACER() efface l'ecran du
    terminal (rien n'est ecrit si la sortie est redirigee vers un fichier) : on dessine, SLEEP, EFFACER, on redessine.
    Exemple industrial_vision : un modele de piece, des photos avec bruit et defauts tires au hasard, comparaison au modele,
    rapport OK / suspecte / DEFAUT, images .png et tableau .csv ecrits (vu et verifie : emulateur et OpenCL simule donnent le
    meme resultat ; essaye sur 64 x 64 pixels, pas sur 2048 x 2048).

NOUVEAUTES v2.31 (textes plus faciles, honnetete sur les GPU de telephone, coloration, un exemple FLOAT32)
    Textes : « ligne = ligne + " " » et « PRINT "[" + ligne + "]" » marchent (un texte entre guillemets s'ajoute avec +) ;
    un texte dans un kernel donne un message clair.
    GPU de telephone : sur l'Adreno 506, le compilateur de l'appareil calcule faux certains entiers 64 bits d'une facon
    qui depend de la forme du programme ; l'auto-test (13 cas, KUC_AUTO_TEST=voir) applique un contournement s'il en
    trouve un qui passe, MAIS un auto-test reussi ne garantit rien pour un autre programme : utilise toujours
    --opencl-reel (compare a l'emulateur) et prefere INT32 / FLOAT32. Details : docs/GPU_TELEPHONE.md.
    KUC_CL_DIV=soft (division sans « / » 64 bits) et KUC_CL_ADD=oui (essai) existent, a la main.
    mandelbrot_float32 : l'ensemble de Mandelbrot avec de vrais nombres a virgule (FLOAT32), les 4 regles a retenir.
    docs/editeurs : grammaire de coloration (VS Code, Sublime Text) pour les fichiers .kuc.

NOUVEAUTES v2.30 (GPU de telephone : l'Adreno 506 calcule maintenant juste)
    L'auto-test essaie plusieurs facons de refaire les produits et decalages 64 bits ; sur l'Adreno 506 d'un Huawei, la
    variante « mem » donne exactement les memes resultats que l'emulateur (3 cas qui divergeaient ; 2 series de 300
    programmes de fuzz, environ 170 lances chacune, sans divergence). KUC_CL_MUL=mem|sur|signe|vect force une variante ; KUC_AUTO_TEST=voir affiche le verdict de chaque essai.
    Nouveaux exemples : mandelbrot (l'ensemble de Mandelbrot en entiers) et raytracer (lancer de rayons, deux spheres).
    CAR(" .:-=+*#%@", i) : le i-eme caractere d'un texte, pour dessiner en ASCII dans un PRINT ; rampe = "..." range un texte
    dans une variable du programme principal.

NOUVEAUTES v2.29 (BREAK, CONTINUE, quatre exemples, produit 64 bits sur pour les GPU qui se trompent)
    BREAK sort de la boucle (WHILE ou FOR) la plus proche ; CONTINUE saute le reste du tour. Dans un FOR, apres BREAK la
    variable garde sa valeur ; apres CONTINUE le pas est fait. Hors d'une boucle : message clair. Emulateur, C et OpenCL
    donnent le meme resultat (le programme est traduit a la lecture en instructions deja connues).
    --exemples ecrit 4 exemples de plus : vie (jeu de la vie), table, premiers, collatz.
    GPU : KUC_CL_MUL=sur refait chaque produit 64 bits et chaque decalage << >> avec des morceaux de 32 bits (pour un
    compilateur de GPU qui calcule faux le produit ou le decalage lui-meme) ; l'auto-test l'essaie en dernier recours.

NOUVEAUTES v2.28 (atomiques sur INT32 : ils marchent sur les GPU de telephone)
    ATOMIC_ADD / ATOMIC_MIN / ATOMIC_MAX acceptent maintenant les tableaux INT32[] (avant : INT et FLOAT seulement).
    En OpenCL ils utilisent les atomiques 32 bits du OpenCL de base : ils tournent sur un GPU sans
    cl_khr_int64_base_atomics (mesure : Adreno 506). La somme doit tenir en 32 bits (erreur sinon, comme INT32).

NOUVEAUTES v2.27 (PRINT plus souple)
    PRINT "a\\nb" (retour a la ligne \\n, tabulation \\t), 'textes entre apostrophes', PRINT x; " kg" (le point-virgule
    colle sans espace), message clair quand la virgule manque dans un PRINT.

NOUVEAUTES v2.26 (un langage plus confortable)
    ELSE IF (sur la meme ligne, un seul END) ; FOR i = 0 UNTIL n ... END (n exclu) ; nombres 0xFF, 0b1010, 1e-9 ;
    operateurs bit a bit & | ^ ~ << >> (INT seulement ; decalage de 0 a 63) ; PRINT a, "texte", b ;
    a < b < c est refuse avec une explication ; messages clairs quand les () manquent apres KERNEL ou LAUNCH ;
    un nombre FLOAT trop grand (1e999) est refuse. Les programmes ecrits avant continuent de marcher, sauf
    ceux qui ecrivaient ELSE IF sur une ligne avec deux END (il n'en faut plus qu'un).

NOUVEAUTES v2.25 (aide plus claire, tutoriel 2, bibliotheque expliquee)
    --aide ne montre plus que les commandes ; --help et -h font la meme chose ; --nouveautes affiche l'historique.
    Donner un fichier .py a kuc.py explique que c'est du Python. Nouveaux : docs/TUTORIEL_2.md et
    docs/BIBLIOTHEQUE.md (chaque extrait est un programme teste), section « Grilles 2D et 3D » du guide,
    section « Pourquoi KuC ? » du README. Le langage ne change pas ; les retraits restent libres.

NOUVEAUTES v2.24 (tutoriel et glossaire pour les debutants)
    docs/TUTORIEL.md (10 minutes, pas a pas) et docs/GLOSSAIRE.md (chaque mot de KuC) : tous leurs extraits sont
    des programmes complets, lances par les tests. Les anciens mini_cuda.py et kuda.py ne sont plus dans le depot
    public (kuc.py accepte toujours les anciens noms d'erreurs et de variables). Le langage ne change pas.

NOUVEAUTES v2.23 (point F : paquet ouvert, licence Apache-2.0)
    Le projet devient un depot ouvert : README.md, LICENSE (Apache-2.0), NOTICE, CONTRIBUTING.md, CHANGELOG.md,
    docs/ARCHITECTURE.md, integration continue. Les tests (tests/) et les outils (tools/) marchent a plat comme
    dans le depot. Le langage, les kernels et les resultats ne changent pas.

NOUVEAUTES v2.22 (nouveau nom : KuC, Kernel Unified Compiler)
    mini_cuda.py -> kuc.py ; kuda.py -> kuc_api.py ; extension .kuda -> .kuc (toute extension reste acceptee) ;
    variables KUDA_OPENCL_LIB / KUDA_OPENCL_APPAREIL -> KUC_... (les anciennes marchent encore) ;
    ErreurKuda -> ErreurKuc (l'ancien nom reste un alias). Les anciens mini_cuda.py et kuda.py sont de
    petits fichiers qui redirigent vers les nouveaux. Le langage, les kernels et les resultats ne changent pas.

NOUVEAUTES v2.21 (produit de matrices en tuiles : M-leger)
    IMPORT matrices donne aussi matmul_tuiles_i / matmul_tuiles_f : le meme produit que matmul_i / matmul_f
    (meme resultat au bit pres) mais avec des tuiles 16 x 16 en SHARED. A lancer avec un bloc (16, 16).
    python bench_gpu.py mesure les deux (Gflops) et dit si les tuiles gagnent sur ton GPU.

NOUVEAUTES v2.20 (le temps perdu cote Python, mesure sur Colab : les gros tableaux)
    Au LAUNCH, la verification et la conversion des tableaux (INT, FLOAT, FLOAT32, INT32, UINT8) se font
    en C quand tout est correct (avant : une boucle Python par case, 85 % du temps d'un programme
    en C ou sur le GPU). Memes valeurs, memes erreurs, memes messages ; seul le temps change.

NOUVEAUTES v2.19 (mesurer vraiment le GPU contre le C)
    python kuc.py prog.kuc --opencl-seul   n'execute QUE sur l'appareil OpenCL (pas d'emulateur) :
                                             temps du kernel mesure par l'appareil (profilage), sans verification
    --opencl-reel affiche maintenant aussi le temps de noyau seul ; python bench_gpu.py compare GPU, C, emulateur

NOUVEAUTES v2.18 (C2 valide sur un vrai GPU : Tesla T4 sous Colab, 17 kernels identiques a l'emulateur)
    python valider_opencl_reel.py            demos + exemples + bibliotheque + FLOAT32 en gros + fuzz,
                                             tout sur le vrai appareil, avec un resume final
    python fuzz_c.py 4000 7 reel             le fuzzer sur le vrai appareil (programmes sans course)
    Le langage et kuc.py ne changent pas : ce sont de nouveaux outils de validation.

NOUVEAUTES v2.17 (C2 : le .cl tourne sur un VRAI appareil OpenCL ; rien ne change dans le langage)
    python kuc.py --sonde-opencl                  que sait faire cet appareil (GPU, fp64, ATOMIC 64) ?
    python kuc.py --opencl-reel prog.kuc         l'emulateur calcule, puis le .cl tourne sur
                                                        l'appareil et on compare (exemple appareil_reel)
    - Aucune installation : libOpenCL.so est chargee avec ctypes (KUC_OPENCL_LIB pour en imposer une,
      KUC_OPENCL_APPAREIL=n pour choisir l'appareil de la sonde).
    - Pas d'appareil, pas de fp64, bloc trop grand... : message clair, resultat de l'emulateur garde.
    - FLOAT32 : ecart toleré 1e-6 (message "resultat proche") ; entiers et FLOAT : quasi exacts.

NOUVEAUTES v2.16 (E3 : encore plus vite, rien a changer dans tes programmes)
    - Kernels sans WARP_xxx : un planificateur plus leger (les threads ne cedent qu'a un SYNC).
    - Fermetures specialisees pour les formes les plus courantes (variable op variable,
      variable op nombre, t[variable], t[variable + nombre]) et pour l'affectation.
    - Environ 1,3 fois plus vite que la v2.15 (reduction a SYNC, boucle de l'hote). Memes
      resultats, memes erreurs.

NOUVEAUTES v2.15
    1. E2 : les kernels avec SYNC / WARP_xxx vont environ 2 fois plus vite dans l'emulateur
       (compiles en fermetures, comme les kernels sans barriere depuis la v2.13). Meme resultat,
       memes erreurs (toute anomalie est rejouee a l'ancienne). Division et modulo d'entiers
       positifs plus rapides aussi.
    2. C4 : FLOAT32 est un VRAI float dans le .cl (--ecrire-opencl, --opencl) : un kernel qui ne
       mele pas FLOAT32 et FLOAT n'a plus besoin de cl_khr_fp64 (pas de double, litteraux en float
       exact). Un FLOAT32 melange a un FLOAT reste en double (cl_khr_fp64 demande, voulu).
       Pour que / et sqrt soient arrondis comme dans l'emulateur sur un vrai GPU, compiler avec
       -cl-fp32-correctly-rounded-divide-sqrt (dit dans l'en-tete du .cl).
    3. Une difference voulue : un INT converti en FLOAT32 est arrondi EN UNE FOIS (comme (float)n en
       C), plus via un double. Ca ne change quelque chose que pour des entiers > 2^53.
    4. Exemple float32_gpu (--exemples).

NOUVEAUTES v2.14 : deux exemples de plus (--exemples) : warp_par_warp et gros_tableau.

NOUVEAUTES v2.13 (la v2.12 reste compatible ; une seule difference voulue : voir 1.)
    1. W2 : un WARP_xxx est la barriere de SON warp (32 threads consecutifs), plus du bloc entier.
       Il peut donc etre dans un IF ou un WHILE, a condition que toutes les voies d'un meme warp
       y passent (ex. IF warpIdx == 0). Les warps ne s'attendent pas entre eux ; SYNC attend
       toujours tout le bloc. Sinon : erreur "WARP divergent" (voies terminees, a un SYNC ou a un
       autre WARP_xxx). Le detecteur de courses ordonne deux threads du MEME warp par un WARP_xxx,
       jamais deux warps differents (il faut un SYNC). Le C le traduit partout (machine a etats) ;
       l'OpenCL le refuse dans un IF/WHILE (pas de barriere par warp en OpenCL 1.2).
       Demo 38 ; la demo 37 dit maintenant "WARP divergent".
    2. Vitesse : les instructions de l'hote et des kernels sans SYNC ni WARP_xxx sont compilees en
       fermetures Python (3 a 5 fois plus vite) ; en cas d'anomalie l'instruction est rejouee par
       l'ancien chemin, donc memes erreurs, memes lignes et colonnes.
    3. Gros tableaux : un tableau que le kernel ne fait que LIRE n'est plus suivi par le
       detecteur de courses, et les fiches du detecteur sont plus compactes (memoire / 2 a 3).

NOUVEAUTES v2.12 (la v2.11 reste compatible : ses 35 demos sont identiques)
    - Fonctions de warp : x = WARP_SUM(v), WARP_MIN(v), WARP_MAX(v), WARP_ANY(v), WARP_ALL(v),
      WARP_BALLOT(v) (une valeur par warp de 32 threads consecutifs) et WARP_SHFL(v, lane),
      WARP_SHFL_DOWN(v, d), WARP_SHFL_UP(v, d), WARP_SHFL_XOR(v, m) (la valeur d'une autre
      voie ; si elle n'existe pas dans le warp, le thread garde la sienne).
      Une instruction a part (x = WARP_SUM(...), jamais dans une expression), cible = variable
      simple. Comme SYNC : TOUS les threads du bloc doivent y arriver, a la meme ligne, sinon
      erreur "SYNC divergent". Pour le detecteur de courses, un WARP_xxx vaut un SYNC.
      Arguments INT ou FLOAT (FLOAT32 : FLOAT(x)) ; le resultat de ANY/ALL/BALLOT est un INT.
      Interdit dans une FUNC. Emulateur, C (en haut d'un kernel, hors IF/WHILE : sinon repli
      sur l'emulateur avec un avis) et OpenCL (bloc de 1024 threads au plus) donnent le meme resultat.
    - Demos 36 et 37, exemple warp_somme.

NOUVEAUTES v2.11 (la v2.10 reste compatible : ses 35 demos sont identiques)
    - Sortie OpenCL : --ecrire-opencl ecrit opencl/<kernel>.cl pour chaque KERNEL type (du
      OpenCL C 1.2 : un thread = un work-item, un bloc = un work-group, SHARED = __local,
      SYNC = barrier, ATOMIC = atom_*, FUNC = fonctions static). En-tete du fichier : l'ordre
      des arguments pour clSetKernelArg et comment lancer. Comme un kernel CUDA en release :
      AUCUNE verification a l'execution (depassement, hors limites...). On valide donc avec
      l'emulateur, puis on emet le .cl.
    - --opencl : execute le .cl sur le CPU (simulateur : un thread POSIX par work-item,
      ordre identique a l'emulateur). Avec --comparer : meme resultat que l'emulateur ?
      (les programmes qui font une erreur ne sont pas compares : le .cl ne les verifie pas.)
    - Pas encore : PRINT dans un kernel. (FLOAT32 en vraie simple precision : fait en v2.15.)
    - Exemple opencl.

NOUVEAUTES v2.10 (la v2.9 reste compatible : ses 31 demos sont identiques)
    - SHARED 2D : SHARED INT tuile[4][8] puis tuile[ligne][colonne] (lecture, ecriture, ATOMIC).
      Chaque indice est verifie contre SA dimension (tuile[0][8] n'est pas tuile[1][0]).
      Dimensions = entiers constants. LEN(tuile) = lignes * colonnes. Un acces a une seule
      dimension est refuse. Le detecteur de courses nomme la case a plat : tuile[ligne * colonnes + colonne].
    - Warps : warpSize (32), laneIdx (0 a 31, place du thread dans son warp), warpIdx (numero du
      warp dans le bloc). Lecture seule. Pas encore de fonctions de warp (WARP_SUM...).
    - Nouveaux modules : statistiques (moyenne_i/_f, etendue, variance_f, ecart_type_f, covariance_f),
      tri (tri_i/tri_f : UN bloc d'au moins n/2 threads ; est_trie_), images (octets UINT8 :
      luminosite, inverser, seuil, gris, flou_h). 4 nouveaux exemples (tuile, warps, tri, photo).
    - Demos 32 a 35.

NOUVEAUTES v2.9 (la v2.8 reste compatible : ses 28 demos sont identiques)
    - Une FUNC peut LIRE un tableau : FUNC INT somme(INT[] v, INT n). Types permis : INT[], FLOAT[],
      INT32[], UINT8[], FLOAT32[] ; l'argument doit avoir le MEME type de tableau (erreur claire
      avant le lancement sinon). Lecture seule : ecrire v[i] dans une FUNC est refuse. LEN(v)
      marche. Les erreurs (hors limites...) sont signalees a la ligne de la FUNC. En C : meme
      resultat, meme erreur. Cote hote / kernel sans types, chaque case est controlee a l'appel.
    - IMPORT rend visibles les FUNC de la bibliotheque, dans tes kernels et cote hote.
      Nouveaux modules : maths (carre, borner, signe, pgcd, puissance, melange) et tableaux
      (somme, produit_scalaire, minimum, maximum, compter ; en _i et _f). Si ta FUNC porte le
      meme nom qu'une FUNC importee : erreur.
    - --exemples et --bibliotheque. Demos 29 a 31.

NOUVEAUTES v2.8 : FUNC (fonctions pures INT/FLOAT/FLOAT32, RETURN, sans recursion), demos 27-28.
NOUVEAUTES v2.7 : types etroits INT32, UINT8 et FLOAT32 (simple precision), demos 24-26.
NOUVEAUTES v2.6 : IMPORT (bibliotheque de kernels) et kuc_api.py (la meme chose depuis Python).

Pipeline :
    code source -> LEXER -> tokens -> PARSER -> AST -> INTERPRETE (emulateur GPU)
                                                   +-> GENERATEUR DE C -> gcc -> programme natif

NOUVEAUTES v2.5 (la v2.4 reste compatible : ses 20 demos sont identiques)
    - GRILLES 2D ET 3D, comme CUDA : LAUNCH k <<<(3, 3), (2, 2)>>> (...) ; 1 a 3 dimensions.
      Nouvelles variables : threadIdx.x/.y/.z, blockIdx.x/.y/.z, blockDim.x/.y/.z, gridDim.x/.y/.z
      (x varie le plus vite). Les anciennes restent : threadIdx = numero du thread dans le bloc
      (x + y * dim_x + z * dim_x * dim_y), blockIdx = numero du bloc, blockDim = nombre de
      threads par bloc, gridDim = nombre de blocs. Un LAUNCH <<<4, 8>>> donne .x = le numero,
      .y = .z = 0 et les dimensions y, z valent 1. Marche aussi en C (--c, --comparer).
    - Demos 21 (produit de matrices 2D), 22 (cube 3D), 23 (4 dimensions refusees).

NOUVEAUTES v2.4 (la v2.3 reste compatible : ses 19 demos sont identiques)
    - Le C traduit aussi les kernels dont un SYNC est dans un IF ou un WHILE (la reduction en
      arbre, motif le plus courant en CUDA). Chaque thread devient une machine a etats et le
      planificateur est le meme que celui de l'emulateur : un SYNC divergent donne la meme
      erreur. Demo 20 : la reduction typee avec WHILE + SYNC.

NOUVEAUTES v2.3 (la v2.2 reste compatible : ses 16 demos sont identiques)
    - GENERATEUR DE C pour les kernels types : `--c` traduit le kernel en C, le compile
      avec le compilateur de la machine (gcc, cc ou clang), le lance, et rend les
      tableaux modifies. Les erreurs (division par zero, debordement, hors limites...)
      sont IDENTIQUES a celles de l'emulateur (meme texte, meme ligne, meme colonne,
      meme thread). `--comparer` lance les deux et verifie qu'ils sont d'accord.
    - Le C n'a PAS de detecteur de courses : l'emulateur reste l'arbitre. Ordre conseille :
      1) emulateur (python kuc.py prog.kuc) pour prouver l'absence de course,
      2) --comparer pour verifier le C, 3) --c pour aller vite.
    - Traduisible : kernel type, SYNC n'importe ou (v2.4), pas de PRINT dans le kernel. Sinon l'emulateur prend le relais (message "[C] ...").
    - Corrections de 3 ecarts emulateur/C : ABS(INT_MIN) et ATOMIC_ADD refusent de deborder ;
      un INT compare a un FLOAT est converti en FLOAT (comme le fait le C).
    - Demos 17 (reduction typee avec SYNC), 18 (histogramme ATOMIC), 19 (4096 threads).

NOUVEAUTES v2.2 (la v2.1 reste compatible : ses 11 demos sont identiques)
    - TYPES : INT (entier 64 bits, comme `long long` en C) et FLOAT (reel 64 bits,
      comme `double`). Un KERNEL dont les parametres sont types est verifie EN ENTIER
      avant toute execution : l'erreur de type apparait sans lancer le calcul.
      C'est la condition pour generer du C plus tard (le C a besoin de types).
    - Conversions explicites : INT(x) tronque vers zero, FLOAT(x).
    - Depassement d'entier : refuse (au lieu de deborder en silence comme en C),
      dans tout le langage.
    - Les kernels sans types (v2.1) marchent comme avant.

NOUVEAUTES v2.1 (la v2.0 reste compatible : ses 8 demos sont identiques)
    - ECRITURES COMBINEES : ATOMIC_ADD, ATOMIC_MIN, ATOMIC_MAX. Plusieurs threads,
      meme de blocs differents, peuvent combiner leurs valeurs dans la MEME case
      sans course : le resultat ne depend pas de l'ordre. C'est la reponse a
      "deux threads ecrivent dans la meme case, qui gagne ?" -> personne ne gagne,
      on additionne (ou on garde le plus petit / le plus grand).

NOUVEAUTES v2.0 (la v1 reste compatible : ses 3 premieres demos sont identiques)
    - Les erreurs donnent ligne, COLONNE, l'extrait du code et un ^ sous le fautif
    - DETECTEUR DE COURSES DE DONNEES : si deux threads touchent la meme case
      et que l'un des deux ecrit, sans SYNC entre eux -> erreur claire
      (sur un vrai GPU : resultat imprevisible, en silence)
    - PRAGMA unsafe : desactive le detecteur pour le KERNEL qui suit
      (une faute de frappe dans un PRAGMA est une erreur, jamais ignoree)
    - Options : --sans-courses  --version  --aide

Modele d'execution (comme CUDA) :
    LAUNCH kernel <<<nb_blocs, threads_par_bloc>>> (arguments)
    Chaque thread execute le MEME kernel et recoit :
        threadIdx  : son numero dans son bloc
        blockIdx   : le numero de son bloc
        blockDim   : nombre de threads par bloc
        gridDim    : nombre de blocs
    SHARED nom[taille] : memoire partagee par les threads d'un meme bloc
    SYNC               : barriere (equivalent de __syncthreads())

REGLE DES COURSES (v2)
    Deux threads ne peuvent pas acceder a la meme case si l'un des deux
    ECRIT, sauf si un SYNC les separe -- et un SYNC ne separe que les threads
    d'un MEME bloc. Des blocs differents ne peuvent jamais se synchroniser.
    Lire la meme case a plusieurs est toujours permis.

TYPES (v2.2)
    INT    entier signe 64 bits ; deborder est une ERREUR
    FLOAT  reel 64 bits
    INT[] / FLOAT[]  tableaux d'INT / de FLOAT (parametres de kernel)
    Un KERNEL est TYPE si TOUS ses parametres ont un type (au moins un). Les kernels
    sans types marchent comme avant (verification a l'execution seulement).
    Regles d'un kernel type :
      - une variable prend son type a sa premiere affectation et le garde ; elle
        n'existe que dans son bloc (kernel, IF, WHILE), comme en C
      - INT entre dans un FLOAT automatiquement ; FLOAT -> INT demande INT(x)
      - INT / INT = division entiere (vers zero) ; avec un FLOAT = division reelle
      - % n'accepte que des INT ; un indice de tableau doit etre INT
      - SHARED prend un type et une taille constante, au debut du kernel :
        SHARED INT tmp[8]
      - ni ZEROS, ni RANGE, ni tableau litteral dans un kernel type
    Au LAUNCH : INT[] n'accepte que des entiers ; un tableau passe a un FLOAT[] est
    converti EN PLACE en reels ; un meme tableau ne peut pas recevoir deux types.

ECRITURES COMBINEES (v2.1)
    ATOMIC_ADD t[i], v   |   ATOMIC_MIN t[i], v   |   ATOMIC_MAX t[i], v
    Autorise : plusieurs threads (meme de blocs differents) qui font le MEME type
    d'ATOMIC sur la meme case.
    Interdit sans SYNC entre eux : melanger un ATOMIC et un acces simple (lecture ou
    ecriture) sur la meme case, ou deux ATOMIC de types differents.
    Pas de valeur de retour : l'ancienne valeur depend de l'ordre, on ne l'offre pas.
    Flottants : l'addition n'est pas associative, les derniers chiffres peuvent
    varier d'un vrai GPU a l'autre (les entiers sont toujours exacts).

Syntaxe du langage :
    # commentaire
    a = [1, 2, 3]            tableaux (hote)
    a = ZEROS(16)            tableau de 16 zeros
    a = RANGE(16)            0..15      |  RANGE(5, 10) -> 5..9
    PRINT expression
    PRAGMA unsafe            (juste avant un KERNEL)
    KERNEL nom(p1, p2, ...)              (sans types : comme avant)
    KERNEL nom(INT n, FLOAT[] t, ...)    (avec types : verifie avant l'execution)
        ... instructions ...
    END
    LAUNCH nom <<<4, 8>>> (arg1, arg2, ...)
    IF cond ... ELSE ... END
    WHILE cond ... END
    x = expr    |    t[i] = expr
    ATOMIC_ADD t[i], expr    ajoute expr a la case (dans un KERNEL)
    ATOMIC_MIN t[i], expr    garde le plus petit
    ATOMIC_MAX t[i], expr    garde le plus grand
    Operateurs : + - * / %  == != < > <= >=  AND OR NOT
    Fonctions  : ZEROS RANGE LEN MIN MAX ABS SQRT INT(x) FLOAT(x) FLOAT32(x) INT32(x) UINT8(x)
    FUNC TYPE nom(TYPE a, TYPE[] t)  ...  RETURN expr  ...  END       (voir v2.8 / v2.9)
    IMPORT nom                (vecteurs matrices reductions histogrammes maths tableaux statistiques tri images)

Utilisation :
    python3 kuc.py                 -> lance les demos integrees
    python3 kuc.py programme.kuc  -> execute ton fichier
    options : --tokens  --ast  --sans-courses  --version  --aide
    OpenCL :  --ecrire-opencl (ecrit opencl/<kernel>.cl)  --opencl (execute le .cl sur le CPU ;
              avec --comparer : verifie qu'il donne le meme resultat que l'emulateur)
    C :       --c (lancer en C)  --omp (blocs sur plusieurs coeurs, avec --c)
              --comparer (emulateur ET C, verifie qu'ils donnent la meme chose)
              --ecrire-c (ecrit kernel_<nom>.c)  --temps (affiche les temps du C)
    Limite :  --tours-max=NOMBRE (tours maximum d'une boucle WHILE ; 0 = aucune limite ; ou KUC_TOURS_MAX=NOMBRE)
              --delai=SECONDES (temps maximum d'UN LAUNCH, emulateur et C ; 0 = aucune limite ; ou KUC_DELAI=SECONDES)
              --memoire=MO (memoire maximale du programme C, au moins 64 ; 0 = aucune limite ; ou KUC_MEMOIRE=MO)
    Outils :  --pas-a-pas[=THREAD] [--point=LIGNE]  --verifier  --formater  --formater-ecrire  --console
              --tester-bibliotheque [module ...] [--essais=N] [--graine=S]  (emulateur contre C sur la bibliotheque)
              --jouer son.wav (joue un son)  --lecteurs-audio (quels moyens de jouer un son existent ici)
    Suivi :   --suivre=THREAD (ou BLOC:THREAD, ou KERNEL:BLOC:THREAD) : montre ligne par ligne ce que fait UN thread
    Profil :  --profil (a la fin : temps par kernel, preparation, calcul, echange, et des conseils)
"""
import array
import atexit
import hashlib
import math
import os
import re
import shutil
import struct
from array import array as _array_f
import subprocess
import sys
import sysconfig
import tempfile
import time

_SERVEURS_OUVERTS = []


class _Resultat:
    """Ce que renvoie un lancement : returncode et stdout, comme subprocess.run."""
    def __init__(self, returncode, stdout):
        self.returncode, self.stdout, self.stderr = returncode, stdout, ''


def _fermer_serveurs():
    for p in _SERVEURS_OUVERTS:
        try:
            p.stdin.close()
            p.terminate()
        except Exception:
            pass


atexit.register(_fermer_serveurs)
from pprint import pprint

VERSION = "2.39.1"
PRAGMAS_CONNUS = ('unsafe',)
ATOMIQUES = ('ATOMIC_ADD', 'ATOMIC_MIN', 'ATOMIC_MAX')
# Fonctions de warp : x = WARP_SUM(v). Nom -> nombre d'arguments. Une operation de warp est une
# BARRIERE pour tout le bloc (comme SYNC) qui, en plus, echange des valeurs par groupes de 32.
OPS_WARP = {'WARP_SUM': 1, 'WARP_MIN': 1, 'WARP_MAX': 1, 'WARP_ANY': 1, 'WARP_ALL': 1,
            'WARP_BALLOT': 1, 'WARP_SHFL': 2, 'WARP_SHFL_DOWN': 2, 'WARP_SHFL_UP': 2,
            'WARP_SHFL_XOR': 2}
OPS_WARP_ENTIER = ('WARP_ANY', 'WARP_ALL', 'WARP_BALLOT')      # le resultat est toujours un INT
INT_MIN = -2 ** 63          # INT = entier signe 64 bits
INT_MAX = 2 ** 63 - 1
MAX_ITERATIONS = 1_000_000


def lire_tours_max(valeur, origine="tours_max"):
    """v2.34.5 : la limite de tours d'une boucle WHILE (garde-fou contre les boucles infinies).
    Un nombre entier >= 1 ; 0 (ou « illimite ») = aucune limite. Renvoie un entier, 0 = pas de limite."""
    if isinstance(valeur, str):
        t = valeur.strip().lower().replace('_', '').replace(' ', '')
        if t in ('illimite', 'illimitee', 'aucune', 'sans'):
            return 0
        try:
            valeur = int(t)
        except ValueError:
            raise ValueError(f"{origine} : « {valeur} » n'est pas un nombre entier. Exemples : 5000000   ou   0 (pas de limite)")
    if isinstance(valeur, bool) or not isinstance(valeur, int):
        raise ValueError(f"{origine} : il faut un nombre entier (reçu : {valeur!r}). Exemples : 5000000   ou   0 (pas de limite)")
    if valeur < 0:
        raise ValueError(f"{origine} : {valeur} est négatif. Il faut 1 ou plus, ou 0 pour ne mettre aucune limite")
    return valeur


def tours_max_par_defaut():
    """Limite de tours quand rien n'est demandé : la variable d'environnement KUC_TOURS_MAX si elle existe, sinon 1 000 000."""
    v = os.environ.get('KUC_TOURS_MAX')
    if v is None or not v.strip():
        return MAX_ITERATIONS
    return lire_tours_max(v, "KUC_TOURS_MAX")


def lire_delai(valeur, origine="delai"):
    """v2.34.19 : le temps maximum d'UN LAUNCH, en secondes (nombre > 0, decimal permis) ; 0 (ou « illimite ») = aucune limite."""
    if isinstance(valeur, str):
        t = valeur.strip().lower().replace('_', '').replace(' ', '').replace(',', '.')
        if t in ('illimite', 'illimitee', 'aucune', 'sans'):
            return 0
        try:
            valeur = float(t)
        except ValueError:
            raise ValueError(f"{origine} : « {valeur} » n'est pas un nombre de secondes. Exemples : 30   ou   0.5   ou   0 (pas de limite)")
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
        raise ValueError(f"{origine} : il faut un nombre de secondes (reçu : {valeur!r}). Exemples : 30   ou   0 (pas de limite)")
    if valeur != valeur or valeur < 0:
        raise ValueError(f"{origine} : {valeur} n'est pas valable. Il faut un nombre > 0, ou 0 pour ne mettre aucune limite")
    return float(valeur)


def lire_memoire(valeur, origine="memoire"):
    """v2.34.19 : la memoire maximale du programme C, en Mo (entier >= 64) ; 0 (ou « illimite ») = aucune limite."""
    if isinstance(valeur, str):
        t = valeur.strip().lower().replace('_', '').replace(' ', '')
        if t in ('illimite', 'illimitee', 'aucune', 'sans'):
            return 0
        try:
            valeur = int(t)
        except ValueError:
            raise ValueError(f"{origine} : « {valeur} » n'est pas un nombre entier de Mo. Exemples : 512   ou   0 (pas de limite)")
    if isinstance(valeur, bool) or not isinstance(valeur, int):
        raise ValueError(f"{origine} : il faut un nombre entier de Mo (reçu : {valeur!r}). Exemples : 512   ou   0 (pas de limite)")
    if valeur < 0 or 0 < valeur < 64:
        raise ValueError(f"{origine} : {valeur} Mo est trop peu (le programme C a besoin d'au moins 64 Mo pour démarrer). Mets 64 ou plus, ou 0 pour ne mettre aucune limite")
    return valeur


def delai_par_defaut():
    v = os.environ.get('KUC_DELAI')
    return 0 if v is None or not v.strip() else lire_delai(v, "KUC_DELAI")


def memoire_par_defaut():
    v = os.environ.get('KUC_MEMOIRE')
    return 0 if v is None or not v.strip() else lire_memoire(v, "KUC_MEMOIRE")


def message_delai(secondes):
    return (f"un LAUNCH a dépassé la limite de {secondes:g} s et a été arrêté. Si le calcul est voulu, monte la limite : option --delai=SECONDES, "
            f"variable KUC_DELAI=SECONDES, ou Session(..., delai=SECONDES) ; 0 = aucune limite. Sinon, vérifie la taille de la grille et des boucles")


def _limite_memoire_enfant(mo):
    """Fonction a lancer dans le processus enfant (POSIX) : plafonne sa memoire virtuelle a `mo` Mo."""
    def f():
        import resource
        lim = mo * 1024 * 1024
        # v2.36.3 : RLIMIT_DATA (memoire reellement ecrite) et non RLIMIT_AS (memoire virtuelle) : sur Android le
        # programme C reserve beaucoup d'adresses d'avance et s'arretait meme avec 8192 Mo (mesure sur Tecno Camon 19)
        resource.setrlimit(getattr(resource, 'RLIMIT_DATA', resource.RLIMIT_AS), (lim, lim))
    return f


def message_boucle(n):
    """Le message d'une boucle arrêtée par la limite de tours, avec la façon de la changer."""
    return (f"boucle infinie probable : plus de {n:,} tours dans une même boucle WHILE".replace(',', ' ')
            + ". Si la boucle est voulue (long calcul), monte la limite : option --tours-max=NOMBRE, "
              "ou variable KUC_TOURS_MAX=NOMBRE, ou Session(..., tours_max=NOMBRE) ; 0 = aucune limite. "
              "Sinon, vérifie que la condition du WHILE finit par devenir fausse")


import difflib


def _proches(nom, candidats):
    """v2.34.5 : les noms de `candidats` qui ressemblent a `nom` (faute de frappe, majuscule oubliee), le plus proche d'abord."""
    candidats = sorted({c for c in candidats if isinstance(c, str) and c != nom and not c.startswith('__')})
    trouves = [c for c in candidats if c.lower() == nom.lower()]
    for c in difflib.get_close_matches(nom, candidats, n=3, cutoff=0.65):
        if c not in trouves:
            trouves.append(c)
    return trouves[:3]


def suggestion(nom, candidats):
    """« Tu voulais peut-etre 'total' ? » ou une chaine vide s'il n'y a rien qui ressemble."""
    p = _proches(nom, candidats)
    if not p:
        return ""
    if len(p) == 1:
        return f". Tu voulais peut-etre '{p[0]}' ?"
    return ". Tu voulais peut-etre " + " ou ".join(f"'{x}'" for x in p) + " ?"


MOTS_INSTRUCTION = ('PRINT', 'LAUNCH', 'KERNEL', 'IF', 'ELSE', 'END', 'WHILE', 'FOR', 'BREAK', 'CONTINUE', 'SHARED', 'SYNC',
                    'PRAGMA', 'IMPORT', 'FUNC', 'RETURN', 'ATOMIC_ADD', 'ATOMIC_MIN', 'ATOMIC_MAX', 'ECRIRE_IMAGE',
                    'ECRIRE_CSV', 'ECRIRE_SON', 'OUVRIR_VIDEO', 'AJOUTER_IMAGE', 'FERMER_VIDEO', 'EFFACER', 'SLEEP', 'GROUPE', 'LOCAL')


def _fonctions_connues(utilisateur=()):
    """Les noms de fonctions que KuC comprend sans bibliotheque (+ celles du programme)."""
    base = {'ABS', 'CAR', 'COPIE', 'EFFACER', 'FIXE', 'FLOAT', 'FLOAT32', 'INT', 'LEN', 'MAX', 'MIN', 'RANGE', 'SLEEP', 'SQRT', 'ZEROS'}
    return base | set(FICHIERS_HOTE) | set(OPS_WARP) | set(BORNES_ETROITES) | set(utilisateur)


def _bibliotheque_de(nom):
    """Le nom de la bibliotheque qui definit la fonction ou le kernel `nom`, ou None."""
    motif = re.compile(r'^\s*(?:FUNC\s+\w+\s+|KERNEL\s+)' + re.escape(nom) + r'\s*\(', re.M)
    for lib, texte in BIBLIOTHEQUE.items():
        if motif.search(texte):
            return lib
    return None


def message_fonction_inconnue(nom, utilisateur=()):
    lib = _bibliotheque_de(nom)
    if lib:
        return (f"fonction inconnue '{nom}' : elle fait partie de la bibliotheque '{lib}'. "
                f"Ajoute  IMPORT {lib}  en haut du programme")
    return f"fonction inconnue '{nom}'" + suggestion(nom, _fonctions_connues(utilisateur))
MSG_WARP_DIVERGENT = ("WARP divergent : tous les threads d'un warp doivent arriver au meme WARP_xxx "
                      "(certains ont termine, attendent a un SYNC ou sont a un autre WARP_xxx : "
                      "deadlock sur un vrai GPU)")


# ======================================================================
# ERREURS
# ======================================================================
class ErreurKuc(Exception):
    """Erreur de syntaxe ou d'execution : ligne, colonne, thread concerne."""

    def __init__(self, message, ligne=None, ctx=None, col=None):
        super().__init__(message)
        self.message = message
        self.ligne = ligne
        self.ctx = ctx
        self.col = col

    def __str__(self):
        parties = []
        if self.ligne is not None:
            texte = f"ligne {self.ligne}"
            if self.col is not None:
                texte += f", col {self.col}"
            parties.append(texte)
        if self.ctx:
            parties.append(self.ctx)
        if parties:
            return f"[{' | '.join(parties)}] {self.message}"
        return self.message

    def avec_source(self, source):
        """Message complet : l'erreur, la ligne fautive, et un ^ dessous."""
        texte = f"ERREUR : {self}"
        if self.ligne is None:
            return texte
        lignes = source.split('\n')
        if not (1 <= self.ligne <= len(lignes)):
            return texte
        contenu = lignes[self.ligne - 1].rstrip('\r')
        num = str(self.ligne)
        texte += f"\n  {num} | {contenu}"
        if self.col is not None:
            marge = ''.join('\t' if c == '\t' else ' ' for c in contenu[:self.col - 1])
            marge += ' ' * max(0, self.col - 1 - len(marge))
            texte += f"\n  {' ' * len(num)} | {marge}^"
        colle = re.search(r'[0-9)\]]([A-Z_]{2,})\b', contenu)           # v2.34.10 : « 0FOR » : un mot du langage colle a un chiffre
        if colle and colle.group(1) in MOTS_INSTRUCTION and 'colle' not in str(self):
            texte += (f"\n  Indice : « {colle.group(0)} » est colle : il manque un espace ou un retour a la ligne "
                      f"avant {colle.group(1)}.")
        return texte


# ======================================================================
# 1. LEXER
# ======================================================================
TOKENS = [
    ('COMMENT', r'#[^\n]*'),
    ('NOMBRE', r'0[xX][0-9a-fA-F]+|0[bB][01]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?'),
    ('TEXTE', r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\''),
    # Les mots-cles AVANT IDENT, avec \b pour ne pas avaler "ENDING" etc.
    ('MOT_CLE', r'\b(?:KERNEL|LAUNCH|IF|ELSE|END|WHILE|FOR|BREAK|CONTINUE|PRINT|SHARED|SYNC|PRAGMA|WARP_SHFL_DOWN|WARP_SHFL_UP|WARP_SHFL_XOR|WARP_SHFL|WARP_SUM|WARP_MIN|WARP_MAX|WARP_ANY|WARP_ALL|WARP_BALLOT|ATOMIC_ADD|ATOMIC_MIN|ATOMIC_MAX|INT32|UINT8|FLOAT32|COMPLEX|INT|FLOAT|AND|OR|NOT|IMPORT|FUNC|RETURN)\b'),
    ('IDENT', r'(?:threadIdx|blockIdx|blockDim|gridDim)\.[xyz]\b|[A-Za-z_][A-Za-z_0-9]*'),
    # Les symboles longs (<<<, >>>, ==...) AVANT les symboles courts
    ('SYMBOLE', r'<<<|>>>|<<|>>|==|!=|<=|>=|[+\-*/%<>=\[\](),;&|^~]'),
    ('NEWLINE', r'\r\n|\n|\r|\x0b|\x0c|\x85|\u2028|\u2029'),
    ('ESPACE', r'[ \t]+'),
]

REGEX = re.compile('|'.join(f'(?P<{nom}>{rx})' for nom, rx in TOKENS))


FINS_DE_LIGNE = re.compile(r'\r\n|\r|\x0b|\x0c|\x85|\u2028|\u2029')


def fins_de_ligne(texte):
    """Ramene toutes les fins de ligne (\\r\\n, \\r seul des vieux editeurs, \\u2028...) a \\n : les numeros de ligne restent justes."""
    return FINS_DE_LIGNE.sub('\n', texte)


def lexer(code):
    """Transforme le texte en liste de (type, valeur, ligne, colonne)."""
    tokens = []
    pos = 0
    ligne = 1
    debut_ligne = 0
    while pos < len(code):
        m = REGEX.match(code, pos)
        col = pos - debut_ligne + 1
        if not m:
            if code[pos] in '"\'':
                raise ErreurKuc(f"texte non ferme : il manque le guillemet {code[pos]} de fin sur la meme ligne",
                                ligne, None, col)
            if code[pos] == '.':
                debut = pos
                while debut > 0 and (code[debut - 1].isalnum() or code[debut - 1] == '_'):
                    debut -= 1
                mot = code[debut:pos]
                for vrai in ('threadIdx', 'blockIdx', 'blockDim', 'gridDim'):
                    if mot and mot != vrai and mot.lower() == vrai.lower():
                        raise ErreurKuc(f"'{mot}.' : le nom s'ecrit {vrai}.x (ou .y, .z) avec les memes majuscules", ligne, None, col - len(mot))
            raise ErreurKuc(f"caractere inconnu '{code[pos]}'", ligne, None, col)
        type_token = m.lastgroup
        valeur = m.group()
        if type_token == 'NEWLINE':
            ligne += 1
            debut_ligne = m.end()
        elif type_token not in ('ESPACE', 'COMMENT'):
            tokens.append((type_token, valeur, ligne, col))
        pos = m.end()
    return tokens


# ======================================================================
# 2. PARSER (descente recursive) -> AST en tuples
# ======================================================================
# Une "pos" est un couple (ligne, colonne).
# Expressions :
#   ('num', v)  ('list', [exprs])  ('un', op, e)
#   ('var', nom, pos)  ('idx', base, indice, pos)
#   ('bin', op, g, d, pos_operateur)  ('call', nom, [args], pos)
# Instructions (le dernier element est toujours la pos) :
#   ('assign', cible, expr, pos)  ('print', expr, pos)  ('sync', pos)
#   ('shared', nom, taille, type, pos)  ('if', cond, alors, sinon, pos)
#   ('while', cond, corps, pos)
#   ('atomic', op, cible, expr, pos)      op = 'ADD' | 'MIN' | 'MAX'
#   ('warp', variable, op, [args], pos)   op = 'WARP_SUM' ... (voir OPS_WARP)
# Haut niveau :
#   ('kernel', nom, params, corps, pos)   params = [(nom, type ou None)]
#       type : 'INT' | 'FLOAT' | 'INT[]' | 'FLOAT[]'
#   ('launch', nom, grille, bloc, args, pos)
#   ('pragma', nom, pos)

ErreurKuda = ErreurKuc          # ancien nom (avant v2.22)


# ======================================================================
# 2bis. COMPLEX (v2.35.0) : le type est reecrit en deux FLOAT AVANT l'emulateur, le C et l'OpenCL
# ======================================================================
# Un COMPLEX n'existe que dans les KERNEL. Regles (les memes pour les 3 generateurs, puisqu'ils ne voient que des FLOAT) :
#   - parametre  COMPLEX[] z   -> FLOAT[] z : paires entrelacees [re0, im0, re1, im1, ...] (z[i] = cases 2i et 2i+1) ;
#   - variable locale complexe : creee par une affectation complexe (z = COMPLEX(a, b)) ; z -> z__re et z__im ;
#   - operateurs + - * / et - unaire, == et != ; un reel (INT ou FLOAT) se melange a un complexe (partie imaginaire 0) ;
#   - COMPLEX(a, b), RE(z), IM(z), CONJ(z), ABS(z) (= module) ;
#   - multiplication : (ar*br - ai*bi, ar*bi + ai*br) ; division : d = br*br + bi*bi ; ((ar*br + ai*bi)/d, (ai*br - ar*bi)/d).
# Pas (encore) : COMPLEX en parametre scalaire, dans une FUNC, un SHARED, un ATOMIC, un PRINT, ni dans le programme principal.
class _DesucrerComplexe:
    OPS = ('+', '-', '*', '/')

    def __init__(self, nom_kernel):
        self.nom_kernel = nom_kernel
        self.env = {}                 # nom -> 'C' (scalaire complexe) ou 'CA' (tableau de complexes)
        self.pre = []
        self.interdit = None          # message : pas d'instruction preparatoire permise (conditions)
        self.n = 0

    # -------- utilitaires
    @staticmethod
    def pos_de(e, defaut):
        if e and e[0] in ('var',) and len(e) > 2:
            return e[2]
        if e and e[0] in ('bin',) and len(e) > 4:
            return e[4]
        if e and e[0] in ('idx', 'call') and len(e) > 3:
            return e[-1] if isinstance(e[-1], tuple) else defaut
        return defaut

    def erreur(self, msg, pos):
        return ErreurKuc(msg, pos[0], None, pos[1])

    def flt(self, e, p):
        if e[0] == 'num' and isinstance(e[1], float):
            return e
        return ('call', 'FLOAT', [e], p)

    def nouveau(self):
        self.n += 1
        return self.n

    def emettre(self, nom, valeur, p):
        if self.interdit:
            raise self.erreur(self.interdit, p)
        self.pre.append(('assign', ('var', nom, p), self.flt(valeur, p), p))
        return ('var', nom, p)

    def simple(self, e):
        if e[0] == 'num':
            return True
        if e[0] == 'var':
            return True
        if e[0] == 'idx' and e[1][0] == 'var' and self.indice_simple(e[2]):
            return True
        return False

    def indice_simple(self, i):
        if i[0] in ('num', 'var'):
            return True
        if i[0] == 'bin' and i[1] in ('+', '-', '*'):
            return self.indice_simple(i[2]) and self.indice_simple(i[3])
        return False

    def est_complexe(self, e):
        k = e[0]
        if k == 'var':
            return self.env.get(e[1]) == 'C'
        if k == 'idx':
            return e[1][0] == 'var' and self.env.get(e[1][1]) == 'CA'
        if k == 'call':
            return e[1] in ('COMPLEX', 'CONJ')
        if k == 'un':
            return e[1] == '-' and self.est_complexe(e[2])
        if k == 'bin':
            return e[1] in self.OPS and (self.est_complexe(e[2]) or self.est_complexe(e[3]))
        return False

    def references(self, e, noms):
        if isinstance(e, tuple):
            if e and e[0] == 'var' and e[1] in noms:
                return True
            return any(self.references(x, noms) for x in e)
        if isinstance(e, list):
            return any(self.references(x, noms) for x in e)
        return False

    # -------- expressions complexes : rendent (re, im)
    def deux(self, tab, i, p):
        base = ('var', tab, p)
        i2 = ('bin', '*', ('num', 2), i, p)
        return (('idx', base, i2, p), ('idx', base, ('bin', '+', i2, ('num', 1), p), p))

    def atome(self, e):
        p = self.pos_de(e, (0, 0))
        re, im = self.cx(e)
        if self.simple(re) and self.simple(im):
            return re, im
        n = self.nouveau()
        return (self.emettre(f'__cx{n}_re', re, p), self.emettre(f'__cx{n}_im', im, p))

    def atome_reel(self, e, p):
        s = self.flt(self.reel(e), p)
        if self.simple(s):
            return s
        return self.emettre(f'__cx{self.nouveau()}_r', s, p)

    def cx(self, e):
        k = e[0]
        p = self.pos_de(e, (0, 0))
        if k == 'var' and self.env.get(e[1]) == 'C':
            return ('var', e[1] + '__re', e[2]), ('var', e[1] + '__im', e[2])
        if k == 'var' and self.env.get(e[1]) == 'CA':
            raise self.erreur(f"'{e[1]}' est un tableau de complexes : ecris {e[1]}[i]", e[2])
        if k == 'idx' and e[1][0] == 'var' and self.env.get(e[1][1]) == 'CA':
            return self.deux(e[1][1], self.reel(e[2]), e[3])
        if k == 'call' and e[1] == 'COMPLEX':
            if len(e[2]) != 2:
                raise self.erreur("COMPLEX(a, b) veut deux nombres : la partie reelle et la partie imaginaire", e[3])
            return self.flt(self.reel(e[2][0]), e[3]), self.flt(self.reel(e[2][1]), e[3])
        if k == 'call' and e[1] == 'CONJ':
            if len(e[2]) != 1:
                raise self.erreur("CONJ(z) veut un seul complexe", e[3])
            re, im = self.cx(e[2][0])
            return re, ('un', '-', im)
        if k == 'un' and e[1] == '-' and self.est_complexe(e[2]):
            re, im = self.cx(e[2])
            return ('un', '-', re), ('un', '-', im)
        if k == 'bin' and e[1] in self.OPS and self.est_complexe(e):
            op = e[1]
            g, d = e[2], e[3]
            cg, cd = self.est_complexe(g), self.est_complexe(d)
            if op in ('+', '-'):
                if cg and cd:
                    (ar, ai), (br, bi) = self.cx(g), self.cx(d)
                    return ('bin', op, ar, br, p), ('bin', op, ai, bi, p)
                if cg:
                    (ar, ai) = self.cx(g)
                    return ('bin', op, ar, self.flt(self.reel(d), p), p), ai
                (br, bi) = self.cx(d)
                s = self.flt(self.reel(g), p)
                return ('bin', op, s, br, p), (bi if op == '+' else ('un', '-', bi))
            if op == '*':
                if cg and cd:
                    (ar, ai), (br, bi) = self.atome(g), self.atome(d)
                    return (('bin', '-', ('bin', '*', ar, br, p), ('bin', '*', ai, bi, p), p),
                            ('bin', '+', ('bin', '*', ar, bi, p), ('bin', '*', ai, br, p), p))
                c, r = (g, d) if cg else (d, g)
                (xr, xi) = self.atome(c)
                s = self.atome_reel(r, p)
                return ('bin', '*', xr, s, p), ('bin', '*', xi, s, p)
            # division
            if cg and not cd:
                (ar, ai) = self.atome(g)
                s = self.atome_reel(d, p)
                return ('bin', '/', ar, s, p), ('bin', '/', ai, s, p)
            if cg:
                (ar, ai) = self.atome(g)
            else:
                ar, ai = self.atome_reel(g, p), ('num', 0.0)
            (br, bi) = self.atome(d)
            dd = self.emettre(f'__cx{self.nouveau()}_d', ('bin', '+', ('bin', '*', br, br, p), ('bin', '*', bi, bi, p), p), p)
            return (('bin', '/', ('bin', '+', ('bin', '*', ar, br, p), ('bin', '*', ai, bi, p), p), dd, p),
                    ('bin', '/', ('bin', '-', ('bin', '*', ai, br, p), ('bin', '*', ar, bi, p), p), dd, p))
        # un reel utilise comme complexe
        return self.flt(self.reel(e), p), ('num', 0.0)

    # -------- expressions reelles (qui peuvent CONTENIR des complexes : RE(z), ABS(z), z == w ...)
    def reel(self, e):
        k = e[0]
        if k in ('num', 'str'):
            return e
        p = self.pos_de(e, (0, 0))
        if k == 'var':
            if self.env.get(e[1]) in ('C', 'CA'):
                raise self.erreur(f"'{e[1]}' est un complexe : utilise RE({e[1]}), IM({e[1]}), ABS({e[1]}) ou une operation complexe", e[2])
            return e
        if k == 'call':
            nom, args = e[1], e[2]
            if nom in ('RE', 'IM') and len(args) == 1 and self.est_complexe(args[0]):
                re, im = self.cx(args[0])
                return re if nom == 'RE' else im
            if nom in ('RE', 'IM') and len(args) == 1:
                raise self.erreur(f"{nom}(x) veut un complexe ; ici l'argument est un nombre reel", e[3])
            if nom == 'ABS' and len(args) == 1 and self.est_complexe(args[0]):
                re, im = self.atome(args[0])
                return ('call', 'SQRT', [('bin', '+', ('bin', '*', re, re, p), ('bin', '*', im, im, p), p)], p)
            if nom in ('COMPLEX', 'CONJ'):
                raise self.erreur(f"{nom}(...) rend un complexe : mets-le dans une variable complexe (z = {nom}(...)) ou prends RE / IM / ABS", e[3])
            if nom == 'LEN' and len(args) == 1 and args[0][0] == 'var' and self.env.get(args[0][1]) == 'CA':
                return ('bin', '/', ('call', 'LEN', [args[0]], p), ('num', 2), p)
            return ('call', nom, [self.reel(a) for a in args], e[3])
        if k == 'bin':
            op = e[1]
            if op in ('==', '!=') and (self.est_complexe(e[2]) or self.est_complexe(e[3])):
                (ar, ai), (br, bi) = self.atome(e[2]), self.atome(e[3])
                if op == '==':
                    return ('bin', 'and', ('bin', '==', ar, br, p), ('bin', '==', ai, bi, p), p)
                return ('bin', 'or', ('bin', '!=', ar, br, p), ('bin', '!=', ai, bi, p), p)
            if op in self.OPS and self.est_complexe(e):
                raise self.erreur("un resultat complexe ne peut pas servir de nombre reel : prends RE(...), IM(...) ou ABS(...)", p)
            if op in ('<', '>', '<=', '>=') and (self.est_complexe(e[2]) or self.est_complexe(e[3])):
                raise self.erreur("on ne compare pas deux complexes avec " + op + " : compare ABS(a) et ABS(b), ou RE / IM", p)
            if op in ('and', 'or'):
                gauche = self.reel(e[2])
                ancien, self.interdit = self.interdit, "dans la partie droite d'un AND / OR, mets d'abord le complexe dans une variable (le calcul serait fait meme si la partie gauche est fausse)"
                try:
                    droite = self.reel(e[3])
                finally:
                    self.interdit = ancien
                return ('bin', op, gauche, droite, e[4])
            return ('bin', op, self.reel(e[2]), self.reel(e[3]), e[4])
        if k == 'un':
            if e[1] == '-' and self.est_complexe(e[2]):
                raise self.erreur("un resultat complexe ne peut pas servir de nombre reel : prends RE(...), IM(...) ou ABS(...)", p)
            return ('un', e[1], self.reel(e[2])) + tuple(e[3:])
        if k == 'idx':
            if e[1][0] == 'var' and self.env.get(e[1][1]) == 'CA':
                raise self.erreur(f"{e[1][1]}[...] est un complexe : utilise RE({e[1][1]}[i]), IM({e[1][1]}[i]) ou ABS({e[1][1]}[i])", e[3])
            return ('idx', e[1], self.reel(e[2]), e[3])
        if k == 'chk':
            return ('chk', self.reel(e[1]), e[2], e[3])
        if k == 'list':
            return ('list', [self.reel(x) for x in e[1]])
        return e

    # -------- instructions
    def condition(self, c):
        ancien, self.interdit = self.interdit, "dans une condition (IF, WHILE), ecris d'abord ce complexe dans une variable : w = a * b ; puis ABS(w) < 1.0"
        try:
            return self.reel(c)
        finally:
            self.interdit = ancien

    def bloc(self, lst):
        sortie = []
        for s in lst:
            sortie.extend(self.instr(s))
        return sortie

    def instr(self, s):
        k = s[0]
        self.pre = []
        if k == 'assign':
            return self.affectation(s)
        if k == 'if':
            c = self.condition(s[1])
            return self.pre + [('if', c, self.bloc(s[2]), self.bloc(s[3]), s[4])]
        if k == 'while':
            c = self.condition(s[1])
            return [('while', c, self.bloc(s[2]), s[3])]
        if k == 'print':
            return self.pre_et(s, lambda: self.sur_print(s))
        if k == 'atomic':
            cible = s[2]
            if cible[0] == 'idx' and cible[1][0] == 'var' and self.env.get(cible[1][1]) == 'CA':
                raise self.erreur("pas d'ATOMIC sur un tableau COMPLEX[] : utilise un tableau FLOAT[]", s[4])
            n = ('atomic', s[1], self.reel(cible), self.reel(s[3]), s[4])
            return self.pre + [n]
        if k == 'warp':
            n = ('warp', s[1], s[2], [self.reel(a) for a in s[3]], s[4])
            return self.pre + [n]
        return [s]

    def pre_et(self, s, f):
        n = f()
        return self.pre + [n]

    def sur_print(self, s):
        if s[1][0] == 'fmt':
            return ('print', ('fmt', [self.reel(x) for x in s[1][1]]), s[2])
        return ('print', self.reel(s[1]), s[2])

    def affectation(self, s):
        cible, valeur, p = s[1], s[2], s[3]
        complexe_cible = (cible[0] == 'var' and (self.env.get(cible[1]) == 'C' or self.est_complexe(valeur))) or \
                         (cible[0] == 'idx' and cible[1][0] == 'var' and self.env.get(cible[1][1]) == 'CA')
        if not complexe_cible:
            if cible[0] == 'var' and self.env.get(cible[1]) == 'CA':
                raise self.erreur(f"'{cible[1]}' est un tableau de complexes : ecris {cible[1]}[i] = ...", p)
            v = self.reel(valeur)
            c = cible if cible[0] == 'var' else ('idx', cible[1], self.reel(cible[2])) + tuple(cible[3:])
            return self.pre + [('assign', c, v, p)]
        if cible[0] == 'var':
            nom = cible[1]
            if self.env.get(nom) is None:
                self.env[nom] = 'C'
            re, im = self.cx(valeur)
            noms = {nom + '__re', nom + '__im'}
            c_re, c_im = ('var', nom + '__re', cible[2]), ('var', nom + '__im', cible[2])
        else:
            tab = cible[1][1]
            re, im = self.cx(valeur)
            noms = {tab}
            c_re, c_im = self.deux(tab, self.reel(cible[2]), cible[3])
        ref = self.references(re, noms) or self.references(im, noms) or \
            (cible[0] == 'idx' and (self.references_tableau(re, noms) or self.references_tableau(im, noms)))
        if ref:        # le membre de droite relit la cible : on calcule d'abord les deux parties
            n = self.nouveau()
            re = self.emettre(f'__cx{n}_re', re, p)
            im = self.emettre(f'__cx{n}_im', im, p)
        return self.pre + [('assign', c_re, self.flt(re, p), p), ('assign', c_im, self.flt(im, p), p)]

    def references_tableau(self, e, noms):
        if isinstance(e, tuple):
            if e and e[0] == 'idx' and e[1][0] == 'var' and e[1][1] in noms:
                return True
            return any(self.references_tableau(x, noms) for x in e)
        if isinstance(e, list):
            return any(self.references_tableau(x, noms) for x in e)
        return False


def _contient_complexe(noeud):
    if isinstance(noeud, tuple):
        if noeud and noeud[0] == 'call' and len(noeud) > 1 and noeud[1] == 'COMPLEX':
            return True
        return any(_contient_complexe(x) for x in noeud)
    if isinstance(noeud, list):
        return any(_contient_complexe(x) for x in noeud)
    if isinstance(noeud, str):
        return noeud in ('COMPLEX', 'COMPLEX[]')
    return False


def desucrer_complexe(noeuds):
    """v2.35.0 : reecrit tous les KERNEL qui emploient COMPLEX en FLOAT (voir le bloc d'explications ci-dessus)."""
    sortie = []
    for n in noeuds:
        if n[0] == 'kernel' and _contient_complexe(n):
            nom, params, corps, pos = n[1], n[2], n[3], n[4]
            d = _DesucrerComplexe(nom)
            nouveaux = []
            for nom_p, typ in params:
                if typ == 'COMPLEX':
                    raise ErreurKuc(f"kernel {nom} : '{nom_p}' ne peut pas etre un COMPLEX seul. Passe deux FLOAT "
                                    f"(partie reelle et imaginaire) et ecris z = COMPLEX(a, b) dans le kernel, "
                                    f"ou un tableau COMPLEX[] {nom_p}", pos[0], None, pos[1])
                if typ == 'COMPLEX[]':
                    d.env[nom_p] = 'CA'
                    nouveaux.append((nom_p, 'FLOAT[]'))
                else:
                    nouveaux.append((nom_p, typ))
            sortie.append(('kernel', nom, nouveaux, d.bloc(corps), pos))
        elif n[0] == 'func' and _contient_complexe(n):
            raise ErreurKuc(f"FUNC {n[1]} : COMPLEX n'est pas encore permis dans une FUNC (seulement dans les KERNEL)",
                            n[-1][0], None, n[-1][1])
        elif n[0] not in ('kernel', 'func') and _contient_complexe(n) and n[0] != 'import':
            p = n[-1] if isinstance(n[-1], tuple) and len(n[-1]) == 2 else (0, 0)
            raise ErreurKuc("COMPLEX s'emploie dans un KERNEL, pas dans le programme principal : "
                            "passe au kernel un tableau COMPLEX[] (paires re, im entrelacees, ex : ZEROS(2 * n))",
                            p[0], None, p[1])
        else:
            sortie.append(n)
    return sortie


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
        self.dims2d = {}        # SHARED 2D du kernel en cours : nom -> (lignes, colonnes)
        self.dans_corps = False  # vrai dans un KERNEL ou une FUNC (LAUNCH n'y est pas permis)
        self.prof_boucle = 0    # nombre de WHILE/FOR ouverts (BREAK/CONTINUE n'ont de sens que dedans)
        self.n_boucle = 0       # numerotation des variables cachees des boucles
        self.locaux = {}        # v2.33.9 : LOCAL v[N] du kernel en cours : nom -> (nom cache, N)
        self.groupes = {}       # v2.33.8 : GROUPE nom(a, b, c) -> liste des noms (developpee dans les LAUNCH)

    # --- outils ---
    def peek(self, decalage=0):
        j = self.i + decalage
        if j < len(self.tokens):
            return self.tokens[j]
        if self.tokens:
            dernier = self.tokens[-1]
            return ('EOF', '', dernier[2], dernier[3] + len(dernier[1]))
        return ('EOF', '', 1, 1)

    def avancer(self):
        tok = self.peek()
        self.i += 1
        return tok

    def est(self, valeur):
        t = self.peek()
        return t[0] in ('MOT_CLE', 'SYMBOLE') and t[1] == valeur

    def accepter(self, valeur):
        """Si le token courant vaut 'valeur', on le consomme et on le rend."""
        if self.est(valeur):
            return self.avancer()
        return None

    def erreur(self, message, tok):
        return ErreurKuc(message, tok[2], None, tok[3])

    def attendre(self, valeur):
        if not self.est(valeur):
            t = self.peek()
            trouve = t[1] if t[0] != 'EOF' else 'fin du fichier'
            raise self.erreur(f"on attendait '{valeur}', on a trouve '{trouve}'", t)
        return self.avancer()

    def attendre_type(self, type_token, description):
        t = self.peek()
        if t[0] != type_token:
            trouve = t[1] if t[0] != 'EOF' else 'fin du fichier'
            raise self.erreur(f"on attendait {description}, on a trouve '{trouve}'", t)
        return self.avancer()

    @staticmethod
    def pos(tok):
        return (tok[2], tok[3])

    # --- structure du programme ---
    def programme(self):
        noeuds = []
        while self.peek()[0] != 'EOF':
            n = self.haut_niveau()
            if isinstance(n, list):          # FOR au niveau de l'hote
                noeuds.extend(n)
            else:
                noeuds.append(n)
        return desucrer_complexe(noeuds)        # v2.35.0 : COMPLEX -> deux FLOAT (seulement les KERNEL qui l'emploient)

    def haut_niveau(self):
        if self.est('PRAGMA'):
            return self.pragma()
        if self.est('KERNEL'):
            return self.kernel()
        if self.est('LAUNCH'):
            return self.launch()
        if self.est('FUNC'):
            return self.fonction()
        if self.est('IMPORT'):
            debut = self.avancer()
            nom = self.attendre_type('IDENT', "un nom de bibliotheque apres IMPORT")[1]
            return ('import', nom, self.pos(debut))
        return self.instruction()

    def pragma(self):
        debut = self.avancer()
        nom_tok = self.attendre_type('IDENT', "un nom de pragma")
        if nom_tok[1] not in PRAGMAS_CONNUS:
            raise self.erreur(
                f"pragma inconnu '{nom_tok[1]}' (connus : {', '.join(PRAGMAS_CONNUS)})", nom_tok)
        if not (self.est('KERNEL') or self.est('PRAGMA')):
            raise self.erreur("PRAGMA doit etre suivi d'un KERNEL", debut)
        return ('pragma', nom_tok[1], self.pos(debut))

    def kernel(self):
        debut = self.avancer()
        self.dims2d = {}
        nom_tok = self.attendre_type('IDENT', "un nom de kernel")
        nom = nom_tok[1]
        if not self.est('('):
            raise self.erreur(f"apres KERNEL {nom} il faut des parentheses pour les parametres, "
                              f"meme vides : KERNEL {nom}() ou KERNEL {nom}(INT n, FLOAT[] x)",
                              nom_tok)
        self.attendre('(')
        params = []
        if not self.est(')'):
            params.append(self.parametre())
            while self.accepter(','):
                params.append(self.parametre())
        self.attendre(')')
        vus = set()
        for nom_p, _typ_p, pos_p in params:
            if nom_p in vus:
                raise ErreurKuc(f"parametre '{nom_p}' en double", pos_p[0], None, pos_p[1])
            vus.add(nom_p)
        for _nom_p, typ_p, pos_p in params:
            if (typ_p is None) != (params[0][1] is None):
                raise ErreurKuc("dans un kernel, ou tous les parametres ont un type "
                                 "(INT, FLOAT, INT32, UINT8, FLOAT32, et leurs versions []), ou aucun",
                                 pos_p[0], None, pos_p[1])
        params = [(nom_p, typ_p) for nom_p, typ_p, _pos in params]
        self.dans_corps = True
        self.locaux = {}
        corps = self.bloc()
        self.locaux = {}
        self.dans_corps = False
        self.attendre('END')
        return ('kernel', nom, params, corps, self.pos(debut))

    def fonction(self):
        """FUNC TYPE nom(TYPE a, TYPE b) ... RETURN expr ... END   (TYPE : INT, FLOAT, FLOAT32)"""
        debut = self.avancer()
        t = self.peek()
        if not (t[0] == 'MOT_CLE' and t[1] in FONC_TYPES):
            raise self.erreur("FUNC doit etre suivi du type rendu (INT, FLOAT ou FLOAT32), "
                              "ex : FUNC INT carre(INT x)", t)
        ret = self.avancer()[1]
        nom = self.attendre_type('IDENT', "un nom de fonction")[1]
        self.attendre('(')
        params = []
        if not self.est(')'):
            params.append(self.parametre())
            while self.accepter(','):
                params.append(self.parametre())
        self.attendre(')')
        vus = set()
        for nom_p, typ_p, pos_p in params:
            if typ_p and typ_p.startswith('COMPLEX'):
                raise ErreurKuc(f"parametre '{nom_p}' de la fonction '{nom}' : COMPLEX n'est pas encore permis dans une FUNC "
                                 f"(seulement dans les KERNEL ; passe deux FLOAT)", pos_p[0], None, pos_p[1])
            if typ_p not in FONC_TYPES and not (typ_p and typ_p.endswith('[]')):
                raise ErreurKuc(f"parametre '{nom_p}' de la fonction '{nom}' : le type est "
                                 f"obligatoire (INT, FLOAT, FLOAT32, ou un tableau : INT[], FLOAT[], "
                                 f"INT32[], UINT8[], FLOAT32[])", pos_p[0], None, pos_p[1])
            if typ_p not in FONC_TYPES and typ_p[:-2] not in TYPES_SCALAIRES:
                raise ErreurKuc(f"parametre '{nom_p}' de la fonction '{nom}' : type inconnu "
                                 f"'{typ_p}'", pos_p[0], None, pos_p[1])
            if nom_p in vus:
                raise ErreurKuc(f"parametre '{nom_p}' en double", pos_p[0], None, pos_p[1])
            vus.add(nom_p)
        self.dans_corps = True
        corps = self.bloc()
        self.dans_corps = False
        self.attendre('END')
        return ('func', nom, [(n, t_) for n, t_, _p in params], ret, corps, self.pos(debut))

    def parametre(self):
        """[INT|FLOAT]['[]'] nom  ->  (nom, type ou None, pos)"""
        t = self.peek()
        typ = None
        if t[0] == 'MOT_CLE' and (t[1] in TYPES_SCALAIRES or t[1] == 'COMPLEX'):
            self.avancer()
            typ = t[1]
            if self.accepter('['):
                self.attendre(']')
                typ += '[]'
        nom_tok = self.attendre_type('IDENT', "un nom de parametre")
        if nom_tok[1] in MOTS_WARP:
            raise self.erreur(f"'{nom_tok[1]}' est un nom reserve (numeros de warp)", nom_tok)
        return (nom_tok[1], typ, self.pos(nom_tok))

    def tuple_devant(self):
        """Vrai si le '(' courant ouvre un tuple (a, b) et non une parenthese (a + b)."""
        profondeur, j = 0, self.i
        while j < len(self.tokens):
            v = self.tokens[j][1]
            if self.tokens[j][0] == 'SYMBOLE':
                if v == '(':
                    profondeur += 1
                elif v == ')':
                    profondeur -= 1
                    if profondeur == 0:
                        return False
                elif v == ',' and profondeur == 1:
                    return True
            j += 1
        return False

    def config(self):
        """Une dimension de LAUNCH : 8   ou   (8, 8)   ou   (4, 4, 2)  (1 a 3 dimensions)."""
        if self.est('(') and self.tuple_devant():
            debut = self.avancer()
            elements = [self.expr()]
            while self.accepter(','):
                elements.append(self.expr())
            self.attendre(')')
            return ('tuple', elements, self.pos(debut))
        return self.expr()

    def local(self, pos):
        """LOCAL INT v[8] : un petit tableau PRIVE a chaque thread (rempli de zeros au depart), de taille constante.
        En interne : un SHARED cache de 8 x 256 cases ; v[i] devient case (threadIdx * 8 + i), avec i verifie contre 8."""
        self.avancer()                                   # le mot LOCAL
        typ = None
        if self.peek()[0] == 'MOT_CLE' and self.peek()[1] in TYPES_SCALAIRES:
            typ = self.avancer()[1]
        nom_tok = self.attendre_type('IDENT', "un nom de tableau apres LOCAL")
        nom = nom_tok[1]
        self.attendre('[')
        tok_t = self.peek()
        taille = self.expr()
        self.attendre(']')
        if taille[0] != 'num' or not isinstance(taille[1], int) or not 1 <= taille[1] <= LOCAL_MAX:
            raise self.erreur(f"la taille d'un LOCAL est un entier constant entre 1 et {LOCAL_MAX} "
                              f"(un petit tableau par thread ; au-dela, utilise un tableau global)", tok_t)
        if nom in self.locaux:
            raise self.erreur(f"le tableau LOCAL '{nom}' existe deja", nom_tok)
        cache = f"__loc_{nom}"
        self.locaux[nom] = (cache, taille[1])
        self.dims2d.pop(nom, None)
        return ('shared', cache, ('num', taille[1] * LOCAL_BLOC), typ, pos)

    def groupe(self):
        """GROUPE agents(ax, ay, ad) : donne un NOM a une liste de tableaux. `LAUNCH k <<<1, 64>>> (agents, n)` est
        alors lu comme `LAUNCH k <<<1, 64>>> (ax, ay, ad, n)`. Rien d'autre ne change : c'est une simple abreviation."""
        mot = self.avancer()
        if self.dans_corps:
            raise self.erreur("GROUPE se declare dans le programme principal, pas dans un KERNEL ni une FUNC", mot)
        nom_tok = self.avancer()
        nom = nom_tok[1]
        if nom in self.groupes:
            raise self.erreur(f"le groupe '{nom}' existe deja", nom_tok)
        self.attendre('(')
        membres = []
        while True:
            t = self.attendre_type('IDENT', "le nom d'un tableau (ou d'un autre groupe) dans GROUPE")
            if t[1] in self.groupes:
                membres.extend(self.groupes[t[1]])
            else:
                membres.append(t[1])
            if not self.accepter(','):
                break
        self.attendre(')')
        self.groupes[nom] = membres
        return []                      # aucune instruction : l'abreviation n'existe qu'a l'analyse

    def launch(self):
        debut = self.avancer()
        nom = self.attendre_type('IDENT', "un nom de kernel")[1]
        self.attendre('<<<')
        grille = self.config()
        self.attendre(',')
        bloc = self.config()
        self.attendre('>>>')
        if not self.est('('):
            raise self.erreur(f"apres >>> il faut des parentheses pour les arguments, meme vides : "
                              f"LAUNCH {nom}<<<...>>>() ou LAUNCH {nom}<<<...>>>(a, b)",
                              self.peek())
        self.attendre('(')
        args = []
        if not self.est(')'):
            args.append(self.expr())
            while self.accepter(','):
                args.append(self.expr())
        self.attendre(')')
        if self.groupes:                 # v2.33.8 : un nom de groupe devient la liste de ses tableaux
            developpes = []
            for a in args:
                if a[0] == 'var' and a[1] in self.groupes:
                    developpes.extend(('var', m, a[2]) for m in self.groupes[a[1]])
                else:
                    developpes.append(a)
            args = developpes
        return ('launch', nom, grille, bloc, args, self.pos(debut))

    def bloc(self):
        instrs = []
        while not (self.est('END') or self.est('ELSE') or self.peek()[0] == 'EOF'):
            r = self.instruction()
            if isinstance(r, list):          # FOR : plusieurs instructions d'un coup
                instrs.extend(r)
            else:
                instrs.append(r)
        return instrs

    def si(self, pos):
        """Apres IF : condition, ALORS, et les ELSE IF de la meme ligne (un seul END pour tous)."""
        cond = self.expr()
        alors = self.bloc()
        sinon = []
        if self.est('ELSE'):
            tok = self.avancer()
            suivant = self.peek()
            if self.est('IF') and suivant[2] == tok[2]:
                self.avancer()
                sinon = [self.si(self.pos(suivant))]
            else:
                sinon = self.bloc()
        return ('if', cond, alors, sinon, pos)

    def pour(self, pos):
        """FOR i = debut UNTIL fin ... END   ==   i = debut ; WHILE i < fin ... i = i + 1 END
        (fin est exclue ; fin est recalculee a chaque tour). UNTIL est un mot du langage
        reconnu ici seulement : on peut toujours appeler une variable 'UNTIL'."""
        nom_tok = self.attendre_type('IDENT', "un nom de variable apres FOR (ex : FOR i = 0 UNTIL n)")
        if nom_tok[1] in MOTS_WARP:
            raise self.erreur(f"'{nom_tok[1]}' est un nom reserve (numeros de warp)", nom_tok)
        self.attendre('=')
        debut = self.expr()
        t = self.peek()
        if not (t[0] == 'IDENT' and t[1] == 'UNTIL'):
            trouve = t[1] if t[0] != 'EOF' else 'fin du fichier'
            raise self.erreur(f"FOR i = debut UNTIL fin : on attendait UNTIL, on a trouve '{trouve}'", t)
        self.avancer()
        fin = self.expr()
        if (debut[0] == 'num' and fin[0] == 'num' and isinstance(debut[1], int) and isinstance(fin[1], int)
                and debut[1] > fin[1]):
            raise self.erreur(f"FOR i = {debut[1]} UNTIL {fin[1]} ne fait aucun tour : un FOR compte vers le HAUT. "
                              f"Pour descendre, ecris FOR i = 0 UNTIL {debut[1]} et utilise {debut[1] - 1} - i", nom_tok)
        self.prof_boucle += 1
        corps = self.bloc()
        self.prof_boucle -= 1
        self.attendre('END')
        p = self.pos(nom_tok)
        var = ('var', nom_tok[1], p)
        pas = ('assign', var, ('bin', '+', var, ('num', 1), p), p)
        return [('assign', var, debut, pos)] + self.fabriquer_boucle(
            ('bin', '<', var, fin, p), corps, pos, pas)

    # --- BREAK / CONTINUE : traduits des la lecture en instructions deja connues ------------
    # Chaque boucle qui en contient recoit deux variables cachees (__brk_N, __cnt_N) :
    # BREAK  -> __brk_N = 1 ; CONTINUE -> __cnt_N = 1 ; ce qui SUIT dans le tour est range dans
    # IF (__brk_N == 0 AND __cnt_N == 0) ; la condition devient (__brk_N == 0 AND cond) ;
    # dans un FOR le pas (i = i + 1) s'execute apres un CONTINUE mais pas apres un BREAK.
    # L'emulateur, le C et l'OpenCL n'ont donc rien de nouveau a savoir.
    def _usage_sauts(self, instrs):
        brk = cnt = False
        for x in instrs:
            if x[0] == 'break':
                brk = True
            elif x[0] == 'continue':
                cnt = True
            elif x[0] == 'if':
                for sous in (x[2], x[3]):
                    b, c = self._usage_sauts(sous)
                    brk, cnt = brk or b, cnt or c
        return brk, cnt

    def _reecrire_sauts(self, instrs, brk, cnt):
        """Rend (nouvelles instructions, 'un saut peut avoir eu lieu')."""
        sortie = []
        for k, x in enumerate(instrs):
            saut = False
            if x[0] in ('break', 'continue'):
                p = x[1]
                nom = brk if x[0] == 'break' else cnt
                sortie.append(('assign', ('var', nom, p), ('num', 1), p))
                saut = True
            elif x[0] == 'if':
                alors, a = self._reecrire_sauts(x[2], brk, cnt)
                sinon, b = self._reecrire_sauts(x[3], brk, cnt)
                sortie.append(('if', x[1], alors, sinon, x[4]))
                saut = a or b
            else:
                sortie.append(x)
            if saut and k + 1 < len(instrs):
                p = x[-1]
                reste, _ = self._reecrire_sauts(instrs[k + 1:], brk, cnt)
                sortie.append(('if', self._garde(brk, cnt, p), reste, [], p))
                return sortie, True
            if saut:
                return sortie, True
        return sortie, False

    @staticmethod
    def _garde(brk, cnt, p):
        tests = [('bin', '==', ('var', n, p), ('num', 0), p) for n in (brk, cnt) if n]
        g = tests[0]
        for t in tests[1:]:
            g = ('bin', 'and', g, t, p)
        return g

    def fabriquer_boucle(self, cond, corps, pos, pas=None):
        """Rend la liste d'instructions d'une boucle (avec BREAK/CONTINUE traduits)."""
        a_brk, a_cnt = self._usage_sauts(corps)
        if not (a_brk or a_cnt):
            return [('while', cond, corps + ([pas] if pas else []), pos)]
        self.n_boucle += 1
        brk = f'__brk_{self.n_boucle}' if a_brk else None
        cnt = f'__cnt_{self.n_boucle}' if a_cnt else None
        nouveau, _ = self._reecrire_sauts(corps, brk, cnt)
        avant = []
        debut_tour = []
        if brk:
            avant.append(('assign', ('var', brk, pos), ('num', 0), pos))
            cond = ('bin', 'and', ('bin', '==', ('var', brk, pos), ('num', 0), pos), cond, pos)
        if cnt:
            debut_tour.append(('assign', ('var', cnt, pos), ('num', 0), pos))
        fin = []
        if pas:
            if brk:     # BREAK : on ne fait pas le pas ; CONTINUE : on le fait
                fin = [('if', ('bin', '==', ('var', brk, pos), ('num', 0), pos), [pas], [], pos)]
            else:
                fin = [pas]
        return avant + [('while', cond, debut_tour + nouveau + fin, pos)]

    ECHAPPEMENTS = {'n': '\n', 't': '\t', '\\': '\\', '"': '"', "'": "'"}

    def item_print(self):
        """Un element de PRINT : x ; y ; z se colle sans espace (comme un « + » de textes)."""
        x = self.expr_texte()
        while self.accepter(';'):
            x = ('cat', x, self.expr_texte())
        return x

    def expr_texte(self):
        """Un texte entre guillemets (\\n = retour a la ligne, \\t = tabulation), ou une expression."""
        t = self.peek()
        if t[0] == 'TEXTE':
            if self.i + 1 < len(self.tokens) and self.tokens[self.i + 1][1] in ('+', '*'):        # "a" + x, "=" * 20 : un texte suivi d'une addition de textes
                return self.expr()
            return self.texte_litteral()
        return self.expr()

    def texte_litteral(self):
        t = self.avancer()
        corps = re.sub(r'\\(.)', lambda m: self.ECHAPPEMENTS.get(m.group(1), m.group(0)), t[1][1:-1])
        return ('str', corps)

    def instruction(self):
        t = self.peek()
        pos = self.pos(t)

        if (t[0] == 'IDENT' and t[1] == 'GROUPE' and self.peek(1)[0] == 'IDENT' and self.peek(2)[1] == '('
                and self.peek(1)[2] == t[2]):
            return self.groupe()            # v2.33.8 : GROUPE agents(ax, ay, ad) -- mot reconnu ici seulement, comme UNTIL

        if (t[0] == 'IDENT' and t[1] == 'LOCAL' and self.dans_corps and
                ((self.peek(1)[0] == 'MOT_CLE' and self.peek(1)[1] in TYPES_SCALAIRES and self.peek(2)[0] == 'IDENT')
                 or (self.peek(1)[0] == 'IDENT' and self.peek(2)[1] == '['))):
            return self.local(pos)          # v2.33.9 : LOCAL INT v[8] -- mot reconnu ici seulement, comme GROUPE et UNTIL

        if self.est('LAUNCH'):          # v2.32.6 : LAUNCH aussi dans une boucle ou un IF du programme principal
            if self.dans_corps:
                raise self.erreur("LAUNCH se lance depuis le programme principal, pas depuis l'interieur "
                                  "d'un KERNEL ou d'une FUNC", t)
            return self.launch()

        if self.accepter('PRINT'):
            premier = self.item_print()
            items = [premier]
            while self.accepter(','):
                items.append(self.item_print())
            dernier = self.tokens[self.i - 1]
            t = self.peek()
            if t[0] != 'EOF' and t[2] == dernier[2]:
                raise self.erreur("dans un PRINT, les valeurs se separent par une virgule "
                                  "(ex : PRINT \"total :\", x) ou se collent avec un point-virgule "
                                  "(ex : PRINT x; \" kg\")", t)
            if len(items) == 1:
                return ('print', premier, pos)
            return ('print', ('fmt', items), pos)

        if self.accepter('FOR'):
            return self.pour(pos)

        if self.accepter('SYNC'):
            return ('sync', pos)

        if self.accepter('RETURN'):
            return ('return', self.expr(), pos)

        if self.accepter('SHARED'):
            typ = None
            if self.peek()[0] == 'MOT_CLE' and self.peek()[1] in TYPES_SCALAIRES:
                typ = self.avancer()[1]
            nom = self.attendre_type('IDENT', "un nom de tableau partage")[1]
            self.attendre('[')
            tok_t = self.peek()
            taille = self.expr()
            self.attendre(']')
            if self.est('['):               # SHARED INT tuile[4][8] : 4 lignes de 8 colonnes
                self.avancer()
                tok_c = self.peek()
                colonnes = self.expr()
                self.attendre(']')
                for tok, d in ((tok_t, taille), (tok_c, colonnes)):
                    if d[0] != 'num' or not isinstance(d[1], int) or d[1] < 1:
                        raise self.erreur("les dimensions d'un SHARED 2D sont des entiers "
                                          "constants >= 1", tok)
                self.dims2d[nom] = (taille[1], colonnes[1])
                taille = ('num', taille[1] * colonnes[1])
            else:
                self.dims2d.pop(nom, None)
            return ('shared', nom, taille, typ, pos)

        if self.accepter('IF'):
            noeud = self.si(pos)
            self.attendre('END')
            return noeud

        if self.accepter('WHILE'):
            cond = self.expr()
            self.prof_boucle += 1
            corps = self.bloc()
            self.prof_boucle -= 1
            self.attendre('END')
            res = self.fabriquer_boucle(cond, corps, pos)
            return res[0] if len(res) == 1 else res

        if t[0] == 'MOT_CLE' and t[1] in ('BREAK', 'CONTINUE'):
            self.avancer()
            if self.prof_boucle == 0:
                raise self.erreur(f"{t[1]} ne s'ecrit que dans un WHILE ou un FOR", t)
            return ('break' if t[1] == 'BREAK' else 'continue', pos)

        if t[0] == 'MOT_CLE' and t[1] in ATOMIQUES:
            self.avancer()
            nom_tok = self.attendre_type('IDENT', f"un tableau apres {t[1]}")
            if not self.est('['):
                raise self.erreur(
                    f"{t[1]} attend une case de tableau (ex : {t[1]} t[i], 1)", nom_tok)
            self.avancer()
            cible = self.suite_indice(nom_tok[1], ('var', nom_tok[1], self.pos(nom_tok)),
                                      self.pos(nom_tok))
            self.attendre(',')
            valeur = self.expr()
            return ('atomic', t[1][len('ATOMIC_'):], cible, valeur, pos)

        if self.est('PRAGMA'):
            raise self.erreur("PRAGMA ne s'ecrit qu'avant un KERNEL, pas a l'interieur", t)

        if t[0] == 'IDENT' and t[1] in FICHIERS_ECRITURE and self.tokens[self.i + 1][1] == '(':
            appel = self.expr()                 # ECRIRE_IMAGE(...) : une instruction a part entiere
            return ('assign', ('var', '_resultat', pos), appel, pos)

        if t[0] == 'IDENT':
            if t[1] in MOTS_WARP:
                raise self.erreur(f"'{t[1]}' est fixe par le systeme : on peut le lire, "
                                  f"pas le modifier", t)
            nom = self.avancer()[1]
            if self.accepter('['):
                cible = self.suite_indice(nom, ('var', nom, pos), pos)
            else:
                cible = ('var', nom, pos)
            if cible[0] == 'var' and self.est('('):
                raise self.erreur(f"« {nom}(...) » : un appel de fonction se range dans une variable "
                                  f"(ex : x = {nom}(1, 2)). Si « {nom} » vient d'une bibliotheque, ecris d'abord "
                                  f"IMPORT nom_de_la_bibliotheque (la liste : python kuc.py --bibliotheque)", self.peek())
            if cible[0] == 'var' and not self.est('=') and self.peek()[0] not in ('EOF', 'NEWLINE'):
                if nom.upper() in MOTS_INSTRUCTION and nom != nom.upper():
                    raise self.erreur(f"« {nom} » : les mots du langage s'ecrivent en MAJUSCULES. Ecris {nom.upper()}", t)
                proches = _proches(nom.upper(), MOTS_INSTRUCTION)
                if proches:
                    raise self.erreur(f"« {nom} » n'est pas un mot du langage. Tu voulais peut-etre {proches[0]} ?", t)
            self.attendre('=')
            if self.peek()[0] == 'MOT_CLE' and self.peek()[1] in OPS_WARP:
                optok = self.avancer()
                op = optok[1]
                if cible[0] != 'var':
                    raise self.erreur(f"le resultat d'un {op} se range dans une variable "
                                      f"simple (pas dans une case de tableau)", optok)
                self.attendre('(')
                args = [self.expr()]
                while self.accepter(','):
                    args.append(self.expr())
                self.attendre(')')
                if len(args) != OPS_WARP[op]:
                    raise self.erreur(f"{op} attend {OPS_WARP[op]} argument(s), pas {len(args)}",
                                      optok)
                suivant = self.peek()
                if suivant[0] != 'EOF' and suivant[1] in ('+', '-', '*', '/', '%'):
                    raise self.erreur(f"{op} ne se combine pas dans une expression : ecris "
                                      f"d'abord x = {op}(...), puis utilise x", suivant)
                return ('warp', nom, op, args, self.pos(optok))
            if self.peek()[0] == 'TEXTE' and cible[0] == 'var':     # rampe = " .:-=+*#%@" (programme principal)
                valeur = self.expr_texte()
                if self.peek()[0] != 'EOF' and self.peek()[2] == self.tokens[self.i - 1][2]:
                    raise self.erreur("un texte se range seul dans une variable", self.peek())
                return ('assign', cible, valeur, pos)
            valeur = self.expr()
            return ('assign', cible, valeur, pos)

        trouve = t[1] if t[0] != 'EOF' else 'fin du fichier'
        raise self.erreur(f"instruction inattendue : '{trouve}'", t)

    # --- expressions (precedence : OR < AND < NOT < comparaison < +- < */% < unaire) ---
    def expr(self):
        return self.ou_()

    def ou_(self):
        gauche = self.et_()
        while self.est('OR'):
            tok = self.avancer()
            gauche = ('bin', 'or', gauche, self.et_(), self.pos(tok))
        return gauche

    def et_(self):
        gauche = self.non_()
        while self.est('AND'):
            tok = self.avancer()
            gauche = ('bin', 'and', gauche, self.non_(), self.pos(tok))
        return gauche

    def non_(self):
        if self.accepter('NOT'):
            return ('un', 'not', self.non_())
        return self.comparaison()

    OPS_CMP = ('==', '!=', '<=', '>=', '<', '>')

    def comparaison(self):
        gauche = self.ou_bit()
        if any(self.est(op) for op in self.OPS_CMP):
            tok = self.avancer()
            gauche = ('bin', tok[1], gauche, self.ou_bit(), self.pos(tok))
            if any(self.est(op) for op in self.OPS_CMP):
                t2 = self.peek()
                raise self.erreur(f"comparaison enchainee : '... {tok[1]} ... {t2[1]} ...' ne fait pas "
                                  f"ce qu'on croit (le resultat 0 ou 1 de la premiere est compare "
                                  f"a la suite). Ecris : (a < b) AND (b < c)", t2)
        return gauche

    # bit a bit, precedence de Python : | < ^ < & < decalages < + -  (et tous > comparaisons)
    def ou_bit(self):
        gauche = self.xou_bit()
        while self.est('|'):
            tok = self.avancer()
            gauche = ('bin', '|', gauche, self.xou_bit(), self.pos(tok))
        return gauche

    def xou_bit(self):
        gauche = self.et_bit()
        while self.est('^'):
            tok = self.avancer()
            gauche = ('bin', '^', gauche, self.et_bit(), self.pos(tok))
        return gauche

    def et_bit(self):
        gauche = self.decalage()
        while self.est('&'):
            tok = self.avancer()
            gauche = ('bin', '&', gauche, self.decalage(), self.pos(tok))
        return gauche

    def decalage(self):
        gauche = self.addition()
        while self.est('<<') or self.est('>>'):
            tok = self.avancer()
            gauche = ('bin', tok[1], gauche, self.addition(), self.pos(tok))
        return gauche

    def addition(self):
        gauche = self.produit()
        while self.est('+') or self.est('-'):
            tok = self.avancer()
            gauche = ('bin', tok[1], gauche, self.produit(), self.pos(tok))
        return gauche

    def produit(self):
        gauche = self.unaire()
        while self.est('*') or self.est('/') or self.est('%'):
            tok = self.avancer()
            gauche = ('bin', tok[1], gauche, self.unaire(), self.pos(tok))
        return gauche

    def unaire(self):
        if self.accepter('-'):
            return ('un', '-', self.unaire())
        if self.accepter('~'):
            return ('un', '~', self.unaire())
        return self.primaire()

    def suite_indice(self, nom, base, pos):
        """Apres le '[' : lit l'indice, ou les DEUX indices d'un SHARED 2D (t[ligne][colonne]).
        Un acces 2D devient un acces 1D ligne * colonnes + colonne, avec chaque indice verifie
        contre SA dimension (noeud 'chk')."""
        tok1 = self.peek()
        i1 = self.expr()
        self.attendre(']')
        if nom in self.locaux:                       # v2.33.9 : v[i] = ... d'un LOCAL
            cache, n = self.locaux[nom]
            plat = ('bin', '+', ('bin', '*', ('var', 'threadIdx', pos), ('num', n), pos), ('chk', i1, n, pos), pos)
            return ('idx', ('var', cache, pos), plat, pos)
        if nom not in self.dims2d:
            return ('idx', base, i1, pos)
        lignes, colonnes = self.dims2d[nom]
        if not self.est('['):
            raise self.erreur(f"'{nom}' est un tableau 2D ({lignes} x {colonnes}) : "
                              f"ecris {nom}[ligne][colonne]", tok1)
        self.avancer()
        tok2 = self.peek()
        i2 = self.expr()
        self.attendre(']')
        p1, p2 = self.pos(tok1), self.pos(tok2)
        plat = ('bin', '+', ('bin', '*', ('chk', i1, lignes, p1), ('num', colonnes), p1),
                ('chk', i2, colonnes, p2), p2)
        return ('idx', base, plat, pos)

    def primaire(self):
        t = self.peek()
        debut = self.pos(t)
        if t[0] == 'MOT_CLE' and t[1] in OPS_WARP:
            raise self.erreur(f"{t[1]} s'ecrit seul, a droite d'une variable : "
                              f"x = {t[1]}(...)", t)
        if t[0] == 'TEXTE':                       # "abc" comme operande d'un « + » de textes (programme principal)
            return self.texte_litteral()
        if t[0] == 'NOMBRE':
            self.avancer()
            txt = t[1].lower()
            if txt.startswith('0x'):
                valeur = int(txt, 16)
            elif txt.startswith('0b'):
                valeur = int(txt, 2)
            elif '.' in txt or 'e' in txt:
                valeur = float(txt)
                if math.isinf(valeur):
                    raise self.erreur("nombre trop grand pour un FLOAT", t)
            else:
                valeur = int(txt)
            if isinstance(valeur, int) and valeur > INT_MAX:
                raise self.erreur(f"nombre trop grand pour un INT (maximum {INT_MAX})", t)
            noeud = ('num', valeur)
        elif self.accepter('('):
            noeud = self.expr()
            self.attendre(')')
        elif self.accepter('['):
            elements = []
            if not self.est(']'):
                elements.append(self.expr())
                while self.accepter(','):
                    elements.append(self.expr())
            self.attendre(']')
            noeud = ('list', elements)
        elif t[0] == 'MOT_CLE' and t[1] == 'COMPLEX':
            # v2.35.0 : COMPLEX(partie_reelle, partie_imaginaire)
            self.avancer()
            self.attendre('(')
            a = self.expr()
            self.attendre(',')
            b = self.expr()
            self.attendre(')')
            noeud = ('call', 'COMPLEX', [a, b], debut)
        elif t[0] == 'MOT_CLE' and t[1] in TYPES_SCALAIRES:
            # conversion explicite : INT(x), FLOAT(x), INT32(x), UINT8(x), FLOAT32(x)
            self.avancer()
            self.attendre('(')
            argument = self.expr()
            self.attendre(')')
            noeud = ('call', t[1], [argument], debut)
        elif t[0] == 'IDENT':
            self.avancer()
            if self.accepter('('):
                args = []
                if not self.est(')'):
                    # CAR(" .:#", i) : le premier argument peut etre un texte entre guillemets
                    args.append(self.expr_texte() if (t[1] == 'CAR' or t[1] in FICHIERS_HOTE) else self.expr())
                    while self.accepter(','):
                        args.append(self.expr())
                self.attendre(')')
                noeud = ('call', t[1], args, debut)
            elif t[1] == 'warpSize':
                noeud = ('num', WARP)
            elif t[1] == 'laneIdx':          # numero du thread dans son warp (0..31)
                noeud = ('bin', '%', ('var', 'threadIdx', debut), ('num', WARP), debut)
            elif t[1] == 'warpIdx':          # numero du warp dans le bloc
                noeud = ('bin', '/', ('var', 'threadIdx', debut), ('num', WARP), debut)
            else:
                noeud = ('var', t[1], debut)
        else:
            trouve = t[1] if t[0] != 'EOF' else 'fin du fichier'
            raise self.erreur(f"expression attendue, on a trouve '{trouve}'", t)

        # acces indexe : a[i], a[i][j]...
        while self.est('['):
            self.avancer()
            if noeud[0] == 'var' and noeud[1] in self.dims2d:
                noeud = self.suite_indice(noeud[1], noeud, debut)
                continue
            indice = self.expr()
            self.attendre(']')
            if noeud[0] == 'var' and noeud[1] in self.locaux:        # v2.33.9 : v[i] d'un LOCAL
                cache, n = self.locaux[noeud[1]]
                plat = ('bin', '+', ('bin', '*', ('var', 'threadIdx', debut), ('num', n), debut),
                        ('chk', indice, n, debut), debut)
                noeud = ('idx', ('var', cache, debut), plat, debut)
                continue
            noeud = ('idx', noeud, indice, debut)
        return noeud


# ======================================================================
# 3. INTERPRETE + EMULATEUR GPU + DETECTEUR DE COURSES
# ======================================================================
# Types : INT et FLOAT sont les types de CALCUL (64 bits). INT32, UINT8 et FLOAT32 sont des
# types de STOCKAGE compacts (tableaux, SHARED, parametres) ; en calcul INT32 et UINT8 sont des
# INT (ranger une valeur hors limites = erreur), et FLOAT32 est un vrai type : chaque operation
# est arrondie en simple precision.
LOCAL_BLOC = 256       # v2.33.9 : un kernel qui a des tableaux LOCAL accepte au plus 256 threads par bloc
LOCAL_MAX = 64         # taille maximale d'un tableau LOCAL (cases par thread)
TYPES_SCALAIRES = ('INT', 'FLOAT', 'INT32', 'UINT8', 'FLOAT32')
FONC_TYPES = ('INT', 'FLOAT', 'FLOAT32')      # types permis pour une FUNC (parametres et resultat)
# fonctions de fichiers (v2.32), programme principal seulement
FICHIERS_HOTE = ('LIRE_IMAGE', 'LARGEUR_IMAGE', 'HAUTEUR_IMAGE', 'ECRIRE_IMAGE',
                 'LIRE_CSV', 'COLONNES_CSV', 'ECRIRE_CSV',
                 'LIRE_SON', 'TAUX_SON', 'ECRIRE_SON',          # v2.34.10
                 'OUVRIR_VIDEO', 'AJOUTER_IMAGE', 'FERMER_VIDEO',   # v2.38.0
                 'SLEEP', 'EFFACER',          # v2.33.2 : attendre, effacer l'ecran (programme principal seulement)
                 'TOUCHE', 'DOIGT', 'DOIGT_X', 'DOIGT_Y')          # v2.36.0 : clavier et doigt (programme principal seulement)
FICHIERS_ECRITURE = ('ECRIRE_IMAGE', 'ECRIRE_CSV', 'ECRIRE_SON', 'OUVRIR_VIDEO', 'AJOUTER_IMAGE', 'FERMER_VIDEO', 'SLEEP', 'EFFACER')
SLEEP_MAX = 60.0                  # SLEEP(s) : au plus 60 secondes d'un coup
NOMS_RESERVES = ('ABS', 'SQRT', 'MIN', 'MAX', 'LEN', 'ZEROS', 'RANGE', 'CAR', 'FIXE', 'COPIE') + FICHIERS_HOTE
# type -> (type C, code array.array, octets)
STOCKAGE = {'INT': ('int64_t', 'q', 8), 'FLOAT': ('double', 'd', 8),
            'INT32': ('int32_t', 'i', 4), 'UINT8': ('uint8_t', 'B', 1),
            'FLOAT32': ('float', 'f', 4)}
def _env_programme_c():
    """v2.37.1 : environnement du programme C. Les threads OpenMP dorment entre deux LAUNCH au lieu d'attendre en
    tournant (mesure sur Tecno : partie 1 de meteo.kuc 45,4 -> 35,9 s). OMP_WAIT_POLICY donne par l'utilisateur est respecte ;
    KUC_OMP_ATTENTE=active redonne l'ancien comportement."""
    env = dict(os.environ)
    if os.environ.get('KUC_OMP_ATTENTE') != 'active':
        env.setdefault('OMP_WAIT_POLICY', 'passive')
    return env


class _Partage:
    """v2.37.0 : un tableau garde dans un FICHIER PROJETE EN MEMOIRE (mmap partage). Le programme C et Python lisent et ecrivent
    la meme memoire : d'un LAUNCH au suivant, plus aucune donnee n'est envoyee ni relue (sur un telephone, ces echanges de fichiers
    coutaient ~30 ms par LAUNCH). S'utilise comme l'array.array qu'il remplace (typecode, len, tolist, tobytes)."""
    def __init__(self, chemin, typecode, n, octets, pool, init=None):
        import mmap
        self.chemin, self.typecode, self.n, self.pool = chemin, typecode, n, pool
        self.octets = octets
        with open(chemin, 'r+b' if os.path.exists(chemin) else 'w+b') as f:
            if os.fstat(f.fileno()).st_size < octets:
                f.truncate(octets)
            self.mm = mmap.mmap(f.fileno(), octets)
        self._base = memoryview(self.mm)
        self._octets_vue = self._base.cast('B')
        self.mv = self._octets_vue.cast(typecode)
        if init is not None:
            self._octets_vue[:] = init

    def __len__(self):
        return self.n

    def tolist(self):
        return self.mv.tolist()

    def tobytes(self):
        return self.mv.tobytes()

    def liberer(self):
        """Rend le fichier a la reserve (reutilise pour un tableau de meme taille : on ne cree ni ne supprime de fichier)."""
        if self.mm is None:
            return
        try:
            self.mv.release()
            self._octets_vue.release()
            self._base.release()
            self.mm.close()
        except (BufferError, ValueError):
            pass
        self.mm = None
        self.pool.setdefault(self.octets, []).append(self.chemin)


BORNES_ETROITES = {'INT32': (-2**31, 2**31 - 1), 'UINT8': (0, 255)}


def valeur(t):
    """Type de calcul d'un type de stockage : INT32/UINT8 -> INT ; le reste ne change pas."""
    return 'INT' if t in BORNES_ETROITES else t


def calcul_c(t):
    """Type de calcul vu par le generateur de C : tout en INT (int64) ou FLOAT (double)."""
    return {'INT32': 'INT', 'UINT8': 'INT', 'FLOAT32': 'FLOAT'}.get(t, t)


def f32(x):
    """Arrondi en simple precision (comme (float)x en C ; debordement -> infini)."""
    try:
        return struct.unpack('=f', struct.pack('=f', x))[0]
    except OverflowError:
        return math.inf if x > 0 else -math.inf


def f32_de(x):
    """Valeur -> FLOAT32. Un INT est arrondi EN UNE FOIS au plus proche (pair en cas d'egalite),
    comme (float)n en C et sur un GPU ; un reel passe par f32 (le double d'abord, puis le float)."""
    if type(x) is int:
        if -16777216 <= x <= 16777216:
            return float(x)
        m = -x if x < 0 else x
        dec = m.bit_length() - 24
        q = m >> dec
        reste = m & ((1 << dec) - 1)
        moitie = 1 << (dec - 1)
        if reste > moitie or (reste == moitie and (q & 1)):
            q += 1
        v = float(q << dec)
        return -v if x < 0 else v
    return f32(float(x))


DIMS_NOMS = tuple(f"{n}.{c}" for n in ('threadIdx', 'blockIdx', 'blockDim', 'gridDim') for c in 'xyz')
WARP = 32            # taille d'un warp (comme CUDA)
MOTS_WARP = ('laneIdx', 'warpIdx', 'warpSize')
POS_TYPES = ('var', 'idx', 'bin', 'call', 'fcall', 'chk')  # les noeuds qui portent une pos a la fin


def div_c(a, b):
    """Division a la C : entiers -> troncature vers zero."""
    if b == 0:
        raise ErreurKuc("division par zero")
    if isinstance(a, int) and isinstance(b, int):
        q = abs(a) // abs(b)
        return -q if (a < 0) != (b < 0) else q
    return a / b


def mod_c(a, b):
    if b == 0:
        raise ErreurKuc("modulo par zero")
    if isinstance(a, int) and isinstance(b, int):
        return a - b * div_c(a, b)
    return math.fmod(a, b)


OPS_BITS = ('&', '|', '^', '<<', '>>')


def op_bits(op, g, d):
    """Operateurs bit a bit sur des INT (emulateur). Decalage : 0 a 63 ; << ne deborde pas."""
    if type(g) is not int or type(d) is not int:
        raise ErreurKuc(f"{op} n'accepte que des INT (entiers)")
    if op == '&':
        return g & d
    if op == '|':
        return g | d
    if op == '^':
        return g ^ d
    if d < 0 or d > 63:
        raise ErreurKuc(f"decalage invalide : {d} (il faut un nombre entre 0 et 63)")
    if op == '<<':
        return entier(g << d)
    return g >> d


# ---------------------------------------------------------------------------
# Fichiers (v2.32) : lire/ecrire des images (PGM, PNG) et des tables (CSV), cote programme principal.
# Regles de securite : un nom de fichier est RELATIF au dossier courant (pas de chemin absolu, pas de ..),
# et on n'ecrase jamais un programme (.kuc, .py).
# ---------------------------------------------------------------------------


def _nom_fichier(nom, ecriture=False):
    if not isinstance(nom, str) or not nom:
        raise ErreurKuc("un nom de fichier est un texte entre guillemets : \"image.pgm\"")
    if os.path.isabs(nom) or nom.startswith(('~', '\\')) or '..' in nom.replace('\\', '/').split('/'):
        raise ErreurKuc(f"nom de fichier refuse : '{nom}' (un nom de fichier est relatif au dossier du "
                        f"programme : pas de chemin absolu, pas de '..')")
    if ecriture and nom.lower().endswith(('.kuc', '.py')):
        raise ErreurKuc(f"ECRIRE refuse d'ecraser un programme : '{nom}'")
    return nom


def _lire_octets(nom):
    nom = _nom_fichier(nom)
    try:
        with open(nom, 'rb') as f:
            return f.read()
    except FileNotFoundError:
        raise ErreurKuc(f"fichier introuvable : '{nom}' (il doit etre dans le dossier d'ou tu lances le programme)")
    except OSError as e:
        raise ErreurKuc(f"lecture impossible de '{nom}' : {e.strerror or e}")


def _pgm_lire(d, nom):
    """PGM 'P2' (texte) ou 'P5' (binaire), 8 ou 16 bits. Rend (largeur, hauteur, pixels)."""
    n = len(d)
    i = 2
    valeurs = []
    while len(valeurs) < 3 and i < n:
        while i < n and d[i:i + 1].isspace():
            i += 1
        if i < n and d[i:i + 1] == b'#':
            while i < n and d[i:i + 1] != b'\n':
                i += 1
            continue
        j = i
        while j < n and not d[j:j + 1].isspace():
            j += 1
        if j > i:
            try:
                valeurs.append(int(d[i:j]))
            except ValueError:
                raise ErreurKuc(f"'{nom}' : en-tete PGM illisible")
        i = j
    if len(valeurs) < 3:
        raise ErreurKuc(f"'{nom}' : en-tete PGM incomplet")
    larg, haut, vmax = valeurs
    if larg <= 0 or haut <= 0 or not 0 < vmax < 65536 or larg * haut > 100_000_000:
        raise ErreurKuc(f"'{nom}' : dimensions PGM invalides ({larg} x {haut}, maximum {vmax})")
    total = larg * haut
    if d[:2] == b'P5':
        i += 1                                    # un seul espace apres le maximum
        if vmax < 256:
            pix = list(d[i:i + total])
        else:
            brut = d[i:i + 2 * total]
            pix = [(brut[2 * k] << 8) | brut[2 * k + 1] for k in range(len(brut) // 2)]
    else:
        try:
            pix = [int(x) for x in d[i:].split()[:total]]
        except ValueError:
            raise ErreurKuc(f"'{nom}' : le PGM contient autre chose que des nombres")
    if len(pix) < total:
        raise ErreurKuc(f"'{nom}' : le PGM annonce {total} pixels, il n'en contient que {len(pix)}")
    return larg, haut, pix


def _png_lire(d, nom):
    """PNG 8 bits sans entrelacement (gris, gris+alpha, RVB, RVBA) -> niveaux de gris."""
    import zlib
    if d[:8] != b'\x89PNG\r\n\x1a\n':
        raise ErreurKuc(f"'{nom}' n'est pas un PNG")
    i = 8
    larg = haut = prof = typ = inter = None
    donnees = []
    while i + 8 <= len(d):
        longueur, genre = struct.unpack('>I4s', d[i:i + 8])
        corps = d[i + 8:i + 8 + longueur]
        if genre == b'IHDR':
            larg, haut, prof, typ, _c, _f, inter = struct.unpack('>IIBBBBB', corps)
        elif genre == b'IDAT':
            donnees.append(corps)
        elif genre == b'IEND':
            break
        i += 12 + longueur
    if larg is None:
        raise ErreurKuc(f"'{nom}' : PNG sans en-tete")
    if prof != 8 or typ not in (0, 2, 4, 6) or inter != 0:
        raise ErreurKuc(f"'{nom}' : seuls les PNG 8 bits sans entrelacement (gris, RVB, avec ou sans "
                        f"transparence) sont lus ; enregistre l'image dans ce format")
    if larg * haut > 100_000_000:
        raise ErreurKuc(f"'{nom}' : image trop grande")
    nc = {0: 1, 2: 3, 4: 2, 6: 4}[typ]
    try:
        brut = zlib.decompress(b''.join(donnees))
    except zlib.error:
        raise ErreurKuc(f"'{nom}' : donnees PNG abimees")
    taille = larg * nc
    if len(brut) < (taille + 1) * haut:
        raise ErreurKuc(f"'{nom}' : donnees PNG incompletes")
    prec = bytearray(taille)
    pixels = []
    p = 0
    for _y in range(haut):
        f = brut[p]
        ligne = bytearray(brut[p + 1:p + 1 + taille])
        p += 1 + taille
        if f == 1:
            for k in range(nc, taille):
                ligne[k] = (ligne[k] + ligne[k - nc]) & 255
        elif f == 2:
            for k in range(taille):
                ligne[k] = (ligne[k] + prec[k]) & 255
        elif f == 3:
            for k in range(taille):
                a = ligne[k - nc] if k >= nc else 0
                ligne[k] = (ligne[k] + ((a + prec[k]) >> 1)) & 255
        elif f == 4:
            for k in range(taille):
                a = ligne[k - nc] if k >= nc else 0
                b = prec[k]
                c = prec[k - nc] if k >= nc else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                ligne[k] = (ligne[k] + pr) & 255
        elif f != 0:
            raise ErreurKuc(f"'{nom}' : filtre PNG inconnu")
        prec = ligne
        if nc in (1, 2):
            pixels.extend(ligne[0::nc])
        else:
            pixels.extend((299 * ligne[k] + 587 * ligne[k + 1] + 114 * ligne[k + 2] + 500) // 1000
                          for k in range(0, taille, nc))
    return larg, haut, [int(v) for v in pixels]


def _image_lire(nom):
    d = _lire_octets(nom)
    if d[:2] in (b'P2', b'P5'):
        return _pgm_lire(d, nom)
    if d[:4] == b'\x89PNG':
        return _png_lire(d, nom)
    raise ErreurKuc(f"'{nom}' : format d'image inconnu (KuC lit le PGM et le PNG)")


def _image_ecrire(nom, tab, larg, haut):
    nom = _nom_fichier(nom, True)
    if not isinstance(tab, list):
        raise ErreurKuc("ECRIRE_IMAGE attend un tableau de pixels")
    if not isinstance(larg, int) or not isinstance(haut, int) or larg <= 0 or haut <= 0:
        raise ErreurKuc("ECRIRE_IMAGE : la largeur et la hauteur sont des entiers > 0")
    if len(tab) < larg * haut:
        raise ErreurKuc(f"ECRIRE_IMAGE : {larg} x {haut} = {larg * haut} pixels, le tableau n'en a que {len(tab)}")
    try:
        octets = bytes(tab[:larg * haut])          # chemin rapide : que des entiers de 0 a 255 (cas normal)
    except (ValueError, TypeError):
        octets = bytes(max(0, min(255, int(v))) for v in tab[:larg * haut])   # flottants, negatifs, > 255 : on borne
    bas = nom.lower()
    if bas.endswith('.pgm'):
        sortie = b'P5\n%d %d\n255\n' % (larg, haut) + octets
    elif bas.endswith('.png'):
        import zlib

        def morceau(genre, corps):
            c = genre + corps
            return struct.pack('>I', len(corps)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
        brut = b''.join(b'\x00' + octets[y * larg:(y + 1) * larg] for y in range(haut))
        sortie = (b'\x89PNG\r\n\x1a\n' + morceau(b'IHDR', struct.pack('>IIBBBBB', larg, haut, 8, 0, 0, 0, 0))
                  + morceau(b'IDAT', zlib.compress(brut, 6)) + morceau(b'IEND', b''))
    else:
        raise ErreurKuc(f"ECRIRE_IMAGE : le nom doit finir par .png ou .pgm (pas '{nom}')")
    try:
        with open(nom, 'wb') as f:
            f.write(sortie)
    except OSError as e:
        raise ErreurKuc(f"ecriture impossible de '{nom}' : {e.strerror or e}")
    return larg * haut


def _csv_nombres(nom):
    texte = _lire_octets(nom).decode('utf-8', 'replace')
    lignes, nb_col = [], 0
    for brute in texte.splitlines():
        ligne = brute.strip()
        if not ligne or ligne.startswith('#'):
            continue
        jetons = [j for j in re.split(r'[;,\s]+', ligne) if j != '']
        ligne_v = []
        for j in jetons:
            try:
                ligne_v.append(int(j))
            except ValueError:
                try:
                    v = float(j)
                except ValueError:
                    v = None
                if v is None or v != v or v in (math.inf, -math.inf):
                    ligne_v = None
                    break
                ligne_v.append(v)
        if ligne_v is None:
            if not lignes:
                continue                              # une premiere ligne de titres est ignoree
            raise ErreurKuc(f"'{nom}' : une ligne contient autre chose que des nombres : {ligne[:40]!r}")
        if not nb_col:
            nb_col = len(ligne_v)
        elif len(ligne_v) != nb_col:
            raise ErreurKuc(f"'{nom}' : les lignes n'ont pas toutes {nb_col} colonne(s)")
        lignes.append(ligne_v)
    return lignes, nb_col


def _csv_ecrire(nom, tab, colonnes):
    nom = _nom_fichier(nom, True)
    if not isinstance(tab, list):
        raise ErreurKuc("ECRIRE_CSV attend un tableau")
    if not isinstance(colonnes, int) or colonnes <= 0:
        raise ErreurKuc("ECRIRE_CSV : le nombre de colonnes est un entier > 0")
    sortie = []
    for k in range(0, len(tab), colonnes):
        sortie.append(','.join(repr(v) if isinstance(v, float) else str(v) for v in tab[k:k + colonnes]))
    try:
        with open(nom, 'w', encoding='utf-8') as f:
            f.write('\n'.join(sortie) + '\n')
    except OSError as e:
        raise ErreurKuc(f"ecriture impossible de '{nom}' : {e.strerror or e}")
    return len(tab)



# ----------------------------------------------------------------------------------------------
# v2.36.0 : TOUCHE() (clavier) et DOIGT() / DOIGT_X() / DOIGT_Y() (doigt). Programme principal seulement.
#   TOUCHE() rend TOUT DE SUITE : le code de la touche pressee (ex : 'a' = 97, Entree = 10, Echap = 27),
#   ou 0 s'il n'y en a pas. Fleches : haut 1001, bas 1002, droite 1003, gauche 1004.
#   Dans un vrai terminal, la touche est lue sans attendre Entree. Sinon (terminal qui ne le permet pas), un
#   fil de lecture prend les lignes tapees : la touche arrive alors a l'appui sur Entree.
#   Pour les tests ou rejouer une partie : kuc.fournir_touches("abc") ou une liste de codes.
#   Le doigt : le programme Python qui lance KuC (pygame...) le renseigne avec kuc.doigt(x, y, appuye=True) ;
#   un programme .kuc lance seul depuis le terminal n'a pas de fenetre : DOIGT() rend alors 0.
# ----------------------------------------------------------------------------------------------
class _Clavier:
    FLECHES = {'A': 1001, 'B': 1002, 'C': 1003, 'D': 1004}

    def __init__(self):
        self.file = []            # codes fournis par le programme Python (tests, rejeu)
        self.tampon = []          # codes lus mais pas encore rendus
        self.mode = None          # 'brut' | 'ligne' | 'aucun'
        self.fd = None
        self.ancien = None
        self.fil = None
        self.lignes = None

    def fournir(self, touches):
        if isinstance(touches, str):
            touches = [ord(c) for c in touches]
        for t in touches:
            if isinstance(t, bool) or not isinstance(t, int) or t < 0:
                raise ErreurKuc("fournir_touches attend un texte ou une liste de codes entiers >= 0")
        self.file.extend(touches)

    def vider(self):
        self.file, self.tampon = [], []

    def _decoder(self, texte):
        i = 0
        while i < len(texte):
            if texte[i] == '\x1b' and i + 2 < len(texte) + 0 and texte[i + 1] in '[O' and texte[i + 2] in self.FLECHES:
                self.tampon.append(self.FLECHES[texte[i + 2]])
                i += 3
            else:
                self.tampon.append(ord(texte[i]))
                i += 1

    def _demarrer(self):
        if self.mode is not None:
            return
        self.mode = 'aucun'
        try:
            if sys.stdin is not None and sys.stdin.isatty():
                import termios
                import tty
                self.fd = sys.stdin.fileno()
                self.ancien = termios.tcgetattr(self.fd)
                tty.setcbreak(self.fd)
                import atexit
                atexit.register(self.rendre)
                self.mode = 'brut'
                return
        except Exception:
            self.fd = None
        try:
            if sys.stdin is not None:
                import queue
                import threading
                self.lignes = queue.Queue()

                def lire():
                    try:
                        for ligne in sys.stdin:
                            self.lignes.put(ligne)
                    except Exception:
                        pass
                self.fil = threading.Thread(target=lire, daemon=True)
                self.fil.start()
                self.mode = 'ligne'
        except Exception:
            self.mode = 'aucun'

    def rendre(self):
        """Remet le terminal comme avant (appele a la sortie du programme)."""
        if self.mode == 'brut' and self.ancien is not None:
            try:
                import termios
                termios.tcsetattr(self.fd, termios.TCSADRAIN, self.ancien)
            except Exception:
                pass
            self.ancien = None

    def lire(self):
        if self.file:
            return self.file.pop(0)
        if not self.tampon:
            self._demarrer()
            try:
                if self.mode == 'brut':
                    import select
                    if select.select([self.fd], [], [], 0)[0]:
                        self._decoder(os.read(self.fd, 16).decode('utf-8', 'replace'))
                elif self.mode == 'ligne':
                    import queue
                    try:
                        self._decoder(self.lignes.get_nowait())
                    except queue.Empty:
                        pass
            except Exception:
                self.mode = 'aucun'
        return self.tampon.pop(0) if self.tampon else 0


_CLAVIER = _Clavier()
_DOIGT = [0, 0, 0]


def fournir_touches(touches):
    """kuc.fournir_touches("abc") : TOUCHE() rendra ces touches, une par appel (tests, rejeu d'une partie)."""
    _CLAVIER.fournir(touches)


def doigt(x, y, appuye=True):
    """kuc.doigt(x, y) : renseigne la position du doigt pour DOIGT_X(), DOIGT_Y() et DOIGT() (programme Python hote)."""
    for v in (x, y):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ErreurKuc("doigt(x, y) attend deux nombres")
    _DOIGT[0], _DOIGT[1], _DOIGT[2] = x, y, 1 if appuye else 0


def doigt_relache():
    """kuc.doigt_relache() : le doigt ne touche plus l'ecran (DOIGT() rend 0, la derniere position reste lisible)."""
    _DOIGT[2] = 0


def _fichier_appel(nom, args, exiger):
    if nom == 'TOUCHE':
        exiger(0)
        return _CLAVIER.lire()
    if nom == 'DOIGT':
        exiger(0)
        return _DOIGT[2]
    if nom in ('DOIGT_X', 'DOIGT_Y'):
        exiger(0)
        return _DOIGT[0 if nom == 'DOIGT_X' else 1]
    if nom == 'SLEEP':
        exiger(1)
        s = args[0]
        if isinstance(s, bool) or not isinstance(s, (int, float)):
            raise ErreurKuc("SLEEP attend un nombre de secondes : SLEEP(0.5)")
        if not s >= 0:                                   # attrape aussi NaN
            raise ErreurKuc("SLEEP attend un nombre >= 0 (secondes)")
        if s > SLEEP_MAX:
            raise ErreurKuc(f"SLEEP : au plus {SLEEP_MAX:g} secondes d'un coup (pour qu'un programme ne semble pas fige)")
        try:
            sys.stdout.flush()
        except Exception:
            pass
        time.sleep(s)
        return 0
    if nom == 'EFFACER':
        exiger(0)
        try:
            if sys.stdout.isatty() or os.environ.get('KUC_ANSI'):
                sys.stdout.write("\x1b[2J\x1b[H")      # efface l'ecran et remet le curseur en haut
                sys.stdout.flush()
        except Exception:
            pass
        return 0
    if nom in ('LIRE_IMAGE', 'LARGEUR_IMAGE', 'HAUTEUR_IMAGE'):
        exiger(1)
        larg, haut, pix = _image_lire(args[0])
        return pix if nom == 'LIRE_IMAGE' else (larg if nom == 'LARGEUR_IMAGE' else haut)
    if nom == 'ECRIRE_IMAGE':
        exiger(4)
        return _image_ecrire(args[0], args[1], args[2], args[3])
    if nom in ('LIRE_CSV', 'COLONNES_CSV'):
        exiger(1)
        lignes, nb = _csv_nombres(args[0])
        return [v for l in lignes for v in l] if nom == 'LIRE_CSV' else nb
    if nom in ('LIRE_SON', 'TAUX_SON'):
        exiger(1)
        if not args[0].lower().endswith('.wav') if isinstance(args[0], str) else False:
            raise ErreurKuc(f"{nom} : le nom doit finir par .wav (pas '{args[0]}')")
        taux, v = _wav_decoder(_lire_octets(args[0]), args[0])
        return v if nom == 'LIRE_SON' else taux
    if nom == 'ECRIRE_SON':
        exiger(3)
        return _son_ecrire(args[0], args[1], args[2])
    if nom in ('OUVRIR_VIDEO', 'AJOUTER_IMAGE', 'FERMER_VIDEO'):          # v2.38.0
        return _video_appel(nom, args)
    exiger(3)
    return _csv_ecrire(args[0], args[1], args[2])


def _msg_types(e):
    """Message d'une operation entre types incompatibles (le plus souvent : un texte et un nombre)."""
    op = e[1] if e is not None and e[0] == 'bin' and isinstance(e[1], str) else None
    base = "operation invalide (types incompatibles)"
    if op == '+':
        return (base + " : on ne peut pas additionner un texte et un nombre. Pour les afficher ensemble, "
                'utilise une virgule (PRINT "total :", x) ou un point-virgule (PRINT "total :"; x)')
    if op in ('-', '/', '%'):
        return base + f" : un texte ne se calcule pas avec « {op} »"
    return base


REPETITION_MAX = 1_000_000          # un texte repete ne depasse pas 1 million de caracteres


def repeter_texte(g, d):
    """"=" * 20 ou 20 * "=" : un texte repete n fois (n entier >= 0, resultat <= REPETITION_MAX)."""
    if isinstance(g, str) and isinstance(d, str):
        raise ErreurKuc('on ne peut pas multiplier un texte par un texte : '
                        'un texte se repete avec un entier (ex : "=" * 20)')
    texte, n = (g, d) if isinstance(g, str) else (d, g)
    if type(n) is not int:
        raise ErreurKuc(f'un texte se repete un nombre ENTIER de fois (ex : "=" * 20), pas {n}')
    if n < 0:
        raise ErreurKuc(f'on ne peut pas repeter un texte {n} fois (le nombre doit etre >= 0)')
    if len(texte) * n > REPETITION_MAX:
        raise ErreurKuc(f'texte trop long : {len(texte) * n} caracteres (maximum {REPETITION_MAX})')
    return texte * n


def entier(r):
    """INT = entier signe 64 bits (comme `long long` en C). On refuse de deborder
    en silence : en C le resultat serait faux ou indefini."""
    if isinstance(r, int) and not (INT_MIN <= r <= INT_MAX):
        raise ErreurKuc(f"depassement d'entier : {r} ne tient pas dans un INT (64 bits signe)")
    return r


def _decrire(v):
    if isinstance(v, list):
        return "un tableau"
    if isinstance(v, float):
        return "FLOAT"
    if isinstance(v, int):
        return "INT"
    return type(v).__name__


class VerificateurTypes:
    """
    Passe STATIQUE sur un KERNEL dont les parametres sont types.

    1. Elle verifie les types AVANT toute execution.
    2. Elle renvoie un corps "elabore" ou chaque conversion INT -> FLOAT sous-entendue
       est rendue explicite (FLOAT(...)). L'emulateur et un futur generateur de C
       voient ainsi exactement la meme chose, et 1 / 2 ne devient jamais 0 par
       accident dans une variable FLOAT.

    Types : 'INT', 'FLOAT', 'FLOAT32' (calcul) ; 'INT32', 'UINT8' (stockage, valent INT en calcul) ;
    et leurs versions tableau 'X[]'.
    """
    COMPARAISONS = ('==', '!=', '<', '>', '<=', '>=')

    def __init__(self, nom_kernel, fonctions=None, fn=None):
        self.nom = nom_kernel
        self.fonctions = fonctions if fonctions is not None else {}   # nom -> (params, ret, corps)
        self.fn = fn               # nom de la FUNC en cours de verification (ou None : kernel)
        self.ret = None
        self.portees = []          # pile de dicts nom -> type (un par bloc)

    def err(self, message, pos):
        etiquette = f"fonction {self.nom}" if self.fn else f"kernel {self.nom}"
        return ErreurKuc(message, pos[0], etiquette, pos[1])

    def fonction(self, noeud):
        _, nom, params, ret, corps, pos = noeud
        if nom in NOMS_RESERVES:
            raise self.err(f"'{nom}' est un nom reserve (fonction predefinie)", pos)
        if nom in self.fonctions:
            raise self.err(f"la fonction '{nom}' existe deja", pos)
        self.ret = ret
        self.portees = [{n: t for n, t in params}]
        corps2 = self.bloc(corps, 0)
        if not self._rend(corps2):
            raise self.err(f"la fonction '{nom}' peut se terminer sans RETURN : finis par un "
                           f"RETURN (ou un IF ... ELSE dont les deux branches finissent par RETURN)",
                           pos)
        self.fonctions[nom] = (params, ret, corps2)
        return ('func', nom, params, ret, corps2, pos)

    def _rend(self, instrs):
        if not instrs:
            return False
        d = instrs[-1]
        if d[0] == 'return':
            return True
        return d[0] == 'if' and self._rend(d[2]) and self._rend(d[3])

    # ---------- structure ----------
    def kernel(self, noeud):
        _, nom, params, corps, pos = noeud
        base = {'threadIdx': 'INT', 'blockIdx': 'INT', 'blockDim': 'INT', 'gridDim': 'INT'}
        base.update({n: 'INT' for n in DIMS_NOMS})
        for nom_p, typ_p in params:
            base[nom_p] = typ_p if typ_p.endswith('[]') else valeur(typ_p)
        self.portees = [base]
        return ('kernel', nom, params, self.bloc(corps, 0), pos)

    def chercher(self, nom):
        for portee in reversed(self.portees):
            if nom in portee:
                return portee[nom]
        return None

    def bloc(self, instrs, niveau):
        self.portees.append({})
        try:
            return [self.instr(s, niveau) for s in instrs]
        finally:
            self.portees.pop()

    def scalaire(self, t, pos):
        if t.endswith('[]'):
            raise self.err("un tableau ne peut pas servir de nombre", pos)

    def ranger(self, cible, valeur_t, e, qui, pos):
        """Range une valeur de type 'valeur_t' dans un emplacement de type 'cible'."""
        valeur = valeur_t
        if cible == valeur:
            return e
        if cible == 'FLOAT' and valeur in ('INT', 'FLOAT32'):
            return ('call', 'FLOAT', [e], pos) if valeur == 'INT' else e
        if cible == 'FLOAT32' and valeur in ('INT', 'FLOAT'):
            return ('call', 'FLOAT32', [e], pos)       # arrondi en simple precision
        if cible in BORNES_ETROITES and valeur == 'INT':
            return ('call', cible, [e], pos)           # controle de plage a l'execution
        raise self.err(f"{qui} : une valeur {valeur} ne s'y range pas "
                       f"(INT(...) tronque un FLOAT en INT)", pos)

    # ---------- instructions ----------
    def instr(self, s, niveau):
        genre = s[0]
        pos = s[-1]

        if self.fn and genre in ('sync', 'shared', 'atomic', 'print', 'warp'):
            raise self.err(f"{'WARP_xxx' if genre == 'warp' else genre.upper()} n'existe pas dans une FUNC (une fonction ne fait que "
                           f"calculer et rendre une valeur)", pos)
        if genre == 'return':
            if not self.fn:
                raise self.err("RETURN n'existe que dans une FUNC", pos)
            t, e2 = self.expr(s[1], pos)
            self.scalaire(t, pos)
            e2 = self.ranger(self.ret, t, e2, f"la fonction '{self.fn}' rend un {self.ret}", pos)
            return ('return', e2, pos)

        if genre == 'assign':
            _, cible, expr, _p = s
            t, e2 = self.expr(expr, pos)
            if t == 'STR':
                raise self.err("un texte (entre guillemets) se range dans une variable du programme principal, "
                               "pas dans un kernel : le kernel calcule des nombres", pos)
            if t.endswith('[]'):
                raise self.err("on ne peut pas copier un tableau dans une variable", pos)
            if cible[0] == 'var':
                nom = cible[1]
                actuel = self.chercher(nom)
                if actuel is None:
                    self.portees[-1][nom] = t
                elif actuel.endswith('[]'):
                    raise self.err(f"'{nom}' est un tableau : on ne peut pas le remplacer", pos)
                else:
                    e2 = self.ranger(actuel, t, e2, f"'{nom}' est {actuel}", pos)
                return ('assign', cible, e2, pos)
            if self.fn:
                raise self.err(f"une FUNC ne modifie pas ses tableaux ('{cible[1][1]}' : lecture "
                               f"seule) ; elle rend une valeur, et c'est le kernel qui range", pos)
            ct, cible2 = self.expr(cible, pos)
            stockage = self.expr(cible[1], pos)[0][:-2]
            e2 = self.ranger(stockage, t, e2, f"le tableau '{cible[1][1]}' contient des {stockage}", pos)
            return ('assign', cible2, e2, pos)

        if genre == 'print':
            t, e2 = self.expr(s[1], pos)
            if t.endswith('[]'):
                raise self.err("PRINT d'un tableau entier n'existe pas dans un kernel "
                               "type : affiche une case", pos)
            return ('print', e2, pos)

        if genre == 'sync':
            return s

        if genre == 'warp':
            _, nom, op, args, _p = s
            nouveaux = []
            for k, a in enumerate(args):
                t, a2 = self.expr(a, pos)
                self.scalaire(t, pos)
                if k == 0 and t not in ('INT', 'FLOAT'):
                    raise self.err(f"{op} attend un INT ou un FLOAT, pas un {t} "
                                   f"(FLOAT(x) convertit un FLOAT32)", pos)
                if k == 1 and t != 'INT':
                    raise self.err(f"le 2e argument de {op} (un numero de voie ou un decalage) "
                                   f"doit etre un INT, pas un {t}", pos)
                if k == 0:
                    rt = 'INT' if op in OPS_WARP_ENTIER else t
                nouveaux.append(a2)
            actuel = self.chercher(nom)
            if actuel is None:
                self.portees[-1][nom] = rt
            elif actuel.endswith('[]'):
                raise self.err(f"'{nom}' est un tableau : on ne peut pas le remplacer", pos)
            elif actuel != rt:
                raise self.err(f"'{nom}' est {actuel} mais {op} rend un {rt}", pos)
            return ('warp', nom, op, nouveaux, pos)

        if genre == 'shared':
            _, nom, taille, typ, _p = s
            mot = 'LOCAL' if nom.startswith('__loc_') else 'SHARED'
            if niveau != 0:
                raise self.err(f"{mot} doit etre au debut du kernel, pas dans un IF ou un WHILE", pos)
            if typ is None:
                raise self.err(f"dans un kernel type, {mot} a besoin d'un type : "
                               f"{mot} INT nom[taille]", pos)
            if taille[0] != 'num' or not isinstance(taille[1], int) or taille[1] < 1:
                raise self.err("la taille d'un SHARED doit etre un entier constant >= 1 "
                               "dans un kernel type", pos)
            if self.chercher(nom) is not None:
                raise self.err(f"'{nom}' existe deja", pos)
            self.portees[-1][nom] = typ + '[]'
            return s

        if genre == 'if':
            _, cond, alors, sinon, _p = s
            t, c2 = self.expr(cond, pos)
            self.scalaire(t, pos)
            return ('if', c2, self.bloc(alors, niveau + 1), self.bloc(sinon, niveau + 1), pos)

        if genre == 'while':
            _, cond, corps, _p = s
            t, c2 = self.expr(cond, pos)
            self.scalaire(t, pos)
            return ('while', c2, self.bloc(corps, niveau + 1), pos)

        if genre == 'atomic':
            _, op, cible, valeur, _p = s
            ct, cible2 = self.expr(cible, pos)
            stockage = self.expr(cible[1], pos)[0][:-2]
            if stockage in ('UINT8', 'FLOAT32'):
                raise self.err(f"ATOMIC_{op} n'accepte que des tableaux INT, INT32 et FLOAT "
                               f"('{cible[1][1]}' contient des {stockage})", pos)
            t, v2 = self.expr(valeur, pos)
            self.scalaire(t, pos)
            v2 = self.ranger(ct, t, v2, f"le tableau '{cible[1][1]}' contient des {ct}", pos)
            if stockage == 'INT32':      # v2.28 : atomiques 32 bits (marchent sur les GPU de telephone)
                v2 = ('call', 'INT32', [v2], pos)        # la valeur doit tenir en 32 bits
                return ('atomic', op, cible2, v2, 'INT32', pos)
            return ('atomic', op, cible2, v2, pos)

        raise self.err(f"instruction inconnue : {genre}", pos)

    # ---------- expressions : renvoient (type, expression elaboree) ----------
    def expr(self, e, pos):
        genre = e[0]
        if genre in POS_TYPES:
            pos = e[-1]

        if genre == 'num':
            return ('FLOAT' if isinstance(e[1], float) else 'INT'), e

        if genre == 'var':
            t = self.chercher(e[1])
            if t is None:
                visibles = [n for p in self.portees for n in p]
                raise self.err(f"variable inconnue '{e[1]}'" + suggestion(e[1], visibles), pos)
            return t, e

        if genre == 'list':
            raise self.err("un tableau litteral n'existe pas dans un kernel type", pos)

        if genre == 'idx':
            bt, b2 = self.expr(e[1], pos)
            if not bt.endswith('[]'):
                raise self.err("on ne peut indexer qu'un tableau", pos)
            it, i2 = self.expr(e[2], pos)
            if it != 'INT':
                raise self.err(f"un indice de tableau doit etre INT, pas {it}", pos)
            return valeur(bt[:-2]), ('idx', b2, i2, e[3])

        if genre == 'str':
            return 'STR', e

        if genre == 'cat':
            t1, x1 = self.expr(e[1], pos)
            t2, x2 = self.expr(e[2], pos)
            for t in (t1, t2):
                if t.endswith('[]'):
                    raise self.err("PRINT d'un tableau entier n'existe pas dans un kernel "
                                   "type : affiche une case", pos)
            return 'STR', ('cat', x1, x2)

        if genre == 'fmt':
            elems = []
            for it in e[1]:
                t, x = self.expr(it, pos)
                if t.endswith('[]'):
                    raise self.err("PRINT d'un tableau entier n'existe pas dans un kernel "
                                   "type : affiche une case", pos)
                elems.append(x)
            return 'STR', ('fmt', elems)

        if genre == 'chk':
            it, i2 = self.expr(e[1], pos)
            if it != 'INT':
                raise self.err(f"un indice de tableau doit etre INT, pas {it}", pos)
            return 'INT', ('chk', i2, e[2], e[3])

        if genre == 'un':
            t, e2 = self.expr(e[2], pos)
            self.scalaire(t, pos)
            if e[1] == '-':
                return t, ('un', '-', e2)
            if e[1] == '~':
                if t != 'INT':
                    raise self.err("~ n'accepte qu'un INT", pos)
                return 'INT', ('un', '~', e2)
            return 'INT', ('un', 'not', e2)

        if genre == 'bin':
            op = e[1]
            tg, g2 = self.expr(e[2], pos)
            td, d2 = self.expr(e[3], pos)
            if 'STR' in (tg, td):
                raise self.err("un texte ne s'utilise pas dans un kernel : le kernel calcule des nombres, "
                               "c'est le programme principal qui fabrique et affiche les textes", pos)
            self.scalaire(tg, pos)
            self.scalaire(td, pos)
            noeud = ('bin', op, g2, d2, e[4])
            if op in ('and', 'or'):
                return 'INT', noeud
            if op == '%' or op in OPS_BITS:
                if tg != 'INT' or td != 'INT':
                    raise self.err(f"{op} n'accepte que des INT", pos)
                return 'INT', noeud
            if tg != td:
                # types differents : INT + FLOAT -> FLOAT ; INT + FLOAT32 -> FLOAT32 ;
                # FLOAT32 + FLOAT -> FLOAT. L'INT est converti explicitement (comme en C).
                res = 'FLOAT' if 'FLOAT' in (tg, td) else 'FLOAT32'
                if tg == 'INT':
                    g2 = ('call', res, [g2], e[4])
                elif td == 'INT':
                    d2 = ('call', res, [d2], e[4])
                noeud = ('bin', op, g2, d2, e[4])
            else:
                res = tg
            if op in self.COMPARAISONS:
                return 'INT', noeud
            if res == 'FLOAT32':       # chaque operation est arrondie en simple precision
                return 'FLOAT32', ('call', 'FLOAT32', [noeud], e[4])
            return res, noeud

        if genre == 'call':
            return self.appel(e, pos)

        raise self.err(f"expression inconnue : {genre}", pos)

    def appel(self, e, pos):
        nom, args, ppos = e[1], e[2], e[3]
        if nom in ('ZEROS', 'RANGE', 'COPIE'):
            raise self.err(f"{nom} n'existe pas dans un kernel type (pas d'allocation "
                           f"dynamique)", pos)
        if nom in FICHIERS_HOTE:
            if nom in ('SLEEP', 'EFFACER', 'TOUCHE', 'DOIGT', 'DOIGT_X', 'DOIGT_Y'):
                raise self.err(f"{nom} ne s'utilise que dans le programme principal (pas dans un KERNEL ni une FUNC)", pos)
            raise self.err(f"{nom} ne s'utilise que dans le programme principal : le kernel calcule, "
                           f"c'est l'hote qui lit et ecrit les fichiers", pos)
        tous = [self.expr(a, pos) for a in args]
        if nom in self.fonctions:
            fparams, fret, _corps = self.fonctions[nom]
            if len(args) != len(fparams):
                raise self.err(f"la fonction {nom} attend {len(fparams)} argument(s), "
                               f"{len(args)} recu(s)", pos)
            args2 = []
            for (pn, pt), (at, a2) in zip(fparams, tous):
                if pt.endswith('[]'):
                    if at != pt:
                        recu = f"un {at}" if at.endswith('[]') else f"un nombre ({at})"
                        raise self.err(f"l'argument '{pn}' de {nom} est un tableau {pt} : on a "
                                       f"recu {recu} (le type du tableau doit etre le meme)", pos)
                    args2.append(a2)
                    continue
                self.scalaire(at, pos)
                args2.append(self.ranger(pt, at, a2, f"l'argument '{pn}' de {nom} est {pt}", pos))
            return fret, ('fcall', nom, args2, ppos)
        if nom == self.fn:
            raise self.err(f"la fonction '{nom}' ne peut pas s'appeler elle-meme (pas de "
                           f"recursion)", pos)

        def exiger(n):
            if len(args) != n:
                raise self.err(f"{nom} attend {n} argument(s), {len(args)} recu(s)", pos)

        if nom == 'FIXE':
            raise self.err("FIXE(x, decimales) ne s'utilise que dans le programme principal (par exemple dans un PRINT), "
                           "pas dans un kernel : le kernel calcule des nombres, c'est l'hote qui les affiche", pos)
        if nom == 'CAR':
            raise self.err("CAR(texte, i) ne s'utilise que dans le programme principal (par exemple dans un PRINT), "
                           "pas dans un kernel : le kernel calcule des nombres, c'est l'hote qui les affiche", pos)
        if nom == 'LEN':
            exiger(1)
            if not tous[0][0].endswith('[]'):
                raise self.err("LEN attend un tableau", pos)
            return 'INT', ('call', nom, [tous[0][1]], ppos)
        if nom in ('INT', 'FLOAT', 'FLOAT32'):
            exiger(1)
            self.scalaire(tous[0][0], pos)
            return nom, ('call', nom, [tous[0][1]], ppos)
        if nom in BORNES_ETROITES:
            exiger(1)
            t0, a0 = tous[0]
            self.scalaire(t0, pos)
            if t0 != 'INT':
                a0 = ('call', 'INT', [a0], ppos)
            return 'INT', ('call', nom, [a0], ppos)
        if nom == 'ABS':
            exiger(1)
            self.scalaire(tous[0][0], pos)
            return tous[0][0], ('call', nom, [tous[0][1]], ppos)
        if nom == 'SQRT':
            exiger(1)
            self.scalaire(tous[0][0], pos)
            if tous[0][0] == 'FLOAT32':
                return 'FLOAT32', ('call', 'FLOAT32', [('call', nom, [tous[0][1]], ppos)], ppos)
            return 'FLOAT', ('call', nom, [tous[0][1]], ppos)
        if nom in ('MIN', 'MAX'):
            exiger(2)
            (t1, a1), (t2, a2) = tous
            self.scalaire(t1, pos)
            self.scalaire(t2, pos)
            if t1 != t2:  # on convertit l'INT, sinon MIN(3, 4.5) resterait INT
                res = 'FLOAT' if 'FLOAT' in (t1, t2) else 'FLOAT32'
                if t1 == 'INT':
                    a1 = ('call', res, [a1], ppos)
                elif t2 == 'INT':
                    a2 = ('call', res, [a2], ppos)
                return res, ('call', nom, [a1, a2], ppos)
            return t1, ('call', nom, [a1, a2], ppos)
        raise self.err(message_fonction_inconnue(nom, getattr(self, 'fonctions', ())), pos)


# ======================================================================
# 3b. GENERATEUR DE C  (kernels types uniquement)
# ======================================================================
# Ordre = numero envoye par le programme C quand il s'arrete sur une erreur.
C_ERREURS = ('add', 'sub', 'mul', 'neg', 'abs', 'div', 'toint', 'div0', 'mod0',
             'oob', 'sqrt', 'nonfini', 'boucle', 'mem', 'diverge', 'etroit', 'dim', 'wdiverge', 'shift', 'shl')

C_PRELUDE = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/mman.h>

typedef struct { int64_t b, t; } Ctx;
static int64_t DBX = 1, DBY = 1, DBZ = 1, DGX = 1, DGY = 1, DGZ = 1;
enum { K_ADD, K_SUB, K_MUL, K_NEG, K_ABS, K_DIV, K_TOINT, K_DIV0, K_MOD0,
       K_OOB, K_SQRT, K_NONFINI, K_BOUCLE, K_MEM, K_DIVERGE, K_ETROIT, K_DIM, K_WDIVERGE, K_SHIFT, K_SHL };

static void fail(const Ctx* c, int kind, int site, int64_t x, int64_t y)
    __attribute__((noreturn));
static void fail(const Ctx* c, int kind, int site, int64_t x, int64_t y) {
    char buf[256];
    int n = snprintf(buf, sizeof buf, "ERR %d %d %lld %lld %lld %lld\n", kind, site,
                     (long long)c->b, (long long)c->t, (long long)x, (long long)y);
    if (n > 0) { ssize_t r = write(1, buf, (size_t)n); (void)r; }
    _exit(3);
}
static inline int64_t bits(double d) { int64_t x; memcpy(&x, &d, 8); return x; }

static inline int64_t add_i(const Ctx* c, int s, int64_t a, int64_t b) {
    int64_t r; if (__builtin_add_overflow(a, b, &r)) fail(c, K_ADD, s, a, b); return r; }
static inline int64_t sub_i(const Ctx* c, int s, int64_t a, int64_t b) {
    int64_t r; if (__builtin_sub_overflow(a, b, &r)) fail(c, K_SUB, s, a, b); return r; }
static inline int64_t mul_i(const Ctx* c, int s, int64_t a, int64_t b) {
    int64_t r; if (__builtin_mul_overflow(a, b, &r)) fail(c, K_MUL, s, a, b); return r; }
static inline int64_t neg_i(const Ctx* c, int s, int64_t a) {
    if (a == INT64_MIN) fail(c, K_NEG, s, a, 0); return -a; }
static inline int64_t abs_i(const Ctx* c, int s, int64_t a) {
    if (a == INT64_MIN) fail(c, K_ABS, s, a, 0); return a < 0 ? -a : a; }
static inline int64_t div_i(const Ctx* c, int s, int64_t a, int64_t b) {
    if (b == 0) fail(c, K_DIV0, s, 0, 0);
    if (a == INT64_MIN && b == -1) fail(c, K_DIV, s, a, b);
    return a / b; }
static inline int64_t mod_i(const Ctx* c, int s, int64_t a, int64_t b) {
    if (b == 0) fail(c, K_MOD0, s, 0, 0);
    if (b == -1) return 0;
    return a % b; }
static inline int64_t shl_i(const Ctx* c, int s, int64_t a, int64_t b) {
    if ((uint64_t)b > 63) fail(c, K_SHIFT, s, b, 0);
    int64_t r = (int64_t)((uint64_t)a << b);
    if ((r >> b) != a) fail(c, K_SHL, s, a, b);
    return r; }
static inline int64_t shr_i(const Ctx* c, int s, int64_t a, int64_t b) {
    if ((uint64_t)b > 63) fail(c, K_SHIFT, s, b, 0);
    return a >> b; }
static inline double div_f(const Ctx* c, int s, double a, double b) {
    if (b == 0.0) fail(c, K_DIV0, s, 0, 0); return a / b; }
static inline double sqrt_f(const Ctx* c, int s, double a) {
    if (a < 0.0) fail(c, K_SQRT, s, 0, 0); return sqrt(a); }
static inline int64_t toint_f(const Ctx* c, int s, double a) {
    if (a != a || a == HUGE_VAL || a == -HUGE_VAL) fail(c, K_NONFINI, s, bits(a), 0);
    if (!(a >= -9223372036854775808.0 && a < 9223372036854775808.0))
        fail(c, K_TOINT, s, bits(a), 0);
    return (int64_t)a; }
static inline int64_t ix(const Ctx* c, int s, int64_t i, int64_t n) {
    if ((uint64_t)i >= (uint64_t)n) fail(c, K_OOB, s, i, n); return i; }
static inline int64_t dim_i(const Ctx* c, int s, int64_t i, int64_t n) {
    if ((uint64_t)i >= (uint64_t)n) fail(c, K_DIM, s, i, n); return i; }
static inline int64_t chk_i32(const Ctx* c, int s, int64_t a) {
    if (a < INT32_MIN || a > INT32_MAX) fail(c, K_ETROIT, s, a, 0); return a; }
static inline int64_t chk_u8(const Ctx* c, int s, int64_t a) {
    if (a < 0 || a > 255) fail(c, K_ETROIT, s, a, 1); return a; }
static inline int64_t min_i(int64_t a, int64_t b) { return (b < a) ? b : a; }
static inline int64_t max_i(int64_t a, int64_t b) { return (b > a) ? b : a; }
static inline double min_f(double a, double b) { return (b < a) ? b : a; }
static inline double max_f(double a, double b) { return (b > a) ? b : a; }

static double maintenant(void) {
    struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec + (double)t.tv_nsec * 1e-9; }
static void lire(void* p, size_t n, FILE* f) {
    if (n && fread(p, 1, n, f) != n) _exit(2); }
'''


class NonCompilable(Exception):
    """Ce kernel ne peut pas etre traduit en C : l'emulateur le lance a la place."""


def _ident(nom):
    return ''.join(ch if (ch.isascii() and (ch.isalnum() or ch == '_')) else f'_u{ord(ch):x}_'
                   for ch in nom)


CTYPE = {t: v[0] for t, v in STOCKAGE.items()}


class GenerateurC:
    """
    Traduit un KERNEL type (deja verifie et elabore par VerificateurTypes) en C.

    Regle d'or : le C doit faire EXACTEMENT ce que fait l'emulateur (memes valeurs, memes
    erreurs, memes positions). Les points delicats :
      * + - * et - unaire : controle de debordement (__builtin_*_overflow), pas de wrap ;
      * / et % : troncature vers zero, division par zero = erreur, INT_MIN / -1 = erreur ;
      * ordre d'evaluation : le C n'impose rien entre deux operandes, donc l'operande de
        gauche est range dans une variable temporaire (operateur virgule) quand les deux
        cotes peuvent echouer : la premiere erreur est la meme que dans l'emulateur ;
      * threads : un par un, bloc par bloc, comme l'emulateur ; un SYNC de premier niveau
        coupe le kernel en phases, les variables de premier niveau deviennent des
        tableaux (une case par thread) ;
      * erreurs : le C n'ecrit qu'un numero de type + un numero de site ; c'est Python
        qui fabrique le message, donc le texte est identique.
    """

    def __init__(self, nom, params, corps, fonctions=None, _parent=None, tours_max=None):
        self.nom, self.params, self.corps = nom, params, corps
        self.fonctions = fonctions or {}
        self.tours_max = _parent.tours_max if _parent is not None else (MAX_ITERATIONS if tours_max is None else tours_max)   # v2.34.5
        # un generateur de FUNC partage la table des sites et la liste des definitions du kernel
        self.sites = _parent.sites if _parent else []
        self._site_id = _parent._site_id if _parent else {}
        self.defs = _parent.defs if _parent else []          # code C des FUNC (callees d'abord)
        self.deja = _parent.deja if _parent else set()
        self.temps = []
        self.lignes = []
        self.ind = 2
        self.portees = []
        self.boucles = 0
        self.flottant_atomique = False
        self.partages = []
        self.etendus = []
        self.phases = 1
        self.noms_base = set()

    # ---------- outils ----------
    def emit(self, texte):
        self.lignes.append('    ' * self.ind + texte)

    def site(self, pos):
        if pos not in self._site_id:
            self._site_id[pos] = len(self.sites)
            self.sites.append(pos)
        return self._site_id[pos]

    def tmp(self, typ):
        self.temps.append(CTYPE[typ])
        return f"T{len(self.temps)}"

    def chercher(self, nom):
        for portee in reversed(self.portees):
            if nom in portee:
                return portee[nom]
        return None

    def ref(self, nom, ent):
        typ, etendu, cname = ent
        return f"X_{cname}[t_]" if etendu else f"v_{_ident(nom)}"

    # ---------- diagnostic ----------
    def diagnostiquer(self):
        if not self.params or any(t is None for _n, t in self.params):
            raise NonCompilable("kernel non type")
        self.phases = 1 + sum(1 for s in self.corps if s[0] in ('sync', 'warp'))
        self.warps = []                  # (instruction, type de la valeur) de chaque WARP_xxx
        self.pcs = 0                     # nombre de SYNC et de WARP en mode machine a etats
        self.warp_cible = {}             # numero du WARP_xxx -> (X_nom[t_], type du resultat)
        self.pc_warp = {}                # numero de reprise -> numero du WARP_xxx (mode machine a etats)
        self.compteurs = []
        self.sm = False
        self.noms_base = {'threadIdx', 'blockIdx', 'blockDim', 'gridDim', *DIMS_NOMS} | \
                         {n for n, t in self.params if not t.endswith('[]')}

        def contient_sync(instrs):
            return any(x[0] in ('sync', 'warp') or (x[0] == 'if' and (contient_sync(x[2]) or contient_sync(x[3])))
                       or (x[0] == 'while' and contient_sync(x[2])) for x in instrs)
        a_sync = contient_sync(self.corps)

        def parcourir(instrs, niveau):
            for s in instrs:
                g = s[0]
                if g == 'print':
                    raise NonCompilable("PRINT dans un kernel (l'ordre des affichages "
                                        "n'existe que dans l'emulateur)")
                if g == 'sync' and niveau > 0:
                    self.sm = True
                if g == 'warp' and niveau > 0:
                    self.sm = True
                if g == 'warp' and a_sync and s[1] in self.noms_base:
                    raise NonCompilable(f"'{s[1]}' (parametre ou threadIdx...) est modifie "
                                        f"dans un kernel qui contient un SYNC")
                if g == 'assign' and s[1][0] == 'var' and a_sync \
                        and s[1][1] in self.noms_base:
                    raise NonCompilable(f"'{s[1][1]}' (parametre ou threadIdx...) est modifie "
                                        f"dans un kernel qui contient un SYNC")
                if g == 'if':
                    parcourir(s[2], niveau + 1)
                    parcourir(s[3], niveau + 1)
                if g == 'while':
                    parcourir(s[2], niveau + 1)
        parcourir(self.corps, 0)

    # ---------- expressions : renvoient (code C, type) ----------
    @staticmethod
    def simple(e):
        return e[0] in ('num', 'var')

    @staticmethod
    def vrai(code, typ):
        return f"(({code}) != 0)" if typ == 'INT' else f"(({code}) != 0.0)"

    def ex(self, e, pos):
        g = e[0]
        if g in POS_TYPES:
            pos = e[-1]

        if g == 'num':
            v = e[1]
            if isinstance(v, float):
                if math.isinf(v):
                    return ('HUGE_VAL' if v > 0 else '(-HUGE_VAL)'), 'FLOAT'
                return v.hex(), 'FLOAT'
            return f"INT64_C({v})", 'INT'

        if g == 'var':
            ent = self.chercher(e[1])
            return self.ref(e[1], ent), ent[0]

        if g == 'idx':
            arr = _ident(e[1][1])
            elem = calcul_c(self.chercher(e[1][1])[0][:-2])
            i, _t = self.ex(e[2], pos)
            return f"a_{arr}[ix(c,{self.site(pos)},{i},n_{arr})]", elem

        if g == 'chk':
            i, _t = self.ex(e[1], pos)
            return f"dim_i(c,{self.site(e[3])},{i},INT64_C({e[2]}))", 'INT'

        if g == 'un':
            x, t = self.ex(e[2], pos)
            if e[1] == '-':
                if t == 'INT':
                    return f"neg_i(c,{self.site(pos)},{x})", 'INT'
                return f"(-({x}))", 'FLOAT'
            if e[1] == '~':
                return f"(~({x}))", 'INT'
            zero = '0' if t == 'INT' else '0.0'
            return f"((int64_t)(({x}) == {zero}))", 'INT'

        if g == 'bin':
            op = e[1]
            lc, lt = self.ex(e[2], pos)
            rc, rt = self.ex(e[3], pos)
            if op in ('and', 'or'):
                c_op = '&&' if op == 'and' else '||'
                return (f"((int64_t)({self.vrai(lc, lt)} {c_op} {self.vrai(rc, rt)}))"), 'INT'
            pre = None
            if not self.simple(e[2]) and not self.simple(e[3]):
                T = self.tmp(lt)
                pre, lc = f"{T} = {lc}", T
            s = self.site(pos)
            if op in VerificateurTypes.COMPARAISONS:
                core, typ = f"((int64_t)(({lc}) {op} ({rc})))", 'INT'
            elif op in ('&', '|', '^'):
                core, typ = f"(({lc}) {op} ({rc}))", 'INT'
            elif lt == 'INT':
                fn = {'+': 'add_i', '-': 'sub_i', '*': 'mul_i', '/': 'div_i', '%': 'mod_i',
                      '<<': 'shl_i', '>>': 'shr_i'}[op]
                core, typ = f"{fn}(c,{s},{lc},{rc})", 'INT'
            elif op == '/':
                core, typ = f"div_f(c,{s},{lc},{rc})", 'FLOAT'
            else:
                core, typ = f"(({lc}) {op} ({rc}))", 'FLOAT'
            return (f"({pre}, {core})" if pre else core), typ

        if g == 'fcall':
            nom, args = e[1], e[2]
            self._fonction_c(nom)
            ptypes = [t for _n, t in self.fonctions[nom][0]]
            codes = [(None, None) if pt.endswith('[]') else self.ex(a, pos)
                     for a, pt in zip(args, ptypes)]
            # C n'impose pas d'ordre entre les arguments : on range dans des temporaires, dans
            # l'ordre, des que deux arguments au moins peuvent echouer (comme l'emulateur)
            pre = []
            noms = []
            fragiles = sum(1 for a in args if not self.simple(a))
            for a, pt, (code, t) in zip(args, ptypes, codes):
                if pt.endswith('[]'):          # un tableau : pointeur + taille
                    noms.append(f"a_{_ident(a[1])}, n_{_ident(a[1])}")
                elif fragiles >= 2 and not self.simple(a):
                    T = self.tmp(t)
                    pre.append(f"{T} = {code}")
                    noms.append(T)
                else:
                    noms.append(code)
            appel = f"f_{_ident(nom)}(c" + "".join(f",{x}" for x in noms) + ")"
            ret = calcul_c(self.fonctions[nom][1])
            return (f"({', '.join(pre)}, {appel})" if pre else appel), ret

        if g == 'call':
            nom, args = e[1], e[2]
            s = self.site(pos)
            if nom == 'LEN':
                return f"n_{_ident(args[0][1])}", 'INT'
            if nom in ('MIN', 'MAX'):
                (ac, at) = self.ex(args[0], pos)
                (bc, _bt) = self.ex(args[1], pos)
                pre = None
                if not self.simple(args[0]) and not self.simple(args[1]):
                    T = self.tmp(at)
                    pre, ac = f"{T} = {ac}", T
                fn = nom.lower() + ('_i' if at == 'INT' else '_f')
                core = f"{fn}({ac},{bc})"
                return (f"({pre}, {core})" if pre else core), at
            x, t = self.ex(args[0], pos)
            if nom == 'INT':
                return (x if t == 'INT' else f"toint_f(c,{s},{x})"), 'INT'
            if nom == 'INT32':
                return f"chk_i32(c,{s},{x})", 'INT'
            if nom == 'UINT8':
                return f"chk_u8(c,{s},{x})", 'INT'
            if nom == 'FLOAT32':      # arrondi en simple precision (un INT : un seul arrondi)
                return f"((double)(float)({x}))", 'FLOAT'
            if nom == 'FLOAT':
                return (f"((double)({x}))" if t == 'INT' else x), 'FLOAT'
            if nom == 'ABS':
                return (f"abs_i(c,{s},{x})" if t == 'INT' else f"fabs({x})"), t
            if nom == 'SQRT':
                y = f"((double)({x}))" if t == 'INT' else x
                return f"sqrt_f(c,{s},{y})", 'FLOAT'
        raise NonCompilable(f"expression non traduisible : {e[0]}")

    # ---------- instructions ----------
    def bloc(self, instrs):
        self.portees.append({})
        self.ind += 1
        try:
            for s in instrs:
                self.instr(s)
        finally:
            self.ind -= 1
            self.portees.pop()

    def instr(self, s):
        g, pos = s[0], s[-1]
        site = self.site(pos)

        if g == 'assign':
            code, t = self.ex(s[2], pos)
            cible = s[1]
            if cible[0] == 'var':
                nom = cible[1]
                ent = self.chercher(nom)
                if ent is None:
                    etendu = self.sm or (self.phases > 1 and len(self.portees) == 2)
                    cname = _ident(nom) + (f"_{len(self.etendus)}" if self.sm else "")
                    self.portees[-1][nom] = (t, etendu, cname)
                    if etendu:
                        self.etendus.append((cname, t))
                        self.emit(f"{self.ref(nom, (t, True, cname))} = {code};")
                    else:
                        self.emit(f"{CTYPE[t]} v_{_ident(nom)} = {code};")
                else:
                    self.emit(f"{self.ref(nom, ent)} = {code};")
            else:
                arr = _ident(cible[1][1])
                icode, _ = self.ex(cible[2], pos)
                tv, ti = self.tmp(t), self.tmp('INT')
                self.emit(f"{tv} = {code};")          # l'emulateur calcule la valeur d'abord
                self.emit(f"{ti} = {icode};")
                self.emit(f"a_{arr}[ix(c,{site},{ti},n_{arr})] = {tv};")
            return

        if g == 'atomic':
            op, cible = s[1], s[2]
            arr = _ident(cible[1][1])
            vcode, t = self.ex(s[3], pos)
            icode, _ = self.ex(cible[2], pos)
            tv, ti = self.tmp(t), self.tmp('INT')
            self.emit(f"{tv} = {vcode};")
            self.emit(f"{ti} = {icode};")
            # v2.36.1 : vraies operations atomiques du processeur, par case (avant : un verrou OpenMP unique pour tout le programme)
            # le type de la case est celui du tableau (INT 64 bits, INT32 32 bits, FLOAT32...) : __typeof__ le reprend
            self.emit("{")
            self.emit(f"    int64_t k_ = ix(c,{site},{ti},n_{arr});")
            self.emit(f"    __typeof__(a_{arr}[0])* p_ = &a_{arr}[k_];")
            self.emit(f"    __typeof__(a_{arr}[0]) o_, n_;")
            if op == 'ADD':
                if t == 'INT':
                    self.emit(f"    o_ = __atomic_fetch_add(p_, ({'__typeof__(a_' + arr + '[0])'}){tv}, __ATOMIC_RELAXED);")
                    if len(s) == 6:                          # INT32 : la somme doit tenir en 32 bits
                        self.emit(f"    (void)chk_i32(c,{site},add_i(c,{site},o_,{tv}));")
                    else:
                        self.emit(f"    (void)add_i(c,{site},o_,{tv});")
                else:
                    self.flottant_atomique = True
                    self.emit("    __atomic_load(p_, &o_, __ATOMIC_RELAXED);")
                    self.emit(f"    do {{ n_ = o_ + {tv}; }} while (!__atomic_compare_exchange(p_, &o_, &n_, 1, __ATOMIC_RELAXED, __ATOMIC_RELAXED));")
            else:
                cmp_ = '<' if op == 'MIN' else '>'
                self.emit("    __atomic_load(p_, &o_, __ATOMIC_RELAXED);")
                self.emit(f"    while ({tv} {cmp_} o_) {{ n_ = {tv}; if (__atomic_compare_exchange(p_, &o_, &n_, 1, __ATOMIC_RELAXED, __ATOMIC_RELAXED)) break; }}")
            self.emit("}")
            return

        if g == 'shared':
            _, nom, taille, typ, _p = s
            self.partages.append((_ident(nom), typ, taille[1]))
            self.portees[-1][nom] = (typ + '[]', False, None)
            return

        if g == 'if':
            code, t = self.ex(s[1], pos)
            self.emit(f"if ({self.vrai(code, t)}) {{")
            self.bloc(s[2])
            if s[3]:
                self.emit("} else {")
                self.bloc(s[3])
            self.emit("}")
            return

        if g == 'while':
            self.boucles += 1
            k = f"k{self.boucles}"
            code, t = self.ex(s[1], pos)
            if self.sm:
                self.compteurs.append(k)
                self.emit(f"K_{k}[t_] = 0;")
                self.emit(f"while ({self.vrai(code, t)}) {{")
                if self.tours_max:
                    self.emit(f"    if (++K_{k}[t_] > {self.tours_max}) fail(c,K_BOUCLE,{site},0,0);")
                self.bloc(s[2])
                self.emit("}")
                return
            self.emit("{")
            self.emit(f"    int64_t {k} = 0;")
            self.emit(f"    while ({self.vrai(code, t)}) {{")
            if self.tours_max:
                self.emit(f"        if (++{k} > {self.tours_max}) fail(c,K_BOUCLE,{site},0,0);")
            self.ind += 1
            self.bloc(s[2])
            self.ind -= 1
            self.emit("    }")
            self.emit("}")
            return

        if g == 'return':
            code, _t = self.ex(s[1], pos)
            self.emit(f"return {code};")
            return

        if g == 'warp':          # le thread depose ses valeurs ; l'echange est fait entre les phases
            _, nom, op, args, _p = s
            k = len(self.warps)
            code, t = self.ex(args[0], pos)
            if op in OPS_WARP_ENTIER:
                code, t = f"({self.vrai(code, t)} ? 1 : 0)", 'INT'
            rt = 'INT' if op in OPS_WARP_ENTIER else t
            self.emit(f"Wv{k}[t_] = {code};")
            if len(args) == 2:
                code2, _t2 = self.ex(args[1], pos)
                self.emit(f"Ws{k}[t_] = {code2};")
            ent = self.chercher(nom)
            if ent is None:
                cname = _ident(nom) + (f"_{len(self.etendus)}" if self.sm else "")
                self.portees[-1][nom] = (rt, True, cname)
                self.etendus.append((cname, rt))
            self.warps.append((s, t))
            ent = self.chercher(nom)
            self.warp_cible[k] = (self.ref(nom, ent), rt)
            if self.sm:          # le thread s'arrete ; le planificateur fait l'echange de son warp
                self.pcs += 1
                self.pc_warp[self.pcs] = k
                self.emit(f"S->PC[t_] = {self.pcs}; return 1;")
                self.emit(f"L{self.pcs}: ;")
            return

        if g == 'sync':          # seulement en mode machine a etats
            self.pcs += 1
            self.emit(f"S->PC[t_] = {self.pcs}; return 1;")
            self.emit(f"L{self.pcs}: ;")
            return

        raise NonCompilable(f"instruction non traduisible : {g}")

    # ---------- fonctions de warp : l'echange entre deux phases ----------
    def _echange_warp(self, k, un_seul=False):
        s, tv = self.warps[k]
        _, nom, op, args, pos = s
        cible = self.warp_cible[k][0].replace('[t_]', '[w_ + k_]')
        site = self.site(pos)
        ctx = "Ctx cx = {b_, w_ + k_}; const Ctx* c = &cx; (void)c;"
        if not un_seul:
            self.emit("for (int64_t w_ = 0; w_ < B_; w_ += 32) {")
        self.emit("    int64_t n_ = B_ - w_ < 32 ? B_ - w_ : 32;")
        if op in ('WARP_SHFL', 'WARP_SHFL_DOWN', 'WARP_SHFL_UP', 'WARP_SHFL_XOR'):
            ds = f"Ws{k}[w_ + k_]"
            src = {'WARP_SHFL': ds,
                   'WARP_SHFL_DOWN': f"({ds} > 64 || {ds} < -64 ? -1 : k_ + {ds})",
                   'WARP_SHFL_UP': f"({ds} > 64 || {ds} < -64 ? -1 : k_ - {ds})",
                   'WARP_SHFL_XOR': f"(k_ ^ {ds})"}[op]
            self.emit("    for (int64_t k_ = 0; k_ < n_; k_++) {")
            self.emit(f"        int64_t s_ = {src};")
            self.emit(f"        {cible} = (s_ >= 0 && s_ < n_) ? Wv{k}[w_ + s_] : Wv{k}[w_ + k_];")
            self.emit("    }")
        else:
            ct = CTYPE[tv if op not in OPS_WARP_ENTIER else 'INT']
            self.emit(f"    {ct} r_ = Wv{k}[w_];")
            self.emit("    for (int64_t k_ = 1; k_ < n_; k_++) {")
            v = f"Wv{k}[w_ + k_]"
            if op == 'WARP_SUM':
                if tv == 'INT':
                    self.emit(f"        {ctx}")
                    self.emit(f"        r_ = add_i(c, {site}, r_, {v});")
                else:
                    self.emit(f"        r_ = r_ + {v};")
            elif op == 'WARP_MIN':
                self.emit(f"        if ({v} < r_) r_ = {v};")
            elif op == 'WARP_MAX':
                self.emit(f"        if ({v} > r_) r_ = {v};")
            elif op == 'WARP_ANY':
                self.emit(f"        if ({v}) r_ = 1;")
            elif op == 'WARP_ALL':
                self.emit(f"        if (!{v}) r_ = 0;")
            else:                                   # WARP_BALLOT : bit k = la voie k dit oui
                self.emit(f"        if ({v}) r_ |= ((int64_t)1 << k_);")
            self.emit("    }")
            self.emit("    for (int64_t k_ = 0; k_ < n_; k_++) " + f"{cible} = r_;")
        if not un_seul:
            self.emit("}")

    # ---------- fonctions (FUNC) ----------
    def _fonction_c(self, nom):
        """Traduit la FUNC 'nom' (et d'abord celles qu'elle appelle) en fonction C."""
        if nom in self.deja:
            return
        self.deja.add(nom)
        params, ret, corps = self.fonctions[nom]
        g = GenerateurC(nom, params, corps, self.fonctions, _parent=self)
        g.phases, g.pcs, g.sm, g.compteurs = 1, 0, False, []
        g.portees = [{n: ((t, False, None) if t.endswith('[]') else (calcul_c(t), False, None))
                      for n, t in params}, {}]
        g.ind = 1
        for s in corps:
            g.instr(s)
        decl = "".join(f", const {CTYPE[t[:-2]]}* a_{_ident(n)}, int64_t n_{_ident(n)}"
                       if t.endswith('[]') else f", {CTYPE[calcul_c(t)]} v_{_ident(n)}"
                       for n, t in params)
        haut = [f"static {CTYPE[calcul_c(ret)]} f_{_ident(nom)}(const Ctx* c{decl}) {{"]
        if g.temps:
            haut.append("    " + " ".join(f"{ct} T{k + 1};" for k, ct in enumerate(g.temps)))
        self.defs.append("\n".join([*haut, *g.lignes, "    __builtin_unreachable();", "}"]))

    # ---------- assemblage ----------
    @staticmethod
    def _dims_c():
        """threadIdx.x/.y/.z, blockIdx..., blockDim..., gridDim... : calcules depuis les numeros
        lineaires (x varie le plus vite, comme en CUDA)."""
        n = lambda a: f"v_{_ident(a)}"
        return [f"    int64_t {n('threadIdx.x')} = t_ % DBX, {n('threadIdx.y')} = (t_ / DBX) % DBY, "
                f"{n('threadIdx.z')} = t_ / (DBX * DBY);",
                f"    int64_t {n('blockIdx.x')} = b_ % DGX, {n('blockIdx.y')} = (b_ / DGX) % DGY, "
                f"{n('blockIdx.z')} = b_ / (DGX * DGY);",
                f"    int64_t {n('blockDim.x')} = DBX, {n('blockDim.y')} = DBY, {n('blockDim.z')} = DBZ;",
                f"    int64_t {n('gridDim.x')} = DGX, {n('gridDim.y')} = DGY, {n('gridDim.z')} = DGZ;",
                "    " + " ".join(f"(void){n(d)};" for d in DIMS_NOMS)]

    def _io(self):
        champs, lecture, ecriture = [], [], []
        try:
            ecrits = Interprete._tableaux_ecrits(self.params, self.corps)      # None : on ne sait pas, tout est copie
        except Exception:
            ecrits = None
        for n, t in self.params:
            i = _ident(n)
            if t in CTYPE:
                champs.append(f"    {CTYPE[t]} v_{i};")
                lecture.append(f"    lire(&A.v_{i}, sizeof({CTYPE[t]}), f);")
            else:
                ct = CTYPE[t[:-2]]
                # v2.37.2 : un tableau que le kernel ne peut pas ecrire n'a pas besoin de copie privee (on lit le fichier projete)
                ro = ecrits is not None and n not in ecrits
                cp = (f"A.a_{i} = ({ct}*)A.s_{i};" if ro else
                      f"A.a_{i} = ({ct}*)malloc(A.sb_{i} + 8); if (!A.a_{i}) _exit(2); memcpy(A.a_{i}, A.s_{i}, A.sb_{i});")
                champs.append(f"    {ct}* a_{i}; int64_t n_{i}; void* s_{i}; size_t sb_{i};")
                # v2.37.0 : n negatif = le tableau est dans un fichier projete en memoire (chemin donne apres) : on le copie
                # (le kernel travaille sur une copie, comme avant : une erreur laisse le fichier intact) et on le recopie a la fin
                lecture.append(f"    lire(&A.n_{i}, 8, f); A.s_{i} = 0; A.sb_{i} = 0; "
                               f"if (A.n_{i} < 0) {{ A.n_{i} = -A.n_{i}; int64_t pl_; lire(&pl_, 8, f); char pth_[4096]; "
                               f"if (pl_ <= 0 || pl_ >= 4096) _exit(2); lire(pth_, (size_t)pl_, f); pth_[pl_] = 0; "
                               f"int fd_ = open(pth_, O_RDWR); if (fd_ < 0) _exit(2); "
                               f"A.sb_{i} = (size_t)A.n_{i} * sizeof({ct}); "
                               f"A.s_{i} = mmap(0, A.sb_{i}, PROT_READ | PROT_WRITE, MAP_SHARED, fd_, 0); "
                               f"if (A.s_{i} == MAP_FAILED) _exit(2); close(fd_); "
                               f"{cp} }} "
                               f"else {{ A.a_{i} = ({ct}*)malloc((size_t)A.n_{i} * sizeof({ct}) + 8); "
                               f"if (!A.a_{i}) _exit(2); "
                               f"lire(A.a_{i}, (size_t)A.n_{i} * sizeof({ct}), f); }}")
                ecriture.append(f"    if (A.s_{i}) {{ if (A.a_{i} != (void*)A.s_{i}) memcpy(A.s_{i}, A.a_{i}, A.sb_{i}); munmap(A.s_{i}, A.sb_{i}); }} "
                                f"else fwrite(A.a_{i}, sizeof({ct}), (size_t)A.n_{i}, o);")
        return champs, lecture, ecriture

    @staticmethod
    def _main(lecture, ecriture):
        liberation = [(lambda x: f"    if ({x} != (void*)A.s_{x[4:]}) free({x});")(re.search(r'fwrite[(](A[.]a_[A-Za-z0-9_]+),', l).group(1)) for l in ecriture]
        return ["#ifdef _OPENMP", "#include <omp.h>", "#endif",
                "static int une_execution(int argc, char** argv) {",
                "    if (argc < 6) return 2;",
                "    FILE* f = fopen(argv[1], \"rb\"); if (!f) return 2;",
                "    Args A; memset(&A, 0, sizeof A);",
                "    if (argc < 12) return 2;",
                "    int64_t G = atoll(argv[3]), B = atoll(argv[4]); int par = atoi(argv[5]);",
                "    DBX = atoll(argv[6]); DBY = atoll(argv[7]); DBZ = atoll(argv[8]);",
                "    DGX = atoll(argv[9]); DGY = atoll(argv[10]); DGZ = atoll(argv[11]);",
                *lecture,
                "    fclose(f);",
                "    /* v2.34.26 : KUC_TRACE_BLOCS=fichier note, pour chaque bloc, le coeur (thread OpenMP) et les instants de debut et de fin ;",
                "       KUC_PLANNING=dynamic|guided|auto change la repartition des blocs entre les coeurs (defaut : auto depuis 2.39 ; static = l'ancien comportement) */",
                "    const char* trc = getenv(\"KUC_TRACE_BLOCS\");",
                "    double *tb0 = 0, *tb1 = 0; int *tth = 0;",
                "    if (trc && G > 0 && G <= 1000000) {",
                "        tb0 = (double*)malloc((size_t)G * 8); tb1 = (double*)malloc((size_t)G * 8); tth = (int*)malloc((size_t)G * 4);",
                "        if (!tb0 || !tb1 || !tth) { free(tb0); free(tb1); free(tth); tb0 = tb1 = 0; tth = 0; }",
                "    }",
                "    #ifdef _OPENMP",
                "    { const char* pl = getenv(\"KUC_PLANNING\"); omp_sched_t kp = omp_sched_dynamic; int ch = (int)(G / ((int64_t)omp_get_max_threads() * 16)); if (ch < 1) ch = 1;",
                "      if (pl && !strcmp(pl, \"static\")) { kp = omp_sched_static; ch = 0; }",
                "      if (pl && !strcmp(pl, \"dynamic\")) { kp = omp_sched_dynamic; ch = 1; }",
                "      else if (pl && !strcmp(pl, \"guided\")) { kp = omp_sched_guided; ch = 1; }",
                                "      omp_set_schedule(kp, ch); }",
                "    #endif",
                "    double t0 = maintenant();",
                "    if (par) {",
                "        #pragma omp parallel for schedule(runtime)",
                "        for (int64_t b = 0; b < G; b++) {",
                "            if (tb0) {",
                "                double a_ = maintenant(); run_block(&A, b, G, B); double c_ = maintenant();",
                "                tb0[b] = a_ - t0; tb1[b] = c_ - t0;",
                "                #ifdef _OPENMP",
                "                tth[b] = omp_get_thread_num();",
                "                #else",
                "                tth[b] = 0;",
                "                #endif",
                "            } else run_block(&A, b, G, B);",
                "        }",
                "    } else {",
                "        for (int64_t b = 0; b < G; b++) {",
                "            if (tb0) {",
                "                double a_ = maintenant(); run_block(&A, b, G, B); double c_ = maintenant();",
                "                tb0[b] = a_ - t0; tb1[b] = c_ - t0; tth[b] = 0;",
                "            } else run_block(&A, b, G, B);",
                "        }",
                "    }",
                "    double t1 = maintenant();",
                "    if (tb0) {",
                "        FILE* tf = fopen(trc, \"a\");",
                "        if (tf) {",
                "            fprintf(tf, \"LAUNCH %lld %lld %d\\n\", (long long)G, (long long)B, par);",
                "            for (int64_t b = 0; b < G; b++) fprintf(tf, \"%lld %d %.9f %.9f\\n\", (long long)b, tth[b], tb0[b], tb1[b]);",
                "            fclose(tf);",
                "        }",
                "        free(tb0); free(tb1); free(tth);",
                "    }",
                "    FILE* o = fopen(argv[2], \"r+b\"); if (!o) o = fopen(argv[2], \"wb\"); if (!o) return 2;",
                *ecriture,
                "    { fflush(o); long fin_ = ftell(o); fseek(o, 0, SEEK_END);",
                "      if (ftell(o) > fin_) { if (ftruncate(fileno(o), fin_)) { } } }",
                "    fclose(o);",
                "    printf(\"TIME %.9f\\n\", t1 - t0);",
                *liberation,
                "    return 0;",
                "}",
                "/* KUC_SERVEUR : un seul lancement du programme pour tous les LAUNCH (voir Session._lancer_serveur) */",
                "int main(int argc, char** argv) {",
                "    if (argc == 2 && !strcmp(argv[1], \"--serveur\")) {",
                "        char ligne[8192];",
                "        while (fgets(ligne, sizeof ligne, stdin)) {",
                "            char* av[12]; int ac = 1; av[0] = argv[0];",
                "            char* p = strtok(ligne, \"\\t\\n\");",
                "            while (p && ac < 12) { av[ac++] = p; p = strtok(0, \"\\t\\n\"); }",
                "            int rc = une_execution(ac, av);",
                "            printf(\"FIN %d\\n\", rc); fflush(stdout);",
                "        }",
                "        return 0;",
                "    }",
                "    return une_execution(argc, argv);",
                "}", ""]

    def _generer_sm(self):
        """Kernel avec un SYNC dans un IF/WHILE : chaque thread devient une machine a etats
        (un numero de reprise, toutes les variables en tableaux) ; le planificateur est
        celui de l'emulateur : tous les threads avancent jusqu'a leur prochain SYNC, et si
        certains ont fini pendant que d'autres attendent -> erreur 'SYNC divergent'."""
        self.ind = 1
        for s in self.corps:
            self.instr(s)
        scalaires = [(n, t) for n, t in self.params if not t.endswith('[]')]
        champs_blk = ["    int64_t* PC;"]
        haut = []
        for n, t in self.params:
            i = _ident(n)
            if t.endswith('[]'):
                ct = CTYPE[t[:-2]]
                haut.append(f"    {ct}* const a_{i} = A->a_{i}; const int64_t n_{i} = A->n_{i}; "
                            f"(void)a_{i}; (void)n_{i};")
        if self.temps:
            haut.append("    " + " ".join(f"{ct} T{k + 1};" for k, ct in enumerate(self.temps)))
        alloc = ["    S.PC = (int64_t*)calloc((size_t)B_ + 1, 8); CHK(S.PC);"]
        libre = ["    free(S.PC);"]
        for i, typ, taille in self.partages:
            ct = CTYPE[typ]
            champs_blk.append(f"    {ct}* a_{i};")
            haut.append(f"    const int64_t n_{i} = {taille}; {ct}* const __restrict a_{i} = S->a_{i}; (void)a_{i};")
            alloc.append(f"    S.a_{i} = ({ct}*)calloc({taille}, sizeof({ct})); CHK(S.a_{i});")
            libre.append(f"    free(S.a_{i});")
        for nom, t in self.etendus:
            ct = CTYPE[t]
            champs_blk.append(f"    {ct}* X_{nom};")
            haut.append(f"    {ct}* const __restrict X_{nom} = S->X_{nom};")
            alloc.append(f"    S.X_{nom} = ({ct}*)calloc((size_t)B_ + 1, sizeof({ct})); CHK(S.X_{nom});")
            libre.append(f"    free(S.X_{nom});")
        for k, (ws, tv) in enumerate(self.warps):
            _, _n, wop, wargs, _p = ws
            tampons = [(f"Wv{k}", CTYPE['INT' if wop in OPS_WARP_ENTIER else tv])]
            if len(wargs) == 2:
                tampons.append((f"Ws{k}", CTYPE['INT']))
            for nm, ct in tampons:
                champs_blk.append(f"    {ct}* {nm};")
                haut.append(f"    {ct}* const __restrict {nm} = S->{nm};")
                alloc.append(f"    S.{nm} = ({ct}*)calloc((size_t)B_ + 1, sizeof({ct})); CHK(S.{nm});")
                libre.append(f"    free(S.{nm});")
        for k in self.compteurs:
            champs_blk.append(f"    int64_t* K_{k};")
            haut.append(f"    int64_t* const __restrict K_{k} = S->K_{k};")
            alloc.append(f"    S.K_{k} = (int64_t*)calloc((size_t)B_ + 1, 8); CHK(S.K_{k});")
            libre.append(f"    free(S.K_{k});")
        entree = ["    Ctx cx = {b_, t_}; const Ctx* c = &cx; (void)c;",
                  "    int64_t v_threadIdx = t_, v_blockIdx = b_, v_blockDim = B_, v_gridDim = G_;",
                  "    (void)v_threadIdx; (void)v_blockIdx; (void)v_blockDim; (void)v_gridDim;",
                  *self._dims_c()]
        for n, t in scalaires:
            entree.append(f"    {CTYPE[calcul_c(t)]} v_{_ident(n)} = A->v_{_ident(n)}; (void)v_{_ident(n)};")
        reprise = ["    switch (S->PC[t_]) {", "    case 0: break;",
                   *[f"    case {k}: goto L{k};" for k in range(1, self.pcs + 1)],
                   "    default: break;", "    }"]
        champs, lecture, ecriture = self._io()
        echanges, planificateur = [], None
        if self.warps:
            tables = ["static const int WK[] = {-1, " + ", ".join(
                str(self.pc_warp.get(p, -1)) for p in range(1, self.pcs + 1)) + "};"]
            cas = []
            for k, (ws, tv) in enumerate(self.warps):
                _, _n, wop, wargs, _p = ws
                ref, rt = self.warp_cible[k]
                xnom = ref[:-len('[t_]')]
                sauve, self.lignes = self.lignes, []
                self._echange_warp(k, un_seul=True)
                corps_k, self.lignes = self.lignes, sauve
                ctw = CTYPE['INT' if wop in OPS_WARP_ENTIER else tv]
                echanges += [f"static void echange{k}(const Blk* S, int64_t b_, int64_t B_, int64_t w_) {{",
                             f"    {CTYPE[rt]}* const {xnom} = S->{xnom};",
                             f"    const {ctw}* const Wv{k} = S->Wv{k};"]
                if len(wargs) == 2:
                    echanges.append(f"    const int64_t* const Ws{k} = S->Ws{k};")
                echanges += corps_k + ["}", ""]
                cas.append(f"                case {k}: echange{k}(&S, b_, B_, w); break;")
            planificateur = [
                "    unsigned char* st = (unsigned char*)calloc((size_t)B_ + 1, 1); CHK(st);",
                "    for (;;) {",
                "        for (int64_t t = 0; t < B_; t++) {",
                "            if (st[t] != 0) continue;",
                "            if (step(A, &S, b_, G_, B_, t)) st[t] = (WK[S.PC[t]] < 0) ? 1 : 2; else st[t] = 3;",
                "        }",
                "        int avance = 0;",
                "        for (int64_t w = 0; w < B_; w += 32) {",
                "            int64_t n_ = B_ - w < 32 ? B_ - w : 32; int pret = 1;",
                "            for (int64_t k = 0; k < n_; k++) if (st[w + k] != 2) pret = 0;",
                "            if (!pret) continue;",
                "            for (int64_t k = 0; k < n_; k++) if (S.PC[w + k] != S.PC[w]) {",
                "                Ctx c0 = {b_, 0}; fail(&c0, K_WDIVERGE, 0, 0, 0); }",
                "            switch (WK[S.PC[w]]) {", *cas, "            }",
                "            for (int64_t k = 0; k < n_; k++) st[w + k] = 0;",
                "            avance = 1;",
                "        }",
                "        if (avance) continue;",
                "        int64_t vivants = 0, attente = 0;",
                "        for (int64_t t = 0; t < B_; t++) { if (st[t] != 3) vivants++; if (st[t] == 1) attente++; }",
                "        if (!vivants) break;",
                "        if (attente == vivants) {",
                "            if (vivants < B_) { Ctx c0 = {b_, 0}; fail(&c0, K_DIVERGE, 0, 0, 0); }",
                "            for (int64_t t = 0; t < B_; t++) st[t] = 0;",
                "            continue;",
                "        }",
                "        { Ctx c0 = {b_, 0}; fail(&c0, K_WDIVERGE, 0, 0, 0); }",
                "    }",
                "    free(st);"]
            planificateur = tables + [""] + planificateur
        ancien = [
                "    int64_t* vivants = (int64_t*)malloc(((size_t)B_ + 1) * 8); CHK(vivants);",
                "    for (int64_t t = 0; t < B_; t++) vivants[t] = t;",
                "    int64_t n = B_;",
                "    while (n > 0) {",
                "        int64_t suite = 0, finis = 0;",
                "        for (int64_t i = 0; i < n; i++) {",
                "            int64_t t = vivants[i];",
                "            if (step(A, &S, b_, G_, B_, t)) vivants[suite++] = t; else finis++;",
                "        }",
                "        if (suite && finis) { Ctx c0 = {b_, 0}; fail(&c0, K_DIVERGE, 0, 0, 0); }",
                "        n = suite;",
                "    }",
                "    free(vivants);"]
        code = [C_PRELUDE.strip('\n'), "", *self.defs, "",
                "typedef struct {", *champs, "    int dummy_;", "} Args;", "",
                "typedef struct {", *champs_blk, "} Blk;", "",
                "#define CHK(p) do { if (!(p)) { Ctx c0_ = {b_, 0}; fail(&c0_, K_MEM, 0, 0, 0); } } while (0)",
                *echanges,
                "static int step(const Args* A, const Blk* S, int64_t b_, int64_t G_, int64_t B_, "
                "int64_t t_) {",
                *haut, *entree, *reprise, *self.lignes, "    S->PC[t_] = -1;", "    return 0;", "}", "",
                "static void run_block(const Args* A, int64_t b_, int64_t G_, int64_t B_) {",
                "    Blk S;", *alloc,
                *(planificateur or ancien), *libre, "}", "", *self._main(lecture, ecriture)]
        infos = {'flottant_atomique': self.flottant_atomique, 'phases': -1}
        return "\n".join(code), list(self.sites), infos

    def generer(self):
        """Renvoie (code C, sites, infos). Leve NonCompilable si le kernel sort du sous-ensemble."""
        self.diagnostiquer()
        base = {n: ('INT', False, None) for n in ('threadIdx', 'blockIdx', 'blockDim', 'gridDim',
                                                   *DIMS_NOMS)}
        for n, t in self.params:
            base[n] = (t if t.endswith('[]') else calcul_c(t), False, None)
        self.portees = [base, {}]
        if self.sm:
            return self._generer_sm()

        phases = [[]]
        for s in self.corps:
            if s[0] == 'sync':
                phases.append([])
            elif s[0] == 'warp':
                phases[-1].append(s)
                phases.append([])
            else:
                phases[-1].append(s)

        scalaires = [(n, t) for n, t in self.params if not t.endswith('[]')]
        for k, ph in enumerate(phases):
            self.emit("for (int64_t t_ = 0; t_ < B_; t_++) {")
            self.ind += 1
            self.emit("Ctx cx = {b_, t_}; const Ctx* c = &cx; (void)c;")
            self.emit("int64_t v_threadIdx = t_, v_blockIdx = b_, v_blockDim = B_, "
                      "v_gridDim = G_;")
            self.emit("(void)v_threadIdx; (void)v_blockIdx; (void)v_blockDim; (void)v_gridDim;")
            for ligne in self._dims_c():
                self.emit(ligne.strip())
            for n, t in scalaires:
                self.emit(f"{CTYPE[calcul_c(t)]} v_{_ident(n)} = A->v_{_ident(n)}; (void)v_{_ident(n)};")
            for s in ph:
                self.instr(s)
            self.ind -= 1
            self.emit("}")
            if ph and ph[-1][0] == 'warp':
                self._echange_warp(len(self.warps) - 1)

        haut = []
        for n, t in self.params:
            i = _ident(n)
            if t.endswith('[]'):
                ct = CTYPE[t[:-2]]
                haut.append(f"    {ct}* const a_{i} = A->a_{i}; const int64_t n_{i} = A->n_{i}; "
                            f"(void)a_{i}; (void)n_{i};")
        if self.temps:
            haut.append("    " + " ".join(f"{ct} T{k + 1};" for k, ct in enumerate(self.temps)))
        memfail = "{ Ctx c0 = {b_, 0}; fail(&c0, K_MEM, 0, 0, 0); }"
        bas = []
        for i, typ, taille in self.partages:
            ct = CTYPE[typ]
            haut.append(f"    const int64_t n_{i} = {taille}; {ct}* a_{i} = ({ct}*)calloc({taille}, "
                        f"sizeof({ct})); if (!a_{i}) {memfail}")
            bas.append(f"    free(a_{i});")
        for nom, t in self.etendus:
            i = _ident(nom)
            ct = CTYPE[t]
            haut.append(f"    {ct}* X_{i} = ({ct}*)calloc((size_t)B_ + 1, sizeof({ct})); "
                        f"if (!X_{i}) {memfail}")
            bas.append(f"    free(X_{i});")
        for k, (ws, tv) in enumerate(self.warps):
            _, _n, wop, wargs, _p = ws
            tampons = [(f"Wv{k}", CTYPE['INT' if wop in OPS_WARP_ENTIER else tv])]
            if len(wargs) == 2:
                tampons.append((f"Ws{k}", CTYPE['INT']))
            for nm, ct in tampons:
                haut.append(f"    {ct}* {nm} = ({ct}*)calloc((size_t)B_ + 1, sizeof({ct})); "
                            f"if (!{nm}) {memfail}")
                bas.append(f"    free({nm});")

        champs, lecture, ecriture = self._io()
        code = [C_PRELUDE.strip('\n'), "", *self.defs, "",
                "typedef struct {", *champs, "    int dummy_;", "} Args;", "",
                "static void run_block(const Args* A, int64_t b_, int64_t G_, int64_t B_) {",
                *haut, *self.lignes, *bas, "}", "", *self._main(lecture, ecriture)]
        infos = {'flottant_atomique': self.flottant_atomique, 'phases': self.phases}
        return "\n".join(code), list(self.sites), infos



# ======================================================================
# 3b'. GENERATEUR D'OPENCL C  (v2.11)  --  la sortie "release" d'un kernel type
# ======================================================================
# Meme AST, meme verification de types que le C de test ; mais ici le resultat est un vrai
# kernel OpenCL (un work-item = un thread, un work-group = un bloc, SHARED = __local,
# SYNC = barrier). Il n'y a AUCUNE verification a l'execution (comme un kernel CUDA
# compile en release) : on valide avec l'emulateur (--comparer), puis on emet le .cl.
OCL_TYPE = {'INT': 'long', 'FLOAT': 'double', 'INT32': 'int', 'UINT8': 'uchar',
            'FLOAT32': 'float'}
OCL_ESPACE = {'g': '__global', 'l': '__local'}

OCL_PRELUDE = r'''#pragma OPENCL FP_CONTRACT OFF
static inline long mc_abs_i(long a) { return a < 0 ? -a : a; }
static inline long mc_min_i(long a, long b) { return (b < a) ? b : a; }
static inline long mc_max_i(long a, long b) { return (b > a) ? b : a; }'''
# Calcul 64 bits « sur » (KUC_CL_MUL=sur|vect|mem|signe) : produit et decalages refaits avec des morceaux de 32 bits
# (mul et mul_hi natifs), pour les compilateurs de GPU qui calculent mal le produit 64 bits lui-meme.
# Les variantes ne different que par la FACON de couper un long en deux moities de 32 bits et de les recoller :
# certains compilateurs se trompent sur un de ces gestes (Adreno 506 : la moitie haute d'un decalage lue comme 0).
MUL_VARIANTES = {
    'sur': r'''static inline uint mc_lo(long a) { return (uint)a; }
static inline uint mc_hi(long a) { return (uint)((ulong)a >> 32); }
static inline long mc_mk(uint lo, uint hi) { return (long)(((ulong)hi << 32) | (ulong)lo); }''',
    'signe': r'''static inline uint mc_lo(long a) { return (uint)(a & 0xFFFFFFFFL); }
static inline uint mc_hi(long a) { return (uint)(a >> 32); }
static inline long mc_mk(uint lo, uint hi) { return ((long)(int)hi << 32) + (long)lo; }''',
    'vect': r'''static inline uint mc_lo(long a) { return as_uint2(a).x; }
static inline uint mc_hi(long a) { return as_uint2(a).y; }
static inline long mc_mk(uint lo, uint hi) { uint2 v; v.x = lo; v.y = hi; return as_long(v); }''',
    'mem': r'''static inline uint mc_lo(long a) { long t = a; uint* p = (uint*)&t; return p[0]; }
static inline uint mc_hi(long a) { long t = a; uint* p = (uint*)&t; return p[1]; }
static inline long mc_mk(uint lo, uint hi) { long t; uint* p = (uint*)&t; p[0] = lo; p[1] = hi; return t; }''',
}
MUL_CORPS = r'''static inline long mc_mul(long a, long b) {
    uint al = mc_lo(a), ah = mc_hi(a), bl = mc_lo(b), bh = mc_hi(b);
    uint lo = al * bl;
    uint hi = mul_hi(al, bl) + al * bh + ah * bl;
    return mc_mk(lo, hi);
}
/* Somme et difference 64 bits refaites en deux moities de 32 bits avec retenue (KUC_CL_ADD) : mesure sur Adreno 506,
   « 11 - y » (y = numero de thread) valait 4294967295 au lieu de -1 : le compilateur croyait la moitie haute nulle. */
static inline long mc_add(long a, long b) {
    uint al = mc_lo(a), ah = mc_hi(a), bl = mc_lo(b), bh = mc_hi(b);
    uint lo = al + bl;
    uint hi = ah + bh + (lo < al ? 1u : 0u);
    return mc_mk(lo, hi);
}
static inline long mc_sub(long a, long b) {
    uint al = mc_lo(a), ah = mc_hi(a), bl = mc_lo(b), bh = mc_hi(b);
    uint lo = al - bl;
    uint hi = ah - bh - (al < bl ? 1u : 0u);
    return mc_mk(lo, hi);
}
/* Decalages 64 bits « surs » : seulement des decalages 32 bits. n est dans 0..63. */
static inline long mc_shl(long a, long b) {
    uint al = mc_lo(a), ah = mc_hi(a), n = (uint)b & 63u, hi, lo;
    if (n == 0u) return a;
    if (n < 32u) { hi = (ah << n) | (al >> (32u - n)); lo = al << n; }
    else { hi = al << (n - 32u); lo = 0u; }
    return mc_mk(lo, hi);
}
static inline long mc_shr(long a, long b) {
    uint al = mc_lo(a), ah = mc_hi(a), n = (uint)b & 63u, hi, lo;
    if (n == 0u) return a;
    if (n < 32u) { lo = (al >> n) | (ah << (32u - n)); hi = (uint)((int)ah >> (int)n); }
    else { lo = (uint)((int)ah >> (int)(n - 32u)); hi = (uint)((int)ah >> 31); }
    return mc_mk(lo, hi);
}'''


# Ordre d'essai de l'auto-test : « mem » en premier (mesure : seule variante juste sur Adreno 506, Huawei, 10 dec. 2026)
MUL_ORDRE = ('mem', 'sur', 'signe', 'vect')


def prelude_mul(variante):
    return MUL_VARIANTES[variante] + "\n" + MUL_CORPS


def _add_mode():
    """Somme et difference 64 bits « surs » (mc_add / mc_sub) : KUC_CL_ADD=oui|non, sinon l'auto-test."""
    v = os.environ.get('KUC_CL_ADD', '')
    if v in ('non', 'off', '0'):
        return False
    if v in ('oui', '1', 'tout', 'on'):
        return True
    return bool(CONTOURNEMENTS.get('add'))


def _mul_mode():
    """Variante du calcul 64 bits « sur » a utiliser (nom) ou None : KUC_CL_MUL=non|sur|vect|mem|signe, sinon l'auto-test."""
    v = os.environ.get('KUC_CL_MUL', '')
    if v in ('non', 'off', '0'):
        return None
    if v in MUL_VARIANTES:
        return v
    if v in ('oui', '1', 'tout', 'int', 'opaque'):
        return MUL_ORDRE[0]
    return CONTOURNEMENTS['mul'] or None
OCL_PRELUDE_W = r'''#define MC_WARP 32
#define MC_BLOC_MAX 1024     /* taille maximale d'un bloc pour les WARP_xxx (memoire locale) */
static inline long mc_wb(long lid) { return lid - lid % MC_WARP; }
static inline long mc_wn(long lid, long bsz) { long n = bsz - mc_wb(lid); return n < MC_WARP ? n : MC_WARP; }
static inline long mc_w_pick_i(__local long* w, long lid, long bsz, long src) {
    return (src >= 0 && src < mc_wn(lid, bsz)) ? w[mc_wb(lid) + src] : w[lid]; }
static inline long mc_w_sum_i(__local long* w, long lid, long bsz) {
    long b = mc_wb(lid), n = mc_wn(lid, bsz); ulong a = (ulong)w[b];
    for (long k = 1; k < n; k++) a += (ulong)w[b + k];
    return (long)a; }
static inline long mc_w_min_i(__local long* w, long lid, long bsz) {
    long b = mc_wb(lid), n = mc_wn(lid, bsz), a = w[b];
    for (long k = 1; k < n; k++) if (w[b + k] < a) a = w[b + k];
    return a; }
static inline long mc_w_max_i(__local long* w, long lid, long bsz) {
    long b = mc_wb(lid), n = mc_wn(lid, bsz), a = w[b];
    for (long k = 1; k < n; k++) if (w[b + k] > a) a = w[b + k];
    return a; }
static inline long mc_w_any(__local long* w, long lid, long bsz) {
    long b = mc_wb(lid), n = mc_wn(lid, bsz), a = 0;
    for (long k = 0; k < n; k++) if (w[b + k]) a = 1;
    return a; }
static inline long mc_w_all(__local long* w, long lid, long bsz) {
    long b = mc_wb(lid), n = mc_wn(lid, bsz), a = 1;
    for (long k = 0; k < n; k++) if (!w[b + k]) a = 0;
    return a; }
static inline long mc_w_ballot(__local long* w, long lid, long bsz) {
    long b = mc_wb(lid), n = mc_wn(lid, bsz), a = 0;
    for (long k = 0; k < n; k++) if (w[b + k]) a |= ((long)1 << k);
    return a; }'''
OCL_PRELUDE_WF = r'''static inline double mc_w_pick_f(__local double* w, long lid, long bsz, long src) {
    return (src >= 0 && src < mc_wn(lid, bsz)) ? w[mc_wb(lid) + src] : w[lid]; }
static inline double mc_w_sum_f(__local double* w, long lid, long bsz) {
    long b = mc_wb(lid), n = mc_wn(lid, bsz); double a = w[b];
    for (long k = 1; k < n; k++) a = a + w[b + k];
    return a; }
static inline double mc_w_min_f(__local double* w, long lid, long bsz) {
    long b = mc_wb(lid), n = mc_wn(lid, bsz); double a = w[b];
    for (long k = 1; k < n; k++) if (w[b + k] < a) a = w[b + k];
    return a; }
static inline double mc_w_max_f(__local double* w, long lid, long bsz) {
    long b = mc_wb(lid), n = mc_wn(lid, bsz); double a = w[b];
    for (long k = 1; k < n; k++) if (w[b + k] > a) a = w[b + k];
    return a; }'''
OCL_PRELUDE_G = r'''static inline float mc_min_g(float a, float b) { return (b < a) ? b : a; }
static inline float mc_max_g(float a, float b) { return (b > a) ? b : a; }'''
OCL_PRELUDE_F = r'''static inline double mc_min_f(double a, double b) { return (b < a) ? b : a; }
static inline double mc_max_f(double a, double b) { return (b > a) ? b : a; }'''

# Simulateur CPU (pour tester le .cl sans GPU) : un work-item = un thread POSIX, __local =
# static, barrier = barriere a compteur. Les kernels sans barriere tournent sans thread.
OCL_SIM_ENTETE = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/mman.h>
#include <pthread.h>
#define __kernel
#define __global
#define __local
#define __constant const
#define CLK_LOCAL_MEM_FENCE 1
#define CLK_GLOBAL_MEM_FENCE 2
typedef unsigned long ulong; typedef unsigned int uint; typedef unsigned char uchar;
typedef char mc_verif_long[sizeof(long) == 8 ? 1 : -1];
static __thread long mc_lid[3], mc_gid[3];
static long mc_lsz[3] = {1, 1, 1}, mc_ngr[3] = {1, 1, 1};
static size_t get_local_id(uint d) { return (size_t)mc_lid[d]; }
static size_t get_group_id(uint d) { return (size_t)mc_gid[d]; }
static size_t get_local_size(uint d) { return (size_t)mc_lsz[d]; }
static size_t get_num_groups(uint d) { return (size_t)mc_ngr[d]; }
typedef struct { uint x, y; } uint2;
static uint2 as_uint2(long a) { uint2 r; memcpy(&r, &a, 8); return r; }
static long as_long(uint2 v) { long a; memcpy(&a, &v, 8); return a; }
static uint get_work_dim(void) { return 1; }
static uint mul_hi(uint a, uint b) { return (uint)(((ulong)a * (ulong)b) >> 32); }
static pthread_mutex_t mc_mx = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t mc_cv = PTHREAD_COND_INITIALIZER;
/* Un seul thread tourne a la fois, dans l'ordre 0, 1, 2... entre deux barrieres (comme
   l'emulateur) : le resultat est donc le meme meme pour un programme qui a une course. */
static long mc_B = 1, mc_tour = 0;
static char* mc_fini;
static __thread long mc_t;
static void mc_passer(long t) {
    for (long k = 1; k <= mc_B; k++) {
        long u = (t + k) % mc_B;
        if (!mc_fini[u]) { mc_tour = u; break; }
    }
    pthread_cond_broadcast(&mc_cv);
}
static void barrier(int f) {
    (void)f;
    pthread_mutex_lock(&mc_mx);
    mc_passer(mc_t);
    while (mc_tour != mc_t) pthread_cond_wait(&mc_cv, &mc_mx);
    pthread_mutex_unlock(&mc_mx);
}
static long atom_add(volatile long* p, long v) { return __atomic_fetch_add(p, v, __ATOMIC_SEQ_CST); }
static int atomic_add(volatile int* p, int v) { return __atomic_fetch_add(p, v, __ATOMIC_SEQ_CST); }
static int atomic_min(volatile int* p, int v) { int o = *p;
    while (v < o) { if (__atomic_compare_exchange_n(p, &o, v, 0, __ATOMIC_SEQ_CST, __ATOMIC_SEQ_CST)) break; } return o; }
static int atomic_max(volatile int* p, int v) { int o = *p;
    while (v > o) { if (__atomic_compare_exchange_n(p, &o, v, 0, __ATOMIC_SEQ_CST, __ATOMIC_SEQ_CST)) break; } return o; }
static ulong atom_cmpxchg_u(volatile ulong* p, ulong c, ulong v) {
    __atomic_compare_exchange_n(p, &c, v, 0, __ATOMIC_SEQ_CST, __ATOMIC_SEQ_CST); return c; }
static long atom_cmpxchg_l(volatile long* p, long c, long v) {
    __atomic_compare_exchange_n(p, &c, v, 0, __ATOMIC_SEQ_CST, __ATOMIC_SEQ_CST); return c; }
#define atom_cmpxchg(p, c, v) _Generic((p), volatile long*: atom_cmpxchg_l, \
    volatile ulong*: atom_cmpxchg_u)((p), (c), (v))
static ulong as_ulong(double d) { ulong u; memcpy(&u, &d, 8); return u; }
static double as_double(ulong u) { double d; memcpy(&d, &u, 8); return d; }
static double maintenant(void) {
    struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec + (double)t.tv_nsec * 1e-9; }
static void lire(void* p, size_t n, FILE* f) {
    if (n && fread(p, 1, n, f) != n) _exit(2); }
'''


# Contournements de compilateurs de GPU qui calculent mal certains entiers 64 bits (constatee sur Adreno 506 :
# « long negatif x constante ecrite dans le programme »). Decides a l'ouverture de l'appareil par une
# mini-sonde (HoteOpenCL.sonde), ou forces a la main : KUC_CL_CST=opaque|non, KUC_CL_IDS=int|non, KUC_CL_MUL=sur|non.
CONTOURNEMENTS = {'cst': False, 'ids': False, 'mul': False, 'div': False, 'add': False, 'fiable': True}


# Division 64 bits « sure » (v2.31). Mesure sur un Adreno 506 : « (a * a) / 1000 » avec une constante au diviseur
# rend une unite de moins quand la division tombe juste. Contournement choisi par l'auto-test :
#   'soft'   : division refaite avec des decalages et des soustractions (aucun « / » 64 bits) : lente, mais sure
#              (mesure : le raytracer officiel est exact avec elle sur l'Adreno 506).
#   'opaque' : le diviseur passe par une valeur inconnue du compilateur (x / (1000 + MC_Z), MC_Z vaut 0).
#              MESURE : passe la sonde mais le raytracer reste faux -> n'est PAS essaye par l'auto-test ;
#              reste disponible a la main (KUC_CL_DIV=opaque) pour experimenter.
DIV_ORDRE = ('soft',)
DIV_PRELUDES = {
    'opaque': "#define MC_Z ((long)(get_work_dim() >> 7))",
    'soft': r'''static inline ulong mc_udiv(ulong n, ulong d, ulong* rem) {
    ulong q = 0UL, r = 0UL;
    for (int i = 63; i >= 0; i--) {
        ulong carry = r >> 63;
        r = (r << 1) | ((n >> (uint)i) & 1UL);
        if (carry != 0UL || r >= d) { r = r - d; q = q | (1UL << (uint)i); }
    }
    *rem = r;
    return q;
}
static inline long mc_div(long a, long b) {
    ulong ua = a < 0 ? (ulong)0 - (ulong)a : (ulong)a;
    ulong ub = b < 0 ? (ulong)0 - (ulong)b : (ulong)b;
    ulong r;
    ulong q = mc_udiv(ua, ub, &r);
    return ((a < 0) != (b < 0)) ? (long)((ulong)0 - q) : (long)q;
}
static inline long mc_mod(long a, long b) {
    ulong ua = a < 0 ? (ulong)0 - (ulong)a : (ulong)a;
    ulong ub = b < 0 ? (ulong)0 - (ulong)b : (ulong)b;
    ulong r;
    ulong q = mc_udiv(ua, ub, &r);
    return a < 0 ? (long)((ulong)0 - r) : (long)r;
}''',
}


def prelude_div(variante):
    return DIV_PRELUDES[variante]


def _div_mode():
    """Variante de division 64 bits « sure » a utiliser (nom) ou None : KUC_CL_DIV=non|opaque|soft, sinon l'auto-test."""
    v = os.environ.get('KUC_CL_DIV', '')
    if v in ('non', 'off', '0'):
        return None
    if v in DIV_PRELUDES:
        return v
    return CONTOURNEMENTS['div'] or None


def _contournement(nom, env):
    v = os.environ.get(env, '')
    if v in ('non', 'off', '0'):
        return False
    if v in ('opaque', 'tout', 'int', 'sur', 'oui', '1'):
        return True
    return CONTOURNEMENTS[nom]


class GenerateurOpenCL(GenerateurC):
    """Kernel type -> source OpenCL C 1.2 (extensions : cl_khr_fp64 pour FLOAT/FLOAT32,
    cl_khr_int64_base_atomics pour ATOMIC). Reutilise l'infrastructure de GenerateurC
    (portees, parcours), mais ecrit du code SANS verification a l'execution."""

    def __init__(self, nom, params, corps, fonctions=None, _parent=None, tours_max=None):
        super().__init__(nom, params, corps, fonctions, _parent)
        self.atomiques = _parent.atomiques if _parent else set()   # (op, espace, genre) utilises
        self.a_barriere = False
        self.utilise_atomique = False
        self.a_warp = False
        self.warp_f = False          # un WARP_xxx sur des reels (tampon double)
        self._racine = _parent._racine if _parent else self
        self.litteral_double = False  # un litteral reel (FLOAT) : il faut cl_khr_fp64

    # ---------- outils ----------
    @classmethod
    def _constante_entiere(cls, e):
        """Vrai si l'expression est un entier connu a la compilation (litteral, ou calcul sur litteraux)."""
        if e[0] == 'num':
            return isinstance(e[1], int)
        if e[0] == 'bin' and e[1] in ('+', '-', '*'):
            return cls._constante_entiere(e[2]) and cls._constante_entiere(e[3])
        if e[0] == 'un' and e[1] == '-':
            return cls._constante_entiere(e[2])
        if e[0] == 'call' and e[1] in ('MIN', 'MAX', 'ABS'):
            return all(cls._constante_entiere(x) for x in e[2])
        return False

    @staticmethod
    def calc(t):
        """Type OpenCL de CALCUL (v2.15) : INT32/UINT8 calculent en long, FLOAT32 en VRAI float
        (simple precision), FLOAT en double."""
        if t == 'FLOAT32':
            return 'float'
        return 'long' if calcul_c(t) == 'INT' else 'double'

    @staticmethod
    def ct(t):
        """Type de calcul suivi par le generateur : comme calcul_c, mais FLOAT32 reste FLOAT32."""
        return 'FLOAT32' if t == 'FLOAT32' else calcul_c(t)

    @staticmethod
    def res(a, b):
        """Type d'une operation entre deux nombres : FLOAT > FLOAT32 > INT."""
        if 'FLOAT' in (a, b):
            return 'FLOAT'
        return 'FLOAT32' if 'FLOAT32' in (a, b) else 'INT'

    @staticmethod
    def vrai(code, typ):
        if typ == 'INT':
            return f"(({code}) != 0)"
        return f"(({code}) != 0.0f)" if typ == 'FLOAT32' else f"(({code}) != 0.0)"

    @staticmethod
    def _const_reel(e):
        """La valeur d'un litteral reel (2.5 ou -2.5), sinon None."""
        if e[0] == 'num' and isinstance(e[1], float):
            return e[1]
        if e[0] == 'un' and e[1] == '-':
            v = GenerateurOpenCL._const_reel(e[2])
            return None if v is None else -v
        return None

    @staticmethod
    def litteral_f32(v):
        """Un reel -> litteral float EXACT (hexadecimal) : pas de double dans le .cl."""
        r = f32(v)
        if math.isinf(r):
            return 'INFINITY' if r > 0 else '(-INFINITY)'
        h = r.hex() + 'f'
        return f"({h})" if h.startswith('-') else h

    def ref(self, nom, ent):
        typ, _etendu, cname = ent
        if cname and not typ.endswith('[]'):       # threadIdx, blockDim.x ... (variables du kernel)
            return cname
        return f"v_{_ident(nom)}"

    NOMS_OCL_RESERVES = frozenset("""
        main barrier kernel global local constant private auto break case char const continue
        default do double else enum extern float for goto if inline int long register restrict
        return short signed sizeof static struct switch typedef union unsigned void volatile while
        uchar uint ulong ushort half size_t ptrdiff_t bool true false sqrt fabs abs min max
        get_local_id get_group_id get_local_size get_num_groups get_global_id get_global_size
        get_work_dim atom_add atom_cmpxchg printf as_ulong as_double
        """.split())

    def diagnostiquer(self):
        if not self.params or any(t is None for _n, t in self.params):
            raise NonCompilable("kernel non type")
        nom = _ident(self.nom)
        if nom in self.NOMS_OCL_RESERVES or nom.startswith(('mc_', 'f_')):
            raise NonCompilable(f"le nom '{self.nom}' est reserve en OpenCL : renomme le kernel")

        def parcourir(instrs, niveau=0):
            for s in instrs:
                if s[0] == 'print':
                    raise NonCompilable("PRINT dans un kernel (pas d'equivalent en OpenCL)")
                if s[0] == 'sync':
                    self.a_barriere = True
                if s[0] == 'warp':
                    if niveau > 0:
                        raise NonCompilable(
                            "WARP_xxx dans un IF ou un WHILE : pas traduit en OpenCL (la barriere "
                            "d'un seul warp n'existe pas en OpenCL 1.2 sans sub_group_*, et un "
                            "barrier() est interdit si tout le bloc n'y passe pas)")
                    self.a_barriere = True
                    self.a_warp = True
                if s[0] == 'shared':
                    self.a_barriere = True       # mise a zero de la memoire locale + barriere
                if s[0] == 'if':
                    parcourir(s[2], niveau + 1)
                    parcourir(s[3], niveau + 1)
                if s[0] == 'while':
                    parcourir(s[2], niveau + 1)
        parcourir(self.corps)

    # ---------- expressions ----------
    def ex(self, e, pos):
        g = e[0]
        if g in POS_TYPES:
            pos = e[-1]

        if g == 'num':
            v = e[1]
            if isinstance(v, float):
                if math.isinf(v):
                    return ('INFINITY' if v > 0 else '(-INFINITY)'), 'FLOAT'
                r = repr(v)
                self._racine.litteral_double = True
                return (f"({r})" if v < 0 or r.startswith('-') else r), 'FLOAT'
            if v == INT_MIN:
                return "(-9223372036854775807L - 1L)", 'INT'
            return (f"({v}L)" if v < 0 else f"{v}L"), 'INT'

        if g == 'var':
            ent = self.chercher(e[1])
            return self.ref(e[1], ent), ent[0]

        if g == 'idx':
            arr = _ident(e[1][1])
            ent = self.chercher(e[1][1])
            stock = ent[0][:-2]
            i, _t = self.ex(e[2], pos)
            lu = f"a_{arr}[{i}]"
            if stock in ('INT32', 'UINT8'):
                lu = f"((long){lu})"
            return lu, self.ct(stock)

        if g == 'chk':                      # la verification de dimension n'existe qu'en test
            return self.ex(e[1], pos)

        if g == 'un':
            x, t = self.ex(e[2], pos)
            if e[1] == '-':
                if t == 'INT' and _add_mode():
                    return f"mc_sub(0L, {x})", t
                return f"(-({x}))", t
            if e[1] == '~':
                return f"(~({x}))", 'INT'
            zero = '0' if t == 'INT' else ('0.0f' if t == 'FLOAT32' else '0.0')
            return f"((long)(({x}) == {zero}))", 'INT'

        if g == 'bin':
            op = e[1]
            lc, lt = self.ex(e[2], pos)
            rc, rt = self.ex(e[3], pos)
            if op in ('and', 'or'):
                c_op = '&&' if op == 'and' else '||'
                return f"((long)({self.vrai(lc, lt)} {c_op} {self.vrai(rc, rt)}))", 'INT'
            if op in VerificateurTypes.COMPARAISONS:
                return f"((long)(({lc}) {op} ({rc})))", 'INT'
            if op in ('/', '%') and self.res(lt, rt) == 'INT' and _div_mode():
                if _div_mode() == 'soft':
                    return f"{'mc_div' if op == '/' else 'mc_mod'}({lc}, {rc})", 'INT'
                return f"(({lc}) {op} (({rc}) + MC_Z))", 'INT'
            if op == '*' and self.res(lt, rt) == 'INT' and _mul_mode():
                return f"mc_mul({lc}, {rc})", 'INT'
            if op in ('+', '-') and self.res(lt, rt) == 'INT' and _add_mode():
                return f"{'mc_add' if op == '+' else 'mc_sub'}({lc}, {rc})", 'INT'
            if op in ('<<', '>>') and self.res(lt, rt) == 'INT' and _mul_mode():
                return f"{'mc_shl' if op == '<<' else 'mc_shr'}({lc}, {rc})", 'INT'
            if op == '*' and _contournement('cst', 'KUC_CL_CST') and self.res(lt, rt) == 'INT':
                # Contournement (voir CONTOURNEMENTS) : le compilateur de certains GPU calcule faux un produit
                # 64 bits quand il voit une valeur connue d'avance (constante) ou un entier etroit elargi.
                # On rend ce facteur opaque (x * MC_UN, MC_UN vaut 1) : valeur inchangee, plus de repli possible.
                # KUC_CL_CST=tout (essai) : on masque les DEUX facteurs de tout produit entier.
                if os.environ.get('KUC_CL_CST') == 'tout':
                    if not (self._constante_entiere(e[2]) and self._constante_entiere(e[3])):
                        lc, rc = f"({lc} * MC_UN)", f"({rc} * MC_UN)"
                elif self._constante_entiere(e[3]) and not self._constante_entiere(e[2]):
                    rc = f"({rc} * MC_UN)"
                elif self._constante_entiere(e[2]) and not self._constante_entiere(e[3]):
                    lc = f"({lc} * MC_UN)"
                else:
                    # entier etroit (INT32 / UINT8) lu d'un tableau, converti en 64 bits : l'Adreno 506 le
                    # multiplie parfois comme un 32 bits non signe ; un facteur opaque l'en empeche
                    if lc.startswith("((long)a_"):
                        lc = f"({lc} * MC_UN)"
                    if rc.startswith("((long)a_"):
                        rc = f"({rc} * MC_UN)"
            return f"(({lc}) {op} ({rc}))", self.res(lt, rt)

        if g == 'fcall':
            nom, args = e[1], e[2]
            ptypes = [t for _n, t in self.fonctions[nom][0]]
            espaces = tuple(self.chercher(a[1])[2] for a, pt in zip(args, ptypes)
                            if pt.endswith('[]'))
            cnom = self._fonction_cl(nom, espaces)
            noms = []
            for a, pt in zip(args, ptypes):
                if pt.endswith('[]'):
                    noms.append(f"a_{_ident(a[1])}, n_{_ident(a[1])}")
                else:
                    noms.append(self.ex(a, pos)[0])
            ret = self.ct(self.fonctions[nom][1])
            return f"{cnom}({', '.join(noms)})", ret

        if g == 'call':
            nom, args = e[1], e[2]
            if nom == 'LEN':
                return f"n_{_ident(args[0][1])}", 'INT'
            if nom in ('MIN', 'MAX'):
                ac, at = self.ex(args[0], pos)
                bc, bt = self.ex(args[1], pos)
                rtype = self.res(at, bt)
                suf = {'INT': '_i', 'FLOAT32': '_g', 'FLOAT': '_f'}[rtype]
                return f"mc_{nom.lower()}{suf}({ac}, {bc})", rtype
            if nom == 'FLOAT32':
                cst = self._const_reel(args[0])
                if cst is not None:
                    return self.litteral_f32(cst), 'FLOAT32'
            x, t = self.ex(args[0], pos)
            if nom == 'INT':
                return (x if t == 'INT' else f"((long)({x}))"), 'INT'
            if nom == 'INT32':
                return f"((long)(int)({x}))", 'INT'
            if nom == 'UINT8':
                return f"((long)(uchar)({x}))", 'INT'
            if nom == 'FLOAT32':       # un seul arrondi, en vraie simple precision
                return (x if t == 'FLOAT32' else f"((float)({x}))"), 'FLOAT32'
            if nom == 'FLOAT':
                return (x if t == 'FLOAT' else f"((double)({x}))"), 'FLOAT'
            if nom == 'ABS':
                if t == 'INT':
                    return f"mc_abs_i({x})", t
                return (f"((float)fabs({x}))" if t == 'FLOAT32' else f"fabs({x})"), t
            if nom == 'SQRT':
                if t == 'FLOAT32':
                    return f"((float)sqrt({x}))", 'FLOAT32'
                y = f"((double)({x}))" if t == 'INT' else x
                return f"sqrt({y})", 'FLOAT'
        raise NonCompilable(f"expression non traduisible : {e[0]}")

    # ---------- instructions ----------
    def instr(self, s):
        g, pos = s[0], s[-1]

        if g == 'assign':
            code, t = self.ex(s[2], pos)
            cible = s[1]
            if cible[0] == 'var':
                nom = cible[1]
                ent = self.chercher(nom)
                if ent is None:
                    self.portees[-1][nom] = (t, False, None)
                    self.emit(f"{self.calc(t)} v_{_ident(nom)} = {code};")
                else:
                    self.emit(f"{self.ref(nom, ent)} = {code};")
            else:
                arr = _ident(cible[1][1])
                stock = self.chercher(cible[1][1])[0][:-2]
                icode, _ = self.ex(cible[2], pos)
                self.emit(f"a_{arr}[{icode}] = ({OCL_TYPE[stock]})({code});")
            return

        if g == 'atomic':
            op, cible = s[1], s[2]
            arr = _ident(cible[1][1])
            ent = self.chercher(cible[1][1])
            stock, esp = ent[0][:-2], ent[2]
            vcode, t = self.ex(s[3], pos)
            icode, _ = self.ex(cible[2], pos)
            genre = 'i' if stock in ('INT', 'INT32') else 'f'
            if stock == 'INT32':             # atomiques 32 bits du OpenCL de base : pas d'extension
                self.emit(f"atomic_{op.lower()}(&a_{arr}[{icode}], (int)({vcode}));")
                return
            self.utilise_atomique = True
            if genre == 'i' and op == 'ADD':
                self.emit(f"atom_add(&a_{arr}[{icode}], {vcode});")
            else:
                nomf = f"mc_atom_{op.lower()}_{genre}_{esp}"
                self.atomiques.add((op, esp, genre))
                val = vcode if genre == 'i' else f"((double)({vcode}))"
                self.emit(f"{nomf}(&a_{arr}[{icode}], {val});")
            return

        if g == 'shared':
            _, nom, taille, typ, _p = s
            self.partages.append((_ident(nom), typ, taille[1]))
            self.portees[-1][nom] = (typ + '[]', False, 'l')
            return

        if g == 'if':
            code, t = self.ex(s[1], pos)
            self.emit(f"if ({self.vrai(code, t)}) {{")
            self.bloc(s[2])
            if s[3]:
                self.emit("} else {")
                self.bloc(s[3])
            self.emit("}")
            return

        if g == 'while':
            code, t = self.ex(s[1], pos)
            self.emit(f"while ({self.vrai(code, t)}) {{")
            self.bloc(s[2])
            self.emit("}")
            return

        if g == 'return':
            code, _t = self.ex(s[1], pos)
            self.emit(f"return {code};")
            return

        if g == 'sync':
            self.emit("barrier(CLK_LOCAL_MEM_FENCE | CLK_GLOBAL_MEM_FENCE);")
            return

        if g == 'warp':
            # le bloc entier est a la barriere : on depose la valeur en memoire locale, on
            # lit les voies du warp (32 threads consecutifs), puis 2e barriere avant reutilisation
            _, nom, op, args, _p = s
            code, t = self.ex(args[0], pos)
            reel = (t == 'FLOAT') and op not in OPS_WARP_ENTIER
            if op in OPS_WARP_ENTIER:
                code = f"(long)({self.vrai(code, t)})"
            tampon = 'mc_wf' if reel else 'mc_wk'
            suf = 'f' if reel else 'i'
            rt = 'INT' if op in OPS_WARP_ENTIER else t
            if reel:
                self.warp_f = True
            ent = self.chercher(nom)
            if ent is None:
                self.portees[-1][nom] = (rt, False, None)
                self.emit(f"{self.calc(rt)} v_{_ident(nom)};")
                ent = self.chercher(nom)
            cible = self.ref(nom, ent)
            arg2 = self.ex(args[1], pos)[0] if len(args) == 2 else None
            if arg2 is not None:
                self.emit(f"{{ long mc_a2 = {arg2};")
            self.emit(f"{tampon}[mc_lid] = {code};")
            self.emit("barrier(CLK_LOCAL_MEM_FENCE);")
            a = f"{tampon}, mc_lid, mc_bsz"
            if op == 'WARP_SUM':
                r = f"mc_w_sum_{suf}({a})"
            elif op == 'WARP_MIN':
                r = f"mc_w_min_{suf}({a})"
            elif op == 'WARP_MAX':
                r = f"mc_w_max_{suf}({a})"
            elif op == 'WARP_ANY':
                r = f"mc_w_any({a})"
            elif op == 'WARP_ALL':
                r = f"mc_w_all({a})"
            elif op == 'WARP_BALLOT':
                r = f"mc_w_ballot({a})"
            else:
                lane = "mc_lid - mc_wb(mc_lid)"
                src = {'WARP_SHFL': "mc_a2",
                       'WARP_SHFL_DOWN': f"(mc_a2 > 64 || mc_a2 < -64 ? -1 : {lane} + mc_a2)",
                       'WARP_SHFL_UP': f"(mc_a2 > 64 || mc_a2 < -64 ? -1 : {lane} - mc_a2)",
                       'WARP_SHFL_XOR': f"(({lane}) ^ mc_a2)"}[op]
                r = f"mc_w_pick_{suf}({a}, {src})"
            self.emit(f"{cible} = {r};")
            self.emit("barrier(CLK_LOCAL_MEM_FENCE);")
            if arg2 is not None:
                self.emit("}")
            return

        raise NonCompilable(f"instruction non traduisible : {g}")

    # ---------- FUNC : une version par combinaison d'espaces memoire des tableaux ----------
    def _fonction_cl(self, nom, espaces):
        cnom = f"f_{_ident(nom)}" + (f"_{''.join(espaces)}" if espaces else "")
        if cnom in self.deja:
            return cnom
        self.deja.add(cnom)
        params, ret, corps = self.fonctions[nom]
        g = GenerateurOpenCL(nom, params, corps, self.fonctions, _parent=self)
        suite = iter(espaces)
        portee, decl = {}, []
        for n, t in params:
            if t.endswith('[]'):
                esp = next(suite)
                portee[n] = (t, False, esp)
                decl.append(f"{OCL_ESPACE[esp]} const {OCL_TYPE[t[:-2]]}* a_{_ident(n)}, "
                            f"long n_{_ident(n)}")
            else:
                portee[n] = (self.ct(t), False, None)
                decl.append(f"{self.calc(t)} v_{_ident(n)}")
        g.portees = [portee, {}]
        g.ind = 1
        for s in corps:
            g.instr(s)
        rt = self.calc(ret)
        self.defs.append("\n".join([f"static {rt} {cnom}({', '.join(decl)}) {{", *g.lignes,
                                    f"    return ({rt})0;", "}"]))
        return cnom

    # ---------- atomiques CAS (min/max entiers, tout sur les reels) ----------
    @staticmethod
    def _def_atomique(op, esp, genre):
        sp = OCL_ESPACE[esp]
        nom = f"mc_atom_{op.lower()}_{genre}_{esp}"
        if genre == 'i':
            cmp_ = '<' if op == 'MIN' else '>'
            return (f"static void {nom}(volatile {sp} long* p, long v) {{\n"
                    f"    long o = *p;\n"
                    f"    while (v {cmp_} o) {{ long r = atom_cmpxchg(p, o, v); if (r == o) break; o = r; }}\n"
                    f"}}")
        if op == 'ADD':
            calc = "n = as_ulong(as_double(o) + v);"
        else:
            cmp_ = '<' if op == 'MIN' else '>'
            calc = f"n = as_ulong((v {cmp_} as_double(o)) ? v : as_double(o));"
        return (f"static void {nom}(volatile {sp} double* p, double v) {{\n"
                f"    volatile {sp} ulong* q = (volatile {sp} ulong*)p;\n"
                f"    ulong o = *q, n, r;\n"
                f"    for (;;) {{ {calc} r = atom_cmpxchg(q, o, n); if (r == o) break; o = r; }}\n"
                f"}}")

    # ---------- assemblage ----------
    def _signature(self):
        decl = []
        for n, t in self.params:
            i = _ident(n)
            if t.endswith('[]'):
                decl.append(f"__global {OCL_TYPE[t[:-2]]}* a_{i}, long n_{i}")
            else:
                decl.append(f"{OCL_TYPE[t]} p_{i}")
        return decl

    def generer(self):
        """Renvoie (code OpenCL, [], infos). Leve NonCompilable si le kernel n'est pas traduisible."""
        self.diagnostiquer()
        base = {}
        for n in ('threadIdx', 'blockIdx', 'blockDim', 'gridDim', *DIMS_NOMS):
            base[n] = ('INT', False, n.replace('.', '_'))
        for n, t in self.params:
            base[n] = (t, False, 'g') if t.endswith('[]') else (self.ct(t), False, None)
        self.portees = [base, {}]
        self.ind = 1
        for s in self.corps:
            self.instr(s)

        prologue = []
        ids_int = _contournement('ids', 'KUC_CL_IDS')
        for nom, axe in (('threadIdx', 'get_local_id'), ('blockIdx', 'get_group_id'),
                         ('blockDim', 'get_local_size'), ('gridDim', 'get_num_groups')):
            if ids_int:
                lire = lambda d, axe=axe: f"(long)(int){axe}({d})"
            else:
                lire = lambda d, axe=axe: f"(long){axe}({d})"
            prologue.append(f"    long {nom}_x = {lire(0)}, {nom}_y = {lire(1)}, "
                            f"{nom}_z = {lire(2)};")
        prologue += [
            "    long threadIdx = threadIdx_x + blockDim_x * (threadIdx_y + blockDim_y * threadIdx_z);",
            "    long blockDim = blockDim_x * blockDim_y * blockDim_z;",
            "    long blockIdx = blockIdx_x + gridDim_x * (blockIdx_y + gridDim_y * blockIdx_z);",
            "    long gridDim = gridDim_x * gridDim_y * gridDim_z;",
            "    const long mc_lid = threadIdx, mc_bsz = blockDim;"]
        for n, t in self.params:
            if not t.endswith('[]'):
                prologue.append(f"    {self.calc(t)} v_{_ident(n)} = ({self.calc(t)})p_{_ident(n)};")
        locaux = []
        if self.a_warp:
            locaux.append("    __local long mc_wk[MC_BLOC_MAX];")
            if self.warp_f:
                locaux.append("    __local double mc_wf[MC_BLOC_MAX];")
        for i, typ, taille in self.partages:
            locaux.append(f"    __local {OCL_TYPE[typ]} a_{i}[{taille}];")
            locaux.append(f"    const long n_{i} = {taille};")
        if self.partages:
            for i, typ, taille in self.partages:
                locaux.append(f"    for (long k_ = mc_lid; k_ < {taille}; k_ += mc_bsz) "
                              f"a_{i}[k_] = 0;")
            locaux.append("    barrier(CLK_LOCAL_MEM_FENCE);")

        corps = "\n".join([*prologue, *locaux, *self.lignes])
        defs_at = [self._def_atomique(*k) for k in sorted(self.atomiques)]
        sig = ", ".join(self._signature())
        noyau = f"__kernel void {_ident(self.nom)}({sig}) {{\n{corps}\n}}\n"
        tout = "\n\n".join([*defs_at, *self.defs, noyau])
        ext = []
        prelude = OCL_PRELUDE
        if 'MC_UN' in tout:
            prelude += "\n#define MC_UN ((long)(get_work_dim() >> 7) + 1L)"
        if any(m in tout for m in ('mc_mul(', 'mc_shl(', 'mc_shr(', 'mc_add(', 'mc_sub(')):
            prelude += "\n" + prelude_mul(_mul_mode() or ('mem' if _add_mode() else 'sur'))
        if 'MC_Z' in tout:
            prelude += "\n" + prelude_div('opaque')
        if 'mc_div(' in tout or 'mc_mod(' in tout:
            prelude += "\n" + prelude_div('soft')
        if 'mc_min_f' in tout or 'mc_max_f' in tout:
            prelude += "\n" + OCL_PRELUDE_F
        if 'mc_min_g' in tout or 'mc_max_g' in tout:
            prelude += "\n" + OCL_PRELUDE_G
        if self.a_warp:
            prelude += "\n" + OCL_PRELUDE_W
            if self.warp_f:
                prelude += "\n" + OCL_PRELUDE_WF
        if 'double' in prelude + tout or self.litteral_double:
            ext.append("#pragma OPENCL EXTENSION cl_khr_fp64 : enable")
        if self.utilise_atomique:
            ext.append("#pragma OPENCL EXTENSION cl_khr_int64_base_atomics : enable")
        tete = "\n".join([*ext, prelude])
        infos = {'barriere': self.a_barriere, 'atomiques': self.utilise_atomique,
                 'f32': bool(re.search(r'\bfloat\b', tout)),
                 'f64': 'double' in prelude + tout or self.litteral_double}
        return tete + "\n\n" + tout, [], infos

    # ---------- notice pour l'hote OpenCL ----------
    def notice(self, grille=None):
        lignes = [f"Kernel '{self.nom}' : arguments dans l'ordre (clSetKernelArg) :"]
        k = 0
        for n, t in self.params:
            if t.endswith('[]'):
                lignes.append(f"  {k}: buffer {OCL_TYPE[t[:-2]]}[] '{n}'   |   {k + 1}: long (nombre de cases de '{n}')")
                k += 2
            else:
                lignes.append(f"  {k}: {OCL_TYPE[t]} '{n}'")
                k += 1
        lignes.append("Lancement : global_work_size = blocs * threads (par dimension), "
                      "local_work_size = threads par bloc.")
        if self.a_warp:
            lignes.append("WARP_xxx : emules par la memoire locale (un warp = 32 work-items "
                          "consecutifs) ; le bloc doit avoir au plus 1024 threads.")
        return lignes

    # ---------- simulateur CPU ----------
    def generer_sim(self):
        """Le meme .cl + un petit hote C qui le fait tourner sur le CPU (meme protocole de
        fichiers que le C de test : l'Interprete l'utilise pour comparer a l'emulateur)."""
        code_cl, sites, infos = self.generer()
        # la memoire locale d'un bloc : une variable static (un seul bloc tourne a la fois)
        code_cl = code_cl.replace("\n    __local ", "\n    static ")
        champs, lecture, ecriture = self._io()
        appel = []
        for n, t in self.params:
            i = _ident(n)
            appel.append(f"A->a_{i}, A->n_{i}" if t.endswith('[]') else f"A->v_{i}")
        nom = _ident(self.nom)
        barriere = infos['barriere']
        sim = [OCL_SIM_ENTETE,
               "static int64_t DBX = 1, DBY = 1, DBZ = 1, DGX = 1, DGY = 1, DGZ = 1;",
               "static void mc_fixer(int64_t b, int64_t t) {",
               "    mc_lid[0] = t % DBX; mc_lid[1] = (t / DBX) % DBY; mc_lid[2] = t / (DBX * DBY);",
               "    mc_gid[0] = b % DGX; mc_gid[1] = (b / DGX) % DGY; mc_gid[2] = b / (DGX * DGY);",
               "}"]
        corps = [code_cl, "",
                 "typedef struct {", *champs, "    int dummy_;", "} Args;", "",
                 "typedef struct { const Args* A; int64_t b, t; } Tache;",
                 "static void* mc_travail(void* mc_p) {",
                 "    Tache* mc_k = (Tache*)mc_p; const Args* A = mc_k->A;",
                 "    mc_fixer(mc_k->b, mc_k->t);",
                 *(["    mc_t = mc_k->t;",
                    "    pthread_mutex_lock(&mc_mx);",
                    "    while (mc_tour != mc_t) pthread_cond_wait(&mc_cv, &mc_mx);",
                    "    pthread_mutex_unlock(&mc_mx);"] if barriere else []),
                 f"    {nom}({', '.join(appel)});",
                 *(["    pthread_mutex_lock(&mc_mx);",
                    "    mc_fini[mc_t] = 1; mc_passer(mc_t);",
                    "    pthread_mutex_unlock(&mc_mx);"] if barriere else []),
                 "    return 0;",
                 "}",
                 "static void run_block(const Args* A, int64_t b, int64_t G, int64_t B) {",
                 "    (void)G;",
                 "    mc_lsz[0] = DBX; mc_lsz[1] = DBY; mc_lsz[2] = DBZ;",
                 "    mc_ngr[0] = DGX; mc_ngr[1] = DGY; mc_ngr[2] = DGZ;"]
        if barriere:
            corps += ["    mc_B = B; mc_tour = 0; mc_fini = (char*)calloc((size_t)B + 1, 1);",
                      "    if (!mc_fini) _exit(2);",
                      "    pthread_t* th = (pthread_t*)malloc((size_t)B * sizeof(pthread_t));",
                      "    Tache* ta = (Tache*)malloc((size_t)B * sizeof(Tache));",
                      "    if (!th || !ta) _exit(2);",
                      "    for (int64_t t = 0; t < B; t++) {",
                      "        ta[t].A = A; ta[t].b = b; ta[t].t = t;",
                      "        if (pthread_create(&th[t], 0, mc_travail, &ta[t])) _exit(2);",
                      "    }",
                      "    for (int64_t t = 0; t < B; t++) pthread_join(th[t], 0);",
                      "    free(th); free(ta); free(mc_fini);"]
        else:
            corps += ["    for (int64_t t = 0; t < B; t++) {",
                      "        Tache mc_k = {A, b, t}; mc_travail(&mc_k);",
                      "    }"]
        corps += ["}", ""]
        main = self._main(lecture, ecriture)
        main = [l.replace("if (par) {", "if (0) {") for l in main]
        code = "\n".join([*sim, *corps, *main])
        return code, [], infos


def ecrire_opencl_source(nom, params, corps, fonctions):
    """(texte du fichier .cl avec son en-tete, infos) pour un kernel type ; NonCompilable sinon."""
    gen = GenerateurOpenCL(nom, params, corps, fonctions)
    code, _sites, infos = gen.generer()
    entete = ["/* Genere par kuc " + VERSION + " (--ecrire-opencl) : OpenCL C 1.2.",
              " * Pas de verification a l'execution (comme un kernel CUDA en release) :",
              " * valide d'abord ton programme avec l'emulateur (--comparer).",
              " * Extensions utilisees : cl_khr_fp64 si FLOAT (PAS pour FLOAT32 : vrai float), "
              "cl_khr_int64_base_atomics si ATOMIC sur INT ou FLOAT (PAS sur INT32 : atomiques 32 bits de base).",
              " *"]
    if infos.get('f32'):
        entete += [" * FLOAT32 = vrai float. Pour que / et sqrt soient arrondis exactement comme "
                   "dans l'emulateur,",
                   " * compile avec l'option -cl-fp32-correctly-rounded-divide-sqrt (si l'appareil "
                   "la gere) ;",
                   " * + - * sont toujours exacts. Un GPU qui vide les denormaux (flush to zero) "
                   "peut differer",
                   " * sur les tout petits nombres (< 1.2e-38).",
                   " *"]
    entete += [" * " + l for l in gen.notice()]
    entete += [" */", ""]
    return "\n".join(entete) + code, infos


# ======================================================================
# 3c. BIBLIOTHEQUE DE KERNELS  (IMPORT vecteurs / matrices / reductions / histogrammes)
# ======================================================================
# Ces kernels sont ecrits dans le langage lui-meme, types, et traduisibles en C.
# Chaque modele existe en deux versions : _i (INT) et _f (FLOAT), fabriquees par
# remplacement de @T (type), @Z (zero) et @s (suffixe).
_MODELES = {
    'vecteurs': """
# c = a + b, a - b, a * b  (terme a terme)  --  lancer avec n threads au total
KERNEL add_@s(@T[] a, @T[] b, @T[] c, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] + b[i]
    END
END

KERNEL sub_@s(@T[] a, @T[] b, @T[] c, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] - b[i]
    END
END

KERNEL mul_@s(@T[] a, @T[] b, @T[] c, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] * b[i]
    END
END

# c = a * s
KERNEL scale_@s(@T[] a, @T[] c, @T s, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] * s
    END
END

# y = alpha * x + y
KERNEL saxpy_@s(@T alpha, @T[] x, @T[] y, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        y[i] = alpha * x[i] + y[i]
    END
END
""",
    'matrices': """
# c (n x p) = a (n x m) * b (m x p), tableaux a plat, ligne par ligne.
# Grille 2D : un thread par case de c.   LAUNCH <<<(ceil(p/16), ceil(n/16)), (16, 16)>>>
KERNEL matmul_@s(@T[] a, @T[] b, @T[] c, INT n, INT m, INT p)
    col = blockIdx.x * blockDim.x + threadIdx.x
    lig = blockIdx.y * blockDim.y + threadIdx.y
    IF lig < n AND col < p
        somme = @Z
        k = 0
        WHILE k < m
            somme = somme + a[lig * m + k] * b[k * p + col]
            k = k + 1
        END
        c[lig * p + col] = somme
    END
END

# Le meme produit, EN TUILES (v2.21) : le bloc charge une tuile 16 x 16 de a et de b dans SHARED, tous
# les threads s'en servent, puis on passe a la tuile suivante. Chaque case de a et de b n'est plus lue
# qu'une fois par bloc au lieu de 16 fois. A LANCER AVEC UN BLOC (16, 16) :
#   LAUNCH matmul_tuiles_f <<<((p + 15) / 16, (n + 15) / 16), (16, 16)>>> (a, b, c, n, m, p)
# Meme resultat que matmul_@s, au bit pres (les additions se font dans le meme ordre).
KERNEL matmul_tuiles_@s(@T[] a, @T[] b, @T[] c, INT n, INT m, INT p)
    SHARED @T ta[16][16]
    SHARED @T tb[16][16]
    col = blockIdx.x * 16 + threadIdx.x
    lig = blockIdx.y * 16 + threadIdx.y
    somme = @Z
    t = 0
    WHILE t < m
        k = t + threadIdx.x
        IF lig < n AND k < m
            ta[threadIdx.y][threadIdx.x] = a[lig * m + k]
        ELSE
            ta[threadIdx.y][threadIdx.x] = @Z
        END
        k2 = t + threadIdx.y
        IF k2 < m AND col < p
            tb[threadIdx.y][threadIdx.x] = b[k2 * p + col]
        ELSE
            tb[threadIdx.y][threadIdx.x] = @Z
        END
        SYNC
        j = 0
        WHILE j < 16
            somme = somme + ta[threadIdx.y][j] * tb[j][threadIdx.x]
            j = j + 1
        END
        SYNC
        t = t + 16
    END
    IF lig < n AND col < p
        c[lig * p + col] = somme
    END
END

# b (colonnes x lignes) = transposee de a (lignes x colonnes)
KERNEL transpose_@s(@T[] a, @T[] b, INT lignes, INT colonnes)
    col = blockIdx.x * blockDim.x + threadIdx.x
    lig = blockIdx.y * blockDim.y + threadIdx.y
    IF lig < lignes AND col < colonnes
        b[col * lignes + lig] = a[lig * colonnes + col]
    END
END
""",
    'reductions': """
# Reductions en arbre par bloc. A LANCER AVEC 256 THREADS PAR BLOC (taille de SHARED).
# Chaque bloc ecrit son resultat partiel dans partiel[blockIdx] ; on combine ensuite les
# partiels (a la main, ou avec la bibliotheque Python kuc_api.py).
KERNEL somme_blocs_@s(@T[] entree, @T[] partiel, INT n)
    SHARED @T tmp[256]
    i = blockIdx * blockDim + threadIdx
    IF i < n
        tmp[threadIdx] = entree[i]
    ELSE
        tmp[threadIdx] = @Z
    END
    SYNC
    pas = blockDim / 2
    WHILE pas > 0
        IF threadIdx < pas
            tmp[threadIdx] = tmp[threadIdx] + tmp[threadIdx + pas]
        END
        SYNC
        pas = pas / 2
    END
    IF threadIdx == 0
        partiel[blockIdx] = tmp[0]
    END
END

KERNEL min_blocs_@s(@T[] entree, @T[] partiel, INT n)
    SHARED @T tmp[256]
    i = blockIdx * blockDim + threadIdx
    IF i < n
        tmp[threadIdx] = entree[i]
    ELSE
        tmp[threadIdx] = entree[0]
    END
    SYNC
    pas = blockDim / 2
    WHILE pas > 0
        IF threadIdx < pas
            tmp[threadIdx] = MIN(tmp[threadIdx], tmp[threadIdx + pas])
        END
        SYNC
        pas = pas / 2
    END
    IF threadIdx == 0
        partiel[blockIdx] = tmp[0]
    END
END

KERNEL max_blocs_@s(@T[] entree, @T[] partiel, INT n)
    SHARED @T tmp[256]
    i = blockIdx * blockDim + threadIdx
    IF i < n
        tmp[threadIdx] = entree[i]
    ELSE
        tmp[threadIdx] = entree[0]
    END
    SYNC
    pas = blockDim / 2
    WHILE pas > 0
        IF threadIdx < pas
            tmp[threadIdx] = MAX(tmp[threadIdx], tmp[threadIdx + pas])
        END
        SYNC
        pas = pas / 2
    END
    IF threadIdx == 0
        partiel[blockIdx] = tmp[0]
    END
END
""",
}

_SEULEMENT_ENTIERS = {
    'histogrammes': """
# cases[v] += 1 pour chaque valeur v de [0, nb) ; les autres valeurs sont ignorees.
KERNEL histogramme_i(INT[] valeurs, INT[] cases, INT n, INT nb)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        v = valeurs[i]
        IF v >= 0 AND v < nb
            ATOMIC_ADD cases[v], 1
        END
    END
END
""",
}


# Modules de FUNC (fonctions pures, visibles par tes kernels et par l'hote apres IMPORT).
_MODELES_FUNC = {
    'maths': """
# x * x
FUNC @T carre_@s(@T x)
    RETURN x * x
END

# x ramene dans [bas, haut]
FUNC @T borner_@s(@T x, @T bas, @T haut)
    RETURN MIN(MAX(x, bas), haut)
END

# -1, 0 ou 1
FUNC @T signe_@s(@T x)
    IF x > @Z
        RETURN @U
    END
    IF x < @Z
        RETURN -@U
    END
    RETURN @Z
END
""",
    'tableaux': """
# somme de v[debut] ... v[fin - 1]
FUNC @T somme_@s(@T[] v, INT debut, INT fin)
    total = @Z
    k = debut
    WHILE k < fin
        total = total + v[k]
        k = k + 1
    END
    RETURN total
END

# a[0]*b[0] + ... + a[n-1]*b[n-1]
FUNC @T produit_scalaire_@s(@T[] a, @T[] b, INT n)
    total = @Z
    k = 0
    WHILE k < n
        total = total + a[k] * b[k]
        k = k + 1
    END
    RETURN total
END

# plus petit / plus grand des n premieres cases (n >= 1)
FUNC @T minimum_@s(@T[] v, INT n)
    m = v[0]
    k = 1
    WHILE k < n
        m = MIN(m, v[k])
        k = k + 1
    END
    RETURN m
END

FUNC @T maximum_@s(@T[] v, INT n)
    m = v[0]
    k = 1
    WHILE k < n
        m = MAX(m, v[k])
        k = k + 1
    END
    RETURN m
END

# combien de cases parmi les n premieres valent x
FUNC INT compter_@s(@T[] v, @T x, INT n)
    total = 0
    k = 0
    WHILE k < n
        IF v[k] == x
            total = total + 1
        END
        k = k + 1
    END
    RETURN total
END
""",
}

_MODELES_MIXTES = {
    'statistiques': """
# plus grand moins plus petit des n premieres cases (n >= 1)
FUNC @T etendue_@s(@T[] v, INT n)
    bas = v[0]
    haut = v[0]
    k = 1
    WHILE k < n
        bas = MIN(bas, v[k])
        haut = MAX(haut, v[k])
        k = k + 1
    END
    RETURN haut - bas
END
""",
    'tri': """
# Tri par phases pairs/impairs : UN SEUL BLOC d'au moins n / 2 threads (arrondi en haut).
# LAUNCH tri_@s <<<1, 64>>> (a, n)   trie les n premieres cases, de la plus petite a la plus grande
KERNEL tri_@s(@T[] a, INT n)
    phase = 0
    WHILE phase < n
        j = 2 * threadIdx + phase % 2
        IF j + 1 < n
            x = a[j]
            y = a[j + 1]
            IF x > y
                a[j] = y
                a[j + 1] = x
            END
        END
        SYNC
        phase = phase + 1
    END
END

# 1 si les n premieres cases sont rangees dans l'ordre croissant, sinon 0
FUNC INT est_trie_@s(@T[] v, INT n)
    k = 1
    WHILE k < n
        IF v[k - 1] > v[k]
            RETURN 0
        END
        k = k + 1
    END
    RETURN 1
END
""",
    'cumuls': """
# Somme cumulee (v2.33.6) : UN SEUL BLOC d'au moins n threads (n <= taille du bloc, 1024 au plus).
# LAUNCH cumul_@s <<<1, 64>>> (a, n)   remplace a[i] par a[0] + a[1] + ... + a[i], sur place
# (methode « doublement » : au tour d, chaque case ajoute la case d places avant, lue AVANT toute ecriture)
KERNEL cumul_@s(@T[] a, INT n)
    i = threadIdx
    d = 1
    WHILE d < n
        v = @Z
        IF i < n AND i >= d
            v = a[i - d]
        END
        SYNC
        IF i < n AND i >= d
            a[i] = a[i] + v
        END
        SYNC
        d = d * 2
    END
END
""",
}

_MODULES_UINT8 = {
    'images': """
# Des pixels sont des octets (UINT8, 0 a 255). Chaque kernel : un thread par pixel,
# LAUNCH nom <<<blocs, 256>>> (..., n) avec blocs * 256 >= n.

# luminosite : on ajoute gain (positif ou negatif), le resultat reste entre 0 et 255
KERNEL luminosite(UINT8[] p, INT gain, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        p[i] = MAX(0, MIN(255, p[i] + gain))
    END
END

# negatif : 255 - pixel
KERNEL inverser(UINT8[] p, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        p[i] = 255 - p[i]
    END
END

# noir (0) sous le seuil, blanc (255) au-dessus
KERNEL seuil(UINT8[] p, INT limite, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        IF p[i] >= limite
            p[i] = 255
        ELSE
            p[i] = 0
        END
    END
END

# gris = 0,299 rouge + 0,587 vert + 0,114 bleu (en entiers)
KERNEL gris(UINT8[] rouge, UINT8[] vert, UINT8[] bleu, UINT8[] sortie, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        sortie[i] = (299 * rouge[i] + 587 * vert[i] + 114 * bleu[i]) / 1000
    END
END

# flou horizontal : moyenne d'un pixel et de ses deux voisins de gauche et de droite
# (les bords se repetent). Image rangee ligne par ligne. Grille 2D :
# LAUNCH flou_h <<<(blocs_x, blocs_y), (16, 16)>>> (src, dst, largeur, hauteur)
KERNEL flou_h(UINT8[] src, UINT8[] dst, INT largeur, INT hauteur)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF x < largeur AND y < hauteur
        g = MAX(x - 1, 0)
        d = MIN(x + 1, largeur - 1)
        dst[y * largeur + x] = (src[y * largeur + g] + src[y * largeur + x] + src[y * largeur + d]) / 3
    END
END
""",
}

_FUNC_ALEATOIRE_I = """
# Nombres aleatoires (v2.32) : generateur de Park-Miller (multiplicateur 48271, modulo 2^31 - 1).
# Rien ne depasse 64 bits : les resultats sont les memes partout, et un meme programme donne toujours
# les memes nombres (c'est voulu : un test doit etre rejouable).
# L'ETAT est un INT entre 1 et 2147483646. Chaque thread a le sien.

# etat de depart du thread numero 'id' (deux threads voisins ont des suites sans rapport)
FUNC INT rand_graine(INT id, INT graine)
    h = (ABS(id) * 2654435 + ABS(graine) * 7919 + 12345) % 2147483647
    h = (h ^ (h >> 13)) * 1274126177 % 2147483647
    h = (h ^ (h >> 16)) * 2246822519 % 2147483647
    h = (h ^ (h >> 15)) * 668265263 % 2147483647
    IF h == 0
        h = 1
    END
    RETURN h
END

# etat suivant
FUNC INT rand_suivant(INT s)
    RETURN s * 48271 % 2147483647
END

# entier de 0 a n - 1 tire de l'etat s (n <= 2147483646)
FUNC INT rand_entier(INT s, INT n)
    RETURN s % n
END

# nombre FLOAT strictement entre 0 et 1 (jamais 0 ni 1) tire de l'etat s
FUNC FLOAT rand_unite_f(INT s)
    RETURN s / 2147483647.0
END
"""

_FUNC_ENTIERES = {
    'statistiques': """
# moyenne entiere (division entiere) des n premieres cases
FUNC INT moyenne_i(INT[] v, INT n)
    total = 0
    k = 0
    WHILE k < n
        total = total + v[k]
        k = k + 1
    END
    RETURN total / n
END
""",
    'maths': """
# plus grand diviseur commun (Euclide)
FUNC INT pgcd(INT a, INT b)
    x = ABS(a)
    y = ABS(b)
    WHILE y != 0
        r = x % y
        x = y
        y = r
    END
    RETURN x
END

# plus petit commun multiple (0 si l'un des deux vaut 0)
FUNC INT ppcm(INT a, INT b)
    IF (a == 0) OR (b == 0)
        RETURN 0
    END
    RETURN ABS(a / pgcd(a, b) * b)
END

# x puissance n (n >= 0 ; pour n < 0 le resultat est 1)
FUNC INT puissance(INT x, INT n)
    r = 1
    k = 0
    WHILE k < n
        r = r * x
        k = k + 1
    END
    RETURN r
END
""",
}

_FUNC_FLOTTANTES = {
    'statistiques': """
FUNC FLOAT moyenne_f(FLOAT[] v, INT n)
    total = 0.0
    k = 0
    WHILE k < n
        total = total + v[k]
        k = k + 1
    END
    RETURN total / n
END

# variance (population) : moyenne des carres des ecarts a la moyenne
FUNC FLOAT variance_f(FLOAT[] v, INT n)
    m = moyenne_f(v, n)
    total = 0.0
    k = 0
    WHILE k < n
        total = total + (v[k] - m) * (v[k] - m)
        k = k + 1
    END
    RETURN total / n
END

FUNC FLOAT ecart_type_f(FLOAT[] v, INT n)
    RETURN SQRT(variance_f(v, n))
END

FUNC FLOAT covariance_f(FLOAT[] a, FLOAT[] b, INT n)
    ma = moyenne_f(a, n)
    mb = moyenne_f(b, n)
    total = 0.0
    k = 0
    WHILE k < n
        total = total + (a[k] - ma) * (b[k] - mb)
        k = k + 1
    END
    RETURN total / n
END
""",
    'maths': """
# de a (t = 0.0) a b (t = 1.0)
FUNC FLOAT melange(FLOAT a, FLOAT b, FLOAT t)
    RETURN a + (b - a) * t
END

# ---- fonctions mathematiques (v2.32) : ecrites en KuC avec + - * / seulement, donc EXACTEMENT les memes
# ---- resultats dans l'emulateur, en C et en OpenCL (precision visee : environ 1e-15 en relatif).

# puissance de 2 : 2^n pour 0 <= n <= 1023 (exact)
FUNC FLOAT deux_puissance_f(INT n)
    p = 1.0
    b = 2.0
    k = n
    WHILE k > 0
        IF k % 2 == 1
            p = p * b
        END
        k = k / 2
        IF k > 0
            b = b * b
        END
    END
    RETURN p
END

# e puissance x (x est borne a [-700, 700] pour rester dans les nombres representables)
FUNC FLOAT exp_f(FLOAT x)
    y = MIN(MAX(x, -700.0), 700.0)
    t = y * 1.4426950408889634
    k = 0
    IF t >= 0.0
        k = INT(t + 0.5)
    ELSE
        k = INT(t - 0.5)
    END
    r = y - k * 0.693147180369123816490 - k * 1.90821492927058770002e-10
    s = 1.6059043836821613e-10
    s = s * r + 2.08767569878681e-09
    s = s * r + 2.505210838544172e-08
    s = s * r + 2.755731922398589e-07
    s = s * r + 2.7557319223985893e-06
    s = s * r + 2.48015873015873e-05
    s = s * r + 0.0001984126984126984
    s = s * r + 0.001388888888888889
    s = s * r + 0.008333333333333333
    s = s * r + 0.041666666666666664
    s = s * r + 0.16666666666666666
    s = s * r + 0.5
    s = s * r + 1.0
    s = s * r + 1.0
    IF k >= 0
        RETURN s * deux_puissance_f(k)
    END
    RETURN s / deux_puissance_f(-k)
END

# logarithme neperien ; pour x <= 0 rend -1e300 (valeur d'alerte : le logarithme n'existe pas)
FUNC FLOAT log_f(FLOAT x)
    IF x <= 0.0
        RETURN -1.0e300
    END
    m = x
    e = 0
    WHILE m > 1.5
        m = m / 2.0
        e = e + 1
    END
    WHILE m < 0.75
        m = m * 2.0
        e = e - 1
    END
    s = (m - 1.0) / (m + 1.0)
    z = s * s
    q = 0.043478260869565216
    q = q * z + 0.047619047619047616
    q = q * z + 0.05263157894736842
    q = q * z + 0.058823529411764705
    q = q * z + 0.06666666666666667
    q = q * z + 0.07692307692307693
    q = q * z + 0.09090909090909091
    q = q * z + 0.1111111111111111
    q = q * z + 0.14285714285714285
    q = q * z + 0.2
    q = q * z + 0.3333333333333333
    q = q * z + 1.0
    RETURN e * 0.6931471805599453 + 2.0 * s * q
END

# x puissance y, pour x > 0 (sinon : x = 0 donne 0.0 si y > 0, et -1e300 dans les autres cas)
FUNC FLOAT puissance_f(FLOAT x, FLOAT y)
    IF x == 0.0
        IF y > 0.0
            RETURN 0.0
        END
        RETURN -1.0e300
    END
    IF x < 0.0
        RETURN -1.0e300
    END
    RETURN exp_f(y * log_f(x))
END

# ramene un angle (radians) dans [-pi, pi] ; precise a environ |x| * 1e-16
FUNC FLOAT angle_f(FLOAT x)
    t = x * 0.15915494309189535
    k = 0
    IF t >= 0.0
        k = INT(t + 0.5)
    ELSE
        k = INT(t - 0.5)
    END
    RETURN x - k * 6.283185307179586 - k * 2.4492935982947064e-16
END

# sinus (radians)
FUNC FLOAT sin_f(FLOAT x)
    r = angle_f(x)
    IF r > 1.5707963267948966
        r = 3.141592653589793 - r
    END
    IF r < -1.5707963267948966
        r = -3.141592653589793 - r
    END
    z = r * r
    s = -3.868170170630684e-23
    s = s * z + 1.9572941063391263e-20
    s = s * z + -8.22063524662433e-18
    s = s * z + 2.8114572543455206e-15
    s = s * z + -7.647163731819816e-13
    s = s * z + 1.6059043836821613e-10
    s = s * z + -2.505210838544172e-08
    s = s * z + 2.7557319223985893e-06
    s = s * z + -0.0001984126984126984
    s = s * z + 0.008333333333333333
    s = s * z + -0.16666666666666666
    s = s * z + 1.0
    RETURN r * s
END

# cosinus (radians)
FUNC FLOAT cos_f(FLOAT x)
    r = angle_f(x)
    sg = 1.0
    IF r > 1.5707963267948966
        r = 3.141592653589793 - r
        sg = -1.0
    END
    IF r < -1.5707963267948966
        r = -3.141592653589793 - r
        sg = -1.0
    END
    z = r * r
    c = 1.6117375710961184e-24
    c = c * z + -8.896791392450574e-22
    c = c * z + 4.110317623312165e-19
    c = c * z + -1.5619206968586225e-16
    c = c * z + 4.779477332387385e-14
    c = c * z + -1.1470745597729725e-11
    c = c * z + 2.08767569878681e-09
    c = c * z + -2.755731922398589e-07
    c = c * z + 2.48015873015873e-05
    c = c * z + -0.001388888888888889
    c = c * z + 0.041666666666666664
    c = c * z + -0.5
    c = c * z + 1.0
    RETURN sg * c
END

# nombre de loi normale (moyenne 0, ecart-type 1) a partir de DEUX nombres uniformes u1, u2 de ]0, 1[
# (methode de Box-Muller), par exemple rand_unite_f de deux etats successifs
FUNC FLOAT normale_f(FLOAT u1, FLOAT u2)
    RETURN SQRT(-2.0 * log_f(u1)) * cos_f(6.283185307179586 * u2)
END

# tangente (radians) = sin / cos ; si cos est quasi nul (angle proche de pi/2), rend +-1e300 (valeur d'alerte)
FUNC FLOAT tan_f(FLOAT x)
    c = cos_f(x)
    s = sin_f(x)
    IF c < 1.0e-300
        IF c > -1.0e-300
            IF s < 0.0
                RETURN -1.0e300
            END
            RETURN 1.0e300
        END
    END
    RETURN s / c
END

# angle (radians, de -pi a pi) du point (x, y) : comme atan2 de la libm. atan2_f(0.0, 0.0) rend 0.0.
# On ramene le rapport t = petit / grand dans [0, 1], on le reduit deux fois (atan t = 2 atan(t / (1 + SQRT(1 + t t)))),
# puis une serie courte ; enfin on remet les cadrans. Seulement + - * / et SQRT : memes resultats partout.
FUNC FLOAT atan2_f(FLOAT y, FLOAT x)
    ax = ABS(x)
    ay = ABS(y)
    IF ax == 0.0
        IF ay == 0.0
            RETURN 0.0
        END
    END
    gd = ax
    pt = ay
    IF ay > ax
        gd = ay
        pt = ax
    END
    t = pt / gd
    t = t / (1.0 + SQRT(1.0 + t * t))
    t = t / (1.0 + SQRT(1.0 + t * t))
    z = t * t
    a = 0.04
    a = a * z + -0.043478260869565216
    a = a * z + 0.047619047619047616
    a = a * z + -0.05263157894736842
    a = a * z + 0.058823529411764705
    a = a * z + -0.06666666666666667
    a = a * z + 0.07692307692307693
    a = a * z + -0.09090909090909091
    a = a * z + 0.1111111111111111
    a = a * z + -0.14285714285714285
    a = a * z + 0.2
    a = a * z + -0.3333333333333333
    a = a * z + 1.0
    r = 4.0 * t * a
    IF ay > ax
        r = 1.5707963267948966 - r
    END
    IF x < 0.0
        r = 3.141592653589793 - r
    END
    IF y < 0.0
        r = -r
    END
    RETURN r
END

# arc tangente (de -pi/2 a pi/2)
FUNC FLOAT atan_f(FLOAT x)
    RETURN atan2_f(x, 1.0)
END
""",
}


# ---------------------------------------------------------------------------------------------------------------------
# Module fourier (v2.34.13) : transformee de Fourier. KuC n'a pas de nombres complexes : un signal = DEUX tableaux FLOAT,
# re (partie reelle) et im (partie imaginaire). Les cos / sin viennent de maths (importe tout seul avec fourier).
_MODULE_FOURIER = {
    'fourier': """
IMPORT maths

# 1 si n est une puissance de 2 (1, 2, 4, 8, ...), sinon 0
FUNC INT puissance_de_deux_i(INT n)
    r = 0
    IF n >= 1
        m = n
        WHILE m % 2 == 0
            m = m / 2
        END
        IF m == 1
            r = 1
        END
    END
    RETURN r
END

# Transformee de Fourier rapide (FFT), sur place. UN SEUL BLOC (n'importe quel nombre de threads).
# n = puissance de 2 ; sens = 1 : transformee directe  X[k] = somme de x[j] * exp(-2 i pi j k / n)
#                       sens = -1 : transformee inverse (divisee par n : inverse(directe(x)) = x)
# LAUNCH fft_f <<<1, 64>>> (re, im, n, 1)
KERNEL fft_f(FLOAT[] re, FLOAT[] im, INT n, INT sens)
    i = threadIdx
    WHILE i < n
        j = 0
        t = i
        m = n
        WHILE m > 1
            j = j * 2 + t % 2
            t = t / 2
            m = m / 2
        END
        IF j > i
            xr = re[i]
            xi = im[i]
            re[i] = re[j]
            im[i] = im[j]
            re[j] = xr
            im[j] = xi
        END
        i = i + blockDim
    END
    SYNC
    taille = 2
    WHILE taille <= n
        demi = taille / 2
        b = threadIdx
        WHILE b < n / 2
            k = b % demi
            p = (b / demi) * taille + k
            q = p + demi
            ang = -1.0 * sens * 6.283185307179586 * k / taille
            wr = cos_f(ang)
            wi = sin_f(ang)
            xr = re[q] * wr - im[q] * wi
            xi = re[q] * wi + im[q] * wr
            re[q] = re[p] - xr
            im[q] = im[p] - xi
            re[p] = re[p] + xr
            im[p] = im[p] + xi
            b = b + blockDim
        END
        SYNC
        taille = taille * 2
    END
    IF sens < 0
        i = threadIdx
        WHILE i < n
            re[i] = re[i] / n
            im[i] = im[i] / n
            i = i + blockDim
        END
    END
END

# Transformee de Fourier DIRECTE lente (n'importe quel n, pas seulement une puissance de 2) : un thread par frequence k.
# LAUNCH dft_f <<<(n + 63) / 64, 64>>> (re, im, sre, sim, n)   sre, sim = les n cases de sortie
KERNEL dft_f(FLOAT[] re, FLOAT[] im, FLOAT[] sre, FLOAT[] sim, INT n)
    k = blockIdx * blockDim + threadIdx
    IF k < n
        ar = 0.0
        ai = 0.0
        j = 0
        WHILE j < n
            ang = -6.283185307179586 * ((j * k) % n) / n
            wr = cos_f(ang)
            wi = sin_f(ang)
            ar = ar + re[j] * wr - im[j] * wi
            ai = ai + re[j] * wi + im[j] * wr
            j = j + 1
        END
        sre[k] = ar
        sim[k] = ai
    END
END

# La plus petite puissance de 2 qui est >= n (1 si n <= 1)
FUNC INT puissance_de_deux_sup_i(INT n)
    p = 1
    WHILE p < n
        p = p * 2
    END
    RETURN p
END

# v2.34.20 : FFT de PLUSIEURS lignes a la fois. Le tableau contient `hauteur` lignes de n cases l'une derriere l'autre ;
# le bloc numero b transforme la ligne b. n = puissance de 2. sens = 1 (directe) ou -1 (inverse, divisee par n).
# LAUNCH fft_lignes_f <<<hauteur, 64>>> (re, im, n, 1)
KERNEL fft_lignes_f(FLOAT[] re, FLOAT[] im, INT n, INT sens)
    base = blockIdx * n
    i = threadIdx
    WHILE i < n
        j = 0
        t = i
        m = n
        WHILE m > 1
            j = j * 2 + t % 2
            t = t / 2
            m = m / 2
        END
        IF j > i
            xr = re[base + i]
            xi = im[base + i]
            re[base + i] = re[base + j]
            im[base + i] = im[base + j]
            re[base + j] = xr
            im[base + j] = xi
        END
        i = i + blockDim
    END
    SYNC
    taille = 2
    WHILE taille <= n
        demi = taille / 2
        b = threadIdx
        WHILE b < n / 2
            k = b % demi
            p = base + (b / demi) * taille + k
            q = p + demi
            ang = -1.0 * sens * 6.283185307179586 * k / taille
            wr = cos_f(ang)
            wi = sin_f(ang)
            xr = re[q] * wr - im[q] * wi
            xi = re[q] * wi + im[q] * wr
            re[q] = re[p] - xr
            im[q] = im[p] - xi
            re[p] = re[p] + xr
            im[p] = im[p] + xi
            b = b + blockDim
        END
        SYNC
        taille = taille * 2
    END
    IF sens < 0
        i = threadIdx
        WHILE i < n
            re[base + i] = re[base + i] / n
            im[base + i] = im[base + i] / n
            i = i + blockDim
        END
    END
END

# v2.34.20 : transpose une image complexe de `largeur` x `hauteur` (un thread par case). La sortie fait `hauteur` x `largeur`.
# LAUNCH transposer_complexe_f <<<(largeur * hauteur + 63) / 64, 64>>> (re, im, ore, oim, largeur, hauteur)
KERNEL transposer_complexe_f(FLOAT[] re, FLOAT[] im, FLOAT[] ore, FLOAT[] oim, INT largeur, INT hauteur)
    t = blockIdx * blockDim + threadIdx
    IF t < largeur * hauteur
        x = t % largeur
        y = t / largeur
        ore[x * hauteur + y] = re[t]
        oim[x * hauteur + y] = im[t]
    END
END

# v2.34.20 : FFT de taille QUELCONQUE n (algorithme de Bluestein). Trois etapes, m = puissance de 2 >= 2 n - 1 :
#   bluestein_avant_f   remplit ar, ai (le signal multiplie par une onde) et br, bi (l'onde elle-meme), tableaux de m cases
#   fft_f sur (ar, ai) et sur (br, bi), produit_complexe_f, fft_f inverse sur (ar, ai)       (une convolution de taille m)
#   bluestein_apres_f   remultiplie par l'onde et ecrit le resultat dans re, im
# sens = 1 : directe ; sens = -1 : inverse (divisee par n). Le plus simple : kuc.fft(re, im) depuis Python (il fait tout cela).
KERNEL bluestein_avant_f(FLOAT[] re, FLOAT[] im, FLOAT[] ar, FLOAT[] ai, FLOAT[] br, FLOAT[] bi, INT n, INT m, INT sens)
    k = blockIdx * blockDim + threadIdx
    IF k < m
        IF k < n
            ang = -1.0 * sens * 3.141592653589793 * ((k * k) % (2 * n)) / n
            wr = cos_f(ang)
            wi = sin_f(ang)
            ar[k] = re[k] * wr - im[k] * wi
            ai[k] = re[k] * wi + im[k] * wr
        ELSE
            ar[k] = 0.0
            ai[k] = 0.0
        END
        d = -1
        IF k < n
            d = k
        END
        IF m - k < n
            d = m - k
        END
        IF d >= 0
            ang = -1.0 * sens * 3.141592653589793 * ((d * d) % (2 * n)) / n
            br[k] = cos_f(ang)
            bi[k] = -1.0 * sin_f(ang)
        ELSE
            br[k] = 0.0
            bi[k] = 0.0
        END
    END
END

KERNEL bluestein_apres_f(FLOAT[] cr, FLOAT[] ci, FLOAT[] re, FLOAT[] im, INT n, INT sens)
    k = blockIdx * blockDim + threadIdx
    IF k < n
        ang = -1.0 * sens * 3.141592653589793 * ((k * k) % (2 * n)) / n
        wr = cos_f(ang)
        wi = sin_f(ang)
        xr = cr[k] * wr - ci[k] * wi
        xi = cr[k] * wi + ci[k] * wr
        IF sens < 0
            xr = xr / n
            xi = xi / n
        END
        re[k] = xr
        im[k] = xi
    END
END

# module (amplitude) de chaque frequence : mod[k] = racine(re[k]^2 + im[k]^2)
KERNEL spectre_f(FLOAT[] re, FLOAT[] im, FLOAT[] mod, INT n)
    k = blockIdx * blockDim + threadIdx
    IF k < n
        mod[k] = SQRT(re[k] * re[k] + im[k] * im[k])
    END
END

# produit de deux signaux complexes, case par case : (ar, ai) = (ar, ai) * (br, bi)   (sert a la convolution)
KERNEL produit_complexe_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] br, FLOAT[] bi, INT n)
    k = blockIdx * blockDim + threadIdx
    IF k < n
        xr = ar[k] * br[k] - ai[k] * bi[k]
        xi = ar[k] * bi[k] + ai[k] * br[k]
        ar[k] = xr
        ai[k] = xi
    END
END
""",
}


# ---------------------------------------------------------------------------------------------------------------------
# Module sons (v2.34.13) : un son = un tableau FLOAT, un echantillon par case, valeurs entre -1.0 et 1.0 ; 'taux' = echantillons
# par seconde (44100 pour un CD). Ecrit en KuC pur (+ - * / et sin_f) : memes chiffres dans l'emulateur et en C.
# Les fichiers WAV se lisent et s'ecrivent depuis Python : kuc.lire_wav / kuc.ecrire_wav.
_MODULE_SONS = {
    'sons': """
IMPORT maths
IMPORT aleatoire

# fraction de t (0.0 <= t) : t - partie entiere
FUNC FLOAT son_phase_f(FLOAT t)
    RETURN t - INT(t)
END

# frequence (Hz) de la note situee a 'demi_tons' demi-tons du la central (440 Hz) ; 0 = la, 3 = do, -9 = do grave, 12 = la aigu
FUNC FLOAT son_note_f(INT demi_tons)
    RETURN 440.0 * puissance_f(2.0, demi_tons / 12.0)
END

# --- generateurs : une onde de frequence freq (Hz) ecrite dans out ; un thread par echantillon ; amp = hauteur (0.0 a 1.0)
KERNEL son_sinus_f(FLOAT[] out, INT n, FLOAT freq, FLOAT taux, FLOAT amp)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        out[i] = amp * sin_f(6.283185307179586 * son_phase_f(freq * i / taux))
    END
END

# comme son_sinus_f mais AJOUTE a ce qui est deja dans out (pour faire un accord)
KERNEL son_ajouter_sinus_f(FLOAT[] out, INT n, FLOAT freq, FLOAT taux, FLOAT amp)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        out[i] = out[i] + amp * sin_f(6.283185307179586 * son_phase_f(freq * i / taux))
    END
END

KERNEL son_carre_f(FLOAT[] out, INT n, FLOAT freq, FLOAT taux, FLOAT amp)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        IF son_phase_f(freq * i / taux) < 0.5
            out[i] = amp
        ELSE
            out[i] = -amp
        END
    END
END

KERNEL son_scie_f(FLOAT[] out, INT n, FLOAT freq, FLOAT taux, FLOAT amp)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        out[i] = amp * (2.0 * son_phase_f(freq * i / taux) - 1.0)
    END
END

KERNEL son_triangle_f(FLOAT[] out, INT n, FLOAT freq, FLOAT taux, FLOAT amp)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        p = son_phase_f(freq * i / taux)
        IF p < 0.5
            out[i] = amp * (4.0 * p - 1.0)
        ELSE
            out[i] = amp * (3.0 - 4.0 * p)
        END
    END
END

# bruit blanc (le meme a chaque fois pour une meme graine)
KERNEL son_bruit_f(FLOAT[] out, INT n, INT graine, FLOAT amp)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        s = rand_suivant(rand_graine(i, graine))
        out[i] = amp * (2.0 * rand_unite_f(s) - 1.0)
    END
END

# --- effets : un thread par echantillon
# multiplie par g (g = 0.5 : moitie moins fort), sur place
KERNEL son_gain_f(FLOAT[] a, INT n, FLOAT g)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        a[i] = a[i] * g
    END
END

# out = ga * a + gb * b
KERNEL son_melange_f(FLOAT[] a, FLOAT[] b, FLOAT[] out, INT n, FLOAT ga, FLOAT gb)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        out[i] = ga * a[i] + gb * b[i]
    END
END

# echo : sor = ent + gain * (ent decale de 'retard' echantillons) ; retard = taux * secondes
KERNEL son_echo_f(FLOAT[] ent, FLOAT[] sor, INT n, INT retard, FLOAT gain)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        v = ent[i]
        IF i >= retard
            v = v + gain * ent[i - retard]
        END
        sor[i] = v
    END
END

# enveloppe : monte de 0 a 1 sur 'attaque' echantillons au debut, redescend sur 'relache' echantillons a la fin (evite les claquements)
KERNEL son_enveloppe_f(FLOAT[] a, INT n, INT attaque, INT relache)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        g = 1.0
        IF i < attaque
            g = (i + 1.0) / (attaque + 1.0)
        END
        reste = n - 1 - i
        IF reste < relache
            g2 = (reste + 1.0) / (relache + 1.0)
            IF g2 < g
                g = g2
            END
        END
        a[i] = a[i] * g
    END
END

# ecrete : aucune valeur au-dela de -m et m
KERNEL son_limiter_f(FLOAT[] a, INT n, FLOAT m)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        IF a[i] > m
            a[i] = m
        END
        IF a[i] < -m
            a[i] = -m
        END
    END
END

# --- filtres
# moyenne glissante sur les 'largeur' derniers echantillons : adoucit (passe-bas), un thread par echantillon
KERNEL son_moyenne_mobile_f(FLOAT[] ent, FLOAT[] sor, INT n, INT largeur)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        total = 0.0
        k = 0
        WHILE k < largeur
            IF i - k >= 0
                total = total + ent[i - k]
            END
            k = k + 1
        END
        sor[i] = total / largeur
    END
END

# passe-bas simple : sor[i] = sor[i-1] + alpha * (ent[i] - sor[i-1]), 0 < alpha <= 1 (petit = plus sourd).
# Chaque echantillon depend du precedent : UN SEUL thread (LAUNCH son_passe_bas_f <<<1, 1>>> (...)).
# Plus d'un million d'echantillons : monte la limite de tours (option --tours-max).
KERNEL son_passe_bas_f(FLOAT[] ent, FLOAT[] sor, INT n, FLOAT alpha)
    y = 0.0
    i = 0
    WHILE i < n
        y = y + alpha * (ent[i] - y)
        sor[i] = y
        i = i + 1
    END
END

# passe-haut simple (garde ce qui bouge vite, retire les sons graves) : meme remarque, UN SEUL thread
KERNEL son_passe_haut_f(FLOAT[] ent, FLOAT[] sor, INT n, FLOAT alpha)
    y = 0.0
    i = 0
    WHILE i < n
        y = y + alpha * (ent[i] - y)
        sor[i] = ent[i] - y
        i = i + 1
    END
END

# --- mesures et conversion
# valeur absolue la plus grande
FUNC FLOAT son_crete_f(FLOAT[] a, INT n)
    m = 0.0
    k = 0
    WHILE k < n
        m = MAX(m, ABS(a[k]))
        k = k + 1
    END
    RETURN m
END

# niveau moyen (racine de la moyenne des carres)
FUNC FLOAT son_rms_f(FLOAT[] a, INT n)
    total = 0.0
    k = 0
    WHILE k < n
        total = total + a[k] * a[k]
        k = k + 1
    END
    RETURN SQRT(total / n)
END

# frequence (Hz) du pic le plus fort d'un spectre (mod = sortie de spectre_f sur n cases, taux = echantillons par seconde)
# On cherche entre la case 1 et n / 2 (la 2e moitie est le miroir de la 1re).
FUNC FLOAT son_pic_f(FLOAT[] mod, INT n, FLOAT taux)
    meilleur = 1
    k = 2
    WHILE k <= n / 2
        IF mod[k] > mod[meilleur]
            meilleur = k
        END
        k = k + 1
    END
    RETURN meilleur * taux / n
END

# FLOAT (-1.0 a 1.0) -> entier 16 bits (-32767 a 32767), arrondi, ecrete : ce que contient un fichier WAV
KERNEL son_vers_pcm_i(FLOAT[] ent, INT[] sor, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        v = ent[i] * 32767.0
        r = 0
        IF v >= 0.0
            r = INT(v + 0.5)
        ELSE
            r = -INT(0.5 - v)
        END
        IF r > 32767
            r = 32767
        END
        IF r < -32767
            r = -32767
        END
        sor[i] = r
    END
END

# entier 16 bits -> FLOAT
KERNEL pcm_vers_son_f(INT[] ent, FLOAT[] sor, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        sor[i] = ent[i] / 32768.0
    END
END
""",
}


# ---------------------------------------------------------------------------------------------------------------------
# Module video (v2.34.13) : petits kernels pour fabriquer les images d'une video. Une image = un tableau INT de pixels (0 a 255) :
# gris = 1 nombre par pixel ; couleur = 3 nombres par pixel (rouge, vert, bleu). La video elle-meme s'ecrit depuis Python :
# kuc.ecrire_avi(...) (AVI avec son) ou kuc.ecrire_gif(...) (image animee).
_MODULE_VIDEO = {
    'video': """
# gris (n pixels) -> couleur (3n nombres) : le meme gris en rouge, vert et bleu
KERNEL video_gris_vers_rgb_i(INT[] gris, INT[] rgb, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        rgb[3 * i] = gris[i]
        rgb[3 * i + 1] = gris[i]
        rgb[3 * i + 2] = gris[i]
    END
END

# fondu enchaine : out = (a * (den - num) + b * num) / den ; num va de 0 (image a) a den (image b)
KERNEL video_fondu_i(INT[] a, INT[] b, INT[] out, INT n, INT num, INT den)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        out[i] = (a[i] * (den - num) + b[i] * num) / den
    END
END

# ajoute delta a chaque valeur (negatif : plus sombre), ramene entre 0 et 255
KERNEL video_luminosite_i(INT[] a, INT[] out, INT n, INT delta)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        v = a[i] + delta
        IF v < 0
            v = 0
        END
        IF v > 255
            v = 255
        END
        out[i] = v
    END
END

# fait defiler une image GRISE vers la droite de dx pixels (ce qui sort a droite revient a gauche)
KERNEL video_defiler_i(INT[] a, INT[] out, INT largeur, INT hauteur, INT dx)
    i = blockIdx * blockDim + threadIdx
    IF i < largeur * hauteur
        x = i % largeur
        y = i / largeur
        out[i] = a[y * largeur + (x + largeur - dx % largeur) % largeur]
    END
END
""",
}


# ---------------------------------------------------------------------------
# Modules de mathematiques (v2.34.16) : complexes, equadiff, calcul, polynomes, algebre.
# Aucun changement du langage : un nombre complexe = deux FLOAT (partie reelle, partie imaginaire) et un
# vecteur complexe = deux tableaux FLOAT (re, im), comme dans le module fourier. Tout est en FLOAT.
# ---------------------------------------------------------------------------
_MODULES_MATHS = {
    'complexes': """
IMPORT maths

# Un complexe a + b i s'ecrit avec deux FLOAT (a, b). z1 = (a, b), z2 = (c, d).
# FUNC : un resultat par FUNC (partie reelle _re, partie imaginaire _im).

FUNC FLOAT c_module(FLOAT a, FLOAT b)
    RETURN SQRT(a * a + b * b)
END

# argument (angle) dans ]-pi, pi] ; l'argument de 0 est 0
FUNC FLOAT c_argument(FLOAT a, FLOAT b)
    r = 0.0
    IF a != 0.0
        r = atan2_f(b, a)
    ELSE
        IF b != 0.0
            r = atan2_f(b, a)
        END
    END
    RETURN r
END

FUNC FLOAT c_mul_re(FLOAT a, FLOAT b, FLOAT c, FLOAT d)
    RETURN a * c - b * d
END

FUNC FLOAT c_mul_im(FLOAT a, FLOAT b, FLOAT c, FLOAT d)
    RETURN a * d + b * c
END

# division : erreur si z2 = 0
FUNC FLOAT c_div_re(FLOAT a, FLOAT b, FLOAT c, FLOAT d)
    RETURN (a * c + b * d) / (c * c + d * d)
END

FUNC FLOAT c_div_im(FLOAT a, FLOAT b, FLOAT c, FLOAT d)
    RETURN (b * c - a * d) / (c * c + d * d)
END

# exp(a + b i) = exp(a) (cos b + i sin b)
FUNC FLOAT c_exp_re(FLOAT a, FLOAT b)
    RETURN exp_f(a) * cos_f(b)
END

FUNC FLOAT c_exp_im(FLOAT a, FLOAT b)
    RETURN exp_f(a) * sin_f(b)
END

# logarithme principal : ln|z| + i arg(z) ; erreur si z = 0
FUNC FLOAT c_ln_re(FLOAT a, FLOAT b)
    RETURN log_f(SQRT(a * a + b * b))
END

FUNC FLOAT c_ln_im(FLOAT a, FLOAT b)
    RETURN c_argument(a, b)
END

# racine carree principale (partie reelle >= 0)
FUNC FLOAT c_sqrt_re(FLOAT a, FLOAT b)
    m = SQRT(a * a + b * b)
    RETURN SQRT((m + a) / 2.0)
END

FUNC FLOAT c_sqrt_im(FLOAT a, FLOAT b)
    m = SQRT(a * a + b * b)
    r = SQRT((m - a) / 2.0)
    IF b < 0.0
        r = 0.0 - r
    END
    RETURN r
END

# puissance entiere n >= 0 (multiplications repetees, exacte pour les petits n)
FUNC FLOAT c_puissance_re(FLOAT a, FLOAT b, INT n)
    pr = 1.0
    pi = 0.0
    k = 0
    WHILE k < n
        t = pr * a - pi * b
        pi = pr * b + pi * a
        pr = t
        k = k + 1
    END
    RETURN pr
END

FUNC FLOAT c_puissance_im(FLOAT a, FLOAT b, INT n)
    pr = 1.0
    pi = 0.0
    k = 0
    WHILE k < n
        t = pr * a - pi * b
        pi = pr * b + pi * a
        pr = t
        k = k + 1
    END
    RETURN pi
END

# --- vecteurs complexes : (ar, ai), (br, bi), resultat (cr, ci), n elements, un thread par element ---
KERNEL c_add_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] br, FLOAT[] bi, FLOAT[] cr, FLOAT[] ci, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        cr[i] = ar[i] + br[i]
        ci[i] = ai[i] + bi[i]
    END
END

KERNEL c_sub_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] br, FLOAT[] bi, FLOAT[] cr, FLOAT[] ci, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        cr[i] = ar[i] - br[i]
        ci[i] = ai[i] - bi[i]
    END
END

KERNEL c_mul_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] br, FLOAT[] bi, FLOAT[] cr, FLOAT[] ci, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        cr[i] = ar[i] * br[i] - ai[i] * bi[i]
        ci[i] = ar[i] * bi[i] + ai[i] * br[i]
    END
END

# division terme a terme : erreur si un b[i] vaut 0
KERNEL c_div_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] br, FLOAT[] bi, FLOAT[] cr, FLOAT[] ci, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        d = br[i] * br[i] + bi[i] * bi[i]
        cr[i] = (ar[i] * br[i] + ai[i] * bi[i]) / d
        ci[i] = (ai[i] * br[i] - ar[i] * bi[i]) / d
    END
END

# conjugue : (a, -b)
KERNEL c_conjugue_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] cr, FLOAT[] ci, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        cr[i] = ar[i]
        ci[i] = 0.0 - ai[i]
    END
END

# multiplication par un reel k
KERNEL c_echelle_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] cr, FLOAT[] ci, INT n, FLOAT k)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        cr[i] = ar[i] * k
        ci[i] = ai[i] * k
    END
END

KERNEL c_module_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] m, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        m[i] = SQRT(ar[i] * ar[i] + ai[i] * ai[i])
    END
END

KERNEL c_argument_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] ang, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        ang[i] = c_argument(ar[i], ai[i])
    END
END

KERNEL c_exp_f(FLOAT[] ar, FLOAT[] ai, FLOAT[] cr, FLOAT[] ci, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        cr[i] = c_exp_re(ar[i], ai[i])
        ci[i] = c_exp_im(ar[i], ai[i])
    END
END

# coordonnees polaires (module, angle) -> cartesiennes (re, im)
KERNEL c_depuis_polaire_f(FLOAT[] m, FLOAT[] ang, FLOAT[] cr, FLOAT[] ci, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        cr[i] = m[i] * cos_f(ang[i])
        ci[i] = m[i] * sin_f(ang[i])
    END
END
""",

    'equadiff': """
IMPORT maths

# Equations differentielles, resolues en parallele : un thread = un systeme (une condition initiale).
# KuC n'a pas de pointeur de fonction : on ne donne pas « y' = f(y) » en parametre. Il y a (1) le cas
# lineaire y' = A y pour n'importe quelle matrice A, et (2) des systemes classiques ecrits en dur.
# h = pas de temps, pas = nombre de pas a faire dans CET appel (rappelle le kernel pour continuer).

# y' = A y. y : nsys vecteurs de taille dim (le systeme s est y[s*dim ... s*dim+dim-1], modifie sur place).
# a : matrice dim x dim (ligne par ligne). w : tableau de travail de nsys * dim cases.
# LAUNCH euler_lineaire_f <<<1, 64>>> (y, a, w, dim, nsys, 0.001, 1000)
KERNEL euler_lineaire_f(FLOAT[] y, FLOAT[] a, FLOAT[] w, INT dim, INT nsys, FLOAT h, INT pas)
    s = blockIdx * blockDim + threadIdx
    IF s < nsys
        base = s * dim
        p = 0
        WHILE p < pas
            i = 0
            WHILE i < dim
                t = 0.0
                j = 0
                WHILE j < dim
                    t = t + a[i * dim + j] * y[base + j]
                    j = j + 1
                END
                w[base + i] = t
                i = i + 1
            END
            i = 0
            WHILE i < dim
                y[base + i] = y[base + i] + h * w[base + i]
                i = i + 1
            END
            p = p + 1
        END
    END
END

# Runge-Kutta d'ordre 4 pour y' = A y. w : tableau de travail de nsys * 5 * dim cases.
KERNEL rk4_lineaire_f(FLOAT[] y, FLOAT[] a, FLOAT[] w, INT dim, INT nsys, FLOAT h, INT pas)
    s = blockIdx * blockDim + threadIdx
    IF s < nsys
        base = s * 5 * dim
        yb = s * dim
        p = 0
        WHILE p < pas
            # k1 = A y
            i = 0
            WHILE i < dim
                t = 0.0
                j = 0
                WHILE j < dim
                    t = t + a[i * dim + j] * y[yb + j]
                    j = j + 1
                END
                w[base + i] = t
                i = i + 1
            END
            # k2 = A (y + h/2 k1)
            i = 0
            WHILE i < dim
                t = 0.0
                j = 0
                WHILE j < dim
                    t = t + a[i * dim + j] * (y[yb + j] + 0.5 * h * w[base + j])
                    j = j + 1
                END
                w[base + dim + i] = t
                i = i + 1
            END
            # k3 = A (y + h/2 k2)
            i = 0
            WHILE i < dim
                t = 0.0
                j = 0
                WHILE j < dim
                    t = t + a[i * dim + j] * (y[yb + j] + 0.5 * h * w[base + dim + j])
                    j = j + 1
                END
                w[base + 2 * dim + i] = t
                i = i + 1
            END
            # k4 = A (y + h k3)
            i = 0
            WHILE i < dim
                t = 0.0
                j = 0
                WHILE j < dim
                    t = t + a[i * dim + j] * (y[yb + j] + h * w[base + 2 * dim + j])
                    j = j + 1
                END
                w[base + 3 * dim + i] = t
                i = i + 1
            END
            i = 0
            WHILE i < dim
                y[yb + i] = y[yb + i] + h / 6.0 * (w[base + i] + 2.0 * w[base + dim + i] + 2.0 * w[base + 2 * dim + i] + w[base + 3 * dim + i])
                i = i + 1
            END
            p = p + 1
        END
    END
END

# croissance logistique y' = r y (1 - y / k) ; y : n conditions initiales (Runge-Kutta 4)
KERNEL logistique_rk4_f(FLOAT[] y, INT n, FLOAT r, FLOAT k, FLOAT h, INT pas)
    s = blockIdx * blockDim + threadIdx
    IF s < n
        v = y[s]
        p = 0
        WHILE p < pas
            k1 = r * v * (1.0 - v / k)
            u = v + 0.5 * h * k1
            k2 = r * u * (1.0 - u / k)
            u = v + 0.5 * h * k2
            k3 = r * u * (1.0 - u / k)
            u = v + h * k3
            k4 = r * u * (1.0 - u / k)
            v = v + h / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            p = p + 1
        END
        y[s] = v
    END
END

# pendule : theta'' = - g_sur_l * sin(theta) ; angle th[], vitesse angulaire om[] (Runge-Kutta 4)
KERNEL pendule_rk4_f(FLOAT[] th, FLOAT[] om, INT n, FLOAT g_sur_l, FLOAT h, INT pas)
    s = blockIdx * blockDim + threadIdx
    IF s < n
        x = th[s]
        v = om[s]
        p = 0
        WHILE p < pas
            a1 = v
            b1 = 0.0 - g_sur_l * sin_f(x)
            a2 = v + 0.5 * h * b1
            b2 = 0.0 - g_sur_l * sin_f(x + 0.5 * h * a1)
            a3 = v + 0.5 * h * b2
            b3 = 0.0 - g_sur_l * sin_f(x + 0.5 * h * a2)
            a4 = v + h * b3
            b4 = 0.0 - g_sur_l * sin_f(x + h * a3)
            x = x + h / 6.0 * (a1 + 2.0 * a2 + 2.0 * a3 + a4)
            v = v + h / 6.0 * (b1 + 2.0 * b2 + 2.0 * b3 + b4)
            p = p + 1
        END
        th[s] = x
        om[s] = v
    END
END

# proies (x) et predateurs (y) de Lotka-Volterra : x' = alpha x - beta x y ; y' = delta x y - gamma y
KERNEL lotka_volterra_rk4_f(FLOAT[] x, FLOAT[] y, INT n, FLOAT alpha, FLOAT beta, FLOAT delta, FLOAT gamma, FLOAT h, INT pas)
    s = blockIdx * blockDim + threadIdx
    IF s < n
        u = x[s]
        v = y[s]
        p = 0
        WHILE p < pas
            a1 = alpha * u - beta * u * v
            b1 = delta * u * v - gamma * v
            u2 = u + 0.5 * h * a1
            v2 = v + 0.5 * h * b1
            a2 = alpha * u2 - beta * u2 * v2
            b2 = delta * u2 * v2 - gamma * v2
            u3 = u + 0.5 * h * a2
            v3 = v + 0.5 * h * b2
            a3 = alpha * u3 - beta * u3 * v3
            b3 = delta * u3 * v3 - gamma * v3
            u4 = u + h * a3
            v4 = v + h * b3
            a4 = alpha * u4 - beta * u4 * v4
            b4 = delta * u4 * v4 - gamma * v4
            u = u + h / 6.0 * (a1 + 2.0 * a2 + 2.0 * a3 + a4)
            v = v + h / 6.0 * (b1 + 2.0 * b2 + 2.0 * b3 + b4)
            p = p + 1
        END
        x[s] = u
        y[s] = v
    END
END

# attracteur de Lorenz : x' = sigma (y - x) ; y' = x (rho - z) - y ; z' = x y - beta z
# classique : sigma = 10, rho = 28, beta = 8/3 ; chaos : deux departs presque egaux s'ecartent vite
KERNEL lorenz_rk4_f(FLOAT[] x, FLOAT[] y, FLOAT[] z, INT n, FLOAT sigma, FLOAT rho, FLOAT beta, FLOAT h, INT pas)
    s = blockIdx * blockDim + threadIdx
    IF s < n
        u = x[s]
        v = y[s]
        w = z[s]
        p = 0
        WHILE p < pas
            a1 = sigma * (v - u)
            b1 = u * (rho - w) - v
            c1 = u * v - beta * w
            u2 = u + 0.5 * h * a1
            v2 = v + 0.5 * h * b1
            w2 = w + 0.5 * h * c1
            a2 = sigma * (v2 - u2)
            b2 = u2 * (rho - w2) - v2
            c2 = u2 * v2 - beta * w2
            u3 = u + 0.5 * h * a2
            v3 = v + 0.5 * h * b2
            w3 = w + 0.5 * h * c2
            a3 = sigma * (v3 - u3)
            b3 = u3 * (rho - w3) - v3
            c3 = u3 * v3 - beta * w3
            u4 = u + h * a3
            v4 = v + h * b3
            w4 = w + h * c3
            a4 = sigma * (v4 - u4)
            b4 = u4 * (rho - w4) - v4
            c4 = u4 * v4 - beta * w4
            u = u + h / 6.0 * (a1 + 2.0 * a2 + 2.0 * a3 + a4)
            v = v + h / 6.0 * (b1 + 2.0 * b2 + 2.0 * b3 + b4)
            w = w + h / 6.0 * (c1 + 2.0 * c2 + 2.0 * c3 + c4)
            p = p + 1
        END
        x[s] = u
        y[s] = v
        z[s] = w
    END
END
""",

    'calcul': """
# Calcul sur des mesures echantillonnees : y[i] = f(x0 + i h), pas h constant.
# Les « aires » se somment ensuite avec IMPORT reductions (somme) ou IMPORT cumuls (integrale cumulee).

# aire du trapeze i (entre i et i+1), pour i de 0 a n-2 : a[i] = h (y[i] + y[i+1]) / 2
KERNEL aires_trapezes_f(FLOAT[] y, FLOAT[] a, INT n, FLOAT h)
    i = blockIdx * blockDim + threadIdx
    IF i < n - 1
        a[i] = h * (y[i] + y[i + 1]) / 2.0
    END
END

# Simpson : n doit etre impair (2m + 1 points) ; panneau p (de 0 a m-1) : a[p] = h/3 (y[2p] + 4 y[2p+1] + y[2p+2])
KERNEL aires_simpson_f(FLOAT[] y, FLOAT[] a, INT n, FLOAT h)
    p = blockIdx * blockDim + threadIdx
    IF 2 * p + 2 < n
        a[p] = h / 3.0 * (y[2 * p] + 4.0 * y[2 * p + 1] + y[2 * p + 2])
    END
END

# derivee premiere : centree a l'interieur (ordre 2), unilaterale d'ordre 2 aux deux bouts (n >= 3)
KERNEL derivee_f(FLOAT[] y, FLOAT[] d, INT n, FLOAT h)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        IF i == 0
            d[i] = (0.0 - 3.0 * y[0] + 4.0 * y[1] - y[2]) / (2.0 * h)
        ELSE
            IF i == n - 1
                d[i] = (3.0 * y[n - 1] - 4.0 * y[n - 2] + y[n - 3]) / (2.0 * h)
            ELSE
                d[i] = (y[i + 1] - y[i - 1]) / (2.0 * h)
            END
        END
    END
END

# derivee seconde : (y[i-1] - 2 y[i] + y[i+1]) / h^2 a l'interieur ; les deux bouts recopient leur voisin
KERNEL derivee_seconde_f(FLOAT[] y, FLOAT[] d, INT n, FLOAT h)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        IF i == 0
            d[i] = (y[0] - 2.0 * y[1] + y[2]) / (h * h)
        ELSE
            IF i == n - 1
                d[i] = (y[n - 1] - 2.0 * y[n - 2] + y[n - 3]) / (h * h)
            ELSE
                d[i] = (y[i - 1] - 2.0 * y[i] + y[i + 1]) / (h * h)
            END
        END
    END
END

# interpolation lineaire : points (xs[k], ys[k]) avec xs CROISSANT (n >= 2) ; q[i] = abscisses demandees (m).
# Hors de [xs[0], xs[n-1]] : on prolonge le premier / dernier segment.
KERNEL interpole_lineaire_f(FLOAT[] xs, FLOAT[] ys, INT n, FLOAT[] q, FLOAT[] out, INT m)
    i = blockIdx * blockDim + threadIdx
    IF i < m
        lo = 0
        hi = n - 1
        WHILE hi - lo > 1
            mid = (lo + hi) / 2
            IF xs[mid] <= q[i]
                lo = mid
            ELSE
                hi = mid
            END
        END
        t = (q[i] - xs[lo]) / (xs[hi] - xs[lo])
        out[i] = ys[lo] + t * (ys[hi] - ys[lo])
    END
END

# polynome de Lagrange passant par TOUS les points (xs distincts). Prudent au-dela de ~15 points (oscillations).
KERNEL lagrange_f(FLOAT[] xs, FLOAT[] ys, INT n, FLOAT[] q, FLOAT[] out, INT m)
    i = blockIdx * blockDim + threadIdx
    IF i < m
        total = 0.0
        k = 0
        WHILE k < n
            t = ys[k]
            j = 0
            WHILE j < n
                IF j != k
                    t = t * (q[i] - xs[j]) / (xs[k] - xs[j])
                END
                j = j + 1
            END
            total = total + t
            k = k + 1
        END
        out[i] = total
    END
END
""",

    'polynomes': """
IMPORT maths
IMPORT complexes

# Un polynome c[0] + c[1] x + c[2] x^2 + ... + c[deg] x^deg : tableau de deg + 1 coefficients, du plus petit au plus grand degre.

# valeur en x (methode de Horner)
FUNC FLOAT horner_f(FLOAT[] c, INT deg, FLOAT x)
    r = c[deg]
    k = deg - 1
    WHILE k >= 0
        r = r * x + c[k]
        k = k - 1
    END
    RETURN r
END

# derivee en x
FUNC FLOAT horner_derivee_f(FLOAT[] c, INT deg, FLOAT x)
    r = 0.0
    k = deg
    WHILE k >= 1
        r = r * x + k * c[k]
        k = k - 1
    END
    RETURN r
END

# valeurs du polynome en m points
KERNEL poly_evalue_f(FLOAT[] c, INT deg, FLOAT[] x, FLOAT[] out, INT m)
    i = blockIdx * blockDim + threadIdx
    IF i < m
        out[i] = horner_f(c, deg, x[i])
    END
END

# derivee du polynome : d a deg cases (d[k] = (k+1) c[k+1])
KERNEL poly_derive_f(FLOAT[] c, INT deg, FLOAT[] d)
    k = blockIdx * blockDim + threadIdx
    IF k < deg
        d[k] = (k + 1) * c[k + 1]
    END
END

# produit : a (na coefficients) fois b (nb coefficients) -> p (na + nb - 1 coefficients)
KERNEL poly_produit_f(FLOAT[] a, INT na, FLOAT[] b, INT nb, FLOAT[] p)
    k = blockIdx * blockDim + threadIdx
    IF k < na + nb - 1
        t = 0.0
        i = MAX(0, k - nb + 1)
        WHILE i <= MIN(k, na - 1)
            t = t + a[i] * b[k - i]
            i = i + 1
        END
        p[k] = t
    END
END

# Newton : une racine REELLE cherchee depuis chaque depart x0[i] ; r[i] = resultat, ok[i] = 1 si |p(r)| est petit
# (la methode peut diverger ou tomber sur une derivee nulle : ok vaut alors 0)
KERNEL newton_poly_f(FLOAT[] c, INT deg, FLOAT[] x0, FLOAT[] r, INT[] ok, INT m, INT iterations)
    i = blockIdx * blockDim + threadIdx
    IF i < m
        x = x0[i]
        k = 0
        WHILE k < iterations
            d = horner_derivee_f(c, deg, x)
            IF ABS(d) > 1e-300
                x = x - horner_f(c, deg, x) / d
            END
            k = k + 1
        END
        r[i] = x
        ok[i] = 0
        IF ABS(horner_f(c, deg, x)) < 1e-9
            ok[i] = 1
        END
    END
END

# bissection : une racine dans chaque intervalle [lo[i], hi[i]] ou le polynome change de signe ; ok[i] = 0 sinon
KERNEL bissection_poly_f(FLOAT[] c, INT deg, FLOAT[] lo, FLOAT[] hi, FLOAT[] r, INT[] ok, INT m, INT iterations)
    i = blockIdx * blockDim + threadIdx
    IF i < m
        a = lo[i]
        b = hi[i]
        fa = horner_f(c, deg, a)
        fb = horner_f(c, deg, b)
        ok[i] = 0
        r[i] = a
        IF fa * fb <= 0.0
            ok[i] = 1
            k = 0
            WHILE k < iterations
                mid = (a + b) / 2.0
                fm = horner_f(c, deg, mid)
                IF fa * fm <= 0.0
                    b = mid
                    fb = fm
                ELSE
                    a = mid
                    fa = fm
                END
                k = k + 1
            END
            r[i] = (a + b) / 2.0
        END
    END
END

# TOUTES les racines (reelles ET complexes) par la methode de Durand-Kerner. UN SEUL BLOC d'au moins deg threads.
# c[deg] doit etre different de 0. Sortie : racine k = re[k] + i im[k] pour k de 0 a deg-1 (tableaux de deg cases).
# LAUNCH racines_poly_f <<<1, 32>>> (c, deg, re, im, 200)
KERNEL racines_poly_f(FLOAT[] c, INT deg, FLOAT[] re, FLOAT[] im, INT iterations)
    k = threadIdx
    IF k < deg
        borne = 0.0
        j = 0
        WHILE j < deg
            borne = MAX(borne, ABS(c[j] / c[deg]))
            j = j + 1
        END
        rayon = 1.0 + borne
        ang = 6.283185307179586 * k / deg + 0.4
        re[k] = rayon * cos_f(ang) / 2.0
        im[k] = rayon * sin_f(ang) / 2.0
    END
    SYNC
    it = 0
    WHILE it < iterations
        nr = 0.0
        ni = 0.0
        IF k < deg
            zr = re[k]
            zi = im[k]
            pr = c[deg]
            pi = 0.0
            j = deg - 1
            WHILE j >= 0
                t = pr * zr - pi * zi + c[j]
                pi = pr * zi + pi * zr
                pr = t
                j = j - 1
            END
            qr = c[deg]
            qi = 0.0
            j = 0
            WHILE j < deg
                IF j != k
                    dr = zr - re[j]
                    di = zi - im[j]
                    t = qr * dr - qi * di
                    qi = qr * di + qi * dr
                    qr = t
                END
                j = j + 1
            END
            den = qr * qr + qi * qi
            IF den > 1e-300
                nr = zr - (pr * qr + pi * qi) / den
                ni = zi - (pi * qr - pr * qi) / den
            ELSE
                nr = zr
                ni = zi
            END
        END
        SYNC
        IF k < deg
            re[k] = nr
            im[k] = ni
        END
        SYNC
        it = it + 1
    END
END
""",

    'algebre': """
IMPORT maths

# Algebre lineaire dense. Une matrice n x n s'ecrit ligne par ligne dans un tableau de n * n cases.

# y = A x  (A : n lignes, m colonnes)
KERNEL matvec_f(FLOAT[] a, FLOAT[] x, FLOAT[] y, INT n, INT m)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = 0.0
        j = 0
        WHILE j < m
            t = t + a[i * m + j] * x[j]
            j = j + 1
        END
        y[i] = t
    END
END

# Resout A x = b par elimination de Gauss avec choix du meilleur pivot. UN SEUL BLOC (n'importe quel nombre de threads).
# a (n*n) et b (n) sont MODIFIES (copies si tu veux les garder). det[0] = determinant de A ;
# si A est singuliere (pivot < 1e-12 en valeur absolue), det[0] = 0.0 et x n'est pas calcule (reste a 0).
# LAUNCH resoudre_f <<<1, 32>>> (a, b, x, det, n)
KERNEL resoudre_f(FLOAT[] a, FLOAT[] b, FLOAT[] x, FLOAT[] det, INT n)
    IF threadIdx == 0
        det[0] = 1.0
    END
    SYNC
    k = 0
    WHILE k < n
        IF threadIdx == 0
            p = k
            meilleur = ABS(a[k * n + k])
            i = k + 1
            WHILE i < n
                v = ABS(a[i * n + k])
                IF v > meilleur
                    meilleur = v
                    p = i
                END
                i = i + 1
            END
            IF meilleur < 1e-12
                det[0] = 0.0
            ELSE
                IF p != k
                    j = 0
                    WHILE j < n
                        t = a[k * n + j]
                        a[k * n + j] = a[p * n + j]
                        a[p * n + j] = t
                        j = j + 1
                    END
                    t = b[k]
                    b[k] = b[p]
                    b[p] = t
                    det[0] = 0.0 - det[0]
                END
                det[0] = det[0] * a[k * n + k]
            END
        END
        SYNC
        IF det[0] != 0.0
            i = k + 1 + threadIdx
            WHILE i < n
                f = a[i * n + k] / a[k * n + k]
                j = k
                WHILE j < n
                    a[i * n + j] = a[i * n + j] - f * a[k * n + j]
                    j = j + 1
                END
                b[i] = b[i] - f * b[k]
                i = i + blockDim
            END
        END
        SYNC
        k = k + 1
    END
    IF threadIdx == 0
        IF det[0] != 0.0
            i = n - 1
            WHILE i >= 0
                t = b[i]
                j = i + 1
                WHILE j < n
                    t = t - a[i * n + j] * x[j]
                    j = j + 1
                END
                x[i] = t / a[i * n + i]
                i = i - 1
            END
        END
    END
END

# Inverse par Gauss-Jordan. UN SEUL BLOC. a (n*n) est DETRUITE ; inv (n*n) recoit l'inverse ;
# ok[0] = 1 si A est inversible, 0 sinon (pivot < 1e-12) et alors inv n'a pas de sens.
KERNEL inverse_f(FLOAT[] a, FLOAT[] inv, INT[] ok, INT n)
    i = threadIdx
    WHILE i < n * n
        inv[i] = 0.0
        IF i / n == i % n
            inv[i] = 1.0
        END
        i = i + blockDim
    END
    IF threadIdx == 0
        ok[0] = 1
    END
    SYNC
    k = 0
    WHILE k < n
        IF threadIdx == 0
            p = k
            meilleur = ABS(a[k * n + k])
            i = k + 1
            WHILE i < n
                v = ABS(a[i * n + k])
                IF v > meilleur
                    meilleur = v
                    p = i
                END
                i = i + 1
            END
            IF meilleur < 1e-12
                ok[0] = 0
            ELSE
                IF p != k
                    j = 0
                    WHILE j < n
                        t = a[k * n + j]
                        a[k * n + j] = a[p * n + j]
                        a[p * n + j] = t
                        t = inv[k * n + j]
                        inv[k * n + j] = inv[p * n + j]
                        inv[p * n + j] = t
                        j = j + 1
                    END
                END
            END
        END
        SYNC
        piv = 1.0
        IF ok[0] == 1
            piv = a[k * n + k]
        END
        SYNC
        IF ok[0] == 1
            j = threadIdx
            WHILE j < n
                a[k * n + j] = a[k * n + j] / piv
                inv[k * n + j] = inv[k * n + j] / piv
                j = j + blockDim
            END
        END
        SYNC
        IF ok[0] == 1
            i = threadIdx
            WHILE i < n
                IF i != k
                    f = a[i * n + k]
                    j = 0
                    WHILE j < n
                        a[i * n + j] = a[i * n + j] - f * a[k * n + j]
                        inv[i * n + j] = inv[i * n + j] - f * inv[k * n + j]
                        j = j + 1
                    END
                END
                i = i + blockDim
            END
        END
        SYNC
        k = k + 1
    END
END

# Plus grande valeur propre (en valeur absolue) par la methode des puissances. UN SEUL BLOC.
# v : vecteur de depart (n cases, non nul, modifie : il devient le vecteur propre normalise) ; w : tableau de travail (n cases) ;
# lam[0] = valeur propre trouvee (quotient de Rayleigh). Converge si la plus grande valeur propre est seule de son module.
KERNEL puissances_f(FLOAT[] a, FLOAT[] v, FLOAT[] w, FLOAT[] lam, INT n, INT iterations)
    it = 0
    WHILE it < iterations
        i = threadIdx
        WHILE i < n
            t = 0.0
            j = 0
            WHILE j < n
                t = t + a[i * n + j] * v[j]
                j = j + 1
            END
            w[i] = t
            i = i + blockDim
        END
        SYNC
        norme = 0.0
        j = 0
        WHILE j < n
            norme = norme + w[j] * w[j]
            j = j + 1
        END
        norme = SQRT(norme)
        SYNC
        i = threadIdx
        WHILE i < n
            IF norme > 1e-300
                v[i] = w[i] / norme
            END
            i = i + blockDim
        END
        SYNC
        it = it + 1
    END
    i = threadIdx
    WHILE i < n
        t = 0.0
        j = 0
        WHILE j < n
            t = t + a[i * n + j] * v[j]
            j = j + 1
        END
        w[i] = t
        i = i + blockDim
    END
    SYNC
    IF threadIdx == 0
        num = 0.0
        den = 0.0
        j = 0
        WHILE j < n
            num = num + v[j] * w[j]
            den = den + v[j] * v[j]
            j = j + 1
        END
        lam[0] = 0.0
        IF den > 1e-300
            lam[0] = num / den
        END
    END
END
""",
}


def _fabriquer_bibliotheque():
    biblio = {}
    for nom, modele in {**_MODELES, **_MODELES_FUNC, **_MODELES_MIXTES}.items():
        morceaux = []
        for suffixe, typ, zero, un in (('i', 'INT', '0', '1'), ('f', 'FLOAT', '0.0', '1.0')):
            morceaux.append(modele.replace('@s', suffixe).replace('@T', typ)
                            .replace('@Z', zero).replace('@U', un))
        biblio[nom] = "\n".join(morceaux)
    for extra in (_SEULEMENT_ENTIERS, _FUNC_ENTIERES, _FUNC_FLOTTANTES, _MODULES_UINT8,
                  {'aleatoire': _FUNC_ALEATOIRE_I}, _MODULE_FOURIER, _MODULE_SONS, _MODULE_VIDEO, _MODULES_MATHS):
        for nom, src in extra.items():
            biblio[nom] = biblio.get(nom, '') + "\n" + src
    return biblio


BIBLIOTHEQUE = _fabriquer_bibliotheque()


# ---------------------------------------------------------------------------------------------------------
# v2.38.3 : l'aide de chaque outil de la bibliotheque (python kuc.py --bibliotheque tri_i).
# Format : "@@ module nom1 nom2" ; la description ; "--" ; un programme d'exemple. Dans l'exemple, @s devient i ou f
# (selon le nom), et ~3 devient 3 pour les INT et 3.0 pour les FLOAT. Les tests lancent chaque exemple.
_AIDE_OUTILS_TEXTE = r"""
@@ vecteurs add_i add_f
Additionne deux tableaux case par case : c[i] = a[i] + b[i]. Un thread par case ; c doit déjà exister (ZEROS(n)).
--
IMPORT vecteurs
a = [~1, ~2, ~3]
b = [~10, ~20, ~30]
c = ZEROS(3)
LAUNCH add_@s <<<1, 3>>> (a, b, c, 3)
PRINT c
@@ vecteurs sub_i sub_f
Soustrait deux tableaux case par case : c[i] = a[i] - b[i].
--
IMPORT vecteurs
a = [~10, ~20, ~30]
b = [~1, ~2, ~3]
c = ZEROS(3)
LAUNCH sub_@s <<<1, 3>>> (a, b, c, 3)
PRINT c
@@ vecteurs mul_i mul_f
Multiplie deux tableaux case par case : c[i] = a[i] * b[i].
--
IMPORT vecteurs
a = [~1, ~2, ~3]
b = [~4, ~5, ~6]
c = ZEROS(3)
LAUNCH mul_@s <<<1, 3>>> (a, b, c, 3)
PRINT c
@@ vecteurs scale_i scale_f
Multiplie chaque case de a par un même nombre s : c[i] = a[i] * s.
--
IMPORT vecteurs
a = [~1, ~2, ~3]
c = ZEROS(3)
LAUNCH scale_@s <<<1, 3>>> (a, c, ~10, 3)
PRINT c
@@ vecteurs saxpy_i saxpy_f
Fait y = alpha * x + y SUR PLACE (c'est y qui change).
--
IMPORT vecteurs
x = [~1, ~2, ~3]
y = [~100, ~100, ~100]
LAUNCH saxpy_@s <<<1, 3>>> (~2, x, y, 3)
PRINT y
@@ tableaux somme_i somme_f
Additionne les cases de debut à fin - 1 (un seul thread : pour un petit tableau, ou à l'intérieur d'un kernel).
--
IMPORT tableaux
v = [~4, ~8, ~15, ~16]
PRINT somme_@s(v, 0, 4)
PRINT somme_@s(v, 1, 3)
@@ tableaux produit_scalaire_i produit_scalaire_f
Produit scalaire de a et b sur n cases : a[0]*b[0] + a[1]*b[1] + ...
--
IMPORT tableaux
a = [~1, ~2, ~3]
b = [~4, ~5, ~6]
PRINT produit_scalaire_@s(a, b, 3)
@@ tableaux minimum_i minimum_f
La plus petite valeur parmi les n premières cases.
--
IMPORT tableaux
v = [~7, ~3, ~9, ~5]
PRINT minimum_@s(v, 4)
@@ tableaux maximum_i maximum_f
La plus grande valeur parmi les n premières cases.
--
IMPORT tableaux
v = [~7, ~3, ~9, ~5]
PRINT maximum_@s(v, 4)
@@ tableaux compter_i compter_f
Combien de cases valent x parmi les n premières.
--
IMPORT tableaux
v = [~1, ~2, ~2, ~3, ~2]
PRINT compter_@s(v, ~2, 5)
@@ statistiques moyenne_i moyenne_f
Moyenne des n premières cases (moyenne_i : division entière).
--
IMPORT statistiques
v = [~2, ~4, ~9]
PRINT moyenne_@s(v, 3)
@@ statistiques etendue_i etendue_f
Étendue : la plus grande valeur moins la plus petite.
--
IMPORT statistiques
v = [~2, ~4, ~9]
PRINT etendue_@s(v, 3)
@@ statistiques variance_f
Variance : la moyenne des carrés des écarts à la moyenne (mesure la dispersion).
--
IMPORT statistiques
v = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
PRINT variance_f(v, 8)
@@ statistiques ecart_type_f
Écart-type : la racine carrée de la variance, dans la même unité que les valeurs.
--
IMPORT statistiques
v = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
PRINT ecart_type_f(v, 8)
@@ statistiques covariance_f
Covariance de deux séries : positive si elles montent ensemble, négative si l'une monte quand l'autre descend.
--
IMPORT statistiques
a = [1.0, 2.0, 3.0, 4.0]
b = [2.0, 4.0, 6.0, 8.0]
PRINT covariance_f(a, b, 4)
@@ reductions somme_blocs_i somme_blocs_f
Somme d'un gros tableau : chaque équipe de 256 threads additionne sa tranche et écrit un résultat partiel. Lance (n + 255) / 256 équipes de 256 ; partiel a autant de cases que d'équipes ; additionne ensuite les partiels.
--
IMPORT reductions
IMPORT tableaux
v = RANGE(1, 601)
partiel = ZEROS(3)
LAUNCH somme_blocs_@s <<<3, 256>>> (v, partiel, 600)
PRINT partiel
PRINT somme_@s(partiel, 0, 3)
@@ reductions min_blocs_i min_blocs_f
Le minimum d'un gros tableau, par tranches de 256 (une case de partiel par équipe).
--
IMPORT reductions
IMPORT tableaux
v = RANGE(5, 605)
partiel = ZEROS(3)
LAUNCH min_blocs_@s <<<3, 256>>> (v, partiel, 600)
PRINT partiel
PRINT minimum_@s(partiel, 3)
@@ reductions max_blocs_i max_blocs_f
Le maximum d'un gros tableau, par tranches de 256 (une case de partiel par équipe).
--
IMPORT reductions
IMPORT tableaux
v = RANGE(5, 605)
partiel = ZEROS(3)
LAUNCH max_blocs_@s <<<3, 256>>> (v, partiel, 600)
PRINT partiel
PRINT maximum_@s(partiel, 3)
@@ histogrammes histogramme_i
Compte combien de fois chaque valeur apparaît : ajoute 1 dans cases[v] pour chaque valeur v entre 0 et nb - 1 (les autres sont ignorées). Utilise ATOMIC_ADD.
--
IMPORT histogrammes
notes = [3, 1, 4, 1, 5, 2, 3, 3]
cases = ZEROS(6)
LAUNCH histogramme_i <<<1, 8>>> (notes, cases, 8, 6)
PRINT cases
@@ tri tri_i tri_f
Trie les n premières cases SUR PLACE, de la plus petite à la plus grande. Un seul bloc d'au moins n / 2 threads.
--
IMPORT tri
v = [~42, ~7, ~19, ~3, ~88, ~1]
LAUNCH tri_@s <<<1, 8>>> (v, 6)
PRINT v
@@ tri est_trie_i est_trie_f
Répond 1 si les n premières cases sont déjà en ordre croissant, 0 sinon.
--
IMPORT tri
a = [~1, ~2, ~3]
b = [~3, ~1, ~2]
PRINT est_trie_@s(a, 3)
PRINT est_trie_@s(b, 3)
@@ cumuls cumul_i cumul_f
Somme cumulée SUR PLACE : chaque case devient la somme de toutes les cases jusqu'à elle. Un seul bloc d'au moins n threads (n <= 1024).
--
IMPORT cumuls
a = [~3, ~1, ~4, ~1, ~5]
LAUNCH cumul_@s <<<1, 8>>> (a, 5)
PRINT a
@@ matrices matmul_i matmul_f
Produit de matrices c = a x b, rangées ligne par ligne : a a n lignes et m colonnes, b a m lignes et p colonnes, c a n lignes et p colonnes. Grille 2D : un thread par case de c.
--
IMPORT matrices
a = [~1, ~2, ~3, ~4, ~5, ~6]
b = [~7, ~8, ~9, ~10, ~11, ~12]
c = ZEROS(4)
LAUNCH matmul_@s <<<(1, 1), (2, 2)>>> (a, b, c, 2, 3, 2)
PRINT c
@@ matrices matmul_tuiles_i matmul_tuiles_f
Même résultat que matmul, mais avec des tuiles en mémoire partagée (plus rapide sur grosses matrices). À lancer avec des équipes de 16 x 16.
--
IMPORT matrices
a = [~1, ~2, ~3, ~4, ~5, ~6]
b = [~7, ~8, ~9, ~10, ~11, ~12]
c = ZEROS(4)
LAUNCH matmul_tuiles_@s <<<(1, 1), (16, 16)>>> (a, b, c, 2, 3, 2)
PRINT c
@@ matrices transpose_i transpose_f
Transposée : échange lignes et colonnes (a a lignes x colonnes, b aura colonnes x lignes).
--
IMPORT matrices
a = [~1, ~2, ~3, ~4, ~5, ~6]
b = ZEROS(6)
LAUNCH transpose_@s <<<(1, 1), (3, 2)>>> (a, b, 2, 3)
PRINT b
@@ aleatoire rand_graine
L'état de départ d'un thread pour le hasard : donne le numéro du thread (id) et une graine commune (un nombre quelconque que tu choisis : 42, 7 ou 2026, c'est pareil ; une autre graine donne une autre suite) ; deux threads voisins ont des suites sans rapport. Même graine, mêmes nombres : c'est rejouable.
--
IMPORT aleatoire
PRINT rand_graine(0, 42)
PRINT rand_graine(1, 42)
@@ aleatoire rand_suivant
L'état suivant : à appeler avant chaque tirage.
--
IMPORT aleatoire
s = rand_graine(0, 42)
s = rand_suivant(s)
PRINT s
@@ aleatoire rand_entier
Un entier au hasard de 0 à n - 1, tiré de l'état s (+ 1 pour un dé de 1 à 6). ATTENTION : le premier argument est un ÉTAT, pas une borne. Avec le même état, la réponse est toujours la même (rand_entier(1, 6) donne toujours 1). Pour plusieurs lancers : on fait avancer l'état avec rand_suivant avant CHAQUE tirage.
--
IMPORT aleatoire
s = rand_graine(0, 42)
FOR lancer = 1 UNTIL 7
    s = rand_suivant(s)
    PRINT "lancer", lancer, ":", rand_entier(s, 6) + 1
END
@@ aleatoire rand_unite_f
Un nombre à virgule au hasard, strictement entre 0 et 1, tiré de l'état s. Comme rand_entier : même état, même nombre ; fais avancer l'état avec rand_suivant avant chaque tirage.
--
IMPORT aleatoire
s = rand_graine(0, 42)
FOR k = 0 UNTIL 3
    s = rand_suivant(s)
    PRINT rand_unite_f(s)
END
@@ maths carre_i carre_f
Le carré d'un nombre.
--
IMPORT maths
PRINT carre_@s(~7)
@@ maths borner_i borner_f
Ramène x dans l'intervalle [bas, haut].
--
IMPORT maths
PRINT borner_@s(~15, ~0, ~10)
PRINT borner_@s(~-5, ~0, ~10)
PRINT borner_@s(~4, ~0, ~10)
@@ maths signe_i signe_f
Le signe : -1 si négatif, 0 si nul, 1 si positif.
--
IMPORT maths
PRINT signe_@s(~-42)
PRINT signe_@s(~0)
PRINT signe_@s(~9)
@@ maths pgcd
Le plus grand commun diviseur de deux entiers.
--
IMPORT maths
PRINT pgcd(12, 18)
@@ maths ppcm
Le plus petit commun multiple de deux entiers : le plus petit nombre qui est à la fois dans la table de a et dans la table de b (il vaut 0 si l'un des deux vaut 0). Utile pour « quand les deux cycles retombent-ils ensemble ? » ou pour mettre des fractions au même dénominateur.
--
IMPORT maths
PRINT ppcm(4, 6)
PRINT ppcm(12, 18)
PRINT pgcd(12, 18) * ppcm(12, 18)
@@ maths puissance
x puissance n, pour des entiers (n >= 0).
--
IMPORT maths
PRINT puissance(2, 10)
@@ maths melange
Le point situé à la fraction t du chemin de a vers b : a + (b - a) * t.
--
IMPORT maths
PRINT melange(0.0, 10.0, 0.25)
@@ maths deux_puissance_f
2 puissance n (n entier), en nombre à virgule.
--
IMPORT maths
PRINT deux_puissance_f(10)
@@ maths exp_f
L'exponentielle e^x (écrite en KuC : même résultat dans l'émulateur et en C).
--
IMPORT maths
PRINT exp_f(1.0)
@@ maths log_f
Le logarithme népérien (log_f(0.0) vaut -1e+300).
--
IMPORT maths
PRINT log_f(100.0)
@@ maths puissance_f
x puissance y, pour x > 0, avec y à virgule.
--
IMPORT maths
PRINT puissance_f(2.0, 0.5)
@@ maths angle_f
Ramène un angle en radians dans l'intervalle [-pi, pi].
--
IMPORT maths
PRINT angle_f(7.0)
@@ maths sin_f
Le sinus (angle en radians).
--
IMPORT maths
PRINT sin_f(1.0)
@@ maths cos_f
Le cosinus (angle en radians).
--
IMPORT maths
PRINT cos_f(0.0)
@@ maths normale_f
Un nombre de loi normale (moyenne 0, écart-type 1) à partir de deux nombres au hasard entre 0 et 1.
--
IMPORT maths
IMPORT aleatoire
s1 = rand_suivant(rand_graine(0, 42))
s2 = rand_suivant(s1)
PRINT normale_f(rand_unite_f(s1), rand_unite_f(s2))
@@ maths tan_f
La tangente (angle en radians).
--
IMPORT maths
PRINT tan_f(0.5)
@@ maths atan2_f
L'angle (en radians) du point (x, y) vu depuis l'origine. Attention à l'ordre : y d'abord, x ensuite.
--
IMPORT maths
PRINT atan2_f(1.0, 1.0)
@@ maths atan_f
L'arc tangente : l'angle dont la tangente vaut x.
--
IMPORT maths
PRINT atan_f(1.0)
@@ images luminosite
Ajoute un gain à chaque pixel UINT8, sans jamais dépasser 0 ou 255.
--
IMPORT images
pixels = [10, 100, 200, 250]
LAUNCH luminosite <<<1, 256>>> (pixels, 40, 4)
PRINT pixels
@@ images inverser
Le négatif de l'image : chaque pixel p devient 255 - p.
--
IMPORT images
pixels = [10, 100, 200, 250]
LAUNCH inverser <<<1, 256>>> (pixels, 4)
PRINT pixels
@@ images seuil
Met chaque pixel en blanc (255) ou en noir (0) selon une limite : blanc si le pixel est supérieur ou égal à la limite, noir sinon.
--
IMPORT images
pixels = [10, 100, 200, 250]
LAUNCH seuil <<<1, 256>>> (pixels, 128, 4)
PRINT pixels
@@ images gris
Mélange trois canaux (rouge, vert, bleu) en un niveau de gris.
--
IMPORT images
rouge = [255, 0, 0, 255]
vert = [0, 255, 0, 255]
bleu = [0, 0, 255, 255]
sortie = ZEROS(4)
LAUNCH gris <<<1, 256>>> (rouge, vert, bleu, sortie, 4)
PRINT sortie
@@ images flou_h
Flou horizontal : chaque pixel devient la moyenne de lui-même et de ses deux voisins de la ligne. Grille 2D ; on donne la largeur puis la hauteur de l'image.
--
IMPORT images
image = [0, 0, 90, 0, 0, 0, 0, 90]
flou = ZEROS(8)
LAUNCH flou_h <<<(1, 1), (16, 16)>>> (image, flou, 4, 2)
PRINT flou
@@ video video_gris_vers_rgb_i
Transforme une image grise (1 nombre par pixel) en image couleur (3 nombres par pixel : rouge, vert, bleu égaux).
--
IMPORT video
gris = [0, 128, 255]
rgb = ZEROS(9)
LAUNCH video_gris_vers_rgb_i <<<1, 3>>> (gris, rgb, 3)
PRINT rgb
@@ video video_fondu_i
Fondu enchaîné : num va de 0 (image a) à den (image b). Les trois tableaux ont la même taille n.
--
IMPORT video
a = [0, 0, 0, 0]
b = [100, 200, 40, 255]
sortie = ZEROS(4)
LAUNCH video_fondu_i <<<1, 4>>> (a, b, sortie, 4, 1, 4)
PRINT sortie
@@ video video_luminosite_i
Plus clair (delta > 0) ou plus sombre (delta < 0), borné entre 0 et 255.
--
IMPORT video
a = [10, 100, 200, 250]
sortie = ZEROS(4)
LAUNCH video_luminosite_i <<<1, 4>>> (a, sortie, 4, 40)
PRINT sortie
@@ video video_defiler_i
Fait défiler l'image vers la droite de dx colonnes (ce qui sort d'un côté revient de l'autre). On donne la largeur et la hauteur.
--
IMPORT video
a = [1, 2, 3, 4, 5, 6, 7, 8]
sortie = ZEROS(8)
LAUNCH video_defiler_i <<<(1, 1), (4, 2)>>> (a, sortie, 4, 2, 1)
PRINT sortie
@@ sons son_phase_f
La partie après la virgule de t : « où on en est dans la période ». Elle fait tourner l'onde sans perdre de précision.
--
IMPORT sons
PRINT son_phase_f(3.25)
@@ sons son_note_f
La fréquence (en Hz) de la note située à demi_tons demi-tons du la central (440 Hz) : 0 = la, 3 = do, -9 = do grave, 12 = la aigu.
--
IMPORT sons
PRINT son_note_f(0)
PRINT son_note_f(12)
@@ sons son_sinus_f
Remplit out avec une onde sinusoïdale de fréquence freq (Hz). taux = échantillons par seconde, amp = hauteur de 0.0 à 1.0. Un thread par échantillon.
--
IMPORT sons
out = ZEROS(8)
LAUNCH son_sinus_f <<<1, 8>>> (out, 8, 1.0, 8.0, 1.0)
# 8 échantillons = 1 période : le sommet est à la case 2, le creux à la case 6
PRINT out[2], out[6]
@@ sons son_ajouter_sinus_f
Comme son_sinus_f, mais AJOUTE l'onde à ce qui est déjà dans out : pour faire un accord. Garde amp petit pour ne pas dépasser 1.0.
--
IMPORT sons
out = ZEROS(8)
LAUNCH son_ajouter_sinus_f <<<1, 8>>> (out, 8, 1.0, 8.0, 0.5)
LAUNCH son_ajouter_sinus_f <<<1, 8>>> (out, 8, 2.0, 8.0, 0.25)
# case 2 : 0.5 (première onde, au sommet) + 0 (seconde onde, qui repasse par zéro)
PRINT out[2]
@@ sons son_carre_f
Onde carrée : amp pendant la première moitié de la période, -amp pendant la seconde.
--
IMPORT sons
out = ZEROS(8)
LAUNCH son_carre_f <<<1, 8>>> (out, 8, 2.0, 8.0, 1.0)
PRINT out
@@ sons son_scie_f
Onde en dents de scie : monte de -amp à amp, puis retombe d'un coup.
--
IMPORT sons
out = ZEROS(8)
LAUNCH son_scie_f <<<1, 8>>> (out, 8, 1.0, 8.0, 1.0)
PRINT out
@@ sons son_triangle_f
Onde triangulaire : monte et descend en ligne droite entre -amp et amp.
--
IMPORT sons
out = ZEROS(8)
LAUNCH son_triangle_f <<<1, 8>>> (out, 8, 1.0, 8.0, 1.0)
PRINT out
@@ sons son_bruit_f
Du bruit blanc : chaque échantillon est un nombre au hasard entre -amp et amp (rejouable : même graine, même bruit).
--
IMPORT sons
out = ZEROS(4)
LAUNCH son_bruit_f <<<1, 4>>> (out, 4, 2026, 0.5)
PRINT out
@@ sons son_gain_f
Multiplie chaque échantillon par g, sur place (g = 0.5 : moitié moins fort).
--
IMPORT sons
a = [0.2, -0.4, 0.8]
LAUNCH son_gain_f <<<1, 3>>> (a, 3, 0.5)
PRINT a
@@ sons son_melange_f
Mélange deux sons : out = ga * a + gb * b.
--
IMPORT sons
a = [1.0, 1.0, 1.0]
b = [0.0, 0.5, 1.0]
out = ZEROS(3)
LAUNCH son_melange_f <<<1, 3>>> (a, b, out, 3, 0.5, 0.5)
PRINT out
@@ sons son_echo_f
Ajoute un écho : sor = ent + gain * (ent décalé de retard échantillons). retard = taux * secondes.
--
IMPORT sons
ent = [1.0, 0.0, 0.0, 0.0, 0.0]
sor = ZEROS(5)
LAUNCH son_echo_f <<<1, 5>>> (ent, sor, 5, 2, 0.5)
PRINT sor
@@ sons son_enveloppe_f
Fait monter le son pendant attaque échantillons et redescendre pendant relache échantillons : évite les « clacs » au début et à la fin d'une note.
--
IMPORT sons
a = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
LAUNCH son_enveloppe_f <<<1, 6>>> (a, 6, 2, 2)
PRINT a
@@ sons son_limiter_f
Coupe tout échantillon qui dépasse m (en valeur absolue) : évite la saturation.
--
IMPORT sons
a = [0.2, 1.5, -2.0, 0.9]
LAUNCH son_limiter_f <<<1, 4>>> (a, 4, 1.0)
PRINT a
@@ sons son_moyenne_mobile_f
Adoucit le son : chaque échantillon devient la moyenne des largeur derniers échantillons.
--
IMPORT sons
ent = [0.0, 4.0, 0.0, 4.0, 0.0]
sor = ZEROS(5)
LAUNCH son_moyenne_mobile_f <<<1, 5>>> (ent, sor, 5, 2)
PRINT sor
@@ sons son_passe_bas_f
Filtre passe-bas : garde les sons graves, adoucit les aigus (alpha entre 0 et 1 : plus il est petit, plus on filtre). Chaque échantillon dépend du précédent : UN SEUL thread.
--
IMPORT sons
ent = [1.0, 1.0, 1.0, 1.0]
sor = ZEROS(4)
LAUNCH son_passe_bas_f <<<1, 1>>> (ent, sor, 4, 0.5)
PRINT sor
@@ sons son_passe_haut_f
Filtre passe-haut : garde les aigus, retire les sons graves et les valeurs qui ne bougent pas. UN SEUL thread.
--
IMPORT sons
ent = [1.0, 1.0, 1.0, 1.0]
sor = ZEROS(4)
LAUNCH son_passe_haut_f <<<1, 1>>> (ent, sor, 4, 0.5)
PRINT sor
@@ sons son_crete_f
La valeur la plus forte du son (en valeur absolue).
--
IMPORT sons
a = [0.1, -0.7, 0.4]
PRINT son_crete_f(a, 3)
@@ sons son_rms_f
Le niveau moyen du son (racine de la moyenne des carrés).
--
IMPORT sons
a = [1.0, -1.0, 1.0, -1.0]
PRINT son_rms_f(a, 4)
@@ sons son_pic_f
La fréquence (en Hz) du pic d'un spectre venu de fourier (spectre_f), sans compter la fréquence 0.
--
IMPORT sons
IMPORT fourier
re = ZEROS(8)
im = ZEROS(8)
mod = ZEROS(8)
LAUNCH son_sinus_f <<<1, 8>>> (re, 8, 2.0, 8.0, 1.0)
LAUNCH fft_f <<<1, 4>>> (re, im, 8, 1)
LAUNCH spectre_f <<<1, 8>>> (re, im, mod, 8)
PRINT son_pic_f(mod, 8, 8.0)
@@ sons son_vers_pcm_i
Convertit un son (de -1.0 à 1.0) en entiers 16 bits : ce que contient un fichier WAV.
--
IMPORT sons
a = [0.0, 0.5, -1.0]
pcm = ZEROS(3)
LAUNCH son_vers_pcm_i <<<1, 3>>> (a, pcm, 3)
PRINT pcm
@@ sons pcm_vers_son_f
Convertit des entiers 16 bits en son (de -1.0 à 1.0) : l'inverse de son_vers_pcm_i.
--
IMPORT sons
pcm = [0, 16384, -32768]
a = ZEROS(3)
LAUNCH pcm_vers_son_f <<<1, 3>>> (pcm, a, 3)
PRINT a
@@ fourier puissance_de_deux_i
Répond 1 si n est une puissance de 2 (1, 2, 4, 8...), 0 sinon : condition pour fft_f.
--
IMPORT fourier
PRINT puissance_de_deux_i(8)
PRINT puissance_de_deux_i(12)
@@ fourier puissance_de_deux_sup_i
La plus petite puissance de 2 supérieure ou égale à n.
--
IMPORT fourier
PRINT puissance_de_deux_sup_i(5)
PRINT puissance_de_deux_sup_i(8)
@@ fourier fft_f
Transformée de Fourier rapide SUR PLACE : quelles fréquences contient le signal (re = partie réelle, im = partie imaginaire, zéros pour un signal ordinaire). n = puissance de 2 ; sens = 1 directe, -1 inverse. Un seul bloc.
--
IMPORT fourier
re = [1.0, 0.0, -1.0, 0.0, 1.0, 0.0, -1.0, 0.0]
im = ZEROS(8)
mod = ZEROS(8)
LAUNCH fft_f <<<1, 4>>> (re, im, 8, 1)
LAUNCH spectre_f <<<1, 8>>> (re, im, mod, 8)
PRINT mod
@@ fourier spectre_f
L'amplitude de chaque fréquence après fft_f : mod[k] = la force de la fréquence k.
--
IMPORT fourier
re = [1.0, 0.0, -1.0, 0.0, 1.0, 0.0, -1.0, 0.0]
im = ZEROS(8)
mod = ZEROS(8)
LAUNCH fft_f <<<1, 4>>> (re, im, 8, 1)
LAUNCH spectre_f <<<1, 8>>> (re, im, mod, 8)
PRINT mod
@@ fourier dft_f
La même transformée que fft_f, mais LENTE (n x n opérations) et pour n'importe quel n ; la sortie est dans sre, sim.
--
IMPORT fourier
re = [1.0, 2.0, 3.0]
im = ZEROS(3)
sre = ZEROS(3)
sim = ZEROS(3)
LAUNCH dft_f <<<1, 3>>> (re, im, sre, sim, 3)
# la case 0 est la somme du signal : 1 + 2 + 3
PRINT sre[0]
@@ fourier produit_complexe_f
Multiplie deux signaux complexes case par case : a = a x b (sert aux convolutions).
--
IMPORT fourier
ar = [1.0, 2.0]
ai = [2.0, 0.0]
br = [3.0, 0.0]
bi = [4.0, 1.0]
LAUNCH produit_complexe_f <<<1, 2>>> (ar, ai, br, bi, 2)
PRINT ar
PRINT ai
@@ fourier fft_lignes_f
Une FFT par ligne d'une image : un bloc par ligne (n = largeur, puissance de 2). Étape de kuc.fft2.
--
IMPORT fourier
re = [1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0]
im = ZEROS(8)
LAUNCH fft_lignes_f <<<2, 4>>> (re, im, 4, 1)
PRINT re
@@ fourier transposer_complexe_f
Transpose une image complexe (lignes et colonnes échangées). Étape de kuc.fft2.
--
IMPORT fourier
re = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
im = ZEROS(6)
ore = ZEROS(6)
oim = ZEROS(6)
LAUNCH transposer_complexe_f <<<1, 8>>> (re, im, ore, oim, 3, 2)
PRINT ore
@@ fourier bluestein_avant_f
Première étape de la FFT de taille quelconque n (algorithme de Bluestein) : prépare les tableaux de taille m (puissance de 2 >= 2n - 1). Le plus simple est kuc.fft(re, im) depuis Python, qui fait tout ; voici les 4 étapes écrites à la main pour n = 3.
--
IMPORT fourier
re = [1.0, 2.0, 3.0]
im = ZEROS(3)
ar = ZEROS(8)
ai = ZEROS(8)
br = ZEROS(8)
bi = ZEROS(8)
LAUNCH bluestein_avant_f <<<1, 8>>> (re, im, ar, ai, br, bi, 3, 8, 1)
LAUNCH fft_f <<<1, 4>>> (ar, ai, 8, 1)
LAUNCH fft_f <<<1, 4>>> (br, bi, 8, 1)
LAUNCH produit_complexe_f <<<1, 8>>> (ar, ai, br, bi, 8)
LAUNCH fft_f <<<1, 4>>> (ar, ai, 8, -1)
LAUNCH bluestein_apres_f <<<1, 4>>> (ar, ai, re, im, 3, 1)
# re[0] = 1 + 2 + 3 ; im[1] vaut environ 0.866 : on le montre en centièmes
PRINT re[0]
PRINT INT(100.0 * im[1])
@@ fourier bluestein_apres_f
Dernière étape de la FFT de taille quelconque : remultiplie par l'onde et écrit le résultat dans re, im. Voir bluestein_avant_f pour l'exemple complet (n = 3).
--
IMPORT fourier
re = [1.0, 2.0, 3.0]
im = ZEROS(3)
ar = ZEROS(8)
ai = ZEROS(8)
br = ZEROS(8)
bi = ZEROS(8)
LAUNCH bluestein_avant_f <<<1, 8>>> (re, im, ar, ai, br, bi, 3, 8, 1)
LAUNCH fft_f <<<1, 4>>> (ar, ai, 8, 1)
LAUNCH fft_f <<<1, 4>>> (br, bi, 8, 1)
LAUNCH produit_complexe_f <<<1, 8>>> (ar, ai, br, bi, 8)
LAUNCH fft_f <<<1, 4>>> (ar, ai, 8, -1)
LAUNCH bluestein_apres_f <<<1, 4>>> (ar, ai, re, im, 3, 1)
# re[0] = 1 + 2 + 3 ; im[1] vaut environ 0.866 : on le montre en centièmes
PRINT re[0]
PRINT INT(100.0 * im[1])
@@ complexes c_module
La longueur du complexe a + b i.
--
IMPORT complexes
PRINT c_module(3.0, 4.0)
@@ complexes c_argument
L'angle (en radians) du complexe a + b i, dans ]-pi, pi] (0 pour le complexe 0).
--
IMPORT complexes
PRINT c_argument(0.0, 1.0)
@@ complexes c_mul_re c_mul_im
Produit de (a + b i) par (c + d i) : c_mul_re donne la partie réelle, c_mul_im la partie imaginaire.
--
IMPORT complexes
PRINT c_mul_re(1.0, 2.0, 3.0, 4.0), c_mul_im(1.0, 2.0, 3.0, 4.0)
@@ complexes c_div_re c_div_im
Quotient de (a + b i) par (c + d i) : partie réelle, partie imaginaire (erreur si on divise par 0).
--
IMPORT complexes
PRINT c_div_re(-5.0, 10.0, 3.0, 4.0), c_div_im(-5.0, 10.0, 3.0, 4.0)
@@ complexes c_exp_re c_exp_im
L'exponentielle du complexe a + b i : partie réelle, partie imaginaire.
--
IMPORT complexes
# e puissance (1 + 0 i) : e, sans partie imaginaire
PRINT c_exp_re(1.0, 0.0), c_exp_im(1.0, 0.0)
@@ complexes c_ln_re c_ln_im
Le logarithme principal du complexe a + b i : partie réelle, partie imaginaire.
--
IMPORT complexes
PRINT c_ln_re(1.0, 0.0), c_ln_im(0.0, 1.0)
@@ complexes c_sqrt_re c_sqrt_im
La racine carrée principale du complexe a + b i : partie réelle, partie imaginaire.
--
IMPORT complexes
PRINT c_sqrt_re(-4.0, 0.0), c_sqrt_im(-4.0, 0.0)
@@ complexes c_puissance_re c_puissance_im
Le complexe a + b i élevé à la puissance entière n : partie réelle, partie imaginaire.
--
IMPORT complexes
PRINT c_puissance_re(0.0, 1.0, 2), c_puissance_im(0.0, 1.0, 2)
@@ complexes c_add_f
Additionne deux vecteurs de complexes (ar, ai) + (br, bi) dans (cr, ci), un thread par élément.
--
IMPORT complexes
ar = [1.0, 2.0]
ai = [1.0, 0.0]
br = [10.0, 20.0]
bi = [1.0, 5.0]
cr = ZEROS(2)
ci = ZEROS(2)
LAUNCH c_add_f <<<1, 2>>> (ar, ai, br, bi, cr, ci, 2)
PRINT cr
PRINT ci
@@ complexes c_sub_f
Soustrait deux vecteurs de complexes : (ar, ai) - (br, bi) dans (cr, ci).
--
IMPORT complexes
ar = [10.0, 20.0]
ai = [5.0, 5.0]
br = [1.0, 2.0]
bi = [1.0, 0.0]
cr = ZEROS(2)
ci = ZEROS(2)
LAUNCH c_sub_f <<<1, 2>>> (ar, ai, br, bi, cr, ci, 2)
PRINT cr
PRINT ci
@@ complexes c_mul_f
Multiplie deux vecteurs de complexes case par case.
--
IMPORT complexes
ar = [1.0, 0.0]
ai = [2.0, 1.0]
br = [3.0, 0.0]
bi = [4.0, 1.0]
cr = ZEROS(2)
ci = ZEROS(2)
LAUNCH c_mul_f <<<1, 2>>> (ar, ai, br, bi, cr, ci, 2)
PRINT cr
PRINT ci
@@ complexes c_div_f
Divise deux vecteurs de complexes case par case.
--
IMPORT complexes
ar = [-5.0, 2.0]
ai = [10.0, 0.0]
br = [3.0, 1.0]
bi = [4.0, 0.0]
cr = ZEROS(2)
ci = ZEROS(2)
LAUNCH c_div_f <<<1, 2>>> (ar, ai, br, bi, cr, ci, 2)
PRINT cr
PRINT ci
@@ complexes c_conjugue_f
Le conjugué : on change le signe de la partie imaginaire.
--
IMPORT complexes
ar = [1.0, 3.0]
ai = [2.0, -4.0]
cr = ZEROS(2)
ci = ZEROS(2)
LAUNCH c_conjugue_f <<<1, 2>>> (ar, ai, cr, ci, 2)
PRINT cr
PRINT ci
@@ complexes c_echelle_f
Multiplie des complexes par un nombre réel k.
--
IMPORT complexes
ar = [1.0, 3.0]
ai = [2.0, -4.0]
cr = ZEROS(2)
ci = ZEROS(2)
LAUNCH c_echelle_f <<<1, 2>>> (ar, ai, cr, ci, 2, 0.5)
PRINT cr
PRINT ci
@@ complexes c_module_f
Le module (la longueur) de chaque complexe d'un vecteur.
--
IMPORT complexes
ar = [3.0, 0.0]
ai = [4.0, 2.0]
m = ZEROS(2)
LAUNCH c_module_f <<<1, 2>>> (ar, ai, m, 2)
PRINT m
@@ complexes c_argument_f
L'angle de chaque complexe d'un vecteur.
--
IMPORT complexes
ar = [1.0, 0.0]
ai = [1.0, 1.0]
ang = ZEROS(2)
LAUNCH c_argument_f <<<1, 2>>> (ar, ai, ang, 2)
PRINT ang
@@ complexes c_exp_f
L'exponentielle de chaque complexe d'un vecteur.
--
IMPORT complexes
ar = [0.0, 1.0]
ai = [0.0, 0.0]
cr = ZEROS(2)
ci = ZEROS(2)
LAUNCH c_exp_f <<<1, 2>>> (ar, ai, cr, ci, 2)
PRINT cr
PRINT ci
@@ complexes c_depuis_polaire_f
Fabrique des complexes à partir de leur module m et de leur angle ang : re = m cos(ang), im = m sin(ang).
--
IMPORT complexes
m = [2.0, 1.0]
ang = [0.0, 0.0]
cr = ZEROS(2)
ci = ZEROS(2)
LAUNCH c_depuis_polaire_f <<<1, 2>>> (m, ang, cr, ci, 2)
PRINT cr
PRINT ci
@@ equadiff euler_lineaire_f
Équation différentielle linéaire y' = A y par la méthode d'Euler (simple, peu précise). y : nsys vecteurs de dim cases (modifiés sur place) ; a : matrice dim x dim ; w : tableau de travail de nsys * dim cases ; h : pas de temps ; pas : nombre de pas.
--
IMPORT equadiff
# y' = y (A = [1]) : y(1) = e = 2.718...
y = [1.0]
a = [1.0]
w = ZEROS(1)
LAUNCH euler_lineaire_f <<<1, 1>>> (y, a, w, 1, 1, 0.1, 10)
PRINT y
@@ equadiff rk4_lineaire_f
Équation différentielle linéaire y' = A y par Runge-Kutta d'ordre 4 (bien plus précis qu'Euler). w : tableau de travail de nsys * 5 * dim cases.
--
IMPORT equadiff
# y' = y (A = [1]) : y(1) = e = 2.718...
y = [1.0]
a = [1.0]
w = ZEROS(5)
LAUNCH rk4_lineaire_f <<<1, 1>>> (y, a, w, 1, 1, 0.1, 10)
PRINT y
@@ equadiff logistique_rk4_f
Croissance logistique y' = r y (1 - y / k), pour n populations de départ y, avec taux r et capacité k.
--
IMPORT equadiff
y = [10.0, 50.0]
LAUNCH logistique_rk4_f <<<1, 2>>> (y, 2, 1.0, 100.0, 0.1, 100)
PRINT INT(y[0]), INT(y[1])
@@ equadiff pendule_rk4_f
Pendule θ'' = -(g/l) sin θ : th = angles de départ, om = vitesses de départ (modifiés sur place), g_sur_l = g / longueur.
--
IMPORT equadiff
th = [0.1]
om = [0.0]
LAUNCH pendule_rk4_f <<<1, 1>>> (th, om, 1, 9.81, 0.01, 100)
PRINT INT(1000.0 * th[0])
@@ equadiff lotka_volterra_rk4_f
Proies x et prédateurs y (modèle de Lotka-Volterra) : n couples de départ, paramètres alpha, beta, delta, gamma.
--
IMPORT equadiff
x = [10.0]
y = [5.0]
LAUNCH lotka_volterra_rk4_f <<<1, 1>>> (x, y, 1, 1.0, 0.1, 0.075, 1.5, 0.01, 100)
PRINT INT(10.0 * x[0]), INT(10.0 * y[0])
@@ equadiff lorenz_rk4_f
L'attracteur de Lorenz (cas classique : sigma = 10, rho = 28, beta = 8/3) pour n points de départ x, y, z.
--
IMPORT equadiff
x = [1.0]
y = [1.0]
z = [1.0]
LAUNCH lorenz_rk4_f <<<1, 1>>> (x, y, z, 1, 10.0, 28.0, 2.6666666666666665, 0.01, 100)
PRINT INT(100.0 * x[0]), INT(100.0 * y[0]), INT(100.0 * z[0])
@@ calcul aires_trapezes_f
L'aire de chaque trapèze entre le point i et i + 1 d'une mesure y échantillonnée au pas h (n - 1 aires).
--
IMPORT calcul
y = [0.0, 1.0, 4.0, 9.0, 16.0]
a = ZEROS(4)
LAUNCH aires_trapezes_f <<<1, 4>>> (y, a, 5, 1.0)
PRINT a
@@ calcul aires_simpson_f
Aires par la méthode de Simpson (plus précise) : n impair (2m + 1 points donnent m aires).
--
IMPORT calcul
y = [0.0, 1.0, 4.0, 9.0, 16.0]
a = ZEROS(2)
LAUNCH aires_simpson_f <<<1, 2>>> (y, a, 5, 1.0)
PRINT a
@@ calcul derivee_f
La dérivée d'une mesure y au pas h (centrée au milieu, d'ordre 2 aux deux bouts, n >= 3).
--
IMPORT calcul
y = [0.0, 1.0, 4.0, 9.0, 16.0]
d = ZEROS(5)
LAUNCH derivee_f <<<1, 5>>> (y, d, 5, 1.0)
PRINT d
@@ calcul derivee_seconde_f
La dérivée seconde d'une mesure y au pas h (celle de x au carré vaut 2 partout).
--
IMPORT calcul
y = [0.0, 1.0, 4.0, 9.0, 16.0]
d = ZEROS(5)
LAUNCH derivee_seconde_f <<<1, 5>>> (y, d, 5, 1.0)
PRINT d
@@ calcul interpole_lineaire_f
Valeurs aux abscisses q[i] sur la ligne brisée qui passe par les points (xs, ys) (xs croissant) ; hors des points, on prolonge le premier ou le dernier segment.
--
IMPORT calcul
xs = [0.0, 1.0, 2.0]
ys = [0.0, 10.0, 0.0]
q = [0.5, 1.5]
out = ZEROS(2)
LAUNCH interpole_lineaire_f <<<1, 2>>> (xs, ys, 3, q, out, 2)
PRINT out
@@ calcul lagrange_f
Valeurs du polynôme qui passe par TOUS les points (xs, ys) aux abscisses q (prudence au-delà de 15 points : il oscille).
--
IMPORT calcul
xs = [0.0, 1.0, 2.0]
ys = [0.0, 1.0, 4.0]
q = [3.0]
out = ZEROS(1)
LAUNCH lagrange_f <<<1, 1>>> (xs, ys, 3, q, out, 1)
PRINT out
@@ polynomes horner_f
La valeur d'un polynôme en x. Les coefficients vont du plus petit degré au plus grand : c[0] + c[1] x + c[2] x^2 + ...
--
IMPORT polynomes
c = [-6.0, 11.0, -6.0, 1.0]
PRINT horner_f(c, 3, 4.0)
@@ polynomes horner_derivee_f
La valeur de la dérivée du polynôme en x.
--
IMPORT polynomes
c = [-6.0, 11.0, -6.0, 1.0]
PRINT horner_derivee_f(c, 3, 4.0)
@@ polynomes poly_evalue_f
La valeur du polynôme en m points à la fois.
--
IMPORT polynomes
c = [-6.0, 11.0, -6.0, 1.0]
x = [1.0, 2.0, 4.0]
out = ZEROS(3)
LAUNCH poly_evalue_f <<<1, 3>>> (c, 3, x, out, 3)
PRINT out
@@ polynomes poly_derive_f
Les coefficients de la dérivée du polynôme (deg cases en sortie).
--
IMPORT polynomes
c = [-6.0, 11.0, -6.0, 1.0]
d = ZEROS(3)
LAUNCH poly_derive_f <<<1, 3>>> (c, 3, d)
PRINT d
@@ polynomes poly_produit_f
Le produit de deux polynômes (na et nb = leurs nombres de coefficients ; p a na + nb - 1 cases).
--
IMPORT polynomes
a = [1.0, 1.0]
b = [-1.0, 1.0]
p = ZEROS(3)
LAUNCH poly_produit_f <<<1, 3>>> (a, 2, b, 2, p)
PRINT p
@@ polynomes newton_poly_f
Une racine réelle par méthode de Newton depuis chaque départ x0[i] (ok[i] = 1 si la racine trouvée est bonne).
--
IMPORT polynomes
c = [-2.0, 0.0, 1.0]
x0 = [1.0, -1.0]
r = ZEROS(2)
ok = ZEROS(2)
LAUNCH newton_poly_f <<<1, 2>>> (c, 2, x0, r, ok, 2, 30)
PRINT r
PRINT ok
@@ polynomes bissection_poly_f
Une racine par intervalle [lo, hi] où le polynôme change de signe (méthode de la bissection, sûre mais plus lente).
--
IMPORT polynomes
c = [-2.0, 0.0, 1.0]
lo = [0.0, -2.0]
hi = [2.0, 0.0]
r = ZEROS(2)
ok = ZEROS(2)
LAUNCH bissection_poly_f <<<1, 2>>> (c, 2, lo, hi, r, ok, 2, 50)
PRINT r
PRINT ok
@@ polynomes racines_poly_f
TOUTES les racines du polynôme, réelles et complexes (Durand-Kerner). Un seul bloc d'au moins deg threads ; la racine k vaut re[k] + i im[k] ; c[deg] doit être non nul.
--
IMPORT polynomes
c = [-6.0, 11.0, -6.0, 1.0]
re = ZEROS(3)
im = ZEROS(3)
LAUNCH racines_poly_f <<<1, 8>>> (c, 3, re, im, 100)
PRINT re
PRINT im
@@ algebre matvec_f
Produit d'une matrice par un vecteur : y = A x (A a n lignes et m colonnes, rangée ligne par ligne).
--
IMPORT algebre
a = [1.0, 2.0, 3.0, 4.0]
x = [1.0, 1.0]
y = ZEROS(2)
LAUNCH matvec_f <<<1, 2>>> (a, x, y, 2, 2)
PRINT y
@@ algebre resoudre_f
Résout A x = b (élimination de Gauss). Un seul bloc ; a et b sont modifiés ; det[0] reçoit le déterminant (0.0 si la matrice est singulière : x n'est alors pas calculé).
--
IMPORT algebre
# 2 x + y = 5  et  x + 3 y = 10
a = [2.0, 1.0, 1.0, 3.0]
b = [5.0, 10.0]
x = ZEROS(2)
det = ZEROS(1)
LAUNCH resoudre_f <<<1, 4>>> (a, b, x, det, 2)
PRINT x
PRINT det
@@ algebre inverse_f
L'inverse d'une matrice (Gauss-Jordan). Un seul bloc ; a est détruite ; ok[0] = 1 si la matrice est inversible.
--
IMPORT algebre
a = [2.0, 0.0, 0.0, 4.0]
inv = ZEROS(4)
ok = ZEROS(1)
LAUNCH inverse_f <<<1, 4>>> (a, inv, ok, 2)
PRINT inv
PRINT ok
@@ algebre puissances_f
La plus grande valeur propre (en valeur absolue) par la méthode des puissances. v : vecteur de départ non nul (il devient le vecteur propre) ; w : tableau de travail ; lam[0] : le résultat.
--
IMPORT algebre
a = [2.0, 0.0, 0.0, 3.0]
v = [1.0, 1.0]
w = ZEROS(2)
lam = ZEROS(1)
LAUNCH puissances_f <<<1, 2>>> (a, v, w, lam, 2, 50)
PRINT INT(100.0 * lam[0])
"""


# v2.38.5 : l'aide des mots du langage (python kuc.py --aide ABS).
_AIDE_LANGAGE_TEXTE = r"""
@@ ABS
FORME ABS(x)
La valeur absolue : le nombre sans son signe (ABS(-5) donne 5). Pour un complexe dans un kernel, c'est sa longueur.
--
x = -7
PRINT ABS(x)
PRINT ABS(3.5 - 10.0)
@@ SQRT
FORME SQRT(x)
La racine carrée, en nombre à virgule (x doit être positif ou nul).
--
PRINT SQRT(16.0)
PRINT SQRT(2.0)
@@ MIN
FORME MIN(a, b)
Le plus petit de deux nombres. Pour le plus petit d'un tableau : IMPORT tableaux puis minimum_i.
--
PRINT MIN(4, 9)
PRINT MIN(2.5, -1.0)
@@ MAX
FORME MAX(a, b)
Le plus grand de deux nombres. Pour le plus grand d'un tableau : IMPORT tableaux puis maximum_i.
--
PRINT MAX(4, 9)
PRINT MAX(2.5, -1.0)
@@ LEN
FORME LEN(tableau)
Le nombre de cases d'un tableau (ne marche pas sur un texte).
--
notes = [12, 7, 10]
PRINT LEN(notes)
PRINT LEN(ZEROS(100))
@@ ZEROS
FORME ZEROS(n)
Un nouveau tableau de n cases, toutes à 0. C'est le tableau « vide » qu'un kernel remplira.
--
t = ZEROS(5)
PRINT t
@@ RANGE
FORME RANGE(fin)
FORME RANGE(debut, fin)
Un tableau d'entiers qui va de debut à fin - 1 (debut vaut 0 si on ne le donne pas).
--
PRINT RANGE(5)
PRINT RANGE(3, 8)
@@ CAR
FORME CAR(texte, i)
Le caractère numéro i d'un texte (le premier est le numéro 0), sous forme de texte d'une lettre.
--
mot = "KUC"
PRINT CAR(mot, 0)
PRINT CAR(mot, 2)
@@ COPIE
FORME COPIE(tableau)
Un vrai double d'un tableau. Sans COPIE, b = a ne copie rien : a et b sont le MÊME tableau.
--
a = [1, 2, 3]
b = COPIE(a)
b[0] = 99
PRINT a
PRINT b
@@ INT
FORME INT(x)
Convertit en nombre entier (on coupe la partie décimale : INT(3.9) donne 3).
--
PRINT INT(3.9)
PRINT INT(-3.9)
@@ FLOAT
FORME FLOAT(x)
Convertit en nombre à virgule. Utile pour diviser sans perdre les décimales.
--
PRINT 7 / 2
PRINT FLOAT(7) / 2
@@ FLOAT32
FORME FLOAT32(x)
Convertit en nombre à virgule de 32 bits (moins précis que FLOAT, mais plus léger : c'est le type natif des GPU).
--
PRINT FLOAT32(0.1)
PRINT FLOAT(0.1)
@@ FIXE
FORME FIXE(x, decimales)
Écrit un nombre avec un nombre fixe de décimales (de 0 à 15), arrondi. Le résultat est un texte.
--
pi = 3.14159265
PRINT "pi =", FIXE(pi, 2)
PRINT "total : " + FIXE(12.5, 1) + " kg"
@@ PRINT
FORME PRINT valeur1, valeur2, ...
Affiche des textes (entre guillemets), des nombres et des tableaux, séparés par des espaces. "=" * 5 répète un texte ; \n fait un retour à la ligne.
--
x = 6
PRINT "x =", x
PRINT "=" * 10
PRINT "double :", x * 2, "tableau :", [1, 2, 3]
@@ FOR
FORME FOR i = debut UNTIL fin ... END
Répète un bloc en comptant de debut à fin - 1.
--
FOR i = 0 UNTIL 4
    PRINT "tour numero", i
END
@@ UNTIL
FORME FOR i = debut UNTIL fin ... END
Le mot qui fixe où s'arrête un FOR : la boucle compte jusqu'à fin - 1 (la valeur fin elle-même n'est pas faite).
--
FOR i = 2 UNTIL 5
    PRINT i
END
@@ WHILE
FORME WHILE condition ... END
Répète un bloc tant que la condition est vraie (KuC coupe une boucle trop longue : 1 000 000 de tours par défaut).
--
n = 1
WHILE n < 100
    n = n * 3
END
PRINT n
@@ IF ELSE
FORME IF condition ... ELSE IF condition ... ELSE ... END
Choisit ce qu'on fait selon une condition. ELSE IF ajoute une autre condition ; ELSE prend tout le reste ; un seul END à la fin.
--
note = 12
IF note >= 16
    PRINT "tres bien"
ELSE IF note >= 10
    PRINT "passable"
ELSE
    PRINT "insuffisant"
END
@@ BREAK
FORME BREAK
Sort tout de suite de la boucle (FOR ou WHILE) en cours.
--
FOR i = 0 UNTIL 100
    IF i * i > 50
        BREAK
    END
END
PRINT "premier i dont le carre depasse 50 :", i
@@ CONTINUE
FORME CONTINUE
Passe tout de suite au tour suivant de la boucle, sans finir celui-ci.
--
FOR i = 0 UNTIL 8
    IF i % 2 == 1
        CONTINUE
    END
    PRINT i
END
@@ END
FORME END
Ferme un bloc : KERNEL, FUNC, FOR, WHILE ou IF. Chaque bloc qui s'ouvre se ferme par un END.
--
FOR i = 0 UNTIL 2
    IF i == 1
        PRINT "un"
    END
END
PRINT "fini"
@@ KERNEL
FORME KERNEL nom(parametres) ... END
Le programme que chaque thread exécute. Il tourne sur les données qu'on lui donne dans LAUNCH ; il ne voit pas les variables du programme principal.
--
KERNEL double(INT[] t, INT n)
    i = threadIdx
    IF i < n
        t[i] = t[i] * 2
    END
END

t = [1, 2, 3, 4]
LAUNCH double <<<1, 4>>> (t, 4)
PRINT t
@@ LAUNCH
FORME LAUNCH kernel <<<blocs, threads>>> (arguments)
Lance un kernel : blocs équipes de threads peintres, et on donne les arguments. blocs et threads peuvent être un nombre, ou deux (x, y) pour une grille 2D ; un nombre seul veut dire (nombre, 1).
--
KERNEL numero(INT[] t)
    t[blockIdx * blockDim + threadIdx] = blockIdx * 10 + threadIdx
END

t = ZEROS(6)
LAUNCH numero <<<2, 3>>> (t)
PRINT t
@@ FUNC RETURN
FORME FUNC TYPE nom(parametres) ... RETURN valeur ... END
Une recette réutilisable qui rend une valeur : le programme principal et les kernels peuvent l'appeler.
--
FUNC INT carre(INT x)
    RETURN x * x
END

PRINT carre(7)
@@ IMPORT
FORME IMPORT module
Ajoute une boîte à outils au programme (une fois, en haut). La liste : python kuc.py --bibliotheque
--
IMPORT maths
PRINT pgcd(12, 18)
@@ SHARED
FORME SHARED TYPE nom[taille]
Un tableau que tous les threads d'un même bloc voient et partagent (les autres blocs ne le voient pas). À protéger avec SYNC.
--
KERNEL somme(INT[] sortie)
    SHARED INT mur[4]
    mur[threadIdx] = threadIdx + 1
    SYNC
    IF threadIdx == 0
        sortie[0] = mur[0] + mur[1] + mur[2] + mur[3]
    END
END

sortie = ZEROS(1)
LAUNCH somme <<<1, 4>>> (sortie)
PRINT sortie
@@ LOCAL
FORME LOCAL TYPE nom[taille]
Un petit tableau privé : chaque thread a le sien (de 1 à 64 cases, rempli de zéros).
--
KERNEL k(INT[] sortie)
    LOCAL INT v[3]
    i = threadIdx
    v[0] = i
    v[1] = i * 10
    sortie[i] = v[0] + v[1] + v[2]
END

sortie = ZEROS(3)
LAUNCH k <<<1, 3>>> (sortie)
PRINT sortie
@@ SYNC
FORME SYNC
Le feu rouge : chaque thread du bloc attend que tous les autres soient arrivés ici avant de continuer. À mettre entre écrire dans un SHARED et le lire.
--
KERNEL inverse(INT[] t)
    SHARED INT mur[4]
    mur[threadIdx] = t[threadIdx]
    SYNC
    t[threadIdx] = mur[3 - threadIdx]
END

t = [1, 2, 3, 4]
LAUNCH inverse <<<1, 4>>> (t)
PRINT t
@@ ATOMIC_ADD ATOMIC_MIN ATOMIC_MAX
FORME ATOMIC_ADD tableau[i], valeur
FORME ATOMIC_MIN tableau[i], valeur
FORME ATOMIC_MAX tableau[i], valeur
Modifie une case que plusieurs threads visent en même temps, SANS qu'ils se marchent dessus : ajoute, garde le plus petit, garde le plus grand. Sans cela, c'est une course de données.
--
KERNEL compte(INT[] total)
    ATOMIC_ADD total[0], 1
END

total = ZEROS(1)
LAUNCH compte <<<4, 8>>> (total)
PRINT total
@@ threadIdx
FORME threadIdx  (ou threadIdx.x, threadIdx.y, threadIdx.z)
Le numéro du thread dans son bloc. threadIdx tout seul est le numéro à plat ; .x .y .z sont les numéros par direction (grille 2D ou 3D).
--
KERNEL k(INT[] t)
    t[threadIdx] = threadIdx * threadIdx
END

t = ZEROS(5)
LAUNCH k <<<1, 5>>> (t)
PRINT t
@@ blockIdx
FORME blockIdx  (ou blockIdx.x, blockIdx.y, blockIdx.z)
Le numéro du bloc (de l'équipe) dans la grille.
--
KERNEL k(INT[] t)
    t[blockIdx * blockDim + threadIdx] = blockIdx
END

t = ZEROS(6)
LAUNCH k <<<2, 3>>> (t)
PRINT t
@@ blockDim
FORME blockDim  (ou blockDim.x, blockDim.y, blockDim.z)
La taille d'un bloc : combien de threads dans une équipe.
--
KERNEL k(INT[] t)
    t[threadIdx] = blockDim
END

t = ZEROS(6)
LAUNCH k <<<1, 6>>> (t)
PRINT t
@@ gridDim
FORME gridDim  (ou gridDim.x, gridDim.y, gridDim.z)
La taille de la grille : combien de blocs au total.
--
KERNEL k(INT[] t)
    t[blockIdx * blockDim + threadIdx] = gridDim
END

t = ZEROS(6)
LAUNCH k <<<3, 2>>> (t)
PRINT t
@@ COMPLEX
FORME COMPLEX(a, b)   et   COMPLEX[]
Le nombre complexe a + b i, dans un kernel. Un COMPLEX[] range les paires l'une derrière l'autre : [réel0, imaginaire0, réel1, imaginaire1...]. On peut + - * / et utiliser ABS.
--
KERNEL module(COMPLEX[] z, FLOAT[] m)
    i = threadIdx
    m[i] = ABS(z[i] * z[i])
END

z = ZEROS(4)
z[0] = 3.0
z[1] = 4.0
z[2] = 1.0
z[3] = 1.0
m = ZEROS(2)
LAUNCH module <<<1, 2>>> (z, m)
PRINT m
@@ ECRIRE_IMAGE
FORME ECRIRE_IMAGE("nom.png", pixels, largeur, hauteur)
Écrit une image en niveaux de gris (0 = noir, 255 = blanc) dans un fichier PNG (ou PGM). pixels contient largeur x hauteur nombres, ligne après ligne. Programme principal seulement.
--
larg = 4
haut = 2
pixels = [0, 85, 170, 255, 255, 170, 85, 0]
ECRIRE_IMAGE("petite.png", pixels, larg, haut)
PRINT "petite.png ecrite"
@@ LIRE_IMAGE LARGEUR_IMAGE HAUTEUR_IMAGE
FORME LIRE_IMAGE("nom.png")
FORME LARGEUR_IMAGE("nom.png")
FORME HAUTEUR_IMAGE("nom.png")
Lit un PNG ou PGM (en gris) : les pixels ligne après ligne, puis sa largeur et sa hauteur.
--
ECRIRE_IMAGE("essai.png", [0, 100, 200, 255], 2, 2)
p = LIRE_IMAGE("essai.png")
PRINT p
PRINT LARGEUR_IMAGE("essai.png"), "x", HAUTEUR_IMAGE("essai.png")
@@ ECRIRE_CSV LIRE_CSV COLONNES_CSV
FORME ECRIRE_CSV("t.csv", tableau, colonnes)
FORME LIRE_CSV("t.csv")
FORME COLONNES_CSV("t.csv")
Écrit ou lit un fichier de chiffres séparés par des virgules ; colonnes dit combien de nombres par ligne.
--
ECRIRE_CSV("t.csv", [1, 2, 3, 4, 5, 6], 3)
t = LIRE_CSV("t.csv")
PRINT t
PRINT COLONNES_CSV("t.csv")
@@ ECRIRE_SON LIRE_SON TAUX_SON
FORME ECRIRE_SON("a.wav", son, taux)
FORME LIRE_SON("a.wav")
FORME TAUX_SON("a.wav")
Écrit ou lit un fichier de son WAV. Un son est une liste de nombres de -1.0 à 1.0 ; taux = nombre d'échantillons par seconde (de 1000 à 400000).
--
son = [0.0, 0.5, 1.0, 0.5, 0.0, -0.5, -1.0, -0.5]
ECRIRE_SON("a.wav", son, 8000)
PRINT LEN(LIRE_SON("a.wav")), "echantillons a", TAUX_SON("a.wav"), "par seconde"
@@ OUVRIR_VIDEO AJOUTER_IMAGE FERMER_VIDEO
FORME OUVRIR_VIDEO("film.avi", largeur, hauteur, images_par_seconde, canaux)
FORME AJOUTER_IMAGE(tableau)
FORME FERMER_VIDEO()  ou  FERMER_VIDEO(son, taux)
Écrit une vidéo image par image : on l'ouvre, on ajoute chaque image (largeur x hauteur x canaux nombres de 0 à 255 ; canaux = 1 en gris, 3 en couleur), puis on la ferme (en y mettant éventuellement un son).
--
img = ZEROS(8 * 8)
OUVRIR_VIDEO("petit.avi", 8, 8, 10, 1)
FOR k = 0 UNTIL 5
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images"
@@ SLEEP
FORME SLEEP(secondes)
Fait une pause (de 0 à 60 secondes, décimales permises). Avec EFFACER, sert à animer dans le terminal.
--
PRINT "un"
SLEEP(0.2)
PRINT "deux"
@@ EFFACER
FORME EFFACER()
Efface l'écran du terminal (pour animer : dessiner, SLEEP, EFFACER, dessiner...).
--
PRINT "avant"
EFFACER()
PRINT "apres"
@@ TOUCHE
FORME TOUCHE()
Le code de la touche appuyée au clavier, ou 0 s'il n'y en a pas (a = 97, Entrée = 10, Échap = 27, flèches = 1001 à 1004). Pour les programmes interactifs ; programme principal seulement.
--
t = TOUCHE()
PRINT "touche :", t
@@ DOIGT DOIGT_X DOIGT_Y
FORME DOIGT()
FORME DOIGT_X()
FORME DOIGT_Y()
Dit si un doigt touche l'écran (1 ou 0) et où (x, y). Il faut un programme Python hôte qui fournit le doigt (kuc.doigt) ; dans un .kuc lancé au terminal, il n'y a pas de doigt.
--
PRINT "doigt :", DOIGT()
"""

# Exemples montres mais pas lances (ils attendent le clavier, l'ecran ou un doigt).
_AIDE_LANGAGE_SANS_LANCER = ("SLEEP", "EFFACER", "TOUCHE", "DOIGT")


# v2.38.6 : presentation de chaque module (qui est-ce, pourquoi l'utiliser).
_AIDE_MODULES_TEXTE = r"""
@@ vecteurs
Qui est-ce : l'arithmétique case par case : additionner deux tableaux, multiplier chaque case par un nombre, y = a·x + y.
Pourquoi : c'est le plus simple des calculs parallèles (un peintre par case) : le meilleur premier module pour comprendre KuC, et la brique de base de beaucoup d'autres calculs.
@@ matrices
Qui est-ce : le produit de deux matrices et la transposée.
Pourquoi : le produit de matrices est partout (images, réseaux de neurones, physique). La version « en tuiles » est celle qui va vite sur GPU.
@@ reductions
Qui est-ce : somme, minimum et maximum d'un très gros tableau, calculés par morceaux puis réunis.
Pourquoi : pour résumer des millions de cases vite, sans que tous les peintres se battent pour la même case. Pour un petit tableau, `tableaux` suffit.
@@ maths
Qui est-ce : de petites fonctions mathématiques déjà écrites en KuC : exponentielle, logarithme, sinus, cosinus, puissance, pgcd, ppcm, borner…
Pourquoi : KuC n'a que + - * / de base. Ces fonctions donnent les mêmes résultats dans l'émulateur, en C et en OpenCL, ce que n'offrent pas les fonctions de chaque machine.
@@ tableaux
Qui est-ce : résumer un tableau : somme, plus petit, plus grand, décompte, produit scalaire.
Pourquoi : le réflexe pour un tableau de taille raisonnable (un seul bloc). Pour un énorme tableau, voir `reductions`.
@@ statistiques
Qui est-ce : moyenne, étendue, variance, écart-type, covariance.
Pourquoi : pour décrire des mesures (notes, températures, prix) sans réécrire les formules.
@@ tri
Qui est-ce : trier un tableau en place, et vérifier qu'il est trié.
Pourquoi : un tri parallèle est délicat à écrire sans erreur ; ici il est fait et testé.
@@ cumuls
Qui est-ce : la somme cumulée (a[0], a[0]+a[1], a[0]+a[1]+a[2]…).
Pourquoi : c'est la brique derrière les histogrammes cumulés, les positions dans un tableau trié, les « combien y en a-t-il avant moi ».
@@ histogrammes
Qui est-ce : compter combien de fois chaque valeur apparaît dans un tableau.
Pourquoi : c'est l'exemple classique où plusieurs peintres visent la même case : le module utilise ATOMIC_ADD pour que le décompte soit juste.
@@ images
Qui est-ce : des traitements d'image en niveaux de gris : éclaircir, inverser, seuiller, griser, flouter.
Pourquoi : une image, c'est un pixel par case : le parallélisme se voit tout de suite. Se combine avec ECRIRE_IMAGE pour voir le résultat.
@@ aleatoire
Qui est-ce : le hasard des kernels. Le hasard de KuC est un calcul : un « état » (un nombre) qu'on fait avancer avec rand_suivant, et dont on tire un nombre avec rand_entier ou rand_unite_f.
Pourquoi : chaque thread a son propre état, donc des milliers de peintres tirent au hasard en même temps sans se gêner, et le même programme redonne toujours les mêmes tirages (utile pour rejouer un test). Le rand_entier(s, n) ne tire pas un nouveau nombre tout seul : avec le même état s, il donne toujours la même réponse. Pour un dé : s = rand_graine(0, 42) une fois, puis avant CHAQUE lancer s = rand_suivant(s) et rand_entier(s, 6) + 1.
@@ fourier
Qui est-ce : la transformée de Fourier (FFT) : savoir quelles fréquences contient un signal (un son, une mesure).
Pourquoi : pour trouver une note dans un son, filtrer, ou multiplier des signaux très vite. Accompagne `sons`.
@@ sons
Qui est-ce : fabriquer et transformer du son : notes, accords, écho, filtre, conversion pour un fichier WAV.
Pourquoi : un son est un tableau de nombres ; avec ces outils on compose sans écrire les sinus soi-même (voir TP 6).
@@ video
Qui est-ce : fabriquer les images d'une vidéo : fondu enchaîné, défilement, luminosité, passage du gris à la couleur.
Pourquoi : se combine avec OUVRIR_VIDEO / AJOUTER_IMAGE pour faire des transitions (voir TP 5 et 7).
@@ complexes
Qui est-ce : les nombres complexes sous forme d'outils : module, argument, multiplication, division, exponentielle, racine, puissance.
Pourquoi : pour les programmes écrits avant le type COMPLEX (ou en dehors d'un kernel). Dans un kernel, COMPLEX est plus direct.
@@ equadiff
Qui est-ce : résoudre des équations différentielles (comment une quantité change avec le temps) : Euler, Runge-Kutta.
Pourquoi : simuler un mouvement, une population, un circuit, une épidémie : on décrit la règle de changement, le module avance le temps.
@@ calcul
Qui est-ce : intégrer (aire sous une courbe), dériver (pente) et interpoler des mesures.
Pourquoi : pour exploiter des séries de mesures : vitesse à partir de positions, surface sous une courbe, valeur entre deux mesures.
@@ polynomes
Qui est-ce : évaluer, dériver un polynôme et trouver ses racines.
Pourquoi : pour résoudre « où cette courbe coupe-t-elle zéro ? » sans écrire la méthode à la main.
@@ algebre
Qui est-ce : résoudre un système d'équations, inverser une matrice, trouver les valeurs propres.
Pourquoi : l'algèbre linéaire est derrière la physique, l'économie, les statistiques : ces outils évitent de réécrire les méthodes classiques.
"""


def _presentation_modules():
    """module -> (qui est-ce, pourquoi l'utiliser)."""
    table = {}
    for bloc in _AIDE_MODULES_TEXTE.split("@@ ")[1:]:
        nom, reste = bloc.split("\n", 1)
        lignes = [l for l in reste.strip().split("\n") if l]
        qui = lignes[0].replace("Qui est-ce : ", "", 1)
        qui = qui[0].upper() + qui[1:]
        pourquoi = lignes[1].replace("Pourquoi : ", "", 1)
        pourquoi = pourquoi[0].upper() + pourquoi[1:]
        table[nom.strip()] = (qui, pourquoi)
    return table


def _aide_langage():
    """MOT -> (liste des formes, description, exemple, tous les mots du groupe)."""
    table = {}
    for bloc in _AIDE_LANGAGE_TEXTE.split("@@ ")[1:]:
        tete, reste = bloc.split("\n", 1)
        noms = tete.split()
        description, exemple = reste.split("\n--\n", 1)
        formes = [l[6:] for l in description.split("\n") if l.startswith("FORME ")]
        texte = " ".join(l for l in description.split("\n") if not l.startswith("FORME ")).strip()
        for nom in noms:
            table[nom] = (formes, texte, exemple.strip("\n") + "\n", noms)
    return table


def aide_mot_langage(nom):
    """python kuc.py --aide ABS : l'aide d'un mot du langage. Rend 0 si connu, 1 sinon."""
    import os
    import tempfile
    import textwrap
    nom = nom.strip()
    if nom.endswith("()"):
        nom = nom[:-2]
    table = _aide_langage()
    cle = nom if nom in table else next((k for k in table if k.lower() == nom.lower()), None)
    if cle is None:
        return None
    formes, texte, exemple, groupe = table[cle]
    print(f"{cle}   (mot du langage KuC, pas besoin d'IMPORT)")
    for f in formes:
        print(f"    {f}")
    autres = [g for g in groupe if g != cle]
    if autres:
        print("    (meme aide pour : " + ", ".join(autres) + ")")
    print()
    for ligne in textwrap.wrap(texte, 78):
        print(ligne)
    print()
    print("Exemple (copie-le dans un fichier .kuc puis : python kuc.py fichier.kuc) :")
    print()
    for ligne in exemple.rstrip("\n").split("\n"):
        print("    " + ligne)
    print()
    if cle in _AIDE_LANGAGE_SANS_LANCER:
        print("(Cet exemple n'est pas lance ici : essaie-le chez toi.)")
        return 0
    print("Resultat :")
    print()
    ancien = os.getcwd()
    with tempfile.TemporaryDirectory() as dossier:
        os.chdir(dossier)
        try:
            for ligne in _lancer_exemple_aide(exemple):
                print("    " + ligne)
        except ErreurKuc as e:
            print("    (l'exemple n'a pas pu tourner : " + str(e) + ")")
        finally:
            os.chdir(ancien)
    return 0


def _aide_outils():
    """nom -> (module, description, exemple deja ecrit pour ce nom)."""
    import re as _re
    table = {}
    for bloc in _AIDE_OUTILS_TEXTE.split("@@ ")[1:]:
        tete, reste = bloc.split("\n", 1)
        module, *noms = tete.split()
        description, exemple = reste.split("\n--\n", 1)
        for nom in noms:
            suffixe = 'f' if nom.endswith('_f') else 'i'
            code = exemple.replace('@s', suffixe)
            code = _re.sub(r"~(-?\d+)", lambda m: m.group(1) if suffixe == 'i' else m.group(1) + ".0", code)
            table[nom] = (module, description.strip(), code.strip("\n") + "\n")
    return table


def _signatures_bibliotheque():
    """nom -> (module, 'KERNEL nom(INT[] a, INT n)')."""
    signatures = {}
    for module in sorted(BIBLIOTHEQUE):
        for n in Parser(lexer(BIBLIOTHEQUE[module])).programme():
            if n[0] == 'kernel':
                params = ", ".join(f"{_type_param(t)} {p}" for p, t in n[2])
                signatures[n[1]] = (module, f"KERNEL {n[1]}({params})")
            elif n[0] == 'func':
                params = ", ".join(f"{t} {p}" for p, t in n[2])
                signatures[n[1]] = (module, f"FUNC {n[3]} {n[1]}({params})")
    return signatures


def _lancer_exemple_aide(code):
    """Les lignes que l'exemple affiche (sans les lignes [LAUNCH ...])."""
    lignes = []
    executer(code, sortie=lambda *a: lignes.append(" ".join(str(x) for x in a)))
    return [l for l in "\n".join(lignes).split("\n") if not l.startswith("[LAUNCH")]


def aide_outil(nom):
    """python kuc.py --bibliotheque NOM : l'aide d'un outil (ou la liste d'un module). Rend 0 si NOM est connu, 1 sinon."""
    import textwrap
    nom = nom.strip()
    if nom.endswith("()"):
        nom = nom[:-2]
    signatures = _signatures_bibliotheque()
    aides = _aide_outils()
    if nom in BIBLIOTHEQUE:
        print(f"IMPORT {nom}")
        print()
        pres = _presentation_modules().get(nom)
        if pres:
            for titre, texte in (("Qui est-ce ?", pres[0]), ("Pourquoi l'utiliser ?", pres[1])):
                print(titre)
                for ligne in textwrap.wrap(texte, 76):
                    print("    " + ligne)
            print()
        for n, (module, signature) in signatures.items():
            if module == nom:
                premiere = aides[n][1].split(". ")[0].rstrip(".") + "." if n in aides else ""
                print(f"    {signature}")
                if premiere:
                    for ligne in textwrap.wrap(premiere, 74):
                        print("        " + ligne)
        print()
        print(f"L'aide d'un outil, avec un exemple : python kuc.py --bibliotheque nom_de_l_outil")
        return 0
    if nom not in signatures:
        retour = aide_mot_langage(nom)
        if retour is not None:
            return retour
        print(f"'{nom}' n'est ni un outil, ni un module, ni un mot du langage" + suggestion(nom, list(signatures) + list(BIBLIOTHEQUE) + list(_aide_langage())) +
              " (la liste : python kuc.py --bibliotheque)")
        return 1
    module, signature = signatures[nom]
    print(f"{nom}   (module {module} : ecris  IMPORT {module}  en haut de ton programme)")
    print(f"    {signature}")
    pres = _presentation_modules().get(module)
    if pres:
        premiere = pres[0].split(". ")[0].rstrip(".")
        for ligne in textwrap.wrap(f"Le module {module} : " + premiere[0].lower() + premiere[1:] + ".", 74):
            print("    " + ligne)
    print()
    if nom not in aides:
        print("(pas encore d'aide pour cet outil : voir docs/BIBLIOTHEQUE.md)")
        return 0
    _, description, exemple = aides[nom]
    for ligne in textwrap.wrap(description, 78):
        print(ligne)
    print()
    print("Exemple (copie-le dans un fichier .kuc puis : python kuc.py fichier.kuc) :")
    print()
    for ligne in exemple.rstrip("\n").split("\n"):
        print("    " + ligne)
    print()
    print("Resultat :")
    print()
    try:
        for ligne in _lancer_exemple_aide(exemple):
            print("    " + ligne)
    except ErreurKuc as e:
        print("    (l'exemple n'a pas pu tourner : " + str(e) + ")")
    return 0


class _Retour(Exception):
    """Sortie d'une FUNC par RETURN (porte la valeur rendue)."""
    def __init__(self, valeur):
        self.valeur = valeur


class _Lent(Exception):
    """Signal interne du chemin rapide : rejouer l'instruction par le chemin lent."""


class _Repli(Exception):
    """Le C ne peut pas servir pour ce LAUNCH : on retombe sur l'emulateur."""


_CC_CACHE = None


# ---------- v2.16 (E3) : fermetures specialisees (variable / constante) ----------
# Le cas le plus courant d'un kernel : "var op var", "var op nombre", t[var], t[var + nombre].
# On fabrique (une seule fois par forme) une fermeture SANS appel imbrique pour les operandes.
_FABRIQUES = {}


def _operande(sorte, nom):
    return f"env[{nom}]" if sorte == 'var' else nom


def _fabrique_bin(op, ka, kb):
    cle = ('bin', op, ka, kb)
    mk = _FABRIQUES.get(cle)
    if mk is None:
        A, B = _operande(ka, 'a'), _operande(kb, 'b')
        if op in ('==', '!=', '<', '>', '<=', '>='):
            corps = f"        return 1 if {A} {op} {B} else 0\n"
        elif op == '*':       # texte * n et tableau * n : l'ancien chemin (repeter_texte, erreur claire)
            corps = (f"        x = {A}\n        y = {B}\n"
                     f"        if type(x) in (str, list) or type(y) in (str, list):\n"
                     f"            raise _Lent\n"
                     f"        r = x * y\n"
                     f"        if type(r) is int and (r > INT_MAX or r < INT_MIN):\n"
                     f"            raise _Lent\n        return r\n")
        elif op in ('+', '-'):
            corps = (f"        r = {A} {op} {B}\n"
                     f"        if type(r) is int and (r > INT_MAX or r < INT_MIN):\n"
                     f"            raise _Lent\n"
                     f"        if type(r) is list:\n"
                     f"            raise _Lent\n        return r\n")
        elif op == '/':
            corps = (f"        x = {A}\n        y = {B}\n"
                     f"        if type(x) is int and type(y) is int and x >= 0 and y > 0:\n"
                     f"            return x // y\n"
                     f"        r = div_c(x, y)\n"
                     f"        if type(r) is int and (r > INT_MAX or r < INT_MIN):\n"
                     f"            raise _Lent\n        return r\n")
        elif op == '%':
            corps = (f"        x = {A}\n        y = {B}\n"
                     f"        if type(x) is int and type(y) is int and x >= 0 and y > 0:\n"
                     f"            return x % y\n"
                     f"        return mod_c(x, y)\n")
        else:
            return None
        src = f"def mk(a, b):\n    def f(env):\n{corps}    return f\n"
        ns = {}
        exec(src, globals(), ns)
        mk = _FABRIQUES[cle] = ns['mk']
    return mk


def _fabrique_idx(kt, ki):
    cle = ('idx', kt, ki)
    mk = _FABRIQUES.get(cle)
    if mk is None:
        T = "env[ft]" if kt == 'var' else "ft(env)"
        I = "env[fi]" if ki == 'var' else "fi(env)"
        src = ("def mk(ft, fi, moi, pos):\n    def f(env):\n"
               f"        t = {T}\n        i = {I}\n"
               "        if type(t) is not list or type(i) is not int or i < 0 or i >= len(t):\n"
               "            raise _Lent\n"
               "        if id(t) in moi.suivis and moi.courant is not None:\n"
               "            moi._acces(t, i, False, pos)\n"
               "        return t[i]\n    return f\n")
        ns = {}
        exec(src, globals(), ns)
        mk = _FABRIQUES[cle] = ns['mk']
    return mk


class Interprete:
    _emballes = {}
    _repete = False          # v2.32.6 : ce LAUNCH a deja ete lance (boucle) -> en-tete deja ecrit

    def __init__(self, sortie=print, courses=True, mode_c=False, omp=False, comparer=False,
                 garder_c=False, temps=False, opencl=False, ecrire_opencl=False, reel=False,
                 reel_seul=False, profil=False, suivre=None, source=None, tours_max=None, pas=False, points=(), lecteur=None, delai=None, memoire=None):
        self.delai = delai_par_defaut() if delai is None else lire_delai(delai)         # v2.34.19 : secondes max d'un LAUNCH (0 = aucune)
        self.memoire = memoire_par_defaut() if memoire is None else lire_memoire(memoire)   # v2.34.19 : Mo max du programme C (0 = aucune)
        self._fin = 0.0
        self.pas, self.points, self.lecteur_pas = pas, tuple(points), lecteur      # v2.34.6 : --pas-a-pas
        self.tours_max = tours_max_par_defaut() if tours_max is None else lire_tours_max(tours_max)   # v2.34.5 : limite de tours d'un WHILE (0 = aucune)
        self.suivre = suivre               # v2.33.11 : (nom du kernel ou None, bloc, thread) -> suivi ligne par ligne
        self.source_lignes = source.split('\n') if source else ()
        self.profil_actif = profil          # v2.33.10 : --profil : temps par kernel
        self.profil = {}                    # nom du kernel -> {n, total, prep, compile, calcul, modes}
        self._prep = 0.0
        self.mode_c, self.omp, self.comparer = mode_c or comparer or opencl, omp, comparer
        self._res = {}                  # v2.34 : tableaux gardes en binaire entre LAUNCH consecutifs (id -> (liste, array))
        self._groupe = False            # vrai pendant une suite de LAUNCH consecutifs du programme principal
        self._pool_partage = {}         # v2.37.0 : fichiers projetes en memoire libres, par taille en octets
        self._n_partage = 0
        self._rendre_tab = False
        self.phases_c = [0.0, 0.0, 0.0, 0.0]   # v2.34.2 : secondes cumulees : construire le tampon, ecrire in.bin, aller-retour avec le C, lire out.bin
        self._gardes = set()            # v2.34.1 : noms des tableaux que la Session garde en binaire d'un appeler() a l'autre
        self.reel, self.hote_reel, self.hote_ko = reel or reel_seul, None, None   # v2.17 : appareil OpenCL reel
        self._nb_lancements = {}            # v2.32.6 : combien de fois chaque LAUNCH s'est execute
        self.reel_seul = reel_seul          # v2.19 : sans emulateur (grands tableaux)
        self.garder_c, self.temps = garder_c, temps
        self.opencl, self.ecrire_opencl, self.cl_ecrits = opencl, ecrire_opencl, set()
        self.lib = 'OpenCL' if opencl else 'C'     # nom du backend dans les messages
        self.dossier_c, self.binaires, self.generes, self.stats = None, {}, {}, []
        self.dims, self.nd = ((1, 1, 1), (1, 1, 1)), False
        self.importes = set()
        self.fonctions = {}                  # nom -> (params, type rendu, corps elabore)
        self.kernels = {}                    # nom -> (params, corps, options)
        self.globals = {'__ctx__': 'hote'}
        self.out = sortie
        self.courses = courses               # detecteur global (option --sans-courses)
        # etat du detecteur de courses (valable pendant un LAUNCH)
        self.verifier = False
        self.courant = None                  # (bloc, thread) en cours d'execution
        self.epoque = 0                      # numero de la barriere en cours dans le bloc
        self.suivis = {}                     # id(tableau) -> nom, tableaux surveilles
        self._cache_rapide = {}              # (noeud, nb de FUNC) -> fermeture (chemin rapide)
        self.acces = {}                      # id du tableau -> {case: [dernier ecrivain, lecteurs, atomiques]}

    # ---------- haut niveau ----------
    @staticmethod
    def verifier_types(programme, _module=False):
        """Passe statique : chaque KERNEL type est verifie AVANT toute execution
        (meme celui qui est defini apres un LAUNCH). Un IMPORT rend visibles, pour les
        kernels et FUNC qui le suivent, les FUNC de la bibliotheque importee."""
        resultat = []
        fonctions = {}
        for noeud in programme:
            if noeud[0] == 'func':
                noeud = VerificateurTypes(noeud[1], fonctions, fn=noeud[1]).fonction(noeud)
            elif noeud[0] == 'kernel' and noeud[2] and noeud[2][0][1] is not None:
                noeud = VerificateurTypes(noeud[1], fonctions).kernel(noeud)
            elif noeud[0] == 'import':
                # bibliotheque inconnue ou conflit de nom : l'erreur est donnee a l'execution
                # du IMPORT (apres ce qui le precede), pas ici
                for nom_f, fiche in Interprete._fonctions_du_module(noeud[1]).items():
                    fonctions.setdefault(nom_f, fiche)
            resultat.append(noeud)
        return resultat

    _MODULES_VERIFIES = {}

    @staticmethod
    def _fonctions_du_module(nom):
        """FUNC (deja verifiees) d'un module de la bibliotheque : nom -> (params, type, corps)."""
        if nom not in BIBLIOTHEQUE:
            return {}
        src = BIBLIOTHEQUE[nom]
        cle = (nom, src)
        if cle not in Interprete._MODULES_VERIFIES:
            fonctions = {}
            for n in Interprete.verifier_types(Parser(lexer(src)).programme(), _module=True):
                if n[0] == 'import':                     # v2.34.8 : fourier montre aussi les FUNC de maths
                    fonctions.update(Interprete._fonctions_du_module(n[1]))
                if n[0] == 'func':
                    fonctions[n[1]] = (n[2], n[3], n[4])
            Interprete._MODULES_VERIFIES[cle] = fonctions
        return Interprete._MODULES_VERIFIES[cle]

    def run(self, programme):
        self._run_corps(programme)
        for nom, n in self._nb_lancements.values():
            if n > 1:
                self.out(f"[LAUNCH {nom}] lance {n} fois au total (l'en-tete n'est affiche qu'une fois)")

    def _run_corps(self, programme):
        programme = self.verifier_types(programme)
        self._preparer_residence(programme)
        options_en_attente = set()
        i_n, n_n = 0, len(programme)
        while i_n < n_n:
            noeud = programme[i_n]
            i_n += 1
            genre = noeud[0]
            if genre in ('launch', 'assign', 'print', 'if', 'while'):
                j_n = self._suite_possible(programme, i_n - 1)
                if j_n is not None:
                    self._suite_de_launch(programme[i_n - 1:j_n])
                    i_n = j_n
                    continue
            if genre == 'pragma':
                options_en_attente.add(noeud[1])
            elif genre == 'kernel':
                _, nom, params, corps, _pos = noeud
                self.kernels[nom] = (params, corps, set(options_en_attente))
                options_en_attente = set()
            elif genre == 'func':
                self.fonctions[noeud[1]] = (noeud[2], noeud[3], noeud[4])
            elif genre == 'launch':
                self.lancer(noeud)
            elif genre == 'import':
                self._importer(noeud)
            else:
                # instruction cote hote : on consomme le generateur
                pos = noeud[-1]
                rapide = self._rapide_instr(noeud)
                if rapide is not None:
                    rapide(self.globals, None)
                    continue
                for _ in self.exec_instr(noeud, self.globals, None):
                    raise ErreurKuc("SYNC en dehors d'un kernel", pos[0], 'hote', pos[1])

    def _importer(self, noeud):
        _, nom, pos = noeud
        if nom not in BIBLIOTHEQUE:
            raise ErreurKuc(f"bibliotheque inconnue '{nom}'" + suggestion(nom, BIBLIOTHEQUE) + f" (connues : "
                             f"{', '.join(sorted(BIBLIOTHEQUE))})", pos[0], 'hote', pos[1])
        if nom in self.importes:
            return
        programme = self.verifier_types(Parser(lexer(BIBLIOTHEQUE[nom])).programme())
        for n in programme:
            if n[0] == 'import':                        # v2.34.8 : un module peut en importer un autre (fourier -> maths)
                self._importer(n)
            if n[0] == 'func':
                if n[1] in self.fonctions:
                    raise ErreurKuc(f"IMPORT {nom} : la fonction '{n[1]}' existe deja",
                                     pos[0], 'hote', pos[1])
                self.fonctions[n[1]] = (n[2], n[3], n[4])
            if n[0] == 'kernel':
                if n[1] in self.kernels:
                    raise ErreurKuc(f"IMPORT {nom} : le kernel '{n[1]}' existe deja",
                                     pos[0], 'hote', pos[1])
                self.kernels[n[1]] = (n[2], n[3], set())
        self.importes.add(nom)

    # ---------- lancement d'un kernel ----------
    def lancer(self, noeud):
        if not self.profil_actif:
            return self._lancer(noeud)
        t0 = time.perf_counter()
        n_stats = len(self.stats)
        n_replis = len(self.__dict__.get('replis', []))
        self._prep = 0.0
        try:
            return self._lancer(noeud)
        finally:
            total = time.perf_counter() - t0
            f = self.profil.setdefault(noeud[1], dict(n=0, total=0.0, prep=0.0, compile=0.0, calcul=0.0,
                                                      modes={}, repli=set(), min=1e9, max=0.0))
            f['n'] += 1
            f['total'] += total
            f['min'], f['max'] = min(f['min'], total), max(f['max'], total)
            f['prep'] += self._prep
            nouveaux = self.stats[n_stats:]
            if nouveaux:
                st = nouveaux[-1]
                f['compile'] += st.get('compile', 0.0)
                f['calcul'] += st.get('calcul', 0.0)
                mode = st.get('mode', 'C')
            else:
                mode = 'emulateur'
            f['modes'][mode] = f['modes'].get(mode, 0) + 1
            for nom_k, raison in self.__dict__.get('replis', [])[n_replis:]:
                f['repli'].add(raison)

    def rapport_profil(self, duree_totale=None):
        """Le profil en francais : un tableau par kernel, puis des conseils (v2.33.10)."""
        if not self.profil:
            return "PROFIL KuC : aucun LAUNCH n'a ete execute."
        lignes = ["PROFIL KuC" + (f" - duree totale {duree_totale:.3f} s" if duree_totale else "")]
        tete = f"{'kernel':<16}{'lancements':>11}  {'mode':<12}{'total':>11}{'moyen':>11}{'pire':>11}{'prepar.':>11}{'compil.':>11}{'calcul':>11}{'echange':>11}"
        lignes += [tete, "-" * len(tete)]
        somme = 0.0
        conseils = []
        for nom, f in sorted(self.profil.items(), key=lambda kv: -kv[1]['total']):
            somme += f['total']
            mode = '+'.join(sorted(f['modes'])) if len(f['modes']) > 1 else next(iter(f['modes']))
            emul = f['modes'].get('emulateur', 0)
            if emul == f['n']:
                calcul = f['total'] - f['prep']
                echange = 0.0
            else:
                calcul = f['calcul']
                echange = max(0.0, f['total'] - f['prep'] - f['compile'] - f['calcul'])
            ms = lambda v: (f"{v * 1000:.2f} ms" if v < 0.01 else f"{v * 1000:.1f} ms")
            lignes.append(f"{nom:<16}{f['n']:>11}  {mode:<12}{ms(f['total']):>11}{ms(f['total'] / f['n']):>11}"
                          f"{ms(f['max']):>11}{ms(f['prep']):>11}{ms(f['compile']):>11}{ms(calcul):>11}{ms(echange):>11}")
            if f['repli']:
                conseils.append(f"kernel '{nom}' : retombe sur l'emulateur (beaucoup plus lent) : " + " ; ".join(sorted(f['repli'])))
            elif emul == f['n'] and f['total'] > 0.05 and not self.mode_c:
                conseils.append(f"kernel '{nom}' : tout se passe dans l'emulateur ({f['total']:.2f} s). "
                                f"Essaie l'option --c : le meme programme en C, souvent 10 a 200 fois plus vite.")
            if f['n'] >= 5 and f['total'] > 0.05 and f['prep'] > 0.5 * f['total']:
                conseils.append(f"kernel '{nom}' : {100 * f['prep'] / f['total']:.0f} % du temps sert a PREPARER les tableaux "
                                f"(controle et conversion) : passe moins de tableaux, ou des tableaux plus petits, ou regroupe "
                                f"plusieurs LAUNCH en un seul.")
            if f['calcul'] >= 0 and echange > 1.5 * f['calcul'] and f['n'] >= 5 and f['total'] > 0.05:
                conseils.append(f"kernel '{nom}' : l'echange avec le programme C ({ms(echange)}) coute plus que le calcul "
                                f"({ms(f['calcul'])}) : envoie moins de donnees (les tableaux qui ne changent pas, ou plus petits), "
                                f"ou fais faire plus de travail au kernel par lancement.")
            if f['n'] > 200 and f['total'] / f['n'] < 0.001:
                conseils.append(f"kernel '{nom}' : {f['n']} lancements de moins de 1 ms : regroupe-les (une boucle DANS le kernel).")
            if f['compile'] > 0.5:
                conseils.append(f"kernel '{nom}' : {f['compile']:.1f} s de compilation C (une seule fois ; le cache sur disque "
                                f"l'evite au prochain lancement).")
        lignes.append("-" * len(tete))
        lignes.append(f"somme des kernels : {somme * 1000:.1f} ms" + (
            f" ; programme principal (hors kernels) : {max(0.0, duree_totale - somme) * 1000:.1f} ms "
            f"({100 * max(0.0, duree_totale - somme) / duree_totale:.0f} %)" if duree_totale else ""))
        lignes.append("(prepar. = controle des arguments ; compil. = compilation du C ; calcul = le kernel lui-meme ; "
                      "echange = envoi et lecture des tableaux avec le programme C)")
        if conseils:
            lignes.append("")
            lignes.append("CONSEILS")
            lignes += ["  - " + c for c in conseils]
        return "\n".join(lignes)

    # ---------- v2.34 : tableaux gardes entre LAUNCH consecutifs ----------
    def _vider_residents(self, garder=False):
        """Remet dans les listes du programme les tableaux gardes en binaire (identique a l'ancienne copie).
        garder=True : les tableaux que la Session a demande de garder (Session.garder) restent en binaire."""
        res = self._res
        if res:
            if garder and self._gardes:
                g = self.globals
                gardes = {id(g[n]) for n in self._gardes if isinstance(g.get(n), list)}
                self._res = {k: v for k, v in res.items() if k in gardes}
                for k, (a, tab) in res.items():
                    if k not in gardes:
                        a[:] = tab.tolist()
                        self._liberer_tab(tab)
                return
            self._res = {}
            for a, tab in res.values():
                a[:] = tab.tolist()
                self._liberer_tab(tab)

    def _vider_un(self, a):
        r = self._res.pop(id(a), None)
        if r is not None:
            a[:] = r[1].tolist()
            self._liberer_tab(r[1])

    def _liberer_crees(self):
        for obj in self.__dict__.get('_crees_partage', []):
            obj.liberer()
        self._crees_partage = []

    @staticmethod
    def _liberer_tab(tab):
        if isinstance(tab, _Partage):
            tab.liberer()

    def _partage_actif(self):
        """v2.37.0 : pendant une suite de LAUNCH en C, les tableaux vivent dans des fichiers projetes en memoire."""
        return (self._groupe and os.name == 'posix' and os.environ.get('KUC_PARTAGE') != 'non'
                and not self.comparer and not self.opencl)

    def _nouveau_partage(self, typecode, n, init):
        octets = max(1, n * array.array(typecode).itemsize)
        libres = self._pool_partage.get(octets)
        if libres:
            chemin = libres.pop()
        else:
            self._n_partage += 1
            chemin = os.path.join(self._dossier(), f"p{self._n_partage}.bin")
        return _Partage(chemin, typecode, n, octets, self._pool_partage, init)

    @staticmethod
    def _expr_pure(e):
        """Vrai si l'expression ne peut lire aucun tableau (ni appeler de fonction) : pas d'indice, pas d'appel."""
        if isinstance(e, tuple):
            if e and (e[0] == 'idx' or e[0] == 'call'):
                return False
            return all(Interprete._expr_pure(x) for x in e)
        if isinstance(e, list):
            return all(Interprete._expr_pure(x) for x in e)
        return True

    def _groupe_possible(self):
        return (self.mode_c and not self.comparer and not self.opencl and not self.reel
                and self.suivre is None and os.environ.get('KUC_RESIDENT') != 'non')

    def _suite_de_launch(self, noeuds):
        """Execute des LAUNCH consecutifs : les tableaux restent en binaire d'un kernel au suivant.
        v2.36.2 : la suite peut aussi contenir des instructions qui ne touchent a aucun de ces tableaux
        (affectations de nombres, IF, WHILE, PRINT de nombres) : les tableaux restent alors en binaire a travers elles."""
        ancien, self._groupe = self._groupe, self._groupe_possible()
        try:
            for n in noeuds:
                if n[0] == 'launch':
                    self.lancer(n)
                else:
                    self._exec_hote(n)
        finally:
            self._groupe = ancien
            if not ancien:                                   # seule la suite la plus externe remet les tableaux dans leurs listes
                self._vider_residents(garder=True)

    def _exec_hote(self, noeud):
        """Execute une instruction d'une suite (voir _admissible). Les IF et WHILE de la suite sont executes ici, instruction par
        instruction, pour que les tableaux restent en binaire (les fermetures compilees liraient des listes perimees)."""
        g = noeud[0]
        if g == 'launch':
            self.lancer(noeud)
            return
        if g == 'if':
            v = self._eval_lent(noeud[1], noeud, self.globals)
            bloc = noeud[2] if v != 0 else noeud[3]
            if not bloc:
                return
            if self._transparent(noeud):
                for x in bloc:
                    self._exec_hote(x)
                return
            self._vider_residents()                           # barriere : le corps peut lire n'importe quel tableau
            ancien, self._groupe = self._groupe, False
            try:
                for _ in self.exec_bloc(bloc, self.globals, None):
                    pass
            finally:
                self._groupe = ancien
            return
        if g == 'while':
            compteur = 0
            pos = noeud[-1]
            while self._eval_lent(noeud[1], noeud, self.globals) != 0:
                compteur += 1
                if self.tours_max and compteur > self.tours_max:
                    raise ErreurKuc(message_boucle(self.tours_max), pos[0], self.globals.get('__ctx__'), pos[1])
                if self._fin and not compteur & 1023 and time.monotonic() > self._fin:
                    raise ErreurKuc(message_delai(self.delai), pos[0], self.globals.get('__ctx__'), pos[1])
                for x in noeud[2]:
                    self._exec_hote(x)
            return
        rapide = self._rapide_instr(noeud)
        if rapide is not None:
            rapide(self.globals, None)
            return
        for _ in self.exec_instr(noeud, self.globals, None):
            pos = noeud[-1]
            raise ErreurKuc("SYNC en dehors d'un kernel", pos[0], 'hote', pos[1])

    # ---------- v2.36.2 : residence a travers les instructions qui ne touchent pas aux tableaux ----------
    def _preparer_residence(self, programme):
        """K = noms passes TELS QUELS a un LAUNCH (les seuls tableaux qui peuvent rester en binaire), plus leurs alias."""
        K = set()
        alias = []

        def marche(x):
            if isinstance(x, tuple):
                if x and x[0] in ('kernel', 'func'):          # le corps d'un kernel ou d'une FUNC a ses propres noms
                    return
                if x and x[0] == 'launch' and len(x) >= 6:
                    for a in x[4]:
                        if isinstance(a, tuple) and a and a[0] == 'var':
                            K.add(a[1])
                elif len(x) >= 3 and x[0] == 'assign' and isinstance(x[1], tuple) and x[1][0] == 'var':
                    alias.append((x[1][1], Interprete._noms_var(x[2])))
                for y in x:
                    marche(y)
            elif isinstance(x, list):
                for y in x:
                    marche(y)
        marche(programme)
        change = True
        while change:
            change = False
            for cible, noms in alias:
                if cible not in K and noms & K:
                    K.add(cible)
                    change = True
        self._K = K
        self._transp = {}; self._admis = {}
        self.__dict__.pop('_Kact', None)

    @staticmethod
    def _noms_var(x):
        r = set()

        def marche(y):
            if isinstance(y, tuple):
                if len(y) >= 2 and y[0] == 'var' and isinstance(y[1], str):
                    r.add(y[1])
                for z in y:
                    marche(z)
            elif isinstance(y, list):
                for z in y:
                    marche(z)
        marche(x)
        return r

    def _sans_K(self, x):
        """Vrai si l'arbre ne cite aucun tableau de K et n'appelle aucune FUNC du programme."""
        K = self.__dict__.get('_Kact', ())
        if isinstance(x, tuple):
            if len(x) >= 2 and isinstance(x[0], str):
                if x[0] == 'var' and x[1] in K:
                    return False
                if x[0] == 'call' and x[1] in self.fonctions:
                    return False
            return all(self._sans_K(y) for y in x)
        if isinstance(x, list):
            return all(self._sans_K(y) for y in x)
        return True

    @staticmethod
    def _sans_liste(x):
        """Vrai si l'expression ne peut pas produire une liste (pas de [..], de ZEROS, RANGE, COPIE, ni de FUNC)."""
        if isinstance(x, tuple):
            if x and x[0] == 'list':
                return False
            if len(x) >= 2 and x[0] == 'call' and x[1] not in ('INT', 'FLOAT', 'FLOAT32', 'ABS', 'SQRT', 'MIN', 'MAX', 'LEN'):
                return False
            return all(Interprete._sans_liste(y) for y in x)
        if isinstance(x, list):
            return all(Interprete._sans_liste(y) for y in x)
        return True

    def _sans_K_appels(self, x):
        """Vrai si l'arbre n'appelle aucune FUNC du programme (une FUNC pourrait lire n'importe quel tableau)."""
        if isinstance(x, tuple):
            if len(x) >= 2 and x[0] == 'call' and isinstance(x[1], str) and x[1] in self.fonctions:
                return False
            return all(self._sans_K_appels(y) for y in x)
        if isinstance(x, list):
            return all(self._sans_K_appels(y) for y in x)
        return True

    def _transparent(self, s):
        """Vrai si l'instruction du programme principal ne lit ni n'ecrit aucun tableau gardable : elle peut s'executer
        pendant que ces tableaux sont en binaire."""
        if '_K' not in self.__dict__ or '_Kact' not in self.__dict__:
            return False
        r = self._transp.get(id(s))
        if r is None:
            g = s[0]
            if g == 'launch':
                r = (self._sans_K(s[2]) and self._sans_K(s[3])
                     and all((isinstance(a, tuple) and a[0] == 'var') or self._sans_K(a) for a in s[4]))
            elif g == 'assign':
                r = self._sans_K(s)
                if r and s[1][0] == 'var' and s[1][1] in self._K and not Interprete._sans_liste(s[2]):
                    r = False        # un nom qui sert de tableau recoit une liste : on ne sait plus ce qu'il designe
            elif g == 'print':
                r = self._sans_K(s)
            elif g == 'if':
                r = self._sans_K(s[1]) and all(self._transparent(x) for x in s[2]) and all(self._transparent(x) for x in s[3])
            elif g == 'while':
                r = self._sans_K(s[1]) and all(self._transparent(x) for x in s[2])
            else:
                r = False
            self._transp[id(s)] = r
        return r

    def _a_launch(self, s):
        if s[0] == 'launch':
            return True
        if s[0] == 'if':
            return any(self._a_launch(x) for x in s[2]) or any(self._a_launch(x) for x in s[3])
        if s[0] == 'while':
            return any(self._a_launch(x) for x in s[2])
        return False

    def _suite_possible(self, noeuds, i):
        """Si noeuds[i] ouvre une suite d'instructions transparentes contenant un LAUNCH, rend l'indice de fin, sinon None."""
        if not self._groupe_possible() or '_K' not in self.__dict__:
            return None
        g = self.globals
        actifs = frozenset(n for n in self._K if isinstance(g.get(n), list))      # les noms qui designent des tableaux MAINTENANT
        if actifs != self.__dict__.get('_Kact'):
            self._Kact = actifs
            self._transp = {}
            self._admis = {}
        if not self._admissible(noeuds[i]):
            return None
        j, n = i, len(noeuds)
        while j < n and noeuds[j][0] in ('launch', 'assign', 'print', 'if', 'while') and self._admissible(noeuds[j]):
            j += 1
        suite = noeuds[i:j]
        if len(suite) == 1 and suite[0][0] == 'launch':
            return None
        return j if any(self._a_launch(x) for x in suite) else None

    def _cibles_K(self, x):
        """Vrai si l'arbre affecte directement un nom de K (un nom qui sert de tableau) : x = ... (pas x[i] = ...)."""
        if isinstance(x, tuple):
            if x and x[0] == 'assign' and isinstance(x[1], tuple) and x[1][0] == 'var' and x[1][1] in self._K:
                return True
            return any(self._cibles_K(y) for y in x)
        if isinstance(x, list):
            return any(self._cibles_K(y) for y in x)
        return False

    def _admissible(self, s):
        """v2.37.0 : une instruction peut-elle faire partie d'une suite ? Les transparentes, plus : un IF dont la CONDITION ne touche
        aucun tableau (son corps peut en citer : c'est une « barriere » : condition fausse = rien a faire, les tableaux restent en
        binaire ; vraie = on remet tout a jour et on execute le corps comme avant), et un WHILE dont la condition et le corps sont
        admissibles (un bilan tous les N pas dans une boucle de calcul ne coupe plus la suite)."""
        r = self._admis.get(id(s))
        if r is None:
            g = s[0]
            if g in ('launch', 'assign', 'print'):
                r = self._transparent(s)
            elif g == 'if':
                r = self._sans_K(s[1]) and (self._transparent(s) or not (self._cibles_K(s[2]) or self._cibles_K(s[3])))
            elif g == 'while':
                r = self._sans_K(s[1]) and all(self._admissible(x) for x in s[2])
            else:
                r = False
            self._admis[id(s)] = r
        return r

    def _lancer(self, noeud):
        _, nom, grille_e, bloc_e, args_e, pos = noeud
        # v2.32.6 : un LAUNCH dans une boucle s'execute plusieurs fois ; son en-tete n'est ecrit qu'une fois
        fiche = self._nb_lancements.setdefault(id(noeud), [nom, 0])
        fiche[1] += 1
        self._repete = fiche[1] > 1
        try:
            if nom not in self.kernels:
                lib = _bibliotheque_de(nom)
                if lib:
                    raise ErreurKuc(f"kernel inconnu '{nom}' : il fait partie de la bibliotheque '{lib}'. Ajoute  IMPORT {lib}  en haut du programme")
                connus = sorted(self.kernels)
                raise ErreurKuc(f"kernel inconnu '{nom}'" + suggestion(nom, connus)
                                + (f" (kernels du programme : {', '.join(connus)})" if connus and len(connus) <= 8 else ""))
            params, corps, options = self.kernels[nom]
            if self._res:
                autres = [grille_e, bloc_e] + [a for a in args_e if not (isinstance(a, tuple) and a[0] == 'var')]
                if '_K' not in self.__dict__ or not self._sans_K_appels(autres):
                    if not all(self._expr_pure(e) for e in autres):
                        self._vider_residents()          # une expression lit peut-etre un tableau : il doit etre a jour
                else:
                    for nom_t in Interprete._noms_var(autres):      # v2.36.2 : seuls les tableaux CITES sont remis a jour
                        t = self.globals.get(nom_t)
                        if isinstance(t, list) and id(t) in self._res:
                            self._vider_un(t)
            dg = self._dimensions(grille_e, "nombre de blocs")
            db = self._dimensions(bloc_e, "threads par bloc")
            grille, bloc = dg[0] * dg[1] * dg[2], db[0] * db[1] * db[2]
            if bloc > LOCAL_BLOC and any(x[0] == 'shared' and x[1].startswith('__loc_') for x in corps):
                raise ErreurKuc(f"le kernel '{nom}' a des tableaux LOCAL : au plus {LOCAL_BLOC} threads par bloc "
                                f"(tu en demandes {bloc}) ; fais plus de blocs de {LOCAL_BLOC}")
            self.dims = (dg, db)
            self.nd = isinstance(grille_e, tuple) and grille_e[0] == 'tuple' or \
                isinstance(bloc_e, tuple) and bloc_e[0] == 'tuple'
            args = [self.eval(a, self.globals) for a in args_e]
            if len(args) != len(params):
                raise ErreurKuc(
                    f"le kernel '{nom}' attend {len(params)} argument(s) ({', '.join(f'{p} : {t}' for p, t in params)}), {len(args)} recu(s)")
            t_prep = time.perf_counter()
            args = self._verifier_arguments(nom, params, args)
            self._prep = time.perf_counter() - t_prep
        except ErreurKuc as err:
            if err.ligne is None:
                err.ligne, err.col = pos
                err.ctx = 'hote'
            raise

        if self._repete:
            pass
        elif self.nd:
            def ff(d):
                d = list(d)
                while len(d) > 1 and d[-1] == 1:
                    d.pop()
                return "x".join(str(v) for v in d)
            self.out(f"[LAUNCH {nom}] grille {ff(self.dims[0])} = {grille} bloc(s) ; "
                     f"chaque bloc {ff(self.dims[1])} = {bloc} thread(s) ; total : {grille * bloc} threads")
        else:
            self.out(f"[LAUNCH {nom}] {grille} bloc(s) x {bloc} thread(s) = {grille * bloc} threads")
        if self.ecrire_opencl:
            self._ecrire_cl(nom, params, corps)
        if self.suivre is not None and self.suivre[0] in (None, nom):       # v2.33.11 : suivre UN thread
            _, b_s, t_s = self.suivre
            if b_s >= grille or t_s >= bloc:
                self.out(f"[SUIVI] ce LAUNCH n'a pas de thread {t_s} dans le bloc {b_s} "
                         f"({grille} bloc(s) de {bloc} thread(s) : les numeros commencent a 0)")
            else:
                self.out(f"[SUIVI] thread {t_s} du bloc {b_s} du kernel '{nom}', ligne par ligne "
                         f"(emulateur ; les autres threads tournent sans bruit)")
                self._suivre_cible, self._suivi_n = (b_s, t_s), 0
                if self.pas:
                    self._pas_debut(nom, b_s, t_s)
                ancien_rapide, Interprete.chemin_rapide = Interprete.chemin_rapide, False
                try:
                    self._lancer_emulateur(nom, params, corps, options, args, grille, bloc, pos)
                finally:
                    Interprete.chemin_rapide = ancien_rapide
                    self._suivre_cible = None
                    self._pas = None
                if self._suivi_n == 0:
                    self.out("[SUIVI] ce thread n'a execute aucune instruction")
                elif self._suivi_n > self.SUIVRE_MAX:
                    self.out(f"[SUIVI] {self._suivi_n} lignes au total pour ce thread ({self.SUIVRE_MAX} montrees)")
                else:
                    self.out(f"[SUIVI] fin du thread {t_s} ({self._suivi_n} ligne(s))")
                return
        if self.reel and self._lancer_reel(nom, params, corps, options, args, grille, bloc, pos):
            return
        if self.mode_c and self._lancer_c(nom, params, corps, options, args, grille, bloc, pos):
            return
        self._lancer_emulateur(nom, params, corps, options, args, grille, bloc, pos)

    # ---------- backend C (v2.3) ----------
    def _noter_repli(self, nom, raison):
        """v2.33.5 : un repli sur l'emulateur est 20 a 200 fois plus lent : on le dit (une fois par raison)."""
        replis = self.__dict__.setdefault('replis', [])
        if (nom, raison) not in replis:
            replis.append((nom, raison))
            if self.__dict__.get('avertir_repli'):
                import warnings
                warnings.warn(f"KuC : le kernel '{nom}' tourne dans l'emulateur (beaucoup plus lent que le C) : {raison}",
                              RuntimeWarning, stacklevel=2)

    def _notice(self, texte):
        if self._repete and "exactement" in texte:     # meme verdict a chaque tour d'une boucle : une seule fois
            return
        self.out(f"  {texte}")

    def _compilateur(self):
        global _CC_CACHE
        if _CC_CACHE is None:
            trouve = ''
            candidats = []
            if os.environ.get('CC'):
                candidats.append(os.environ['CC'].split()[0])
            try:
                cc_py = sysconfig.get_config_var('CC')
                if cc_py:
                    candidats.append(cc_py.split()[0])
            except Exception:
                pass
            candidats += ['gcc', 'cc', 'clang']
            for nom in candidats:
                chemin = shutil.which(nom)
                if chemin:
                    trouve = chemin
                    break
            _CC_CACHE = trouve
        return _CC_CACHE or None

    def nettoyer(self):
        for srv in list(self.__dict__.get('_serveurs', {}).values()):     # v2.33.4 : ferme les programmes serveurs
            try:
                srv.stdin.close()
                srv.wait(timeout=5)
            except Exception:
                srv.kill()
        self.__dict__.pop('_serveurs', None)
        if self.dossier_c:
            shutil.rmtree(self.dossier_c, ignore_errors=True)
            self.dossier_c = None
        self.binaires = {}

    def _dossier(self):
        if not self.dossier_c:
            self.dossier_c = tempfile.mkdtemp(prefix="kuc_")
        return self.dossier_c

    def _generer(self, nom, params, corps):
        cle = (nom, id(corps), self.opencl)
        if cle not in self.generes:
            try:
                if self.opencl:
                    self.generes[cle] = GenerateurOpenCL(nom, params, corps,
                                                         self.fonctions).generer_sim()
                else:
                    self.generes[cle] = GenerateurC(nom, params, corps, self.fonctions, tours_max=self.tours_max).generer()
            except NonCompilable as e:
                self.generes[cle] = e
        res = self.generes[cle]
        if isinstance(res, NonCompilable):
            raise _Repli(str(res))
        return res

    def _binaire_c(self, nom, code, omp):
        cc = self._compilateur()
        if not cc:
            raise _Repli("aucun compilateur C trouve (gcc, cc, clang)")
        drapeaux = ['-O3', '-ffp-contract=off', '-fno-math-errno', '-w']
        if omp:
            drapeaux.append('-fopenmp')
        if 'pthread.h' in code:
            drapeaux.append('-pthread')
        cle = hashlib.sha256((code + ' '.join(drapeaux)).encode()).hexdigest()[:16]
        if cle in self.binaires:
            return self.binaires[cle], 0.0, omp
        if self.garder_c:
            try:
                with open(f"kernel_{_ident(nom)}.c", 'w') as f:
                    f.write(code)
                self._notice(f"[C] code ecrit dans kernel_{_ident(nom)}.c")
            except OSError as e:
                self._notice(f"[C] impossible d'ecrire kernel_{_ident(nom)}.c : {e.strerror}")
        # v2.33.5 : cache sur disque. Le meme C compile avec le meme compilateur n'est compile qu'UNE fois
        # (la compilation coute ~1,4 s sur un telephone, a chaque lancement d'un jeu sinon).
        # KUC_CACHE=non desactive ; KUC_CACHE=<dossier> change l'endroit.
        cache = self._dossier_cache()
        exe_cache = None
        if cache:
            ident = hashlib.sha256(f"{cc}|{sys.platform}|{struct.calcsize('P')}|{code}|{' '.join(drapeaux)}".encode()).hexdigest()[:24]
            exe_cache = os.path.join(cache, f"{_ident(nom)}_{ident}")
            if os.path.isfile(exe_cache) and os.access(exe_cache, os.X_OK):
                self.binaires[cle] = exe_cache
                return exe_cache, 0.0, omp
        dossier = self._dossier()
        src = os.path.join(dossier, f"{_ident(nom)}_{cle}.c")
        exe = src[:-2]
        with open(src, 'w') as f:
            f.write(code)
        t0 = time.perf_counter()
        r = subprocess.run([cc, *drapeaux, '-o', exe, src, '-lm'],
                           capture_output=True, text=True, timeout=600)
        if r.returncode != 0 and omp:
            self._notice("[C] OpenMP indisponible a la compilation : version 1 coeur")
            return self._binaire_c(nom, code, False)
        if r.returncode != 0:
            premieres = " | ".join((r.stderr or r.stdout).strip().splitlines()[:3])
            quoi = "d'OpenCL" if 'pthread.h' in code else "de C"
            raise ErreurKuc(f"erreur interne du generateur {quoi} (kernel '{nom}') : {premieres}")
        duree = time.perf_counter() - t0
        if exe_cache:
            try:
                tmp = f"{exe_cache}.{os.getpid()}.tmp"
                shutil.copyfile(exe, tmp)
                os.chmod(tmp, 0o755)
                os.replace(tmp, exe_cache)          # atomique : deux programmes en meme temps ne se marchent pas dessus
                exe = exe_cache
            except OSError:
                pass                                 # cache inutilisable : on garde le binaire temporaire
        self.binaires[cle] = exe
        return exe, duree, omp

    @staticmethod
    def _dossier_cache():
        voulu = os.environ.get('KUC_CACHE', '')
        if voulu.lower() in ('non', 'no', '0', 'off'):
            return None
        base = voulu or os.path.join(os.path.expanduser('~'), '.cache', 'kuc')
        try:
            os.makedirs(base, exist_ok=True)
            if not os.access(base, os.W_OK):
                return None
            # menage : on garde au plus 60 programmes (les plus recents)
            fichiers = [os.path.join(base, f) for f in os.listdir(base) if not f.endswith('.tmp')]
            if len(fichiers) > 60:
                fichiers.sort(key=lambda p: os.path.getmtime(p))
                for p in fichiers[:len(fichiers) - 60]:
                    try:
                        os.remove(p)
                    except OSError:
                        pass
            return base
        except OSError:
            return None

    @staticmethod
    def _message_c(kind, x, y, tours=None):
        nom = C_ERREURS[kind]
        trop = "depassement d'entier : {} ne tient pas dans un INT (64 bits signe)"
        if nom == 'add':
            return trop.format(x + y)
        if nom == 'sub':
            return trop.format(x - y)
        if nom == 'mul':
            return trop.format(x * y)
        if nom == 'neg':
            return trop.format(-x)
        if nom == 'abs':
            return trop.format(abs(x))
        if nom == 'div':
            return trop.format(abs(x) // abs(y))
        if nom == 'toint':
            v = struct.unpack('=d', struct.pack('=q', x))[0]
            return trop.format(int(v))
        if nom == 'nonfini':
            v = struct.unpack('=d', struct.pack('=q', x))[0]
            return f"INT({v}) impossible : ce n'est pas un nombre fini"
        if nom == 'etroit':
            if y == 0:
                return f"depassement : {x} ne tient pas dans un INT32 (32 bits signe)"
            return f"depassement : {x} ne tient pas dans un UINT8 (0 a 255)"
        if nom == 'shift':
            return f"decalage invalide : {x} (il faut un nombre entre 0 et 63)"
        if nom == 'shl':
            return trop.format(x << y)
        if nom == 'div0':
            return "division par zero"
        if nom == 'mod0':
            return "modulo par zero"
        if nom == 'dim':
            return f"acces hors limites : indice {x} pour une dimension de taille {y}"
        if nom == 'oob':
            return f"acces hors limites : indice {x} pour un tableau de taille {y}"
        if nom == 'sqrt':
            return "SQRT d'un nombre negatif"
        if nom == 'boucle':
            return message_boucle(tours) if tours else "boucle infinie probable (trop de tours)"
        if nom == 'wdiverge':
            return MSG_WARP_DIVERGENT
        if nom == 'diverge':
            return ("SYNC divergent : certains threads ont termine pendant que "
                    "d'autres attendent a la barriere (deadlock sur un vrai GPU)")
        return "memoire insuffisante pour ce bloc"

    def _lancer_serveur(self, exe, champs, code):
        """v2.33.4 : au lieu de LANCER un programme a chaque LAUNCH (de 20 a 90 ms sur un telephone
        Android, meme pour un programme vide), on le lance UNE fois en mode « serveur » : il lit une
        ligne de parametres sur son entree, fait le calcul, repond « FIN code ». Meme resultat, memes
        erreurs. Renvoie None (on retombe sur l'ancien lancement) si ce n'est pas applicable ou si le
        serveur ne demarre pas. KUC_SERVEUR=non desactive."""
        if os.environ.get('KUC_SERVEUR') == 'non' or 'KUC_SERVEUR' not in code or 'pthread.h' in code:
            return None
        serveurs = self.__dict__.setdefault('_serveurs', {})
        srv = serveurs.get(exe)
        if srv is None or srv.poll() is not None:
            try:
                srv = subprocess.Popen([exe, '--serveur'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       stderr=subprocess.DEVNULL, text=True, bufsize=1, env=_env_programme_c(),
                                       preexec_fn=_limite_memoire_enfant(self.memoire) if self.memoire and os.name == 'posix' else None)
            except OSError:
                return None
            serveurs[exe] = srv
            _SERVEURS_OUVERTS.append(srv)
        try:
            srv.stdin.write("\t".join(champs) + "\n")
            srv.stdin.flush()
        except (BrokenPipeError, OSError, ValueError):
            serveurs.pop(exe, None)
            return None
        sortie = []
        depasse = []
        garde = None
        if self.delai:                          # v2.34.19 : au bout de `delai` secondes on arrete le programme C
            import threading
            def arreter():
                depasse.append(True)
                try:
                    srv.kill()
                except OSError:
                    pass
            garde = threading.Timer(self.delai, arreter)
            garde.daemon = True
            garde.start()
        try:
            while True:
                ligne = srv.stdout.readline()
                if not ligne:
                    break
                if ligne.startswith('FIN '):
                    return _Resultat(int(ligne.split()[1]), ''.join(sortie))
                sortie.append(ligne)
        finally:
            if garde is not None:
                garde.cancel()
        serveurs.pop(exe, None)                 # le serveur s'est arrete (erreur du kernel : code 3, comme avant)
        code_sortie = srv.wait()
        if depasse:
            raise ErreurKuc(message_delai(self.delai))
        return _Resultat(code_sortie, ''.join(sortie))

    def _lancer_c_brut(self, nom, params, args, grille, bloc, gen, parallele):
        """Compile (si besoin), lance le programme C sur une COPIE des donnees.
        Renvoie (tableaux_apres, secondes_compilation, secondes_calcul, omp_utilise).
        Leve ErreurKuc si le kernel s'arrete sur une erreur, _Repli si on ne peut pas."""
        code, sites, infos = gen
        if infos.get('barriere') and bloc > 1024:
            raise _Repli("plus de 1024 threads par bloc avec barriere : trop pour la simulation OpenCL")
        exe, t_comp, omp = self._binaire_c(nom, code, parallele)
        if grille > INT_MAX or bloc > INT_MAX:
            raise _Repli("grille ou bloc trop grand pour le C")
        t_ph0 = time.perf_counter()
        tampon = bytearray()
        partager = self._partage_actif()
        partages = [None] * len(params)            # v2.37.0 : tableau envoye par fichier projete en memoire (rien a copier)
        crees = []
        self._crees_partage = crees
        octets_tab = 0
        try:
            for k, ((p, typ), a) in enumerate(zip(params, args)):
                if not typ.endswith('[]'):
                    tampon += struct.pack('=' + STOCKAGE[typ][1], a)
                else:
                    tc = STOCKAGE[typ[:-2]][1]
                    octets_tab += len(a) * array.array(tc).itemsize
                    if partager and len(a) > 0:
                        r = self._res.get(id(a))
                        if (r is not None and r[0] is a and isinstance(r[1], _Partage)
                                and r[1].typecode == tc and len(r[1]) == len(a)):
                            obj = r[1]                      # deja la : rien a envoyer
                        else:
                            pre = self._emballes.get(id(a))
                            if (pre is not None and pre[0] is a and len(pre[1]) == len(a) and pre[1].typecode == tc):
                                init = pre[1].tobytes()
                            else:
                                init = array.array(tc, a).tobytes()
                            obj = self._nouveau_partage(tc, len(a), init)
                            crees.append(obj)
                        partages[k] = obj
                        chemin_b = obj.chemin.encode()
                        tampon += struct.pack('=q', -len(a)) + struct.pack('=q', len(chemin_b)) + chemin_b
                        continue
                    tampon += struct.pack('=q', len(a))
                    pre = self._emballes.get(id(a))
                    if (pre is not None and pre[0] is a and len(pre[1]) == len(a)
                            and pre[1].typecode == tc):
                        tampon += pre[1].tobytes()           # deja converti (et verifie) par _verifier_arguments
                    else:
                        tampon += array.array(tc, a).tobytes()
        except (OverflowError, struct.error):
            for obj in crees:
                obj.liberer()
            raise _Repli("une valeur ne tient pas dans 64 bits") from None
        if self.memoire and octets_tab > self.memoire * 1024 * 1024:
            # v2.36.4 : controle fait par kuc lui-meme (les donnees seules depassent deja la limite) : ne depend pas du noyau
            # (sur le Tecno de Michel, RLIMIT_DATA ne bloque rien et RLIMIT_AS fait abandonner meme un petit programme)
            for obj in crees:
                obj.liberer()
            raise ErreurKuc(f"les tableaux du LAUNCH ({octets_tab / 1048576:.0f} Mo) depassent la limite de memoire --memoire={self.memoire} Mo "
                            "(monte-la, ou 0 = aucune limite)")
        dossier = self._dossier()
        f_in, f_out = os.path.join(dossier, "in.bin"), os.path.join(dossier, "out.bin")
        t_ph1 = time.perf_counter()
        try:                                       # v2.34.3 : on reecrit le fichier EN PLACE (sans le vider : vider un fichier
            with open(f_in, 'r+b') as f:           # de 850 Ko bloque parfois 60 a 150 ms sur la memoire flash d'un telephone)
                f.write(tampon)
                if f.tell() < os.fstat(f.fileno()).st_size:
                    f.truncate()
        except FileNotFoundError:
            with open(f_in, 'wb') as f:
                f.write(tampon)
        t_ph2 = time.perf_counter()

        def lancer_exe(par):
            if os.environ.get('KUC_SERVEUR') == 'non' and os.path.exists(f_out):
                os.remove(f_out)               # v2.34.3 : avec le serveur, le C reecrit out.bin en place (fin = « FIN » sur le tube)
            (gx, gy, gz), (bx, by, bz) = self.dims
            champs = [f_in, f_out, str(grille), str(bloc), '1' if par else '0',
                      str(bx), str(by), str(bz), str(gx), str(gy), str(gz)]
            r = self._lancer_serveur(exe, champs, code)
            if r is not None:
                return r
            try:
                return subprocess.run([exe, *champs], capture_output=True, text=True, timeout=self.delai or 3600, env=_env_programme_c(),
                                      preexec_fn=_limite_memoire_enfant(self.memoire) if self.memoire and os.name == 'posix' else None)
            except subprocess.TimeoutExpired:
                if self.delai:
                    raise ErreurKuc(message_delai(self.delai)) from None
                raise

        r = lancer_exe(omp)
        if r.returncode == 3 and omp:
            r = lancer_exe(False)      # erreur en parallele : on rejoue dans l'ordre (erreur canonique)
            omp = False
        if r.returncode == 3:
            ligne = next((l for l in r.stdout.splitlines() if l.startswith('ERR ')), None)
            if ligne is None:
                raise ErreurKuc("le programme C s'est arrete sans message")
            _, kind, site, b, t, x, y = ligne.split()
            ligne_src, col = sites[int(site)] if int(site) < len(sites) else (None, None)
            if C_ERREURS[int(kind)] in ('diverge', 'wdiverge'):      # comme l'emulateur : au LAUNCH, ctx = le bloc
                raise ErreurKuc(self._message_c(int(kind), 0, 0, self.tours_max), None, f"bloc {int(b)}", None)
            raise ErreurKuc(self._message_c(int(kind), int(x), int(y), self.tours_max), ligne_src,
                             f"bloc {int(b)}, thread {int(t)}", col)
        if r.returncode != 0:
            raise ErreurKuc(f"le programme C s'est arrete anormalement (code {r.returncode})"
                            + (f" : la limite de memoire --memoire={self.memoire} Mo est peut-etre atteinte (monte-la, ou 0 = aucune limite)" if self.memoire else ""))
        t_ph3 = time.perf_counter()
        t_calc = 0.0
        for l in r.stdout.splitlines():
            if l.startswith('TIME '):
                t_calc = float(l.split()[1])
        with open(f_out, 'rb') as f:
            donnees = f.read()
        sortie, pos = [], 0
        for (p, typ), a, ps in zip(params, args, partages):
            if ps is not None:
                sortie.append(ps)                    # v2.37.0 : le C a deja ecrit le resultat dans le fichier projete
            elif typ.endswith('[]'):
                n = len(a)
                tab = array.array(STOCKAGE[typ[:-2]][1])
                tab.frombytes(donnees[pos:pos + tab.itemsize * n])
                pos += tab.itemsize * n
                sortie.append(tab if self._rendre_tab else tab.tolist())
            else:
                sortie.append(a)
        t_ph4 = time.perf_counter()
        ph = self.phases_c
        ph[0] += t_ph1 - t_ph0
        ph[1] += t_ph2 - t_ph1
        ph[2] += t_ph3 - t_ph2
        ph[3] += t_ph4 - t_ph3
        return sortie, t_comp, t_calc, omp

    @staticmethod
    def _identiques(a, b, tolerance):
        if len(a) != len(b):
            return 0
        for k, (x, y) in enumerate(zip(a, b)):
            if isinstance(x, float) or isinstance(y, float):
                if struct.pack('=d', x) == struct.pack('=d', y):
                    continue
                if tolerance and (x != x and y != y or
                                  abs(x - y) <= 1e-9 * max(1.0, abs(x), abs(y))):
                    continue
                return k + 1
            elif x != y:
                return k + 1
        return 0

    def _lancer_c(self, nom, params, corps, options, args, grille, bloc, pos):
        """Renvoie True si le LAUNCH a ete fait (en C, ou en C + emulateur pour --comparer)."""
        try:
            gen = self._generer(nom, params, corps)
            ids = [id(a) for a in args if isinstance(a, list)]
            if len(ids) != len(set(ids)):
                raise _Repli("le meme tableau est passe deux fois (le C en ferait deux copies)")
            if not self._compilateur():
                raise _Repli("aucun compilateur C trouve (gcc, cc, clang)")
            if not self.comparer:
                copies = [a for a in args]
                self._rendre_tab = self._groupe
                try:
                    tabs, t_comp, t_calc, omp = self._lancer_c_brut(
                        nom, params, copies, grille, bloc, gen, self.omp)
                finally:
                    self._rendre_tab = False
        except _Repli as r:
            self._liberer_crees()
            self._notice(f"[{self.lib}] kernel '{nom}' : emulateur utilise ({r})")
            self._noter_repli(nom, str(r))
            return False
        except ErreurKuc as err:
            self._liberer_crees()
            if err.ligne is None:
                err.ligne, err.col = pos
            raise
        self._crees_partage = []

        tolerance = self.omp and gen[2]['flottant_atomique']
        if not self.comparer:
            for (p, typ), a, nouveau in zip(params, args, tabs):
                if typ.endswith('[]'):
                    if self._groupe:
                        self._res[id(a)] = (a, nouveau)       # v2.34 : reste en binaire jusqu'a la fin de la suite de LAUNCH
                    else:
                        a[:] = nouveau
                        if self._res:                           # v2.37.0 : la liste est la plus recente : l'ancienne copie binaire est perimee
                            ancien = self._res.pop(id(a), None)
                            if ancien is not None:
                                self._liberer_tab(ancien[1])
            self.stats.append(dict(kernel=nom, mode='C' + ('+OpenMP' if omp else ''),
                                   compile=t_comp, calcul=t_calc, threads=grille * bloc))
            if self.temps:
                self._notice(f"[C] {nom} : compilation {t_comp:.3f} s, calcul {t_calc:.6f} s "
                             f"({'OpenMP' if omp else '1 coeur'})")
            return True

        # --comparer : l'emulateur est la reference ; le C doit donner la meme chose
        avant = [list(a) if isinstance(a, list) else a for a in args]
        err_emu = None
        try:
            self._lancer_emulateur(nom, params, corps, options, args, grille, bloc, pos)
        except ErreurKuc as e:
            err_emu = e
        if err_emu is not None and self.opencl:
            # le OpenCL n'a aucune verification : on ne compare que les programmes sans erreur
            self._notice(f"[COMPARER {nom}] erreur vue par l'emulateur seul "
                         f"(le OpenCL n'a pas de verifications a l'execution)")
            raise err_emu
        err_c, apres = None, None
        try:
            apres, t_comp, t_calc, omp = self._lancer_c_brut(
                nom, params, avant, grille, bloc, gen, self.omp)
        except _Repli as r:
            self._notice(f"[COMPARER {nom}] {self.lib} non utilisable ({r}) : emulateur seul")
            if err_emu:
                raise err_emu
            return True
        except ErreurKuc as e:
            err_c = e
            if err_c.ligne is None:
                err_c.ligne, err_c.col = pos

        def diverge(texte):
            err = ErreurKuc(f"DIVERGENCE entre l'emulateur et le {self.lib} (kernel '{nom}') : {texte}",
                             pos[0], 'hote', pos[1])
            return err

        if err_emu is not None:
            if err_emu.message.startswith("course de donnees"):
                self._notice(f"[COMPARER {nom}] erreur vue par l'emulateur seul "
                             f"(le C ne detecte pas les courses)")
                raise err_emu
            if err_c is None:
                raise diverge(f"l'emulateur s'arrete ({err_emu.message}), le C termine sans erreur")
            memes = (err_emu.message, err_emu.ligne, err_emu.col, err_emu.ctx) == \
                    (err_c.message, err_c.ligne, err_c.col, err_c.ctx)
            if not memes:
                raise diverge(f"erreur differente. Emulateur : {err_emu.message} "
                              f"(ligne {err_emu.ligne}, col {err_emu.col}, {err_emu.ctx}). "
                              f"C : {err_c.message} (ligne {err_c.ligne}, col {err_c.col}, "
                              f"{err_c.ctx})")
            self._notice(f"[COMPARER {nom}] meme erreur dans l'emulateur et dans le C")
            raise err_emu
        if err_c is not None:
            raise diverge(f"le {self.lib} s'arrete ({err_c.message}), l'emulateur termine sans erreur")
        total = 0
        for (p, typ), a, c_apres in zip(params, args, apres):
            if typ.endswith('[]'):
                k = self._identiques(a, c_apres, tolerance)
                if k:
                    voulu = a[k - 1] if k <= len(a) else None
                    obtenu = c_apres[k - 1] if k <= len(c_apres) else None
                    raise diverge(f"{p}[{k - 1}] : emulateur {voulu}, {self.lib} {obtenu}")
                total += len(a)
        quoi = "le OpenCL (simule sur le CPU)" if self.opencl else "le C"
        self._notice(f"[COMPARER {nom}] {quoi} donne exactement le meme resultat que l'emulateur "
                     f"({total} valeurs)")
        self.stats.append(dict(kernel=nom, mode='comparer', compile=t_comp, calcul=t_calc,
                               threads=grille * bloc))
        return True

    # ---------- appareil OpenCL reel (v2.17, C2) ----------
    def _lancer_reel(self, nom, params, corps, options, args, grille, bloc, pos):
        """--opencl-reel : l'emulateur calcule (reference, avec ses verifications) ; le meme
        kernel est ensuite lance en .cl sur un vrai appareil OpenCL et compare. Toute
        impossibilite cote appareil est dite clairement et le resultat de l'emulateur reste.
        Renvoie toujours True (le LAUNCH est fait)."""
        seul = self.reel_seul
        etiquette = 'OPENCL-SEUL' if seul else 'OPENCL-REEL'
        if seul:       # v2.19 : pas d'emulateur (trop lent en gros) ; il ne sert que de secours
            avant = args
        else:
            avant = [list(a) if isinstance(a, list) else a for a in args]
            self._lancer_emulateur(nom, params, corps, options, args, grille, bloc, pos)

        def abandon(raison):
            if seul:
                self._lancer_emulateur(nom, params, corps, options, args, grille, bloc, pos)
            self._notice(f"[{etiquette} {nom}] pas lance sur l'appareil : {raison} "
                         f"(resultat de l'emulateur {'utilise' if seul else 'conserve'})")
            return True
        ids = [id(a) for a in args if isinstance(a, list)]
        if len(ids) != len(set(ids)):
            return abandon("le meme tableau est passe deux fois")
        if self.hote_ko:
            return abandon(self.hote_ko)
        try:
            if self.hote_reel is None:
                self.hote_reel = HoteOpenCL()
            self.hote_reel.ouvrir()
            alerte = self.hote_reel.auto_test()
            if alerte and not getattr(self, 'alerte_dite', False):
                self.alerte_dite = True
                self._notice(f"[ATTENTION] {alerte}")
        except ErreurOpenCL as e:
            if str(e).startswith(("aucune bibliotheque", "aucun appareil")):
                self.hote_ko = str(e)
            return abandon(str(e))
        try:
            code, _sites, infos = GenerateurOpenCL(nom, params, corps, self.fonctions).generer()
        except NonCompilable as e:
            return abandon(f"kernel non traduisible en OpenCL : {e}")
        try:
            hote = self.hote_reel
            i = hote.infos
            if infos.get('f64') and not i['fp64']:
                return abandon(f"le kernel utilise FLOAT (double) et l'appareil {hote.nom_appareil()} "
                               f"n'a pas cl_khr_fp64 : utilise FLOAT32")
            if infos.get('atomiques') and not i['atomiques64']:
                return abandon("ATOMIC demande cl_khr_int64_base_atomics, absent de l'appareil")
            (gx, gy, gz), (bx, by, bz) = self.dims
            if bx * by * bz > i['groupe_max']:
                return abandon(f"{bx * by * bz} threads par bloc, l'appareil en accepte "
                               f"{i['groupe_max']} au plus")
            if infos.get('barriere') and bloc > 1024:
                return abandon("plus de 1024 threads par bloc avec barriere")
            opts = '-cl-fp32-correctly-rounded-divide-sqrt' if infos.get('f32') else ''
            try:
                apres, t = hote.lancer(nom, code, opts, params, avant, (gx * bx, gy * by, gz * bz),
                                       (bx, by, bz))
            except ErreurOpenCL as e:
                if opts and 'refuse' in str(e):
                    self._notice(f"[OPENCL-REEL {nom}] l'option {opts} est refusee : on recompile "
                                 f"sans (/ et sqrt en float peuvent differer de 1-2 ulp)")
                    apres, t = hote.lancer(nom, code, '', params, avant, (gx * bx, gy * by, gz * bz),
                                           (bx, by, bz))
                else:
                    raise
        except ErreurOpenCL as e:
            if str(e).startswith(("aucune bibliotheque", "aucun appareil")):
                self.hote_ko = str(e)
            return abandon(str(e))
        if seul:
            for (p, typ), a, b in zip(params, args, apres):
                if typ.endswith('[]'):
                    a[:] = b
            noyau = hote.dernier_noyau
            self._notice(f"[OPENCL-SEUL {nom}] {hote.nom_appareil()} : "
                         + (f"noyau {noyau:.6f} s (mesure par l'appareil), " if noyau is not None
                            else "") + f"total {t:.6f} s (lancement + attente), compilation "
                         f"{hote.dernier_compile:.3f} s, {grille * bloc} threads "
                         f"(aucune verification : pas d'emulateur)")
            self.stats.append(dict(kernel=nom, mode='opencl-seul', compile=hote.dernier_compile,
                                   calcul=noyau if noyau is not None else t, total=t,
                                   threads=grille * bloc))
            return True
        total, proches, ecart = 0, False, 0.0
        for (p, typ), a, b in zip(params, args, apres):
            if not typ.endswith('[]'):
                continue
            total += len(a)
            if len(a) != len(b):
                raise ErreurKuc(f"DIVERGENCE entre l'emulateur et l'appareil OpenCL (kernel '{nom}') : "
                                 f"taille de {p}", pos[0], 'hote', pos[1])
            etroit = typ[:-2] == 'FLOAT32'
            tol = 1e-6 if etroit else 1e-12
            for k, (x, y) in enumerate(zip(a, b)):
                if isinstance(x, float) or isinstance(y, float):
                    if struct.pack('=d', x) == struct.pack('=d', y) or (x != x and y != y):
                        continue
                    d = abs(x - y) / max(1.0, abs(x), abs(y))
                    if d <= tol and x == x and y == y:
                        proches, ecart = True, max(ecart, d)
                        continue
                elif x == y:
                    continue
                raise ErreurKuc(
                    f"DIVERGENCE entre l'emulateur et l'appareil OpenCL {hote.nom_appareil()} "
                    f"(kernel '{nom}') : {p}[{k}] : emulateur {x}, appareil {y}",
                    pos[0], 'hote', pos[1])
        quoi = "exactement le meme resultat" if not proches else \
            f"un resultat proche (ecart relatif max {ecart:.2e}, normal pour un GPU)"
        self._notice(f"[OPENCL-REEL {nom}] l'appareil {hote.nom_appareil()} donne {quoi} que "
                     f"l'emulateur ({total} valeurs, calcul {t:.6f} s"
                     + (f", noyau seul {hote.dernier_noyau:.6f} s)" if hote.dernier_noyau is not None
                        else ")"))
        self.stats.append(dict(kernel=nom, mode='opencl-reel', compile=0.0, calcul=t,
                               threads=grille * bloc))
        return True

    def _ecrire_cl(self, nom, params, corps, dossier='opencl'):
        """--ecrire-opencl : ecrit opencl/<nom>.cl (une fois par kernel)."""
        if nom in self.cl_ecrits:
            return
        self.cl_ecrits.add(nom)
        try:
            texte, _infos = ecrire_opencl_source(nom, params, corps, self.fonctions)
        except NonCompilable as e:
            self._notice(f"[OpenCL] kernel '{nom}' : pas de fichier .cl ({e})")
            return
        try:
            os.makedirs(dossier, exist_ok=True)
            chemin = os.path.join(dossier, f"{_ident(nom)}.cl")
            with open(chemin, 'w', encoding='utf-8') as f:
                f.write(texte)
            self._notice(f"[OpenCL] ecrit : {chemin}")
        except OSError as e:
            self._notice(f"[OpenCL] impossible d'ecrire le fichier .cl pour '{nom}' : {e.strerror}")

    def ecrire_tous_opencl(self):
        """Ecrit le .cl de TOUS les kernels types du programme (lances ou non)."""
        for nom, (params, corps, _options) in list(self.kernels.items()):
            self._ecrire_cl(nom, params, corps)

    @staticmethod
    def _tableaux_ecrits(params, corps):
        """Noms des parametres-tableaux qu'un kernel TYPE peut ecrire (ou None : on ne sait pas,
        donc il faut tout suivre : kernel non type, ou appel d'une FUNC qui pourrait ecrire)."""
        if any(t is None for _n, t in params):
            return None
        ecrits, inconnu = set(), [False]

        def noms(n):
            if isinstance(n, tuple):
                if n and n[0] == 'var':
                    ecrits.add(n[1])
                for x in n:
                    noms(x)
            elif isinstance(n, list):
                for x in n:
                    noms(x)

        def marcher(n):
            if isinstance(n, tuple):
                if n and n[0] == 'fcall':
                    inconnu[0] = True
                elif n and n[0] == 'call' and n[1] not in (
                        'ZEROS', 'RANGE', 'LEN', 'MIN', 'MAX', 'ABS', 'SQRT', 'INT', 'FLOAT',
                        'FLOAT32', 'INT32', 'UINT8'):
                    inconnu[0] = True
                elif n and n[0] == 'assign' and isinstance(n[1], tuple) and n[1][0] == 'idx':
                    noms(n[1][1])
                elif n and n[0] == 'atomic':
                    noms(n[2][1])
                for x in n:
                    marcher(x)
            elif isinstance(n, list):
                for x in n:
                    marcher(x)

        marcher(corps)
        return None if inconnu[0] else ecrits

    def _lancer_emulateur(self, nom, params, corps, options, args, grille, bloc, pos):
        if self._res:
            self._vider_residents()
        self.verifier = self.courses and ('unsafe' not in options)
        self.suivis = {}
        self.acces = {}
        noms = [p for p, _typ in params]
        ecrits = self._tableaux_ecrits(params, corps) if self.verifier else None
        ids_ecrits = {id(a) for p, a in zip(noms, args)
                      if isinstance(a, list) and (ecrits is None or p in ecrits)}
        for p, a in zip(noms, args):
            # un tableau que le kernel ne fait que LIRE ne peut pas etre en course : on ne le suit pas
            # (beaucoup moins de memoire et de temps sur les gros tableaux)
            if isinstance(a, list) and id(a) in ids_ecrits:
                self.suivis.setdefault(id(a), p)

        try:
            (gx, gy, gz), (bx, by, bz) = self.dims
            avec_dims = self._utilise_dims(corps)
            rapide = self._rapide_bloc(corps)      # None si SYNC / WARP_xxx : generateurs
            gen = self._gen_bloc(corps) if (rapide is None and Interprete.chemin_rapide) else None
            sans_warp = rapide is None and not self._a_warp(corps)    # v2.16 : planificateur leger
            self._fin = time.monotonic() + self.delai if self.delai else 0.0
            for b in range(grille):
                if self._fin and time.monotonic() > self._fin:        # v2.34.19 : --delai
                    raise ErreurKuc(message_delai(self.delai))
                partage = {}
                threads = []
                if avec_dims:
                    fixes = {'gridDim.x': gx, 'gridDim.y': gy, 'gridDim.z': gz,
                             'blockDim.x': bx, 'blockDim.y': by, 'blockDim.z': bz,
                             'blockIdx.x': b % gx, 'blockIdx.y': (b // gx) % gy,
                             'blockIdx.z': b // (gx * gy)}
                for t in range(bloc):
                    if self._fin and not t & 15 and time.monotonic() > self._fin:     # v2.34.19 : --delai
                        raise ErreurKuc(message_delai(self.delai))
                    env = dict(zip(noms, args))  # les tableaux sont passes par reference
                    env.update(threadIdx=t, blockIdx=b, blockDim=bloc, gridDim=grille,
                               __ctx__=f"bloc {b}, thread {t}")
                    if avec_dims:
                        env.update(fixes)
                        env['threadIdx.x'] = t % bx
                        env['threadIdx.y'] = (t // bx) % by
                        env['threadIdx.z'] = t // (bx * by)
                    if rapide is not None:
                        # pas de barriere : chaque thread va jusqu'au bout, dans l'ordre 0, 1, 2...
                        self.courant = (b, t)
                        self.epoque = 0
                        rapide(env, partage)
                    else:
                        threads.append(gen(env, partage) if gen is not None
                                       else self.exec_bloc(corps, env, partage))
                try:
                    if rapide is None:
                        self.executer_bloc_de_threads(threads, b, pos, sans_warp)
                    else:
                        self.courant = None
                finally:
                    # la memoire partagee meurt avec son bloc : on oublie ses acces
                    ids = {id(v) for v in partage.values()}
                    for sid in ids:
                        self.suivis.pop(sid, None)
                    for sid in ids:
                        self.acces.pop(sid, None)
        finally:
            self.courant = None
            self.suivis = {}
            self.acces = {}

    def _dimensions(self, e, quoi):
        """Evalue une dimension de LAUNCH : un entier, ou (x, y) / (x, y, z). Rend (x, y, z)."""
        if isinstance(e, tuple) and e[0] == 'tuple':
            valeurs = [self.eval(x, self.globals) for x in e[1]]
            if len(valeurs) > 3:
                raise ErreurKuc(f"{quoi} : au plus 3 dimensions (x, y, z), comme CUDA")
        else:
            valeurs = [self.eval(e, self.globals)]
        for v in valeurs:
            if not isinstance(v, int) or v < 1:
                raise ErreurKuc(f"{quoi} invalide : {v} (entier >= 1 attendu)")
        return tuple(valeurs + [1] * (3 - len(valeurs)))

    @staticmethod
    def _utilise_dims(noeud):
        """Le kernel mentionne-t-il threadIdx.x, blockDim.y... ?"""
        if isinstance(noeud, tuple):
            if len(noeud) >= 2 and noeud[0] == 'var' and noeud[1] in DIMS_NOMS:
                return True
            return any(Interprete._utilise_dims(x) for x in noeud)
        if isinstance(noeud, list):
            return any(Interprete._utilise_dims(x) for x in noeud)
        return False

    def _verifier_arguments(self, nom, params, args):
        """Kernel type : controle les arguments du LAUNCH et convertit INT -> FLOAT
        la ou le parametre est FLOAT ou FLOAT[] (les tableaux sont convertis EN PLACE)."""
        vus = {}
        sortie = []
        self._emballes = {}
        for (p, typ), a in zip(params, args):
            if typ is None:
                sortie.append(a)
                continue
            debut = f"le parametre '{p}' du kernel '{nom}' attend {typ}"
            if typ.endswith('[]'):
                if not isinstance(a, list):
                    raise ErreurKuc(f"{debut}, recu {_decrire(a)} ({a})")
                if vus.get(id(a), typ) != typ:
                    raise ErreurKuc(f"le meme tableau est passe comme {vus[id(a)]} et comme "
                                     f"{typ} : choisis un seul type")
                vus[id(a)] = typ
                base = typ[:-2]
                if self._res:                                # v2.34 : tableau garde en binaire par le LAUNCH precedent
                    r = self._res.get(id(a))
                    if r is not None and r[0] is a:
                        if r[1].typecode == STOCKAGE[base][1]:
                            self._emballes[id(a)] = (a, r[1])
                            sortie.append(a)
                            continue
                        self._vider_un(a)
                # v2.20 : chemin rapide (en C, sans boucle Python) quand tout est correct ;
                # au moindre doute on retombe sur la boucle lente, qui dit PRECISEMENT quelle
                # case est mauvaise (messages inchanges).
                entiers = (base == 'INT' or base in BORNES_ETROITES)
                if entiers:
                    # v2.32.2 : un True/False n'est pas un INT (test de type), puis UNE seule passe en C pour la plage
                    # et la conversion : array() refuse une valeur hors plage (OverflowError : 0..255 pour UINT8,
                    # 32 bits pour INT32, 64 bits pour INT). Le tableau binaire obtenu est garde pour l'envoi au C.
                    types = set(map(type, a))
                    rapide = types <= {int}
                    if rapide:
                        try:
                            emballe = array.array(STOCKAGE[base][1], a)
                            self._emballes[id(a)] = (a, emballe)
                        except (TypeError, OverflowError):
                            rapide = False
                else:
                    types = set(map(type, a))
                    rapide = types <= {int, float}
                if not rapide:
                    for k, x in enumerate(a):
                        bon = (type(x) is int) if entiers else (type(x) in (int, float))
                        if not bon:
                            raise ErreurKuc(f"{debut}, mais {p}[{k}] vaut {x} ({_decrire(x)})")
                        if base in BORNES_ETROITES and not BORNES_ETROITES[base][0] <= x <= BORNES_ETROITES[base][1]:
                            raise ErreurKuc(f"{debut}, mais {p}[{k}] vaut {x} : hors de la plage "
                                             f"de {base} ({BORNES_ETROITES[base][0]} a {BORNES_ETROITES[base][1]})")
                if base == 'FLOAT':
                    if types != {float}:
                        a[:] = map(float, a)
                elif base == 'FLOAT32':
                    if types == {float}:
                        a[:] = _array_f('f', a).tolist()          # (float)x : meme arrondi que f32
                    elif types == {int} and -16777216 <= min(a) and max(a) <= 16777216:
                        a[:] = map(float, a)                      # entiers exacts en simple precision
                    elif types:
                        a[:] = [f32_de(x) for x in a]
                sortie.append(a)
            else:
                if isinstance(a, list):
                    raise ErreurKuc(f"{debut}, recu un tableau")
                if typ in ('INT', 'INT32', 'UINT8'):
                    if type(a) is not int:
                        raise ErreurKuc(f"{debut}, recu {_decrire(a)} ({a})")
                    if typ in BORNES_ETROITES and not BORNES_ETROITES[typ][0] <= a <= BORNES_ETROITES[typ][1]:
                        raise ErreurKuc(f"{debut}, recu {a} : hors de la plage de {typ} "
                                         f"({BORNES_ETROITES[typ][0]} a {BORNES_ETROITES[typ][1]})")
                    sortie.append(a)
                elif typ == 'FLOAT32':
                    sortie.append(f32_de(a))
                else:
                    sortie.append(float(a))
        return sortie

    def _bloc_sync_seul(self, threads, num_bloc, pos):
        """v2.16 (E3) : le planificateur pour un kernel SANS WARP_xxx : les threads ne cedent qu'a
        un SYNC. Meme ordre que le planificateur general (0, 1, 2... jusqu'au prochain SYNC,
        puis la barriere), sans la comptabilite des warps."""
        vivants = list(range(len(threads)))
        n = len(vivants)
        epoque_bloc = 0
        courant = self.courant
        while True:
            self.epoque = epoque_bloc << 20
            restants = []
            for t in vivants:
                self.courant = (num_bloc, t)
                try:
                    threads[t].send(None)
                    restants.append(t)
                except StopIteration:
                    pass
            self.courant = None
            if not restants:
                return
            if len(restants) < n:
                raise ErreurKuc(
                    "SYNC divergent : certains threads ont termine pendant que "
                    "d'autres attendent a la barriere (deadlock sur un vrai GPU)",
                    pos[0], f"bloc {num_bloc}", pos[1])
            vivants = restants
            epoque_bloc += 1

    @staticmethod
    def _a_warp(noeud):
        """Vrai si l'arbre contient un WARP_xxx."""
        if isinstance(noeud, tuple):
            if noeud and noeud[0] == 'warp' and len(noeud) >= 2:
                return True
            return any(Interprete._a_warp(x) for x in noeud)
        if isinstance(noeud, list):
            return any(Interprete._a_warp(x) for x in noeud)
        return False

    def executer_bloc_de_threads(self, threads, num_bloc, pos, sans_warp=False):
        """
        Chaque thread est un generateur : il 'cede' la main a un SYNC (barriere du bloc entier)
        ou a un WARP_xxx (barriere de SON warp : 32 threads consecutifs).
        Tour apres tour : tous les threads qui peuvent avancer le font, dans l'ordre 0, 1, 2...,
        jusqu'a leur prochaine barriere ; puis chaque warp dont toutes les voies sont au meme
        WARP_xxx fait son echange et repart ; quand plus personne ne peut avancer, si tous les
        threads vivants sont a un SYNC le bloc repart (une barriere de plus), sinon c'est une
        divergence (deadlock sur un vrai GPU).
        'epoque' d'un thread = barrieres du bloc franchies, puis barrieres de son warp : c'est
        elle qui dit si deux acces sont separes par une barriere.
        """
        if sans_warp:
            return self._bloc_sync_seul(threads, num_bloc, pos)
        n = len(threads)
        etat = ['run'] * n            # 'run' | 'sync' | demande de warp (tuple) | 'fini'
        envoi = [None] * n
        nb_warps = (n + WARP - 1) // WARP
        epoque_warp = [0] * nb_warps
        epoque_bloc = 0
        divergence = ErreurKuc(MSG_WARP_DIVERGENT, pos[0], f"bloc {num_bloc}", pos[1])
        while True:
            for t in range(n):
                if etat[t] != 'run':
                    continue
                self.courant = (num_bloc, t)
                self.epoque = (epoque_bloc << 20) | epoque_warp[t // WARP]
                try:
                    demande = threads[t].send(envoi[t])
                    envoi[t] = None
                    etat[t] = 'sync' if demande is None else demande
                except StopIteration:
                    etat[t] = 'fini'
            self.courant = None
            avance = False
            for w in range(nb_warps):
                voies = range(w * WARP, min(n, (w + 1) * WARP))
                if not all(isinstance(etat[t], tuple) for t in voies):
                    continue
                premier = etat[voies[0]]
                for t in voies:
                    if etat[t][1] != premier[1] or etat[t][3] != premier[3]:
                        raise divergence
                recus = self._echange_un_warp([(t, etat[t]) for t in voies], num_bloc)
                for t in voies:
                    envoi[t] = recus[t]
                    etat[t] = 'run'
                epoque_warp[w] += 1
                avance = True
            if avance:
                continue
            vivants = [t for t in range(n) if etat[t] != 'fini']
            if not vivants:
                return
            if all(etat[t] == 'sync' for t in vivants):
                if len(vivants) < n:
                    raise ErreurKuc(
                        "SYNC divergent : certains threads ont termine pendant que "
                        "d'autres attendent a la barriere (deadlock sur un vrai GPU)",
                        pos[0], f"bloc {num_bloc}", pos[1])
                for t in vivants:
                    etat[t] = 'run'
                epoque_bloc += 1
                continue
            raise divergence

    # ---------- fonctions de warp : echange entre les voies d'UN warp ----------
    def _echange_un_warp(self, demandes, num_bloc):
        """demandes = [(thread, ('warp', op, [valeurs], pos))...] pour les voies d'un warp
        (32 threads consecutifs, le dernier warp du bloc peut etre plus court) ;
        renvoie {thread: valeur recue}. SUM/MIN/MAX/ANY/ALL/BALLOT : une valeur par warp,
        calculee dans l'ordre des voies 0, 1, 2... (donc pareil en C et en OpenCL) ;
        SHFL* : la valeur d'une autre voie, ou la sienne si cette voie n'existe pas."""
        voies = [t for t, _d in demandes]
        _, op, _v, wpos = demandes[0][1]
        recus = {}
        vals = [d[2][0] for _t, d in demandes]
        if op in ('WARP_SUM', 'WARP_MIN', 'WARP_MAX', 'WARP_ANY', 'WARP_ALL', 'WARP_BALLOT'):
            if op == 'WARP_SUM':
                r = vals[0]
                for k in range(1, len(vals)):
                    r = r + vals[k]
                    if isinstance(r, int) and not (INT_MIN <= r <= INT_MAX):
                        raise ErreurKuc(
                            f"depassement d'entier : {r} ne tient pas dans un INT "
                            f"(64 bits signe)", wpos[0], f"bloc {num_bloc}, thread {voies[k]}",
                            wpos[1])
            elif op in ('WARP_MIN', 'WARP_MAX'):
                r = vals[0]
                for v in vals[1:]:
                    if (v < r) if op == 'WARP_MIN' else (v > r):
                        r = v
            elif op == 'WARP_ANY':
                r = 1 if any(v != 0 for v in vals) else 0
            elif op == 'WARP_ALL':
                r = 1 if all(v != 0 for v in vals) else 0
            else:
                r = sum(1 << k for k, v in enumerate(vals) if v != 0)
            for t in voies:
                recus[t] = r
        else:
            for k, (t, d) in enumerate(demandes):
                arg = d[2][1]
                if not isinstance(arg, int):
                    raise ErreurKuc(f"{op} : le 2e argument doit etre un entier", wpos[0],
                                     f"bloc {num_bloc}, thread {t}", wpos[1])
                src = {'WARP_SHFL': arg, 'WARP_SHFL_DOWN': k + arg,
                       'WARP_SHFL_UP': k - arg, 'WARP_SHFL_XOR': k ^ arg}[op]
                recus[t] = vals[src] if 0 <= src < len(vals) else vals[k]
        return recus

    # ---------- detecteur de courses de donnees ----------
    @staticmethod
    def _concurrents(b_avant, t_avant, e_avant, b_maintenant, t_maintenant, e_maintenant):
        """Deux acces sont ordonnes seulement s'ils sont dans le meme bloc ET separes soit par
        un SYNC (toujours), soit, s'ils sont dans le meme warp, par un WARP_xxx de ce warp.
        L'epoque d'un thread = (nombre de SYNC franchis) * 2**20 + (nombre de WARP_xxx franchis
        par son warp)."""
        if b_avant != b_maintenant:
            return True
        if (e_avant >> 20) != (e_maintenant >> 20):
            return (e_avant >> 20) > (e_maintenant >> 20)
        return not (t_avant // WARP == t_maintenant // WARP and e_avant < e_maintenant)

    def _course(self, nom, i, action1, qui1, action2, qui2, pos, raison=None):
        meme_bloc = qui1[0] == qui2[0]
        if raison is None:
            raison = ("aucun SYNC entre les deux" if meme_bloc
                      else "des blocs differents ne peuvent pas se synchroniser")
        raise ErreurKuc(
            f"course de donnees sur {nom}[{i}] : {action1} par bloc {qui1[0]}, "
            f"thread {qui1[1]} / {action2} par bloc {qui2[0]}, thread {qui2[1]} ({raison})",
            pos[0], f"bloc {qui2[0]}, thread {qui2[1]}", pos[1])

    @staticmethod
    def _lecteurs(lec):
        """Les lecteurs d'une case : None, un seul (b, t, epoque) ou un dict {(b, t): epoque}."""
        if lec is None:
            return ()
        if type(lec) is tuple:
            return (((lec[0], lec[1]), lec[2]),)
        return list(lec.items())

    def _acces(self, tableau, i, ecriture, pos):
        if self.courant is None or not self.verifier:
            return
        nom = self.suivis.get(id(tableau))
        if nom is None:
            return
        b, t = self.courant
        e = self.epoque
        par = self.acces.get(id(tableau))
        if par is None:
            par = self.acces[id(tableau)] = {}
        fiche = par.get(i)
        if fiche is None:                       # case jamais vue : rien a comparer
            par[i] = [(b, t, e), None, None] if ecriture else [None, (b, t, e), None]
            return
        ecrivain, lecteurs, atomiques = fiche

        if ecrivain is not None:
            b2, t2, e2 = ecrivain
            if (b2, t2) != (b, t) and self._concurrents(b2, t2, e2, b, t, e):
                self._course(nom, i, "ecrit", (b2, t2), "ecrit" if ecriture else "lu",
                             (b, t), pos)

        if atomiques:
            for ((ba, ta), op_a), ea in atomiques.items():
                if (ba, ta) != (b, t) and self._concurrents(ba, ta, ea, b, t, e):
                    self._course(nom, i, f"ATOMIC_{op_a}", (ba, ta),
                                 "ecrit" if ecriture else "lu", (b, t), pos,
                                 "un acces simple et un ATOMIC sur la meme case "
                                 "doivent etre separes par un SYNC")

        if ecriture:
            for (b2, t2), e2 in self._lecteurs(lecteurs):
                if (b2, t2) != (b, t) and self._concurrents(b2, t2, e2, b, t, e):
                    self._course(nom, i, "lu", (b2, t2), "ecrit", (b, t), pos)
            fiche[0] = (b, t, e)
            fiche[1] = None
            fiche[2] = None
        elif lecteurs is None:
            fiche[1] = (b, t, e)
        elif type(lecteurs) is tuple:
            if (lecteurs[0], lecteurs[1]) == (b, t):
                fiche[1] = (b, t, e)
            else:
                fiche[1] = {(lecteurs[0], lecteurs[1]): lecteurs[2], (b, t): e}
        else:
            lecteurs[(b, t)] = e

    def _acces_atomique(self, tableau, i, op, pos):
        """ATOMIC_ADD / MIN / MAX : l'ordre ne change pas le resultat, donc deux threads
        peuvent combiner dans la meme case. Mais ils ne doivent croiser ni un acces
        simple ni un ATOMIC d'un autre type sur cette case, sans SYNC entre eux."""
        if self.courant is None or not self.verifier:
            return
        nom = self.suivis.get(id(tableau))
        if nom is None:
            return
        b, t = self.courant
        e = self.epoque
        par = self.acces.get(id(tableau))
        if par is None:
            par = self.acces[id(tableau)] = {}
        fiche = par.get(i)
        if fiche is None:
            fiche = par[i] = [None, None, None]
        ecrivain, lecteurs, atomiques = fiche
        action = f"ATOMIC_{op}"

        if ecrivain is not None:
            bw, tw, ew = ecrivain
            if (bw, tw) != (b, t) and self._concurrents(bw, tw, ew, b, t, e):
                self._course(nom, i, "ecrit", (bw, tw), action, (b, t), pos)

        for (bl, tl), el in self._lecteurs(lecteurs):
            if (bl, tl) != (b, t) and self._concurrents(bl, tl, el, b, t, e):
                self._course(nom, i, "lu", (bl, tl), action, (b, t), pos)

        if atomiques is None:
            atomiques = fiche[2] = {}
        for ((ba, ta), op_a), ea in atomiques.items():
            if op_a != op and (ba, ta) != (b, t) and self._concurrents(ba, ta, ea, b, t, e):
                self._course(nom, i, f"ATOMIC_{op_a}", (ba, ta), action, (b, t), pos,
                             "ATOMIC_ADD, ATOMIC_MIN et ATOMIC_MAX ne se combinent "
                             "pas dans n'importe quel ordre")

        # cle = (thread, type) : un thread qui fait ADD puis MIN garde les deux traces
        atomiques[((b, t), op)] = e

    # ---------- instructions (generateurs, pour pouvoir faire SYNC) ----------
    def exec_bloc(self, instrs, env, partage):
        if partage is None and len(instrs) > 1 and self.mode_c:
            i, n = 0, len(instrs)
            while i < n:
                s = instrs[i]
                if s[0] == 'launch' and i + 1 < n and instrs[i + 1][0] == 'launch' and self._groupe_possible():
                    j = i
                    while j < n and instrs[j][0] == 'launch':
                        j += 1
                    self._suite_de_launch(instrs[i:j])        # v2.34 : le programme principal n'a pas d'autre instruction entre eux
                    i = j
                else:
                    yield from self.exec_instr(s, env, partage)
                    i += 1
            return
        for s in instrs:
            yield from self.exec_instr(s, env, partage)

    def exec_instr(self, s, env, partage):
        genre = s[0]
        pos = s[-1]
        tr = self._suivre_cible is not None and self.courant == self._suivre_cible       # v2.33.11 : thread suivi
        if tr and self._pas is not None:
            self._pas_avant(s, env)
            tr = self._suivre_cible is not None and self.courant == self._suivre_cible
        avant = self._suivi_avant(s, env) if tr else None
        try:
            if genre == 'assign':
                valeur = self.eval(s[2], env)
                cible = s[1]
                if cible[0] == 'var':
                    env[cible[1]] = valeur
                else:
                    tableau = self.eval(cible[1], env)
                    i = self.indice(tableau, self.eval(cible[2], env))
                    self._acces(tableau, i, True, cible[3])
                    tableau[i] = valeur

            elif genre == 'launch':
                self.lancer(s)

            elif genre == 'atomic':
                if partage is None:
                    raise ErreurKuc(f"ATOMIC_{s[1]} n'existe que dans un kernel")
                valeur = self.eval(s[3], env)
                cible = s[2]
                tableau = self.eval(cible[1], env)
                i = self.indice(tableau, self.eval(cible[2], env))
                self._acces_atomique(tableau, i, s[1], cible[3])
                if s[1] == 'ADD':
                    tableau[i] = entier(tableau[i] + valeur)
                    if len(s) == 6 and not -2**31 <= tableau[i] <= 2**31 - 1:    # INT32 (v2.28)
                        raise ErreurKuc(f"depassement : {tableau[i]} ne tient pas dans un INT32 (32 bits signe)")
                elif s[1] == 'MIN':
                    tableau[i] = min(tableau[i], valeur)
                else:
                    tableau[i] = max(tableau[i], valeur)

            elif genre == 'print':
                valeur = self.eval(s[1], env)
                if env['__ctx__'] == 'hote':
                    self.out(valeur)
                else:
                    self.out(f"  [{env['__ctx__']}] {valeur}")

            elif genre == 'return':
                if '__fn__' not in env:
                    raise ErreurKuc("RETURN n'existe que dans une FUNC")
                raise _Retour(self.eval(s[1], env))

            elif genre == 'sync':
                if partage is None:
                    raise ErreurKuc("SYNC en dehors d'un kernel")
                yield  # barriere : on rend la main au planificateur

            elif genre == 'warp':
                if partage is None:
                    raise ErreurKuc(f"{s[2]} n'existe que dans un kernel")
                valeurs = [self.eval(a, env) for a in s[3]]
                env[s[1]] = yield ('warp', s[2], valeurs, pos)     # barriere + echange du warp

            elif genre == 'shared':
                if partage is None:
                    raise ErreurKuc("SHARED n'existe que dans un kernel")
                taille = self.eval(s[2], env)
                if not isinstance(taille, int) or taille < 1:
                    raise ErreurKuc(f"taille SHARED invalide : {taille}")
                if s[1] not in partage:
                    tableau = [0.0 if s[3] in ('FLOAT', 'FLOAT32') else 0] * taille
                    partage[s[1]] = tableau
                    self.suivis[id(tableau)] = s[1]
                env[s[1]] = partage[s[1]]

            elif genre == 'if':
                if tr:
                    self._suivi_condition('IF', s, env)
                if self.eval(s[1], env) != 0:
                    yield from self.exec_bloc(s[2], env, partage)
                else:
                    yield from self.exec_bloc(s[3], env, partage)

            elif genre == 'while':
                compteur = 0
                while True:
                    if tr:
                        self._suivi_condition('WHILE', s, env, compteur + 1)
                    if self.eval(s[1], env) == 0:
                        break
                    compteur += 1
                    if self.tours_max and compteur > self.tours_max:
                        raise ErreurKuc(message_boucle(self.tours_max))
                    if self._fin and not compteur & 1023 and time.monotonic() > self._fin:
                        raise ErreurKuc(message_delai(self.delai))
                    yield from self.exec_bloc(s[2], env, partage)

            else:
                raise ErreurKuc(f"instruction inconnue : {genre}")
            if tr and genre not in ('if', 'while'):
                self._suivi_apres(s, env, avant)

        except ErreurKuc as err:
            if err.ligne is None:
                err.ligne, err.col = pos
                err.ctx = env.get('__ctx__')
            raise
        except (TypeError, ValueError):
            raise ErreurKuc(_msg_types(None), pos[0], env.get('__ctx__'), pos[1]) from None

    # ---------- suivre UN thread (v2.33.11) ----------
    _suivre_cible = None       # (bloc, thread) pendant le LAUNCH suivi, sinon None
    suivre = None              # (nom du kernel ou None, bloc, thread) demande par --suivre
    source_lignes = ()         # le texte du programme, pour montrer chaque ligne
    SUIVRE_MAX = 300           # nombre maximal de lignes de suivi par LAUNCH

    # ---------- pas a pas (v2.34.13) ----------
    _pas = None

    AIDE_PAS = ("  Entree (ou n)  : executer la ligne montree, puis s'arreter a la suivante\n"
                "  v              : voir les variables de ce thread\n"
                "  p expression   : calculer une expression (p total   p a[2]   p i * 2)\n"
                "  b 12           : point d'arret a la ligne 12 (d 12 l'enleve)   l : lister le code et les points\n"
                "  c              : continuer jusqu'au prochain point d'arret (ou la fin)\n"
                "  q              : quitter le pas-a-pas (le programme continue normalement)\n"
                "  h              : cette aide")

    def _pas_lire(self, invite):
        lire = self.lecteur_pas or input
        try:
            return lire(invite)
        except (EOFError, KeyboardInterrupt):
            return 'c'

    def _pas_debut(self, nom, b_s, t_s):
        pts = set()
        premiers = {}
        for t in lexer('\n'.join(self.source_lignes)):
            premiers.setdefault(t[2], t[1])
        total = len(self.source_lignes)
        for p in self.points:
            q = p
            while q <= total and premiers.get(q) in (None, 'END', 'ELSE'):
                if premiers.get(q) == 'END' and not self.source_lignes[q - 1][:1].isspace():
                    q = total + 1          # fin du kernel : plus rien a executer apres
                    break
                q += 1
            if q > total or premiers.get(q) in ('KERNEL', 'FUNC'):
                q = total + 1
            if q > total:
                self.out(f"[PAS-A-PAS] ligne {p} : aucune instruction a partir de cette ligne, point d'arret ignore")
            else:
                if q != p:
                    self.out(f"[PAS-A-PAS] ligne {p} n'est pas une instruction (END, ELSE, vide...) : point d'arret mis a la ligne {q}")
                pts.add(q)
        self.points = tuple(sorted(pts))
        self._pas = {'mode': 'continue' if self.points else 'pas', 'points': set(self.points)}
        self.SUIVRE_MAX = 10 ** 9
        self.out(f"[PAS-A-PAS] thread {t_s}, bloc {b_s}, kernel '{nom}'. Tape h pour l'aide, Entree pour avancer.")
        if self.points:
            self.out(f"[PAS-A-PAS] points d'arret : lignes {', '.join(str(p) for p in sorted(self.points))} (le thread tourne jusqu'au premier)")

    def _pas_texte(self, ligne):
        return self.source_lignes[ligne - 1].strip() if 0 < ligne <= len(self.source_lignes) else ''

    @staticmethod
    def _pas_valeur(v, max_=16):
        """Une valeur lisible : nombre, ou tableau montre en entier s'il est court."""
        try:
            if isinstance(v, (list, tuple)) or (hasattr(v, '__len__') and hasattr(v, '__getitem__') and not isinstance(v, (str, bytes))):
                v = list(v)
                corps = ', '.join(Interprete._suivi_forme(x) for x in v[:max_])
                return f"[{corps}{', ...' if len(v) > max_ else ''}]  ({len(v)} cases)"
        except TypeError:
            pass
        return Interprete._suivi_forme(v)

    def _pas_variables(self, env):
        vus = []
        if self._suivre_cible is not None:
            vus.append(f"(bloc {self._suivre_cible[0]}, thread {self._suivre_cible[1]})")
        for k in sorted(env, key=str):
            n = str(k)
            if n.startswith('__') or '.' in n or n in ('threadIdx', 'blockIdx', 'blockDim', 'gridDim', 'warpSize', 'laneIdx', 'warpIdx'):
                continue
            vus.append(f"{n} = {self._pas_valeur(env[k])}")
        return vus

    def _pas_avant(self, s, env):
        p = self._pas
        if s[0] == 'assign' and s[1][0] == 'var' and str(s[1][1]).startswith('__'):
            return                                  # fabrique par KuC (BREAK, FOR) : pas une ligne du programme
        ligne = s[-1][0]
        if p['mode'] == 'continue':
            if ligne not in p['points']:
                return
            p['mode'] = 'pas'
            self.out(f"[POINT D'ARRET] ligne {ligne}")
        self.out(f"--> ligne {ligne:>3} | {self._pas_texte(ligne)}")
        while True:
            cmd = self._pas_lire("pas> ").strip()
            mot, _, arg = cmd.partition(' ')
            arg = arg.strip()
            if cmd == '' or mot in ('n', 's'):
                return
            if mot == 'c':
                p['mode'] = 'continue'
                self.out("[PAS-A-PAS] je continue" + (f" jusqu'au point d'arret (lignes {', '.join(str(x) for x in sorted(p['points']))})"
                                                      if p['points'] else " jusqu'a la fin du thread"))
                return
            if mot == 'q':
                self._pas = None
                self._suivre_cible = None
                self.out("[PAS-A-PAS] termine : le programme continue normalement.")
                return
            if mot == 'v':
                for t in self._pas_variables(env) or ["(aucune variable)"]:
                    self.out("   " + t)
            elif mot == 'p' and arg:
                try:
                    noeud = Parser(lexer("PRINT " + arg + "\n")).programme()[0]
                    self.out(f"   {arg} = {self._pas_valeur(self.eval(noeud[1], env))}")
                except ErreurKuc as e:
                    self.out(f"   {e.message}")
                except Exception as e:                          # une expression qui echoue ne doit pas tuer le programme
                    self.out(f"   impossible de calculer '{arg}' : {e}")
            elif mot in ('b', 'd') and arg.isdigit():
                (p['points'].add if mot == 'b' else p['points'].discard)(int(arg))
                self.out(f"   points d'arret : {', '.join(str(x) for x in sorted(p['points'])) or '(aucun)'}")
            elif mot == 'l':
                for n in range(max(1, ligne - 4), min(len(self.source_lignes), ligne + 4) + 1):
                    marque = '-->' if n == ligne else ('(*)' if n in p['points'] else '   ')
                    self.out(f"   {marque} {n:>3} | {self.source_lignes[n - 1]}")
            elif mot in ('h', '?'):
                self.out(self.AIDE_PAS)
            else:
                self.out("   commande inconnue (h = aide)")

    def _suivi_ecrire(self, pos, resultat):
        self._suivi_n += 1
        if self._pas is not None and self._pas['mode'] == 'continue':
            return
        if self._suivi_n > self.SUIVRE_MAX:
            return
        ligne = pos[0]
        texte = self.source_lignes[ligne - 1].strip() if 0 < ligne <= len(self.source_lignes) else ''
        if len(texte) > 44:
            texte = texte[:43] + '…'
        self.out(f"  ligne {ligne:>3} | {texte:<44} | {resultat}")
        if self._suivi_n == self.SUIVRE_MAX:
            self.out(f"  ... {self.SUIVRE_MAX} lignes de suivi : la suite est coupee (le programme continue normalement).")

    @staticmethod
    def _suivi_forme(v):
        if isinstance(v, float):
            return f"{v:.6g}"
        if isinstance(v, list):
            return f"tableau de {len(v)}"
        return str(v)

    def _suivi_valeurs(self, e, env):
        """Les valeurs lues par une expression : variables (i=5) et cases de tableaux (a[5]=5)."""
        vus = {}

        def marche(x):
            if isinstance(x, list):
                for y in x:
                    marche(y)
                return
            if not isinstance(x, tuple) or not x:
                return
            if x[0] == 'var' and len(x) >= 2 and isinstance(x[1], str):
                nom = x[1]
                if not nom.startswith('__') and nom in env and not isinstance(env[nom], list):
                    vus.setdefault(nom, self._suivi_forme(env[nom]))
                return
            if x[0] == 'idx' and isinstance(x[1], tuple) and x[1][0] == 'var':
                base = x[1][1]
                idx = x[2]
                nom = base
                if base.startswith('__loc_'):                  # LOCAL : on montre l'indice ecrit par l'utilisateur
                    nom = base[6:]
                    try:
                        idx = idx[3][1]
                    except Exception:
                        idx = None
                try:
                    if idx is not None and base in env:
                        i = self.eval(idx, env)                        # l'indice que l'utilisateur a ecrit
                        vus.setdefault(f"{nom}[{i}]", self._suivi_forme(env[base][self.eval(x[2], env)]))
                except Exception:
                    pass
                if idx is not None:
                    marche(idx)
                return
            for y in x[1:]:
                if isinstance(y, (tuple, list)):
                    marche(y)

        marche(e)
        return ', '.join(f"{k}={v}" for k, v in vus.items())

    def _suivi_avant(self, s, env):
        """Avant l'instruction : l'ancienne valeur de ce qu'elle va changer, et les valeurs qu'elle lit."""
        try:
            quoi = self._suivi_valeurs(s[2] if s[0] == 'assign' else s[3] if s[0] == 'atomic' else None, env) \
                if s[0] in ('assign', 'atomic') else ''
        except Exception:
            quoi = ''
        try:
            if s[0] == 'assign':
                cible = s[1]
                if cible[0] == 'var':
                    return (env.get(cible[1], None), quoi)
                tableau = self.eval(cible[1], env)
                ecrit = cible[2][3][1] if cible[1][0] == 'var' and cible[1][1].startswith('__loc_') else cible[2]
                q2 = self._suivi_valeurs(ecrit, env)
                vus = list(dict.fromkeys(x for x in (quoi + ', ' + q2).split(', ') if x))      # v2.34 : sans doublons
                return (tableau[self.eval(cible[2], env)], ', '.join(vus))
            if s[0] == 'atomic':
                cible = s[2]
                return (self.eval(cible[1], env)[self.eval(cible[2], env)], quoi)
        except Exception:
            return (None, quoi)
        return (None, quoi)

    def _suivi_apres(self, s, env, avant):
        g, pos = s[0], s[-1]
        f = self._suivi_forme
        ancien, quoi = avant if isinstance(avant, tuple) else (None, '')
        try:
            if g == 'assign':
                cible = s[1]
                if cible[0] == 'var':
                    if cible[1].startswith('__'):
                        return
                    nouveau = env[cible[1]]
                    txt = f"{cible[1]} = {f(nouveau)}" + (f"   (avant : {f(ancien)})" if ancien is not None and ancien != nouveau else "")
                else:
                    tableau = self.eval(cible[1], env)
                    nom = cible[1][1] if cible[1][0] == 'var' else '?'
                    idx = cible[2]
                    if nom.startswith('__loc_'):
                        nom, idx = nom[6:], idx[3][1]
                    i = self.eval(idx, env)
                    case = tableau[self.eval(cible[2], env)]
                    txt = f"{nom}[{i}] = {f(case)}" + (f"   (avant : {f(ancien)})" if ancien is not None and ancien != case else "")
                self._suivi_ecrire(pos, txt + (f"      [je lis : {quoi}]" if quoi else ""))
            elif g == 'atomic':
                cible = s[2]
                tableau = self.eval(cible[1], env)
                i = self.eval(cible[2], env)
                nom = cible[1][1] if cible[1][0] == 'var' else '?'
                self._suivi_ecrire(pos, f"ATOMIC_{s[1]} : {nom}[{i}] = {f(tableau[i])}   (avant : {f(ancien)})" + (f"      [je lis : {quoi}]" if quoi else ""))
            elif g == 'sync':
                self._suivi_ecrire(pos, "SYNC : j'attends que tous les threads du bloc soient arrives")
            elif g == 'print':
                self._suivi_ecrire(pos, "PRINT")
            elif g == 'shared':
                self._suivi_ecrire(pos, f"tableau {s[1][6:] if s[1].startswith('__loc_') else s[1]} pret ({'LOCAL' if s[1].startswith('__loc_') else 'SHARED'})")
            elif g == 'warp':
                self._suivi_ecrire(pos, f"{s[1]} = {f(env.get(s[1]))}   ({s[2]})")
        except Exception:
            pass

    def _suivi_condition(self, mot, s, env, tour=None):
        try:
            v = self.eval(s[1], env)
            quoi = self._suivi_valeurs(s[1], env)
            res = "vrai" if v != 0 else "faux"
            if mot == 'WHILE':
                res = f"tour {tour} : {res}" if v != 0 else f"{res} : je sors de la boucle apres {tour - 1} tour(s)"
            else:
                res = f"{res} : " + ("j'entre dans le bloc" if v != 0 else "je saute le bloc (ou je prends ELSE)")
            self._suivi_ecrire(s[-1], f"{mot} {res}" + (f"      [je lis : {quoi}]" if quoi else ""))
        except Exception:
            pass

    # ---------- expressions ----------
    def indice(self, tableau, i):
        if not isinstance(tableau, list):
            raise ErreurKuc("on ne peut indexer qu'un tableau")
        if isinstance(i, float) and i.is_integer():
            i = int(i)
        if not isinstance(i, int):
            raise ErreurKuc(f"indice non entier : {i}")
        if i < 0 or i >= len(tableau):
            raise ErreurKuc(
                f"acces hors limites : indice {i} pour un tableau de taille {len(tableau)}")
        return i

    def eval(self, e, env):
        """Evalue une expression ; une erreur sans position recoit celle du
        noeud le plus precis (la colonne du '/' fautif, du 'a[i]' hors limites...)."""
        try:
            return self._eval(e, env)
        except ErreurKuc as err:
            if err.ligne is None and e[0] in POS_TYPES:
                err.ligne, err.col = e[-1]
                err.ctx = env.get('__ctx__')
            raise
        except (TypeError, ValueError):
            if e[0] in POS_TYPES:
                raise ErreurKuc(_msg_types(e), e[-1][0], env.get('__ctx__'), e[-1][1]) from None
            raise

    def _eval(self, e, env):
        genre = e[0]

        if genre == 'num':
            return e[1]

        if genre == 'var':
            if e[1] in env:
                return env[e[1]]
            raise ErreurKuc(f"variable inconnue '{e[1]}'" + suggestion(e[1], list(env)))

        if genre == 'list':
            return [self.eval(x, env) for x in e[1]]

        if genre == 'str':
            return e[1]

        if genre == 'cat':               # a ; b : colles sans espace
            return "".join(x if isinstance(x, str) else str(x)
                           for x in (self.eval(e[1], env), self.eval(e[2], env)))

        if genre == 'fmt':               # PRINT a, "texte", b : valeurs separees par un espace
            return " ".join(x if isinstance(x, str) else str(x)
                            for x in (self.eval(it, env) for it in e[1]))

        if genre == 'idx':
            tableau = self.eval(e[1], env)
            i = self.indice(tableau, self.eval(e[2], env))
            self._acces(tableau, i, False, e[3])
            return tableau[i]

        if genre == 'chk':
            v = self.eval(e[1], env)
            if isinstance(v, float) and v.is_integer():
                v = int(v)
            if not isinstance(v, int):
                raise ErreurKuc(f"indice non entier : {v}")
            if v < 0 or v >= e[2]:
                raise ErreurKuc(f"acces hors limites : indice {v} pour une dimension de taille {e[2]}")
            return v

        if genre == 'un':
            v = self.eval(e[2], env)
            if e[1] == '-':
                return entier(-v)
            if e[1] == '~':
                if type(v) is not int:
                    raise ErreurKuc("~ n'accepte qu'un INT (entier)")
                return ~v
            return 0 if v != 0 else 1  # not

        if genre == 'bin':
            op = e[1]
            if op == 'and':
                return 1 if (self.eval(e[2], env) != 0 and self.eval(e[3], env) != 0) else 0
            if op == 'or':
                return 1 if (self.eval(e[2], env) != 0 or self.eval(e[3], env) != 0) else 0
            g = self.eval(e[2], env)
            d = self.eval(e[3], env)
            if op in ('+', '*') and (type(g) is list or type(d) is list):
                raise ErreurKuc(f"un tableau ne s'utilise pas avec « {op} » : Python le repeterait ou le collerait. "
                                f"Pour calculer sur chaque case, ecris x[i] {op} ... dans une boucle ou un kernel")
            if op == '+':
                return entier(g + d)
            if op == '-':
                return entier(g - d)
            if op == '*':
                if isinstance(g, str) or isinstance(d, str):
                    return repeter_texte(g, d)
                return entier(g * d)
            if op == '/':
                return entier(div_c(g, d))
            if op == '%':
                return mod_c(g, d)
            if op in OPS_BITS:
                return op_bits(op, g, d)
            if op == '==':
                return int(g == d)
            if op == '!=':
                return int(g != d)
            if op == '<':
                return int(g < d)
            if op == '>':
                return int(g > d)
            if op == '<=':
                return int(g <= d)
            if op == '>=':
                return int(g >= d)
            raise ErreurKuc(f"operateur inconnu '{op}'")

        if genre == 'fcall' or (genre == 'call' and e[1] in self.fonctions):
            args = [self.eval(a, env) for a in e[2]]
            return self._appeler_fonction(e[1], args, env, verifie=(genre == 'fcall'))

        if genre == 'call':
            args = [self.eval(a, env) for a in e[2]]
            return self.appel(e[1], args)

        raise ErreurKuc(f"expression inconnue : {genre}")

    # ======================================================================
    # v2.13 : CHEMIN RAPIDE. Les instructions de l'hote et des kernels sans SYNC ni WARP_xxx
    # sont compilees UNE fois en fermetures Python (au lieu de re-parcourir l'arbre a chaque
    # thread). Regle de securite : des qu'une fermeture rencontre quoi que ce soit d'inhabituel
    # (erreur, indice flottant, FUNC...), l'instruction est rejouee par l'ancien chemin lent
    # (exec_instr) qui donne EXACTEMENT les memes messages, lignes et colonnes d'erreur.
    # ======================================================================
    chemin_rapide = True            # False : tout par l'ancien chemin (pour comparer, dans les tests)
    _BUILTINS_PURS = frozenset({'ZEROS', 'RANGE', 'LEN', 'MIN', 'MAX', 'ABS', 'SQRT', 'INT',
                                'FLOAT', 'FLOAT32', *BORNES_ETROITES})

    @staticmethod
    def _a_barriere(noeud):
        """Vrai si l'arbre contient un SYNC ou un WARP_xxx (qui rendent la main : chemin lent)."""
        if isinstance(noeud, tuple):
            if noeud and noeud[0] in ('sync', 'warp') and len(noeud) >= 2:
                return True
            return any(Interprete._a_barriere(x) for x in noeud)
        if isinstance(noeud, list):
            return any(Interprete._a_barriere(x) for x in noeud)
        return False

    def _rapide_instr(self, s):
        """Fermeture f(env, partage) pour UNE instruction, ou None (SYNC/WARP dedans)."""
        if not Interprete.chemin_rapide:
            return None
        cle = (id(s), len(self.fonctions))
        if cle not in self._cache_rapide:
            self._cache_rapide[cle] = None if self._a_barriere(s) else self._c_instr(s)
        return self._cache_rapide[cle]

    def _rapide_bloc(self, instrs):
        if not Interprete.chemin_rapide:
            return None
        cle = (id(instrs), len(self.fonctions))
        if cle not in self._cache_rapide:
            self._cache_rapide[cle] = None if self._a_barriere(instrs) else self._c_bloc(instrs)
        return self._cache_rapide[cle]

    # ---------- v2.15 (E2) : kernels avec SYNC / WARP_xxx ----------
    def _ev(self, f, expr, s, env):
        """Evalue expr avec la fermeture f ; au moindre pepin, a l'ancienne (memes erreurs)."""
        if f is None:
            return self._eval_lent(expr, s, env)
        try:
            return f(env)
        except ErreurKuc as err:
            if err.ligne is not None:
                raise
        except Exception:
            pass
        return self._eval_lent(expr, s, env)

    def _gen_bloc(self, instrs):
        """Comme exec_bloc, mais en generateur COMPILE : les instructions sans barriere passent
        par les fermetures rapides, seuls SYNC / WARP_xxx et les IF / WHILE qui en contiennent
        sont des generateurs. Rend g(env, partage) -> generateur."""
        cle = (id(instrs), len(self.fonctions), 'gen')
        deja = self._cache_rapide.get(cle)
        if deja is not None:
            return deja
        moi = self
        etapes = []
        for s in instrs:
            g = s[0]
            if not self._a_barriere(s):
                etapes.append((0, self._c_instr(s), s, None, None))
            elif g == 'sync':
                etapes.append((1, None, s, None, None))
            elif g == 'warp':
                etapes.append((2, [self._c_expr(a) for a in s[3]], s, None, None))
            elif g == 'if':
                etapes.append((3, self._c_expr(s[1]), s, self._gen_bloc(s[2]),
                               self._gen_bloc(s[3])))
            elif g == 'while':
                etapes.append((4, self._c_expr(s[1]), s, self._gen_bloc(s[2]), None))
            else:
                etapes.append((5, None, s, None, None))

        def gen(env, partage):
            for kind, f, s, a, b in etapes:
                if kind == 0:
                    f(env, partage)
                elif kind == 3:
                    if moi._ev(f, s[1], s, env) != 0:
                        yield from a(env, partage)
                    else:
                        yield from b(env, partage)
                elif kind == 4:
                    compteur = 0
                    while moi._ev(f, s[1], s, env) != 0:
                        compteur += 1
                        if moi.tours_max and compteur > moi.tours_max:
                            raise ErreurKuc(message_boucle(moi.tours_max),
                                             s[-1][0], env.get('__ctx__'), s[-1][1])
                        if moi._fin and not compteur & 1023 and time.monotonic() > moi._fin:
                            raise ErreurKuc(message_delai(moi.delai), s[-1][0], env.get('__ctx__'), s[-1][1])
                        yield from a(env, partage)
                elif kind == 1 and partage is not None:
                    yield
                elif kind == 2 and partage is not None:
                    valeurs = [moi._ev(fa, x, s, env) for fa, x in zip(f, s[3])]
                    env[s[1]] = yield ('warp', s[2], valeurs, s[-1])
                else:
                    yield from moi.exec_instr(s, env, partage)
        self._cache_rapide[cle] = gen
        return gen

    def _lent(self, s):
        """Fermeture qui execute l'instruction par l'ancien chemin (sans jamais rendre la main)."""
        exec_instr = self.exec_instr

        def run(env, partage):
            for _ in exec_instr(s, env, partage):
                pass
        return run

    def _eval_lent(self, expr, s, env):
        """Evalue une expression a l'ancienne, avec les erreurs que donnerait exec_instr."""
        pos = s[-1]
        try:
            return self.eval(expr, env)
        except ErreurKuc as err:
            if err.ligne is None:
                err.ligne, err.col = pos
                err.ctx = env.get('__ctx__')
            raise
        except (TypeError, ValueError):
            raise ErreurKuc(_msg_types(None), pos[0], env.get('__ctx__'), pos[1]) from None

    def _c_bloc(self, instrs):
        fs = [self._c_instr(x) for x in instrs]
        if '_K' in self.__dict__ and any(self._a_launch(x) for x in instrs):
            moi = self                      # v2.36.2 : un bloc du programme principal avec des LAUNCH : les tableaux restent en binaire a travers les instructions qui n'y touchent pas

            def run_hote(env, partage):
                if partage is not None or moi._groupe or not moi._groupe_possible():
                    for f in fs:
                        f(env, partage)
                    return
                i, n = 0, len(fs)
                while i < n:
                    j = moi._suite_possible(instrs, i)
                    if j is not None:
                        moi._suite_de_launch(instrs[i:j])
                        i = j
                    else:
                        fs[i](env, partage)
                        i += 1
            return run_hote
        if len(fs) == 1:
            return fs[0]
        if len(fs) == 2:
            f0, f1 = fs

            def run2(env, partage):
                f0(env, partage)
                f1(env, partage)
            return run2

        def run(env, partage):
            for f in fs:
                f(env, partage)
        return run

    def _c_instr(self, s):
        g = s[0]
        lent = self._lent(s)
        if g == 'assign':
            fv = self._c_expr(s[2])
            cible = s[1]
            if fv is None:
                return lent
            if cible[0] == 'var':
                nom = cible[1]

                def run(env, partage):            # v2.16 : l'affectation la plus courante, sans appel de plus
                    try:
                        env[nom] = fv(env)
                    except _Retour:
                        raise
                    except ErreurKuc as err:
                        if err.ligne is not None:
                            raise
                        lent(env, partage)
                    except Exception:
                        lent(env, partage)
                return run
            else:
                ft, fi, cpos = self._c_expr(cible[1]), self._c_expr(cible[2]), cible[3]
                if ft is None or fi is None:
                    return lent
                moi = self

                def run(env, partage):
                    try:
                        v = fv(env)
                        t = ft(env)
                        i = fi(env)
                        if type(t) is not list or type(i) is not int or i < 0 or i >= len(t):
                            raise _Lent
                        if id(t) in moi.suivis and moi.courant is not None:
                            moi._acces(t, i, True, cpos)
                        t[i] = v
                    except _Retour:
                        raise
                    except ErreurKuc as err:
                        if err.ligne is not None:
                            raise
                        lent(env, partage)
                    except Exception:
                        lent(env, partage)
                return run
        elif g == 'print':
            fv = self._c_expr(s[1])
            if fv is None:
                return lent
            moi = self

            def fast(env, partage):
                v = fv(env)
                if env['__ctx__'] == 'hote':
                    moi.out(v)
                else:
                    moi.out(f"  [{env['__ctx__']}] {v}")
        elif g == 'if':
            fc = self._c_expr(s[1])
            tb, eb = self._c_bloc(s[2]), self._c_bloc(s[3])
            moi = self

            def run_if(env, partage):
                try:
                    v = fc(env)
                except ErreurKuc as err:
                    if err.ligne is not None:
                        raise
                    v = moi._eval_lent(s[1], s, env)
                except Exception:
                    v = moi._eval_lent(s[1], s, env)
                if v != 0:
                    tb(env, partage)
                else:
                    eb(env, partage)
            if fc is None:
                def run_if(env, partage):          # noqa: F811
                    if moi._eval_lent(s[1], s, env) != 0:
                        tb(env, partage)
                    else:
                        eb(env, partage)
            return run_if
        elif g == 'while':
            fc = self._c_expr(s[1])
            corps = self._c_bloc(s[2])
            moi = self
            pos = s[-1]

            def run_while(env, partage):
                compteur = 0
                while True:
                    if fc is None:
                        v = moi._eval_lent(s[1], s, env)
                    else:
                        try:
                            v = fc(env)
                        except ErreurKuc as err:
                            if err.ligne is not None:
                                raise
                            v = moi._eval_lent(s[1], s, env)
                        except Exception:
                            v = moi._eval_lent(s[1], s, env)
                    if v == 0:
                        return
                    compteur += 1
                    if self.tours_max and compteur > self.tours_max:
                        raise ErreurKuc(message_boucle(self.tours_max),
                                         pos[0], env.get('__ctx__'), pos[1])
                    if self._fin and not compteur & 1023 and time.monotonic() > self._fin:
                        raise ErreurKuc(message_delai(self.delai), pos[0], env.get('__ctx__'), pos[1])
                    corps(env, partage)
            return run_while
        elif g == 'return':
            fv = self._c_expr(s[1])
            if fv is None:
                return lent

            def fast(env, partage):
                if '__fn__' not in env:
                    raise _Lent
                raise _Retour(fv(env))
        else:
            return lent                      # atomic, shared... : ancien chemin

        def run(env, partage):
            try:
                fast(env, partage)
            except _Retour:
                raise
            except ErreurKuc as err:
                if err.ligne is not None:
                    raise
                lent(env, partage)
            except Exception:
                lent(env, partage)
        return run

    def _c_expr(self, e):
        """Fermeture f(env) -> valeur, ou None (FUNC, genre inconnu...). Toute anomalie leve
        une exception : l'instruction est alors rejouee par le chemin lent."""
        g = e[0]
        moi = self
        if g == 'num':
            v = e[1]
            return lambda env: v
        if g == 'var':
            nom = e[1]
            return lambda env: env[nom]
        if g == 'list':
            fs = [self._c_expr(x) for x in e[1]]
            if any(f is None for f in fs):
                return None
            return lambda env: [f(env) for f in fs]
        if g == 'idx':
            ft, fi, pos = self._c_expr(e[1]), self._c_expr(e[2]), e[3]
            if ft is None or fi is None:
                return None
            kt = 'var' if e[1][0] == 'var' else 'f'
            ki = 'var' if e[2][0] == 'var' else 'f'
            if kt == 'var' or ki == 'var':
                return _fabrique_idx(kt, ki)(e[1][1] if kt == 'var' else ft,
                                             e[2][1] if ki == 'var' else fi, moi, pos)

            def idx(env):
                t = ft(env)
                i = fi(env)
                if type(t) is not list or type(i) is not int or i < 0 or i >= len(t):
                    raise _Lent
                if id(t) in moi.suivis and moi.courant is not None:
                    moi._acces(t, i, False, pos)
                return t[i]
            return idx
        if g == 'chk':
            fv, n = self._c_expr(e[1]), e[2]
            if fv is None:
                return None

            def chk(env):
                v = fv(env)
                if type(v) is not int or v < 0 or v >= n:
                    raise _Lent
                return v
            return chk
        if g == 'un':
            fv = self._c_expr(e[2])
            if fv is None:
                return None
            if e[1] == '-':
                def neg(env):
                    r = -fv(env)
                    if type(r) is int and (r > INT_MAX or r < INT_MIN):
                        raise _Lent
                    return r
                return neg
            if e[1] == '~':
                def inv(env):
                    v = fv(env)
                    if type(v) is not int:
                        raise _Lent
                    return ~v
                return inv
            return lambda env: 0 if fv(env) != 0 else 1
        if g == 'bin':
            op = e[1]
            fa, fb = self._c_expr(e[2]), self._c_expr(e[3])
            if fa is None or fb is None:
                return None
            sa, sb = e[2], e[3]
            if (sa[0] in ('var', 'num') and sb[0] in ('var', 'num')
                    and not (sa[0] == 'num' and sb[0] == 'num')):
                mk = _fabrique_bin(op, sa[0], sb[0])
                if mk is not None:
                    return mk(sa[1], sb[1])
            if op == 'and':
                return lambda env: 1 if (fa(env) != 0 and fb(env) != 0) else 0
            if op == 'or':
                return lambda env: 1 if (fa(env) != 0 or fb(env) != 0) else 0
            if op == '+':
                def add(env):
                    a_, b_ = fa(env), fb(env)
                    if type(a_) is list or type(b_) is list:
                        raise _Lent            # tableau + tableau : l'ancien chemin donne l'erreur claire
                    r = a_ + b_
                    if type(r) is int and (r > INT_MAX or r < INT_MIN):
                        raise _Lent
                    return r
                return add
            if op == '-':
                def sub(env):
                    r = fa(env) - fb(env)
                    if type(r) is int and (r > INT_MAX or r < INT_MIN):
                        raise _Lent
                    return r
                return sub
            if op == '*':
                def mul(env):
                    a_, b_ = fa(env), fb(env)
                    if type(a_) is str or type(b_) is str or type(a_) is list or type(b_) is list:
                        raise _Lent            # texte * n, tableau * n : l'ancien chemin donne les memes erreurs
                    r = a_ * b_
                    if type(r) is int and (r > INT_MAX or r < INT_MIN):
                        raise _Lent
                    return r
                return mul
            if op == '/':
                def div(env):
                    a = fa(env)
                    b = fb(env)
                    if type(a) is int and type(b) is int and a >= 0 and b > 0:
                        return a // b              # cas courant : pas de signe a gerer
                    r = div_c(a, b)
                    if type(r) is int and (r > INT_MAX or r < INT_MIN):
                        raise _Lent
                    return r
                return div
            if op == '%':
                def mod(env):
                    a = fa(env)
                    b = fb(env)
                    if type(a) is int and type(b) is int and a >= 0 and b > 0:
                        return a % b
                    return mod_c(a, b)
                return mod
            if op in ('&', '|', '^'):
                def bit(env):
                    a = fa(env)
                    b = fb(env)
                    if type(a) is not int or type(b) is not int:
                        raise _Lent
                    return a & b if op == '&' else (a | b if op == '|' else a ^ b)
                return bit
            if op in ('<<', '>>'):
                gauche = op == '<<'

                def dec(env):
                    a = fa(env)
                    b = fb(env)
                    if type(a) is not int or type(b) is not int or b < 0 or b > 63:
                        raise _Lent
                    r = a << b if gauche else a >> b
                    if r > INT_MAX or r < INT_MIN:
                        raise _Lent
                    return r
                return dec
            if op == '==':
                return lambda env: 1 if fa(env) == fb(env) else 0
            if op == '!=':
                return lambda env: 1 if fa(env) != fb(env) else 0
            if op == '<':
                return lambda env: 1 if fa(env) < fb(env) else 0
            if op == '>':
                return lambda env: 1 if fa(env) > fb(env) else 0
            if op == '<=':
                return lambda env: 1 if fa(env) <= fb(env) else 0
            if op == '>=':
                return lambda env: 1 if fa(env) >= fb(env) else 0
            return None
        if g == 'fcall' or (g == 'call' and e[1] in self.fonctions):
            nom, verifie = e[1], (g == 'fcall')
            fs = [self._c_expr(a) for a in e[2]]
            if any(f is None for f in fs):
                return None
            return lambda env: moi._appeler_fonction(nom, [f(env) for f in fs], env, verifie=verifie)
        if g == 'call' and e[1] in self._BUILTINS_PURS and e[1] not in self.fonctions:
            nom = e[1]
            fs = [self._c_expr(a) for a in e[2]]
            if any(f is None for f in fs):
                return None
            if nom == 'LEN' and len(fs) == 1:
                f0 = fs[0]

                def longueur(env):
                    v = f0(env)
                    if type(v) is not list:
                        raise _Lent
                    return len(v)
                return longueur
            if nom in ('MIN', 'MAX') and len(fs) == 2:
                f0, f1 = fs
                if nom == 'MIN':
                    return lambda env: min(f0(env), f1(env))
                return lambda env: max(f0(env), f1(env))
            return lambda env: moi.appel(nom, [f(env) for f in fs])
        return None

    @staticmethod
    def _verifier_tableau_fonction(nom, pn, pt, a):
        """Appel non verifie statiquement (hote, kernel sans types) : chaque case du tableau
        doit avoir le type du parametre (la FUNC lit ensuite sans re-verifier)."""
        base = pt[:-2]
        for k, x in enumerate(a):
            if base in BORNES_ETROITES:
                bon = type(x) is int and BORNES_ETROITES[base][0] <= x <= BORNES_ETROITES[base][1]
            elif base == 'INT':
                bon = type(x) is int
            elif base == 'FLOAT':
                bon = type(x) is float
            else:   # FLOAT32 : un float deja arrondi en simple precision
                bon = type(x) is float and (x != x or f32(x) == x)
            if not bon:
                plus = {'FLOAT': " (ecris 2.0 et non 2, ou FLOAT(...))", 'INT': " (INT(...) tronque)"}
                raise ErreurKuc(f"la fonction {nom} : '{pn}' est un {pt}, mais {pn}[{k}] vaut "
                                 f"{x} ({_decrire(x)}){plus.get(base, '')}")

    def _appeler_fonction(self, nom, args, env, verifie=False):
        if nom not in self.fonctions:
            raise ErreurKuc(message_fonction_inconnue(nom, self.fonctions))
        params, _ret, corps = self.fonctions[nom]
        if len(args) != len(params):
            raise ErreurKuc(f"la fonction {nom} attend {len(params)} argument(s), "
                             f"{len(args)} recu(s)")
        local = {'__ctx__': env.get('__ctx__'), '__fn__': nom}
        for (pn, pt), a in zip(params, args):
            if pt.endswith('[]'):
                if not isinstance(a, list):
                    raise ErreurKuc(f"la fonction {nom} : '{pn}' est un {pt}, on a recu "
                                     f"{_decrire(a)} ({a})")
                if not verifie:
                    self._verifier_tableau_fonction(nom, pn, pt, a)
                local[pn] = a          # par reference : le detecteur de courses suit le tableau
                continue
            if isinstance(a, list):
                raise ErreurKuc(f"la fonction {nom} : '{pn}' est un {pt}, on a recu un tableau")
            if pt == 'INT':
                if type(a) is not int:
                    raise ErreurKuc(f"la fonction {nom} : '{pn}' est un INT, on a recu {a} "
                                     f"({_decrire(a)}) ; utilise INT(...) pour tronquer")
                local[pn] = a
            elif pt == 'FLOAT32':
                local[pn] = f32_de(a)
            else:
                local[pn] = float(a)
        try:
            rapide = self._rapide_bloc(corps)
            if rapide is not None:
                rapide(local, None)
            else:
                for _ in self.exec_bloc(corps, local, None):
                    pass
        except _Retour as r:
            return r.valeur
        raise ErreurKuc(f"la fonction {nom} n'a rendu aucune valeur")

    def appel(self, nom, args):
        def exiger(n):
            if len(args) != n:
                raise ErreurKuc(f"{nom} attend {n} argument(s), {len(args)} recu(s)")

        if nom in FICHIERS_HOTE:
            return _fichier_appel(nom, args, exiger)
        if nom == 'ZEROS':
            exiger(1)
            if not isinstance(args[0], int) or args[0] < 0:
                raise ErreurKuc("ZEROS attend un entier >= 0")
            return [0] * args[0]
        if nom == 'COPIE':           # b = COPIE(a) : un VRAI double du tableau (b = a ne copie pas : meme tableau)
            exiger(1)
            if not isinstance(args[0], list):
                raise ErreurKuc("COPIE attend un tableau : b = COPIE(a)")
            return list(args[0])
        if nom == 'RANGE':
            if len(args) == 1:
                return list(range(args[0]))
            exiger(2)
            return list(range(args[0], args[1]))
        if nom == 'FIXE':             # v2.33.7 : FIXE(x, 2) : le nombre x ecrit avec 2 decimales (texte), arrondi au plus proche
            exiger(2)
            x, d = args
            if isinstance(x, (str, list)) or isinstance(d, (str, list, float)) or isinstance(x, bool):
                raise ErreurKuc("FIXE attend un nombre puis un nombre de decimales entier : FIXE(3.14159, 2)")
            if not 0 <= d <= 15:
                raise ErreurKuc(f"FIXE : le nombre de decimales doit etre entre 0 et 15 (recu {d})")
            if isinstance(x, int):
                return str(x) + (("." + "0" * d) if d else "")
            if x != x or x in (float('inf'), float('-inf')):
                return str(x)
            import decimal
            t = str(decimal.Decimal(x).quantize(decimal.Decimal(1).scaleb(-d), rounding=decimal.ROUND_HALF_UP,
                                                context=decimal.Context(prec=400)))
            if t.startswith('-') and not any(c in '123456789' for c in t):
                t = t[1:]                 # -0.00 s'ecrit 0.00
            return t
        if nom == 'CAR':              # CAR(" .:-=+*#%@", i) : le i-eme caractere d'un texte (a partir de 0)
            exiger(2)
            if not isinstance(args[0], str) or isinstance(args[1], (str, list)) or not isinstance(args[1], int):
                raise ErreurKuc("CAR attend un texte puis un entier : CAR(\" .:#\", 2)")
            if not args[0]:
                raise ErreurKuc("CAR : le texte est vide (il n'a aucun caractere) : verifie qu'il a ete rempli avant")
            if not 0 <= args[1] < len(args[0]):
                raise ErreurKuc(f"CAR : l'indice {args[1]} est hors du texte (il a {len(args[0])} caracteres, de 0 a "
                                f"{len(args[0]) - 1})")
            return args[0][args[1]]
        if nom == 'LEN':
            exiger(1)
            if not isinstance(args[0], list):
                raise ErreurKuc("LEN attend un tableau")
            return len(args[0])
        if nom == 'MIN':
            exiger(2)
            return min(args)
        if nom == 'MAX':
            exiger(2)
            return max(args)
        if nom == 'ABS':
            exiger(1)
            return entier(abs(args[0]))
        if nom == 'SQRT':
            exiger(1)
            if args[0] < 0:
                raise ErreurKuc("SQRT d'un nombre negatif")
            return math.sqrt(args[0])
        if nom == 'INT':
            exiger(1)
            v = args[0]
            if isinstance(v, list):
                raise ErreurKuc("INT attend un nombre, pas un tableau")
            if isinstance(v, float):
                if v != v or v in (math.inf, -math.inf):
                    raise ErreurKuc(f"INT({v}) impossible : ce n'est pas un nombre fini")
                v = int(v)  # troncature vers zero, comme en C
            return entier(v)
        if nom == 'FLOAT':
            exiger(1)
            if isinstance(args[0], list):
                raise ErreurKuc("FLOAT attend un nombre, pas un tableau")
            return float(args[0])
        if nom == 'FLOAT32':
            exiger(1)
            if isinstance(args[0], list):
                raise ErreurKuc("FLOAT32 attend un nombre, pas un tableau")
            return f32_de(args[0])
        if nom in BORNES_ETROITES:
            exiger(1)
            v = args[0]
            if isinstance(v, list):
                raise ErreurKuc(f"{nom} attend un nombre, pas un tableau")
            if isinstance(v, float):
                if v != v or v in (math.inf, -math.inf):
                    raise ErreurKuc(f"INT({v}) impossible : ce n'est pas un nombre fini")
                v = int(v)
            bas, haut = BORNES_ETROITES[nom]
            if not bas <= v <= haut:
                raise ErreurKuc(f"depassement : {v} ne tient pas dans un INT32 (32 bits signe)"
                                 if nom == 'INT32' else
                                 f"depassement : {v} ne tient pas dans un UINT8 (0 a 255)")
            return v
        raise ErreurKuc(message_fonction_inconnue(nom, self.fonctions))


# ======================================================================
# 3d. HOTE OPENCL REEL (v2.17, C2)  --  lance le .cl sur un VRAI appareil, en ctypes pur
# ======================================================================
# Aucune installation : on charge libOpenCL.so (celle du telephone / du PC) avec ctypes.
# L'emulateur reste la reference ; l'appareil est compare a lui (--opencl-reel).
class ErreurOpenCL(Exception):
    """Un probleme cote OpenCL (pas de bibliotheque, pas d'appareil, compilation refusee...)."""


_CL_CODES = {0: 'CL_SUCCESS', -1: 'CL_DEVICE_NOT_FOUND', -2: 'CL_DEVICE_NOT_AVAILABLE',
             -3: 'CL_COMPILER_NOT_AVAILABLE', -4: 'CL_MEM_OBJECT_ALLOCATION_FAILURE',
             -5: 'CL_OUT_OF_RESOURCES', -6: 'CL_OUT_OF_HOST_MEMORY', -11: 'CL_BUILD_PROGRAM_FAILURE',
             -30: 'CL_INVALID_VALUE', -33: 'CL_INVALID_DEVICE', -34: 'CL_INVALID_CONTEXT',
             -36: 'CL_INVALID_COMMAND_QUEUE', -38: 'CL_INVALID_MEM_OBJECT',
             -45: 'CL_INVALID_PROGRAM_EXECUTABLE', -46: 'CL_INVALID_KERNEL_NAME',
             -48: 'CL_INVALID_KERNEL', -51: 'CL_INVALID_ARG_SIZE', -52: 'CL_INVALID_ARG_VALUE',
             -53: 'CL_INVALID_WORK_DIMENSION', -54: 'CL_INVALID_WORK_GROUP_SIZE',
             -55: 'CL_INVALID_WORK_ITEM_SIZE', -61: 'CL_INVALID_BUFFER_SIZE'}

_BIBLIOTHEQUES_CL = ('libOpenCL.so', 'libOpenCL.so.1', '/system/vendor/lib64/libOpenCL.so',
                     '/vendor/lib64/libOpenCL.so', '/system/lib64/libOpenCL.so',
                     '/system/vendor/lib/libOpenCL.so', '/vendor/lib/libOpenCL.so',
                     '/system/lib/libOpenCL.so', '/system/vendor/lib64/libPVROCL.so',
                     '/vendor/lib64/libPVROCL.so', '/system/vendor/lib64/egl/libGLES_mali.so',
                     '/vendor/lib64/egl/libGLES_mali.so', 'OpenCL.dll', 'libOpenCL.dylib',
                     '/System/Library/Frameworks/OpenCL.framework/OpenCL')


def _cl_code(c):
    return _CL_CODES.get(c, f"code {c}")


class HoteOpenCL:
    """Charge libOpenCL (variable KUC_OPENCL_LIB pour en imposer une), choisit un appareil
    (variable KUC_OPENCL_APPAREIL = numero dans la liste de --sonde-opencl) et lance des kernels."""

    P_NOM, P_VENDEUR, P_VERSION = 0x0902, 0x0903, 0x0901
    D_TYPE, D_UNITES, D_GROUPE, D_ITEMS = 0x1000, 0x1002, 0x1004, 0x1005
    D_NOM, D_VERSION, D_EXT, D_MEM = 0x102B, 0x102F, 0x1030, 0x101F
    TYPES = {2: 'CPU', 4: 'GPU', 8: 'accelerateur', 1: 'defaut'}

    def __init__(self):
        self.lib, self.chemin, self.essais = None, None, []
        self.appareils = []            # [(plateforme, appareil, infos dict)]
        self.choisi = None
        self.ctx = self.file = None
        self.programmes = {}           # (source, options) -> programme
        self.sonde_faite, self.avertissement = False, None
        self._charger()

    # ---------- chargement ----------
    def _charger(self):
        try:
            import ctypes
        except ImportError:
            raise ErreurOpenCL("ctypes absent de ce Python") from None
        self.ct = ctypes
        imposee = (os.environ.get('KUC_OPENCL_LIB') or os.environ.get('KUDA_OPENCL_LIB'))
        for chemin in ([imposee] if imposee else list(_BIBLIOTHEQUES_CL)):
            try:
                self.lib = ctypes.CDLL(chemin)
                self.chemin = chemin
                break
            except OSError as e:
                self.essais.append((chemin, str(e)))
        if self.lib is None:
            err = ErreurOpenCL("aucune bibliotheque OpenCL (libOpenCL.so) ne se charge sur cet "
                               "appareil")
            err.essais = self.essais
            raise err
        c = ctypes
        vp, sz, u32, i32 = c.c_void_p, c.c_size_t, c.c_uint32, c.c_int32
        pi = c.POINTER(i32)
        sig = {
            'clGetPlatformIDs': (i32, [u32, c.POINTER(vp), c.POINTER(u32)]),
            'clGetPlatformInfo': (i32, [vp, u32, sz, vp, c.POINTER(sz)]),
            'clGetDeviceIDs': (i32, [vp, c.c_uint64, u32, c.POINTER(vp), c.POINTER(u32)]),
            'clGetDeviceInfo': (i32, [vp, u32, sz, vp, c.POINTER(sz)]),
            'clCreateContext': (vp, [vp, u32, c.POINTER(vp), vp, vp, pi]),
            'clCreateCommandQueue': (vp, [vp, vp, c.c_uint64, pi]),
            'clCreateProgramWithSource': (vp, [vp, u32, c.POINTER(c.c_char_p), c.POINTER(sz), pi]),
            'clBuildProgram': (i32, [vp, u32, c.POINTER(vp), c.c_char_p, vp, vp]),
            'clGetProgramBuildInfo': (i32, [vp, vp, u32, sz, vp, c.POINTER(sz)]),
            'clCreateKernel': (vp, [vp, c.c_char_p, pi]),
            'clCreateBuffer': (vp, [vp, c.c_uint64, sz, vp, pi]),
            'clSetKernelArg': (i32, [vp, u32, sz, vp]),
            'clEnqueueNDRangeKernel': (i32, [vp, vp, u32, vp, c.POINTER(sz), c.POINTER(sz),
                                             u32, vp, c.POINTER(vp)]),
            'clEnqueueReadBuffer': (i32, [vp, vp, u32, sz, sz, vp, u32, vp, vp]),
            'clFinish': (i32, [vp]),
            'clReleaseMemObject': (i32, [vp]),
            'clReleaseKernel': (i32, [vp]),
        }
        for nom, (res, args) in sig.items():
            try:
                f = getattr(self.lib, nom)
            except AttributeError:
                raise ErreurOpenCL(f"la bibliotheque {self.chemin} n'a pas la fonction {nom}") from None
            f.restype, f.argtypes = res, args
        # profilage (v2.19) : facultatif, sans lui on n'a que le temps mesure cote hote
        self.profil = True
        try:
            for nom, (res, args) in {
                    'clGetEventProfilingInfo': (i32, [vp, u32, sz, vp, c.POINTER(sz)]),
                    'clReleaseEvent': (i32, [vp])}.items():
                f = getattr(self.lib, nom)
                f.restype, f.argtypes = res, args
        except AttributeError:
            self.profil = False
        self.dernier_noyau = None      # secondes de calcul du dernier noyau (profilage), ou None
        self.dernier_compile = 0.0     # secondes de compilation du dernier lancement (0 si en cache)

    def _texte(self, fonction, *debut):
        c = self.ct
        n = c.c_size_t(0)
        if fonction(*debut, 0, None, c.byref(n)) != 0 or n.value == 0:
            return ''
        tampon = c.create_string_buffer(n.value + 1)
        if fonction(*debut, n.value, c.cast(tampon, c.c_void_p), None) != 0:
            return ''
        return tampon.value.decode('utf-8', 'replace').strip()

    # ---------- sonde ----------
    def lister(self):
        """Remplit self.appareils (liste de (plateforme, appareil, infos)). Liste vide : aucun."""
        if self.appareils:
            return self.appareils
        c = self.ct
        n = c.c_uint32(0)
        r = self.lib.clGetPlatformIDs(0, None, c.byref(n))
        if r != 0 or n.value == 0:
            return []
        plats = (c.c_void_p * n.value)()
        if self.lib.clGetPlatformIDs(n.value, plats, None) != 0:
            return []
        for p in plats:
            infos_p = {'nom': self._texte(self.lib.clGetPlatformInfo, p, self.P_NOM),
                       'vendeur': self._texte(self.lib.clGetPlatformInfo, p, self.P_VENDEUR),
                       'version': self._texte(self.lib.clGetPlatformInfo, p, self.P_VERSION)}
            nd = c.c_uint32(0)
            if self.lib.clGetDeviceIDs(p, 0xFFFFFFFF, 0, None, c.byref(nd)) != 0 or nd.value == 0:
                continue
            ds = (c.c_void_p * nd.value)()
            if self.lib.clGetDeviceIDs(p, 0xFFFFFFFF, nd.value, ds, None) != 0:
                continue
            for d in ds:
                def entier(param, taille=8):
                    v = c.c_uint64(0)
                    self.lib.clGetDeviceInfo(d, param, taille, c.byref(v), None)
                    return v.value
                ext = self._texte(self.lib.clGetDeviceInfo, d, self.D_EXT)
                typ = entier(self.D_TYPE)
                infos = dict(infos_p, appareil=self._texte(self.lib.clGetDeviceInfo, d, self.D_NOM),
                             version_cl=self._texte(self.lib.clGetDeviceInfo, d, self.D_VERSION),
                             type='/'.join(v for k, v in self.TYPES.items() if typ & k) or '?',
                             unites=entier(self.D_UNITES), groupe_max=entier(self.D_GROUPE),
                             memoire=entier(self.D_MEM), extensions=ext.split(),
                             fp64='cl_khr_fp64' in ext.split(),
                             atomiques64='cl_khr_int64_base_atomics' in ext.split())
                self.appareils.append((p, d, infos))
        return self.appareils

    def sonde(self):
        """Lignes de texte pour --sonde-opencl."""
        out = [f"Bibliotheque OpenCL chargee : {self.chemin}"]
        apps = self.lister()
        if not apps:
            out.append("Aucune plateforme / aucun appareil OpenCL (la bibliotheque est la, mais "
                       "aucun pilote n'est installe pour ce materiel).")
            return out
        for k, (_p, _d, i) in enumerate(apps):
            out += [f"Appareil {k} : {i['appareil']}  [{i['type']}]",
                    f"    plateforme : {i['nom']} ({i['vendeur']}), {i['version']}",
                    f"    appareil   : {i['version_cl']}, {i['unites']} unite(s) de calcul, "
                    f"groupe de travail max {i['groupe_max']}, memoire {i['memoire'] // (1 << 20)} Mo",
                    f"    FLOAT (double, cl_khr_fp64) : {'oui' if i['fp64'] else 'NON'}   |   "
                    f"ATOMIC 64 bits : {'oui' if i['atomiques64'] else 'NON'}"]
        return out

    # ---------- choix de l'appareil ----------
    def ouvrir(self):
        if self.ctx:
            return
        apps = self.lister()
        if not apps:
            raise ErreurOpenCL("aucun appareil OpenCL (lance --sonde-opencl pour voir)")
        voulu = (os.environ.get('KUC_OPENCL_APPAREIL') or os.environ.get('KUDA_OPENCL_APPAREIL'))
        if voulu is not None:
            try:
                k = int(voulu)
                self.choisi = apps[k]
            except (ValueError, IndexError):
                raise ErreurOpenCL(f"KUC_OPENCL_APPAREIL={voulu} : pas d'appareil de ce numero") from None
        else:
            gpus = [a for a in apps if 'GPU' in a[2]['type']]
            self.choisi = (gpus or apps)[0]
        c = self.ct
        p, d, _i = self.choisi
        err = c.c_int32(0)
        dev = (c.c_void_p * 1)(d)
        self.ctx = self.lib.clCreateContext(None, 1, dev, None, None, c.byref(err))
        if not self.ctx or err.value != 0:
            raise ErreurOpenCL(f"clCreateContext a echoue ({_cl_code(err.value)})")
        self.file = None
        if self.profil:                      # CL_QUEUE_PROFILING_ENABLE = 2
            self.file = self.lib.clCreateCommandQueue(self.ctx, d, 2, c.byref(err))
            if not self.file or err.value != 0:
                self.file, self.profil = None, False
        if not self.file:
            self.file = self.lib.clCreateCommandQueue(self.ctx, d, 0, c.byref(err))
            if not self.file or err.value != 0:
                raise ErreurOpenCL(f"clCreateCommandQueue a echoue ({_cl_code(err.value)})")

    def auto_test(self):
        """Mini auto-test (une fois par ouverture) : certains compilateurs de GPU calculent faux
        « entier 64 bits negatif x constante » ou « produit de deux negatifs venus des numeros de thread ».
        On le mesure, et on active les contournements (CONTOURNEMENTS) si besoin. Renvoie un texte
        d'avertissement si l'appareil reste peu fiable, sinon None."""
        if self.sonde_faite or os.environ.get('KUC_AUTO_TEST') == 'non':
            return self.avertissement
        self.sonde_faite = True
        NOMS = ("entier x constante", "negatif x constante", "(~t) x (~g)", "uchar x int", "produit x constante repliee",
                "decalage d'un negatif", "produit d'un decalage", "division par une constante",
                "division d'un negatif et modulo", "division par une variable",
                "distance au carre / 1000 (raytracer)", "luminosite 10 - d/250 et d/70", "racine entiere par la methode de Newton")

        def td(a, b):          # division qui tronque vers zero, comme KuC et le C
            q = abs(a) // abs(b)
            return q if (a >= 0) == (b > 0) else -q

        def ray(i):            # valeurs attendues des motifs du raytracer (calcul exact en Python)
            rx, ry = (i - 22) * 100, (11 - i) * 200
            d1 = td((rx + 500) ** 2, 1000) + td(ry * ry, 1000)
            d2 = td((rx - 800) ** 2, 1000) + td((ry + 200) ** 2, 1000)
            return d1 + d2, (10 - td(d1, 250)) + 100 * (10 - td(d2, 70))

        def essai(cst, ids, mul=False, div=False, add=False):
            cv = "(long)(int)" if ids else "(long)"
            cste = "((long)(get_work_dim() >> 7) + 1L)" if cst else "1L"

            def M(x, y):
                return f"mc_mul({x}, {y})" if mul else f"(({x}) * ({y}))"

            def D(x, y):
                if div == 'soft':
                    return f"mc_div({x}, {y})"
                return f"(({x}) / (({y}) + MC_Z))" if div else f"(({x}) / ({y}))"

            def R(x, y):
                if div == 'soft':
                    return f"mc_mod({x}, {y})"
                return f"(({x}) % (({y}) + MC_Z))" if div else f"(({x}) % ({y}))"
            # meme facon de lire les numeros de thread que le prologue des kernels de KuC
            def AD(x, y):
                return f"mc_add({x}, {y})" if add else f"(({x}) + ({y}))"

            def SU(x, y):
                return f"mc_sub({x}, {y})" if add else f"(({x}) - ({y}))"
            src = ((prelude_mul(mul) + "\n" if mul else "") + (prelude_div(div) + "\n" if div else "") +
                   "__kernel void sonde(__global long* o, long n, __global int* w, long nw, "
                   "__global uchar* u, long nu, __global int* dv, long ndv, __global int* dd, long ndd) {\n"
                   "  long t = " + cv + "get_local_id(0); long bd = " + cv + "get_local_size(0);\n"
                   "  long bx = " + cv + "get_group_id(0); long g = bx * bd + t;\n"
                   "  o[g] = 0 - " + M("g", "(999 * " + cste + ")") + ";\n"
                   "  o[8 + g] = " + M("(0 - g)", "(1000 * " + cste + ")") + ";\n"
                   "  o[16 + g] = " + M("(~t)", "(~g)") + ";\n"
                   "  o[24 + g] = " + M("((long)u[g])", "(" + M("((long)w[g])", cste) + ")") + ";\n"
                   "  long ab = g < 0 ? -g : g; long mn = (1000L < (1L - 65535L)) ? 1000L : (1L - 65535L);\n"
                   "  o[32 + g] = " + M(M("ab", M("g", "g")), "mn") + ";\n"
                   "  o[40 + g] = " + ("mc_shl(0 - g - 1, t + 1)" if mul else "(0 - g - 1) << (t + 1)") + ";\n"
                   # cas « p136 » : un produit dont un facteur est un decalage d'une valeur tiree des numeros de thread
                   "  long a1 = " + M("(g < 5L ? g : 5L)", "(~g)") + " + (g - (g - g));\n"
                   "  o[48 + g] = " + M("(~(g ^ g))", "(" + ("mc_shl(a1, 9)" if mul else "(a1 << 9)") + ")") + ";\n"
                   # divisions (v2.31) : constante qui tombe juste, negatif et modulo, diviseur lu en memoire
                   "  long x = (long)dv[g];\n"
                   "  o[56 + g] = " + D("x", "1000L") + " + " + D("x", "250L") + ";\n"
                   "  o[64 + g] = " + D("(0L - x)", "250L") + " + " + R("(0L - x - 7L)", "1000L") + ";\n"
                   "  o[72 + g] = " + D("x", "((long)dd[g])") + " + " + R("(x + 5L)", "((long)dd[g])") + ";\n"
                   # (v2.31, mesure sur Adreno 506) les motifs du raytracer : somme de « (d * d) / 1000 », « 10 - d / 250 »,
                   # « d / 70 », puis une racine entiere par la methode de Newton (diviseur variable dans une boucle)
                   "  long rx = " + M(SU("g", "22L"), "100L") + "; long ry = " + M(SU("11L", "g"), "200L") + ";\n"
                   "  long dx1 = " + AD("rx", "500L") + "; long dx2 = " + SU("rx", "800L") + "; long dy2 = " + AD("ry", "200L") + ";\n"
                   "  long ds1 = " + AD(D(M("dx1", "dx1"), "1000L"), D(M("ry", "ry"), "1000L")) + ";\n"
                   "  long ds2 = " + AD(D(M("dx2", "dx2"), "1000L"), D(M("dy2", "dy2"), "1000L")) + ";\n"
                   "  o[80 + g] = " + AD("ds1", "ds2") + ";\n"
                   "  o[88 + g] = " + AD(SU("10L", D("ds1", "250L")), M("100L", SU("10L", D("ds2", "70L")))) + ";\n"
                   "  long nn = (long)dv[g]; long xq = nn; long yq = " + D("(xq + 1L)", "2L") + ";\n"
                   "  while (yq < xq) { xq = yq; yq = " + D("(xq + " + D("nn", "xq") + ")", "2L") + "; }\n"
                   "  o[96 + g] = xq;\n}\n")
            nums = [1960000 + 1000 * i for i in range(8)]
            try:
                apres, _t = self.lancer('sonde', src, '', [('o', 'INT[]'), ('w', 'INT32[]'), ('u', 'UINT8[]'),
                                                           ('dv', 'INT32[]'), ('dd', 'INT32[]')],
                                     [[0] * 104, [-8] * 8, [72] * 8, nums, [1000] * 8], (8, 1, 1), (4, 1, 1))
            except ErreurOpenCL:
                return None
            o = apres[0]
            g = range(8)
            attendu = ([-999 * i for i in g], [-1000 * i for i in g], [(i % 4 + 1) * (i + 1) for i in g], [-576] * 8,
                       [-65534 * i ** 3 for i in g], [-(i + 1) << (i % 4 + 1) for i in g],
                       [-((min(i, 5) * (-i - 1) + i) << 9) for i in g],
                       [td(x, 1000) + td(x, 250) for x in nums],
                       [td(-x, 250) + (-x - 7 - 1000 * td(-x - 7, 1000)) for x in nums],
                       [td(x, 1000) + (x + 5 - 1000 * td(x + 5, 1000)) for x in nums],
                       [ray(i)[0] for i in g], [ray(i)[1] for i in g], [math.isqrt(x) for x in nums])
            faux = [k for k in range(13) if o[8 * k:8 * k + 8] != attendu[k]]
            if os.environ.get('KUC_AUTO_TEST') in ('voir', 'voir+'):
                print(f"  [AUTO-TEST] constantes opaques={cst} ids int={ids} calcul sur={mul or False} "
                      f"division={div or False} somme sure={add} -> "
                      + ("tout juste" if not faux else "FAUX : " + ", ".join(NOMS[k] for k in faux)))
                if os.environ.get('KUC_AUTO_TEST') == 'voir+':
                    print("    valeurs :", o)
            return not faux, o

        r = essai(False, False)
        if r is None or r[0]:
            return None
        # 1) numeros de thread lus en int ?   2) constantes opaques ?
        # 3) produit et decalages 64 bits refaits en morceaux de 32 bits (KUC_CL_MUL=...), avec plusieurs facons de
        #    couper un long en deux (voir MUL_VARIANTES) ;   4) (v2.31) division 64 bits « sure » (KUC_CL_DIV=...).
        #    On garde la premiere combinaison qui passe tout.
        combos = [(False, True, False, False), (True, False, False, False), (True, True, False, False)]
        for variante in MUL_ORDRE:
            combos += [(False, False, variante, False), (False, True, variante, False)]
        for dv in DIV_ORDRE:
            for variante in (False, *MUL_ORDRE):
                combos += [(False, False, variante, dv), (False, True, variante, dv)]
        # KUC_CL_ADD (somme et difference refaites en morceaux de 32 bits) n'est PAS essaye ici : mesure sur Adreno 506,
        # il ne repare rien de fiable (les resultats changent d'un programme a l'autre) ; reste manuel, pour experimenter.
        for combo in combos:
            cst, ids, mul, div = combo[:4]
            add = len(combo) > 4
            r2 = essai(cst, ids, mul, div, add)
            if r2 and r2[0]:
                CONTOURNEMENTS['cst'], CONTOURNEMENTS['ids'] = cst, ids
                CONTOURNEMENTS['mul'], CONTOURNEMENTS['div'], CONTOURNEMENTS['add'] = mul, div, add
                self.avertissement = None
                return None
        CONTOURNEMENTS['fiable'] = False
        self.avertissement = ("cet appareil calcule mal certains entiers 64 bits (GPU peu fiable) : "
                              "compare avec --opencl-reel avant de t'y fier")
        return self.avertissement

    @property
    def infos(self):
        return self.choisi[2]

    def nom_appareil(self):
        i = self.infos
        return f"{i['appareil']} [{i['type']}]"

    # ---------- compilation + lancement ----------
    def _programme(self, source, options):
        cle = (source, options)
        self.dernier_compile = 0.0
        if cle in self.programmes:
            return self.programmes[cle]
        t_debut = time.perf_counter()
        c = self.ct
        err = c.c_int32(0)
        texte = c.c_char_p(source.encode('utf-8'))
        longueur = c.c_size_t(len(source.encode('utf-8')))
        prog = self.lib.clCreateProgramWithSource(self.ctx, 1, c.byref(texte), c.byref(longueur),
                                                  c.byref(err))
        if not prog or err.value != 0:
            raise ErreurOpenCL(f"clCreateProgramWithSource a echoue ({_cl_code(err.value)})")
        dev = (c.c_void_p * 1)(self.choisi[1])
        r = self.lib.clBuildProgram(prog, 1, dev, options.encode(), None, None)
        if r != 0:
            journal = self._texte(self.lib.clGetProgramBuildInfo, prog, self.choisi[1], 0x1183)
            raise ErreurOpenCL(f"le compilateur OpenCL de l'appareil refuse le .cl "
                               f"({_cl_code(r)}) :\n{journal}")
        self.programmes[cle] = prog
        self.dernier_compile = time.perf_counter() - t_debut
        return prog

    def lancer(self, nom, source, options, params, args, global_, local):
        """Lance le kernel `nom` ; renvoie (listes apres, secondes de calcul).
        params = [(nom, type KuC)], args = valeurs (listes pour les tableaux)."""
        c = self.ct
        self.ouvrir()
        prog = self._programme(source, options)
        err = c.c_int32(0)
        noyau = self.lib.clCreateKernel(prog, _ident(nom).encode(), c.byref(err))
        if not noyau or err.value != 0:
            raise ErreurOpenCL(f"clCreateKernel a echoue ({_cl_code(err.value)})")
        tampons, gardes, sortie = [], [], []
        try:
            k = 0
            for (p, typ), a in zip(params, args):
                if typ.endswith('[]'):
                    code = STOCKAGE[typ[:-2]][1]
                    try:
                        brut = array.array(code, a)
                    except (OverflowError, TypeError):
                        raise ErreurOpenCL("une valeur ne tient pas dans le type du tableau") from None
                    octets = brut.tobytes()
                    taille = max(len(octets), 8)
                    pad = octets + b'\0' * (taille - len(octets))
                    tmp = c.create_string_buffer(pad, taille)
                    gardes.append(tmp)
                    buf = self.lib.clCreateBuffer(self.ctx, 1 | 32, taille, c.cast(tmp, c.c_void_p),
                                                  c.byref(err))
                    if not buf or err.value != 0:
                        raise ErreurOpenCL(f"clCreateBuffer a echoue pour '{p}' "
                                           f"({_cl_code(err.value)})")
                    tampons.append(buf)
                    sortie.append((code, len(a), buf))
                    ref = c.c_void_p(buf)
                    r = self.lib.clSetKernelArg(noyau, k, c.sizeof(c.c_void_p), c.byref(ref))
                    k += 1
                    n = c.c_int64(len(a))
                    r = r or self.lib.clSetKernelArg(noyau, k, 8, c.byref(n))
                    k += 1
                else:
                    try:
                        octets = struct.pack('=' + STOCKAGE[typ][1], a)
                    except (OverflowError, struct.error):
                        raise ErreurOpenCL("une valeur scalaire ne tient pas dans son type") from None
                    tmp = c.create_string_buffer(octets, len(octets))
                    gardes.append(tmp)
                    r = self.lib.clSetKernelArg(noyau, k, len(octets), c.cast(tmp, c.c_void_p))
                    k += 1
                    sortie.append(None)
                if r != 0:
                    raise ErreurOpenCL(f"clSetKernelArg a echoue pour '{p}' ({_cl_code(r)})")
            gs = (c.c_size_t * 3)(*global_)
            ls = (c.c_size_t * 3)(*local)
            evt = c.c_void_p(0)
            t0 = time.perf_counter()
            r = self.lib.clEnqueueNDRangeKernel(self.file, noyau, 3, None, gs, ls, 0, None,
                                                c.byref(evt) if self.profil else None)
            if r != 0:
                raise ErreurOpenCL(f"clEnqueueNDRangeKernel a echoue ({_cl_code(r)}) : "
                                   f"global {tuple(global_)}, local {tuple(local)}")
            r = self.lib.clFinish(self.file)
            t1 = time.perf_counter()
            self.dernier_noyau = None
            if self.profil and evt.value:
                debut, fin = c.c_uint64(0), c.c_uint64(0)
                if (self.lib.clGetEventProfilingInfo(evt, 0x1282, 8, c.byref(debut), None) == 0 and
                        self.lib.clGetEventProfilingInfo(evt, 0x1283, 8, c.byref(fin), None) == 0
                        and fin.value >= debut.value):
                    self.dernier_noyau = (fin.value - debut.value) * 1e-9
                self.lib.clReleaseEvent(evt)
            if r != 0:
                raise ErreurOpenCL(f"le kernel s'est mal termine sur l'appareil ({_cl_code(r)})")
            apres = []
            for s, a in zip(sortie, args):
                if s is None:
                    apres.append(a)
                    continue
                code, n, buf = s
                res = array.array(code, bytes(n * struct.calcsize('=' + code)))
                if n:
                    dest = (c.c_char * (n * res.itemsize)).from_buffer(res)
                    r = self.lib.clEnqueueReadBuffer(self.file, buf, 1, 0, n * res.itemsize,
                                                     c.cast(dest, c.c_void_p), 0, None, None)
                    if r != 0:
                        raise ErreurOpenCL(f"clEnqueueReadBuffer a echoue ({_cl_code(r)})")
                apres.append(res.tolist())
            return apres, t1 - t0
        finally:
            for b in tampons:
                self.lib.clReleaseMemObject(b)
            self.lib.clReleaseKernel(noyau)


def sonde_opencl(sortie=print):
    """--sonde-opencl : dit ce que ce telephone / PC sait faire en OpenCL. Renvoie 0 si un
    appareil est utilisable, 1 sinon."""
    sortie("Sonde OpenCL de kuc v" + VERSION)
    try:
        hote = HoteOpenCL()
    except ErreurOpenCL as e:
        sortie(f"RESULTAT : pas d'OpenCL utilisable ({e}).")
        for chemin, msg in getattr(e, 'essais', [])[:6]:
            sortie(f"    essai {chemin} : {msg.splitlines()[0] if msg else '?'}")
        sortie("Ce n'est pas grave : l'emulateur et le C marchent sans OpenCL. Sur certains "
               "telephones Android, une application n'a pas le droit de charger le pilote GPU.")
        return 1
    for l in hote.sonde():
        sortie(l)
    apps = hote.lister()
    if not apps:
        sortie("RESULTAT : OpenCL est present mais sans appareil.")
        return 1
    sortie(f"RESULTAT : {len(apps)} appareil(s) OpenCL. Essaie : python kuc.py "
           f"--opencl-reel exemple.kuc")
    return 0


# ======================================================================
# 4. API + CLI
# ======================================================================
def executer(source, sortie=print, afficher_tokens=False, afficher_ast=False, courses=True,
             mode_c=False, omp=False, comparer=False, ecrire_c=False, temps=False,
             opencl=False, ecrire_opencl=False, reel=False, reel_seul=False, profil=False, suivre=None, tours_max=None, pas=False, points=(), lecteur=None, delai=None, memoire=None):
    source = fins_de_ligne(source)
    if pas and suivre is None:
        suivre = (None, 0, 0)
    tokens = lexer(source)
    if afficher_tokens:
        for t in tokens:
            print(f"Token : {t[0]:<8} | {t[1]!r:<10} | ligne {t[2]}, col {t[3]}")
    programme = Parser(tokens).programme()
    if afficher_ast:
        pprint(programme, width=80)
    interprete = Interprete(sortie, courses=courses, mode_c=mode_c, omp=omp, comparer=comparer,
                            garder_c=ecrire_c, temps=temps, opencl=opencl,
                            ecrire_opencl=ecrire_opencl, reel=reel, reel_seul=reel_seul, profil=profil, suivre=suivre, source=source, tours_max=tours_max, pas=pas, points=points, lecteur=lecteur, delai=delai, memoire=memoire)
    t_debut = time.perf_counter()
    try:
        interprete.run(programme)
        _video_finir(sortie)
        if ecrire_opencl:
            interprete.ecrire_tous_opencl()
        if profil:
            sortie("")
            sortie(interprete.rapport_profil(time.perf_counter() - t_debut))
    finally:
        _video_abandonner()
        interprete.nettoyer()
    return interprete


class Session:
    """v2.33.3 -- un programme KuC charge UNE fois, puis appele autant de fois qu'on veut.

    Pour les jeux et les simulations : `executer()` relit, verifie et recompile le programme a
    CHAQUE appel (de 3 a 70 ms perdues par image). Avec une session, tout cela n'est fait qu'une
    fois : les KERNEL et FUNC sont enregistres a la creation, puis `appeler()` ne fait que
    (1) ecrire les valeurs d'entree et (2) rejouer les instructions du programme principal.

        s = kuc.Session(source)                 # analyse + verification, une seule fois
        v = s.appeler(px=3, py=4)               # ecrit px et py, rejoue le programme principal
        print(v["resultat"])                    # lit les variables du programme

    Les variables du programme principal restent d'un appel a l'autre (un compteur `n = n + 1`
    continue de compter) ; `definir()` / `appeler(nom=valeur)` les remplacent. Une liste donnee
    est partagee, pas copiee (comme `b = a` dans un programme). Memes erreurs, memes resultats
    que `executer()` : seules les analyses sont gardees.
    """

    def __init__(self, source, sortie=None, **options):
        source = fins_de_ligne(source)
        options.setdefault('courses', False)       # un jeu n'a pas besoin du detecteur de courses
        self.interprete = Interprete(sortie if sortie is not None else (lambda *a, **k: None), **options)
        self.interprete.source_lignes = source.split('\n')   # v2.33.11 : pour le suivi d'un thread
        self.interprete.avertir_repli = True         # v2.33.5 : un repli silencieux sur l'emulateur devient un avertissement
        self.temps_c = 0.0                           # v2.33.5 : secondes de CALCUL en C du dernier appeler() (sans attente, sans Python)
        self.temps_total = 0.0                       # v2.33.5 : secondes totales du dernier appeler()
        programme = Interprete.verifier_types(Parser(lexer(source)).programme())
        self._programme = programme                # garde les noeuds en vie : les fermetures sont rangees par id()
        self._hote = []
        en_attente = set()
        for noeud in programme:
            genre = noeud[0]
            if genre == 'pragma':
                en_attente.add(noeud[1])
            elif genre == 'kernel':
                self.interprete.kernels[noeud[1]] = (noeud[2], noeud[3], set(en_attente))
                en_attente = set()
            elif genre == 'func':
                self.interprete.fonctions[noeud[1]] = (noeud[2], noeud[3], noeud[4])
            elif genre == 'import':
                self.interprete._importer(noeud)
            else:
                self._hote.append(noeud)
        self.interprete._preparer_residence(programme)

    def definir(self, nom, valeur):
        """Ecrit une variable du programme principal (entier, flottant, texte ou liste)."""
        if not isinstance(nom, str) or not nom.isidentifier() or nom.startswith('__'):
            raise ErreurKuc(f"nom de variable invalide : {nom!r}")
        if isinstance(valeur, bool):
            valeur = int(valeur)
        if not isinstance(valeur, (int, float, str, list)):
            raise ErreurKuc(f"la variable '{nom}' ne peut pas recevoir une valeur de type {type(valeur).__name__}")
        ancien = self.interprete.globals.get(nom)
        if isinstance(ancien, list) and self.interprete._res and ancien is not valeur:
            self.interprete._vider_un(ancien)          # v2.34.1 : l'ancien tableau garde est remis a jour avant d'etre remplace
        self.interprete.globals[nom] = valeur

    def lire(self, nom):
        """Lit une variable du programme principal (met a jour la liste si elle est gardee en binaire)."""
        if nom not in self.interprete.globals or nom.startswith('__'):
            raise ErreurKuc(f"variable inconnue '{nom}'" + suggestion(nom, list(self.interprete.globals)))
        v = self.interprete.globals[nom]
        if isinstance(v, list) and self.interprete._res:
            self.interprete._vider_un(v)
        return v

    def copier(self, nom):
        """v2.34.1 : comme lire(), mais rend une COPIE a jour et laisse le tableau en binaire dans le C
        (pour lire l'image a chaque image sans reperdre le gain). Pour un tableau non garde : une copie de la liste."""
        v = self.lire_sans_vider(nom)
        return v

    def lire_sans_vider(self, nom):
        if nom not in self.interprete.globals or nom.startswith('__'):
            raise ErreurKuc(f"variable inconnue '{nom}'" + suggestion(nom, list(self.interprete.globals)))
        v = self.interprete.globals[nom]
        if isinstance(v, list):
            r = self.interprete._res.get(id(v))
            if r is not None and r[0] is v:
                return r[1].tolist()
            return list(v)
        return v

    def garder(self, *noms):
        """v2.34.1 : ces tableaux restent en binaire (dans le programme C) d'un appeler() a l'autre : plus de copie
        en liste Python a chaque image. Leur liste n'est remise a jour que par `s.lire(nom)` (ou si le programme
        principal les lit, ou si un kernel tourne dans l'emulateur) : dans le dictionnaire rendu par `appeler()`,
        un tableau garde peut etre en retard. `garder()` sans nom : plus rien n'est garde."""
        for nom in noms:
            if nom not in self.interprete.globals or not isinstance(self.interprete.globals[nom], list):
                raise ErreurKuc(f"garder('{nom}') : ce n'est pas un tableau du programme principal")
        self.interprete._vider_residents()
        self.interprete._gardes = set(noms)

    def appeler(self, **valeurs):
        """Ecrit les valeurs d'entree, rejoue le programme principal, rend le dictionnaire des variables."""
        for nom, v in valeurs.items():
            self.definir(nom, v)
        it = self.interprete
        env = it.globals
        n0 = len(it.stats)
        t0 = time.perf_counter()
        try:
            self._rejouer(it, env)
        finally:
            self.temps_total = time.perf_counter() - t0
            self.temps_c = sum(st.get('calcul', 0.0) for st in it.stats[n0:])
            if len(it.stats) > 400:
                del it.stats[:-100]                  # un jeu fait des milliers d'appels : on ne garde que les derniers
        return env

    def rapport_profil(self):
        """Le profil des LAUNCH de cette Session (a demander avec Session(..., profil=True))."""
        return self.interprete.rapport_profil()

    @property
    def replis(self):
        """Liste des (kernel, raison) pour lesquels KuC est retombe sur l'emulateur."""
        return list(self.interprete.__dict__.get('replis', []))

    def _noms_de(self, noeud):
        """Les noms de variables cites dans une instruction (gardes en memoire par instruction)."""
        cache = self.__dict__.setdefault('_noms_hote', {})
        r = cache.get(id(noeud))
        if r is None:
            r = set()

            def marche(x):
                if isinstance(x, (tuple, list)):
                    if isinstance(x, tuple) and len(x) >= 2 and x[0] == 'var' and isinstance(x[1], str):
                        r.add(x[1])
                    for y in x:
                        marche(y)
            marche(noeud)
            cache[id(noeud)] = r
        return r

    def _rejouer(self, it, env):
        hote, i, n = self._hote, 0, len(self._hote)
        while i < n:
            noeud = hote[i]
            i += 1
            j = it._suite_possible(hote, i - 1) if noeud[0] in ('launch', 'assign', 'print', 'if', 'while') else None
            if j is not None:                                       # v2.36.2 : suite de LAUNCH et d'instructions qui ne touchent pas aux tableaux
                it._suite_de_launch(hote[i - 1:j])
                i = j
                continue
            if noeud[0] == 'launch':
                if i < n and hote[i][0] == 'launch' and it._groupe_possible():      # v2.34 : suite de LAUNCH
                    j = i
                    while j < n and hote[j][0] == 'launch':
                        j += 1
                    it._suite_de_launch(hote[i - 1:j])
                    i = j
                elif it._gardes and it._groupe_possible():          # v2.34.1 : un seul LAUNCH, mais des tableaux gardes
                    it._suite_de_launch([noeud])
                else:
                    it.lancer(noeud)
                continue
            if it._res and it._gardes:                              # le programme principal lit-il un tableau garde ?
                g = it.globals
                for nom_g in self._noms_de(noeud) & it._gardes:
                    if isinstance(g.get(nom_g), list):
                        it._vider_un(g[nom_g])
            rapide = it._rapide_instr(noeud)
            if rapide is not None:
                rapide(env, None)
                continue
            for _ in it.exec_instr(noeud, env, None):
                pos = noeud[-1]
                raise ErreurKuc("SYNC en dehors d'un kernel", pos[0], 'hote', pos[1])
        return env

    def fermer(self):
        _video_finir()                       # v2.38.0 : une video restee ouverte est terminee
        self.interprete.nettoyer()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.fermer()
        return False


class SessionSure(Session):
    """v2.34.17 -- comme Session, mais le detecteur de courses est ALLUME en emulateur (mode_c=False).

    `Session` le laisse eteint par defaut (un jeu n'en a pas besoin) : une faute comme
    `total[0] = total[0] + 1` dans un kernel y donne un resultat sans rien dire. Pour verifier un
    programme, utilise SessionSure : la course est signalee, meme quand le resultat final est bon.

        s = kuc.SessionSure(programme, mode_c=False)                  # courses=True
        s = kuc.SessionSure(programme)                                # mode C : inchange (le detecteur est propre a l'emulateur)
        s = kuc.SessionSure(programme, mode_c=False, courses=False)   # on le coupe quand meme
    """

    def __init__(self, source, sortie=None, **options):
        options.setdefault('courses', not options.get('mode_c', True))
        super().__init__(source, sortie, **options)


def _differences_comparer(nom, a, b, tolerance, limite=5):
    """Les premieres differences entre a (emulateur) et b (C)."""
    diffs = []
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{nom} : tailles {len(a)} (emulateur) contre {len(b)} (C)"]
        for i, (x, y) in enumerate(zip(a, b)):
            if isinstance(x, (int, float)) and isinstance(y, (int, float)):
                if not _egaux_exact_ou_tolere(x, y, tolerance):
                    diffs.append(f"{nom}[{i}] : emulateur {x} contre C {y}")
            elif x != y:
                diffs.append(f"{nom}[{i}] : emulateur {x!r} contre C {y!r}")
            if len(diffs) >= limite:
                break
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if not _egaux_exact_ou_tolere(a, b, tolerance):
            diffs.append(f"{nom} : emulateur {a} contre C {b}")
    elif a != b:
        diffs.append(f"{nom} : emulateur {a!r} contre C {b!r}")
    return diffs


def _egaux_exact_ou_tolere(x, y, tolerance):
    if x == y:
        return True                                   # y compris inf == inf
    if x != x and y != y:
        return True                                   # NaN == NaN
    try:
        return abs(x - y) <= tolerance
    except (TypeError, OverflowError):
        return False


def comparer(programme, valeurs, tolerance=0.0, omp=True, sorties=None):
    """v2.34.17 -- test differentiel emulateur contre C pour UN programme. Rend (ok, rapport).

        ok, rapport = kuc.comparer(programme, dict(sortie=[0.0] * 1000, n=1000))

    L'emulateur tourne avec le detecteur de courses allume (SessionSure) : une course est signalee avant
    meme la comparaison. Le C tourne en OpenMP (omp=True). Si le C retombe sur l'emulateur (repli), le
    rapport le dit au lieu de comparer l'emulateur a lui-meme. Comparaison exacte par defaut ; tolerance>0
    pour les flottants. `sorties` : noms a comparer (par defaut, toutes les listes donnees).
    ok = False si course, erreur, repli ou difference.
    """
    import copy
    s = SessionSure(programme, mode_c=False, omp=False)
    try:
        ref = s.appeler(**copy.deepcopy(valeurs))
    except Exception as e:
        return False, f"emulateur : {type(e).__name__} : {e}"
    finally:
        s.fermer()
    s = Session(programme, mode_c=True, omp=omp)
    try:
        obtenu = s.appeler(**copy.deepcopy(valeurs))
        replis = list(s.replis)
    except Exception as e:
        return False, f"C : {type(e).__name__} : {e}"
    finally:
        s.fermer()
    if replis:
        details = ", ".join(f"{nom} ({raison})" for nom, raison in replis)
        return False, f"repli sur l'emulateur, le C n'a pas tourne : {details}"
    if sorties is None:
        sorties = [nom for nom, v in valeurs.items() if isinstance(v, list)]
    diffs = []
    total = 0
    for nom in sorties:
        a, b = ref.get(nom), obtenu.get(nom)
        total += len(a) if isinstance(a, list) else 1
        diffs += _differences_comparer(nom, a, b, tolerance)
    if diffs:
        return False, "DIFFERENCES :\n  " + "\n  ".join(diffs)
    return True, f"le C donne le meme resultat que l'emulateur ({total} valeurs)"


# (titre, source, erreur_attendue)
DEMOS = [
    ("Demo 1 : addition de vecteurs (le Hello World du GPU)", """
# Chaque thread calcule UNE case du resultat
KERNEL addvec(a, b, c, n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] + b[i]
    END
END

a = RANGE(16)
b = RANGE(100, 116)
c = ZEROS(16)
LAUNCH addvec <<<4, 4>>> (a, b, c, 16)
PRINT c
""", False),

    ("Demo 2 : somme par bloc avec memoire partagee et SYNC", """
# Reduction : chaque bloc de 8 threads calcule la somme de 8 valeurs
KERNEL somme_bloc(entree, sortie, n)
    SHARED tmp[8]
    i = blockIdx * blockDim + threadIdx
    IF i < n
        tmp[threadIdx] = entree[i]
    ELSE
        tmp[threadIdx] = 0
    END
    SYNC
    pas = blockDim / 2
    WHILE pas > 0
        IF threadIdx < pas
            tmp[threadIdx] = tmp[threadIdx] + tmp[threadIdx + pas]
        END
        SYNC
        pas = pas / 2
    END
    IF threadIdx == 0
        sortie[blockIdx] = tmp[0]
    END
END

donnees = RANGE(1, 17)
partiel = ZEROS(2)
LAUNCH somme_bloc <<<2, 8>>> (donnees, partiel, 16)
PRINT partiel
PRINT partiel[0] + partiel[1]
""", False),

    ("Demo 3 : voir qui est qui (PRINT dans un kernel)", """
KERNEL salut()
    PRINT blockIdx * 10 + threadIdx
END

LAUNCH salut <<<2, 3>>> ()
""", False),

    ("Demo 4 : erreur volontaire (oubli du garde 'IF i < n')", """
# Sur un vrai GPU ce bug corrompt la memoire en silence. Ici, on te dit quel thread fautif.
KERNEL addvec(a, b, c)
    i = blockIdx * blockDim + threadIdx
    c[i] = a[i] + b[i]
END

a = RANGE(10)
b = RANGE(10)
c = ZEROS(10)
LAUNCH addvec <<<4, 4>>> (a, b, c)
""", True),

    ("Demo 5 : qui gagne ? 4 threads ecrivent dans la MEME case", """
# Sur un vrai GPU : l'un des 4 gagne, au hasard, et ca peut changer d'un lancement a l'autre.
# Ici : le detecteur de courses refuse le programme.
KERNEL gagnant(sortie)
    sortie[0] = threadIdx
END

sortie = ZEROS(1)
LAUNCH gagnant <<<1, 4>>> (sortie)
PRINT sortie
""", True),

    ("Demo 6 : le meme programme avec PRAGMA unsafe (detecteur coupe)", """
# Attention : "3" n'est PAS une regle du langage. L'emulateur passe les threads
# l'un apres l'autre, donc le dernier ecrit en dernier. Un vrai GPU peut donner 0, 1, 2 ou 3.
PRAGMA unsafe
KERNEL gagnant(sortie)
    sortie[0] = threadIdx
END

sortie = ZEROS(1)
LAUNCH gagnant <<<1, 4>>> (sortie)
PRINT sortie
""", False),

    ("Demo 7 : decalage sur place, sans barriere (course lecture/ecriture)", """
# Chaque thread copie la case de droite DANS le meme tableau.
# Le thread 0 lit a[1] pendant que le thread 1 ecrit a[1] : course.
KERNEL decale(a)
    a[threadIdx] = a[threadIdx + 1]
END

a = RANGE(5)
LAUNCH decale <<<1, 4>>> (a)
PRINT a
""", True),

    ("Demo 8 : le decalage corrige (un tableau pour lire, un pour ecrire)", """
KERNEL decale(entree, sortie)
    sortie[threadIdx] = entree[threadIdx + 1]
END

entree = RANGE(5)
sortie = ZEROS(4)
LAUNCH decale <<<1, 4>>> (entree, sortie)
PRINT sortie
""", False),

    ("Demo 9 : histogramme entre blocs avec ATOMIC_ADD (personne ne gagne, on additionne)", """
# 16 valeurs entre 0 et 3, comptees par 2 blocs de 8 threads dans UN SEUL tableau.
# Plusieurs threads incrementent la meme case : sans ATOMIC_ADD ce serait une course.
KERNEL histo(donnees, compte, n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        ATOMIC_ADD compte[donnees[i]], 1
    END
END

donnees = [2, 0, 1, 3, 2, 2, 1, 0, 3, 3, 0, 1, 2, 2, 3, 1]
compte = ZEROS(4)
LAUNCH histo <<<2, 8>>> (donnees, compte, 16)
PRINT compte
""", False),

    ("Demo 10 : somme, minimum et maximum de TOUS les blocs", """
# La demo 2 donnait une somme par bloc. Ici, 4 blocs combinent leurs resultats
# dans les memes cases, sans passer par l'hote.
KERNEL stats(donnees, resultat, n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        ATOMIC_ADD resultat[0], donnees[i]
        ATOMIC_MIN resultat[1], donnees[i]
        ATOMIC_MAX resultat[2], donnees[i]
    END
END

donnees = RANGE(1, 17)
resultat = [0, 1000, -1]
LAUNCH stats <<<4, 4>>> (donnees, resultat, 16)
PRINT resultat
""", False),

    ("Demo 11 : melanger ecriture simple et ATOMIC sur la meme case (course)", """
# Le thread 0 ecrase la case pendant que les autres l'incrementent : le resultat
# dependrait de l'ordre. Le detecteur refuse. Corrige en separant par un SYNC
# ou en passant par un autre tableau.
KERNEL melange(compte)
    IF threadIdx == 0
        compte[0] = 100
    END
    ATOMIC_ADD compte[0], 1
END

compte = ZEROS(1)
LAUNCH melange <<<1, 4>>> (compte)
""", True),

    ("Demo 12 : kernel TYPE (addition de vecteurs, verifie avant l'execution)", """
# Les parametres ont un type : INT[] = tableau d'entiers, INT = entier.
KERNEL addvec(INT[] a, INT[] b, INT[] c, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] + b[i]
    END
END

a = RANGE(16)
b = RANGE(100, 116)
c = ZEROS(16)
LAUNCH addvec <<<4, 4>>> (a, b, c, 16)
PRINT c
""", False),

    ("Demo 13 : SAXPY en reels (FLOAT), y = alpha * x + y", """
# Les entiers de x et y sont convertis en reels au LAUNCH (EN PLACE : x et y
# s'affichent ensuite avec une virgule).
KERNEL saxpy(FLOAT alpha, FLOAT[] x, FLOAT[] y, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        y[i] = alpha * x[i] + y[i]
    END
END

x = RANGE(8)
y = ZEROS(8)
LAUNCH saxpy <<<2, 4>>> (2.5, x, y, 8)
PRINT y
""", False),

    ("Demo 14 : division entiere (INT) contre division reelle (FLOAT)", """
# INT / INT tronque vers zero, comme en C : -7 / 2 donne -3, pas -4.
# Avec un FLOAT (2.0) la division est reelle.
KERNEL divisions(INT[] a, INT[] q, FLOAT[] r, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        q[i] = a[i] / 2
        r[i] = a[i] / 2.0
    END
END

a = [7, 8, -7]
q = ZEROS(3)
r = ZEROS(3)
LAUNCH divisions <<<1, 4>>> (a, q, r, 3)
PRINT q
PRINT r
""", False),

    ("Demo 15 : erreur de type, trouvee AVANT le lancement", """
# b est un tableau d'INT : on n'y range pas un FLOAT (a[i] * 0.5).
# Rien ne s'execute : l'erreur est vue sans lancer le calcul.
# Correction possible : b[i] = INT(a[i] * 0.5)
KERNEL moitie(INT[] a, INT[] b, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        b[i] = a[i] * 0.5
    END
END

a = RANGE(8)
b = ZEROS(8)
LAUNCH moitie <<<2, 4>>> (a, b, 8)
PRINT b
""", True),

    ("Demo 16 : depassement d'entier refuse (en C : resultat faux en silence)", """
x = 9223372036854775807
PRINT x
PRINT x + 1
""", True),

    ("Demo 17 : reduction typee avec SYNC (traduisible en C)", """
# Meme idee que la demo 2, mais TYPEE et sans boucle autour des SYNC : les 3 etapes
# sont ecrites a la suite. Un kernel dont les SYNC sont tous au premier niveau peut
# etre traduit en C (option --c). Les blocs ont 8 threads.
KERNEL somme_bloc(INT[] entree, INT[] sortie, INT n)
    SHARED INT tmp[8]
    i = blockIdx * blockDim + threadIdx
    IF i < n
        tmp[threadIdx] = entree[i]
    ELSE
        tmp[threadIdx] = 0
    END
    SYNC
    IF threadIdx < 4
        tmp[threadIdx] = tmp[threadIdx] + tmp[threadIdx + 4]
    END
    SYNC
    IF threadIdx < 2
        tmp[threadIdx] = tmp[threadIdx] + tmp[threadIdx + 2]
    END
    SYNC
    IF threadIdx == 0
        sortie[blockIdx] = tmp[0] + tmp[1]
    END
END

entree = RANGE(1, 25)
sortie = ZEROS(3)
LAUNCH somme_bloc <<<3, 8>>> (entree, sortie, 24)
PRINT sortie
""", False),

    ("Demo 18 : histogramme type avec ATOMIC_ADD", """
# 4 blocs de 8 threads comptent des valeurs dans 4 cases communes.
KERNEL histo(INT[] valeurs, INT[] cases, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        ATOMIC_ADD cases[valeurs[i] % 4], 1
    END
END

valeurs = RANGE(0, 32)
cases = ZEROS(4)
LAUNCH histo <<<4, 8>>> (valeurs, cases, 32)
PRINT cases
""", False),

    ("Demo 19 : plus de threads (essaie : python kuc.py --c --temps)", """
# 4096 threads. Avec l'emulateur c'est lent ; avec --c le calcul passe par du vrai C.
KERNEL carres(INT[] a, INT[] b, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        b[i] = a[i] * a[i] + 1
    END
END

a = RANGE(4096)
b = ZEROS(4096)
LAUNCH carres <<<16, 256>>> (a, b, 4096)
PRINT b[4095]
""", False),

    ("Demo 20 : reduction en arbre typee, SYNC dans un WHILE (traduite en C par --c)", """
# La demo 2, mais typee : le pas diminue de moitie a chaque tour de boucle et
# chaque tour finit par un SYNC. Essaie : python kuc.py --comparer
KERNEL somme_bloc(INT[] entree, INT[] sortie, INT n)
    SHARED INT tmp[8]
    i = blockIdx * blockDim + threadIdx
    IF i < n
        tmp[threadIdx] = entree[i]
    ELSE
        tmp[threadIdx] = 0
    END
    SYNC
    pas = blockDim / 2
    WHILE pas > 0
        IF threadIdx < pas
            tmp[threadIdx] = tmp[threadIdx] + tmp[threadIdx + pas]
        END
        SYNC
        pas = pas / 2
    END
    IF threadIdx == 0
        sortie[blockIdx] = tmp[0]
    END
END

entree = RANGE(1, 25)
sortie = ZEROS(3)
LAUNCH somme_bloc <<<3, 8>>> (entree, sortie, 24)
PRINT sortie
""", False),

    ("Demo 21 : grille 2D, produit de matrices 6 x 6 (un thread par case)", """
# LAUNCH <<<(3, 3), (2, 2)>>> : 3 x 3 blocs, chacun de 2 x 2 threads (x varie le plus vite).
# threadIdx.x, threadIdx.y, blockIdx.x, blockIdx.y, blockDim.x, blockDim.y existent (et .z).
# threadIdx tout seul reste le numero de thread dans le bloc (0..3 ici).
KERNEL matmul(INT[] a, INT[] b, INT[] c, INT n)
    col = blockIdx.x * blockDim.x + threadIdx.x
    lig = blockIdx.y * blockDim.y + threadIdx.y
    IF lig < n AND col < n
        somme = 0
        k = 0
        WHILE k < n
            somme = somme + a[lig * n + k] * b[k * n + col]
            k = k + 1
        END
        c[lig * n + col] = somme
    END
END

a = RANGE(36)
b = RANGE(36)
c = ZEROS(36)
LAUNCH matmul <<<(3, 3), (2, 2)>>> (a, b, c, 6)
PRINT c
""", False),

    ("Demo 22 : grille 3D, un cube 2 x 2 x 2 (z, y, x)", """
# Les trois coordonnees : le numero de case = x + 2 * y + 4 * z.
KERNEL cube(INT[] v)
    IF threadIdx.x < 2 AND threadIdx.y < 2 AND threadIdx.z < 2
        v[threadIdx.x + 2 * threadIdx.y + 4 * threadIdx.z] = threadIdx.z * 100 + threadIdx.y * 10 + threadIdx.x
    END
END

v = ZEROS(8)
LAUNCH cube <<<1, (2, 2, 2)>>> (v)
PRINT v
""", False),

    ("Demo 23 : au plus 3 dimensions (comme CUDA)", """
KERNEL k(INT[] v)
    v[0] = 1
END
v = ZEROS(1)
LAUNCH k <<<1, (2, 2, 2, 2)>>> (v)
""", True),

    ("Demo 24 : FLOAT32, la simple precision (chaque operation est arrondie)", """
# FLOAT = 64 bits, FLOAT32 = 32 bits comme sur un vrai GPU : 16777216 + 1 = 16777216 !
KERNEL somme(FLOAT32[] s, FLOAT[] d)
    s[0] = s[0] + 1.0
    d[0] = d[0] + 1.0
    s[1] = FLOAT32(0.1) + FLOAT32(0.2)
    d[1] = 0.1 + 0.2
END

s = [16777216.0, 0.0]
d = [16777216.0, 0.0]
LAUNCH somme <<<1, 1>>> (s, d)
PRINT s
PRINT d
""", False),

    ("Demo 25 : UINT8 (octets), un eclaircissement d'image sans debordement", """
# Un pixel = un octet (0..255). Dans le kernel UINT8 est un INT ; ranger un nombre qui ne tient
# pas est une ERREUR (jamais de retour a zero en silence).
KERNEL eclaircir(UINT8[] pixel, INT gain, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        pixel[i] = MIN(pixel[i] + gain, 255)
    END
END

pixel = [0, 100, 200, 250]
LAUNCH eclaircir <<<1, 4>>> (pixel, 30, 4)
PRINT pixel
""", False),

    ("Demo 26 : sans le MIN, le depassement est refuse (UINT8 / INT32)", """
KERNEL eclaircir(UINT8[] pixel, INT gain, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        pixel[i] = pixel[i] + gain
    END
END

pixel = [0, 100, 200, 250]
LAUNCH eclaircir <<<1, 4>>> (pixel, 30, 4)
""", True),

    ("Demo 27 : FUNC, des fonctions pour ne plus tout repeter (kernel et hote)", """
# Une FUNC calcule et rend UNE valeur : ni tableau, ni PRINT, ni SYNC, pas de recursion.
FUNC INT borne(INT x, INT bas, INT haut)
    IF x < bas
        RETURN bas
    END
    IF x > haut
        RETURN haut
    END
    RETURN x
END

FUNC FLOAT norme(FLOAT x, FLOAT y)
    RETURN SQRT(x * x + y * y)
END

KERNEL k(INT[] pixel, FLOAT[] d, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        pixel[i] = borne(pixel[i] * 2, 0, 255)
        d[i] = norme(i, 2 * i)
    END
END

pixel = [10, 100, 200, 130]
d = [0.0, 0.0, 0.0, 0.0]
LAUNCH k <<<1, 4>>> (pixel, d, 4)
PRINT pixel
PRINT d
PRINT borne(1000, 0, 255)
""", False),

    ("Demo 28 : une erreur dans une FUNC est signalee a la ligne de la FUNC", """
FUNC INT moyenne(INT somme, INT nombre)
    RETURN somme / nombre
END

KERNEL k(INT[] s, INT[] m, INT[] n)
    i = threadIdx
    m[i] = moyenne(s[i], n[i])
END

s = [10, 20, 30]
m = [0, 0, 0]
n = [2, 4, 0]
LAUNCH k <<<1, 3>>> (s, m, n)
""", True),

    ("Demo 29 : une FUNC qui LIT un tableau (moyenne glissante sur 3 cases)", """
# Un parametre tableau s'ecrit INT[] (ou FLOAT[], INT32[], UINT8[], FLOAT32[]). La FUNC peut le
# lire, jamais le modifier. On lui passe le tableau avec son type EXACT.
FUNC INT somme_voisins(INT[] v, INT centre, INT n)
    total = 0
    k = centre - 1
    WHILE k <= centre + 1
        IF k >= 0 AND k < n
            total = total + v[k]
        END
        k = k + 1
    END
    RETURN total
END

KERNEL lisser(INT[] v, INT[] r, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        r[i] = somme_voisins(v, i, n) / 3
    END
END

v = [3, 6, 9, 12, 15, 18]
r = ZEROS(6)
LAUNCH lisser <<<1, 6>>> (v, r, 6)
PRINT r
PRINT somme_voisins(v, 2, 6)
""", False),

    ("Demo 30 : IMPORT donne aussi des FUNC (maths, tableaux), utilisables dans tes kernels", """
# IMPORT maths  : carre_i borner_i signe_i pgcd ppcm puissance melange ...
# IMPORT tableaux : somme_i produit_scalaire_i minimum_i maximum_i compter_i (et _f)
# (python kuc.py --bibliotheque : la liste complete avec les types)
IMPORT maths
IMPORT tableaux

KERNEL k(FLOAT[] a, FLOAT[] b, FLOAT[] r)
    i = threadIdx
    r[i] = borner_f(a[i], 0.0, 1.0) + melange(a[i], b[i], 0.5) + produit_scalaire_f(a, b, 3)
END

a = [0.5, 2.0, -1.0]
b = [1.5, 4.0, 3.0]
r = [0.0, 0.0, 0.0]
LAUNCH k <<<1, 3>>> (a, b, r)
PRINT r
PRINT pgcd(84, 36)
PRINT puissance(2, 20)
PRINT maximum_f(a, 3)
""", False),

    ("Demo 31 : mauvais type de tableau, refuse AVANT le lancement", """
FUNC FLOAT premier(FLOAT[] v)
    RETURN v[0]
END

KERNEL k(INT[] entiers, FLOAT[] sortie)
    sortie[0] = premier(entiers)
END

e = [1, 2, 3]
s = [0.0]
LAUNCH k <<<1, 1>>> (e, s)
""", True),

    ("Demo 32 : SHARED 2D, une tuile 4 x 4 pour transposer une petite matrice", """
# SHARED INT tuile[4][4] : 4 lignes de 4 colonnes, partagees par le bloc. On l'ecrit par lignes,
# on attend (SYNC), puis on la relit par colonnes : c'est la transposition.
KERNEL transposer(INT[] a, INT[] b)
    SHARED INT tuile[4][4]
    tuile[threadIdx.y][threadIdx.x] = a[threadIdx.y * 4 + threadIdx.x]
    SYNC
    b[threadIdx.y * 4 + threadIdx.x] = tuile[threadIdx.x][threadIdx.y]
END

a = RANGE(16)
b = ZEROS(16)
LAUNCH transposer <<<1, (4, 4)>>> (a, b)
PRINT b
""", False),

    ("Demo 33 : SHARED 2D, chaque indice est verifie contre SA dimension", """
# m a 2 lignes et 3 colonnes. m[0][3] sortirait de la ligne 0 : ce n'est PAS m[1][0].
KERNEL k(INT[] r)
    SHARED INT m[2][3]
    m[0][threadIdx] = threadIdx
    SYNC
    r[threadIdx] = m[0][threadIdx + 1]
END

r = ZEROS(3)
LAUNCH k <<<1, 3>>> (r)
""", True),

    ("Demo 34 : les warps (32 threads) : warpSize, warpIdx, laneIdx", """
# 40 threads = un warp de 32 + un warp de 8. laneIdx : place dans son warp (0 a 31),
# warpIdx : numero du warp dans le bloc, warpSize : 32.
KERNEL k(INT[] r)
    r[threadIdx] = warpIdx * 100 + laneIdx
END

r = ZEROS(40)
LAUNCH k <<<1, 40>>> (r)
PRINT r[0]
PRINT r[31]
PRINT r[32]
PRINT r[39]
""", False),

    ("Demo 35 : bibliotheque (tri, statistiques, images) en quelques lignes", """
IMPORT tri
IMPORT statistiques
IMPORT images

v = [9, 3, 7, 1, 8, 2]
LAUNCH tri_i <<<1, 4>>> (v, 6)
PRINT v
PRINT etendue_i(v, 6)

notes = [12.0, 15.0, 9.0, 18.0]
PRINT moyenne_f(notes, 4)
PRINT ecart_type_f(notes, 4)

pixels = [0, 100, 200, 250]
LAUNCH luminosite <<<1, 256>>> (pixels, 40, 4)
PRINT pixels
""", False),
    ("Demo 36 : les fonctions de warp (WARP_SUM, WARP_BALLOT) : la somme d'un warp en UNE ligne", """
# Un warp = 32 threads consecutifs. WARP_SUM donne a chaque thread la somme des valeurs
# de son warp ; WARP_BALLOT donne un nombre dont le bit k vaut 1 si la voie k a dit oui.
# 40 threads = un warp de 32 + un warp de 8.
KERNEL somme_warps(INT[] v, INT[] par_warp, INT[] vote)
    x = v[threadIdx]
    s = WARP_SUM(x)
    pairs = WARP_BALLOT(x % 2 == 0)
    IF laneIdx == 0
        par_warp[warpIdx] = s
        vote[warpIdx] = pairs
    END
END

v = RANGE(40)
par_warp = ZEROS(2)
vote = ZEROS(2)
LAUNCH somme_warps <<<1, 40>>> (v, par_warp, vote)
PRINT par_warp
PRINT vote
""", False),
    ("Demo 37 : un WARP_xxx est la barriere d'un warp : toutes ses voies doivent y passer", """
# Si une partie des 32 voies saute le WARP_SUM, c'est un deadlock sur un vrai GPU.
KERNEL k(INT[] a)
    IF threadIdx < 16
        s = WARP_SUM(1)
        a[threadIdx] = s
    END
END

a = ZEROS(32)
LAUNCH k <<<1, 32>>> (a)
""", True),
    ("Demo 38 : (v2.13) un WARP_xxx dans un IF : chaque warp a sa propre barriere", """
# 96 threads = 3 warps. Le warp 0 additionne, le warp 1 prend le maximum, le warp 2 ne fait
# aucun WARP_xxx : les warps ne s'attendent pas entre eux (seul SYNC attend tout le bloc).
KERNEL k(INT[] v, INT[] r)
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
""", False),
]

# ---------- exemples a ecrire sur le disque (python kuc.py --exemples) ----------
EXEMPLES = {
    'bonjour': ("le plus petit programme : chaque thread dit qui il est", """\
# Un KERNEL est lance par plusieurs threads en meme temps.
KERNEL salut()
    PRINT threadIdx
END

LAUNCH salut <<<1, 4>>> ()
"""),
    'addition': ("additionner deux tableaux avec la bibliotheque (IMPORT vecteurs)", """\
IMPORT vecteurs

a = [1, 2, 3, 4]
b = [10, 20, 30, 40]
c = ZEROS(4)
LAUNCH add_i <<<1, 4>>> (a, b, c, 4)
PRINT c
"""),
    'fonctions': ("tes propres FUNC : un nombre, puis un tableau", """\
# Une FUNC calcule UNE valeur. Elle peut lire un tableau (INT[]) mais pas l'ecrire.
FUNC INT carre(INT x)
    RETURN x * x
END

FUNC INT somme_debut(INT[] v, INT n)
    total = 0
    k = 0
    WHILE k < n
        total = total + v[k]
        k = k + 1
    END
    RETURN total
END

KERNEL k(INT[] v, INT[] r)
    r[threadIdx] = carre(v[threadIdx]) + somme_debut(v, 2)
END

v = [1, 2, 3, 4]
r = ZEROS(4)
LAUNCH k <<<1, 4>>> (v, r)
PRINT r
PRINT carre(12)
"""),
    'maths': ("les FUNC de la bibliotheque (IMPORT maths, IMPORT tableaux)", """\
IMPORT maths
IMPORT tableaux

PRINT pgcd(84, 36)
PRINT puissance(3, 4)
PRINT borner_i(150, 0, 100)

v = [4, 9, 2, 7]
PRINT somme_i(v, 0, 4)
PRINT maximum_i(v, 4)
PRINT compter_i(v, 9, 4)

KERNEL k(INT[] v, INT[] r)
    r[threadIdx] = borner_i(v[threadIdx], 3, 8) + signe_i(v[threadIdx] - 5)
END
r = ZEROS(4)
LAUNCH k <<<1, 4>>> (v, r)
PRINT r
"""),
    'reduction': ("somme d'un tableau avec memoire partagee et SYNC (traduit en C par --c)", """\
KERNEL somme_bloc(INT[] entree, INT[] sortie)
    SHARED INT tmp[8]
    tmp[threadIdx] = entree[blockIdx * blockDim + threadIdx]
    SYNC
    pas = blockDim / 2
    WHILE pas > 0
        IF threadIdx < pas
            tmp[threadIdx] = tmp[threadIdx] + tmp[threadIdx + pas]
        END
        SYNC
        pas = pas / 2
    END
    IF threadIdx == 0
        sortie[blockIdx] = tmp[0]
    END
END

e = RANGE(1, 17)
s = ZEROS(2)
LAUNCH somme_bloc <<<2, 8>>> (e, s)
PRINT s
"""),
    'image': ("UINT8 : eclaircir des pixels sans jamais depasser 255", """\
KERNEL eclaircir(UINT8[] pixel, INT gain)
    pixel[threadIdx] = MIN(pixel[threadIdx] + gain, 255)
END

pixel = [0, 100, 200, 250]
LAUNCH eclaircir <<<1, 4>>> (pixel, 30)
PRINT pixel
"""),
    'matrices': ("produit de deux matrices 3 x 3 sur une grille 2D", """\
IMPORT matrices

a = [1, 2, 3, 4, 5, 6, 7, 8, 9]
b = [9, 8, 7, 6, 5, 4, 3, 2, 1]
c = ZEROS(9)
LAUNCH matmul_i <<<(1, 1), (3, 3)>>> (a, b, c, 3, 3, 3)
PRINT c
"""),
    'tuile': ("SHARED 2D : transposer une matrice 4 x 4 avec une tuile partagee", """\
# SHARED INT tuile[4][4] : 4 lignes, 4 colonnes, partagees par les 16 threads du bloc.
KERNEL transposer(INT[] a, INT[] b)
    SHARED INT tuile[4][4]
    tuile[threadIdx.y][threadIdx.x] = a[threadIdx.y * 4 + threadIdx.x]
    SYNC
    b[threadIdx.y * 4 + threadIdx.x] = tuile[threadIdx.x][threadIdx.y]
END

a = RANGE(16)
b = ZEROS(16)
LAUNCH transposer <<<1, (4, 4)>>> (a, b)
PRINT b
"""),
    'warps': ("les warps : 40 threads = un warp de 32 + un warp de 8", """\
KERNEL k(INT[] r)
    r[threadIdx] = warpIdx * 100 + laneIdx
END

r = ZEROS(40)
LAUNCH k <<<1, 40>>> (r)
PRINT r
"""),
    'tri': ("trier un tableau (IMPORT tri) puis le mesurer (IMPORT statistiques)", """\
IMPORT tri
IMPORT statistiques

v = [9, 3, 7, 1, 8, 2, 6, 4, 5, 0]
LAUNCH tri_i <<<1, 8>>> (v, 10)
PRINT v
PRINT est_trie_i(v, 10)
PRINT moyenne_i(v, 10)

notes = [12.0, 15.0, 9.0, 18.0]
PRINT moyenne_f(notes, 4)
PRINT ecart_type_f(notes, 4)
"""),
    'photo': ("traiter une petite image en UINT8 (IMPORT images) : luminosite, negatif, seuil", """\
IMPORT images

p = [0, 60, 128, 200, 255]
LAUNCH luminosite <<<1, 256>>> (p, 50, 5)
PRINT p
LAUNCH inverser <<<1, 256>>> (p, 5)
PRINT p
LAUNCH seuil <<<1, 256>>> (p, 128, 5)
PRINT p
"""),
    'opencl': ("un kernel pour GPU : teste ici, puis emets-le en OpenCL (--ecrire-opencl)", """\
# 1) python kuc.py exemples/opencl.kuc                       (l'emulateur verifie tout)
# 2) python kuc.py --comparer --opencl exemples/opencl.kuc   (le .cl tourne sur ton CPU)
# 3) python kuc.py --ecrire-opencl exemples/opencl.kuc       (ecrit opencl/somme_carres.cl)
IMPORT tableaux

KERNEL somme_carres(INT[] v, INT[] total, INT n)
    SHARED INT tmp[8]
    i = blockIdx * blockDim + threadIdx
    IF i < n
        tmp[threadIdx] = v[i] * v[i]
    END
    SYNC
    IF threadIdx == 0
        ATOMIC_ADD total[0], somme_i(tmp, 0, 8)
    END
END

v = RANGE(1, 17)
total = [0]
LAUNCH somme_carres <<<2, 8>>> (v, total, 16)
PRINT total
"""),
    'warp_somme': ("somme de 64 nombres avec WARP_SUM (un warp = 32 threads)", """\
# Chaque warp additionne ses 32 valeurs en UNE ligne ; le thread 0 additionne les 2 resultats.
# (WARP_SUM est une barriere pour son warp : toutes ses 32 voies doivent y passer.)
KERNEL somme_warps(INT[] v, INT[] total)
    SHARED INT parts[2]
    s = WARP_SUM(v[threadIdx])
    IF laneIdx == 0
        parts[warpIdx] = s
    END
    SYNC
    IF threadIdx == 0
        total[0] = parts[0] + parts[1]
    END
END

v = RANGE(1, 65)
total = [0]
LAUNCH somme_warps <<<1, 64>>> (v, total)
PRINT total
"""),
    'warp_par_warp': ("WARP_xxx dans un IF : 3 warps, chacun sa barriere (v2.13) -> [496, 63, 64]", """\
# 96 threads = 3 warps. Le warp 0 additionne, le warp 1 prend le maximum, le warp 2 ne fait
# aucun WARP_xxx : les warps ne s'attendent pas entre eux (seul SYNC attend tout le bloc).
# Essaie : remplace 'warpIdx == 0' par 'laneIdx < 16' -> WARP divergent (le warp n'est pas entier).
KERNEL k(INT[] v, INT[] r)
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
"""),
    'gros_tableau': ("un gros tableau (100 000 cases) : kernel puis boucle de l'hote (v2.13)", """\
# Mesure le temps :   python kuc.py gros_tableau.kuc
# Puis en C :         python kuc.py --c --temps gros_tableau.kuc
# Pour 300000 cases : change 100000 en 300000 (RANGE, ZEROS, dernier argument du LAUNCH) et 391 en 1172 blocs.
KERNEL carre(INT[] a, INT[] b, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        b[i] = a[i] * 2 + 1
    END
END

a = RANGE(100000)
b = ZEROS(100000)
LAUNCH carre <<<391, 256>>> (a, b, 100000)

s = 0
i = 0
WHILE i < LEN(b)
    s = s + b[i]
    i = i + 1
END
PRINT s
"""),
    'float32_gpu': ("FLOAT32 = vrai float : un .cl sans double, pour les GPU sans fp64 (v2.15)", """\
# FLOAT32 = simple precision, comme sur un GPU : chaque operation est arrondie a 32 bits.
# Teste :        python kuc.py float32_gpu.kuc
# Le .cl :       python kuc.py --ecrire-opencl float32_gpu.kuc   (puis ouvre opencl/saxpy32.cl :
#                du vrai "float", aucune ligne cl_khr_fp64)
# Verifie :      python kuc.py --comparer --opencl float32_gpu.kuc
KERNEL saxpy32(FLOAT32 alpha, FLOAT32[] x, FLOAT32[] y, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        y[i] = alpha * x[i] + y[i]
    END
END

x = [1.0, 2.0, 3.0, 4.0, 0.1, 0.2]
y = [10.0, 20.0, 30.0, 40.0, 0.3, 0.4]
LAUNCH saxpy32 <<<2, 3>>> (FLOAT32(0.5), x, y, 6)
PRINT y
"""),
    'appareil_reel': ("v2.17 : lancer le .cl sur le VRAI GPU/CPU OpenCL de l'appareil (C2)", """\
# Etape 1 : python kuc.py --sonde-opencl          (que sait faire ton telephone ?)
# Etape 2 : python kuc.py --opencl-reel appareil_reel.kuc
# L'emulateur calcule (la reference), puis le MEME kernel tourne en OpenCL sur l'appareil et on
# compare. S'il n'y a pas d'appareil, le programme le dit et garde le resultat de l'emulateur.
# Trois kernels : entiers, FLOAT32 (sans fp64), et reduction avec memoire locale + SYNC.
KERNEL addvec(INT[] a, INT[] b, INT[] c, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        c[i] = a[i] + b[i]
    END
END

KERNEL saxpy32(FLOAT32 alpha, FLOAT32[] x, FLOAT32[] y, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        y[i] = alpha * x[i] + y[i]
    END
END

KERNEL somme_bloc(INT[] entree, INT[] sortie)
    SHARED INT tmp[8]
    tmp[threadIdx] = entree[blockIdx * blockDim + threadIdx]
    SYNC
    pas = blockDim / 2
    WHILE pas > 0
        IF threadIdx < pas
            tmp[threadIdx] = tmp[threadIdx] + tmp[threadIdx + pas]
        END
        SYNC
        pas = pas / 2
    END
    IF threadIdx == 0
        sortie[blockIdx] = tmp[0]
    END
END

a = RANGE(16)
b = RANGE(100, 116)
c = ZEROS(16)
LAUNCH addvec <<<4, 4>>> (a, b, c, 16)
PRINT c

x = [1.0, 2.0, 3.0, 4.0, 0.1, 0.2]
y = [10.0, 20.0, 30.0, 40.0, 0.3, 0.4]
LAUNCH saxpy32 <<<2, 3>>> (FLOAT32(0.5), x, y, 6)
PRINT y

e = RANGE(1, 17)
s = ZEROS(2)
LAUNCH somme_bloc <<<2, 8>>> (e, s)
PRINT s
"""),
    'course': ("UNE ERREUR VOULUE : deux threads ecrivent dans la meme case", """\
# Le detecteur de courses doit protester. Corrige en ecrivant dans sortie[threadIdx].
KERNEL gagnant(INT[] sortie)
    sortie[0] = threadIdx
END

s = [0, 0, 0, 0]
LAUNCH gagnant <<<1, 4>>> (s)
PRINT s
"""),
    'vie': ('le jeu de la vie : un planeur avance dans une grille (CONTINUE, grille 2D)', """\
# Le jeu de la vie : une case est vivante (1) ou morte (0).
# A chaque tour, chaque case regarde ses 8 voisines (un thread par case) :
#   - une case vivante reste vivante avec 2 ou 3 voisines vivantes, sinon elle meurt ;
#   - une case morte devient vivante avec exactement 3 voisines vivantes.
# Ici, un " planeur " avance dans une grille de 6 x 6 (4 images : g0, g1, g2, g3). CONTINUE saute les voisines qui n'existent pas.
KERNEL etape(INT[] a, INT[] b)
    x = threadIdx.x
    y = threadIdx.y
    vivantes = 0
    FOR dy = 0 - 1 UNTIL 2
        FOR dx = 0 - 1 UNTIL 2
            IF dx == 0 AND dy == 0
                CONTINUE
            END
            nx = x + dx
            ny = y + dy
            IF nx < 0 OR nx > 5 OR ny < 0 OR ny > 5
                CONTINUE
            END
            vivantes = vivantes + a[ny * 6 + nx]
        END
    END
    moi = a[y * 6 + x]
    IF moi == 1 AND (vivantes == 2 OR vivantes == 3)
        b[y * 6 + x] = 1
    ELSE IF moi == 0 AND vivantes == 3
        b[y * 6 + x] = 1
    ELSE
        b[y * 6 + x] = 0
    END
END

g0 = ZEROS(36)
g1 = ZEROS(36)
g2 = ZEROS(36)
g3 = ZEROS(36)
g0[1] = 1
g0[8] = 1
g0[12] = 1
g0[13] = 1
g0[14] = 1

LAUNCH etape <<<1, (6, 6)>>> (g0, g1)
LAUNCH etape <<<1, (6, 6)>>> (g1, g2)
LAUNCH etape <<<1, (6, 6)>>> (g2, g3)

PRINT "image 0"
FOR r = 0 UNTIL 6
    d = r * 6
    PRINT g0[d]; g0[d + 1]; g0[d + 2]; g0[d + 3]; g0[d + 4]; g0[d + 5]
END
PRINT "image 1"
FOR r = 0 UNTIL 6
    d = r * 6
    PRINT g1[d]; g1[d + 1]; g1[d + 2]; g1[d + 3]; g1[d + 4]; g1[d + 5]
END
PRINT "image 2"
FOR r = 0 UNTIL 6
    d = r * 6
    PRINT g2[d]; g2[d + 1]; g2[d + 2]; g2[d + 3]; g2[d + 4]; g2[d + 5]
END
PRINT "image 3"
FOR r = 0 UNTIL 6
    d = r * 6
    PRINT g3[d]; g3[d + 1]; g3[d + 2]; g3[d + 3]; g3[d + 4]; g3[d + 5]
END
"""),
    'table': ('une table de multiplication, un thread par case (grille 2D)', """\
# Une table de multiplication : un thread par case (ligne y, colonne x).
# Grille 2D : l'indice dans le tableau est  y * largeur + x.
KERNEL table(INT[] t)
    x = threadIdx.x
    y = threadIdx.y
    t[y * 6 + x] = (x + 1) * (y + 1)
END

t = ZEROS(36)
LAUNCH table <<<1, (6, 6)>>> (t)

FOR ligne = 0 UNTIL 6
    d = ligne * 6
    PRINT t[d]; "\t"; t[d + 1]; "\t"; t[d + 2]; "\t"; t[d + 3]; "\t"; t[d + 4]; "\t"; t[d + 5]
END
"""),
    'premiers': ('les nombres premiers de 2 a 40, un thread par nombre (BREAK)', """\
# Quels nombres de 2 a 40 sont premiers ? Un thread teste un nombre.
# BREAK : des qu'un diviseur est trouve, le thread arrete de chercher.
KERNEL est_premier(INT[] ok)
    n = threadIdx.x + 2
    premier = 1
    d = 2
    WHILE d * d <= n
        IF n % d == 0
            premier = 0
            BREAK
        END
        d = d + 1
    END
    ok[threadIdx.x] = premier
END

ok = ZEROS(39)
LAUNCH est_premier <<<1, 39>>> (ok)

PRINT "Les nombres premiers de 2 a 40 :"
FOR i = 0 UNTIL 39
    IF ok[i] == 1
        PRINT i + 2
    END
END
"""),
    'collatz': ("la suite de Collatz : combien de pas jusqu'a 1 ? (WHILE et BREAK)", """\
# La suite de Collatz : si n est pair on le divise par 2, sinon on calcule 3 n + 1.
# On s'arrete quand on arrive a 1. Combien de pas pour chaque nombre de 1 a 16 ?
# (Personne ne sait prouver que tous les nombres arrivent a 1 : essaie d'autres valeurs !)
KERNEL pas(INT[] p)
    n = threadIdx.x + 1
    compte = 0
    WHILE 1 == 1
        IF n == 1
            BREAK
        END
        IF n % 2 == 0
            n = n / 2
        ELSE
            n = 3 * n + 1
        END
        compte = compte + 1
    END
    p[threadIdx.x] = compte
END

p = ZEROS(16)
LAUNCH pas <<<1, 16>>> (p)
PRINT "pas pour 1, 2, 3 ... 16 :"
PRINT p
"""),
    'mandelbrot': ("l'ensemble de Mandelbrot en entiers : un thread par point (WHILE et BREAK)", """\
# L'ensemble de Mandelbrot, en entiers : les nombres a virgule sont ecrits en « milliemes » (1000 = 1,0).
# Pour chaque point c = (cx, cy) on repete  z = z * z + c  en partant de z = 0.
# Si z s'eloigne trop (|z|^2 > 4), le point est « dehors » : BREAK arrete le calcul de ce thread tout de suite.
# On affiche le nombre de tours fait, de 0 a 9 (9 = jamais sorti, donc « dedans »).
# Un thread par point d'une image de 30 colonnes x 12 lignes.
# Lance avec : python kuc.py exemples/mandelbrot.kuc
KERNEL mandelbrot(INT[] image)
    px = threadIdx.x
    py = threadIdx.y
    cx = px * 3300 / 29 - 2300
    cy = py * 2400 / 11 - 1200
    zx = 0
    zy = 0
    tours = 0
    WHILE tours < 9
        zx2 = zx * zx / 1000
        zy2 = zy * zy / 1000
        IF zx2 + zy2 > 4000
            BREAK
        END
        nouveau_zx = zx2 - zy2 + cx
        zy = 2 * zx * zy / 1000 + cy
        zx = nouveau_zx
        tours = tours + 1
    END
    image[py * 30 + px] = tours
END

image = ZEROS(360)
LAUNCH mandelbrot <<<1, (30, 12)>>> (image)

FOR ligne = 0 UNTIL 12
    d = ligne * 30
    PRINT image[d]; " "; image[d + 1]; " "; image[d + 2]; " "; image[d + 3]; " "; image[d + 4]; " "; image[d + 5]; " "; image[d + 6]; " "; image[d + 7]; " "; image[d + 8]; " "; image[d + 9]; " "; image[d + 10]; " "; image[d + 11]; " "; image[d + 12]; " "; image[d + 13]; " "; image[d + 14]; " "; image[d + 15]; " "; image[d + 16]; " "; image[d + 17]; " "; image[d + 18]; " "; image[d + 19]; " "; image[d + 20]; " "; image[d + 21]; " "; image[d + 22]; " "; image[d + 23]; " "; image[d + 24]; " "; image[d + 25]; " "; image[d + 26]; " "; image[d + 27]; " "; image[d + 28]; " "; image[d + 29]
END
"""),
    'raytracer': ("un lancer de rayons (raytracer) : deux spheres eclairees, un thread par pixel, dessinees en ASCII", """\
# Un lancer de rayons (raytracer) en entiers : chaque thread est un pixel, lance un rayon depuis la camera
# et cherche la sphere la plus proche. Les nombres sont en « milliemes » (1000 = 1,0) : pas de FLOAT.
# La luminosite vient de l'angle entre la surface et la lumiere : le kernel range un chiffre de 0 (ciel) a 9 (tres
# eclaire), et le programme principal l'affiche avec le caractere correspondant de la rampe " .:-=+*#%@" (CAR).
# (La racine carree entiere est calculee par la methode de Newton.)
# Lance avec : python kuc.py exemples/raytracer.kuc
KERNEL rayons(INT[] sph, INT[] image)
    px = threadIdx.x
    py = threadIdx.y
    dx = (px - 22) * 45
    dy = (11 - py) * 90
    dz = 1000
    meilleur = 1000000000
    teinte = 0
    FOR s = 0 UNTIL 2
        cx = sph[s * 4]
        cy = sph[s * 4 + 1]
        cz = sph[s * 4 + 2]
        r = sph[s * 4 + 3]
        b = 0 - dx * cx - dy * cy - dz * cz
        a = dx * dx + dy * dy + dz * dz
        c = cx * cx + cy * cy + cz * cz - r * r
        disc = b * b - a * c
        IF disc >= 0
            x = disc
            y = (x + 1) / 2
            WHILE y < x
                x = y
                y = (x + disc / x) / 2
            END
            t = (0 - b - x) * 1000 / a
            IF t > 0 AND t < meilleur
                meilleur = t
                nx = (dx * t / 1000 - cx) * 1000 / r
                ny = (dy * t / 1000 - cy) * 1000 / r
                nz = (dz * t / 1000 - cz) * 1000 / r
                lum = (0 - 577 * nx + 577 * ny - 577 * nz) / 1000
                IF lum < 0
                    lum = 0
                END
                teinte = 1 + lum * 8 / 1000
            END
        END
    END
    image[py * 44 + px] = teinte
END

# deux spheres : x, y, z du centre et rayon, en milliemes
sph = [0, 0, 3000, 1500, 2000, -700, 3300, 500]
rampe = " .:-=+*#%@"
image = ZEROS(968)
LAUNCH rayons <<<1, (44, 22)>>> (sph, image)

FOR ligne = 0 UNTIL 22
    d = ligne * 44
    PRINT CAR(rampe, image[d]); CAR(rampe, image[d + 1]); CAR(rampe, image[d + 2]); CAR(rampe, image[d + 3]); CAR(rampe, image[d + 4]); CAR(rampe, image[d + 5]); CAR(rampe, image[d + 6]); CAR(rampe, image[d + 7]); CAR(rampe, image[d + 8]); CAR(rampe, image[d + 9]); CAR(rampe, image[d + 10]); CAR(rampe, image[d + 11]); CAR(rampe, image[d + 12]); CAR(rampe, image[d + 13]); CAR(rampe, image[d + 14]); CAR(rampe, image[d + 15]); CAR(rampe, image[d + 16]); CAR(rampe, image[d + 17]); CAR(rampe, image[d + 18]); CAR(rampe, image[d + 19]); CAR(rampe, image[d + 20]); CAR(rampe, image[d + 21]); CAR(rampe, image[d + 22]); CAR(rampe, image[d + 23]); CAR(rampe, image[d + 24]); CAR(rampe, image[d + 25]); CAR(rampe, image[d + 26]); CAR(rampe, image[d + 27]); CAR(rampe, image[d + 28]); CAR(rampe, image[d + 29]); CAR(rampe, image[d + 30]); CAR(rampe, image[d + 31]); CAR(rampe, image[d + 32]); CAR(rampe, image[d + 33]); CAR(rampe, image[d + 34]); CAR(rampe, image[d + 35]); CAR(rampe, image[d + 36]); CAR(rampe, image[d + 37]); CAR(rampe, image[d + 38]); CAR(rampe, image[d + 39]); CAR(rampe, image[d + 40]); CAR(rampe, image[d + 41]); CAR(rampe, image[d + 42]); CAR(rampe, image[d + 43])
END
"""),
    'mandelbrot_complexe': ("Mandelbrot avec le type COMPLEX (v2.35.0)", """\
# Mandelbrot avec le TYPE COMPLEX (v2.35.0)
# Un thread = un point c du plan ; on repete  z = z * z + c  tant que le module de z reste < 2.
# COMPLEX[] c : une liste de PAIRES entrelacees [re0, im0, re1, im1, ...] : c[i] est le complexe i.
# Dans le kernel :  z = COMPLEX(0.0, 0.0)   z * z + c[i]   ABS(z) (= module)   RE(z)   IM(z)   CONJ(z)
# Memes resultats en emulateur et en C (verifie par --comparer).
KERNEL mandel(INT[] iter, COMPLEX[] c, INT n, INT maxi)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        z = COMPLEX(0.0, 0.0)
        k = 0
        WHILE k < maxi AND ABS(z) < 2.0
            z = z * z + c[i]
            k = k + 1
        END
        iter[i] = k
    END
END

larg = 48
haut = 20
n = larg * haut
c = ZEROS(2 * n)
FOR y = 0 UNTIL haut
    FOR x = 0 UNTIL larg
        c[2 * (y * larg + x)] = -2.2 + x * 3.2 / larg
        c[2 * (y * larg + x) + 1] = -1.2 + y * 2.4 / haut
    END
END
iter = ZEROS(n)
LAUNCH mandel <<<(n + 63) / 64, 64>>> (iter, c, n, 60)

symboles = " .:-=+*#%@"
FOR y = 0 UNTIL haut
    ligne = ""
    FOR x = 0 UNTIL larg
        v = iter[y * larg + x]
        IF v >= 60
            ligne = ligne + "@"
        ELSE
            ligne = ligne + CAR(symboles, v * 8 / 60)
        END
    END
    PRINT ligne
END
"""),
    'mandelbrot_float32': ("Mandelbrot avec de vrais nombres a virgule : FLOAT32 et ses 4 regles", """\
# Mandelbrot avec de VRAIS nombres a virgule (FLOAT32), le meme dessin que la version en entiers.
# FLOAT32 = reel sur 32 bits : c'est ce que savent faire tous les GPU de telephone (meme sans « double »).
# Les 4 regles a retenir pour un kernel FLOAT32 :
#   1. Le kernel declare ses types :  KERNEL mandel(INT[] image)   (INT[], FLOAT32[], INT, FLOAT32...)
#   2. Un nombre ecrit avec une virgule (0.1) est un FLOAT (64 bits). Pour rester en 32 bits on l'enveloppe :
#      FLOAT32(0.1).  Melanger FLOAT32 et FLOAT donnerait du FLOAT (64 bits) : le GPU de ton telephone refuserait.
#   3. Un entier se convertit a la main :  FLOAT32(px).  (KuC ne le fait pas en silence.)
#   4. Une valeur a virgule redevient un entier avec INT(x) (elle est tronquee vers zero).
# Lance :  python kuc.py mandelbrot_float32.kuc            (emulateur)
#          python kuc.py mandelbrot_float32.kuc --opencl-reel   (sur le GPU : un petit ecart est normal en FLOAT32)
KERNEL mandel32(INT[] image)
    px = threadIdx.x
    py = threadIdx.y
    cx = FLOAT32(px) * FLOAT32(0.11) - FLOAT32(2.2)
    cy = FLOAT32(py) * FLOAT32(0.22) - FLOAT32(1.2)
    zx = FLOAT32(0.0)
    zy = FLOAT32(0.0)
    tours = 0
    WHILE tours < 9
        zx2 = zx * zx
        zy2 = zy * zy
        IF zx2 + zy2 > FLOAT32(4.0)
            BREAK
        END
        nouveau = zx2 - zy2 + cx
        zy = FLOAT32(2.0) * zx * zy + cy
        zx = nouveau
        tours = tours + 1
    END
    image[py * 30 + px] = tours
END

image = ZEROS(360)
LAUNCH mandel32 <<<1, (30, 12)>>> (image)

rampe = " .:-=+*#%@"
FOR ligne = 0 UNTIL 12
    d = ligne * 30
    PRINT CAR(rampe, image[d]); CAR(rampe, image[d + 1]); CAR(rampe, image[d + 2]); CAR(rampe, image[d + 3]); CAR(rampe, image[d + 4]); CAR(rampe, image[d + 5]); CAR(rampe, image[d + 6]); CAR(rampe, image[d + 7]); CAR(rampe, image[d + 8]); CAR(rampe, image[d + 9]); CAR(rampe, image[d + 10]); CAR(rampe, image[d + 11]); CAR(rampe, image[d + 12]); CAR(rampe, image[d + 13]); CAR(rampe, image[d + 14]); CAR(rampe, image[d + 15]); CAR(rampe, image[d + 16]); CAR(rampe, image[d + 17]); CAR(rampe, image[d + 18]); CAR(rampe, image[d + 19]); CAR(rampe, image[d + 20]); CAR(rampe, image[d + 21]); CAR(rampe, image[d + 22]); CAR(rampe, image[d + 23]); CAR(rampe, image[d + 24]); CAR(rampe, image[d + 25]); CAR(rampe, image[d + 26]); CAR(rampe, image[d + 27]); CAR(rampe, image[d + 28]); CAR(rampe, image[d + 29])
END
"""),
    'industrial_vision': ("controle qualite d'images : modele, defauts, rapport, images .png ecrites (maths, aleatoire, fichiers)", """\
# Industrial Vision : controle qualite sur des images (v2.32)
# Une chaine de fabrication produit des pieces. Pour chacune on compare la photo a un modele de reference,
# on repere les defauts, on classe la piece (OK / suspecte / DEFAUT) et on ecrit un rapport.
# Les photos sont fabriquees ici (une piece avec un trou, du bruit, des defauts tires au hasard) :
# pour tes vraies photos, remplace la fabrication par LIRE_IMAGE("ma_photo.png").
IMPORT aleatoire

# modele de reference : fond sombre, piece claire texturee, trou rond au centre
KERNEL modele(UINT8[] ref, INT larg)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    v = 40
    IF x >= 8 AND x < larg - 8 AND y >= 8 AND y < larg - 8
        v = 150 + (x * 3 + y * 5) % 16
        dx = x - larg / 2
        dy = y - larg / 2
        IF dx * dx + dy * dy < 36
            v = 40
        END
    END
    ref[y * larg + x] = v
END

# photos : le modele + un peu de bruit (rand) + un defaut carre (position et taille donnees)
KERNEL photos(UINT8[] ref, UINT8[] pieces, INT[] defx, INT[] defy, INT[] taille, INT larg)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    n = blockIdx.z
    s = rand_graine((n * larg + y) * larg + x, 2026)
    v = ref[y * larg + x] + rand_entier(s, 7) - 3
    IF x >= defx[n] AND x < defx[n] + taille[n] AND y >= defy[n] AND y < defy[n] + taille[n]
        v = v - 70
    END
    pieces[n * larg * larg + y * larg + x] = MAX(0, v)
END

# comparaison : un pixel est defectueux si la photo s'ecarte du modele de plus que le seuil
KERNEL comparer(UINT8[] ref, UINT8[] pieces, UINT8[] carte, INT32[] zones, INT larg, INT seuil)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    n = blockIdx.z
    d = ABS(pieces[n * larg * larg + y * larg + x] - ref[y * larg + x])
    carte[n * larg * larg + y * larg + x] = 0
    IF d > seuil
        carte[n * larg * larg + y * larg + x] = 255
        ATOMIC_ADD zones[n * 64 + (y / 8) * 8 + x / 8], 1
    END
END

larg = 64
nb = 6
ref = ZEROS(larg * larg)
pieces = ZEROS(nb * larg * larg)
carte = ZEROS(nb * larg * larg)
zones = ZEROS(nb * 64)

# defauts (position tiree au hasard, taille 0 = piece saine)
taille = [0, 2, 0, 5, 10, 3]
defx = ZEROS(nb)
defy = ZEROS(nb)
FOR n = 0 UNTIL nb
    defx[n] = 12 + rand_entier(rand_graine(n, 11), 36)
    defy[n] = 12 + rand_entier(rand_graine(n, 12), 36)
END

LAUNCH modele <<<(8, 8), (8, 8)>>> (ref, larg)
LAUNCH photos <<<(8, 8, nb), (8, 8)>>> (ref, pieces, defx, defy, taille, larg)
LAUNCH comparer <<<(8, 8, nb), (8, 8)>>> (ref, pieces, carte, zones, larg, 25)

PRINT ""
PRINT "=== RAPPORT DE CONTROLE ==="
PRINT "piece | pixels defectueux | zones touchees | decision"
FOR n = 0 UNTIL nb
    total = 0
    touchees = 0
    FOR z = 0 UNTIL 64
        total = total + zones[n * 64 + z]
        IF zones[n * 64 + z] > 0
            touchees = touchees + 1
        END
    END
    decision = "OK"
    IF total > 0
        decision = "suspecte"
    END
    IF total >= 10
        decision = "DEFAUT"
    END
    PRINT n, "    |", total, "    |", touchees, "    |", decision
END

# la piece 4 en petit : une case = une zone de 8 x 8 pixels (# = defaut)
PRINT ""
PRINT "Piece 4, zone par zone :"
FOR zy = 0 UNTIL 8
    ligne = ""
    FOR zx = 0 UNTIL 8
        IF zones[4 * 64 + zy * 8 + zx] > 0
            ligne = ligne + "# "
        ELSE
            ligne = ligne + ". "
        END
    END
    PRINT ligne
END

# images a regarder (les pieces empilees l'une sous l'autre) et le tableau chiffre
ECRIRE_IMAGE("vision_pieces.png", pieces, larg, larg * nb)
ECRIRE_IMAGE("vision_defauts.png", carte, larg, larg * nb)
ECRIRE_CSV("vision_zones.csv", zones, 64)
PRINT ""
PRINT "Fichiers ecrits : vision_pieces.png, vision_defauts.png, vision_zones.csv"
"""),
}


def ecrire_exemples(dossier='exemples'):
    """Ecrit les exemples dans dossier/ (un .kuc chacun) et explique comment les lancer."""
    os.makedirs(dossier, exist_ok=True)
    print(f"Exemples ecrits dans le dossier '{dossier}' :\n")
    for nom, (description, source) in EXEMPLES.items():
        chemin = os.path.join(dossier, nom + '.kuc')
        with open(chemin, 'w', encoding='utf-8') as f:
            f.write(source)
        print(f"  python kuc.py {chemin}")
        print(f"      {description}")
    print("\nAjoute --c pour le C, --comparer pour verifier que le C et l'emulateur sont d'accord.")
    print("Ouvre un .kuc dans ton editeur, change-le, relance : c'est comme ca qu'on apprend.")


def _type_param(t):
    return t if t else '?'


def lister_bibliotheque():
    """Affiche chaque module (kernels et FUNC) avec ses types."""
    for nom in sorted(BIBLIOTHEQUE):
        print(f"IMPORT {nom}")
        pres = _presentation_modules().get(nom)
        if pres:
            print("    # " + pres[0].split(". ")[0].rstrip(".") + "  (en savoir plus : python kuc.py --bibliotheque " + nom + ")")
        for n in Parser(lexer(BIBLIOTHEQUE[nom])).programme():
            if n[0] == 'kernel':
                params = ", ".join(f"{_type_param(t)} {p}" for p, t in n[2])
                print(f"    KERNEL {n[1]}({params})")
            elif n[0] == 'func':
                params = ", ".join(f"{t} {p}" for p, t in n[2])
                print(f"    FUNC {n[3]} {n[1]}({params})")
        print()


OPTIONS_CONNUES = ('--tokens', '--ast', '--sans-courses', '--c', '--omp', '--comparer',
                   '--ecrire-c', '--temps', '--version', '--aide', '--exemples',
                   '--bibliotheque', '--opencl', '--ecrire-opencl', '--opencl-reel',
                   '--sonde-opencl', '--opencl-seul', '--help', '--nouveautes', '--profil', '--suivre=THREAD', '--tours-max=NOMBRE', '--delai=SECONDES', '--memoire=MO',
                   '--pas-a-pas', '--point=LIGNE', '--verifier', '--formater', '--formater-ecrire', '--console',
                   '--tester-bibliotheque', '--essais=NOMBRE', '--graine=NOMBRE', '--jouer', '--lecteurs-audio')


def texte_aide():
    """Les commandes seulement : tout ce qui precede la premiere ligne NOUVEAUTES de l'en-tete du fichier."""
    return __doc__.split("NOUVEAUTES v", 1)[0].rstrip() + "\n"


def texte_nouveautes():
    """L'historique detaille : de la premiere ligne NOUVEAUTES jusqu'a la fin de l'en-tete."""
    return "NOUVEAUTES v" + __doc__.split("NOUVEAUTES v", 1)[1]


def lire_suivre(texte):
    """--suivre=5 (thread 5 du bloc 0) ; --suivre=2:5 (bloc 2, thread 5) ; --suivre=nom:2:5 (seulement ce kernel)."""
    modele = "--suivre=THREAD   ou   --suivre=BLOC:THREAD   ou   --suivre=KERNEL:BLOC:THREAD   (les numeros commencent a 0)"
    if not texte.startswith('='):
        raise ValueError("Il manque le numero du thread a suivre. Exemples : " + modele)
    morceaux = texte[1:].split(':')
    nom = None
    if len(morceaux) == 3:
        nom = morceaux.pop(0)
    try:
        nombres = [int(m) for m in morceaux]
        if len(nombres) not in (1, 2) or any(n < 0 for n in nombres):
            raise ValueError
    except ValueError:
        raise ValueError(f"Je ne comprends pas '--suivre{texte}'. Exemples : " + modele) from None
    bloc, thread = (0, nombres[0]) if len(nombres) == 1 else (nombres[0], nombres[1])
    return (nom, bloc, thread)


# =====================================================================================================================
#  OUTILS POUR DEVELOPPEURS (v2.34.13) : --formater, --verifier, --console. (--pas-a-pas est dans l'interprete.)
#  Aucun ne change le langage ni la facon dont un programme tourne.
# =====================================================================================================================
OUVRANTS = ('KERNEL', 'FUNC', 'IF', 'WHILE', 'FOR')


def _wav_encoder(echantillons, taux):
    """Les octets d'un fichier WAV mono 16 bits (valeurs ecretees entre -1.0 et 1.0)."""
    import io
    import wave
    from array import array
    pcm = array('h', (max(-32767, min(32767, int(round(float(v) * 32767.0)))) for v in echantillons))
    if sys.byteorder == 'big':
        pcm.byteswap()
    tampon = io.BytesIO()
    with wave.open(tampon, 'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(int(taux))
        f.writeframes(pcm.tobytes())
    return tampon.getvalue()


def _wav_decoder(octets, nom='WAV'):
    """(taux, liste de nombres de -1.0 a 1.0) : WAV 8 ou 16 bits, plusieurs voies = moyenne."""
    import io
    import wave
    from array import array
    try:
        with wave.open(io.BytesIO(octets), 'rb') as f:
            voies, larg, taux, n = f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes()
            brut = f.readframes(n)
    except (wave.Error, EOFError) as e:
        raise ErreurKuc(f"'{nom}' n'est pas un fichier WAV lisible ({e}) ; il faut un WAV non compresse (PCM)")
    if larg == 2:
        a = array('h')
        a.frombytes(brut[:len(brut) // 2 * 2])
        if sys.byteorder == 'big':
            a.byteswap()
        v = [x / 32768.0 for x in a]
    elif larg == 1:
        v = [(x - 128) / 128.0 for x in brut]
    else:
        raise ErreurKuc(f"'{nom}' : {8 * larg} bits par echantillon non pris en charge (utilise un WAV 8 ou 16 bits)")
    if voies > 1:
        v = [sum(v[i:i + voies]) / voies for i in range(0, len(v) - voies + 1, voies)]
    return taux, v


def ecrire_wav(chemin, echantillons, taux=44100):
    """v2.34.9 : ecrit un fichier WAV mono 16 bits. echantillons : liste de nombres entre -1.0 et 1.0 (le reste est ecrete)."""
    with open(chemin, 'wb') as f:
        f.write(_wav_encoder(echantillons, taux))


def lire_wav(chemin):
    """v2.34.9 : lit un fichier WAV (8 ou 16 bits ; plusieurs voies : moyenne). Rend (taux, liste de nombres de -1.0 a 1.0)."""
    with open(chemin, 'rb') as f:
        return _wav_decoder(f.read(), chemin)


def _mode_c_fft(mode_c):
    return True if mode_c is None else bool(mode_c)


_SRC_FFT_QUELCONQUE = """IMPORT fourier
LAUNCH bluestein_avant_f <<<(m + 63) / 64, 64>>> (re, im, ar, ai, br, bi, n, m, sens)
LAUNCH fft_f <<<1, 64>>> (ar, ai, m, 1)
LAUNCH fft_f <<<1, 64>>> (br, bi, m, 1)
LAUNCH produit_complexe_f <<<(m + 63) / 64, 64>>> (ar, ai, br, bi, m)
LAUNCH fft_f <<<1, 64>>> (ar, ai, m, -1)
LAUNCH bluestein_apres_f <<<(n + 63) / 64, 64>>> (ar, ai, re, im, n, sens)
"""
_SRC_FFT_PUISSANCE = """IMPORT fourier
LAUNCH fft_f <<<1, 64>>> (re, im, n, sens)
"""
_SRC_FFT2 = """IMPORT fourier
LAUNCH fft_lignes_f <<<hauteur, 64>>> (re, im, largeur, sens)
LAUNCH transposer_complexe_f <<<(largeur * hauteur + 63) / 64, 64>>> (re, im, tr, ti, largeur, hauteur)
LAUNCH fft_lignes_f <<<largeur, 64>>> (tr, ti, hauteur, sens)
LAUNCH transposer_complexe_f <<<(largeur * hauteur + 63) / 64, 64>>> (tr, ti, re, im, hauteur, largeur)
"""


def _est_puissance_de_deux(n):
    return n >= 1 and n & (n - 1) == 0


def _nombres_fft(nom, valeurs, n=None):
    try:
        v = [float(x) for x in valeurs]
    except (TypeError, ValueError):
        raise ErreurKuc(f"fft : '{nom}' doit etre une liste de nombres")
    if n is not None and len(v) != n:
        raise ErreurKuc(f"fft : 're' et 'im' doivent avoir le meme nombre de cases ({n} contre {len(v)})")
    return v


def fft(re, im=None, inverse=False, mode_c=None):
    """v2.34.20 : transformee de Fourier de TAILLE QUELCONQUE. Rend (re, im), deux nouvelles listes.

        re2, im2 = kuc.fft(signal)                    # signal reel : 'im' est facultatif (des zeros)
        signal, zeros = kuc.fft(re2, im2, inverse=True)   # l'inverse (divisee par n) redonne le signal

    n = puissance de 2 : la FFT du module fourier (fft_f). Autre n (100, 1000, 44100...) : algorithme de
    Bluestein, tout en KuC (fft_f + 4 kernels de plus), donc memes chiffres dans l'emulateur et en C.
    Les erreurs d'arrondi restent de l'ordre de 1e-12 en valeur relative pour quelques milliers de cases."""
    re = _nombres_fft('re', re)
    n = len(re)
    im = [0.0] * n if im is None else _nombres_fft('im', im, n)
    if n == 0:
        return [], []
    sens = -1 if inverse else 1
    if n == 1:
        return re, im
    s = Session(_SRC_FFT_PUISSANCE if _est_puissance_de_deux(n) else _SRC_FFT_QUELCONQUE, mode_c=_mode_c_fft(mode_c))
    try:
        s.definir('re', re)
        s.definir('im', im)
        s.definir('n', n)
        s.definir('sens', sens)
        if not _est_puissance_de_deux(n):
            m = 1
            while m < 2 * n - 1:
                m *= 2
            s.definir('m', m)
            for nom in ('ar', 'ai', 'br', 'bi'):
                s.definir(nom, [0.0] * m)
        s.appeler()
        return s.lire('re'), s.lire('im')
    finally:
        s.fermer()


def fft2(re, im, largeur, hauteur, inverse=False, mode_c=None):
    """v2.34.20 : transformee de Fourier en 2 DIMENSIONS d'une image de largeur x hauteur cases (ligne apres ligne).
    largeur et hauteur doivent etre des puissances de 2 (8, 64, 256...). Rend (re, im). 'inverse' redonne l'image."""
    for nom, v in (('largeur', largeur), ('hauteur', hauteur)):
        if isinstance(v, bool) or not isinstance(v, int) or not _est_puissance_de_deux(v):
            raise ErreurKuc(f"fft2 : {nom} doit etre une puissance de 2 (1, 2, 4, 8, 16...), pas {v!r}")
    n = largeur * hauteur
    re = _nombres_fft('re', re)
    if len(re) != n:
        raise ErreurKuc(f"fft2 : 're' doit avoir largeur x hauteur = {n} cases (il en a {len(re)})")
    im = [0.0] * n if im is None else _nombres_fft('im', im, n)
    s = Session(_SRC_FFT2, mode_c=_mode_c_fft(mode_c))
    try:
        s.definir('re', re)
        s.definir('im', im)
        s.definir('tr', [0.0] * n)
        s.definir('ti', [0.0] * n)
        s.definir('largeur', largeur)
        s.definir('hauteur', hauteur)
        s.definir('sens', -1 if inverse else 1)
        s.appeler()
        return s.lire('re'), s.lire('im')
    finally:
        s.fermer()


def _son_ecrire(nom, tab, taux):
    nom = _nom_fichier(nom, True)
    if not nom.lower().endswith('.wav'):
        raise ErreurKuc(f"ECRIRE_SON : le nom doit finir par .wav (pas '{nom}')")
    if not isinstance(tab, list):
        raise ErreurKuc("ECRIRE_SON attend un tableau de nombres (un son : -1.0 a 1.0)")
    if isinstance(taux, bool) or not isinstance(taux, int) or not 1000 <= taux <= 400000:
        raise ErreurKuc("ECRIRE_SON : le taux (echantillons par seconde) est un entier de 1000 a 400000, par exemple 44100")
    try:
        octets = _wav_encoder(tab, taux)
    except (TypeError, ValueError, OverflowError):
        raise ErreurKuc("ECRIRE_SON : le tableau ne doit contenir que des nombres")
    try:
        with open(nom, 'wb') as f:
            f.write(octets)
    except OSError as e:
        raise ErreurKuc(f"ecriture impossible de '{nom}' : {e.strerror or e}")
    return len(tab)


def _android():
    return 'ANDROID_ROOT' in os.environ or 'ANDROID_DATA' in os.environ


def _lancer_commande(cmd, attendre):
    """Lance une commande ; True si elle a demarre et rendu 0 (en attendant sa fin si 'attendre')."""
    import subprocess
    try:
        if attendre:
            r = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3600)
            return r.returncode == 0
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, timeout=20)
        sortie = (r.stdout + r.stderr).decode('utf-8', 'replace')
        return r.returncode == 0 and 'Error' not in sortie and 'Exception' not in sortie
    except (OSError, subprocess.SubprocessError):
        return False


def _jouer_jnius(chemin, attendre):
    """MediaPlayer d'Android (peut exiger un contexte que Pydroid3 ne donne pas)."""
    from jnius import autoclass                      # present dans certaines installations Android
    mp = autoclass('android.media.MediaPlayer')()
    mp.setDataSource(os.path.abspath(chemin))
    mp.prepare()
    mp.start()
    if attendre:
        while mp.isPlaying():
            time.sleep(0.05)
        mp.release()
    return True


def _jouer_audiotrack(chemin, attendre):
    """v2.34.21 : AudioTrack d'Android : on lui donne directement les echantillons (pas de fichier a ouvrir, pas de contexte)."""
    from jnius import autoclass
    taux, v = lire_wav(chemin)
    pcm = [max(-32768, min(32767, int(round(x * 32767.0)))) for x in v]
    AudioTrack = autoclass('android.media.AudioTrack')
    mini = AudioTrack.getMinBufferSize(taux, 4, 2)           # 4 = CHANNEL_OUT_MONO, 2 = ENCODING_PCM_16BIT
    if mini <= 0:
        raise RuntimeError(f"getMinBufferSize a rendu {mini}")
    piste = AudioTrack(3, taux, 4, 2, max(mini, 8192), 1)    # 3 = STREAM_MUSIC, 1 = MODE_STREAM
    try:
        piste.play()
        pas = 4096
        for i in range(0, len(pcm), pas):
            morceau = pcm[i:i + pas]
            piste.write(morceau, 0, len(morceau))
        piste.stop()
    finally:
        piste.release()
    return True


def _jouer_pygame(chemin, attendre):
    """v2.34.22 : pygame.mixer (utilise par beaucoup de jeux Pydroid3 ; marche aussi sur PC)."""
    import pygame
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    canal = pygame.mixer.Sound(os.path.abspath(chemin)).play()
    if attendre and canal is not None:
        while canal.get_busy():
            time.sleep(0.05)
    return True


def _jouer_winsound(chemin, attendre):
    import winsound
    winsound.PlaySound(os.path.abspath(chemin), winsound.SND_FILENAME | (0 if attendre else winsound.SND_ASYNC))
    return True


def _lecteurs_audio(chemin):
    """La liste des moyens de jouer un WAV, dans l'ordre d'essai : [(nom, fonction(attendre) -> True si joue)]."""
    import shutil
    ab = os.path.abspath(chemin)
    lecteurs = []
    perso = os.environ.get('KUC_LECTEUR', '').strip()
    if perso:
        import shlex
        cmd = [a.replace('{fichier}', ab) for a in shlex.split(perso)]
        if not any('{fichier}' in a for a in shlex.split(perso)):
            cmd.append(ab)
        lecteurs.append(('KUC_LECTEUR', lambda attendre, c=cmd: _lancer_commande(c, True)))
    if _android():
        lecteurs.append(('Android (pyjnius, AudioTrack)', lambda attendre: _jouer_audiotrack(chemin, attendre)))
        lecteurs.append(('Android (pyjnius, MediaPlayer)', lambda attendre: _jouer_jnius(chemin, attendre)))
        if shutil.which('termux-media-player'):
            lecteurs.append(('termux-media-player', lambda attendre: _lancer_commande(['termux-media-player', 'play', ab], True)))
        am = shutil.which('am') or ('/system/bin/am' if os.path.exists('/system/bin/am') else None)
        if am:
            lecteurs.append(('Android (am start, ouvre le lecteur du telephone)', lambda attendre, a=am: _lancer_commande(
                [a, 'start', '-a', 'android.intent.action.VIEW', '-d', 'file://' + ab, '-t', 'audio/x-wav'], False)))
    try:
        import importlib.util
        if importlib.util.find_spec('pygame') is not None:
            lecteurs.append(('pygame (mixer)', lambda attendre: _jouer_pygame(chemin, attendre)))
    except (ImportError, ValueError):
        pass
    if sys.platform == 'win32':
        lecteurs.append(('Windows (winsound)', lambda attendre: _jouer_winsound(chemin, attendre)))
    for nom, args in (('afplay', ['afplay']), ('paplay', ['paplay']), ('aplay', ['aplay', '-q']), ('play (sox)', ['play', '-q']),
                      ('ffplay', ['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet']), ('mpv', ['mpv', '--no-video', '--really-quiet']),
                      ('cvlc', ['cvlc', '--play-and-exit', '--quiet'])):
        if shutil.which(args[0]):
            lecteurs.append((nom, lambda attendre, a=args: _lancer_commande(a + [ab], True)))
    return lecteurs


def lecteurs_audio():
    """v2.34.20 : les noms des moyens de jouer un son trouves sur cet appareil (liste vide : aucun)."""
    return [nom for nom, _ in _lecteurs_audio('x.wav')]


def jouer(son, taux=44100, attendre=True):
    """v2.34.20 : JOUE un son. 'son' = le nom d'un fichier WAV, ou une liste de nombres de -1.0 a 1.0 (avec 'taux').
    Rend le nom du moyen utilise. attendre=True : rend la main quand le son est fini (si le moyen sait le dire).

        kuc.jouer("a.wav")
        kuc.jouer(mon_son, 44100)

    Les moyens essayes, dans l'ordre : la commande de la variable KUC_LECTEUR (ex. KUC_LECTEUR="mon_lecteur {fichier}"),
    puis sur Android : pyjnius/MediaPlayer, termux-media-player, `am start` (ouvre le lecteur du telephone) ; sur Windows :
    winsound ; ailleurs : afplay, paplay, aplay, play, ffplay, mpv, cvlc. Si aucun ne marche, une erreur dit quoi faire."""
    temporaire = None
    if isinstance(son, (str, os.PathLike)):
        chemin = os.fspath(son)
        if not os.path.exists(chemin):
            raise ErreurKuc(f"jouer : le fichier '{chemin}' n'existe pas")
    else:
        chemin = temporaire = '_kuc_jouer.wav'
        ecrire_wav(chemin, son, taux)
    essais = []
    try:
        for nom, f in _lecteurs_audio(chemin):
            try:
                if f(attendre):
                    if temporaire and not nom.startswith('Android (am'):
                        os.remove(temporaire)
                    return nom
                essais.append(f"{nom} : n'a pas marche")
            except Exception as e:                          # un lecteur qui plante ne doit pas empecher les suivants
                essais.append(f"{nom} : {type(e).__name__}: {str(e).strip().splitlines()[0][:150] if str(e).strip() else '(sans message)'}")
    finally:
        pass
    raise ErreurKuc(
        f"jouer : aucun moyen de jouer '{chemin}' sur cet appareil" + (" (essais : " + " ; ".join(essais) + ")" if essais else "")
        + "."
        + ("\nPydroid3 : le son marche seulement dans un PROGRAMME lance avec le bouton ▶ de l'editeur (pas dans le Terminal), et dont une ligne "
           "est « import pygame ». Modele : exemples/jouer_un_son.py."
           if any(('JNIEnv' in e or 'SDL_main' in e) for e in essais) else "")
        + "\nLe fichier est ecrit : ouvre-le avec ta galerie ou ton lecteur de musique. Pour le jouer depuis KuC, donne ta commande "
          "de lecture dans KUC_LECTEUR (ex. os.environ['KUC_LECTEUR'] = 'ta_commande {fichier}'). Voir docs/TUTORIEL_5.md.")


def _avi_pcm(son):
    from array import array
    pcm = array('h', (max(-32767, min(32767, int(round(float(v) * 32767.0)))) for v in son))
    if sys.byteorder == 'big':
        pcm.byteswap()
    return pcm.tobytes()


def ecrire_avi(chemin, images, largeur, hauteur, fps=25, canaux=1, son=None, taux_son=44100, jpeg=0):
    """v2.34.10 : ecrit une VIDEO au format AVI, sans codec a installer.
    images : suite d'images ; chaque image = liste (ou bytes) de largeur*hauteur*canaux nombres de 0 a 255
             (canaux = 1 : gris ; canaux = 3 : rouge, vert, bleu de chaque pixel l'un derriere l'autre).
    son    : liste de nombres de -1.0 a 1.0 (mono), facultative ; taux_son = echantillons par seconde.
    jpeg   : 0 = images brutes (lourdes, toujours lisibles) ; 1 a 100 = qualite JPEG (necessite PIL ; fichier 10 a 30 fois plus leger)."""
    import struct
    largeur, hauteur, fps, canaux = int(largeur), int(hauteur), int(fps), int(canaux)
    if canaux not in (1, 3):
        raise ErreurKuc("ecrire_avi : canaux = 1 (gris) ou 3 (rouge, vert, bleu)")
    if largeur <= 0 or hauteur <= 0 or not 1 <= fps <= 240:
        raise ErreurKuc("ecrire_avi : largeur, hauteur > 0 et 1 <= fps <= 240")
    images = list(images)
    if not images:
        raise ErreurKuc("ecrire_avi : il faut au moins une image")
    taille = largeur * hauteur * canaux
    Image = None
    if jpeg:
        try:
            from PIL import Image
        except ImportError:
            raise ErreurKuc("ecrire_avi : jpeg demande PIL (pip install pillow) ; sans PIL, mets jpeg=0 (images brutes)")
    ligne_octets = (largeur * (3 if canaux == 3 else 1) + 3) // 4 * 4
    cadres = []
    for n, im in enumerate(images):
        if len(im) != taille:
            raise ErreurKuc(f"ecrire_avi : l'image {n} a {len(im)} nombres, il en faut {taille} (largeur x hauteur x canaux)")
        if isinstance(im, (bytes, bytearray)):
            b = bytes(im)
        else:
            try:
                b = bytes(im)                     # v2.34.19 : voie rapide (entiers 0..255), 50 a 100 fois plus vite
            except (ValueError, TypeError):
                b = bytes(max(0, min(255, int(v))) for v in im)     # nombres decimaux ou hors de 0..255 : tronques et bornes
        if jpeg:
            import io
            pil = Image.frombytes('L' if canaux == 1 else 'RGB', (largeur, hauteur), b)
            if canaux == 1:
                pil = pil.convert('RGB')
            tampon = io.BytesIO()
            pil.save(tampon, 'JPEG', quality=int(jpeg))
            cadres.append(tampon.getvalue())
        else:                                     # DIB : de bas en haut, BGR, lignes alignees sur 4 octets
            lignes = []
            for y in range(hauteur - 1, -1, -1):
                ligne = b[y * largeur * canaux:(y + 1) * largeur * canaux]
                if canaux == 3:
                    ligne = bytearray(ligne)
                    ligne[0::3], ligne[2::3] = ligne[2::3], ligne[0::3]
                lignes.append(bytes(ligne) + b'\x00' * (ligne_octets - len(ligne)))
            cadres.append(b''.join(lignes))
    nb = len(cadres)
    audio = []
    if son is not None:
        pcm = _avi_pcm(son)
        taux_son = int(taux_son)
        par_image = max(1, taux_son // fps) * 2
        for n in range(nb):
            audio.append(pcm[n * par_image:(n + 1) * par_image] if n < nb - 1 else pcm[n * par_image:])
    def chunk(ident, donnees):
        return ident + struct.pack('<I', len(donnees)) + donnees + (b'\x00' if len(donnees) % 2 else b'')
    def liste(genre, contenu):
        return b'LIST' + struct.pack('<I', len(contenu) + 4) + genre + contenu
    if jpeg:
        bih = struct.pack('<IiiHH4sIiiII', 40, largeur, hauteur, 1, 24, b'MJPG', largeur * hauteur * 3, 0, 0, 0, 0)
        palette = b''
        fourcc = b'MJPG'
    else:
        bits = 24 if canaux == 3 else 8
        bih = struct.pack('<IiiHHIIiiII', 40, largeur, hauteur, 1, bits, 0, ligne_octets * hauteur, 0, 0,
                          256 if canaux == 1 else 0, 0)
        palette = b''.join(bytes((i, i, i, 0)) for i in range(256)) if canaux == 1 else b''
        fourcc = b'DIB '
    plus_gros = max(len(c) for c in cadres)
    flux = 2 if son is not None else 1
    avih = struct.pack('<IIIIIIIIIIIIII', 1000000 // fps, plus_gros * fps, 0, 0x10, nb, 0, flux, plus_gros + 8192,
                       largeur, hauteur, 0, 0, 0, 0)
    strh_v = struct.pack('<4s4sIHHIIIIIIII4h', b'vids', fourcc, 0, 0, 0, 0, 1, fps, 0, nb, plus_gros, 0xFFFFFFFF, 0,
                         0, 0, largeur, hauteur)
    entete = chunk(b'avih', avih) + liste(b'strl', chunk(b'strh', strh_v) + chunk(b'strf', bih + palette))
    if son is not None:
        nech = len(pcm) // 2
        wfx = struct.pack('<HHIIHH', 1, 1, taux_son, taux_son * 2, 2, 16)
        strh_a = struct.pack('<4sIIHHIIIIIIII4h', b'auds', 0, 0, 0, 0, 0, 1, taux_son, 0, nech, taux_son * 2, 0xFFFFFFFF, 2,
                             0, 0, 0, 0)
        entete += liste(b'strl', chunk(b'strh', strh_a) + chunk(b'strf', wfx))
    morceaux, index, decalage = [], [], 4              # decalage : depuis le mot 'movi'
    ident_v = b'00dc' if jpeg else b'00db'
    for n in range(nb):
        for ident, donnees in ((ident_v, cadres[n]), (b'01wb', audio[n] if son is not None else None)):
            if donnees is None:
                continue
            c = chunk(ident, donnees)
            index.append(ident + struct.pack('<III', 0x10, decalage, len(donnees)))
            morceaux.append(c)
            decalage += len(c)
    movi = liste(b'movi', b''.join(morceaux))
    corps = b'AVI ' + liste(b'hdrl', entete) + movi + chunk(b'idx1', b''.join(index))
    try:
        with open(chemin, 'wb') as f:
            f.write(b'RIFF' + struct.pack('<I', len(corps)) + corps)
    except OSError as e:
        raise ErreurKuc(f"ecriture impossible de '{chemin}' : {e.strerror or e}")
    return nb


class _VideoEnCours:
    """v2.38.0 : une video AVI ecrite IMAGE PAR IMAGE (OUVRIR_VIDEO / AJOUTER_IMAGE / FERMER_VIDEO). Chaque image est codee tout de suite et rangee
    dans un fichier temporaire (la memoire ne retient que sa taille) ; a la fermeture on assemble l'AVI, avec le son si on en donne un.
    Le fichier obtenu est exactement celui que ferait kuc.ecrire_avi avec les memes images."""

    def __init__(self, nom, largeur, hauteur, fps, canaux, qualite):
        self.nom, self.largeur, self.hauteur, self.fps, self.canaux = nom, largeur, hauteur, fps, canaux
        self.jpeg = qualite
        self.tailles = []
        self.temp = nom + '.part'
        try:
            self.f = open(self.temp, 'wb')
        except OSError as e:
            raise ErreurKuc(f"OUVRIR_VIDEO : ecriture impossible de '{nom}' : {e.strerror or e}")

    def ajouter(self, tab):
        import struct
        taille = self.largeur * self.hauteur * self.canaux
        if not isinstance(tab, list):
            raise ErreurKuc("AJOUTER_IMAGE attend un tableau de nombres de 0 a 255 (largeur x hauteur x canaux valeurs)")
        if len(tab) != taille:
            raise ErreurKuc(f"AJOUTER_IMAGE : l'image a {len(tab)} nombres, il en faut {taille} (largeur x hauteur x canaux)")
        try:
            b = bytes(tab)
        except (ValueError, TypeError):
            try:
                b = bytes(max(0, min(255, int(v))) for v in tab)
            except (TypeError, ValueError, OverflowError):
                raise ErreurKuc("AJOUTER_IMAGE : le tableau ne doit contenir que des nombres")
        if self.jpeg:
            import io
            from PIL import Image
            pil = Image.frombytes('L' if self.canaux == 1 else 'RGB', (self.largeur, self.hauteur), b)
            if self.canaux == 1:
                pil = pil.convert('RGB')
            tampon = io.BytesIO()
            pil.save(tampon, 'JPEG', quality=int(self.jpeg))
            cadre = tampon.getvalue()
        else:
            ligne_octets = (self.largeur * (3 if self.canaux == 3 else 1) + 3) // 4 * 4
            lignes = []
            for y in range(self.hauteur - 1, -1, -1):
                ligne = b[y * self.largeur * self.canaux:(y + 1) * self.largeur * self.canaux]
                if self.canaux == 3:
                    ligne = bytearray(ligne)
                    ligne[0::3], ligne[2::3] = ligne[2::3], ligne[0::3]
                lignes.append(bytes(ligne) + b'\x00' * (ligne_octets - len(ligne)))
            cadre = b''.join(lignes)
        try:
            self.f.write(cadre)
        except OSError as e:
            raise ErreurKuc(f"AJOUTER_IMAGE : ecriture impossible : {e.strerror or e}")
        self.tailles.append(len(cadre))
        return len(self.tailles)

    def abandonner(self):
        try:
            self.f.close()
        except OSError:
            pass
        try:
            os.remove(self.temp)
        except OSError:
            pass

    def terminer(self, son=None, taux_son=44100):
        import struct
        self.f.close()
        nb = len(self.tailles)
        if nb == 0:
            self.abandonner()
            raise ErreurKuc("FERMER_VIDEO : il faut au moins une image (AJOUTER_IMAGE)")
        largeur, hauteur, fps, canaux, jpeg = self.largeur, self.hauteur, self.fps, self.canaux, self.jpeg
        ligne_octets = (largeur * (3 if canaux == 3 else 1) + 3) // 4 * 4
        audio = []
        if son is not None:
            pcm = _avi_pcm(son)
            par_image = max(1, int(taux_son) // fps) * 2
            for n in range(nb):
                audio.append(pcm[n * par_image:(n + 1) * par_image] if n < nb - 1 else pcm[n * par_image:])

        def chunk_tete(ident, longueur):
            return ident + struct.pack('<I', longueur)

        def chunk(ident, donnees):
            return ident + struct.pack('<I', len(donnees)) + donnees + (b'\x00' if len(donnees) % 2 else b'')

        def liste(genre, contenu):
            return b'LIST' + struct.pack('<I', len(contenu) + 4) + genre + contenu
        if jpeg:
            bih = struct.pack('<IiiHH4sIiiII', 40, largeur, hauteur, 1, 24, b'MJPG', largeur * hauteur * 3, 0, 0, 0, 0)
            palette = b''
            fourcc = b'MJPG'
        else:
            bits = 24 if canaux == 3 else 8
            bih = struct.pack('<IiiHHIIiiII', 40, largeur, hauteur, 1, bits, 0, ligne_octets * hauteur, 0, 0,
                              256 if canaux == 1 else 0, 0)
            palette = b''.join(bytes((i, i, i, 0)) for i in range(256)) if canaux == 1 else b''
            fourcc = b'DIB '
        plus_gros = max(self.tailles)
        flux = 2 if son is not None else 1
        avih = struct.pack('<IIIIIIIIIIIIII', 1000000 // fps, plus_gros * fps, 0, 0x10, nb, 0, flux, plus_gros + 8192,
                           largeur, hauteur, 0, 0, 0, 0)
        strh_v = struct.pack('<4s4sIHHIIIIIIII4h', b'vids', fourcc, 0, 0, 0, 0, 1, fps, 0, nb, plus_gros, 0xFFFFFFFF, 0,
                             0, 0, largeur, hauteur)
        entete = chunk(b'avih', avih) + liste(b'strl', chunk(b'strh', strh_v) + chunk(b'strf', bih + palette))
        if son is not None:
            nech = len(pcm) // 2
            wfx = struct.pack('<HHIIHH', 1, 1, int(taux_son), int(taux_son) * 2, 2, 16)
            strh_a = struct.pack('<4sIIHHIIIIIIII4h', b'auds', 0, 0, 0, 0, 0, 1, int(taux_son), 0, nech, int(taux_son) * 2,
                                 0xFFFFFFFF, 2, 0, 0, 0, 0)
            entete += liste(b'strl', chunk(b'strh', strh_a) + chunk(b'strf', wfx))
        ident_v = b'00dc' if jpeg else b'00db'
        index, decalage, taille_movi = [], 4, 4
        for n in range(nb):
            lv = self.tailles[n]
            index.append(ident_v + struct.pack('<III', 0x10, decalage, lv))
            decalage += 8 + lv + (lv % 2)
            if son is not None:
                la = len(audio[n])
                index.append(b'01wb' + struct.pack('<III', 0x10, decalage, la))
                decalage += 8 + la + (la % 2)
        taille_movi = decalage                     # 'movi' + tous les chunks
        idx1 = chunk(b'idx1', b''.join(index))
        hdrl = liste(b'hdrl', entete)
        total = 4 + len(hdrl) + (8 + taille_movi) + len(idx1)
        try:
            with open(self.nom, 'wb') as out, open(self.temp, 'rb') as src:
                out.write(b'RIFF' + struct.pack('<I', total) + b'AVI ' + hdrl)
                out.write(b'LIST' + struct.pack('<I', taille_movi) + b'movi')
                for n in range(nb):
                    lv = self.tailles[n]
                    out.write(ident_v + struct.pack('<I', lv) + src.read(lv) + (b'\x00' if lv % 2 else b''))
                    if son is not None:
                        out.write(chunk(b'01wb', audio[n]))
                out.write(idx1)
        except OSError as e:
            raise ErreurKuc(f"ecriture impossible de '{self.nom}' : {e.strerror or e}")
        finally:
            try:
                os.remove(self.temp)
            except OSError:
                pass
        return nb


_VIDEO = [None]                 # la video en cours d'ecriture (OUVRIR_VIDEO ... FERMER_VIDEO) : une seule a la fois


def _video_appel(nom, args):
    if nom == 'OUVRIR_VIDEO':
        if len(args) not in (5, 6):
            raise ErreurKuc("OUVRIR_VIDEO attend 5 arguments : OUVRIR_VIDEO(\"film.avi\", largeur, hauteur, images_par_seconde, canaux)")
        chemin = _nom_fichier(args[0], True)
        if not chemin.lower().endswith('.avi'):
            raise ErreurKuc(f"OUVRIR_VIDEO : le nom doit finir par .avi (pas '{chemin}')")
        larg, haut, fps, canaux = args[1:5]
        for v in (larg, haut, fps, canaux):
            if isinstance(v, bool) or not isinstance(v, int):
                raise ErreurKuc("OUVRIR_VIDEO : largeur, hauteur, images par seconde et canaux sont des entiers")
        if larg <= 0 or haut <= 0 or larg * haut > 16_000_000:
            raise ErreurKuc("OUVRIR_VIDEO : largeur et hauteur doivent etre > 0 (au plus 16 millions de pixels)")
        if not 1 <= fps <= 240:
            raise ErreurKuc("OUVRIR_VIDEO : les images par seconde vont de 1 a 240")
        if canaux not in (1, 3):
            raise ErreurKuc("OUVRIR_VIDEO : canaux = 1 (gris) ou 3 (rouge, vert, bleu)")
        if len(args) == 6:
            q = args[5]
            if isinstance(q, bool) or not isinstance(q, int) or not 0 <= q <= 100:
                raise ErreurKuc("OUVRIR_VIDEO : la qualite JPEG est un entier de 1 a 100 (0 = images brutes, lourdes)")
        else:
            try:
                import PIL.Image                        # noqa: F401
                q = 85
            except ImportError:
                q = 0
        if q:
            try:
                import PIL.Image                        # noqa: F401
            except ImportError:
                raise ErreurKuc("OUVRIR_VIDEO : la qualite JPEG demande PIL ; sans PIL, mets 0 (images brutes)")
        if _VIDEO[0] is not None:
            raise ErreurKuc("OUVRIR_VIDEO : une video est deja ouverte ; ferme-la d'abord avec FERMER_VIDEO()")
        _VIDEO[0] = _VideoEnCours(chemin, larg, haut, fps, canaux, q)
        return 0
    if nom == 'AJOUTER_IMAGE':
        if len(args) != 1:
            raise ErreurKuc("AJOUTER_IMAGE attend 1 argument : AJOUTER_IMAGE(tableau)")
        if _VIDEO[0] is None:
            raise ErreurKuc("AJOUTER_IMAGE : aucune video ouverte ; commence par OUVRIR_VIDEO(...)")
        return _VIDEO[0].ajouter(args[0])
    # FERMER_VIDEO
    if len(args) not in (0, 2):
        raise ErreurKuc("FERMER_VIDEO() ou FERMER_VIDEO(son, taux) : un son facultatif (nombres de -1.0 a 1.0) et son taux")
    v = _VIDEO[0]
    if v is None:
        raise ErreurKuc("FERMER_VIDEO : aucune video ouverte")
    _VIDEO[0] = None
    son, taux = (None, 44100) if not args else (args[0], args[1])
    if son is not None:
        if not isinstance(son, list):
            v.abandonner()
            raise ErreurKuc("FERMER_VIDEO : le son est un tableau de nombres (-1.0 a 1.0)")
        if isinstance(taux, bool) or not isinstance(taux, int) or not 1000 <= taux <= 400000:
            v.abandonner()
            raise ErreurKuc("FERMER_VIDEO : le taux du son est un entier de 1000 a 400000, par exemple 44100")
        try:
            _avi_pcm(son)
        except (TypeError, ValueError, OverflowError):
            v.abandonner()
            raise ErreurKuc("FERMER_VIDEO : le son ne doit contenir que des nombres")
    try:
        return v.terminer(son, taux)
    except ErreurKuc:
        v.abandonner()
        raise


def _video_finir(avertir=None):
    """Fin d'un programme : une video restee ouverte est terminee (avec les images deja ajoutees) ; `avertir` dit quoi afficher."""
    v = _VIDEO[0]
    if v is None:
        return
    _VIDEO[0] = None
    try:
        n = v.terminer()
        if avertir:
            avertir(f"[VIDEO] '{v.nom}' etait restee ouverte : terminee avec {n} image(s). Pense a FERMER_VIDEO().")
    except ErreurKuc:
        v.abandonner()


def _video_abandonner():
    v = _VIDEO[0]
    _VIDEO[0] = None
    if v is not None:
        v.abandonner()



def ecrire_gif(chemin, images, largeur, hauteur, fps=10, canaux=1):
    """v2.34.10 : GIF anime (PIL requis). Une IMAGE animee, pas une video : 256 couleurs, pas de son."""
    try:
        from PIL import Image
    except ImportError:
        raise ErreurKuc("ecrire_gif demande PIL (pip install pillow)")
    ims = []
    for im in images:
        b = bytes(max(0, min(255, int(v))) for v in im)
        ims.append(Image.frombytes('L' if canaux == 1 else 'RGB', (largeur, hauteur), b).convert('P', palette=Image.ADAPTIVE))
    ims[0].save(chemin, save_all=True, append_images=ims[1:], duration=int(1000 / fps), loop=0)
    return len(ims)


DEBUTS_INSTRUCTION = ('KERNEL', 'FUNC', 'LAUNCH', 'IF', 'ELSE', 'END', 'WHILE', 'FOR', 'BREAK', 'CONTINUE', 'PRINT', 'SHARED',
                      'SYNC', 'PRAGMA', 'IMPORT', 'RETURN', 'ATOMIC_ADD', 'ATOMIC_MIN', 'ATOMIC_MAX')


def _couper_instructions(source, jetons):
    """v2.34.8 : une instruction par ligne. Les sauts de ligne ne comptent pas en KuC, donc un fichier ecrit sur peu de lignes
    (« KERNEL salut()PRINT x ») est valide ; on coupe devant chaque debut d'instruction qui suit une fin d'instruction."""
    coupes = {}
    prec = None
    prof = 0                                                # profondeur de ( et [ : jamais de coupe a l'interieur
    for t in jetons:
        if t[1] in ('(', '['):
            prof += 1
        elif t[1] in (')', ']'):
            prof -= 1
        if prec is not None and prof == 0:
            fin = (prec[0] in ('NOMBRE', 'TEXTE', 'IDENT') or prec[1] in (')', ']') or
                   (prec[0] == 'MOT_CLE' and prec[1] in ('SYNC', 'END', 'ELSE', 'BREAK', 'CONTINUE')))
            debut = ((t[0] == 'MOT_CLE' and t[1] in DEBUTS_INSTRUCTION) or (t[0] == 'IDENT' and t[1] != 'UNTIL'))
            if fin and debut and not (prec[0] == 'IDENT' and prec[1] == 'UNTIL') and t[2] == prec[2]:
                coupes.setdefault(t[2], []).append(t[3])
        prec = t
    if not coupes:
        return source
    lignes = source.split('\n')
    for num, cols in coupes.items():
        ligne = lignes[num - 1]
        morceaux, fin = [], len(ligne)
        for c in sorted(cols, reverse=True):
            morceaux.append(ligne[c - 1:fin])
            fin = c - 1
        morceaux.append(ligne[:fin])
        lignes[num - 1] = '\n'.join(m.rstrip() for m in reversed(morceaux))
    return '\n'.join(lignes)


def formater(source, largeur=4):
    """Met un programme en page : indentation reguliere (4 espaces par niveau), espaces de fin de ligne retires,
    au plus une ligne vide de suite, une seule fin de ligne a la fin. Ne touche a rien d'autre. Verifie par les « mots »
    du lexer que le programme a exactement le meme sens ; sinon leve ErreurKuc."""
    source = fins_de_ligne(source)
    try:
        Parser(lexer(source)).programme()
    except ErreurKuc as e:
        texte = e.avec_source(source)
        if texte.startswith('ERREUR : '):
            texte = texte[len('ERREUR : '):]
        raise ErreurKuc(texte + "\n(formater ne range que les programmes qui se lisent : corrige d'abord cette erreur, "
                        "puis relance --formater)")
    jetons = lexer(source)
    source = _couper_instructions(source, jetons)           # une instruction par ligne
    avant_coupe = jetons
    jetons = lexer(source)
    if [t[:2] for t in jetons] != [t[:2] for t in avant_coupe]:
        raise ErreurKuc("formater : la coupe des lignes changerait le sens du programme (ne devrait pas arriver, rien n'est modifie)")
    premier = {}
    for t in jetons:
        if t[2] not in premier:
            premier[t[2]] = t
    niveau, sortie, vide = 0, [], 0
    for n, brut in enumerate(re.split(r'\r\n|\n|\r|\x0b|\x0c|\x85|\u2028|\u2029', source), 1):
        ligne = brut.strip()
        if not ligne:
            vide += 1
            if vide == 1 and sortie:
                sortie.append('')
            continue
        vide = 0
        t = premier.get(n)
        mot = t[1] if t is not None and t[0] == 'MOT_CLE' else None
        if mot in ('END', 'ELSE'):
            niveau -= 1
            if niveau < 0:
                raise ErreurKuc("formater : un END ou un ELSE n'a pas de bloc a fermer (corrige le programme d'abord)", n, None, 1)
        sortie.append(' ' * (largeur * niveau) + ligne)
        if mot in OUVRANTS or mot == 'ELSE':
            niveau += 1
    if niveau != 0:
        raise ErreurKuc("formater : il manque un END (un bloc n'est pas ferme ; corrige le programme d'abord)", len(sortie), None, 1)
    while sortie and sortie[-1] == '':
        sortie.pop()
    texte = '\n'.join(sortie) + '\n'
    if [t[:2] for t in lexer(texte)] != [t[:2] for t in jetons]:
        raise ErreurKuc("formater : la mise en page changerait le sens du programme (ne devrait pas arriver, rien n'est modifie)")
    return texte


# ---------------------------------------------------------------------------------------------------------------------
def _parcours(noeud):
    """Tous les sous-noeuds de l'arbre (tuples et listes), le noeud lui-meme compris."""
    pile = [noeud]
    while pile:
        x = pile.pop()
        if isinstance(x, tuple):
            yield x
            pile.extend(reversed(x))
        elif isinstance(x, list):
            pile.extend(reversed(x))


def _vars_lues(expr):
    return {x[1] for x in _parcours(expr) if len(x) >= 2 and x[0] == 'var' and isinstance(x[1], str)}


def _est_thread(nom):
    return nom.split('.')[0] in ('threadIdx', 'blockIdx', 'blockDim', 'gridDim', 'laneIdx', 'warpIdx', 'warpSize') \
        and nom.split('.')[0] not in ('blockDim', 'gridDim', 'warpSize')


def verifier(source):
    """Cherche, SANS lancer le programme, ce qui ressemble a une faute : liste de (ligne, colonne, texte).
    Des « attentions », pas des preuves : un programme juste peut en recevoir (le texte dit pourquoi)."""
    source = fins_de_ligne(source)
    avis = []
    prog = Parser(lexer(source)).programme()
    Interprete.verifier_types(prog)                      # les erreurs de type sont de vraies erreurs : elles sont levees ici

    def noter(pos, texte):
        avis.append((pos[0], pos[1], texte))

    # --- ce qui est lance, appele, importe
    lances = {}
    for n in prog:
        if n[0] == 'launch':
            lances.setdefault(n[1], []).append(n)
    for n in _parcours(prog):
        if n and n[0] == 'launch' and n[1] not in lances:
            lances.setdefault(n[1], []).append(n)
    appeles = {x[1] for x in _parcours(prog) if len(x) >= 3 and x[0] == 'call'}
    kernels = {n[1]: n for n in prog if n[0] == 'kernel'}
    fonctions = {n[1]: n for n in prog if n[0] == 'func'}
    for nom, k in kernels.items():
        if nom not in lances:
            noter(k[-1], f"le kernel '{nom}' n'est jamais lance (aucun LAUNCH {nom} ...)")
    for nom, f in fonctions.items():
        if nom not in appeles:
            noter(f[-1], f"la FUNC '{nom}' n'est jamais appelee")
    for n in prog:
        if n[0] == 'import':
            texte = BIBLIOTHEQUE.get(n[1], '')
            noms = set(re.findall(r'^\s*(?:FUNC\s+\w+\s+|KERNEL\s+)(\w+)\s*\(', texte, re.M))
            if noms and not (noms & appeles) and not (noms & set(lances)):
                noter(n[-1], f"IMPORT {n[1]} : aucune de ses fonctions ou de ses kernels n'est utilisee")

    def threads_du_kernel(nom):
        """Nombre de threads lances (grille x bloc) si c'est connu par des chiffres, sinon None (inconnu = on suppose > 1)."""
        total = None
        for l in lances.get(nom, []):
            g, b = l[2], l[3]
            if g[0] == 'num' and b[0] == 'num':
                total = max(total or 0, g[1] * b[1])
            else:
                return None
        return total

    def analyser_portee(corps, params, genre, nom, pos_def):
        occ, cibles, ecrites, ecrit_idx = {}, {}, {}, set()
        for x in _parcours(corps):
            if not x:
                continue
            if x[0] == 'var' and len(x) >= 2 and isinstance(x[1], str):
                occ[x[1]] = occ.get(x[1], 0) + 1
            if x[0] == 'assign':
                cible = x[1]
                if cible[0] == 'var':
                    cibles[cible[1]] = cibles.get(cible[1], 0) + 1
                    ecrites.setdefault(cible[1], cible[2])
                elif cible[0] == 'idx' and cible[1][0] == 'var':
                    ecrit_idx.add(cible[1][1])
            if x[0] == 'atomic' and x[2][0] == 'idx':
                ecrit_idx.add(x[2][1][1])
        lues = {v for v, n in occ.items() if n - cibles.get(v, 0) > 0}
        for v, p in ecrites.items():
            if v.startswith('_') or v in lues or v in ecrit_idx or _est_thread(v):
                continue
            noter(p, f"la variable '{v}' recoit une valeur mais n'est jamais lue")
        for pn, _pt in params:
            if pn not in lues and pn not in ecrit_idx and not pn.startswith('_'):
                noter(pos_def, f"le parametre '{pn}' de {genre} '{nom}' n'est jamais utilise")

    # --- chaque portee
    host = [n for n in prog if n[0] not in ('kernel', 'func', 'import', 'pragma')]
    analyser_portee(host, [], 'programme', '', (1, 1))
    for nom, k in kernels.items():
        analyser_portee(k[3], k[2], 'kernel', nom, k[-1])
    for nom, f in fonctions.items():
        analyser_portee(f[4], f[2], 'FUNC', nom, f[-1])

    # --- les kernels : courses probables, SYNC divergent, boucles sans fin
    for nom, k in kernels.items():
        params, corps = k[2], k[3]
        nb_threads = threads_du_kernel(nom)
        if nb_threads == 1:
            multi = False
        else:
            multi = True
        dependants = set()
        for _ in range(8):                                   # variables qui dependent du thread, par propagation
            avant = len(dependants)
            for x in _parcours(corps):
                if x and x[0] == 'assign' and x[1][0] == 'var':
                    lus = _vars_lues(x[2])
                    if any(_est_thread(v) or v in dependants for v in lus):
                        dependants.add(x[1][1])
            if len(dependants) == avant:
                break

        def depend(expr):
            return any(_est_thread(v) or v in dependants for v in _vars_lues(expr))

        def visite(instrs, garde):
            for s in instrs:
                g = s[0]
                if g == 'assign' and s[1][0] == 'idx' and multi and not garde:
                    if not depend(s[1][2]):
                        arr = s[1][1][1]
                        noter(s[-1], f"tous les threads ecrivent la meme case {arr}[...] : course probable. "
                                     f"Ecris {arr}[threadIdx.x] (une case par thread), ou ATOMIC_ADD, ou garde un seul thread "
                                     f"avec IF threadIdx.x == 0")
                elif g == 'if':
                    thr = depend(s[1])
                    egal = any(y and y[0] == 'bin' and y[1] == '==' for y in _parcours(s[1]))
                    visite(s[2], garde or (thr and egal))
                    visite(s[3], garde)
                    if thr and any(y and y[0] == 'sync' for y in _parcours([s[2], s[3]])):
                        noter(s[-1], "SYNC dans un IF dont la condition depend du thread : tous les threads du bloc "
                                     "doivent arriver au SYNC, sinon le programme reste bloque ou est refuse")
                elif g == 'while':
                    visite(s[2], garde)
                    c = s[1]
                    if c[0] == 'num' and c[1] != 0 or (c[0] == 'bin' and c[1] == 'and' and c[3][0] == 'num' and c[3][1] != 0
                                                      and not any(v.startswith('__brk') for v in _vars_lues(c))):
                        noter(s[-1], "WHILE dont la condition est toujours vraie et sans BREAK : boucle sans fin (arretee apres "
                                     "1 000 000 de tours)")
        visite(corps, False)

    # --- partout : division par zero ecrite en dur
    for x in _parcours(prog):
        if x and x[0] == 'bin' and x[1] in ('/', '%') and x[3][0] == 'num' and x[3][1] == 0:
            noter(x[-1], "division par zero ecrite dans le programme")
    avis = sorted(set(avis))
    return avis


def texte_verification(source, nom=''):
    try:
        avis = verifier(source)
    except ErreurKuc as e:
        return 2, e.avec_source(source)
    lignes = source.split('\n')
    if not avis:
        return 0, "verifier : rien de suspect trouve (ce n'est pas une preuve : un test reste necessaire)."
    out = []
    for ligne, col, texte in avis:
        src = lignes[ligne - 1].strip() if 0 < ligne <= len(lignes) else ''
        out.append(f"{nom}ligne {ligne}, col {col} : attention : {texte}\n      {src}")
    out.append(f"\nverifier : {len(avis)} point(s) a regarder. Ce sont des soupcons, pas des preuves : lance le programme "
               f"(le detecteur de courses est l'arbitre).")
    return 1, '\n'.join(out)


# ---------------------------------------------------------------------------------------------------------------------
AIDE_CONSOLE = """Console KuC : tape une ligne et appuie sur Entree.
  x = 3            donne une valeur (elle reste pour les lignes suivantes)
  x * 2            affiche le resultat (comme PRINT x * 2)
  KERNEL f(...)    un bloc (KERNEL, FUNC, IF, WHILE, FOR) : continue jusqu'a son END
Commandes :  :vars (voir les variables)   :kernels (voir kernels et FUNC)   :effacer (tout oublier)
             :charger fichier.kuc (executer un fichier ici)   :aide   :version   :quitter (ou Ctrl-D)"""


def _niveau_blocs(texte):
    """Combien de blocs restent ouverts dans `texte` (pour savoir quand une saisie est complete)."""
    n = 0
    try:
        jetons = lexer(texte)
    except ErreurKuc:
        return 0
    premiers = {}
    for t in jetons:
        premiers.setdefault(t[2], t)
    for t in premiers.values():
        if t[0] == 'MOT_CLE':
            if t[1] in OUVRANTS:
                n += 1
            elif t[1] == 'END':
                n -= 1
    return n


def console_interactive(lire=input, ecrire=print):
    """Console interactive : chaque ligne tapee est executee tout de suite, les variables restent."""
    ecrire(f"Console KuC v{VERSION} : tape :aide pour l'aide, :quitter pour sortir.")

    def neuf():
        return Interprete(ecrire, courses=True)
    it = neuf()
    while True:
        try:
            ligne = lire("kuc> ")
        except (EOFError, KeyboardInterrupt):
            ecrire("")
            return 0
        s = ligne.strip()
        if not s:
            continue
        if s in ('aide', 'help', 'quitter', 'quit', 'exit', 'vars', 'kernels', 'effacer', 'version') and s not in it.globals:
            s = ':' + ('quitter' if s in ('quit', 'exit') else 'aide' if s == 'help' else s)
        if s.startswith(':'):
            cmd, _, arg = s.partition(' ')
            arg = arg.strip()
            if cmd in (':quitter', ':q', ':exit'):
                return 0
            elif cmd == ':aide':
                ecrire(AIDE_CONSOLE)
            elif cmd == ':version':
                ecrire(f"kuc v{VERSION}")
            elif cmd == ':effacer':
                it = neuf()
                ecrire("tout est oublie.")
            elif cmd == ':vars':
                vus = [(k, v) for k, v in it.globals.items() if not str(k).startswith('__')]
                if not vus:
                    ecrire("(aucune variable)")
                for k, v in vus:
                    ecrire(f"  {k} = {Interprete._pas_valeur(v)}")
            elif cmd == ':kernels':
                for k, (p, _c, _o) in it.kernels.items():
                    ecrire(f"  KERNEL {k}({', '.join(f'{a} {t}' for a, t in p)})")
                for k, (p, r, _c) in it.fonctions.items():
                    ecrire(f"  FUNC {r} {k}({', '.join(f'{a} {t}' for a, t in p)})")
                if not it.kernels and not it.fonctions:
                    ecrire("(aucun kernel ni FUNC)")
            elif cmd == ':charger':
                try:
                    with open(arg, encoding='utf-8') as f:
                        texte = f.read()
                    it.source_lignes = texte.split('\n')
                    it.run(Parser(lexer(texte)).programme())
                except OSError as e:
                    ecrire(f"impossible de lire '{arg}' : {e.strerror}")
                except ErreurKuc as e:
                    ecrire(e.avec_source(texte))
            else:
                ecrire(f"commande inconnue '{cmd}' : tape :aide")
            continue
        texte = ligne
        while _niveau_blocs(texte) > 0:                       # un bloc commence : on lit jusqu'a son END
            try:
                suite = lire("...  ")
            except (EOFError, KeyboardInterrupt):
                ecrire("")
                texte = ''
                break
            texte += '\n' + suite
        if not texte:
            continue
        texte += '\n'
        essais = [texte]
        if not re.match(r'\s*([A-Z_]+\b|[A-Za-z_][\w.]*(\[.*\])?\s*=[^=])', texte):
            essais.append('PRINT ' + texte)                   # « x * 2 » seul = montre le resultat
        erreur_lecture = []
        fait = False
        for essai in essais:
            try:
                prog = Parser(lexer(essai)).programme()
            except ErreurKuc as e:
                erreur_lecture.append(e.avec_source(essai))
                continue
            it.source_lignes = essai.split('\n')
            try:
                it.run(prog)
            except ErreurKuc as e:
                ecrire(e.avec_source(essai))
            fait = True
            break
        if not fait:
            # le texte n'est ni une instruction ni une expression : on montre l'erreur la plus parlante
            ecrire(erreur_lecture[0] if re.match(r'\s*[A-Z_]{2,}\b', texte) or len(erreur_lecture) == 1 else erreur_lecture[-1])


# ---------------------------------------------------------------------------
#  TESTEUR AUTOMATIQUE DE LA BIBLIOTHEQUE (v2.34.14)
#  Pour chaque kernel et chaque FUNC de chaque module : entrees aleatoires, meme calcul dans
#  l'emulateur et dans le C, comparaison. Un ecart = un des deux a un bug.
#  Limite dite franchement : des entrees aleatoires ne prouvent rien, elles cherchent des ecarts ;
#  les kernels qui plantent partout avec ces entrees (ex. dimensions attendues) sont comptes a part.
# ---------------------------------------------------------------------------
_NOMS_TAILLE = ('n', 'taille', 'len', 'longueur', 'nb', 'count')
# Fonctions qui n'ont de sens que sur un domaine precis (sinon les deux cotes s'arretent et rien n'est compare) :
# {fonction: {parametre: (min, max)}}. Un 'n' ici est une vraie valeur, pas une taille de tableau.
_PLAGES_TESTEUR = {
    'puissance': {'x': (-6, 6), 'n': (0, 12)},
    'normale_f': {'u1': (0.01, 1.0), 'u2': (0.0, 1.0)},
}


# Kernels qui veulent des tableaux de forme precise (matrices n*n, tableau de travail...) ou UN SEUL bloc :
# {kernel: {'scalaires': {nom: valeur}, 'longueurs': {tableau: nombre de cases}, 'config': (blocs, threads)}}
_FORMES_TESTEUR = {
    'resoudre_f': {'scalaires': {'n': 6}, 'longueurs': {'a': 36, 'b': 6, 'x': 6, 'det': 1}, 'config': (1, 8)},
    'inverse_f': {'scalaires': {'n': 6}, 'longueurs': {'a': 36, 'inv': 36, 'ok': 1}, 'config': (1, 8)},
    'puissances_f': {'scalaires': {'n': 6}, 'longueurs': {'a': 36, 'v': 6, 'w': 6, 'lam': 1}, 'config': (1, 8)},
    'racines_poly_f': {'config': (1, 32)},
    'euler_lineaire_f': {'scalaires': {'dim': 3, 'nsys': 8}, 'longueurs': {'y': 24, 'a': 9, 'w': 24}, 'config': (1, 8)},
    'rk4_lineaire_f': {'scalaires': {'dim': 3, 'nsys': 8}, 'longueurs': {'y': 24, 'a': 9, 'w': 120}, 'config': (1, 8)},
}
_PLAGES_DEFAUT = {'h': (0.001, 0.05)}       # un pas de temps raisonnable (sinon les equations differentielles explosent)


def _entrees_aleatoires(params, rnd, taille, plages=None, forme=None):
    """Valeurs au hasard pour des parametres [(nom, type)]. Renvoie un dict."""
    vals = {}
    forme = forme or {}
    plages = {**_PLAGES_DEFAUT, **(plages or {})}
    for nom, typ in params:
        if nom in forme.get('scalaires', {}):
            vals[nom] = forme['scalaires'][nom]
        elif nom in forme.get('longueurs', {}):
            lg = forme['longueurs'][nom]
            if typ == 'INT[]':
                vals[nom] = [rnd.randint(-50, 50) for _ in range(lg)]
            elif typ == 'UINT8[]':
                vals[nom] = [rnd.randint(0, 255) for _ in range(lg)]
            else:
                vals[nom] = [rnd.uniform(-1.0, 1.0) for _ in range(lg)]
        elif nom in plages and typ in ('INT', 'FLOAT'):
            lo, hi = plages[nom]
            vals[nom] = rnd.randint(lo, hi) if typ == 'INT' else rnd.uniform(lo, hi)
        elif typ == 'INT[]':
            vals[nom] = [rnd.randint(-50, 50) for _ in range(taille)]
        elif typ == 'UINT8[]':
            vals[nom] = [rnd.randint(0, 255) for _ in range(taille)]
        elif typ == 'FLOAT[]':
            vals[nom] = [rnd.uniform(-1.0, 1.0) for _ in range(taille)]
        elif typ == 'FLOAT':
            vals[nom] = rnd.uniform(0.1, 2.0)
        else:                                   # INT
            vals[nom] = taille if nom in _NOMS_TAILLE else rnd.randint(1, 12)
    return vals


def _copie_valeurs(vals):
    return {k: (list(v) if isinstance(v, list) else v) for k, v in vals.items()}


def _egaux(a, b, tol=1e-9):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_egaux(x, y, tol) for x, y in zip(a, b))
    if a == b:
        return True                             # y compris inf == inf (inf - inf donnerait NaN)
    if isinstance(a, float) or isinstance(b, float):
        try:
            if a != a and b != b:
                return True                     # NaN == NaN ici
            return abs(a - b) <= tol * (1.0 + max(abs(a), abs(b)))
        except TypeError:
            return False
    return a == b


def _ecarts(r1, r2, noms):
    return [k for k in noms if k in r1 and k in r2 and not _egaux(r1[k], r2[k])]


def _lancer_paire(sessions, vals, noms):
    """Lance l'emulateur et le C avec les memes entrees. Renvoie (etat, details)."""
    sortie, erreur = [], []
    for s in sessions:
        try:
            sortie.append(s.appeler(**_copie_valeurs(vals)))
            erreur.append(None)
        except Exception as e:
            sortie.append(None)
            erreur.append(str(e).split('\n')[0][:100])
    if erreur[0] and erreur[1]:
        return 'deux-erreurs', erreur[0]
    if erreur[0] or erreur[1]:
        quel = "emulateur" if erreur[0] else "C"
        return 'une-erreur', f"seul {quel} s'arrete : {erreur[0] or erreur[1]}"
    d = _ecarts(sortie[0], sortie[1], noms)
    return ('ecart', d) if d else ('egal', None)


def _reduire_cas(sessions, vals, noms, params, budget=200):
    """Reduction gloutonne d'un cas qui differe : on garde l'ecart et on simplifie les entrees."""
    def differe(v):
        etat, _ = _lancer_paire(sessions, v, noms)
        return etat == 'ecart'
    essais = 0
    cas = _copie_valeurs(vals)
    types = dict(params)
    for nom, v in list(cas.items()):             # 1) scalaires : valeur plus simple
        if types.get(nom) in ('INT', 'FLOAT') and nom not in _NOMS_TAILLE:
            for simple in (1, 0, 2):
                if essais >= budget or cas[nom] == simple:
                    continue
                essais += 1
                avant, cas[nom] = cas[nom], (float(simple) if types[nom] == 'FLOAT' else simple)
                if not differe(cas):
                    cas[nom] = avant
                else:
                    break
    for nom, v in list(cas.items()):             # 2) tableaux : on met des blocs a zero
        if not isinstance(v, list) or essais >= budget:
            continue
        pas = max(1, len(v) // 2)
        while pas >= 1 and essais < budget:
            i = 0
            while i < len(v) and essais < budget:
                zone = v[i:i + pas]
                if any(x != 0 for x in zone):
                    essais += 1
                    sauve = list(zone)
                    v[i:i + pas] = [0 * x for x in zone]
                    if not differe(cas):
                        v[i:i + pas] = sauve
                i += pas
            pas //= 2
    return cas


def _lignes_non_nulles(v, limite=6):
    if not isinstance(v, list):
        return repr(v)
    if len(v) <= limite:
        return repr(v)
    nn = [(i, x) for i, x in enumerate(v) if x != 0]
    texte = ', '.join(f"[{i}]={x!r}" for i, x in nn[:limite]) + (' ...' if len(nn) > limite else '')
    return f"longueur {len(v)}, non nuls : {texte or 'aucun'}"


def tester_bibliotheque(modules=None, essais=3, graine=1, taille=256, ecrire=print):
    """Compare emulateur et C sur toute la bibliotheque. Renvoie (code, resume dict)."""
    import random
    if not Interprete()._compilateur():
        ecrire("Pas de compilateur C ici (gcc/clang) : impossible de comparer l'emulateur et le C.")
        return 2, {}
    noms_mod = modules or sorted(BIBLIOTHEQUE)
    for m in noms_mod:
        if m not in BIBLIOTHEQUE:
            ecrire(f"Module inconnu : {m}  (modules : {', '.join(sorted(BIBLIOTHEQUE))})")
            return 2, {}
    rnd = random.Random(graine)
    total = {'egal': 0, 'ecart': 0, 'une-erreur': 0, 'deux-erreurs': 0, 'sans-comparaison': 0}
    problemes, infos = [], []
    configs = lambda t: [((t + 31) // 32, 32), (1, 32), (1, 1)]
    for mod in noms_mod:
        prog = Interprete.verifier_types(Parser(lexer(BIBLIOTHEQUE[mod])).programme())
        cptr = {'egal': 0, 'ecart': 0, 'une-erreur': 0, 'deux-erreurs': 0, 'sans-comparaison': 0}
        for noeud in prog:
            if noeud[0] not in ('kernel', 'func'):
                continue
            nom, params = noeud[1], noeud[2]
            noms_p = [p[0] for p in params]
            if noeud[0] == 'kernel':
                src = f"IMPORT {mod}\nLAUNCH {nom} <<<nb, nth>>> ({', '.join(noms_p)})\n"
                sortie_noms = [p[0] for p in params if p[1].endswith('[]')]
            else:
                src = f"IMPORT {mod}\nr__ = {nom}({', '.join(noms_p)})\n"
                sortie_noms = ['r__'] + [p[0] for p in params if p[1].endswith('[]')]
            try:
                sessions = [Session(src, mode_c=False, omp=False), Session(src, mode_c=True, omp=False)]
            except Exception as e:
                cptr['sans-comparaison'] += 1
                infos.append(f"{mod}.{nom} : session impossible ({str(e).splitlines()[0][:80]})")
                continue
            try:
                etats = []
                for _ in range(essais):
                    vals = _entrees_aleatoires(params, rnd, taille, _PLAGES_TESTEUR.get(nom), _FORMES_TESTEUR.get(nom))
                    essayes = []
                    for nb, nth in (([_FORMES_TESTEUR[nom]['config']] if nom in _FORMES_TESTEUR and 'config' in _FORMES_TESTEUR[nom] else configs(taille)) if noeud[0] == 'kernel' else [(1, 1)]):
                        v = dict(vals)
                        if noeud[0] == 'kernel':
                            v['nb'], v['nth'] = nb, nth
                        etat, det = _lancer_paire(sessions, v, sortie_noms)
                        essayes.append((etat, det, v))
                        if etat in ('egal', 'ecart'):
                            break
                    etat, det, v = essayes[-1]
                    if etat == 'ecart':
                        reduit = _reduire_cas(sessions, v, sortie_noms, params + ([('nb', 'INT'), ('nth', 'INT')] if noeud[0] == 'kernel' else []))
                        problemes.append((mod, nom, det, reduit))
                    etats.append(etat)
                for e in etats:
                    cptr[e] += 1
                if all(e in ('deux-erreurs', 'une-erreur') for e in etats):
                    infos.append(f"{mod}.{nom} : jamais comparable avec ces entrees aleatoires ({essayes[-1][1]})")
                elif any(e == 'une-erreur' for e in etats):
                    infos.append(f"{mod}.{nom} : un seul des deux s'arrete ({essayes[-1][1]})")
            finally:
                for s in sessions:
                    try:
                        s.fermer()
                    except Exception:
                        pass
        for k in total:
            total[k] += cptr[k]
        ecrire(f"  {mod:<14} egal {cptr['egal']:>3}   ecart {cptr['ecart']:>2}   un seul s'arrete {cptr['une-erreur']:>2}   erreur des deux {cptr['deux-erreurs']:>2}")
    ecrire("")
    for mod, nom, det, cas in problemes:
        ecrire(f"ECART  {mod}.{nom} : different sur {', '.join(det)}")
        ecrire("  cas reduit (entrees les plus simples qui montrent encore l'ecart) :")
        for k, v in cas.items():
            ecrire(f"    {k} = {_lignes_non_nulles(v)}")
    if infos:
        ecrire("Remarques (pas des ecarts) :")
        for i in infos[:30]:
            ecrire("  - " + i)
        if len(infos) > 30:
            ecrire(f"  ... et {len(infos) - 30} autres")
    comparees = total['egal'] + total['ecart']
    ecrire(f"Resultat : {comparees} comparaisons faites ({total['egal']} identiques, {total['ecart']} ecarts) ; "
           f"{total['une-erreur']} ou un seul s'arrete, {total['deux-erreurs']} ou les deux s'arretent (non comparees). "
           f"Graine {graine}, {essais} essais par element, tableaux de {taille}.")
    return (1 if total['ecart'] else 0), total


def _cli_tester_bibliotheque(modules, options):
    essais, graine = 3, 1
    for o in options:
        for cle in ('--essais', '--graine'):
            if o.startswith(cle):
                v = o[len(cle) + 1:] if o.startswith(cle + '=') else ''
                if not v.isdigit() or (cle == '--essais' and int(v) < 1):
                    print(f"Il faut un nombre entier : {cle}=3")
                    return 2
                if cle == '--essais':
                    essais = int(v)
                else:
                    graine = int(v)
    print(f"kuc v{VERSION} : emulateur contre C sur la bibliotheque\n")
    code, _ = tester_bibliotheque(modules or None, essais=essais, graine=graine)
    return code


def main(argv):
    if '-h' in argv or '-?' in argv:
        argv = ['--aide'] + [a for a in argv if a not in ('-h', '-?')]
    options = [a for a in argv if a.startswith('--')]
    fichiers = [a for a in argv if not a.startswith('--')]

    tours_max = None
    for o in list(options):
        if o.startswith('--tours-max'):
            options.remove(o)
            try:
                if not o.startswith('--tours-max='):
                    raise ValueError("Il manque le nombre. Exemples : --tours-max=5000000   ou   --tours-max=0 (pas de limite)")
                tours_max = lire_tours_max(o[len('--tours-max='):], "--tours-max")
            except ValueError as e:
                print(e)
                return 2
    delai = memoire = None
    for o in list(options):
        for cle, lire, nom_valeur, exemple in (('--delai', lire_delai, 'secondes', '--delai=30   ou   --delai=0 (pas de limite)'),
                                                ('--memoire', lire_memoire, 'Mo', '--memoire=512   ou   --memoire=0 (pas de limite)')):
            if o.startswith(cle):
                options.remove(o)
                try:
                    if not o.startswith(cle + '='):
                        raise ValueError(f"Il manque le nombre de {nom_valeur}. Exemples : {exemple}")
                    v = lire(o[len(cle) + 1:], cle)
                except ValueError as e:
                    print(e)
                    return 2
                if cle == '--delai':
                    delai = v
                else:
                    memoire = v
                break
    suivre = None
    for o in list(options):
        if o.startswith('--suivre'):
            options.remove(o)
            try:
                suivre = lire_suivre(o[len('--suivre'):])
            except ValueError as e:
                print(e)
                return 2
    pas, points = False, []
    for o in list(options):
        if o.startswith('--pas-a-pas'):
            options.remove(o)
            pas = True
            try:
                suivre = lire_suivre(o[len('--pas-a-pas'):]) if o != '--pas-a-pas' else (None, 0, 0)
            except ValueError as e:
                print(str(e).replace('--suivre', '--pas-a-pas'))
                return 2
        elif o.startswith('--point'):
            options.remove(o)
            if not o.startswith('--point=') or not o[8:].isdigit():
                print("Il faut un numero de ligne : --point=12  (point d'arret a la ligne 12, avec --pas-a-pas)")
                return 2
            points.append(int(o[8:]))
    if points and not pas:
        print("--point=LIGNE s'utilise avec --pas-a-pas (par exemple : --pas-a-pas=3 --point=12)")
        return 2
    inconnues = [o for o in options if o not in OPTIONS_CONNUES and not o.startswith(('--essais', '--graine', '--delai', '--memoire'))]
    if inconnues:
        print(f"Option inconnue : {inconnues[0]}  (connues : {', '.join(OPTIONS_CONNUES)})")
        return 2
    if '--version' in options:
        print(f"kuc v{VERSION}")
        return 0
    if '--aide' in options or '--help' in options:
        mot = fichiers[0].rstrip("()").lower() if fichiers else ""
        if fichiers and (fichiers[0].rstrip("()") in BIBLIOTHEQUE or fichiers[0].rstrip("()") in _signatures_bibliotheque()
                         or mot in [k.lower() for k in _aide_langage()]):
            return aide_outil(fichiers[0])
        print(texte_aide())
        return 0
    if '--nouveautes' in options:
        print(texte_nouveautes())
        return 0
    if '--exemples' in options:
        ecrire_exemples()
        return 0
    if '--bibliotheque' in options:
        if fichiers:
            return max(aide_outil(nom) for nom in fichiers)
        lister_bibliotheque()
        return 0
    if '--sonde-opencl' in options:
        return sonde_opencl()
    if '--tester-bibliotheque' in options:
        return _cli_tester_bibliotheque(fichiers, options)
    if '--lecteurs-audio' in options:
        noms = lecteurs_audio()
        print("Moyens de jouer un son trouves ici : " + (", ".join(noms) if noms else "aucun") +
              ("" if noms else "\nDonne ta commande dans KUC_LECTEUR (voir docs/TUTORIEL_5.md)."))
        return 0
    if '--jouer' in options:
        if len(fichiers) != 1:
            print("Il manque le fichier. Exemple : python kuc.py --jouer son.wav")
            return 2
        try:
            print("joue avec : " + jouer(fichiers[0]))
        except ErreurKuc as e:
            print(e)
            return 1
        return 0
    if '--console' in options:
        return console_interactive()

    if fichiers:
        if fichiers[0].lower().endswith('.py'):
            print(f"'{fichiers[0]}' est un fichier Python, pas un programme KuC. Pour le lancer : python {fichiers[0]}\n"
                  f"(si c'est vraiment un programme KuC, donne-lui l'extension .kuc)")
            return 2
        try:
            with open(fichiers[0], encoding='utf-8') as f:
                sources = [(fichiers[0], f.read(), False)]
        except OSError as e:
            print(f"Impossible de lire '{fichiers[0]}' : {e.strerror}")
            return 2
    else:
        sources = DEMOS

    if fichiers and ('--verifier' in options or '--formater' in options or '--formater-ecrire' in options):
        titre, source, _ = sources[0]
        if '--verifier' in options:
            code, texte = texte_verification(source)
            print(texte)
            return code
        try:
            propre = formater(source)
        except ErreurKuc as e:
            print(e.avec_source(source))
            return 2
        if '--formater-ecrire' in options:
            if propre == source:
                print(f"{titre} : deja bien presente, rien a changer.")
                return 0
            try:
                with open(titre + '.avant', 'w', encoding='utf-8') as f:
                    f.write(source)
                with open(titre, 'w', encoding='utf-8') as f:
                    f.write(propre)
            except OSError as e:
                print(f"Impossible d'ecrire : {e.strerror}")
                return 2
            print(f"{titre} : mis en page (l'ancienne version est gardee dans {titre}.avant)")
        else:
            sys.stdout.write(propre)
        return 0

    print(f"kuc v{VERSION}\n")
    conformes = 0
    for titre, source, attendue in sources:
        print("=" * 60)
        print(titre)
        print("=" * 60)
        erreur_vue = False
        try:
            executer(source,
                     afficher_tokens='--tokens' in options,
                     afficher_ast='--ast' in options,
                     courses='--sans-courses' not in options,
                     mode_c='--c' in options, omp='--omp' in options,
                     comparer='--comparer' in options, ecrire_c='--ecrire-c' in options,
                     temps='--temps' in options, opencl='--opencl' in options,
                     ecrire_opencl='--ecrire-opencl' in options,
                     reel='--opencl-reel' in options,
                     reel_seul='--opencl-seul' in options, profil='--profil' in options,
                     suivre=suivre, tours_max=tours_max, pas=pas, points=points, delai=delai, memoire=memoire)
        except ErreurKuc as e:
            erreur_vue = True
            print(e.avec_source(source))
            if attendue:
                print("(erreur attendue : c'est le but de cette demo)")
        if erreur_vue == attendue:
            conformes += 1
        elif attendue:
            print("ATTENTION : une erreur etait attendue ici et n'est pas venue")
        print()

    if not fichiers:
        print(f"Demos conformes a ce qui est attendu : {conformes}/{len(sources)}")
    return 0 if conformes == len(sources) else 1


def console():
    """Point d'entree de la commande `kuc` quand KuC est installe avec pip."""
    sys.exit(main(sys.argv[1:]))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
