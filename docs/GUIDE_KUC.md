# GUIDE KuC (v2.39.1) — les commandes et comment s'en servir

> **KuC** = *Kernel Unified Compiler*. Jusqu'à la v2.21 le projet s'appelait « mini_cuda » (fichier `mini_cuda.py`, API `kuda.py`, programmes `.kuda`). Il s'appelle maintenant **KuC** : `kuc.py`, `kuc_api.py`, programmes `.kuc`. Les anciens `mini_cuda.py` et `kuda.py` sont de petits fichiers qui redirigent vers les nouveaux ; toute extension de programme reste acceptée.

Tout se passe dans le dossier où se trouvent `kuc.py`, `test_kuc.py`, `fuzz_c.py` et `kuc_api.py`
(chez toi : `Download/KuC`). Dans le terminal de Pydroid3 :

```
cd Download/KuC
```

## 1. Les commandes à connaître

| Je veux… | Je tape |
|---|---|
| voir les 38 démos | `python kuc.py` |
| avoir des programmes tout prêts | `python kuc.py --exemples` (crée le dossier `exemples/`) |
| lancer un programme | `python kuc.py exemples/fonctions.kuc` |
| le lancer en C (rapide) | `python kuc.py --c exemples/fonctions.kuc` |
| vérifier que le C et l'émulateur sont d'accord | `python kuc.py --comparer exemples/fonctions.kuc` |
| voir ce que la bibliothèque offre | `python kuc.py --bibliotheque` |
| voir le C généré | `python kuc.py --c --ecrire-c prog.kuc` (écrit `kernel_<nom>.c`) |
| mesurer le temps du C | `python kuc.py --c --temps prog.kuc` |
| voir OÙ passe le temps (par kernel) et recevoir des conseils | `python kuc.py --c --profil prog.kuc` |
| voir ligne par ligne ce que fait UN thread (valeurs, tests, cases écrites) | `python kuc.py --suivre=3 prog.kuc` (ou `--suivre=BLOC:THREAD`) |
| utiliser tous les cœurs | `python kuc.py --c --omp prog.kuc` |
| limiter le temps d'un LAUNCH (30 s) | `python kuc.py --delai=30 prog.kuc` |
| jouer un son / voir comment le jouer ici | `python kuc.py --jouer a.wav` / `python kuc.py --lecteurs-audio` |
| limiter la mémoire du programme C (512 Mo) | `python kuc.py --c --memoire=512 prog.kuc` |
| couper le détecteur de courses | `python kuc.py --sans-courses prog.kuc` |
| voir le texte d'aide | `python kuc.py --aide` |
| l'aide d'un mot ou d'un outil, avec exemple | `python kuc.py --aide ABS` (ou `--aide tri_i`) |
| écrire un kernel pour GPU (OpenCL) | `python kuc.py --ecrire-opencl prog.kuc` (écrit `opencl/<kernel>.cl`) |
| faire tourner ce `.cl` sur le CPU et le comparer à l'émulateur | `python kuc.py --comparer --opencl prog.kuc` |
| savoir si ton téléphone a un GPU OpenCL (v2.17) | `python kuc.py --sonde-opencl` |
| lancer le `.cl` sur le **vrai** appareil et le comparer à l'émulateur (v2.17) | `python kuc.py --opencl-reel exemples/appareil_reel.kuc` |
| lancer les tests | `python test_kuc.py` (attendu sur téléphone : `350/350 tests passent (2 ignores)` : le test qui demande clang et celui des anciens noms, absents du dépôt public, sont ignorés ; `351/351 tests passent (1 ignores)` si clang est installé) |
| valider sur un vrai OpenCL (Colab, voir 6septies) | `python valider_opencl_reel.py` |
| lancer le fuzzer | `python fuzz_c.py 300 10` (300 programmes au hasard, graine 10) |
| fuzzer « sain » (vrais calculs, pas d'erreurs) | `python fuzz_c.py 300 10 sain` |
| chercher et supprimer (avec ton accord) la vieille copie kuc_restrict.py | `python nettoyer_depot.py` (ou `--liste` pour seulement voir) |
| fuzzer pour OpenCL | `python fuzz_c.py 300 10 opencl` |
| voir la bibliothèque côté Python | `python kuc_api.py` |

**Ordre conseillé pour un programme à toi** : 1) l'émulateur (`python kuc.py prog.kuc`) : il détecte
les courses de données ; 2) `--comparer` ; 3) `--c` pour aller vite.

## 2. Écrire et lancer un programme

Un programme est un fichier texte qui finit par `.kuc`. Dans Pydroid3 : crée un fichier, colle le texte,
enregistre-le dans `Download/KuC`, puis lance-le avec la commande. Le plus simple pour démarrer :

```
python kuc.py --exemples
python kuc.py exemples/bonjour.kuc
```

Ouvre ensuite `exemples/bonjour.kuc`, change un chiffre, relance.

## 3. Le langage en cinq minutes

```kuc
a = [1, 2, 3, 4]          # un tableau (côté « hôte », l'ordinateur normal)
c = ZEROS(4)              # quatre zéros ; RANGE(5) donne 0,1,2,3,4

KERNEL double(INT[] t, INT[] r)       # un KERNEL est exécuté par plusieurs threads en même temps
    i = threadIdx                     # chaque thread a son numéro
    r[i] = t[i] * 2
END

LAUNCH double <<<1, 4>>> (a, c)       # 1 bloc de 4 threads
PRINT c                               # [2, 4, 6, 8]
```

- `threadIdx` : numéro du thread dans son bloc. `blockIdx` : numéro du bloc. `blockDim` : threads par bloc.
  Numéro global : `blockIdx * blockDim + threadIdx`.
- `LAUNCH k <<<blocs, threads>>> (arguments)`. En 2D : `<<<(3, 3), (2, 2)>>>`, puis `threadIdx.x`, `threadIdx.y`…
- Depuis la 2.33, `LAUNCH` peut être dans un `FOR`, un `WHILE` ou un `IF` du programme principal (répéter un kernel N fois) : `FOR pas = 0 UNTIL 100` puis `LAUNCH etape <<<1, 64>>> (a, b)`. L'en-tête `[LAUNCH …]` n'apparaît qu'une fois, avec le nombre total de lancements à la fin. Dans un `KERNEL` ou une `FUNC`, c'est interdit.
- `SHARED INT tmp[8]` : mémoire partagée du bloc ; `SYNC` : tous les threads du bloc s'attendent.
- `LOCAL INT v[4]` (v2.39) : petit tableau **privé à chaque thread** (zéros au départ, taille constante de 1 à 64, au plus 256 threads par bloc).
- `SHARED INT tuile[4][8]` : mémoire partagée **2D** (4 lignes, 8 colonnes), lue et écrite avec `tuile[ligne][colonne]`.
  Chaque indice est vérifié contre sa dimension. Les dimensions sont des entiers écrits en chiffres.
- `warpSize` (32), `laneIdx` (place du thread dans son warp, 0 à 31), `warpIdx` (numéro du warp dans le bloc) : on les lit, on ne les modifie pas.
- `ATOMIC_ADD t[i], v` (aussi `ATOMIC_MIN`, `ATOMIC_MAX`) : plusieurs threads combinent leurs valeurs dans la même case.
- `IF … ELSE … END`, `WHILE … END`, `PRINT`, opérateurs `+ - * / % == != < > <= >= AND OR NOT`.
- Deux threads qui écrivent dans la même case sans `SYNC` : le détecteur de courses refuse (c'est voulu).
- **Les retraits sont libres** : KuC ignore les espaces au début des lignes (ce sont les `END` qui ferment les blocs). On indente de 4 espaces pour la lisibilité, mais un programme sans aucun retrait donne le même résultat.

## 3bis. Les grilles 2D et 3D

Un `LAUNCH` peut organiser les threads (et les blocs) en **2D** ou en **3D** : on écrit les tailles **entre parenthèses**. Chaque thread lit alors `threadIdx.x`, `threadIdx.y`, `threadIdx.z` ; chaque bloc `blockIdx.x`, `.y`, `.z` ; et on a `blockDim.x/.y/.z` et `gridDim.x/.y/.z`. La notation sans point (`threadIdx`, `blockIdx`) reste celle de la 1D.

| Je veux | J'écris |
|---|---|
| 1 bloc de 4 × 3 threads | `LAUNCH k <<<1, (4, 3)>>> (…)` |
| 2 × 2 blocs de 3 × 2 threads | `LAUNCH k <<<(2, 2), (3, 2)>>> (…)` |
| 1 bloc de 2 × 2 × 2 threads | `LAUNCH k <<<1, (2, 2, 2)>>> (…)` |

`x` varie le plus vite : dans un bloc, le thread de numéro `x + y * dim_x + z * dim_x * dim_y` est celui de coordonnées `(x, y, z)`. Pour une image ou une matrice rangée **ligne par ligne**, la case de la colonne `x` et de la ligne `y` est `y * largeur + x`. Numéro global d'un thread dans une direction : `blockIdx.x * blockDim.x + threadIdx.x` (et pareil pour `y`, `z`).

<!-- teste -->
```kuc
KERNEL cube(INT[] t)
    x = threadIdx.x
    y = threadIdx.y
    z = threadIdx.z
    t[z * 4 + y * 2 + x] = z * 100 + y * 10 + x
END

t = ZEROS(8)
LAUNCH cube <<<1, (2, 2, 2)>>> (t)
PRINT t
```

```text
[0, 1, 10, 11, 100, 101, 110, 111]
```

Un exemple pas à pas avec des images et plusieurs blocs 2D : [TUTORIEL_2.md](TUTORIEL_2.md), étape 4. La `SHARED` 2D (`SHARED INT tuile[4][8]`) est décrite plus bas (§ 6).

## 3ter. Écrire plus confortablement (v2.26)

**`ELSE IF`** : plusieurs cas à la suite, **un seul `END`** pour toute la chaîne. `ELSE IF` doit être écrit sur la **même ligne** (si le `IF` est sur la ligne d'après, c'est l'ancienne forme, qui marche toujours avec deux `END`).

**`FOR i = début UNTIL fin`** : `i` vaut `début`, puis `début + 1`, … jusqu'à `fin - 1` (**`fin` est exclue**, comme `ZEROS(n)` qui donne les cases `0` à `n - 1`). `fin` est recalculée à chaque tour. C'est un raccourci d'un `WHILE` : après la boucle, `i` vaut `fin`. `UNTIL` n'est un mot réservé que juste après `FOR i = …`.

**`BREAK` et `CONTINUE`** (v2.29) : dans un `WHILE` ou un `FOR`, `BREAK` **sort de la boucle** tout de suite, `CONTINUE` **saute le reste du tour** et passe au suivant. Ils agissent sur la boucle **la plus proche** (celle qui les contient directement). Dans un `FOR`, après `BREAK` la variable garde sa valeur (le pas n'est pas fait) ; après `CONTINUE` le pas est fait, donc la boucle avance. En dehors d'une boucle, ils sont refusés avec un message clair. Dans un kernel, si certains threads sortent plus tôt, un `SYNC` placé plus loin dans la boucle est « divergent » : les threads qui restent l'attendent en vain (même règle que pour un `IF`).

<!-- teste -->
```kuc
total = 0
FOR i = 0 UNTIL 10
    IF i % 2 == 1
        CONTINUE
    END
    IF i > 6
        BREAK
    END
    total = total + i
END
PRINT "total =", total, "; i =", i
```

```text
total = 12 ; i = 8
```

**Nombres** : `0xFF` (hexadécimal, 255), `0b1010` (binaire, 10), `1e-9` et `2.5E3` (exposant : le résultat est un `FLOAT`). Un nombre `FLOAT` trop grand (`1e999`) est refusé.

**Bit à bit** (sur des `INT` seulement) : `&` (et), `|` (ou), `^` (ou exclusif), `~` (inverse tous les bits), `<<` et `>>` (décalages de 0 à 63 ; `<<` qui dépasse les 64 bits est une erreur de dépassement, `>>` conserve le signe). Priorités comme en Python : `~` d'abord, puis `* /`, `+ -`, `<< >>`, `&`, `^`, `|`, puis les comparaisons. Dans le doute, mets des parenthèses.

**`PRINT` plusieurs choses** : `PRINT "texte", valeur, "autre texte", valeur2` écrit tout sur une ligne, séparé par des espaces. Un texte s'écrit entre guillemets doubles `"…"` **ou** simples `'…'`, sur une seule ligne. Dans un texte : `\n` = retour à la ligne, `\t` = tabulation, `\"` = un guillemet, `\\` = une barre oblique inverse. **Le point-virgule colle sans espace** : `PRINT total; " kg"` écrit `12 kg` ; `PRINT "x =", 10; ","` écrit `x = 10,`. Pour une ligne vide : `PRINT ""`. Pour séparer visuellement deux parties de ton programme : `PRINT "=== étape 2 ==="`.

**Ajouter des textes** (v2.31) : dans le programme principal, un texte entre guillemets, une variable texte ou un `CAR(…)` s'ajoutent avec `+` : `ligne = ligne + CAR(rampe, v) + " "`, `PRINT "[" + ligne + "]"`. Un nombre ne s'ajoute pas à un texte (`PRINT "n =", n`).

**Copier un tableau** (v2.32.3) : `b = a` ne copie PAS : `a` et `b` sont le même tableau (changer `b[0]` change aussi `a[0]`). Pour un vrai double, écris `b = COPIE(a)`.

**Un `FOR` ne descend jamais** (v2.32.3) : `FOR i = a UNTIL b` compte vers le haut ; `FOR i = 10 UNTIL 0` ne ferait aucun tour, donc KuC le refuse avec un message. Pour descendre : `FOR i = 0 UNTIL 10` et utilise `9 - i`.

**Répéter un texte** (v2.32.1) : `PRINT "=" * 20` affiche vingt signes `=` ; `ligne = "-" * n` fabrique une ligne de `n` tirets (le nombre est un entier ≥ 0, le résultat ≤ 1 million de caractères).

**Maths, hasard et fichiers** (v2.32) :
- `IMPORT maths` donne `exp_f`, `log_f`, `puissance_f(x, y)`, `sin_f`, `cos_f` (en radians) `tan_f`, `atan_f`, `atan2_f(y, x)` (l'angle d'un point, de −π à π) et `normale_f(u1, u2)` (un nombre de loi normale à partir de deux nombres de `]0, 1[`). Elles sont écrites en KuC avec `+ - * /` seulement : **résultat identique** dans l'émulateur, en C et en OpenCL (précision d'environ 1e-15). `log_f` d'un nombre négatif ou nul rend `-1e300` (valeur d'alerte, pas d'erreur).
- `IMPORT aleatoire` : `rand_graine(id, graine)` donne un état de départ **à chaque thread**, `rand_suivant(s)` l'état suivant, `rand_unite_f(s)` un `FLOAT` strictement entre 0 et 1, `rand_entier(s, n)` un entier de 0 à `n - 1`. Même programme, mêmes nombres : un test reste rejouable.
- Fichiers, **dans le programme principal** (pas dans un kernel) : `LIRE_IMAGE("photo.png")` (ou `.pgm`) rend les pixels en niveaux de gris, avec `LARGEUR_IMAGE(...)` et `HAUTEUR_IMAGE(...)` ; `ECRIRE_IMAGE("sortie.png", pixels, largeur, hauteur)` écrit un PNG ou un PGM gris (les valeurs sont ramenées entre 0 et 255) ; `LIRE_CSV("t.csv")` rend tous les nombres d'un fichier de chiffres, `COLONNES_CSV(...)` le nombre de colonnes, `ECRIRE_CSV("t.csv", tableau, colonnes)` écrit ; `LIRE_SON("a.wav")` rend un son (nombres de -1.0 à 1.0, plusieurs voies : moyenne), `TAUX_SON("a.wav")` son nombre d'échantillons par seconde, `ECRIRE_SON("b.wav", tableau, taux)` écrit un WAV mono 16 bits (taux de 1000 à 400000, valeurs ramenées entre -1.0 et 1.0). **Vidéos (v2.38.0)** : `OUVRIR_VIDEO("film.avi", largeur, hauteur, images_par_seconde, canaux)` ouvre une vidéo (`canaux` = 1 pour du gris, 3 pour de la couleur : rouge, vert, bleu de chaque pixel l'un derrière l'autre) ; dans ta boucle, `AJOUTER_IMAGE(tableau)` y range une image (`largeur × hauteur × canaux` nombres de 0 à 255, les autres valeurs sont bornées) et rend le nombre d'images déjà là ; `FERMER_VIDEO()` termine le fichier, ou `FERMER_VIDEO(son, taux)` y ajoute un son (nombres de -1.0 à 1.0). Les images ne restent pas en mémoire : chacune est rangée sur le disque tout de suite. Un sixième argument facultatif d'`OUVRIR_VIDEO` règle la qualité JPEG (1 à 100 ; 0 = images brutes, lourdes) ; sans lui, kuc prend 85 si PIL est installé, sinon des images brutes. Une seule vidéo à la fois ; si on oublie `FERMER_VIDEO()`, la vidéo est terminée à la fin du programme avec un avertissement. Le fichier est le même que celui de `kuc.ecrire_avi` avec les mêmes images. Voir `IMPORT sons` dans docs/BIBLIOTHEQUE.md. Le nom d'un fichier est **relatif** au dossier du programme (pas de chemin absolu, pas de `..`), et on n'écrase jamais un `.kuc` ou un `.py`. En lecture, le PNG doit être en 8 bits, sans entrelacement.
- Exemple complet qui utilise les trois : `exemples/industrial_vision.kuc` (contrôle qualité : modèle de pièce, photos avec défauts tirés au hasard, comparaison, rapport, images `.png` écrites).

**Écrire un nombre avec des décimales : `FIXE`** (v2.39) : `FIXE(x, d)` donne le nombre `x` écrit avec `d` décimales (0 à 15), **arrondi au plus proche** (à égalité, on s'éloigne de zéro : `FIXE(2.5, 0)` donne `3`). `x = 3.14159` puis `PRINT "pi =", FIXE(x, 2)` écrit `pi = 3.14`. Le résultat est un texte : `"total : " + FIXE(t, 1) + " kg"`. Comme `CAR`, il s'utilise dans le programme principal, pas dans un kernel. Un petit négatif qui s'arrondit à zéro s'écrit `0.00`, pas `-0.00`.

**Dessiner avec des caractères : `CAR`** (v2.30) : `CAR(texte, i)` donne le `i`-ème caractère d'un texte (le premier est le numéro 0). Avec une « rampe » du plus clair au plus foncé, un nombre devient un caractère : `rampe = " .:-=+*#%@"` puis `PRINT CAR(rampe, 7)` écrit `#`. Un texte se range dans une variable du programme principal ; ni `CAR` ni les textes ne s'utilisent dans un kernel (le kernel calcule des nombres, l'hôte les affiche). Exemple complet : `exemples/raytracer.kuc`.

**`ELSE IF` : un seul cas par passage.** Dans une chaîne `IF … ELSE IF … ELSE`, **une seule** branche s'exécute à chaque passage (la première dont la condition est vraie). Si tu vois plusieurs branches s'afficher, c'est parce que le programme passe plusieurs fois (une boucle, plusieurs threads), pas parce que plusieurs branches ont été prises.

**`RANGE` et tes listes.** `a = [1, 2, 3, 4]` est exactement ce que tu écris : `PRINT a` montre `[1, 2, 3, 4]`. Seul `RANGE(4)` donne `[0, 1, 2, 3]` (de 0 à n - 1), et `ZEROS(4)` donne quatre zéros.

**`a < b < c` est refusé** (en Python cela veut dire autre chose que dans d'autres langages) : écris `(a < b) AND (b < c)`.

<!-- teste -->
```kuc
masque = 0xF0
etat = 0b1010
FOR i = 0 UNTIL 4
    IF i == 0
        PRINT "i =", i, "départ"
    ELSE IF i == 1
        PRINT "i =", i, "bit 1 de etat :", (etat >> 1) & 1
    ELSE IF i == 2
        PRINT "i =", i, "masque & 0x3C =", masque & 0x3C, " 1 << 10 =", 1 << 10
    ELSE
        PRINT "i =", i, "dernier tour", 2.5e1
    END
END
```

```text
i = 0 départ
i = 1 bit 1 de etat : 1
i = 2 masque & 0x3C = 48  1 << 10 = 1024
i = 3 dernier tour 25.0
```

## 3quater. `ATOMIC_ADD`, `ATOMIC_MIN`, `ATOMIC_MAX` pas à pas (v2.26)

**Une image.** Dix personnes doivent ranger chacune une balle dans quatre boîtes. Si deux personnes visent la **même boîte au même moment**, sans se regarder, elles se gênent et une balle tombe. `ATOMIC_ADD` veut dire : *« tu attends ton tour, tu mets ta balle, tu sors, au suivant »*.

**Le problème, en vrai.** Écrire `total[0] = total[0] + 1` semble une seule action ; en réalité c'est **trois** : lire `total[0]`, ajouter 1, réécrire. Avec deux threads en même temps :

```text
thread 1 lit total[0] = 0
thread 2 lit total[0] = 0        (en même temps : il ne voit pas le changement du thread 1)
thread 1 écrit 0 + 1 = 1
thread 2 écrit 0 + 1 = 1
résultat : 1 au lieu de 2 → une balle est tombée, sans aucun message
```

C'est une **course de données**. KuC la repère et refuse de continuer :

<!-- erreur-voulue -->
```kuc
KERNEL sans_atomic(INT[] total)
    total[0] = total[0] + 1
END
total = [0]
LAUNCH sans_atomic <<<1, 4>>> (total)
PRINT total[0]
```

```console
ERREUR : [ligne 2, col 14 | bloc 0, thread 1] course de donnees sur total[0] : ecrit par bloc 0,
thread 0 / lu par bloc 0, thread 1 (aucun SYNC entre les deux)
```

**La solution.** `ATOMIC_ADD total[0], 1` fait « lire + ajouter + réécrire » **en un seul geste indivisible** : personne ne peut s'intercaler. Le résultat est toujours le même, quel que soit l'ordre des threads.

<!-- teste -->
```kuc
KERNEL compter(INT[] total)
    ATOMIC_ADD total[0], 1
END
total = [0]
LAUNCH compter <<<2, 8>>> (total)
PRINT "threads qui ont compté :", total[0]
```

```text
threads qui ont compté : 16
```

**Un histogramme** (compter combien de valeurs tombent dans chaque casier) : chaque thread regarde une note et ajoute 1 dans le casier qui lui correspond. Plusieurs threads visent le même casier : c'est exactement le cas d'`ATOMIC_ADD`.

<!-- teste -->
```kuc
KERNEL histogramme(INT[] notes, INT[] casiers, INT n)
    i = blockIdx.x * blockDim.x + threadIdx.x
    IF i < n
        ATOMIC_ADD casiers[notes[i] / 5], 1
    END
END
notes = [3, 7, 8, 12, 14, 15, 19, 19, 2, 9]
casiers = [0, 0, 0, 0]
LAUNCH histogramme <<<1, 10>>> (notes, casiers, 10)
PRINT "casiers 0-4, 5-9, 10-14, 15-19 :", casiers
```

```text
casiers 0-4, 5-9, 10-14, 15-19 : [2, 3, 2, 3]
```

**Pas à pas, avec ces notes.** Le thread `i` regarde la note `notes[i]`, calcule `notes[i] / 5` (division entière : le numéro du casier) et ajoute 1 dans ce casier :

```text
thread 0 : note  3 -> casier 0        thread 5 : note 15 -> casier 3
thread 1 : note  7 -> casier 1        thread 6 : note 19 -> casier 3
thread 2 : note  8 -> casier 1        thread 7 : note 19 -> casier 3
thread 3 : note 12 -> casier 2        thread 8 : note  2 -> casier 0
thread 4 : note 14 -> casier 2        thread 9 : note  9 -> casier 1
```

Les threads 1, 2 et 9 visent tous le casier 1 : sans `ATOMIC_ADD`, des notes seraient perdues. À la fin, casier 0 (notes 0 à 4) : 2 notes ; casier 1 (5 à 9) : 3 ; casier 2 (10 à 14) : 2 ; casier 3 (15 à 19) : 3.

**Sur un téléphone ou un petit GPU : `INT32[]`.** Les atomiques sur `INT` (64 bits) et `FLOAT` demandent une extension que beaucoup de GPU de téléphone n'ont pas (mesuré sur un Adreno 506). Écris tes casiers en `INT32[]` : `ATOMIC_ADD`, `ATOMIC_MIN` et `ATOMIC_MAX` marchent alors partout, et le kernel est lancé pour de vrai sur ce GPU. Le seul prix : la somme doit tenir en 32 bits (sinon KuC s'arrête avec « dépassement », comme pour tout `INT32`). Seuls `UINT8[]` et `FLOAT32[]` restent refusés.

**Un GPU qui se trompe.** Certains compilateurs de GPU de téléphone calculent faux quelques produits d'entiers 64 bits (mesuré sur un Adreno 506 : un entier négatif multiplié par une constante du programme, ou un `INT32[]` négatif multiplié par un `UINT8[]`). À la première utilisation d'un appareil, KuC lance un mini-test, voit le défaut et contourne le problème tout seul ; si le contournement ne suffit pas, il affiche `[ATTENTION]` et tu compares avec `--opencl-reel` avant de te fier au résultat. Pour voir ce que répond l'appareil : `KUC_AUTO_TEST=voir`. Pour couper le test : `KUC_AUTO_TEST=non`.

<!-- teste -->
```kuc
KERNEL histo(INT32[] notes, INT32[] casiers, INT32[] ext, INT n)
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
LAUNCH histo <<<1, 10>>> (notes, casiers, ext, 10)
PRINT casiers, ext
```

```text
[2, 3, 2, 3] [2, 19]
```

**Pourquoi `/ 5` ?** Chaque casier couvre 5 valeurs (0 à 4, puis 5 à 9…). La règle : `largeur = (note_max - note_min + 1) / nombre_de_casiers`, ici `(19 - 0 + 1) / 4 = 5`. Avec une largeur de 3, la note 19 irait dans le casier `19 / 3 = 6` : il faudrait **7 casiers** et pas 4. Si tu en prévois trop peu, KuC te le dit :

<!-- erreur-voulue -->
```kuc
KERNEL h(INT[] notes, INT[] casiers, INT n)
    i = threadIdx.x
    IF i < n
        ATOMIC_ADD casiers[notes[i] / 3], 1
    END
END
notes = [3, 7, 19]
casiers = [0, 0, 0, 0]
LAUNCH h <<<1, 3>>> (notes, casiers, 3)
PRINT casiers
```

```console
ERREUR : [ligne 4, col 9 | bloc 0, thread 2] acces hors limites : indice 6 pour un tableau de taille 4
```

Avec une largeur de 10, il ne reste que 2 casiers (0 à 9, 10 à 19) : moins de détail. Choisir la largeur, c'est choisir le niveau de détail.


**Le plus petit et le plus grand.** `ATOMIC_MIN case, v` garde la plus petite valeur, `ATOMIC_MAX` la plus grande. On part d'une valeur « pire que tout » (très grande pour le minimum, très petite pour le maximum).

<!-- teste -->
```kuc
KERNEL extremes(INT[] v, INT[] res, INT n)
    i = blockIdx.x * blockDim.x + threadIdx.x
    IF i < n
        ATOMIC_MIN res[0], v[i]
        ATOMIC_MAX res[1], v[i]
    END
END
v = [8, -3, 21, 5, 14, 0, 9, -11]
res = [1000, -1000]
LAUNCH extremes <<<1, 8>>> (v, res, 8)
PRINT "min =", res[0], " max =", res[1]
```

```text
min = -11  max = 21
```

**À retenir.** (1) Utilise `ATOMIC_*` seulement quand plusieurs threads visent la même case ; si chaque thread a sa case, une écriture normale suffit et va plus vite. (2) Un `ATOMIC_*` ne **rend** rien : tu ne peux pas écrire `x = ATOMIC_ADD …`. (3) Pour sommer beaucoup de valeurs, une réduction avec `SHARED` et `SYNC` fait moins d'accès partagés (voir `TUTORIEL_2.md`).

## 4. Les types

`INT` (entier 64 bits, un dépassement est une erreur), `FLOAT` (réel 64 bits), `FLOAT32` (réel 32 bits,
chaque opération est arrondie), `INT32`, `UINT8` (ranger un nombre qui ne tient pas = erreur). Un kernel dont les
paramètres sont tous typés est vérifié en entier avant de partir et peut être traduit en C.

## 5. Les FUNC (tes propres fonctions)

```kuc
FUNC INT carre(INT x)
    RETURN x * x
END

FUNC INT somme_debut(INT[] v, INT n)      # un tableau en paramètre : LECTURE SEULE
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
PRINT r                 # [4, 7, 12, 19]
PRINT carre(12)         # 144
```

Règles : une FUNC rend UNE valeur (`INT`, `FLOAT`, `FLOAT32`) ; paramètres `INT`, `FLOAT`, `FLOAT32` ou tableaux
`INT[]`, `FLOAT[]`, `INT32[]`, `UINT8[]`, `FLOAT32[]` ; elle doit être définie avant d'être utilisée ; pas de
récursion, pas de `PRINT`, `SYNC`, `SHARED`, `ATOMIC` dedans ; elle ne voit pas `threadIdx` ni les variables du
kernel (on lui passe ce dont elle a besoin) ; elle ne modifie jamais un tableau. Le tableau passé doit avoir
**exactement** le type du paramètre (`INT[]` pour `INT[]`, pas `INT32[]`). `LEN(v)` marche dedans.

### FUNC pas à pas : écrire la tienne et l'appeler dans un kernel

Une `FUNC` est une petite machine à calculer : tu lui donnes une valeur, elle te rend une valeur. On l'**écrit avant** le kernel, puis on l'appelle **comme dans une formule** (`carre(x)`) :

<!-- teste -->
```kuc
FUNC INT carre(INT x)
    RETURN x * x
END

KERNEL k(INT[] v, INT[] r)
    r[threadIdx] = carre(v[threadIdx]) + 3
END

v = [1, 2, 3, 4]
r = ZEROS(4)
LAUNCH k <<<1, 4>>> (v, r)
PRINT r
```

```text
[4, 7, 12, 19]
```

Chaque thread appelle `carre` avec **sa** case : thread 0 : `carre(1) + 3 = 4` ; thread 1 : `carre(2) + 3 = 7` ; thread 2 : `carre(3) + 3 = 12` ; thread 3 : `carre(4) + 3 = 19`.

**Attention au gaspillage.** Dans l'exemple plus haut, `somme_debut(v, 2)` est appelée par **chacun** des threads, et chacun refait le même calcul (qui vaut toujours 3). Quand le résultat est le même pour tous, calcule-le **une fois côté hôte** et passe-le en paramètre :

<!-- teste -->
```kuc
FUNC INT somme_debut(INT[] v, INT n)
    total = 0
    k = 0
    WHILE k < n
        total = total + v[k]
        k = k + 1
    END
    RETURN total
END

KERNEL k(INT[] v, INT[] r, INT s)
    r[threadIdx] = v[threadIdx] + s
END

v = [1, 2, 3, 4]
r = ZEROS(4)
s = somme_debut(v, 2)
LAUNCH k <<<1, 4>>> (v, r, s)
PRINT "s =", s, " r =", r
```

```text
s = 3  r = [4, 5, 6, 7]
```

Une `FUNC` peut donc s'appeler partout : dans un kernel (une fois par thread) et côté hôte (une fois).

## 6. La bibliothèque (IMPORT)

`python kuc.py --bibliotheque` affiche tout, avec les types. En résumé :

- `IMPORT vecteurs` : kernels `add_i`, `sub_i`, `mul_i`, `scale_i`, `saxpy_i` (et `_f`).
- `IMPORT matrices` : `matmul_i`, `transpose_i` (et `_f`) — grille 2D.
- `IMPORT reductions` : `somme_blocs_i`, `min_blocs_i`, `max_blocs_i` (et `_f`) — 256 threads par bloc.
- `IMPORT histogrammes` : `histogramme_i`.
- `IMPORT maths` : FUNC `carre_i`, `borner_i(x, bas, haut)`, `signe_i`, `pgcd(a, b)`, `ppcm(a, b)`, `puissance(x, n)`, et en
  réels `carre_f`, `borner_f`, `signe_f`, `melange(a, b, t)`.
- `IMPORT statistiques` : FUNC `moyenne_i`, `etendue_i`, `moyenne_f`, `etendue_f`, `variance_f`, `ecart_type_f`, `covariance_f`.
- `IMPORT tri` : kernels `tri_i`, `tri_f` (UN bloc d'au moins n/2 threads) et FUNC `est_trie_i`, `est_trie_f`.
- `IMPORT images` : kernels sur des octets (`UINT8[]`) `luminosite`, `inverser`, `seuil`, `gris`, `flou_h`.
- `IMPORT tableaux` : FUNC `somme_i(v, debut, fin)`, `produit_scalaire_i(a, b, n)`, `minimum_i(v, n)`,
  `maximum_i(v, n)`, `compter_i(v, x, n)` (et `_f`).

```kuc
IMPORT maths
IMPORT tableaux

PRINT pgcd(84, 36)             # 12
PRINT puissance(3, 4)          # 81
v = [4, 9, 2, 7]
PRINT somme_i(v, 0, 4)         # 22
PRINT maximum_i(v, 4)          # 9
```

```kuc
IMPORT tri
IMPORT statistiques
v = [9, 3, 7, 1, 8, 2]
LAUNCH tri_i <<<1, 4>>> (v, 6)       # un bloc de 4 threads trie 6 cases
PRINT v                              # [1, 2, 3, 7, 8, 9]
PRINT moyenne_f([12.0, 15.0, 9.0, 18.0], 4)   # 13.5
```

Les FUNC importées s'utilisent aussi dans tes kernels. Si ta propre FUNC a le même nom qu'une FUNC importée :
erreur claire.

### La mémoire partagée 2D et les warps en pratique

```kuc
KERNEL transposer(INT[] a, INT[] b)
    SHARED INT tuile[4][4]
    tuile[threadIdx.y][threadIdx.x] = a[threadIdx.y * 4 + threadIdx.x]
    SYNC
    b[threadIdx.y * 4 + threadIdx.x] = tuile[threadIdx.x][threadIdx.y]
END

a = RANGE(16)
b = ZEROS(16)
LAUNCH transposer <<<1, (4, 4)>>> (a, b)
PRINT b          # la matrice transposée
```

`python kuc.py --exemples` écrit aussi `tuile.kuc`, `warps.kuc`, `tri.kuc` et `photo.kuc` pour essayer.
Un warp est un groupe de 32 threads consécutifs ; `warpIdx` et `laneIdx` servent à ranger le travail par warps.
Pour les opérations « de warp » (somme, vote, échange entre voisins), voir la section suivante.

## 6ter. Les fonctions de warp (v2.12)

Un warp = 32 threads consécutifs. Une fonction de warp fait travailler les 32 voies ensemble, sans `SHARED` ni `SYNC` :

```kuc
KERNEL somme_warp(INT[] a, INT[] r)
    i = blockIdx * blockDim + threadIdx
    s = WARP_SUM(a[i])             # chaque thread reçoit la somme des 32 valeurs de son warp
    IF laneIdx == 0
        r[warpIdx] = s             # la voie 0 range le résultat
    END
END
```

| Instruction | Résultat pour chaque thread |
|---|---|
| `x = WARP_SUM(v)` / `WARP_MIN(v)` / `WARP_MAX(v)` | somme / minimum / maximum des `v` du warp |
| `x = WARP_ANY(v)` / `WARP_ALL(v)` | 1 si au moins un / tous les `v` sont non nuls, sinon 0 |
| `x = WARP_BALLOT(v)` | un entier dont le bit *k* vaut 1 si la voie *k* a un `v` non nul |
| `x = WARP_SHFL(v, k)` | le `v` de la voie *k* |
| `x = WARP_SHFL_DOWN(v, d)` / `_UP` / `_XOR` | le `v` de la voie `laneIdx+d` / `laneIdx-d` / `laneIdx xor d` |

Règles : l'instruction s'écrit **seule** (`x = WARP_SUM(v)`, pas `y = 2 * WARP_SUM(v)`), `v` est un `INT` ou un `FLOAT`
(`FLOAT32` : écris `FLOAT(x)`). Si la voie demandée n'existe pas (hors du warp, ou warp final plus court), le thread garde sa propre valeur.
**Depuis la v2.13, un `WARP_xxx` est la barrière de SON warp** (32 threads consécutifs) : il peut être dans un `IF` ou un `WHILE`,
tant que les 32 voies d'un même warp y passent toutes (par exemple `IF warpIdx == 0`). Les warps ne s'attendent pas entre eux ;
seul `SYNC` attend tout le bloc. Si une voie du warp a fini, attend un `SYNC` ou est à un autre `WARP_xxx`, l'erreur « WARP divergent » le dit.
Pas de `WARP_xxx` dans une `FUNC`. Pour le détecteur de courses, un `WARP_xxx` sépare deux threads **du même warp** (comme un `SYNC`),
mais pas deux warps différents : il faut un `SYNC`.
Le C traduit tous les cas. L'OpenCL le refuse dans un `IF`/`WHILE` (pas de barrière par warp en OpenCL 1.2) et le bloc ne dépasse pas 1024 threads.

Exemple (démo 38) : le warp 0 additionne, le warp 1 prend le maximum, le warp 2 ne fait rien :

```kuc
    IF warpIdx == 0
        y = WARP_SUM(x)
    END
    IF warpIdx == 1
        y = WARP_MAX(x)
    END
```

Pour essayer : `python kuc.py --exemples` écrit `warp_somme.kuc` (somme de 1 à 64 → `[2080]`) ; les démos 36, 37 et 38 montrent un résultat, l'erreur de divergence et un `WARP_xxx` dans un `IF`. L'exemple `warp_par_warp.kuc` est la démo 38 prête à modifier.

## 6quater. Gros tableaux : ce qui va plus vite (v2.13)

Rien à changer dans tes programmes. L'hôte (boucles, tableaux) et les kernels sans `SYNC` ni `WARP_xxx` sont environ 3 à 5 fois plus rapides
qu'en v2.12 ; un tableau que ton kernel ne fait que **lire** n'est plus suivi par le détecteur de courses, et la mémoire du détecteur est
divisée par 2 à 3. Mesure sur ton téléphone avec l'exemple `gros_tableau.kuc` (écrit par `--exemples`) : `python kuc.py gros_tableau.kuc`, puis `python kuc.py --c --temps gros_tableau.kuc` (le C reste bien plus rapide pour des millions de threads). Mesuré sur un téléphone : 100 000 threads + boucle de 100 000 tours en 3,4 s en émulateur. Si une instruction sort de l'ordinaire, elle est rejouée à l'ancienne : mêmes messages d'erreur.

## 6quinquies. Plus vite avec SYNC, et FLOAT32 pour de vrai (v2.15)

- **Vitesse** : les kernels qui ont un `SYNC` ou un `WARP_xxx` (réductions, tuiles…) vont environ 2 fois plus vite dans l'émulateur depuis la v2.15 (4,7 s → 1,8 s pour 100 000 threads sur la machine de Claude), et encore environ 1,3 fois plus vite en v2.16 (≈ 1,4 s : planificateur plus léger, formes courantes `a + b`, `i < n`, `t[i]` compilées sur mesure). Rien à changer ; mêmes résultats, mêmes erreurs. Le C reste, de loin, la voie rapide.
- **FLOAT32 en vrai `float`** : `python kuc.py --ecrire-opencl float32_gpu.kuc` (exemple écrit par `--exemples`) donne un `.cl` en `float`, sans ligne `cl_khr_fp64` : il passe sur les GPU sans double. Vérifie avec `python kuc.py --comparer --opencl float32_gpu.kuc`. Les constantes sont écrites en hexadécimal exact (`0x1.99999ap-4f` pour `FLOAT32(0.1)`).
- **Un changement voulu** : un `INT` converti en `FLOAT32` est arrondi en une seule fois (comme `(float)n` en C). Ça ne change rien sous 2^53.

## 6bis. Sortie OpenCL : du kuc vers un vrai GPU

Un kernel typé peut être **émis en OpenCL C 1.2**, le langage que comprennent les GPU (Android, PC, Mali, Adreno, AMD, Intel, NVIDIA…).
Le fichier `exemples/opencl.kuc` (créé par `--exemples`) montre le chemin complet :

```
python kuc.py exemples/opencl.kuc                       # 1) l'émulateur vérifie tout : [1496]
python kuc.py --comparer --opencl exemples/opencl.kuc   # 2) le .cl tourne sur ton CPU, même résultat ?
python kuc.py --ecrire-opencl exemples/opencl.kuc       # 3) écrit opencl/somme_carres.cl
```

Ce que devient chaque idée : un thread = un *work-item*, un bloc = un *work-group*, `SHARED` = `__local`, `SYNC` = `barrier`,
`ATOMIC_*` = `atom_*`, une `FUNC` = une fonction `static`. L'en-tête du `.cl` donne **l'ordre des arguments** pour
`clSetKernelArg` (chaque tableau est suivi de son nombre de cases) et comment choisir `global_work_size` et `local_work_size`.

À savoir : comme un kernel CUDA « release », le `.cl` ne **vérifie rien** à l'exécution (pas de contrôle de dépassement ni d'indice).
Donc : d'abord l'émulateur (courses, erreurs), puis `--comparer --opencl`, puis on émet. Les kernels non typés ou avec `PRINT` ne
sont pas émis (message clair). Les réels `FLOAT` (64 bits) demandent l'extension `cl_khr_fp64` ; `FLOAT32` est un **vrai `float`** (v2.15) et n'en demande pas, tant que tu ne le mélanges pas à un `FLOAT` ou à un littéral `2.5` (qui est un double) ; `ATOMIC` demande `cl_khr_int64_base_atomics`.
Tout est écrit en tête du fichier. `--opencl` fait tourner le `.cl` sur le CPU (simulateur) pour s'assurer qu'il calcule bien la même chose ; depuis la v2.17,
`--opencl-reel` le lance sur le **vrai** appareil (section 6sexies).

## 6sexies. Lancer sur le vrai GPU (v2.17, C2)

Rien à installer : `kuc.py` charge la bibliothèque `libOpenCL.so` de ton téléphone avec `ctypes` (déjà dans Python).

```
python kuc.py --sonde-opencl                              # 1) que sait faire cet appareil ?
python kuc.py --exemples                                  # (crée exemples/appareil_reel.kuc)
python kuc.py --opencl-reel exemples/appareil_reel.kuc   # 2) le .cl tourne sur l'appareil, comparé à l'émulateur
```

* `--sonde-opencl` liste les plateformes et appareils (nom, type CPU/GPU, unités de calcul, taille de groupe max, mémoire,
  **fp64 oui/non**, **ATOMIC 64 bits oui/non**). Si la bibliothèque ne se charge pas, ou s'il n'y a aucun appareil, il le dit
  et donne les raisons ; ce n'est pas une panne de kuc (sur Android, une appli n'a pas toujours le droit de charger le pilote GPU).
* `--opencl-reel` : l'**émulateur calcule d'abord** (c'est la référence, avec ses vérifications de courses et d'erreurs),
  puis le même kernel est compilé par le pilote de l'appareil et lancé ; les résultats sont comparés.
  Messages : `donne exactement le meme resultat` (idéal), `un resultat proche (ecart relatif max …)` (normal pour un GPU en FLOAT32 :
  tolérance 1e-6 ; en FLOAT 1e-12), ou `DIVERGENCE …` (un vrai écart : à nous montrer !).
* Si quelque chose empêche l'appareil (pas de GPU, `FLOAT` sans `cl_khr_fp64`, bloc trop grand, `ATOMIC` sans atomiques 64 bits,
  kernel non typé…) : ligne `pas lance sur l'appareil : <raison>` et le résultat de l'émulateur est conservé. Aucune erreur.
* Si le pilote refuse le `.cl`, son journal de compilation est affiché : colle-le-nous, c'est exactement ce qu'on cherche.
* Réglages (variables d'environnement) : `KUC_OPENCL_APPAREIL=1` choisit l'appareil n°1 de la sonde (par défaut : le premier GPU) ;
  `KUC_OPENCL_LIB=/chemin/libOpenCL.so` impose une bibliothèque. Le test automatique utilise un faux `libOpenCL` : le vrai verdict
  vient de ton téléphone.

## 6septies. Valider sur un vrai GPU, depuis Colab (v2.18)

Ton téléphone n'autorise pas Pydroid3 à charger le pilote GPU : on utilise **Colab** (navigateur, GPU Tesla T4, OpenCL 3.0). Résultat déjà obtenu (v2.17) : `appareil_reel.kuc` et les 16 exemples typés donnent exactement le même résultat que l'émulateur.

La v2.18 passe **beaucoup plus** de kernels sur l'appareil avec un seul script :

```
python valider_opencl_reel.py          # demos + exemples + bibliotheque + FLOAT32/FLOAT en gros + fuzz (4000 programmes)
python valider_opencl_reel.py court    # sans le fuzz
python fuzz_c.py 4000 7 reel           # le fuzzer seul sur l'appareil
```

* Il faut dans le même dossier : `kuc.py`, `fuzz_c.py`, `kuc_api.py`, `valider_opencl_reel.py` (le carnet `kuc_opencl_valider.ipynb` le fait pour toi).
* Le script finit par un **RÉSUMÉ** : identiques / proches / DIVERGENCES / non lancés, puis un VERDICT. S'il dit « A REGARDER », colle-moi tout l'affichage.
* Il teste en gros ce que les petits exemples ne montrent pas : division et racine en `FLOAT32` (5000 valeurs), suites d'opérations, `FLOAT` double `a*b+c` (sensible à la fusion FMA), réductions, histogramme `ATOMIC_ADD`, tri, images, produits de matrices 32 × 32.
* Le fuzzer garde le détecteur de courses : seuls les programmes **sans course ni erreur** partent sur l'appareil (environ 7 %), car une course n'a pas de résultat défini sur un GPU. Le résumé dit combien de kernels ont réellement tourné.

## 6octies. Mesurer le GPU contre le C (v2.19)

```
python kuc.py prog.kuc --opencl-seul     # seulement sur l'appareil OpenCL, sans émulateur
python kuc.py prog.kuc --opencl-reel     # comme avant, et affiche aussi « noyau seul »
python bench_gpu.py                             # 1 et 4 millions de cases : GPU, C 1 cœur, C OpenMP, émulateur
python bench_gpu.py court                       # petites tailles, pour vérifier que ça marche
```

* `--opencl-seul` ne vérifie **rien** (pas d'émulateur) : il écrit les résultats de l'appareil dans tes tableaux et affiche trois temps : **noyau** (mesuré par l'appareil), **total** (lancement + attente) et **compilation**. Sans appareil, il retombe sur l'émulateur en le disant.
* Deux chiffres à ne pas confondre : le **noyau seul** compare les calculateurs ; le **programme entier** compare ce que tu vis (il contient les copies Python ↔ GPU, souvent plus lentes que le calcul lui-même).
* `bench_gpu.py` vérifie aussi que le GPU et le C donnent les mêmes résultats (`!!!` sinon). L'émulateur est trop lent en grand : il est mesuré en petit puis **estimé** (ligne marquée `~`).
* Le carnet `kuc_bench_gpu.ipynb` le fait sur Colab (runtime GPU T4) : envoie `kuc.py`, `kuc_api.py`, `bench_gpu.py`.
* Sur ton téléphone, `bench_gpu.py` tourne (C et émulateur) et dit que la partie GPU est sautée : Android refuse OpenCL à Pydroid3.

### 6octies bis. Ce que la mesure sur GPU a appris (v2.20)

Sur la T4, le noyau GPU était 20 à 2 000 fois plus rapide que le C, mais le **programme entier** ne gagnait presque rien : le temps partait côté Python, dans la vérification des tableaux au `LAUNCH` (une boucle Python par case : 85 % du temps d'un programme de 1 million de cases). La v2.20 fait cette vérification **en C** quand tout est correct : mêmes valeurs, mêmes erreurs, mêmes messages (au moindre doute, l'ancienne boucle repasse et cite la case fautive). Rien à changer dans tes programmes. Pour voir le gain : relance `python bench_gpu.py` (téléphone ou Colab) et compare la colonne « programme entier » avec la mesure précédente.

## 6nonies. Produit de matrices en tuiles (v2.21)

```
IMPORT matrices
LAUNCH matmul_tuiles_f <<<((p + 15) / 16, (n + 15) / 16), (16, 16)>>> (a, b, c, n, m, p)
```

* `matmul_tuiles_i` (INT) et `matmul_tuiles_f` (FLOAT) donnent **exactement** le même résultat que `matmul_i` / `matmul_f` (même ordre d'additions), pour toutes les tailles (pas besoin de multiples de 16). Même appel, mais **bloc obligatoire (16, 16)**. Un bloc plus grand est refusé (« acces hors limites » sur la tuile partagée).
* Principe : le bloc recopie une tuile 16 × 16 de `a` et de `b` dans `SHARED`, tous les threads s'en servent, puis tuile suivante : chaque case n'est lue qu'une fois au lieu de seize.
* Sur ton téléphone ou dans l'émulateur, les tuiles ne vont pas plus vite (elles font plus d'instructions) : leur intérêt est sur un **GPU**. `python bench_gpu.py` mesure le produit simple et le produit en tuiles (Gflops) et dit si les tuiles gagnent.

## 6decies. Voir comment les blocs sont répartis entre les cœurs (v2.34.24)

En mode C avec OpenMP (`omp=True` ou `--omp`), KuC distribue les blocs d'un LAUNCH aux cœurs. Deux variables d'environnement permettent de regarder et d'essayer :

- `KUC_TRACE_BLOCS=trace.txt` : pour chaque LAUNCH, une ligne `LAUNCH G B par`, puis une ligne `bloc coeur début fin` par bloc (en secondes ; seulement si G ≤ 1 000 000).
- `KUC_PLANNING=static|dynamic|guided|auto` : `static` (l'ancien comportement ; plus le défaut depuis la 2.39) donne d'avance un paquet de blocs voisins à chaque cœur ; `dynamic` donne le bloc suivant au premier cœur libre (équilibré, mais plus lent si les blocs sont minuscules) ; `auto` (le défaut) donne les blocs par petits paquets : mesuré sur 8 cœurs, ×0,32 sur des blocs inégaux (fractale), ×0,92 sur des blocs égaux, mais ×1,46 (+0,8 ms) sur de minuscules blocs. Si ton programme ne fait que de minuscules LAUNCH, `KUC_PLANNING=static` redonne l'ancien comportement. Les résultats sont identiques ; seul le temps peut changer, surtout quand les blocs ne coûtent pas tous pareil (fractale).

Exemple : `exemples/kuc_de_linterieur.py` mesure les deux et écrit une vidéo. Le gain dépend de ton téléphone : mesure, ne suppose pas.

## 6undecies. Le type COMPLEX (v2.35.0)

Dans un KERNEL, `COMPLEX` donne de vrais nombres complexes :

```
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
```

- **Tableau** `COMPLEX[] c` : une liste de paires entrelacées `[re0, im0, re1, im1, …]` ; pour n complexes on crée `ZEROS(2 * n)`. `c[i]` est le complexe numéro i.
- **Écrire un complexe** : `COMPLEX(partie_réelle, partie_imaginaire)`.
- **Calculer** : `+ - * /`, `-z`, `==`, `!=` ; un nombre réel se mélange à un complexe. `RE(z)`, `IM(z)`, `CONJ(z)`, `ABS(z)` (le module).
- **Comment ça marche** : KuC réécrit le kernel avec deux FLOAT par complexe avant l'émulateur, le C et l'OpenCL ; ils donnent donc les mêmes résultats.
- **Pas encore** : COMPLEX dans une FUNC, un SHARED, un ATOMIC, un PRINT ou le programme principal ; en paramètre seul (passe deux FLOAT). Dans une IF / WHILE, écris d'abord le calcul dans une variable (`w = a * b`) puis `ABS(w) < 1.0`.
- Les messages d'erreur d'indice citent les cases à plat : `c[i]` hors limites est signalé aux cases `2i` et `2i+1`.

## 6duodecies. TOUCHE() et DOIGT() (v2.36.0)

Dans le **programme principal** (jamais dans un KERNEL) :

```
t = TOUCHE()          # rend TOUT DE SUITE : le code de la touche, ou 0 s'il n'y en a pas
IF t == 97
    PRINT "tu as appuye sur a"
END
```

- Codes : `'a'` = 97, Entrée = 10, Échap = 27 ; flèches : haut 1001, bas 1002, droite 1003, gauche 1004.
- Mets un `SLEEP(0.05)` dans ta boucle pour ne pas tourner à vide. Essai : `python essai_touche.py`.
- Si le terminal ne laisse pas lire une touche seule, KuC attend que tu appuies sur Entrée après chaque touche ; `essai_touche.py` te dit quel mode est utilisé.
- `DOIGT()`, `DOIGT_X()`, `DOIGT_Y()` : le doigt sur l'écran, **fourni par ton programme Python** (pygame...) avec `kuc.doigt(x, y)` ; seul, un `.kuc` de terminal n'a pas de fenêtre : ces fonctions rendent 0.
- Tests et rejeu : `kuc.fournir_touches("abc")`.

## 7. Lire une erreur

```
ERREUR : [ligne 3, col 18 | bloc 0, thread 2] division par zero
  3 |     RETURN somme / nombre
    |                  ^
```

La ligne et la colonne pointent le fautif ; `bloc 0, thread 2` dit quel thread. Une erreur dans une FUNC est
signalée **à la ligne de la FUNC**. Beaucoup d'erreurs de type sont détectées **avant** le lancement.

Erreurs fréquentes : oublier `END` (« on attendait 'END' » : tout `KERNEL`, `FUNC`, `IF`, `WHILE` se ferme),
`INT` donné là où `FLOAT` est attendu dans un tableau (écris `2.0` et non `2`).

Quand un nom est mal écrit (variable, fonction, kernel, bibliothèque, mot du langage), KuC propose le plus proche :
`variable inconnue 'totl'. Tu voulais peut-etre 'total' ?`. Si la fonction existe dans une bibliothèque que tu n'as pas
importée, il dit laquelle : `Ajoute  IMPORT maths  en haut du programme`.

**Une boucle qui s'arrête trop tôt (v2.34.5).** Un `WHILE` est arrêté après 1 000 000 de tours (garde-fou contre les boucles infinies :
« boucle infinie probable »). Si ta boucle est voulue (long calcul), monte la limite : `python kuc.py prog.kuc --tours-max=50000000`,
ou la variable d'environnement `KUC_TOURS_MAX=50000000`, ou `Session(source, tours_max=50000000)` / `kuc.executer(source, tours_max=...)`.
`0` = aucune limite.

## 8. Depuis Python (kuc_api.py)

```python
import kuc_api
kuc_api.add([1, 2, 3], [10, 20, 30])     # [11, 22, 33]
kuc_api.somme([1.5, 2.5])                # 4.0
kuc_api.info()                           # modules, kernels et FUNC disponibles
```

## 8bis. Appeler un programme plusieurs fois : `kuc.Session` (v2.39)

Pour un jeu ou une simulation qui recalcule à chaque image, `executer()` relit et recompile tout à chaque appel. Avec une **session**, le programme est chargé **une seule fois** :

```python
import kuc
s = kuc.Session("""
KERNEL double(INT[] v, INT n)
    i = threadIdx.x
    IF i < n
        v[i] = v[i] * 2
    END
END
total = 0
LAUNCH double <<<1, 8>>> (v, 8)
FOR i = 0 UNTIL 8
    total = total + v[i]
END
""")
s.definir("v", [1, 2, 3, 4, 5, 6, 7, 8])
print(s.appeler()["total"])         # 72
print(s.appeler()["total"])         # 144 : v a encore été doublé (les variables restent d'un appel à l'autre)
print(s.appeler(v=[1] * 8)["total"])  # 16 : on remplace v par de nouvelles valeurs
```

* `s.appeler(nom=valeur, ...)` écrit les entrées, rejoue le programme principal et rend le dictionnaire des variables.
* `s.definir(nom, valeur)` et `s.lire(nom)` écrivent et lisent une variable (entier, flottant, texte ou liste ; une liste est **partagée**, pas copiée, comme `b = a`).
* Les `KERNEL`, `FUNC` et `IMPORT` sont enregistrés à la création ; ce qui se trouve dans le programme principal est rejoué à chaque `appeler()` : mets-y seulement ce qui doit changer à chaque image.
* Mêmes résultats et mêmes erreurs que `executer()`. Options : `kuc.Session(source, mode_c=True)`, etc. `s.fermer()` libère les fichiers temporaires du mode C.

**Attention : `Session` ne cherche pas les courses par défaut (v2.34.19).** La commande `python kuc.py prog.kuc` a le détecteur de courses **allumé** ; `kuc.Session` l'a **éteint** (un jeu n'en a pas besoin, et il coûte environ ×1,6). Un kernel fautif comme `total[0] = total[0] + 1` donne donc un résultat sans rien dire dans une `Session`. Pour **vérifier** un programme :

* `kuc.SessionSure(source, mode_c=False)` : comme `Session`, mais avec le détecteur allumé en émulateur (`courses=False` pour le couper quand même). En mode C, rien ne change : le détecteur est propre à l'émulateur.
* `ok, rapport = kuc.comparer(source, dict(sortie=[0] * 1000, n=1000))` : lance le programme dans l'émulateur (détecteur allumé) **et** en C, puis compare. `ok = False` s'il y a une course, une erreur, une différence, ou si le C a dû retomber sur l'émulateur (le rapport le dit au lieu de comparer l'émulateur à lui-même). `tolerance=1e-4` pour les décimaux, `sorties=['total']` pour ne comparer que certaines variables.

**Gros tableaux, appels répétés : `s.garder("y", "x")`.** En mode C, chaque `appeler()` renvoie les tableaux vers le programme C, et c'est ce transfert qui coûte, pas le calcul. `garder()` les laisse dans le C d'un appel à l'autre. Mesure (saxpy sur 1 million de cases, un appel sur un PC) : 0,128 s sans `garder`, 0,016 s avec. Les listes de `appeler()` peuvent alors être en retard : lis-les avec `s.lire(nom)` quand tu en as besoin.

## 9. Limites actuelles

Pas de récursion, pas de tableau modifiable dans une FUNC, SHARED 2D seulement avec des dimensions écrites en chiffres, fonctions de warp : tous les threads d'un warp doivent y passer, jamais dans une `FUNC`, refusées dans un `IF`/`WHILE` en OpenCL, le C n'a pas de
détecteur de courses (l'émulateur est l'arbitre), les kernels avec `PRINT` ou sans types tournent dans
l'émulateur, le lancement sur un vrai GPU (`--opencl-reel`, v2.17) n'a pas encore été vu sur un vrai appareil par le développeur : première validation = ton téléphone ; un seul kernel à la fois, pas de recouvrement ni de mesure fine du temps GPU, pas de vérification à l'exécution dans le `.cl`, pas de `PRINT` dans un kernel OpenCL, en OpenCL, `/` et `sqrt` en `FLOAT32` ne sont exacts que si tu compiles avec `-cl-fp32-correctly-rounded-divide-sqrt` (+ − × le sont toujours) ; un GPU qui vide les tout petits nombres peut différer sous 1,2e-38.

## 10. Le dépôt ouvert (v2.25, mis à jour v2.27)

KuC est publié sous licence **Apache-2.0** (fichier `LICENSE`). Dans le dépôt : `kuc.py` et `kuc_api.py` à la racine, les tests dans `tests/`, les outils (fuzzer, mesures, validation GPU) dans `tools/`, les exemples dans `exemples/`, les carnets Colab dans `notebooks/`, la documentation dans `docs/`.

- Tests : `python tests/test_kuc.py` (ou `python test_kuc.py` si tu mets tout dans un seul dossier : les deux marchent).
- Outils : `python tools/fuzz_c.py 300 10`, `python tools/bench_gpu.py court`, `python tools/valider_opencl_reel.py court`.
- Pour contribuer : `CONTRIBUTING.md`. Pour comprendre le découpage : `docs/ARCHITECTURE.md`. Pour l'historique : `CHANGELOG.md`. Pour débuter : `docs/TUTORIEL.md`, `docs/TUTORIEL_2.md` (les outils avancés par des problèmes concrets), `docs/BIBLIOTHEQUE.md` (le mode d'emploi des `IMPORT`) et `docs/GLOSSAIRE.md`.


## Les outils pour développer (v2.34.20)

- `python kuc.py prog.kuc --pas-a-pas=2 --point=7` : exécute pas à pas le thread 2 du premier kernel lancé. À l'invite `pas>` : Entrée (ou `n`) ligne suivante, `v` variables, `p expr` valeur d'une expression, `b 9` / `d 9` point d'arrêt, `l` liste, `c` continuer, `q` arrêter le pas-à-pas, `h` aide. Il suit un thread dans l'émulateur, pas le programme hôte.
- `python kuc.py prog.kuc --verifier` : signale les soupçons (code 0 = rien, 1 = à regarder). Le détecteur de courses à l'exécution reste l'arbitre.
- `python kuc.py prog.kuc --formater` (affiche) ou `--formater-ecrire` (réécrit, copie dans `prog.kuc.avant`) : réindente seulement.
- `python kuc.py --tester-bibliotheque [module ...] [--essais=N] [--graine=S]` : compare l'émulateur et le C sur la bibliothèque avec des entrées aléatoires reproductibles ; un écart est montré avec un cas réduit (code 1). Demande gcc ou clang.
- `python kuc.py --console` : tape du KuC ligne par ligne ; `:vars :kernels :effacer :charger f :aide :quitter`.
