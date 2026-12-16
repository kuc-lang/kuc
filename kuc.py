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
    python kuc.py --aide               ce texte   (aussi : --help, -h)
    python kuc.py --nouveautes         l'historique detaille de chaque version (pour les curieux)
    python test_kuc.py                 les tests ;  python fuzz_c.py 300 10 : le fuzzer
    python kuc_api.py                           affiche ce que la bibliotheque Python propose

POUR APPRENDRE (dans le dossier docs/ du depot)
    TUTORIEL.md (10 minutes), TUTORIEL_2.md (ATOMIC, SYNC, SHARED, warps, grilles 2D), BIBLIOTHEQUE.md (les IMPORT),
    GLOSSAIRE.md (chaque mot), GUIDE_KUC.md (tout le langage)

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
    ECRIRE_IMAGE("sortie.png", tableau, largeur, hauteur), LIRE_CSV, COLONNES_CSV, ECRIRE_CSV("t.csv", tableau, colonnes).
    PNG 8 bits (gris, couleur) et PGM en lecture, PNG ou PGM gris en ecriture. Par securite : nom relatif au dossier du
    programme (pas de chemin absolu, pas de ..) et jamais d'ecrasement d'un .kuc ou d'un .py.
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
"""
import array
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
from pprint import pprint

VERSION = "2.33"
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
        return texte


# ======================================================================
# 1. LEXER
# ======================================================================
TOKENS = [
    ('COMMENT', r'#[^\n]*'),
    ('NOMBRE', r'0[xX][0-9a-fA-F]+|0[bB][01]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?'),
    ('TEXTE', r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\''),
    # Les mots-cles AVANT IDENT, avec \b pour ne pas avaler "ENDING" etc.
    ('MOT_CLE', r'\b(?:KERNEL|LAUNCH|IF|ELSE|END|WHILE|FOR|BREAK|CONTINUE|PRINT|SHARED|SYNC|PRAGMA|WARP_SHFL_DOWN|WARP_SHFL_UP|WARP_SHFL_XOR|WARP_SHFL|WARP_SUM|WARP_MIN|WARP_MAX|WARP_ANY|WARP_ALL|WARP_BALLOT|ATOMIC_ADD|ATOMIC_MIN|ATOMIC_MAX|INT32|UINT8|FLOAT32|INT|FLOAT|AND|OR|NOT|IMPORT|FUNC|RETURN)\b'),
    ('IDENT', r'(?:threadIdx|blockIdx|blockDim|gridDim)\.[xyz]\b|[A-Za-z_][A-Za-z_0-9]*'),
    # Les symboles longs (<<<, >>>, ==...) AVANT les symboles courts
    ('SYMBOLE', r'<<<|>>>|<<|>>|==|!=|<=|>=|[+\-*/%<>=\[\](),;&|^~]'),
    ('NEWLINE', r'\n'),
    ('ESPACE', r'[ \t\r]+'),
]

REGEX = re.compile('|'.join(f'(?P<{nom}>{rx})' for nom, rx in TOKENS))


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

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
        self.dims2d = {}        # SHARED 2D du kernel en cours : nom -> (lignes, colonnes)
        self.dans_corps = False  # vrai dans un KERNEL ou une FUNC (LAUNCH n'y est pas permis)
        self.prof_boucle = 0    # nombre de WHILE/FOR ouverts (BREAK/CONTINUE n'ont de sens que dedans)
        self.n_boucle = 0       # numerotation des variables cachees des boucles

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
        return noeuds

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
        corps = self.bloc()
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
        if t[0] == 'MOT_CLE' and t[1] in TYPES_SCALAIRES:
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
            noeud = ('idx', noeud, indice, debut)
        return noeud


# ======================================================================
# 3. INTERPRETE + EMULATEUR GPU + DETECTEUR DE COURSES
# ======================================================================
# Types : INT et FLOAT sont les types de CALCUL (64 bits). INT32, UINT8 et FLOAT32 sont des
# types de STOCKAGE compacts (tableaux, SHARED, parametres) ; en calcul INT32 et UINT8 sont des
# INT (ranger une valeur hors limites = erreur), et FLOAT32 est un vrai type : chaque operation
# est arrondie en simple precision.
TYPES_SCALAIRES = ('INT', 'FLOAT', 'INT32', 'UINT8', 'FLOAT32')
FONC_TYPES = ('INT', 'FLOAT', 'FLOAT32')      # types permis pour une FUNC (parametres et resultat)
# fonctions de fichiers (v2.32), programme principal seulement
FICHIERS_HOTE = ('LIRE_IMAGE', 'LARGEUR_IMAGE', 'HAUTEUR_IMAGE', 'ECRIRE_IMAGE',
                 'LIRE_CSV', 'COLONNES_CSV', 'ECRIRE_CSV')
FICHIERS_ECRITURE = ('ECRIRE_IMAGE', 'ECRIRE_CSV')
NOMS_RESERVES = ('ABS', 'SQRT', 'MIN', 'MAX', 'LEN', 'ZEROS', 'RANGE', 'CAR', 'COPIE') + FICHIERS_HOTE
# type -> (type C, code array.array, octets)
STOCKAGE = {'INT': ('int64_t', 'q', 8), 'FLOAT': ('double', 'd', 8),
            'INT32': ('int32_t', 'i', 4), 'UINT8': ('uint8_t', 'B', 1),
            'FLOAT32': ('float', 'f', 4)}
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
    octets = bytes(max(0, min(255, int(v))) for v in tab[:larg * haut])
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


def _fichier_appel(nom, args, exiger):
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
            if niveau != 0:
                raise self.err("SHARED doit etre au debut du kernel, pas dans un IF ou un WHILE", pos)
            if typ is None:
                raise self.err("dans un kernel type, SHARED a besoin d'un type : "
                               "SHARED INT nom[taille]", pos)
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
                raise self.err(f"variable inconnue '{e[1]}'", pos)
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
        raise self.err(f"fonction inconnue '{nom}'", pos)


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

    def __init__(self, nom, params, corps, fonctions=None, _parent=None):
        self.nom, self.params, self.corps = nom, params, corps
        self.fonctions = fonctions or {}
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
            self.emit("#pragma omp critical(mc_atomique)")
            self.emit("{")
            self.emit(f"    int64_t k_ = ix(c,{site},{ti},n_{arr});")
            cur = f"a_{arr}[k_]"
            if op == 'ADD':
                if t == 'INT' and len(s) == 6:               # INT32 : la somme doit tenir en 32 bits
                    self.emit(f"    {cur} = chk_i32(c,{site},add_i(c,{site},{cur},{tv}));")
                elif t == 'INT':
                    self.emit(f"    {cur} = add_i(c,{site},{cur},{tv});")
                else:
                    self.flottant_atomique = True
                    self.emit(f"    {cur} = {cur} + {tv};")
            else:
                cmp_ = '<' if op == 'MIN' else '>'
                self.emit(f"    {cur} = ({tv} {cmp_} {cur}) ? {tv} : {cur};")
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
                self.emit(f"    if (++K_{k}[t_] > {MAX_ITERATIONS}) fail(c,K_BOUCLE,{site},0,0);")
                self.bloc(s[2])
                self.emit("}")
                return
            self.emit("{")
            self.emit(f"    int64_t {k} = 0;")
            self.emit(f"    while ({self.vrai(code, t)}) {{")
            self.emit(f"        if (++{k} > {MAX_ITERATIONS}) fail(c,K_BOUCLE,{site},0,0);")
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
        for n, t in self.params:
            i = _ident(n)
            if t in CTYPE:
                champs.append(f"    {CTYPE[t]} v_{i};")
                lecture.append(f"    lire(&A.v_{i}, sizeof({CTYPE[t]}), f);")
            else:
                ct = CTYPE[t[:-2]]
                champs.append(f"    {ct}* a_{i}; int64_t n_{i};")
                lecture.append(f"    lire(&A.n_{i}, 8, f); "
                               f"A.a_{i} = ({ct}*)malloc((size_t)A.n_{i} * sizeof({ct}) + 8); "
                               f"if (!A.a_{i}) _exit(2); "
                               f"lire(A.a_{i}, (size_t)A.n_{i} * sizeof({ct}), f);")
                ecriture.append(f"    fwrite(A.a_{i}, sizeof({ct}), (size_t)A.n_{i}, o);")
        return champs, lecture, ecriture

    @staticmethod
    def _main(lecture, ecriture):
        return ["int main(int argc, char** argv) {",
                "    if (argc < 6) return 2;",
                "    FILE* f = fopen(argv[1], \"rb\"); if (!f) return 2;",
                "    Args A; memset(&A, 0, sizeof A);",
                "    if (argc < 12) return 2;",
                "    int64_t G = atoll(argv[3]), B = atoll(argv[4]); int par = atoi(argv[5]);",
                "    DBX = atoll(argv[6]); DBY = atoll(argv[7]); DBZ = atoll(argv[8]);",
                "    DGX = atoll(argv[9]); DGY = atoll(argv[10]); DGZ = atoll(argv[11]);",
                *lecture,
                "    fclose(f);",
                "    double t0 = maintenant();",
                "    if (par) {",
                "        #pragma omp parallel for schedule(static)",
                "        for (int64_t b = 0; b < G; b++) run_block(&A, b, G, B);",
                "    } else {",
                "        for (int64_t b = 0; b < G; b++) run_block(&A, b, G, B);",
                "    }",
                "    double t1 = maintenant();",
                "    FILE* o = fopen(argv[2], \"wb\"); if (!o) return 2;",
                *ecriture,
                "    fclose(o);",
                "    printf(\"TIME %.9f\\n\", t1 - t0);",
                "    return 0;",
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
            haut.append(f"    const int64_t n_{i} = {taille}; {ct}* const a_{i} = S->a_{i}; (void)a_{i};")
            alloc.append(f"    S.a_{i} = ({ct}*)calloc({taille}, sizeof({ct})); CHK(S.a_{i});")
            libre.append(f"    free(S.a_{i});")
        for nom, t in self.etendus:
            ct = CTYPE[t]
            champs_blk.append(f"    {ct}* X_{nom};")
            haut.append(f"    {ct}* const X_{nom} = S->X_{nom};")
            alloc.append(f"    S.X_{nom} = ({ct}*)calloc((size_t)B_ + 1, sizeof({ct})); CHK(S.X_{nom});")
            libre.append(f"    free(S.X_{nom});")
        for k, (ws, tv) in enumerate(self.warps):
            _, _n, wop, wargs, _p = ws
            tampons = [(f"Wv{k}", CTYPE['INT' if wop in OPS_WARP_ENTIER else tv])]
            if len(wargs) == 2:
                tampons.append((f"Ws{k}", CTYPE['INT']))
            for nm, ct in tampons:
                champs_blk.append(f"    {ct}* {nm};")
                haut.append(f"    {ct}* const {nm} = S->{nm};")
                alloc.append(f"    S.{nm} = ({ct}*)calloc((size_t)B_ + 1, sizeof({ct})); CHK(S.{nm});")
                libre.append(f"    free(S.{nm});")
        for k in self.compteurs:
            champs_blk.append(f"    int64_t* K_{k};")
            haut.append(f"    int64_t* const K_{k} = S->K_{k};")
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

    def __init__(self, nom, params, corps, fonctions=None, _parent=None):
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


def _fabriquer_bibliotheque():
    biblio = {}
    for nom, modele in {**_MODELES, **_MODELES_FUNC, **_MODELES_MIXTES}.items():
        morceaux = []
        for suffixe, typ, zero, un in (('i', 'INT', '0', '1'), ('f', 'FLOAT', '0.0', '1.0')):
            morceaux.append(modele.replace('@s', suffixe).replace('@T', typ)
                            .replace('@Z', zero).replace('@U', un))
        biblio[nom] = "\n".join(morceaux)
    for extra in (_SEULEMENT_ENTIERS, _FUNC_ENTIERES, _FUNC_FLOTTANTES, _MODULES_UINT8,
                  {'aleatoire': _FUNC_ALEATOIRE_I}):
        for nom, src in extra.items():
            biblio[nom] = biblio.get(nom, '') + "\n" + src
    return biblio


BIBLIOTHEQUE = _fabriquer_bibliotheque()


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
                 reel_seul=False):
        self.mode_c, self.omp, self.comparer = mode_c or comparer or opencl, omp, comparer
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
            elif noeud[0] == 'import' and not _module:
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
        options_en_attente = set()
        for noeud in programme:
            genre = noeud[0]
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
            raise ErreurKuc(f"bibliotheque inconnue '{nom}' (connues : "
                             f"{', '.join(sorted(BIBLIOTHEQUE))})", pos[0], 'hote', pos[1])
        if nom in self.importes:
            return
        programme = self.verifier_types(Parser(lexer(BIBLIOTHEQUE[nom])).programme())
        for n in programme:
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
        _, nom, grille_e, bloc_e, args_e, pos = noeud
        # v2.32.6 : un LAUNCH dans une boucle s'execute plusieurs fois ; son en-tete n'est ecrit qu'une fois
        fiche = self._nb_lancements.setdefault(id(noeud), [nom, 0])
        fiche[1] += 1
        self._repete = fiche[1] > 1
        try:
            if nom not in self.kernels:
                raise ErreurKuc(f"kernel inconnu '{nom}'")
            params, corps, options = self.kernels[nom]
            dg = self._dimensions(grille_e, "nombre de blocs")
            db = self._dimensions(bloc_e, "threads par bloc")
            grille, bloc = dg[0] * dg[1] * dg[2], db[0] * db[1] * db[2]
            self.dims = (dg, db)
            self.nd = isinstance(grille_e, tuple) and grille_e[0] == 'tuple' or \
                isinstance(bloc_e, tuple) and bloc_e[0] == 'tuple'
            args = [self.eval(a, self.globals) for a in args_e]
            if len(args) != len(params):
                raise ErreurKuc(
                    f"le kernel '{nom}' attend {len(params)} argument(s), {len(args)} recu(s)")
            args = self._verifier_arguments(nom, params, args)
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
            self.out(f"[LAUNCH {nom}] grille {ff(self.dims[0])} = {grille} bloc(s) x bloc "
                     f"{ff(self.dims[1])} = {bloc} thread(s) = {grille * bloc} threads")
        else:
            self.out(f"[LAUNCH {nom}] {grille} bloc(s) x {bloc} thread(s) = {grille * bloc} threads")
        if self.ecrire_opencl:
            self._ecrire_cl(nom, params, corps)
        if self.reel and self._lancer_reel(nom, params, corps, options, args, grille, bloc, pos):
            return
        if self.mode_c and self._lancer_c(nom, params, corps, options, args, grille, bloc, pos):
            return
        self._lancer_emulateur(nom, params, corps, options, args, grille, bloc, pos)

    # ---------- backend C (v2.3) ----------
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
                    self.generes[cle] = GenerateurC(nom, params, corps, self.fonctions).generer()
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
        drapeaux = ['-O2', '-ffp-contract=off', '-fno-math-errno', '-w']
        if omp:
            drapeaux.append('-fopenmp')
        if 'pthread.h' in code:
            drapeaux.append('-pthread')
        cle = hashlib.sha256((code + ' '.join(drapeaux)).encode()).hexdigest()[:16]
        if cle in self.binaires:
            return self.binaires[cle], 0.0, omp
        dossier = self._dossier()
        src = os.path.join(dossier, f"{_ident(nom)}_{cle}.c")
        exe = src[:-2]
        with open(src, 'w') as f:
            f.write(code)
        if self.garder_c:
            try:
                with open(f"kernel_{_ident(nom)}.c", 'w') as f:
                    f.write(code)
                self._notice(f"[C] code ecrit dans kernel_{_ident(nom)}.c")
            except OSError as e:
                self._notice(f"[C] impossible d'ecrire kernel_{_ident(nom)}.c : {e.strerror}")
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
        self.binaires[cle] = exe
        return exe, time.perf_counter() - t0, omp

    @staticmethod
    def _message_c(kind, x, y):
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
            return "boucle infinie probable (trop de tours)"
        if nom == 'wdiverge':
            return MSG_WARP_DIVERGENT
        if nom == 'diverge':
            return ("SYNC divergent : certains threads ont termine pendant que "
                    "d'autres attendent a la barriere (deadlock sur un vrai GPU)")
        return "memoire insuffisante pour ce bloc"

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
        tampon = bytearray()
        try:
            for (p, typ), a in zip(params, args):
                if not typ.endswith('[]'):
                    tampon += struct.pack('=' + STOCKAGE[typ][1], a)
                else:
                    tampon += struct.pack('=q', len(a))
                    pre = self._emballes.get(id(a))
                    if (pre is not None and pre[0] is a and len(pre[1]) == len(a)
                            and pre[1].typecode == STOCKAGE[typ[:-2]][1]):
                        tampon += pre[1].tobytes()           # deja converti (et verifie) par _verifier_arguments
                    else:
                        tampon += array.array(STOCKAGE[typ[:-2]][1], a).tobytes()
        except (OverflowError, struct.error):
            raise _Repli("une valeur ne tient pas dans 64 bits") from None
        dossier = self._dossier()
        f_in, f_out = os.path.join(dossier, "in.bin"), os.path.join(dossier, "out.bin")
        with open(f_in, 'wb') as f:
            f.write(tampon)

        def lancer_exe(par):
            if os.path.exists(f_out):
                os.remove(f_out)
            (gx, gy, gz), (bx, by, bz) = self.dims
            return subprocess.run([exe, f_in, f_out, str(grille), str(bloc), '1' if par else '0',
                                   str(bx), str(by), str(bz), str(gx), str(gy), str(gz)],
                                  capture_output=True, text=True, timeout=3600)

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
                raise ErreurKuc(self._message_c(int(kind), 0, 0), None, f"bloc {int(b)}", None)
            raise ErreurKuc(self._message_c(int(kind), int(x), int(y)), ligne_src,
                             f"bloc {int(b)}, thread {int(t)}", col)
        if r.returncode != 0:
            raise ErreurKuc(f"le programme C s'est arrete anormalement (code {r.returncode})")
        t_calc = 0.0
        for l in r.stdout.splitlines():
            if l.startswith('TIME '):
                t_calc = float(l.split()[1])
        with open(f_out, 'rb') as f:
            donnees = f.read()
        sortie, pos = [], 0
        for (p, typ), a in zip(params, args):
            if typ.endswith('[]'):
                n = len(a)
                tab = array.array(STOCKAGE[typ[:-2]][1])
                tab.frombytes(donnees[pos:pos + tab.itemsize * n])
                pos += tab.itemsize * n
                sortie.append(tab.tolist())
            else:
                sortie.append(a)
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
                tabs, t_comp, t_calc, omp = self._lancer_c_brut(
                    nom, params, copies, grille, bloc, gen, self.omp)
        except _Repli as r:
            self._notice(f"[{self.lib}] kernel '{nom}' : emulateur utilise ({r})")
            return False
        except ErreurKuc as err:
            if err.ligne is None:
                err.ligne, err.col = pos
            raise

        tolerance = self.omp and gen[2]['flottant_atomique']
        if not self.comparer:
            for (p, typ), a, nouveau in zip(params, args, tabs):
                if typ.endswith('[]'):
                    a[:] = nouveau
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
            for b in range(grille):
                partage = {}
                threads = []
                if avec_dims:
                    fixes = {'gridDim.x': gx, 'gridDim.y': gy, 'gridDim.z': gz,
                             'blockDim.x': bx, 'blockDim.y': by, 'blockDim.z': bz,
                             'blockIdx.x': b % gx, 'blockIdx.y': (b // gx) % gy,
                             'blockIdx.z': b // (gx * gy)}
                for t in range(bloc):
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
        for s in instrs:
            yield from self.exec_instr(s, env, partage)

    def exec_instr(self, s, env, partage):
        genre = s[0]
        pos = s[-1]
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
                if self.eval(s[1], env) != 0:
                    yield from self.exec_bloc(s[2], env, partage)
                else:
                    yield from self.exec_bloc(s[3], env, partage)

            elif genre == 'while':
                compteur = 0
                while self.eval(s[1], env) != 0:
                    compteur += 1
                    if compteur > MAX_ITERATIONS:
                        raise ErreurKuc("boucle infinie probable (trop de tours)")
                    yield from self.exec_bloc(s[2], env, partage)

            else:
                raise ErreurKuc(f"instruction inconnue : {genre}")

        except ErreurKuc as err:
            if err.ligne is None:
                err.ligne, err.col = pos
                err.ctx = env.get('__ctx__')
            raise
        except (TypeError, ValueError):
            raise ErreurKuc(_msg_types(None), pos[0], env.get('__ctx__'), pos[1]) from None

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
            raise ErreurKuc(f"variable inconnue '{e[1]}'")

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
            if noeud and noeud[0] in ('sync', 'warp', 'launch') and len(noeud) >= 2:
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
                        if compteur > MAX_ITERATIONS:
                            raise ErreurKuc("boucle infinie probable (trop de tours)",
                                             s[-1][0], env.get('__ctx__'), s[-1][1])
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
                    if compteur > MAX_ITERATIONS:
                        raise ErreurKuc("boucle infinie probable (trop de tours)",
                                         pos[0], env.get('__ctx__'), pos[1])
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
            raise ErreurKuc(f"fonction inconnue '{nom}'")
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
        raise ErreurKuc(f"fonction inconnue '{nom}'")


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
             opencl=False, ecrire_opencl=False, reel=False, reel_seul=False):
    tokens = lexer(source)
    if afficher_tokens:
        for t in tokens:
            print(f"Token : {t[0]:<8} | {t[1]!r:<10} | ligne {t[2]}, col {t[3]}")
    programme = Parser(tokens).programme()
    if afficher_ast:
        pprint(programme, width=80)
    interprete = Interprete(sortie, courses=courses, mode_c=mode_c, omp=omp, comparer=comparer,
                            garder_c=ecrire_c, temps=temps, opencl=opencl,
                            ecrire_opencl=ecrire_opencl, reel=reel, reel_seul=reel_seul)
    try:
        interprete.run(programme)
        if ecrire_opencl:
            interprete.ecrire_tous_opencl()
    finally:
        interprete.nettoyer()
    return interprete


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
# IMPORT maths  : carre_i borner_i signe_i pgcd puissance melange ...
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
                   '--sonde-opencl', '--opencl-seul', '--help', '--nouveautes')


def texte_aide():
    """Les commandes seulement : tout ce qui precede la premiere ligne NOUVEAUTES de l'en-tete du fichier."""
    return __doc__.split("NOUVEAUTES v", 1)[0].rstrip() + "\n"


def texte_nouveautes():
    """L'historique detaille : de la premiere ligne NOUVEAUTES jusqu'a la fin de l'en-tete."""
    return "NOUVEAUTES v" + __doc__.split("NOUVEAUTES v", 1)[1]


def main(argv):
    if '-h' in argv or '-?' in argv:
        argv = ['--aide'] + [a for a in argv if a not in ('-h', '-?')]
    options = [a for a in argv if a.startswith('--')]
    fichiers = [a for a in argv if not a.startswith('--')]

    inconnues = [o for o in options if o not in OPTIONS_CONNUES]
    if inconnues:
        print(f"Option inconnue : {inconnues[0]}  (connues : {', '.join(OPTIONS_CONNUES)})")
        return 2
    if '--version' in options:
        print(f"kuc v{VERSION}")
        return 0
    if '--aide' in options or '--help' in options:
        print(texte_aide())
        return 0
    if '--nouveautes' in options:
        print(texte_nouveautes())
        return 0
    if '--exemples' in options:
        ecrire_exemples()
        return 0
    if '--bibliotheque' in options:
        lister_bibliotheque()
        return 0
    if '--sonde-opencl' in options:
        return sonde_opencl()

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
                     reel_seul='--opencl-seul' in options)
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
