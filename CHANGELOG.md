# Journal des changements

Les décisions et les mesures de chaque version sont consignées par l'auteur dans un Document Maître (DM) ; les points importants sont repris ici.
Les versions 1 à 2.21 s'appelaient `mini_cuda.py` (API : `kuda.py`, extension `.kuda`) ; le projet s'appelle KuC depuis la 2.22.

## 2.39.1 — le film du TP 7 marche aussi sans PIL

- Le film du TP 7 ouvrait la vidéo avec la qualité JPEG 75, qui demande la bibliothèque PIL : sur une machine sans PIL (comme celle des tests automatiques de GitHub), il s'arrêtait avec « la qualité JPEG demande PIL ». Il laisse maintenant KuC choisir (JPEG si PIL est là, images brutes sinon). Aucun changement du langage.

## 2.39 — quinze jours de travail réunis (2.33.1 à 2.38.8)

Les versions 2.33.1 à 2.38.8 n'ont jamais été publiées à part : elles sont toutes réunies dans cette version, d'où le saut de numéro. Le détail de chaque étape est conservé plus bas, avec l'entrée « fait partie de la 2.39 ». En résumé :

- **Langage** : `ECRIRE_SON`/`LIRE_SON`/`TAUX_SON` ; le type `COMPLEX` dans les kernels ; `TOUCHE()` et `DOIGT()` ; la vidéo (`OUVRIR_VIDEO`, `AJOUTER_IMAGE`, `FERMER_VIDEO`, couleur, son facultatif) ; `LOCAL`, `FIXE`, `GROUPE`.
- **Bibliothèque** : de 10 à 19 modules (`fourier`, `sons`, `video`, `complexes`, `equadiff`, `calcul`, `polynomes`, `algebre`, `cumuls`), 159 outils ; chaque outil et chaque module a son aide dans le terminal (`python kuc.py --bibliotheque tri_i`), ainsi que chaque mot du langage (`python kuc.py --aide ABS`).
- **Moteur** : `kuc.Session` (charger un programme une fois), tableaux gardés entre les `LAUNCH`, vrais atomiques en C+OpenMP, répartition `auto` des blocs, threads OpenMP qui dorment entre deux `LAUNCH`, `--memoire` sur Android.
- **Outils** : `--pas-a-pas`, `--verifier`, `--formater`, `--console`, `--profil`, `--suivre`, `--tester-bibliotheque`, `--tours-max`.
- **Documentation** : sept Travaux Pratiques guidés (de `PRINT` à un petit film), tutoriels 3 à 6, « un même programme, plusieurs cibles », logo officiel.
- **Tests** : de 388 (à la 2.34.5) à 431.

## 2.38.8 — la ligne `[LAUNCH …]` en 2D/3D plus claire (fait partie de la 2.39)

- Pour un `LAUNCH` à grille ou bloc en 2D/3D, la ligne disait `grille 1 = 1 bloc(s) x bloc 2x2x2 = 8 thread(s) = 8 threads` : le `x` voulait dire « fois » au milieu, et « dimension » dans `2x2x2`. Elle dit maintenant `grille 1 = 1 bloc(s) ; chaque bloc 2x2x2 = 8 thread(s) ; total : 8 threads`. La forme 1D (`1 bloc(s) x 4 thread(s) = 4 threads`) ne change pas.

## 2.38.7 — `ppcm` ; la graine expliquée (fait partie de la 2.39)

- **Ajout** : `ppcm(a, b)` dans `IMPORT maths` (plus petit commun multiple ; 0 si l'un des nombres vaut 0), à côté de `pgcd`. 159 outils.
- La graine du hasard est un nombre quelconque (les exemples utilisent maintenant 42 ; 2026 n'était qu'une habitude, pas une année spéciale) : la documentation le dit.

## 2.38.6 — chaque module se présente (fait partie de la 2.39)

- `python kuc.py --bibliotheque aleatoire` commence par **« Qui est-ce ? »** et **« Pourquoi l'utiliser ? »** pour chacun des 19 modules ; la liste générale donne une ligne par module ; l'aide d'un outil rappelle en une phrase le module auquel il appartient.
- Suite à une remarque d'un essai : `rand_entier(1, 6)` donne toujours 1, car le premier argument est un **état** et non une borne. L'aide de `rand_entier` et `rand_unite_f` et `BIBLIOTHEQUE.md` le disent, avec un exemple de six lancers de dé.

## 2.38.5 — l'aide des mots du langage ; TP 5 et TP 6 repris pour les débutants (fait partie de la 2.39)

- `python kuc.py --aide ABS` (ou `--bibliotheque ABS`, en majuscules ou en minuscules, avec ou sans `()`) affiche, pour un **mot du langage**, sa forme, ce qu'il fait, un programme d'exemple et son résultat réel : les fonctions (`ABS`, `SQRT`, `MIN`, `MAX`, `LEN`, `ZEROS`, `RANGE`, `CAR`, `COPIE`, `INT`, `FLOAT`, `FLOAT32`, `FIXE`), les instructions (`PRINT`, `FOR`, `WHILE`, `IF`/`ELSE`, `BREAK`, `CONTINUE`, `KERNEL`, `FUNC`/`RETURN`, `LAUNCH`, `IMPORT`), les mots de kernel (`threadIdx`, `blockIdx`, `blockDim`, `gridDim`, `SHARED`, `LOCAL`, `SYNC`, `ATOMIC_*`, `COMPLEX`) et les mots de fichiers (images, CSV, sons, vidéos). `SLEEP`, `EFFACER`, `TOUCHE`, `DOIGT` sont montrés sans être lancés. Un outil de la bibliothèque garde son aide ; un nom inconnu reçoit une suggestion. Les exemples qui écrivent un fichier tournent dans un dossier temporaire ; les tests vérifient chaque mot.
- **TP 5** : il commence maintenant par un drapeau en trois bandes (vert, rouge, jaune), fait avec deux boucles `FOR` et quelques nombres, avant le dégradé, le plasma et le fondu ; l'élève change les nombres pour faire le sien.
- **TP 6** : repris depuis zéro : un son comme suite de nombres, un premier son écrit à la main, chaque argument de `son_sinus_f` expliqué, deux notes puis un accord, une mélodie sans enveloppe, puis l'enveloppe, puis la vidéo avec son.
- **TP 3** : une note dit qu'un nombre seul pour la grille veut dire `(n, 1)`. **UN_PROGRAMME_PLUSIEURS_CIBLES.md** : une section dit à qui la page s'adresse (après les TP 1 à 3).

## 2.38.4 — un même programme, plusieurs cibles (fait partie de la 2.39 ; documentation et test)

- **Ajout** : `docs/UN_PROGRAMME_PLUSIEURS_CIBLES.md` : un seul kernel lancé dans l'émulateur, en C (un cœur, tous les cœurs), puis converti en OpenCL, avec `--comparer`, `--ecrire-opencl` et `--comparer --opencl`. Un tableau dit ce qui est mesuré (émulateur, C, simulateur OpenCL, Tesla T4, Adreno 506) et ce qui ne l'est pas (autres GPU), et deux limites : même résultat n'est pas même vitesse, et KuC n'est pas compatible avec CUDA. Le programme est lancé par les tests, ainsi que ses deux comparaisons.

## 2.38.3 — l'aide de chaque outil de la bibliothèque (fait partie de la 2.39)

- `python kuc.py --bibliotheque tri_i` (ou `--aide tri_i`) affiche la signature de l'outil, ce qu'il fait, **un programme d'exemple** et **son résultat réel** (calculé au moment de l'affichage). `python kuc.py --bibliotheque tri` donne la liste d'un module avec une phrase par outil. Un nom mal écrit reçoit une suggestion.
- Les 158 outils des 19 modules ont leur aide ; les tests vérifient que chaque outil en a une et que chaque exemple tourne sans erreur.

## 2.38.2 — TP 3 pour les débutants ; documentation remise à jour (fait partie de la 2.39 ; pas de changement du langage)

- **TP 3 refait** : explique le passage de la dimension 1 (TP 2) à la dimension 2, ce que sont colonne, ligne, `larg` (largeur) et `haut` (hauteur), la formule `y * larg + x` avec un tableau de 6 × 3 cases et son inverse (`x = case % larg`, `y = case / larg`), les équipes en 2D, et le centre d'un disque (`cx`, `cy`) écrit explicitement. Deux petits programmes montrent les numéros `x`, `y` et l'équipe de chaque peintre.
- **Documentation en retard corrigée** : `BIBLIOTHEQUE.md` et `TUTORIEL_6.md` disaient que KuC n'avait pas de type complexe (le type `COMPLEX` existe depuis la 2.35) et que la vidéo s'écrivait seulement depuis Python ; le glossaire gagne COMPLEX, les mots vidéo, son, `TOUCHE`/`DOIGT` ; le README est mis à jour (types, fichiers, nombre de tests).

## 2.38.1 — sept Travaux Pratiques guidés (fait partie de la 2.39 ; documentation et tests, pas de changement du langage)

- **Ajout** : `docs/TP.md` et `docs/TP_1.md` à `docs/TP_7.md` : de `PRINT` à un petit film personnel (étoiles, fractale `COMPLEX`, titre avec le mot de l'utilisateur, fondus, musique). Chaque TP donne des programmes complets, la sortie attendue, des défis et leurs corrigés repliés.
- Chaque extrait `kuc` des TP est exécuté par les tests (ceux marqués `<!-- c -->` en C avec OpenMP) et sa sortie annoncée est comparée ; les erreurs voulues sont vérifiées.
- `TUTORIEL_4.md` renvoie vers `OUVRIR_VIDEO` (2.38.0) et les TP.

## 2.38.0 — le langage écrit des vidéos, image par image (fait partie de la 2.39 ; décision de langage de l'auteur)

- **Ajout** : `OUVRIR_VIDEO("film.avi", largeur, hauteur, images_par_seconde, canaux)`, `AJOUTER_IMAGE(tableau)`, `FERMER_VIDEO()` ou `FERMER_VIDEO(son, taux)` (programme principal seulement, comme `ECRIRE_SON`). Gris (1 canal) ou couleur (3 canaux), son facultatif.
- Chaque image est codée et rangée dans un fichier temporaire (`film.avi.part`) au moment de `AJOUTER_IMAGE` : la mémoire ne garde que la taille de chaque image, donc une longue vidéo ne remplit pas la mémoire du téléphone. À la fermeture, l'AVI est assemblé ; il est **identique octet pour octet** à celui de `kuc.ecrire_avi` avec les mêmes images (vérifié par un test).
- JPEG : sixième argument facultatif (1 à 100 ; 0 = brut) ; par défaut 85 avec PIL, brut sans.
- Limites : une seule vidéo ouverte à la fois ; le nom doit finir par `.avi` et suit les règles des autres fichiers (relatif, jamais un `.kuc` ou `.py`) ; MP4 n'existe pas (aucun codec à installer).

## 2.37.2 — plus de copie privée des tableaux que le kernel ne fait que lire (fait partie de la 2.39 ; décision de moteur)

- **Constat** : mesuré sur le Tecno, le tube vers le programme C ne coûte que 43–70 µs par aller-retour ; ce n'est pas lui qui pèse. En revanche le programme C copiait chaque tableau partagé avant le calcul puis le recopiait après, même quand le kernel ne l'écrivait pas.
- **Maintenant** : un tableau que le kernel ne peut pas écrire (déterminé par l'analyse du kernel ; au moindre doute, appel de FUNC par exemple, on copie comme avant) est lu directement dans le fichier partagé. Les tableaux écrits gardent la copie privée : une erreur en plein kernel les laisse intacts, comme avant.
- **Mesuré dans le bac à sable** (2 cœurs) : partie 1 de `meteo.kuc` 8,4 s → 6,3 s ; sorties identiques. Le gain sur téléphone n'est pas encore mesuré.

## 2.37.1 — les threads OpenMP dorment entre deux LAUNCH (fait partie de la 2.39 ; décision de moteur)

- **Mesuré** sur le Tecno (partie 1 de `meteo.kuc`, 6 466 LAUNCH) : réglage par défaut 45,4 s ; threads qui dorment (`OMP_WAIT_POLICY=passive`) 35,9 s ; 4 threads 36,5 s. Le temps compté en C passe de 10,1 à 4,7 s ; les ≈ 31 s restants (Python côté hôte, tube vers le programme C) ne bougent pas.
- Maintenant kuc lance le programme C avec `OMP_WAIT_POLICY=passive` sauf si tu l'as réglé toi-même ; `KUC_OMP_ATTENTE=active` redonne l'ancien comportement.
- **Limite** : le gain mesuré (≈ 20 %) est sur un cas à milliers de petits LAUNCH ; un noyau long et unique n'y gagne rien.

## 2.37.0 — tableaux gardés dans la mémoire du programme C entre les LAUNCH ; WHILE et IF ne coupent plus la suite (fait partie de la 2.39 ; décision de moteur)

- **Constat** : dans une boucle WHILE contenant des milliers de LAUNCH, une instruction de l'hôte non transparente (par exemple un `IF pas % 150 == 0` qui affiche un tableau) terminait la suite à chaque tour, donc tous les tableaux étaient recopiés vers/depuis le programme C à chaque pas. Sur le Tecno, `carte_meteo.py` : 208 s dont seulement 16 s de calcul C.
- **Maintenant** : (a) les tableaux sont dans un fichier projeté en mémoire (`mmap`) que le programme C ouvre en `MAP_SHARED` : plus de recopie via des tampons ; le C travaille sur une copie privée et ne réécrit qu'en cas de succès, donc une erreur en plein noyau laisse les tableaux inchangés comme avant ; (b) un `IF` dont la condition ne touche pas aux tableaux gardés est une « barrière » : condition fausse → rien, vraie → les tableaux sont rendus puis le corps s'exécute ; un `WHILE` dont la condition et le corps sont admissibles reste dans la suite.
- **Mesuré dans le bac à sable** (2 cœurs) : `meteo.kuc` ≈ 34 s → ≈ 27 s ; construction des tampons 5 s → 0,4 s. Résultats identiques (seul le dernier chiffre de la masse varie d'une exécution à l'autre : ordre des ATOMIC_ADD sous OpenMP, déjà le cas avant). Le gain sur téléphone n'est pas encore mesuré.
- Repli : `KUC_PARTAGE=non` (ancienne voie par tampons), `KUC_RESIDENT=non` (sans résidence).

## 2.36.4 — `--memoire` ne dépend plus du noyau ; tests qui cherchent les exemples où ils sont (fait partie de la 2.39)

- **Mesuré** sur le Tecno : avec `RLIMIT_DATA` (2.36.3), le programme C démarre bien, mais un tableau de 240 Mo dans une limite de 100 Mo n'est **pas** arrêté (le noyau ne fait pas respecter cette limite).
- Maintenant kuc compare lui-même la taille des tableaux du LAUNCH à `--memoire` et refuse avant de lancer, avec un message qui dit comment monter la limite. La limite du noyau reste en filet, là où elle marche.
- **Limite** : ce contrôle compte les tableaux passés au LAUNCH, pas la mémoire interne du programme C (un kernel n'en alloue pas dans KuC).
- Les tests des exemples (`fractale_zoom.py`, `spectre_son.py`…) cherchent dans `exemples/` puis à côté de `kuc.py` ; s'ils n'y sont pas, ils sont ignorés au lieu d'échouer.

## 2.36.3 — `--memoire` marche sur Android (fait partie de la 2.39 ; décision de moteur)

- **Mesuré** sur un Tecno Camon 19 (Pydroid3) : avec `--memoire=N`, le programme C s'arrêtait (code -6) pour toute limite jusqu'à 8192 Mo, avec ou sans OpenMP ; sans limite ou avec 16 384 Mo il marchait. Cause : la limite portait sur la mémoire *virtuelle* (`RLIMIT_AS`), que le programme C réserve largement d'avance sur Android.
- Maintenant la limite porte sur la mémoire réellement écrite (`RLIMIT_DATA`) : sur le même téléphone, 256 / 1024 / 4096 / 16 384 Mo passent, avec et sans OpenMP.
- Limite : `RLIMIT_DATA` compte les mappages privés écrits depuis le noyau Linux 4.7 ; sur un système plus ancien le plafond est moins strict.

## 2.36.2 — tableaux gardes en binaire a travers les instructions qui n'y touchent pas (fait partie de la 2.39 ; décision de moteur)

- **Mesuré** : le traitement d'images médicales (`image_medicale.kuc`, ~930 LAUNCH sur des tableaux de 262 144 cases) mettait 201 s sur un Tecno dont 14 s seulement de calcul en C. Cause : à chaque `LAUNCH`, chaque tableau était converti de liste Python en binaire puis reconverti en liste au retour, même s'il n'avait pas changé ; les tableaux ne restaient en binaire que pour des `LAUNCH` écrits **l'un derrière l'autre**.
- Maintenant, dans le programme principal, les tableaux restent en binaire à travers les instructions qui ne les lisent ni ne les écrivent (affectations de nombres, `IF`, `WHILE`, `PRINT` de nombres). Dès qu'une instruction cite un tableau (lecture, écriture, `FUNC`, alias), ce tableau est remis à jour avant elle. Aucune syntaxe nouvelle, résultats identiques (`KUC_RESIDENT=non` redonne l'ancien comportement).
- Chez moi : lot complet de `image_medicale.kuc` 39 s → 10,6 s, même sortie à la ligne près.
- Test ajouté : `residence_a_travers_les_instructions_2_36_2`.

## 2.36.1 — ATOMIC_* sans verrou global (fait partie de la 2.39 ; décision de moteur)

- **Mesuré** : un programme de cumuls (`analytique.kuc`, 7 `ATOMIC_ADD` par opération) mettait 51,8 s sur un Tecno 8 cœurs. Cause trouvée : en C + OpenMP, **tous** les `ATOMIC_*` du programme passaient par une seule zone critique OpenMP (`#pragma omp critical`), donc même deux cumuls sur des tableaux différents s'attendaient.
- Maintenant chaque `ATOMIC_ADD`, `ATOMIC_MIN`, `ATOMIC_MAX` est une vraie opération atomique du processeur sur sa case. Entiers : résultat identique et contrôles de dépassement (INT, INT32) conservés. `ATOMIC_ADD` sur FLOAT : même ordre non fixe qu'avant.
- Dans le bac à sable à 2 cœurs, 2 000 000 d'opérations de ce programme : 2 930 ms → 668 ms ; programme entier 20 s → 4,8 s, mêmes résultats.
- **Limite** : de nombreux threads qui cumulent dans la **même** case (une somme globale) se gênent toujours ; l'écriture du programme compte (cumuler par thread ou par bloc, puis additionner à la fin).
- Test ajouté : `atomiques_sans_verrou_2_36_1` (émulateur, C, C + OpenMP : mêmes valeurs, même erreur de dépassement).

## 2.36.0 — TOUCHE() et DOIGT() (fait partie de la 2.39 ; décision de langage de Michel, 26 déc.)

- **Programme principal seulement** (jamais dans un KERNEL : erreur claire). `t = TOUCHE()` rend **tout de suite** le code de la touche pressée (`'a'` = 97, Entrée = 10, Échap = 27 ; flèches : haut 1001, bas 1002, droite 1003, gauche 1004), ou 0 s'il n'y en a pas.
- Lecture : dans un vrai terminal, la touche est lue seule (mode brut, terminal remis en état à la sortie). Sinon, un fil de lecture prend les lignes tapées : la touche arrive à l'appui sur Entrée. Vérifié ici dans les deux modes (tube et pseudo-terminal) ; **non vérifié sur le terminal de Pydroid3** (`exemples/essai_touche.py` affiche quel mode est utilisé).
- `DOIGT()` (1 si le doigt touche l'écran), `DOIGT_X()`, `DOIGT_Y()` : valeurs données par le programme Python hôte avec `kuc.doigt(x, y)` / `kuc.doigt_relache()`. **Limite dite ouvertement** : un `.kuc` lancé seul depuis le terminal n'a pas de fenêtre, donc pas de doigt (0) ; la fonction ne sert que lorsqu'un programme Python (pygame…) lance KuC et la renseigne.
- `kuc.fournir_touches("abc")` ou une liste de codes : tests et rejeu d'une partie.
- Rien ne change pour les anciens programmes ; les noms `TOUCHE`, `DOIGT`, `DOIGT_X`, `DOIGT_Y` deviennent réservés.

## 2.35.0 — le type COMPLEX (fait partie de la 2.39 ; décision de langage de Michel, 26 déc.)

- Dans un KERNEL : paramètre `COMPLEX[] z` (paires entrelacées `[re0, im0, re1, im1, …]`, `z[i]` = cases 2i et 2i+1), `z = COMPLEX(a, b)`, `+ - * /`, `-` unaire, `==` et `!=`, mélange avec un nombre réel, `RE(z)`, `IM(z)`, `CONJ(z)`, `ABS(z)` (module).
- Le programme est **réécrit en FLOAT avant l'émulateur, le C et l'OpenCL** : les trois voient les mêmes calculs (émulateur == C au bit près, testé). Multiplication `(ar*br − ai*bi, ar*bi + ai*br)` ; division `d = br² + bi²` puis `((ar*br + ai*bi)/d, (ai*br − ar*bi)/d)` (formule simple, pas l'algorithme de Smith : écarts de l'ordre de 1e-16 avec Python, testé).
- Pas encore : COMPLEX dans une FUNC, un SHARED, un ATOMIC, un PRINT, en paramètre scalaire ou dans le programme principal (messages d'erreur clairs). Dans une condition (IF, WHILE), pas de calcul complexe imbriqué : écrire d'abord le complexe dans une variable. Une erreur d'indice sur un `COMPLEX[]` cite les cases à plat (2i, 2i+1).
- Les programmes sans COMPLEX ne changent pas. Exemple : `exemples/mandelbrot_complexe.kuc`. Le module `complexes` (c_mul_re…) reste disponible.

## 2.34.26 — la répartition `auto` devient le défaut du mode C avec OpenMP (fait partie de la 2.39)

- Décision de moteur (pas de langage), après ses mesures sur 8 cœurs (auto contre static) : blocs inégaux ×0,32 (17,3 → 5,5 ms), blocs égaux ×0,92, blocs minuscules ×1,46 (1,75 → 2,55 ms). Résultats identiques. `KUC_PLANNING=static` redonne l'ancien comportement.

## 2.34.25 — KUC_PLANNING=auto (fait partie de la 2.39)

- Nouvelle valeur `auto` : répartition dynamique par paquets de G / (16 × cœurs) blocs. Raison : sur son Tecno (8 cœurs), `dynamic` gagne ×1,2 à ×1,4 sur des blocs égaux mais perd ×4,3 sur des blocs minuscules (16 384 blocs de 32 threads : 1,6 → 6,8 ms) ; `guided` ne change presque rien. Le défaut reste `static` en attendant ses mesures de `auto`.

## 2.34.24 — trace des blocs et choix de la répartition en C (fait partie de la 2.39)

- Deux variables d'environnement pour le mode C avec OpenMP : `KUC_TRACE_BLOCS=fichier` écrit, pour chaque LAUNCH, une ligne `LAUNCH G B par` puis une ligne `bloc coeur début fin` par bloc (secondes ; seulement si G ≤ 1 000 000) ; `KUC_PLANNING=static|dynamic|guided` choisit la répartition des blocs entre les cœurs (`static` par défaut, comme avant : résultats inchangés).
- Exemple `kuc_de_linterieur.py` : mesure un même LAUNCH en répartition fixe puis dynamique et en fait une vidéo (qui peint quoi, quand). Sur le simulateur à 2 cœurs, 8 threads : cœurs occupés 44 % (fixe) contre 90 % (dynamique) ; à vérifier sur un téléphone à 8 cœurs.

## 2.34.23 — lecture audio : ce qui marche sur Pydroid3 (fait partie de la 2.39)

- Confirmé sur son téléphone : avec le bouton ▶ de Pydroid3 et un programme contenant `import pygame`, `kuc.jouer` joue (via `pygame.mixer`). Dans le Terminal, rien ne joue. Le message d'erreur explique cela ; exemple `exemples/jouer_un_son.py` ; `spectre_son.py` a la ligne voulue.

## 2.34.22 — lecture audio : pygame (fait partie de la 2.39)

- Retour de son téléphone : dans Pydroid3, `pyjnius` répond « No JNIEnv available in Terminal » (aussi avec ▶) et `am start` est refusé. `kuc.jouer` essaie maintenant `pygame.mixer` s'il est installé, et le message d'erreur conseille de l'installer. Pas encore essayé sur un vrai Android avant la livraison.

## 2.34.21 — lecture audio : AudioTrack (fait partie de la 2.39)

- Retour de son téléphone : pyjnius est là, mais `MediaPlayer` plante. `kuc.jouer` essaie d'abord `AudioTrack` (pyjnius), qui reçoit les échantillons directement, et affiche le texte de chaque erreur. Pas encore essayé sur un vrai Android avant la livraison.

## 2.34.20 — FFT de taille quelconque et 2D, lecture audio directe (fait partie de la 2.39)

- Module `fourier` : `fft_lignes_f`, `transposer_complexe_f`, `bluestein_avant_f`, `bluestein_apres_f`, `puissance_de_deux_sup_i`. Python : `kuc.fft(re, im, inverse)` (n quelconque, Bluestein) et `kuc.fft2(re, im, largeur, hauteur, inverse)` (côtés en puissances de 2). Émulateur et C identiques ; erreur relative 8e-14 pour 1 000 cases.
- `kuc.jouer(son, taux)`, `kuc.lecteurs_audio()`, `python kuc.py --jouer a.wav`, `--lecteurs-audio`, variable `KUC_LECTEUR`. Les moyens Android sont écrits d'après la documentation et n'ont pas été essayés sur un vrai Android avant la livraison.
- Exemples : `spectre_son.py` (accord joué puis analysé avec n = 8000), `fft_image.py` (flou d'image par filtre de fréquences).

## 2.34.19 — bac à sable (--delai, --memoire), ecrire_avi plus rapide (fait partie de la 2.39)

- `--delai=SECONDES` (temps maximum d'un LAUNCH, émulateur et C) et `--memoire=MO` (mémoire maximale du programme C) ; `KUC_DELAI`, `KUC_MEMOIRE`, `Session(..., delai=, memoire=)`. 0 = aucune limite (défaut : rien ne change).
- `ecrire_avi` : voie rapide `bytes(image)` quand les valeurs sont des entiers de 0 à 255 (5 fois plus vite ; les décimaux et les valeurs hors de 0..255 gardent leur comportement). Mesuré par lui : 2,7 s pour 90 images.
- `fractale_zoom.py` : couleurs plus claires, intérieur coloré, centre qui glisse en douceur, 10 s. `lorenz_video.py` : `garder()`.

## 2.34.18 — démos : fractales, Lorenz, mesure vidéo (fait partie de la 2.39)

- `exemples/fractale_zoom.py` (Mandelbrot en zoom, Julia animée), `exemples/lorenz_video.py` (3 000 trajectoires), `exemples/mesure_video.py` (où passe le temps). Tutoriel 6, étape 6. Aucun changement du moteur.

## 2.34.17 — SessionSure et comparer (fait partie de la 2.39)

- `kuc.SessionSure` : `Session` avec le détecteur de courses allumé en émulateur. `kuc.comparer(programme, valeurs)` : émulateur (détecteur allumé) contre C, avec détection des replis. Exemple `exemples/verifier_une_session.py`.
- Guide : encadré « `Session` ne cherche pas les courses par défaut » et mode d'emploi de `garder()` (mesuré : 0,128 s → 0,016 s par appel pour 1 million de cases).

## 2.34.16 — mathématiques : complexes, équations différentielles, calcul, polynômes, algèbre (fait partie de la 2.39)

- Cinq modules (`IMPORT complexes`, `equadiff`, `calcul`, `polynomes`, `algebre`), 48 nouveaux kernels et fonctions, **aucun changement du langage**.
- Vérifiés contre des valeurs connues ; émulateur et C identiques au bit près ; 19 modules au total.
- Tutoriel 6 (extraits testés). Testeur de bibliothèque : kernels à un seul bloc, tableaux de forme précise, `inf == inf` n'est plus pris pour un écart.

## 2.34.15 — autopsie : fuzzer « sain », nettoyage (fait partie de la 2.39)

- `tools/fuzz_c.py N graine sain` : programmes qui tournent (94 sur 100 comparent de vrais calculs, contre 12 sur 150 avant).
- Testeur de bibliothèque : `puissance` et `normale_f` reçoivent des entrées de leur domaine (tous les éléments sont comparés).
- `tools/nettoyer_depot.py` : trouve la vieille copie `kuc_restrict.py` (v2.34.3) et la supprime seulement après un « o ».
- Plus aucun nom d'utilisateur dans les exemples et les textes ; relecture des 13 « except … pass ».

## 2.34.14 — testeur automatique de la bibliothèque (fait partie de la 2.39)

- `--tester-bibliotheque [module ...] [--essais=N] [--graine=S]` : émulateur contre C sur les 14 modules, entrées aléatoires reproductibles, cas réduit en cas d'écart. 206 comparaisons identiques, 0 écart à la première exécution.
- Exemples `synthe.py` et `synthe3.py` : silence ajouté avant l'écho (plus de claquement final).

## 2.34.13 — logo officiel, conseil vidéo (fait partie de la 2.39)
- Logo : `kuc_logo_principal` et `kuc_logo_fond_clair` (SVG + PNG) montrent KuC avec KERNEL UNIFIED COMPILER dessous, alignés bord à bord (écart mesuré : 0 pixel) ; texte en tracés, sans police à installer. Les icônes carrées restent disponibles.
- Vidéo : un lecteur de galerie de téléphone lit l'AVI JPEG mais pas l'AVI brut ; VLC lit les deux. Conseil ajouté aux docs.
- Exemple `exemples/video_demo3.py` (plasma dont la teinte suit un glissando 330 → 660 Hz), proposé par un utilisateur de KuC.

## 2.34.12 — tutoriels 3, 4 et 5 (fait partie de la 2.39)
- `docs/TUTORIEL_3.md` (le son et la FFT), `docs/TUTORIEL_4.md` (images animées et vidéo), `docs/TUTORIEL_5.md` (les outils pour comprendre un programme). Les tests exécutent chaque extrait, le programme Python du tutoriel 4 et les commandes du tutoriel 5 : les sorties annoncées sont les vraies.
- Les tutoriels 1 et 2, et le README, y renvoient.

## 2.34.11 — vidéo : module `video`, `ecrire_avi`, `ecrire_gif` (fait partie de la 2.39)
- `IMPORT video` : `video_gris_vers_rgb_i`, `video_fondu_i`, `video_luminosite_i`, `video_defiler_i`.
- Python : `kuc.ecrire_avi(chemin, images, largeur, hauteur, fps, canaux, son, taux_son, jpeg)` (AVI avec son, images brutes ou JPEG via PIL ; décodage vérifié avec ffmpeg : pixels et son identiques), `kuc.ecrire_gif(...)` (PIL).
- Une erreur de lecture sur un mot du langage collé à un chiffre (`0FOR`) donne un indice, pour toutes les commandes.
- Exemple `exemples/video_demo.py`.

## 2.34.10 — LIRE_SON / TAUX_SON / ECRIRE_SON (fait partie de la 2.39)
- Nouvelles instructions du langage, programme principal seulement : `LIRE_SON("a.wav")`, `TAUX_SON("a.wav")`, `ECRIRE_SON("b.wav", tableau, taux)`. Noms réservés. Les fonctions Python `kuc.lire_wav` / `kuc.ecrire_wav` restent.
- `--formater` : un programme qui ne se lit pas est refusé avec l'erreur de lecture et un indice (mot collé : `0FOR`).
- Exemples : `synthe3.py` (flûte), `accordeur.py` avec fenêtre de Hann et pic affiné (réglages proposés par un utilisateur de KuC).

## 2.34.9 — module `sons`, fichiers WAV (fait partie de la 2.39)
- `IMPORT sons` : générateurs (`son_sinus_f`, `son_carre_f`, `son_scie_f`, `son_triangle_f`, `son_bruit_f`, `son_note_f`), effets (`son_gain_f`, `son_melange_f`, `son_echo_f`, `son_enveloppe_f`, `son_limiter_f`), filtres (`son_moyenne_mobile_f`, `son_passe_bas_f`, `son_passe_haut_f`), mesures (`son_crete_f`, `son_rms_f`, `son_pic_f`), conversion (`son_vers_pcm_i`, `pcm_vers_son_f`).
- Python : `kuc.ecrire_wav(chemin, echantillons, taux)`, `kuc.lire_wav(chemin)`. Le langage ne change pas (pas de `LIRE_SON` / `ECRIRE_SON` : décision à prendre).

## 2.34.8 — module `fourier` (fait partie de la 2.39)
- `IMPORT fourier` : `fft_f` (FFT directe et inverse sur place, `n` puissance de 2, un bloc, n'importe quel nombre de threads), `spectre_f`, `dft_f` (lente, tout `n`), `produit_complexe_f` (convolution), `puissance_de_deux_i`. Écart avec la transformée lente ≈ 1e-13 à 1024 points ; émulateur et C identiques au bit près.
- `--formater` coupe aussi les lignes : une instruction par ligne (un fichier écrit `KERNEL salut()PRINT x` était valide mais restait tel quel : mon explication par les fins de ligne était fausse pour ce fichier ; la correction des fins de ligne de 2.34.7 reste utile pour les fichiers qui en ont d'exotiques).
- Un module de la bibliothèque peut en importer un autre (`fourier` charge `maths`).

## 2.34.7 — correctifs des outils (fait partie de la 2.39)
- `--point=LIGNE` sur une ligne qui n'est pas une instruction (`END`, `ELSE`, vide) : un message le dit ; le point est déplacé sur la ligne suivante du kernel ou ignoré.
- Fins de ligne : `\r` seul, `\r\n`, `\u2028` sont lus comme des fins de ligne (avant, un `\r` seul faisait lire tout le fichier comme une seule ligne : `--formater` ne retrouvait pas les blocs).
- `--console` : `aide`, `quitter`, `quit`, `exit`, `vars`, `kernels`, `effacer`, `version` marchent sans les deux-points (sauf si une variable porte ce nom).

## 2.34.6 — quatre outils pour développer (fait partie de la 2.39)
- `--pas-a-pas[=THREAD]` : débogueur (suit un thread d'un kernel dans l'émulateur) avec points d'arrêt (`--point=LIGNE`, `b N`), `v` variables, `p expression`, `c`, `q`.
- `--verifier` : analyse statique (kernel jamais lancé, FUNC jamais appelée, IMPORT inutilisé, paramètre ou variable inutile, course probable, SYNC dans un IF dépendant du thread, `WHILE` toujours vrai sans `BREAK`, division par zéro littérale). Ce sont des soupçons.
- `--formater` / `--formater-ecrire` : réindentation à 4 espaces (le programme ne change pas : mêmes tokens, sinon refus).
- `--console` : console interactive, l'état (variables, kernels) reste entre les lignes.

## 2.34.5 — limite de tours réglable, messages d'erreur avec suggestions (fait partie de la 2.39)
- La limite de tours d'une boucle `WHILE` (1 000 000 par défaut) se règle : `--tours-max=NOMBRE`, variable `KUC_TOURS_MAX`, ou `Session(source, tours_max=NOMBRE)` ; `0` = aucune limite.
- Les erreurs « inconnu » proposent le nom le plus proche (`Tu voulais peut-être 'total' ?`) ; une fonction ou un kernel d'une bibliothèque non importée dit quel `IMPORT` ajouter ; `PRNT`, `print`, `WHIL`, `threadidx.x` sont expliqués ; l'erreur sur le nombre d'arguments d'un kernel donne leurs noms et types.

## 2.34.4 — kernels avec SYNC plus rapides (fait partie de la 2.39)

Le C genere pour les kernels qui utilisent SYNC declare ses tableaux de travail (variables de thread, memoire partagee, compteurs) en `__restrict`, et le C est compile en `-O3` au lieu de `-O2` : environ 30 % plus rapide sur un transformeur de 360 000 poids (mesure en bac a sable). Aucun resultat ne change (memes drapeaux de calcul : `-ffp-contract=off`, pas de `-ffast-math`).

## 2.34.3 — l'échange avec le C sans vider ni supprimer de fichier (fait partie de la 2.39)

in.bin est réécrit en place et out.bin est réécrit en place par le C (plus d'`open('wb')` ni de `remove` à chaque appel) : sur la mémoire flash d'un téléphone, vider un fichier de 850 Ko bloquait parfois 60 à 150 ms. Aucun résultat ne change.

## 2.34.2 — chronométrage par phase de l'échange avec le C (fait partie de la 2.39)
- `Interprete.phases_c` (aussi `session.interprete.phases_c`) : secondes cumulées pour construire le tampon, écrire `in.bin`, l'aller-retour avec le programme C (création/suppression de `out.bin` comprise), lire `out.bin`. Sert aux outils de mesure (le mouchard v6 les affiche) ; ne change aucun résultat.

## 2.34.1 — `Session.garder` : des tableaux qui restent dans le C d'un `appeler()` à l'autre (fait partie de la 2.39)
- `s.garder("pf", "ph", …)` : ces tableaux (listes du programme principal, donnés par `definir`) restent en binaire d'un `appeler()` à l'autre ; plus de conversion en liste Python à chaque image. `s.lire(nom)` remet la liste à jour (et le tableau repart de la liste au lancement suivant : à utiliser avant de modifier la liste à la main) ; **`s.copier(nom)`** rend une copie à jour et laisse le tableau en binaire (pour lire l'image à chaque image). Dans le dictionnaire rendu par `appeler()`, un tableau gardé peut être en retard : utiliser `lire` / `copier`. `s.definir(nom, liste)` remplace un tableau gardé. Une instruction du programme principal qui cite un tableau gardé le met d'abord à jour ; l'émulateur (repli) aussi.
- Mesure (bac à sable, fourmilière 800 fourmis, 4 pas par appel) : 40,7 → 4,0 ms par appel, état identique à la version sans `garder`. `jeu_fourmis.py` v1.1.0 l'utilise.
- Aucun changement du langage.

## 2.34.0 — tableaux résidents entre LAUNCH consécutifs (fait partie de la 2.39)
- Quand plusieurs `LAUNCH` se suivent dans le programme principal (ou dans le corps d'une boucle / d'un `IF` du programme principal, ou dans une `Session`), les tableaux **restent en binaire** d'un kernel au suivant au lieu d'être reconvertis en listes Python puis relus. Les listes sont remises à jour à la fin de la suite, avant l'émulateur (repli), en cas d'erreur, et avant toute expression de `LAUNCH` qui lit un tableau (`<<<1, a[0] + 3>>>`). Résultat identique ; mesuré dans le bac à sable : 8 kernels sur 100 000 cases 34 → 13 ms.
- Seulement en mode C, sans `--comparer`, OpenCL ni `--suivre`. `KUC_RESIDENT=non` rend l'ancien comportement.
- `--suivre` : la liste « [je lis : … ] » n'a plus de doublons.
- Aucun changement du langage. Étape 2 prévue : `s.garder(...)` pour garder des tableaux d'un `appeler()` à l'autre.

## 2.33.11 — `--suivre` : suivre UN thread ligne par ligne (fait partie de la 2.39)
- **`python kuc.py --suivre=3 programme.kuc`** montre, pour le thread 3 du bloc 0, chaque ligne exécutée : la ligne du programme, la valeur donnée à la variable (avec l'ancienne), la case de tableau écrite (`a[5] = 15 (avant : 5)`), les valeurs lues, chaque test `IF` / `WHILE` (vrai ou faux, tour numéro…), `ATOMIC_ADD`, `SYNC`. Les autres threads tournent sans bruit et le résultat du programme ne change pas.
- Formes : `--suivre=THREAD`, `--suivre=BLOC:THREAD`, `--suivre=KERNEL:BLOC:THREAD` (numéros depuis 0). Le suivi passe par l'émulateur, même avec `--c`. Au plus 300 lignes par LAUNCH (la suite est coupée avec un message). Les tableaux `LOCAL` sont montrés avec l'indice écrit par l'utilisateur.
- En Python : `kuc.executer(source, suivre=(None, bloc, thread))`.

## 2.33.10 — `--profil` : le profileur (fait partie de la 2.39)
- **`python kuc.py --c --profil programme.kuc`** affiche à la fin un tableau par kernel : nombre de lancements, mode (émulateur, C…), temps total / moyen / pire, **préparation** des tableaux (contrôle et conversion), **compilation**, **calcul** du kernel, **échange** avec le programme C, puis le temps du programme principal hors kernels. Suivent des **conseils** en français : repli sur l'émulateur (avec la raison), « essaie `--c` », préparation ou échange plus coûteux que le calcul, trop de lancements minuscules, compilation longue.
- Dans un programme Python : `s = kuc.Session(source, mode_c=True, profil=True)`, puis `print(s.rapport_profil())`.
- Ne change rien quand l'option est absente (aucun temps n'est mesuré).

## 2.33.9 — `LOCAL` : tableaux privés par thread ; 2.33.8 — `GROUPE` (font partie de la 2.39)
- **`LOCAL INT v[4]`** dans un KERNEL : un petit tableau privé à chaque thread (zéros au départ, taille constante de 1 à 64, indice vérifié, au plus 256 threads par bloc). Mot reconnu seulement à cet endroit (comme `UNTIL`) : un programme qui a une variable `LOCAL` ne change pas. Réalisation : un SHARED caché de N × 256 cases, `v[i]` = case `threadIdx * N + i` ; l'émulateur, le C et l'OpenCL s'en servent sans changement. Le détecteur de courses voit juste (chaque thread ne touche que ses cases).
- **`GROUPE agents(ax, ay, ad)`** (2.33.8), programme principal : un nom pour une liste de tableaux dans un LAUNCH ; développé à l'analyse, le moteur ne change pas.

## 2.33.7 — `FIXE(x, d)` : écrire un nombre avec d décimales (fait partie de la 2.39)
- **Nouvelle fonction du langage `FIXE(x, d)`**, programme principal seulement (comme `CAR`) : le nombre `x` (INT ou FLOAT) écrit avec `d` décimales (0 à 15), arrondi au plus proche, égalité vers l'éloigné de zéro (calcul exact sur la valeur binaire, avec `decimal`, donc le même résultat partout). Rend un texte, qui s'ajoute à un autre texte avec `+`. `-0.00` s'écrit `0.00`. Refusé dans un KERNEL avec un message clair. Aucun programme existant ne change : `FIXE` devient un mot réservé.

## 2.33.6 — module `cumuls` : somme cumulée (fait partie de la 2.39)
- **`IMPORT cumuls`** : `cumul_i(a, n)` / `cumul_f(a, n)` remplacent `a[i]` par `a[0] + … + a[i]`, sur place. Un seul bloc d'au moins n threads (n ≤ 1024). Vérifié contre Python, dans l'émulateur (détecteur de courses actif) et en C. Aucun changement du langage.

## 2.33.5 — cache des programmes C, repli signalé, temps de calcul C (fait partie de la 2.39)
- **Cache sur disque** des programmes C compilés (`~/.cache/kuc`, au plus 60 fichiers, `KUC_CACHE=non` pour le couper, `KUC_CACHE=dossier` pour le déplacer). La clé contient le code C, les drapeaux, le compilateur et la plateforme ; écriture atomique. Évite la compilation (≈1,4 s sur un téléphone) à chaque lancement d'un programme.
- **Repli sur l'émulateur signalé** : dans une `Session`, un LAUNCH qui ne peut pas tourner en C (par exemple la même liste passée deux fois) lève un `RuntimeWarning` (une fois par raison) et s'inscrit dans `s.replis`.
- **`Session.temps_c` et `Session.temps_total`** : secondes de calcul C et secondes totales du dernier `appeler()`.
- Aucun changement du langage.

## 2.33.4 — le C ne relance plus un programme à chaque LAUNCH (fait partie de la 2.39)
- **Mode serveur du programme C** : le programme C généré est lancé **une seule fois** par kernel et reçoit les LAUNCH suivants sur son entrée (une ligne de paramètres, réponse `FIN code`). Avant, chaque LAUNCH relançait un programme : sur un téléphone Android sous Pydroid3, un simple lancement de programme vide coûte environ 82 ms (22 ms dans la console, 1 ms sur un PC), ce qui bornait tous les jeux à une dizaine d'images par seconde. Mêmes résultats, mêmes erreurs (une erreur de kernel arrête le serveur, qui redémarre à l'appel suivant). `KUC_SERVEUR=non` rétablit l'ancien lancement ; automatique : repli sur l'ancien lancement si le serveur ne démarre pas. Les kernels OpenCL simulés (pthread) gardent l'ancien lancement.
- Mesuré sur la machine de l'auteur : un LAUNCH en C 1,7 → 0,3 ms ; sur le Tecno : à mesurer.

## 2.33.3 — `kuc.Session` : charger un programme une fois, l'appeler plusieurs fois (fait partie de la 2.39)
- **`kuc.Session(source)`** : le programme est analysé et vérifié **une seule fois** ; `s.appeler(px=3, py=4)` écrit les entrées, rejoue le programme principal et rend les variables ; `s.definir(nom, valeur)` et `s.lire(nom)` écrivent et lisent une variable. Les `KERNEL` et `FUNC` restent enregistrés d'un appel à l'autre, les variables du programme principal aussi. Pour les jeux et les simulations image par image : `executer()` relisait et recompilait tout à chaque appel.
- Mêmes résultats que `executer()` (comparé sur trois petits jeux : lancer de rayons, Tetris, plateforme). Mesuré sur la machine de l'auteur : de 3 à 11 fois moins de temps par appel (Tetris 3,6 → 0,3 ms, plateforme 3,5 → 0,3 ms, lancer de rayons 10,7 → 2,6 ms). Aucun changement du langage.

## 2.33.2 — SLEEP, EFFACER, boucles avec LAUNCH plus rapides (fait partie de la 2.39)
- **`SLEEP(secondes)`** attend (0 à 60 s, entier ou flottant) et **`EFFACER()`** efface l'écran du terminal : on dessine, `SLEEP`, `EFFACER`, on redessine. De quoi animer un dessin ou faire un petit jeu. Programme principal seulement ; dans un `KERNEL` ou une `FUNC` : erreur claire. Aucun effet sur les résultats.
- **Boucles contenant un `LAUNCH`** : leur corps passe maintenant par le chemin rapide comme les autres boucles du programme principal (avant, tout était interprété à l'ancienne). Même résultat ; simulation d'onde 128 × 128, 80 pas, en C : 3,3 s → 1,4 s.

## 2.33.1 — ECRIRE_IMAGE plus rapide (fait partie de la 2.39)
- **`ECRIRE_IMAGE`** copie d'un seul coup les pixels quand le tableau ne contient que des entiers de 0 à 255 (avant : un pixel après l'autre). Fichiers identiques octet pour octet. Mesuré avec `industrial_vision` en C, 6 images de 1024 × 1024 : 10,2 s → 1,9 s. Les flottants, négatifs et valeurs au-dessus de 255 sont toujours bornés comme avant.

## 2.33 — LAUNCH dans une boucle, `atan2_f`, `COPIE`, `"=" * 20`, hôte plus rapide
Cette version rassemble les changements des étapes 2.32.1 à 2.32.6, détaillés ci-dessous. L'essentiel :
- **`LAUNCH` dans un `FOR`, un `WHILE` ou un `IF`** du programme principal (nombre de pas variable, boucle jusqu'à convergence). Un programme qui marchait avant donne le même résultat.
- **`IMPORT maths`** : `atan2_f`, `atan_f`, `tan_f`.
- **Textes** : `"=" * 20` ; **tableaux** : `COPIE(a)`, erreur claire sur `x * 2` ; messages d'erreur plus clairs ; `FOR` descendant en bornes littérales refusé avec le bon modèle.
- **Hôte plus rapide** au `LAUNCH` en C ; outil `tools/bench_industriel.py` ; README avec des mesures honnêtes.

## 2.32.6 — LAUNCH dans une boucle
- **`LAUNCH` dans un `FOR`, un `WHILE` ou un `IF`** du programme principal : avant, KuC répondait « instruction inattendue : 'LAUNCH' ». Utile pour répéter un kernel N fois (simulation pas à pas). L'en-tête `[LAUNCH nom]` n'est écrit qu'à la première exécution ; à la fin, une ligne indique le nombre total de lancements. Un `LAUNCH` à l'intérieur d'un `KERNEL` ou d'une `FUNC` reste interdit, avec un message clair. Même résultat dans l'émulateur, en C et avec `--comparer`.

## 2.32.5 — tan_f, atan_f, atan2_f
- **`IMPORT maths`** gagne `atan2_f(y, x)` (angle du point `(x, y)`, de −π à π), `atan_f(x)` et `tan_f(x)`. Écrites en KuC (`+ - * /` et `SQRT`) : mêmes résultats dans l'émulateur, en C et en OpenCL. Mesuré contre `math.atan2` de Python sur 2 000 points : écart maximal 4,4e-16. `tan_f` vaut `sin / cos` : fiable loin des multiples impairs de π/2, `±1e300` tout près (valeur d'alerte, pas d'erreur). `atan2_f(0.0, 0.0)` rend `0.0`.

## 2.32.4 — Mesures et outil de banc
- **`tools/bench_industriel.py`** : mesure le même programme (contrôle qualité de 6 images) à plusieurs tailles, en C, en C avec OpenMP et sur GPU sans émulateur ; il donne le temps total et la somme des temps de noyau, et refuse de passer pour du GPU quand aucun appareil OpenCL n'est présent.
- **README** : mesures honnêtes (noyaux contre programme entier, T4 et Adreno 506) ; le nombre de lignes de `kuc.py` est corrigé (plus de 8 000). Aucun changement du langage ni des résultats.

## 2.32.3 — COPIE et messages plus clairs
- **`COPIE(a)`** : un vrai double d'un tableau. `b = a` ne copie pas (même tableau) : c'est maintenant documenté.
- **Messages plus clairs** : un texte + un nombre (avec la solution : virgule ou point-virgule) ; `CAR` sur un texte vide ; un appel de fonction sans `IMPORT` ; `FOR i = 10 UNTIL 0` (bornes écrites en nombres qui ne font aucun tour) est refusé, avec le bon modèle. Une borne calculée plus petite que le début reste permise (boucle vide).

## 2.32.2 — Hôte plus rapide au LAUNCH en C
- **Moins de passes sur les tableaux d'entiers** (`INT`, `INT32`, `UINT8`) : la plage est vérifiée pendant la conversion en tableau binaire, et ce tableau sert aussi à l'envoi au C (avant, trois vérifications puis une seconde conversion à chaque `LAUNCH`). Mesuré sur `industrial_vision` en C : 1024 × 1024 de 2,3 s à 1,6 s, 2048 × 2048 de 6,2 s à 4,6 s, résultats identiques. Les messages d'erreur sont inchangés.

## 2.32.1 — Répéter un texte
- **`"=" * 20`** : un texte multiplié par un entier se répète (`PRINT "=" * 20`, `ligne = "-" * n`, `20 * "="`). Erreurs claires pour un nombre négatif, non entier, ou un texte × texte ; résultat limité à 1 million de caractères. Dans un kernel, un texte reste interdit.
- **Un tableau avec `*` ou `+` donne une erreur claire** (`x * 2`, `x + y`) : avant, Python répétait ou collait la liste en silence (`[12, 12] * 2` donnait `[12, 12, 12, 12]`). Le calcul case par case (`x[i] * 2`) et sur les nombres n'a pas changé.

## 2.32 — Maths, hasard, fichiers, et un exemple de contrôle qualité
- **`IMPORT maths` : `exp_f`, `log_f`, `puissance_f`, `sin_f`, `cos_f`, `normale_f`.** Écrites en KuC avec `+ - * /` seulement (pas la bibliothèque de maths de la machine) : le résultat est **identique** dans l'émulateur, en C et en OpenCL, à environ 1e-15 près du vrai résultat. Cas limites documentés : `log_f` d'un nombre ≤ 0 rend `-1e300` ; `exp_f` borne son argument à [-700, 700] ; `sin_f`/`cos_f` perdent de la précision pour de très grands angles (environ `|x| × 1e-16` d'erreur absolue).
- **`IMPORT aleatoire`** : un état par thread (`rand_graine`, `rand_suivant`), `rand_unite_f` (un `FLOAT` entre 0 et 1, exclus), `rand_entier`. Générateur de Park–Miller après un mélange de la graine ; rien ne dépasse 64 bits ; même programme, mêmes nombres, sur les trois backends.
- **Fichiers** (programme principal seulement) : `LIRE_IMAGE`, `LARGEUR_IMAGE`, `HAUTEUR_IMAGE`, `ECRIRE_IMAGE` (PNG 8 bits et PGM en lecture ; PNG ou PGM gris en écriture), `LIRE_CSV`, `COLONNES_CSV`, `ECRIRE_CSV`. Noms de fichiers relatifs au dossier du programme (pas de chemin absolu, pas de `..`), aucun écrasement d'un `.kuc` ou d'un `.py`. Lecture PNG vérifiée contre une autre bibliothèque pour les quatre types de PNG 8 bits.
- **Exemple `industrial_vision`** : modèle de pièce, photos avec bruit et défauts tirés au hasard, comparaison, rapport OK / suspecte / DEFAUT, images `.png` et tableau `.csv` écrits ; émulateur et OpenCL simulé donnent le même résultat. Essayé sur des images de 64 × 64 pixels.
- Un `ECRIRE_…` s'écrit comme une instruction : `ECRIRE_IMAGE("sortie.png", pixels, 64, 64)`.

## 2.31 — Division sûre sur GPU de téléphone, coloration, FLOAT32
- **Division 64 bits** : mesuré sur un Adreno 506, `(a * a) / 1000` rend **une unité de moins** quand la division tombe juste (le compilateur remplace la division par une multiplication approchée). L'auto-test contrôle maintenant la division (constante qui tombe juste, négatif et modulo, diviseur lu en mémoire, et trois motifs de raytracer : somme de `(d * d) / 1000`, `10 - d / 250`, racine entière par la méthode de Newton) et, si besoin, active `KUC_CL_DIV=soft` (division refaite avec des décalages et des soustractions, sans `/` 64 bits : plus lente). `KUC_CL_DIV=non` la coupe. `KUC_CL_DIV=opaque` (diviseur inconnu du compilateur) existe pour essayer à la main, mais n'est pas choisi par l'auto-test : sur l'Adreno 506 il passait l'ancienne sonde sans réparer le raytracer. État mesuré : un seul appareil ; le raytracer officiel est exact avec `KUC_CL_MUL=mem KUC_CL_DIV=soft` ; un autre raytracer à entiers diverge encore sur cet appareil (cause en cours d'étude, `diag_ray.py`).
- **`KUC_CL_ADD=oui|non` (essai manuel, non automatique)** : somme, différence et négation 64 bits refaites en deux moitiés de 32 bits avec retenue (`mc_add`, `mc_sub`). Mesure sur Adreno 506 : `ry = (11 - y) * 200` devient juste avec `KUC_CL_IDS=int`, mais d'autres sous-expressions du même programme restent fausses, et sans `KUC_CL_IDS` un calcul qui était juste devient faux. L'auto-test ne l'essaie donc pas.
- **Textes plus faciles** : un texte entre guillemets s'ajoute directement avec `+` (`ligne = ligne + " "`, `PRINT "[" + ligne + "]"`), avant il fallait passer par une variable ; un texte utilisé dans un kernel donne un message clair ; « un nombre + un texte » donne « types incompatibles ».
- **Documentation honnête sur les GPU de téléphone** : nouvelle page `docs/GPU_TELEPHONE.md` (ce qui est mesuré sur l'Adreno 506, ce qui échoue, les conseils : toujours `--opencl-reel`, préférer `INT32` et `FLOAT32`) ; le README ne dit plus que les cas divergents sont « contournés ».
- **Ce que l'auto-test garantit, et ce qu'il ne garantit pas** : sur l'Adreno 506, le compilateur de l'appareil calcule faux des entiers 64 bits d'une façon qui dépend de la forme exacte du programme (la même sonde, avec des parenthèses en plus, passe ou échoue). Une sonde qui passe (« tout juste ») ne prouve donc pas qu'un autre programme sera juste. Le seul contrôle fiable reste `--opencl-reel`, qui compare avec l'émulateur et refuse de continuer en cas de différence.
- Les tests repartent d'un état propre : un test qui ouvrait un vrai GPU réglait les contournements pour toute la suite, et d'autres tests (qui attendent « aucun contournement ») échouaient sur un téléphone.
- Exemple `mandelbrot_float32` (25 exemples) : Mandelbrot avec de vrais nombres à virgule `FLOAT32`, et les quatre règles à retenir (types déclarés, `FLOAT32(0.1)`, conversions écrites, `INT(x)`).
- `docs/editeurs/` : grammaire de coloration TextMate (VS Code, Sublime Text) pour les fichiers `.kuc`. Non vérifiée dans VS Code par l'auteur.

## 2.30 — GPU de téléphone : Adreno 506 juste
- Le calcul 64 bits « sûr » existe en quatre variantes qui diffèrent par la façon de couper un `long` en deux moitiés de 32 bits : `mem`, `sur`, `signe`, `vect`. L'auto-test les essaie l'une après l'autre (avec les numéros de thread lus en `int` ou non) et garde la première qui réussit les sept cas de la sonde (dont un produit de décalage). `KUC_CL_MUL=mem|sur|signe|vect|non` force un choix ; `KUC_AUTO_TEST=voir` affiche le verdict de chaque essai (`voir+` ajoute les valeurs brutes).
- Mesuré sur un Adreno 506 (un seul appareil) : seule `mem` réussit ; les trois cas qui divergeaient (`diag_p118`, `diag_p120`, `diag_p136`) donnent exactement le résultat de l'émulateur, et deux séries de 300 programmes de fuzz (graines 10 et 12, `reel-limite`) n'ont aucune divergence. D'autres GPU peuvent se comporter autrement : l'auto-test et `--opencl-reel` restent la référence.
- `CAR(" .:-=+*#%@", i)` donne le i-ème caractère d'un texte (premier = 0) : on dessine en ASCII dans un `PRINT` du programme principal. Un texte peut maintenant se ranger dans une variable (`rampe = " .:-=+*#%@"`) ; ni `CAR` ni les textes ne s'utilisent dans un kernel (message clair). `CAR` devient un mot réservé.
- Deux exemples de plus (24 au total) : `mandelbrot` (ensemble de Mandelbrot en entiers, un thread par point) et `raytracer` (lancer de rayons : deux sphères éclairées, un thread par pixel, tout en entiers).

## 2.29 — BREAK, CONTINUE, exemples
- `BREAK` (sortir de la boucle) et `CONTINUE` (passer au tour suivant) dans `WHILE` et `FOR`. Ils agissent sur la boucle la plus proche ; dans un `FOR`, `CONTINUE` fait quand même le pas (`i = i + 1`), `BREAK` non. Hors d'une boucle : message clair. Identiques dans l'émulateur, en C et en OpenCL (le programme est traduit à la lecture en instructions déjà connues : aucun changement dans les générateurs).
- `python kuc.py --exemples` écrit 23 exemples : quatre nouveaux, `vie` (jeu de la vie), `table` (table de multiplication), `premiers` (nombres premiers) et `collatz`, plus `mandelbrot` (l'ensemble de Mandelbrot en entiers, un thread par point).
- Calcul 64 bits « sûr » pour les GPU dont le compilateur calcule mal les multiplications ou les décalages d'entiers : `KUC_CL_MUL=sur|non`. Chaque produit `INT` et chaque décalage `<<` `>>` est refait avec des morceaux de 32 bits (`mul`, `mul_hi`, décalages 32 bits). L'auto-test de l'appareil l'essaie en dernier recours ; la sonde contrôle trois cas de plus (dont un produit dont un facteur est un décalage).
- Dépôt : logo (`docs/logo/`), modèle de rapport GPU, `SECURITY.md`, `docs/BIEN_DEMARRER.md`.

## 2.28 — Appareil limité
- `ATOMIC_ADD`, `ATOMIC_MIN`, `ATOMIC_MAX` acceptent les tableaux `INT32[]` (avant : refusés). En OpenCL ils utilisent les atomiques 32 bits de base : ils tournent sur un GPU de téléphone sans `cl_khr_int64_base_atomics` (mesuré : Adreno 506). Dépassement 32 bits = erreur claire, identique dans l'émulateur, en C et en OpenCL.
- Fuzzer « appareil limité » (`python fuzz_c.py 300 10 limite`, `opencl-limite`, `reel-limite`) : génère seulement des programmes sans `FLOAT` double ni atomique 64 bits, donc réellement lancés et comparés sur un petit GPU (le fuzzer précédent ne comparait rien sur l'Adreno).
- Guide : encadré « Sur un téléphone ou un petit GPU ».
- Auto-test de l'appareil : à la première ouverture d'un GPU, KuC lance un mini-noyau qui vérifie quelques calculs sur entiers 64 bits. Certains compilateurs de GPU se trompent sur « entier négatif × constante écrite dans le programme » (mesuré : Adreno 506). KuC rend alors la constante opaque pour le compilateur (valeur inchangée) et lit les numéros de thread en `int`, puis les résultats concordent avec l'émulateur. Si le contournement ne suffit pas, KuC avertit que l'appareil est peu fiable. Réglages manuels : `KUC_CL_CST=opaque|non`, `KUC_CL_IDS=int|non`, `KUC_AUTO_TEST=non`.

## 2.27 — PRINT plus souple, guide plus clair
- `PRINT` : `\n` (retour à la ligne) et `\t` dans les textes, textes entre apostrophes `'…'`, `;` pour coller sans espace (`PRINT x; " kg"`), message clair quand la virgule manque (`PRINT "a" b`).
- Guide : ATOMIC expliqué avec l'image des boîtes, le pas à pas de l'histogramme et le choix de la largeur des casiers (avec l'erreur « hors limites » montrée) ; « FUNC pas à pas » (écrire sa FUNC, l'appeler dans un kernel, la calculer une fois côté hôte) ; `ELSE IF` (une seule branche par passage) ; `RANGE` contre une liste écrite à la main.

## 2.26 — Un langage plus confortable
- `ELSE IF` (même ligne, un seul `END`) ; `FOR i = début UNTIL fin` (fin exclue) ; nombres `0xFF`, `0b1010`, `1e-9` ; opérateurs bit à bit `& | ^ ~ << >>` (`INT` seulement, décalage 0 à 63, `<<` ne déborde jamais en silence) ; `PRINT a, "texte", b`.
- `a < b < c` est refusé avec une explication ; les `()` oubliés après `KERNEL nom` ou `LAUNCH …>>>` donnent un message qui montre quoi écrire ; un nombre `FLOAT` trop grand (`1e999`) est refusé au lieu de devenir un infini silencieux.
- Les bits sont identiques dans l'émulateur, en C et en OpenCL (le fuzzer en génère maintenant, avec `ELSE IF` et `FOR`). Le chemin rapide de l'émulateur les connaît aussi.
- Guide : « Écrire plus confortablement » et « `ATOMIC_*` pas à pas » (trois exemples exécutés par les tests) ; glossaire : `ELSE IF`, `FOR`, nombres et bits.
- Changement : `ELSE IF` sur une ligne ne demande plus qu'un `END` (avant : un `END` de plus).

## 2.25 — Aide plus claire, tutoriel 2, bibliothèque expliquée
- `--aide` (aussi `--help` et `-h`) ne montre plus que les commandes ; l'historique détaillé est dans `--nouveautes`.
- Donner un fichier `.py` à `kuc.py` explique que c'est du Python et comment le lancer.
- Nouveaux : `docs/TUTORIEL_2.md` (`ATOMIC`, `SYNC`/`SHARED`, warps, grilles 2D, types étroits : chaque outil présenté par le problème qu'il résout, avec l'erreur que KuC détecte sans lui) et `docs/BIBLIOTHEQUE.md` (le mode d'emploi de chaque `IMPORT`, un exemple par module). Tous les extraits sont des programmes exécutés par les tests, et chaque fonction de la bibliothèque est citée.
- Guide : nouvelle section « Les grilles 2D et 3D » ; les retraits libres sont expliqués (tutoriel, glossaire, guide).
- README : section « Pourquoi KuC ? ».
- Le langage et les résultats ne changent pas.

## 2.24 — Tutoriel et glossaire
- `docs/TUTORIEL.md` (10 minutes, pas à pas) et `docs/GLOSSAIRE.md` (chaque mot de KuC) : **tous leurs extraits sont des programmes complets, exécutés par les tests**, avec la sortie annoncée vérifiée.
- Les petits fichiers de redirection des anciens noms (`mini_cuda.py`, `kuda.py`) ne sont plus dans le dépôt public ; `kuc.py` accepte encore les anciens noms de variables d'environnement et d'erreurs.
- Le langage et les résultats ne changent pas.

## 2.23 — Paquet ouvert (point F)
- Licence **Apache-2.0** (`LICENSE`, `NOTICE`, en-têtes SPDX dans les fichiers Python).
- Dépôt : `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/ARCHITECTURE.md`, intégration continue, `exemples/`, `tests/`, `tools/`, `notebooks/`.
- Les tests et les outils marchent à plat (tout dans un dossier) comme dans le dépôt.
- Le langage, les kernels et les résultats ne changent pas.

## 2.22 — Nouveau nom : KuC (Kernel Unified Compiler)
- `mini_cuda.py` → `kuc.py` ; `kuda.py` → `kuc_api.py` ; extension `.kuda` → `.kuc` (toute extension reste acceptée).
- Variables `KUC_OPENCL_LIB` / `KUC_OPENCL_APPAREIL` (les anciennes `KUDA_*` marchent encore) ; `ErreurKuda` reste un alias d'`ErreurKuc`.
- Les anciens `mini_cuda.py` et `kuda.py` redirigent vers les nouveaux.

## 2.21 — Produit de matrices en tuiles
- `matmul_tuiles_i` / `matmul_tuiles_f` (tuiles 16 × 16 en `SHARED`, mêmes résultats au bit près). Sur T4 en 64 bits : aucun gain mesuré.

## 2.20 — Vitesse de l'hôte
- Vérification et conversion des tableaux faites en C au `LAUNCH` : programmes entiers jusqu'à ×3,8 plus rapides sur GPU.

## 2.19 — Mesurer le GPU contre le C
- Profilage OpenCL, `--opencl-seul`, `bench_gpu.py`.

## 2.18 — Validation en grand sur vrai OpenCL
- `valider_opencl_reel.py`, fuzzer en mode `reel` : 116 kernels identiques à l'émulateur sur Tesla T4.

## 2.17 — Vrai appareil OpenCL
- `--sonde-opencl`, `--opencl-reel` : hôte OpenCL en `ctypes`, sans dépendance.

## 2.16 — Planificateur plus léger (kernels à `SYNC` ≈ 1,3× plus rapides) ; bilan d'écart n°2.
## 2.15 — Kernels à `SYNC`/`WARP` ≈ 2,4× plus rapides ; `FLOAT32` en vrai `float` dans le `.cl`.
## 2.14 — Exemples `warp_par_warp` et `gros_tableau`.
## 2.13 — Warps par warp dans `IF`/`WHILE` ; chemin rapide de l'hôte (≈ 4× plus rapide, mémoire ÷ 2,6).
## 2.12 — Fonctions de warp : `WARP_SUM/MIN/MAX/ANY/ALL/BALLOT/SHFL*`.
## 2.11 — Sortie OpenCL (`--ecrire-opencl`) et simulateur CPU (`--opencl`).
## 2.10 — `SHARED` 2D, `warpSize`/`laneIdx`/`warpIdx`, modules `statistiques`, `tri`, `images`.
## 2.9 — Tableaux en paramètres de `FUNC`, `FUNC` de bibliothèque, `--exemples`, `--bibliotheque`, guide.
## 2.8 — `FUNC` : fonctions appelables dans les kernels.
## 2.7 — Types étroits : `INT32`, `UINT8`, `FLOAT32`.
## 2.6 — `IMPORT` et bibliothèque de kernels, API Python.
## 2.5 — Grilles 2D et 3D.
## 2.4 — `SYNC` dans `IF`/`WHILE` traduit en C.
## 2.3 — Générateur de C (`--c`, `--comparer`, `--omp`) ; fuzzer.
## 2.2 — Types `INT` / `FLOAT`.
## 2.1 — `ATOMIC_ADD/MIN/MAX`.
## 2.0 — Colonnes dans les erreurs, directives `PRAGMA`.
## 1.0 — Lexer, parser, premier émulateur.
