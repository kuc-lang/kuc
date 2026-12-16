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
| un calcul simple sur un nombre (carré, plafond, pgcd, puissance) | `maths` | `carre_i`, `borner_i`, `signe_i`, `pgcd`, `puissance`, `melange` |
| exponentielle, logarithme, sinus, cosinus, tangente, angle d'un point (arc tangente), puissance à virgule, loi normale | `maths` | `exp_f`, `log_f`, `sin_f`, `cos_f`, `puissance_f`, `normale_f`, `tan_f`, `atan_f`, `atan2_f` |
| des nombres au hasard, rejouables, un état par thread | `aleatoire` | `rand_graine`, `rand_suivant`, `rand_unite_f`, `rand_entier` |
| la somme, le minimum, le maximum, un décompte dans un tableau | `tableaux` | `somme_i`, `minimum_i`, `maximum_i`, `compter_i`, `produit_scalaire_i` (et `_f`) |
| la moyenne, la variance, l'écart-type | `statistiques` | `moyenne_i/_f`, `etendue_i/_f`, `variance_f`, `ecart_type_f`, `covariance_f` |
| la somme d'un **très gros** tableau, vite | `reductions` | `somme_blocs_i`, `min_blocs_i`, `max_blocs_i` (et `_f`) |
| compter combien de fois chaque valeur apparaît | `histogrammes` | `histogramme_i` |
| trier un tableau (ou vérifier qu'il l'est) | `tri` | `tri_i`, `tri_f`, `est_trie_i`, `est_trie_f` |
| éclaircir, inverser, seuiller, griser, flouter une image | `images` | `luminosite`, `inverser`, `seuil`, `gris`, `flou_h` |
| multiplier ou transposer des matrices | `matrices` | `matmul_i`, `matmul_tuiles_i`, `transpose_i` (et `_f`) |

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

Chaque thread a **son propre état** (un `INT`). `rand_graine(id, graine)` calcule l'état de départ du thread numéro `id` (deux threads voisins ont des suites sans rapport) ; `rand_suivant(s)` donne l'état suivant ; `rand_unite_f(s)` en tire un `FLOAT` strictement entre 0 et 1 ; `rand_entier(s, n)` un entier de 0 à `n - 1`. **Le même programme donne toujours les mêmes nombres** : c'est voulu (un test doit pouvoir être rejoué), change la `graine` pour obtenir une autre suite. Rien ne dépasse les 64 bits, donc émulateur, C et OpenCL donnent les mêmes tirages.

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

## Depuis Python

Tout cela est aussi disponible **sans écrire de programme KuC**, depuis un script Python ordinaire : `kuc_api.add([1, 2, 3], [10, 20, 30])`, `kuc_api.somme([1.5, 2.5])`, `kuc_api.matmul(a, b, n, m, p)`. Lance `python kuc_api.py` pour voir la liste.
