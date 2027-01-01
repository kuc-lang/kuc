# Tutoriel 2 — Les outils avancés, par des problèmes concrets

Dans le [premier tutoriel](TUTORIEL.md) tu as lancé des peintres, additionné des tableaux et fait une somme. Ici on rencontre quatre outils qui font peur de loin : `ATOMIC`, `SYNC`/`SHARED`, les **warps** et les **grilles 2D**. L'idée : **chaque outil existe pour résoudre un problème précis**. On commence toujours par le problème, on voit ce qui casse, puis l'outil arrive.

Chaque programme de cette page est complet : copie-le dans un fichier `.kuc` et lance `python kuc.py fichier.kuc`.

## 1. Compter ensemble : `ATOMIC_ADD` (le tourniquet)

**Le problème.** 8 peintres regardent chacun un nombre. On veut savoir **combien de nombres sont pairs**. Idée naturelle : chaque peintre qui trouve un nombre pair ajoute 1 à un compteur commun.

<!-- erreur-voulue -->
```kuc
KERNEL compter_pairs(INT[] v, INT[] total, INT n)
    i = threadIdx
    IF i < n
        IF v[i] % 2 == 0
            total[0] = total[0] + 1
        END
    END
END

v = [3, 8, 6, 5, 2, 9, 4, 7]
total = [0]
LAUNCH compter_pairs <<<1, 8>>> (v, total, 8)
PRINT total
```

```text
ERREUR : [ligne 5, col 24 | bloc 0, thread 2] course de donnees sur total[0] : ecrit par bloc 0, thread 1 / lu par bloc 0, thread 2 (aucun SYNC entre les deux)
```

**Ce qui casse.** « Lis le compteur, ajoute 1, réécris-le » se fait en **trois temps**. Si deux peintres le font en même temps, ils lisent la même ancienne valeur : l'un des deux ajouts est **perdu**. KuC le voit et refuse.

**L'outil.** `ATOMIC_ADD` fait « lis, ajoute, réécris » **d'un seul geste, sans que personne puisse s'intercaler**. C'est un tourniquet : un seul peintre passe à la fois, aucun ajout n'est perdu.

```kuc
KERNEL compter_pairs(INT[] v, INT[] total, INT n)
    i = threadIdx
    IF i < n
        IF v[i] % 2 == 0
            ATOMIC_ADD total[0], 1
        END
    END
END

v = [3, 8, 6, 5, 2, 9, 4, 7]
total = [0]
LAUNCH compter_pairs <<<1, 8>>> (v, total, 8)
PRINT total
```

```text
[4]
```

Les nombres pairs sont 8, 6, 2 et 4 : le compte est bon. Les deux cousins : `ATOMIC_MAX` garde **la plus grande** valeur proposée, `ATOMIC_MIN` la plus petite.

```kuc
KERNEL plus_grand(INT[] v, INT[] m, INT n)
    i = threadIdx
    IF i < n
        ATOMIC_MAX m[0], v[i]
    END
END

v = [3, 8, 6, 5, 2, 9, 4, 7]
m = [0]
LAUNCH plus_grand <<<1, 8>>> (v, m, 8)
PRINT m
```

```text
[9]
```

**Quand l'utiliser ?** Dès que **plusieurs peintres doivent combiner leurs résultats dans la même case** : compter, additionner, garder un maximum ou un minimum, faire un histogramme.

## 2. Se passer des valeurs : `SHARED` (le tableau blanc) et `SYNC` (le feu rouge)

**Le problème.** Chaque peintre veut lire la valeur **de son voisin** (le peintre 0 lit celle du 1, le 1 celle du 2… le dernier celle du 0). Pour ça, les peintres posent d'abord leur valeur sur un **tableau blanc** commun (`SHARED`) puis lisent celle d'à côté.

<!-- erreur-voulue -->
```kuc
KERNEL decaler(INT[] a, INT[] b)
    SHARED INT t[4]
    t[threadIdx] = a[threadIdx]
    b[threadIdx] = t[(threadIdx + 1) % 4]
END

a = [10, 20, 30, 40]
b = ZEROS(4)
LAUNCH decaler <<<1, 4>>> (a, b)
PRINT b
```

```text
ERREUR : [ligne 3, col 5 | bloc 0, thread 1] course de donnees sur t[1] : lu par bloc 0, thread 0 / ecrit par bloc 0, thread 1 (aucun SYNC entre les deux)
```

**Ce qui casse.** Le peintre 0 lit la case 1 **avant que le peintre 1 ait fini de l'écrire**. Sur un vrai GPU, il lirait une valeur périmée, sans aucun message d'erreur.

**L'outil.** `SYNC` est un **feu rouge** : personne ne passe tant que **tous** les peintres du bloc ne sont pas arrivés. On le met **entre « j'écris sur le tableau blanc » et « je lis ce que les autres ont écrit »**.

```kuc
KERNEL decaler(INT[] a, INT[] b)
    SHARED INT t[4]
    t[threadIdx] = a[threadIdx]
    SYNC
    b[threadIdx] = t[(threadIdx + 1) % 4]
END

a = [10, 20, 30, 40]
b = ZEROS(4)
LAUNCH decaler <<<1, 4>>> (a, b)
PRINT b
```

```text
[20, 30, 40, 10]
```

**Règles à retenir.**
- Le tableau blanc `SHARED` est **propre à chaque équipe (bloc)** : une autre équipe ne le voit pas.
- `SYNC` concerne **tous** les peintres du bloc : ne le mets jamais dans un `IF` que seuls certains peintres traversent (KuC te le dit si tu le fais).
- Règle d'or : **écrire → SYNC → lire**.

**Quand l'utiliser ?** Quand les peintres **s'échangent des valeurs** à l'intérieur d'une équipe : sommes, décalages, tuiles de matrices (voir `exemples/tuile.kuc`).

## 3. Une somme sans tableau blanc : les warps

**Le problème.** Additionner 64 nombres. Avec ce que tu sais, il faut un tableau blanc, un `SYNC`, une boucle (étape 3 du premier tutoriel). Un GPU sait faire plus simple : ses peintres avancent par **groupes de 32**, les **warps**, et les peintres d'un même warp peuvent **s'additionner directement**.

**L'outil.** `WARP_SUM(x)` renvoie à **chaque peintre du warp** la somme des `x` de tous les peintres de ce warp. Pour savoir qui écrit le résultat : `laneIdx` (ma place dans mon warp, de 0 à 31) et `warpIdx` (le numéro de mon warp).

```kuc
KERNEL somme_par_warp(INT[] a, INT[] r)
    s = WARP_SUM(a[threadIdx])
    IF laneIdx == 0
        r[warpIdx] = s
    END
END

a = RANGE(1, 65)
r = ZEROS(2)
LAUNCH somme_par_warp <<<1, 64>>> (a, r)
PRINT r
```

```text
[528, 1552]
```

64 peintres = 2 warps. Le premier a additionné 1 à 32 (528), le second 33 à 64 (1552). Seul le peintre de place 0 de chaque warp écrit le résultat.

**Règle à retenir.** **Tous** les peintres d'un warp doivent passer par `WARP_SUM` (comme pour `SYNC`). Les autres fonctions de la famille : `WARP_MIN`, `WARP_MAX`, `WARP_ANY`, `WARP_ALL`, `WARP_BALLOT`, `WARP_SHFL*` (voir le [guide](GUIDE_KUC.md)).

**Quand l'utiliser ?** Pour une somme, un minimum, un maximum **sur 32 peintres**, sans tableau blanc.

## 4. Des grilles à deux dimensions : les images et les tableaux

**Le problème.** Une image ou une matrice a des **lignes et des colonnes**. Numéroter les peintres 0, 1, 2… oblige à calculer à la main la ligne et la colonne. Autant donner à chaque peintre **deux numéros** : `x` (la colonne) et `y` (la ligne).

**L'outil.** Dans `LAUNCH`, on écrit les tailles **entre parenthèses** : `<<<1, (4, 3)>>>` veut dire « 1 équipe de 4 peintres en largeur et 3 en hauteur ». Chaque peintre lit alors `threadIdx.x` et `threadIdx.y`. Un tableau est rangé **ligne par ligne** : la case de la colonne `x` et de la ligne `y` est la numéro `y * largeur + x`.

```kuc
KERNEL table(INT[] t, INT largeur)
    x = threadIdx.x
    y = threadIdx.y
    t[y * largeur + x] = (x + 1) * (y + 1)
END

t = ZEROS(12)
LAUNCH table <<<1, (4, 3)>>> (t, 4)
PRINT t
```

```text
[1, 2, 3, 4, 2, 4, 6, 8, 3, 6, 9, 12]
```

C'est la table de multiplication 4 × 3, rangée ligne par ligne.

**Plusieurs équipes en 2D.** Les équipes aussi ont deux numéros, `blockIdx.x` et `blockIdx.y`. Le numéro **global** d'un peintre se calcule comme en 1D, **une fois par direction** : `x = blockIdx.x * blockDim.x + threadIdx.x`, et pareil pour `y`.

```kuc
KERNEL numeros(INT[] t, INT largeur)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    t[y * largeur + x] = y * 10 + x
END

t = ZEROS(24)
LAUNCH numeros <<<(2, 2), (3, 2)>>> (t, 6)
PRINT t
```

```text
[0, 1, 2, 3, 4, 5, 10, 11, 12, 13, 14, 15, 20, 21, 22, 23, 24, 25, 30, 31, 32, 33, 34, 35]
```

4 équipes (2 × 2) de 6 peintres (3 × 2) = 24 peintres : une image de 6 colonnes sur 4 lignes. Et la **3D** marche pareil, avec un troisième nombre : `<<<1, (2, 2, 2)>>>`, puis `threadIdx.z` (voir « Grilles 2D et 3D » dans le [guide](GUIDE_KUC.md)).

## 5. Les types étroits : quand une valeur ne doit pas dépasser

**Le problème.** Un pixel d'image est un nombre de 0 à 255 (un octet). Que se passe-t-il si on ajoute 100 à un pixel qui vaut 200 ? Sur beaucoup de machines, le résultat « fait le tour » (200 + 100 = 44) **sans prévenir** : un pixel qui devrait être très clair devient presque noir.

**L'outil.** Le type `UINT8` (entier de 0 à 255). KuC **refuse** un dépassement et te dit où.

<!-- erreur-voulue -->
```kuc
KERNEL eclaircir(UINT8[] p, INT n)
    i = threadIdx
    IF i < n
        p[i] = p[i] + 100
    END
END

pixels = [10, 100, 200]
LAUNCH eclaircir <<<1, 3>>> (pixels, 3)
PRINT pixels
```

```text
ERREUR : [ligne 4, col 9 | bloc 0, thread 2] depassement : 300 ne tient pas dans un UINT8 (0 a 255)
```

**La correction** : plafonner avec `MIN` (et `MAX` pour ne pas descendre sous 0).

```kuc
KERNEL eclaircir(UINT8[] p, INT n)
    i = threadIdx
    IF i < n
        p[i] = MIN(255, p[i] + 100)
    END
END

pixels = [10, 100, 200]
LAUNCH eclaircir <<<1, 3>>> (pixels, 3)
PRINT pixels
```

```text
[110, 200, 255]
```

C'est exactement ce que fait le kernel `luminosite` de la bibliothèque `images` (voir la [bibliothèque](BIBLIOTHEQUE.md)).

## 6. Et maintenant ?

- [**La bibliothèque**](BIBLIOTHEQUE.md) : des dizaines de kernels et de fonctions déjà écrits, un exemple pour chaque module.
- [**Le glossaire**](GLOSSAIRE.md) : chaque mot de KuC en une page.
- [**Tutoriel 3**](TUTORIEL_3.md) : le son, les notes, la FFT (quelle fréquence contient ce son ?) ; [**tutoriel 4**](TUTORIEL_4.md) : images animées et vidéo ; [**tutoriel 5**](TUTORIEL_5.md) : les outils pour comprendre un programme (`--verifier`, `--pas-a-pas`, `--formater`, `--console`) ; [**tutoriel 6**](TUTORIEL_6.md) : les mathématiques (complexes, équations différentielles, racines, systèmes).
- Les exemples `python kuc.py --exemples` : `reduction.kuc`, `tuile.kuc`, `warps.kuc`, `photo.kuc` reprennent ces idées en plus grand.
