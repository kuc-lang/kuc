# La bibliothèque de KuC — le mode d'emploi de la boîte à outils

`IMPORT nom` charge des **outils déjà écrits**, pour ne pas les réécrire. Cette page explique **comment choisir et comment s'en servir**, avec un programme complet pour chaque module. La liste exacte, avec tous les types, s'obtient avec :

```bash
python kuc.py --bibliotheque
```

## Comment lire un outil

Il y a deux sortes d'outils :

- un **`KERNEL`** est exécuté par plusieurs peintres : on le lance avec `LAUNCH nom <<<équipes, peintres>>> (arguments)` ;
- une **`FUNC`** est une fonction : on l'appelle directement, comme `PRINT carre_i(7)`, depuis ton programme ou depuis un de tes kernels.

Quelques habitudes communes à presque tous les outils :

- **`_i` ou `_f`** à la fin du nom : `_i` pour les entiers (`INT`), `_f` pour les réels (`FLOAT`). `add_i` additionne des entiers, `add_f` des réels. Ne mélange pas : un tableau d'entiers va avec `_i`.
- **`n`** est presque toujours **le nombre de cases utiles**. Les kernels vérifient `IF i < n` : les peintres en trop ne font rien.
- **Un peintre par case.** Il faut donc `équipes × peintres ≥ n`. Pour `n` cases avec des équipes de 256 peintres : `(n + 255) / 256` équipes.

## Je veux… alors je prends…

| Je veux… | Module | Outil |
|---|---|---|
| additionner, multiplier, mettre à l'échelle des tableaux | `vecteurs` | `add_i`, `sub_i`, `mul_i`, `scale_i`, `saxpy_i` (et `_f`) |
| un calcul simple sur un nombre (carré, plafond, pgcd, ppcm, puissance) | `maths` | `carre_i`, `borner_i`, `signe_i`, `pgcd`, `ppcm`, `puissance`, `melange` |
| exponentielle, logarithme, sinus, cosinus, tangente, angle d'un point (arc tangente), puissance à virgule, loi normale | `maths` | `exp_f`, `log_f`, `sin_f`, `cos_f`, `puissance_f`, `normale_f`, `tan_f`, `atan_f`, `atan2_f` |
| des nombres au hasard, rejouables, un état par thread | `aleatoire` | `rand_graine`, `rand_suivant`, `rand_unite_f`, `rand_entier` |
| la somme, le minimum, le maximum, un décompte dans un tableau | `tableaux` | `somme_i`, `minimum_i`, `maximum_i`, `compter_i`, `produit_scalaire_i` (et `_f`) |
| la moyenne, la variance, l'écart-type | `statistiques` | `moyenne_i/_f`, `etendue_i/_f`, `variance_f`, `ecart_type_f`, `covariance_f` |
| la somme d'un **très gros** tableau, vite | `reductions` | `somme_blocs_i`, `min_blocs_i`, `max_blocs_i` (et `_f`) |
| compter combien de fois chaque valeur apparaît | `histogrammes` | `histogramme_i` |
| trier un tableau (ou vérifier qu'il l'est) | `tri` | `tri_i`, `tri_f`, `est_trie_i`, `est_trie_f` |
| la somme cumulée (a[0], a[0]+a[1], …) | `cumuls` | `cumul_i`, `cumul_f` |
| éclaircir, inverser, seuiller, griser, flouter une image | `images` | `luminosite`, `inverser`, `seuil`, `gris`, `flou_h` |
| multiplier ou transposer des matrices | `matrices` | `matmul_i`, `matmul_tuiles_i`, `transpose_i` (et `_f`) |
| fabriquer les images d'une vidéo (fondu, défilement), écrire un AVI avec du son | `video` | `video_fondu_i`, `video_luminosite_i`, `video_defiler_i`, `video_gris_vers_rgb_i` |
| fabriquer, mélanger, filtrer du son (notes, écho, fichiers WAV) | `sons` | `son_sinus_f`, `son_note_f`, `son_echo_f`, `son_passe_bas_f`, `son_vers_pcm_i` |
| les fréquences d'un signal (FFT), spectre, convolution | `fourier` | `fft_f`, `spectre_f`, `dft_f`, `produit_complexe_f`, `puissance_de_deux_i`, `fft_lignes_f`, `transposer_complexe_f`, `bluestein_avant_f`, `bluestein_apres_f` ; Python : `kuc.fft`, `kuc.fft2` |

**L'aide de chaque outil, dans le terminal.** `python kuc.py --bibliotheque tri_i` affiche ce que fait l'outil, un exemple à copier et son résultat ; `python kuc.py --bibliotheque tri` liste les outils d'un module ; `python kuc.py --bibliotheque` liste tous les modules. Chaque module commence par **qui il est et pourquoi l'utiliser** : `python kuc.py --bibliotheque aleatoire`. Les **mots du langage** (`ABS`, `FOR`, `LAUNCH`, `ECRIRE_SON`…) ont aussi leur aide : `python kuc.py --aide ABS`.

## `vecteurs` — calculer case par case

Un peintre par case : `c[i] = a[i] + b[i]`. `scale_i` multiplie chaque case par un nombre. `saxpy_i(alpha, x, y, n)` fait `y = alpha × x + y` **sur place** (c'est `y` qui change).

```kuc
IMPORT vecteurs

a = [1, 2, 3, 4]
b = [10, 20, 30, 40]
c = ZEROS(4)
LAUNCH add_i <<<1, 4>>> (a, b, c, 4)
PRINT c
LAUNCH scale_i <<<1, 4>>> (a, c, 3, 4)
PRINT c
y = [100, 100, 100, 100]
LAUNCH saxpy_i <<<1, 4>>> (2, a, y, 4)
PRINT y
```

```text
[11, 22, 33, 44]
[3, 6, 9, 12]
[102, 104, 106, 108]
```

**Piège.** Le tableau résultat (`c`) doit exister et avoir assez de cases : crée-le avec `ZEROS(n)`.

## `maths` — de petites fonctions pratiques

Ce sont des `FUNC` : on les appelle comme des fonctions. `borner_i(x, bas, haut)` ramène `x` dans l'intervalle ; `signe_i` donne -1, 0 ou 1 ; `melange(a, b, t)` donne le point situé à la fraction `t` du chemin de `a` vers `b`.

```kuc
IMPORT maths

PRINT carre_i(7)
PRINT borner_i(15, 0, 10)
PRINT signe_i(-42)
PRINT pgcd(12, 18)
PRINT ppcm(4, 6)
PRINT puissance(2, 10)
PRINT melange(0.0, 10.0, 0.25)
```

```text
49
10
-1
6
1024
2.5
```

### `maths` (suite) — exponentielle, logarithme, sinus, cosinus

`exp_f(x)`, `log_f(x)`, `sin_f(x)`, `cos_f(x)` (en radians), `puissance_f(x, y)` (= x puissance y, pour x > 0) et `normale_f(u1, u2)`. Elles sont écrites en KuC avec `+ - * /` seulement : le résultat est **le même** dans l'émulateur, en C et en OpenCL, à environ 1e-15 près du vrai résultat (`sin_f` et `cos_f` : environ `|x| × 1e-16` d'erreur absolue, donc bonnes pour des angles raisonnables). Deux aides sont aussi disponibles : `deux_puissance_f(n)` (2 puissance `n`, exact, pour `n` de 0 à 1023) et `angle_f(x)` (ramène un angle dans `[-π, π]`). `tan_f(x)` (en radians) est `sin_f(x) / cos_f(x)` : fiable loin des multiples impairs de π/2, et `±1e300` tout près (valeur d'alerte). `atan2_f(y, x)` rend l'angle du point `(x, y)`, de −π à π (`atan2_f(1.0, 1.0)` est π/4) ; `atan_f(x)` est son cas `x` sur 1. Écart mesuré contre Python sur 2 000 points : moins de 5e-16 ; `atan2_f(0.0, 0.0)` rend `0.0`. Cas limites : `log_f` d'un nombre négatif ou nul rend `-1e300` (valeur d'alerte, pas une erreur) ; `exp_f` borne son argument entre -700 et 700.

```kuc
IMPORT maths

PRINT exp_f(1.0)
PRINT log_f(100.0)
PRINT sin_f(1.0)
PRINT cos_f(0.0)
PRINT puissance_f(2.0, 0.5)
PRINT log_f(0.0)
```

```text
2.7182818284590455
4.605170185988091
0.8414709848078965
1.0
1.414213562373095
-1e+300
```

## `aleatoire` — des nombres au hasard, qu'on peut rejouer

Chaque thread a **son propre état** (un `INT`). `rand_graine(id, graine)` calcule l'état de départ du thread numéro `id` (deux threads voisins ont des suites sans rapport) ; `rand_suivant(s)` donne l'état suivant ; `rand_unite_f(s)` en tire un `FLOAT` strictement entre 0 et 1 ; `rand_entier(s, n)` un entier de 0 à `n - 1`. **Attention : `rand_entier(s, n)` ne tire pas « un nouveau nombre » tout seul** : le premier argument est un **état**, pas une borne ; avec le même état, il redonne toujours la même réponse (`rand_entier(1, 6)` donne toujours 1). Pour lancer un dé plusieurs fois, il faut faire avancer l'état (`s = rand_suivant(s)`) avant chaque tirage. La **graine** est un nombre quelconque que tu choisis : `42`, `7` ou `2026` (une année, par habitude) donnent chacun leur suite, et une autre graine donne une autre suite. **Le même programme donne toujours les mêmes nombres** : c'est voulu (un test doit pouvoir être rejoué), change la `graine` pour obtenir une autre suite. Rien ne dépasse les 64 bits, donc émulateur, C et OpenCL donnent les mêmes tirages.

```kuc
IMPORT aleatoire

KERNEL tirage(INT[] sortie, INT graine)
    i = blockIdx.x * blockDim.x + threadIdx.x
    s = rand_graine(i, graine)
    s = rand_suivant(s)
    sortie[i] = rand_entier(s, 6) + 1
END

des = ZEROS(8)
LAUNCH tirage <<<1, 8>>> (des, 2026)
PRINT des
PRINT rand_unite_f(rand_suivant(rand_graine(0, 2026)))
```

```text
[4, 2, 5, 4, 6, 4, 5, 2]
0.4698907981952144
```

Pour une loi normale : tire deux états successifs et donne-les à `normale_f(rand_unite_f(s1), rand_unite_f(s2))`.

## `tableaux` — résumer un tableau

Ces `FUNC` parcourent un tableau **dans un seul peintre** : parfaites pour un petit tableau, ou **à l'intérieur d'un kernel** pour résumer un morceau. `somme_i(v, debut, fin)` additionne de la case `debut` à la case `fin - 1`.

```kuc
IMPORT tableaux

v = [4, 8, 15, 16, 23, 42]
PRINT somme_i(v, 0, 6)
PRINT minimum_i(v, 6)
PRINT maximum_i(v, 6)
PRINT compter_i(v, 15, 6)
PRINT produit_scalaire_i(v, v, 6)
```

```text
108
4
42
1
2854
```

Ici `compter_i(v, 15, 6)` répond « combien de cases valent 15 parmi les 6 premières ? » : 1. Et `produit_scalaire_i(v, v, 6)` additionne les carrés des cases.

## `statistiques` — moyenne et dispersion

```kuc
IMPORT statistiques

notes = [12.0, 15.0, 9.0, 18.0, 6.0]
PRINT moyenne_f(notes, 5)
PRINT etendue_f(notes, 5)
PRINT variance_f(notes, 5)
PRINT ecart_type_f(notes, 5)
```

```text
12.0
12.0
18.0
4.242640687119285
```

`etendue_f` est la différence entre la plus grande et la plus petite note (18 − 6 = 12). La variance et l'écart-type mesurent à quel point les notes s'éloignent de la moyenne.

## `reductions` — la somme d'un très gros tableau

Un seul peintre qui additionne un million de cases, c'est long. Les `*_blocs_*` font travailler **toute une équipe** : chaque équipe additionne **sa tranche** (avec un tableau blanc et des `SYNC`, comme au tutoriel 1) et écrit **un résultat partiel**. Il reste ensuite à additionner ces quelques partiels.

**À lancer avec 256 peintres par équipe** (c'est la taille du tableau blanc de l'outil). Pour `n` cases : `(n + 255) / 256` équipes, et autant de cases dans `partiel`.

```kuc
IMPORT reductions
IMPORT tableaux

n = 1000
v = RANGE(1, 1001)
partiel = ZEROS(4)
LAUNCH somme_blocs_i <<<4, 256>>> (v, partiel, n)
PRINT partiel
PRINT somme_i(partiel, 0, 4)
```

```text
[32896, 98432, 163968, 205204]
500500
```

1 + 2 + … + 1000 = 500 500 : le compte est bon. Chaque équipe a traité 256 nombres (la dernière, 232). `min_blocs_i` et `max_blocs_i` marchent de la même façon.

## `histogrammes` — compter combien de fois chaque valeur apparaît

`histogramme_i(valeurs, cases, n, nb)` ajoute 1 dans `cases[v]` pour chaque valeur `v` comprise entre 0 et `nb - 1` (les autres sont ignorées). Il utilise `ATOMIC_ADD` : voir le [tutoriel 2](TUTORIEL_2.md).

```kuc
IMPORT histogrammes

notes = [3, 1, 4, 1, 5, 2, 3, 3, 4, 0]
cases = ZEROS(6)
LAUNCH histogramme_i <<<1, 16>>> (notes, cases, 10, 6)
PRINT cases
```

```text
[1, 2, 1, 3, 2, 1]
```

Lecture : la valeur 0 apparaît 1 fois, la valeur 1 deux fois, la valeur 3 trois fois…

## `tri` — mettre en ordre

`tri_i(a, n)` trie les `n` premières cases, **sur place**, de la plus petite à la plus grande. **Un seul bloc d'au moins n / 2 peintres** (arrondi en haut).

`est_trie_i(v, n)` est une `FUNC` qui répond **1** si les `n` premières cases sont déjà en ordre, **0** sinon.

```kuc
IMPORT tri

v = [42, 7, 19, 3, 88, 1]
PRINT est_trie_i(v, 6)
LAUNCH tri_i <<<1, 8>>> (v, 6)
PRINT v
PRINT est_trie_i(v, 6)
```

```text
0
[1, 3, 7, 19, 42, 88]
1
```

## `cumuls` — la somme cumulée

`cumul_i(a, n)` remplace chaque case par la somme de toutes les cases jusqu'à elle, **sur place**. **Un seul bloc d'au moins n threads** (n ≤ 1024). `cumul_f` pour les FLOAT.

```kuc
IMPORT cumuls

a = [3, 1, 4, 1, 5]
LAUNCH cumul_i <<<1, 8>>> (a, 5)
PRINT a
```

```text
[3, 4, 8, 9, 14]
```

## `images` — des pixels

Une image en niveaux de gris est un tableau de **pixels** (des `UINT8`, de 0 noir à 255 blanc), rangés **ligne par ligne**. `luminosite` ajoute un gain **sans jamais dépasser 0 ou 255**, `inverser` donne le négatif, `seuil` met en noir ou blanc selon une limite.

```kuc
IMPORT images

pixels = [10, 100, 200, 250]
LAUNCH luminosite <<<1, 256>>> (pixels, 40, 4)
PRINT pixels
LAUNCH inverser <<<1, 256>>> (pixels, 4)
PRINT pixels
LAUNCH seuil <<<1, 256>>> (pixels, 128, 4)
PRINT pixels
```

```text
[50, 140, 240, 255]
[205, 115, 15, 0]
[255, 0, 0, 0]
```

`gris` mélange trois canaux (rouge, vert, bleu) en un seul niveau de gris :

```kuc
IMPORT images

rouge = [255, 0, 0, 255]
vert = [0, 255, 0, 255]
bleu = [0, 0, 255, 255]
sortie = ZEROS(4)
LAUNCH gris <<<1, 256>>> (rouge, vert, bleu, sortie, 4)
PRINT sortie
```

```text
[76, 149, 29, 255]
```

`flou_h` est un **flou horizontal** : chaque pixel devient la moyenne de lui-même et de ses deux voisins. Il utilise une **grille 2D** (voir le [tutoriel 2](TUTORIEL_2.md)) et prend la largeur et la hauteur de l'image.

```kuc
IMPORT images

image = [0, 0, 90, 0, 0, 0, 0, 90]
flou = ZEROS(8)
LAUNCH flou_h <<<(1, 1), (16, 16)>>> (image, flou, 4, 2)
PRINT flou
```

```text
[0, 30, 30, 30, 0, 0, 30, 60]
```

Ici l'image fait 4 colonnes sur 2 lignes. Le 90 isolé de la première ligne s'étale sur ses voisins (30 chacun).

## `matrices` — produit et transposée

Les matrices sont rangées **à plat, ligne par ligne**. `matmul_i(a, b, c, n, m, p)` calcule `c = a × b` où `a` a `n` lignes et `m` colonnes, `b` a `m` lignes et `p` colonnes, et `c` a `n` lignes et `p` colonnes. Grille **2D** : un peintre par case de `c`. `transpose_i(a, b, lignes, colonnes)` échange lignes et colonnes.

```kuc
IMPORT matrices

a = [1, 2, 3, 4, 5, 6]
b = [7, 8, 9, 10, 11, 12]
c = ZEROS(4)
LAUNCH matmul_i <<<(1, 1), (2, 2)>>> (a, b, c, 2, 3, 2)
PRINT c
t = ZEROS(6)
LAUNCH transpose_i <<<(1, 1), (3, 2)>>> (a, t, 2, 3)
PRINT t
```

```text
[58, 64, 139, 154]
[1, 4, 2, 5, 3, 6]
```

Ici `a` est une matrice 2 × 3 (`[1 2 3 / 4 5 6]`) et `b` une matrice 3 × 2 (`[7 8 / 9 10 / 11 12]`) : leur produit est la matrice 2 × 2 `[58 64 / 139 154]`. `matmul_tuiles_i` donne **exactement le même résultat** mais avec des tuiles en `SHARED` ; il se lance avec des équipes de 16 × 16 (voir `python kuc.py --bibliotheque` et le [guide](GUIDE_KUC.md)).

## `fourier` — quelles fréquences contient un signal

Ce module n'utilise pas le type `COMPLEX` (apparu dans la 2.39, voir le [guide](GUIDE_KUC.md), section « Le type COMPLEX ») : un signal est donné par **deux tableaux `FLOAT`**, `re` (partie réelle) et `im` (partie imaginaire ; mets des zéros pour un signal ordinaire). `IMPORT fourier` charge aussi `maths` (pour `cos_f` et `sin_f`).

- `fft_f(re, im, n, sens)` : transformée de Fourier rapide, **sur place**. `n` doit être une **puissance de 2** (`puissance_de_deux_i(n)` vaut 1 si c'est le cas). `sens = 1` : transformée directe ; `sens = -1` : transformée inverse (divisée par `n`, donc inverse puis directe redonne le signal de départ). **Un seul bloc** : `<<<1, nb_threads>>>`, avec n'importe quel nombre de threads (ils se partagent le travail).
- `spectre_f(re, im, mod, n)` : `mod[k]` = amplitude de la fréquence `k`. Pour un signal réel, seules les fréquences `0` à `n/2` portent l'information (la seconde moitié en est le miroir).
- `dft_f(re, im, sre, sim, n)` : la même transformée, **lente** (n² opérations), mais pour **n'importe quel `n`** ; sert aussi à vérifier la FFT.
- **n quelconque, en Python** (v2.34.20) : `kuc.fft(re, im=None, inverse=False)` rend `(re, im)` pour **n'importe quelle taille** (8000, 44100, 1000…). Si `n` est une puissance de 2, c'est `fft_f` ; sinon l'algorithme de **Bluestein** (une convolution de taille `m` = puissance de 2 ≥ 2n − 1), fait des kernels `bluestein_avant_f`, `fft_f`, `produit_complexe_f`, `bluestein_apres_f`. `kuc.fft(spectre_re, spectre_im, inverse=True)` redonne le signal. Mesuré : erreur relative 8e-14 pour 1000 cases, émulateur et C identiques.
- **2 dimensions** (v2.34.20) : `kuc.fft2(re, im, largeur, hauteur, inverse=False)` pour une image rangée ligne après ligne ; côtés en puissances de 2. Elle utilise `fft_lignes_f(re, im, n, sens)` (une FFT par ligne, **un bloc par ligne** : `<<<hauteur, 64>>>`) et `transposer_complexe_f(re, im, ore, oim, largeur, hauteur)`. Voir `exemples/fft_image.py` (flou par filtre de fréquences : `fft_image.png`) et `exemples/spectre_son.py` (un accord de 8000 échantillons : chaque case du spectre vaut 1 Hz).
- `puissance_de_deux_sup_i(n)` : la plus petite puissance de 2 ≥ n.
- `produit_complexe_f(ar, ai, br, bi, n)` : multiplie deux signaux complexes case par case (`a = a × b`). Pour une **convolution** : `fft_f` des deux signaux, `produit_complexe_f`, puis `fft_f` inverse.

```kuc
IMPORT fourier

re = [1.0, 0.0, -1.0, 0.0, 1.0, 0.0, -1.0, 0.0]
im = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
mod = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
LAUNCH fft_f <<<1, 4>>> (re, im, 8, 1)
LAUNCH spectre_f <<<1, 8>>> (re, im, mod, 8)
PRINT mod
LAUNCH fft_f <<<1, 4>>> (re, im, 8, -1)
PRINT re
```

```text
[0.0, 0.0, 4.0, 0.0, 0.0, 0.0, 4.0, 0.0]
[1.0, 0.0, -1.0, 0.0, 1.0, 0.0, -1.0, 0.0]
```

Le signal tourne 2 fois sur ses 8 cases : le spectre a un pic à la fréquence 2 (et son miroir à 6). Précision mesurée : l'écart avec la transformée lente reste de l'ordre de 1e-13 pour 1024 cases, et l'émulateur et le C donnent **exactement** les mêmes chiffres. Les `cos` et `sin` viennent de `maths` (écrits en KuC), donc rien ne dépend de la machine.

## `sons` — fabriquer et transformer du son

Un son est un tableau `FLOAT` : **un échantillon par case**, valeurs entre `-1.0` et `1.0`. `taux` = échantillons par seconde (44100 pour un CD ; 8000 suffit pour essayer). Une seconde de son à 44100 = 44100 cases. `IMPORT sons` charge aussi `maths` et `aleatoire`. Tout est écrit en KuC : mêmes chiffres dans l'émulateur et en C.

- **Générateurs** (un thread par échantillon, `freq` en Hz, `amp` de 0.0 à 1.0) : `son_sinus_f`, `son_carre_f`, `son_scie_f`, `son_triangle_f`, `son_bruit_f(out, n, graine, amp)`. `son_ajouter_sinus_f` **ajoute** à ce qui est déjà là (pour un accord). `son_phase_f(t)` donne la partie après la virgule de `t` (c'est elle qui fait tourner l'onde sans perdre de précision). `son_note_f(demi_tons)` donne la fréquence d'une note : `0` = la (440 Hz), `3` = do, `12` = la aigu.
- **Effets** : `son_gain_f` (plus ou moins fort), `son_melange_f` (`ga × a + gb × b`), `son_echo_f(ent, sor, n, retard, gain)` (le son revient `retard` échantillons plus tard), `son_enveloppe_f` (monte et redescend doucement : évite les « clacs » au début et à la fin d'une note), `son_limiter_f`.
- **Filtres** : `son_moyenne_mobile_f` (adoucit), `son_passe_bas_f` et `son_passe_haut_f` (chaque échantillon dépend du précédent : **un seul thread**, `<<<1, 1>>>`).
- **Mesures** : `son_crete_f` (valeur la plus forte), `son_rms_f` (niveau moyen), `son_pic_f(mod, n, taux)` (fréquence du pic d'un spectre venant de `fourier`).
- **Conversion** : `son_vers_pcm_i` (FLOAT → entiers 16 bits, ce que contient un fichier WAV) et `pcm_vers_son_f`.

Les **fichiers WAV** se lisent et s'écrivent **dans KuC** (programme principal, comme les images) : `LIRE_SON("a.wav")` rend le son, `TAUX_SON("a.wav")` le nombre d'échantillons par seconde, `ECRIRE_SON("b.wav", son, taux)` écrit un WAV mono 16 bits (WAV non compressé ; 8 ou 16 bits en lecture, plusieurs voies : moyenne). Depuis Python, `kuc.lire_wav("a.wav")` et `kuc.ecrire_wav("a.wav", echantillons, taux)` font la même chose. Pour **jouer** un son : `kuc.jouer("a.wav")` (ou `kuc.jouer(liste, taux)`), voir le [tutoriel 5](TUTORIEL_5.md), section 7. Voir `synthe.py` (mélodie), `synthe3.py` (timbre de flûte) et `accordeur.py` (quelle note contient ce fichier ?) dans le dossier `exemples/`.

```kuc
IMPORT sons

a = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
b = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
LAUNCH son_carre_f <<<1, 8>>> (a, 8, 2.0, 8.0, 1.0)
PRINT a
LAUNCH son_echo_f <<<1, 8>>> (a, b, 8, 2, 0.5)
PRINT b
```

```text
[1.0, 1.0, -1.0, -1.0, 1.0, 1.0, -1.0, -1.0]
[1.0, 1.0, -0.5, -0.5, 0.5, 0.5, -0.5, -0.5]
```

Une onde carrée de 2 Hz échantillonnée à 8 Hz : deux cases à `1.0`, deux à `-1.0`, et ainsi de suite. L'écho (retard de 2 cases, moitié moins fort) se mélange à l'original : `-1.0 + 0.5 = -0.5`.

## `video` — fabriquer les images d'une vidéo

Une image est un tableau `INT` de pixels (0 à 255) : **gris** = 1 nombre par pixel ; **couleur** = 3 nombres par pixel (rouge, vert, bleu, l'un derrière l'autre). Les kernels de ce module sont de petits outils ; l'image elle-même, tu l'écris en KuC (un thread par pixel, voir `exemples/video_demo.py`).

- `video_gris_vers_rgb_i(gris, rgb, n)` : gris → couleur.
- `video_fondu_i(a, b, out, n, num, den)` : fondu enchaîné, `num` va de 0 (image `a`) à `den` (image `b`).
- `video_luminosite_i(a, out, n, delta)` : plus clair ou plus sombre, borné à 0–255.
- `video_defiler_i(a, out, largeur, hauteur, dx)` : fait défiler une image grise vers la droite (ce qui sort à droite revient à gauche).

La vidéo s'écrit **directement dans KuC** (depuis la 2.39, programme principal) : `OUVRIR_VIDEO("film.avi", largeur, hauteur, fps, canaux[, qualite])`, `AJOUTER_IMAGE(image)` pour chaque image, puis `FERMER_VIDEO()` ou `FERMER_VIDEO(son, taux)` pour mettre un son ; la mémoire ne garde pas les images. Voir les [TP 4 à 7](TP.md). Depuis Python, sans aucun codec à installer :
- `kuc.ecrire_avi("v.avi", images, largeur, hauteur, fps, canaux, son, taux_son, jpeg)` : un fichier **AVI**, avec le son si tu en donnes un (tableau de -1.0 à 1.0). `jpeg=0` : images brutes (lourdes) ; `jpeg=80` : images JPEG (fichier bien plus léger ; demande PIL). Essais : VLC lit les deux, le lecteur d'une galerie (Vista) ne lit que le JPEG.
- `kuc.ecrire_gif("a.gif", images, largeur, hauteur, fps)` : un GIF animé. C'est une **image** animée, pas une vidéo : 256 couleurs, pas de son (demande PIL).

## `complexes` — les nombres complexes

Depuis la 2.35, le langage a un vrai type `COMPLEX` dans les kernels (`COMPLEX(a, b)`, `+ - * /`, `ABS`, `CONJ`… : voir le [guide](GUIDE_KUC.md) et le [TP 7](TP_7.md), fractale de Mandelbrot). Ce module-ci est la **bibliothèque de fonctions** : un nombre `a + b i` s'y écrit avec **deux** nombres `(a, b)`, et une liste de complexes avec **deux tableaux** `(re, im)`, comme dans `fourier`. Les deux manières coexistent ; aucun programme existant ne change.

- Une `FUNC` rend un seul nombre, donc chaque opération a deux fonctions : `c_mul_re(a, b, c, d)` et `c_mul_im(a, b, c, d)` pour `(a + b i)(c + d i)` ; de même `c_div_re` / `c_div_im` (erreur si on divise par 0), `c_exp_re` / `c_exp_im`, `c_ln_re` / `c_ln_im` (logarithme principal), `c_sqrt_re` / `c_sqrt_im` (racine principale), `c_puissance_re` / `c_puissance_im` (puissance entière `n >= 0`).
- `c_module(a, b)` : la longueur ; `c_argument(a, b)` : l'angle, dans ]-π, π] (0 pour le complexe 0).
- Sur des vecteurs complexes, un thread par élément : `c_add_f`, `c_sub_f`, `c_mul_f`, `c_div_f` (`ar, ai, br, bi, cr, ci, n`), `c_conjugue_f`, `c_echelle_f` (fois un réel), `c_module_f`, `c_argument_f`, `c_exp_f`, `c_depuis_polaire_f` (module et angle vers `re`, `im`).

```kuc
IMPORT complexes

PRINT c_mul_re(1.0, 2.0, 3.0, 4.0), c_mul_im(1.0, 2.0, 3.0, 4.0)
PRINT c_module(3.0, 4.0)
PRINT c_sqrt_re(-4.0, 0.0), c_sqrt_im(-4.0, 0.0)
```

```text
-5.0 10.0
5.0
0.0 2.0
```

`(1 + 2i)(3 + 4i) = -5 + 10i`, le module de `3 + 4i` est 5, et la racine de `-4` est `2i`.

## `equadiff` — équations différentielles

Pas de pointeur de fonction dans KuC : on ne passe pas « y' = f(y) » en paramètre. Il y a donc (1) le cas **linéaire** `y' = A y`, pour n'importe quelle matrice `A`, et (2) des systèmes classiques écrits en dur. Un thread = un système (une condition initiale) : on en calcule des centaines en même temps. `h` est le pas de temps, `pas` le nombre de pas faits **dans cet appel** (rappelle le kernel pour continuer).

- `euler_lineaire_f(y, a, w, dim, nsys, h, pas)` : méthode d'Euler (simple, peu précise). `y` : `nsys` vecteurs de `dim` cases, modifiés sur place ; `a` : matrice `dim × dim` ; `w` : tableau de travail de `nsys * dim` cases.
- `rk4_lineaire_f(y, a, w, dim, nsys, h, pas)` : Runge-Kutta d'ordre 4 (bien plus précis). `w` : `nsys * 5 * dim` cases.
- `logistique_rk4_f(y, n, r, k, h, pas)` : croissance logistique `y' = r y (1 - y / k)`.
- `pendule_rk4_f(th, om, n, g_sur_l, h, pas)` : pendule `θ'' = -(g/l) sin θ` (angle `th`, vitesse `om`).
- `lotka_volterra_rk4_f(x, y, n, alpha, beta, delta, gamma, h, pas)` : proies `x`, prédateurs `y`.
- `lorenz_rk4_f(x, y, z, n, sigma, rho, beta, h, pas)` : l'attracteur de Lorenz (classique : 10, 28, 8/3).

```kuc
IMPORT equadiff

# oscillateur : x' = v, v' = -x  (x = cos t, v = -sin t). Deux departs : (1, 0) et (0, 1)
y = [1.0, 0.0, 0.0, 1.0]
a = [0.0, 1.0, -1.0, 0.0]
w = ZEROS(20)
LAUNCH rk4_lineaire_f <<<1, 8>>> (y, a, w, 2, 2, 0.01, 314)
PRINT y
```

```text
[-0.9999987317249431, -0.0015926531781407065, 0.0015926531781407065, -0.9999987317249431]
```

À t = 3,14 (314 pas de 0,01), le premier système vaut `(cos 3.14, -sin 3.14) = (-0.9999987317275395, -0.0015926529164868)` : l'écart avec le calcul est de l'ordre de 10⁻¹⁰ (la méthode d'ordre 4 est précise, pas exacte).

## `calcul` — intégrer, dériver, interpoler des mesures

Ces outils travaillent sur des mesures **échantillonnées** `y[i] = f(x0 + i·h)` à pas `h` constant. Les « aires » se somment ensuite avec `reductions` ou `cumuls`.

- `aires_trapezes_f(y, a, n, h)` : l'aire du trapèze entre `i` et `i + 1` (`n - 1` aires).
- `aires_simpson_f(y, a, n, h)` : méthode de Simpson, `n` impair (`2m + 1` points, `m` aires) ; bien plus précise.
- `derivee_f(y, d, n, h)` : dérivée (centrée au milieu, d'ordre 2 aux deux bouts, `n >= 3`) ; `derivee_seconde_f` : dérivée seconde.
- `interpole_lineaire_f(xs, ys, n, q, out, m)` : valeurs aux abscisses `q[i]` sur les points `(xs, ys)` (`xs` **croissant**) ; hors des points, on prolonge le premier ou le dernier segment.
- `lagrange_f(xs, ys, n, q, out, m)` : le polynôme qui passe par **tous** les points (prudence au-delà de 15 points : il oscille).

```kuc
IMPORT calcul

# y = x au carre, mesure en x = 0, 1, 2, 3, 4 (pas h = 1) : l'integrale exacte de 0 a 4 vaut 64 / 3
y = [0.0, 1.0, 4.0, 9.0, 16.0]
t = ZEROS(4)
s = ZEROS(2)
d = ZEROS(5)
LAUNCH aires_trapezes_f <<<1, 8>>> (y, t, 5, 1.0)
LAUNCH aires_simpson_f <<<1, 8>>> (y, s, 5, 1.0)
LAUNCH derivee_f <<<1, 8>>> (y, d, 5, 1.0)
PRINT t
PRINT s
PRINT d
```

```text
[0.5, 2.5, 6.5, 12.5]
[2.6666666666666665, 18.666666666666664]
[0.0, 2.0, 4.0, 6.0, 8.0]
```

Les trapèzes donnent `0.5 + 2.5 + 6.5 + 12.5 = 22`, Simpson `21.33…` (le vrai : 21,33…), et la dérivée de `x²` est bien `2x`.

## `polynomes` — évaluer, dériver, trouver les racines

Un polynôme `c[0] + c[1] x + c[2] x² + …` est un tableau de `deg + 1` coefficients, **du plus petit au plus grand degré**.

- `horner_f(c, deg, x)` : la valeur en `x` ; `horner_derivee_f(c, deg, x)` : la valeur de la dérivée.
- `poly_evalue_f(c, deg, x, out, m)` : la valeur en `m` points ; `poly_derive_f(c, deg, d)` : les coefficients de la dérivée ; `poly_produit_f(a, na, b, nb, p)` : le produit de deux polynômes.
- `newton_poly_f(c, deg, x0, r, ok, m, iterations)` : une racine **réelle** depuis chaque départ `x0[i]` (`ok[i] = 1` si elle est bonne). `bissection_poly_f(c, deg, lo, hi, r, ok, m, iterations)` : une racine par intervalle où le polynôme change de signe.
- `racines_poly_f(c, deg, re, im, iterations)` : **toutes** les racines, réelles et complexes (méthode de Durand-Kerner), **un seul bloc** d'au moins `deg` threads ; la racine `k` est `re[k] + i·im[k]`. `c[deg]` doit être non nul.

```kuc
IMPORT polynomes

# (x - 1)(x - 2)(x - 3) = -6 + 11 x - 6 x^2 + x^3
c = [-6.0, 11.0, -6.0, 1.0]
re = ZEROS(3)
im = ZEROS(3)
LAUNCH racines_poly_f <<<1, 8>>> (c, 3, re, im, 100)
PRINT re
PRINT im
PRINT horner_f(c, 3, 4.0)
```

```text
[3.0, 1.0, 2.0]
[0.0, 0.0, 0.0]
6.0
```

Les racines sont 1, 2 et 3 (dans un ordre qui dépend du départ), sans partie imaginaire ; en 4, le polynôme vaut `3 · 2 · 1 = 6`.

## `algebre` — systèmes d'équations, inverse, valeurs propres

Une matrice `n × n` s'écrit **ligne par ligne** dans un tableau de `n * n` cases.

- `matvec_f(a, x, y, n, m)` : `y = A x` (`A` a `n` lignes et `m` colonnes).
- `resoudre_f(a, b, x, det, n)` : résout `A x = b` (élimination de Gauss, meilleur pivot). **Un seul bloc.** `a` et `b` sont modifiés ; `det[0]` reçoit le déterminant ; si la matrice est singulière, `det[0] = 0.0` et `x` n'est pas calculé.
- `inverse_f(a, inv, ok, n)` : l'inverse (Gauss-Jordan), un seul bloc. `a` est détruite ; `ok[0] = 1` si elle est inversible.
- `puissances_f(a, v, w, lam, n, iterations)` : la plus grande valeur propre en valeur absolue (méthode des puissances), un seul bloc. `v` : un vecteur de départ non nul (il devient le vecteur propre) ; `w` : tableau de travail ; `lam[0]` : le résultat.

```kuc
IMPORT algebre

# 2 x + y = 5  et  x + 3 y = 10
a = [2.0, 1.0, 1.0, 3.0]
b = [5.0, 10.0]
x = ZEROS(2)
det = ZEROS(1)
LAUNCH resoudre_f <<<1, 4>>> (a, b, x, det, 2)
PRINT x
PRINT det
```

```text
[1.0, 3.0]
[5.0]
```

La solution est `x = 1`, `y = 3` ; le déterminant de `[[2, 1], [1, 3]]` est `2·3 - 1·1 = 5`.

## Depuis Python

Tout cela est aussi disponible **sans écrire de programme KuC**, depuis un script Python ordinaire : `kuc_api.add([1, 2, 3], [10, 20, 30])`, `kuc_api.somme([1.5, 2.5])`, `kuc_api.matmul(a, b, n, m, p)`. Lance `python kuc_api.py` pour voir la liste.
