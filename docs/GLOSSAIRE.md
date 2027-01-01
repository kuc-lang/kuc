# Glossaire de KuC (pour les débutants)

Chaque mot de KuC, expliqué comme si tu n'avais jamais programmé. L'image qui revient partout : **des peintres qui peignent des murs en même temps** (voir le [tutoriel](TUTORIEL.md)). Chaque extrait `kuc` de cette page est un programme complet que tu peux copier dans un fichier et lancer avec `python kuc.py fichier.kuc`.

## Les acteurs

### GPU et CPU
Le **CPU** est un peintre rapide mais seul ; le **GPU** est une foule de peintres qui travaillent tous en même temps. KuC tourne dans un **émulateur** (qui simule les peintres, lentement mais sûrement), en **C** (plus rapide) ou sur un vrai GPU via **OpenCL**.

### KERNEL (la consigne des peintres)
Un `KERNEL` est un programme que **tous les threads exécutent en parallèle**. Chaque peintre fait la même chose, mais sur une case différente.

```kuc
KERNEL salut()
    PRINT threadIdx
END

LAUNCH salut <<<1, 4>>> ()
```

```text
[LAUNCH salut] 1 bloc(s) x 4 thread(s) = 4 threads
  [bloc 0, thread 0] 0
  [bloc 0, thread 1] 1
  [bloc 0, thread 2] 2
  [bloc 0, thread 3] 3
```

### FUNC (la recette)
Une `FUNC` est une petite **fonction** : elle prend des ingrédients (les paramètres) et rend un résultat avec `RETURN`. On peut l'appeler depuis le programme principal **et** depuis un KERNEL.

```kuc
FUNC INT carre(INT x)
    RETURN x * x
END

PRINT carre(5)
```

```text
25
```

### LAUNCH (donner l'ordre)
`LAUNCH nom <<<nombre_d_équipes, peintres_par_équipe>>> (arguments)` lance un kernel. Ici : 2 équipes de 3 peintres, donc 6 threads en tout.
Depuis la 2.33, un `LAUNCH` peut se trouver dans un `FOR`, un `WHILE` ou un `IF` du programme principal (pour répéter un kernel N fois). L'en-tête `[LAUNCH nom]` n'est écrit qu'une fois, puis une ligne finale donne le nombre de lancements. Dans un `KERNEL` ou une `FUNC`, c'est interdit.

```kuc
KERNEL k()
    PRINT blockIdx
END

LAUNCH k <<<2, 3>>> ()
```

```text
[LAUNCH k] 2 bloc(s) x 3 thread(s) = 6 threads
  [bloc 0, thread 0] 0
  [bloc 0, thread 1] 0
  [bloc 0, thread 2] 0
  [bloc 1, thread 0] 1
  [bloc 1, thread 1] 1
  [bloc 1, thread 2] 1
```

### thread, bloc, grille
- Un **thread** est un peintre.
- Un **bloc** est une équipe de threads (ils peuvent partager un tableau blanc).
- La **grille** est l'ensemble des blocs d'un `LAUNCH`.

## Les numéros

| Mot | Sens |
|---|---|
| `threadIdx` | numéro du thread **dans son bloc** (0, 1, 2…) |
| `blockIdx` | numéro du bloc (0, 1, 2…) |
| `blockDim` | nombre de threads par bloc |
| `gridDim` | nombre de blocs |

Pour que chaque peintre ait un mur à lui, on calcule souvent un numéro unique :

```kuc
KERNEL numeros(INT[] sortie)
    i = blockIdx * blockDim + threadIdx
    sortie[i] = i * i
END

s = ZEROS(6)
LAUNCH numeros <<<2, 3>>> (s)
PRINT s
```

```text
[0, 1, 4, 9, 16, 25]
```

Les grilles peuvent aussi être **2D ou 3D** : chaque peintre a alors `threadIdx.x`, `threadIdx.y` (et `.z`), chaque équipe `blockIdx.x`, `blockIdx.y`. Pratique pour les images et les matrices. Explication pas à pas : [tutoriel 2](TUTORIEL_2.md) (étape 4) ; description complète : section « Les grilles 2D et 3D » du [guide](GUIDE_KUC.md).

> **Les retraits sont libres.** KuC ignore les espaces au début des lignes : ce sont les `END` qui ferment les blocs. On indente de 4 espaces pour la lisibilité seulement.

## La mémoire et la synchronisation

### SHARED (le tableau blanc de l'équipe)
Un tableau que **les threads d'un même bloc** peuvent lire et écrire. Les autres blocs ne le voient pas.

**Pour quoi faire ?** Pour que les peintres d'une équipe **s'échangent des valeurs** (sommes, décalages, morceaux de matrices). Un problème concret, avec ce qui casse sans lui : [tutoriel 2](TUTORIEL_2.md), étape 2.

### LOCAL (le carnet de chaque peintre)
Un **petit tableau privé** : chaque thread a le sien, que les autres ne voient jamais, rempli de zéros au départ. Il se déclare au début du kernel, avec une taille constante de 1 à 64 : `LOCAL INT v[4]`. Chaque accès `v[i]` est **vérifié** contre la taille. **Pour quoi faire ?** Garder quelques valeurs de travail (les voisins d'une fourmi, une petite liste à trier) sans réserver un grand tableau global. **Limite :** un kernel qui a un `LOCAL` accepte au plus 256 threads par bloc (fais plusieurs blocs).

```kuc
KERNEL somme_ponderee(INT[] sortie)
    LOCAL INT v[3]
    i = threadIdx
    v[0] = i
    v[1] = i * 10
    v[2] = i * 100
    sortie[i] = v[0] + v[1] + v[2]
END

sortie = ZEROS(4)
LAUNCH somme_ponderee <<<1, 4>>> (sortie)
PRINT sortie
```

```text
[0, 111, 222, 333]
```

### SYNC (le feu rouge)
Tous les threads du bloc s'arrêtent et attendent que les autres soient arrivés. **Obligatoire** entre « j'écris sur le tableau blanc » et « je lis ce que les autres ont écrit » (règle d'or : **écrire → SYNC → lire**). Sans lui, KuC détecte la course ; sur un vrai GPU, tu lirais une valeur périmée sans aucun message. Voir le [tutoriel 2](TUTORIEL_2.md), étape 2.

```kuc
KERNEL somme(INT[] a, INT[] r)
    SHARED INT partiel[4]
    partiel[threadIdx] = a[threadIdx]
    SYNC
    IF threadIdx == 0
        r[0] = partiel[0] + partiel[1] + partiel[2] + partiel[3]
    END
END

a = [1, 2, 3, 4]
r = ZEROS(1)
LAUNCH somme <<<1, 4>>> (a, r)
PRINT r[0]
```

```text
10
```

### ATOMIC_ADD (le tourniquet)
Ajoute une valeur à une case **sans bousculade** : une seule personne passe à la fois, donc deux peintres qui ajoutent en même temps ne s'écrasent pas. Sans lui, « lis, ajoute 1, réécris » se fait en trois temps et des ajouts se perdent. Ses cousins : `ATOMIC_MIN` et `ATOMIC_MAX` gardent la plus petite / la plus grande valeur proposée. **Pour quoi faire ?** Compter, additionner, garder un maximum, faire un histogramme : [tutoriel 2](TUTORIEL_2.md), étape 1.

```kuc
KERNEL compter(INT[] compte)
    ATOMIC_ADD compte[0], 1
END

c = [0]
LAUNCH compter <<<1, 8>>> (c)
PRINT c
```

```text
[LAUNCH compter] 1 bloc(s) x 8 thread(s) = 8 threads
[8]
```

### course de données
Deux threads écrivent dans la **même case** sans `SYNC` ni `ATOMIC_*` entre eux : le résultat dépend de qui passe en dernier. C'est un bug. L'émulateur de KuC le **détecte** et affiche une erreur (voir l'étape 4 du [tutoriel](TUTORIEL.md)).

## Les warps (équipes de 32)

Sur un GPU, les threads avancent par groupes de **32** : les **warps**. Les threads d'un warp peuvent se parler directement, **sans tableau blanc ni `SYNC`**. **Pour quoi faire ?** Une somme, un minimum ou un maximum sur 32 peintres en une seule instruction : [tutoriel 2](TUTORIEL_2.md), étape 3. Règle : tous les peintres du warp doivent passer par l'instruction.

| Mot | Sens |
|---|---|
| `warpSize` | 32 |
| `laneIdx` | place du thread dans son warp (0 à 31) |
| `warpIdx` | numéro du warp dans le bloc |
| `WARP_SUM(x)` | somme des `x` de tous les threads du warp |

```kuc
KERNEL somme_warp(INT[] a, INT[] r)
    s = WARP_SUM(a[threadIdx])
    IF laneIdx == 0
        r[warpIdx] = s
    END
END

a = RANGE(0, 32)
r = ZEROS(1)
LAUNCH somme_warp <<<1, 32>>> (a, r)
PRINT r
```

```text
[LAUNCH somme_warp] 1 bloc(s) x 32 thread(s) = 32 threads
[496]
```

## Les types de nombres

| Type | Sens |
|---|---|
| `INT` | entier (1, 2, -5, 42) |
| `FLOAT` | nombre à virgule, en double précision (3.14) |
| `FLOAT32` | nombre à virgule en simple précision (plus léger, pour les GPU sans 64 bits) |
| `INT32` | entier sur 32 bits |
| `UINT8` | entier de 0 à 255 (un pixel d'image) |

Un tableau se déclare avec `[]` : `INT[] a`, `FLOAT[] x`, `UINT8[] pixels`.

## Les instructions de base

### PRINT, ZEROS, RANGE
`PRINT` affiche une valeur, ou plusieurs séparées par des virgules et des textes entre guillemets : `PRINT "total :", x`. `ZEROS(n)` crée un tableau de `n` zéros. `RANGE(a, b)` crée le tableau `a, a+1, …, b-1`.

```kuc
PRINT 42
PRINT [1, 2, 3]
PRINT ZEROS(4)
PRINT RANGE(1, 5)
```

```text
42
[1, 2, 3]
[0, 0, 0, 0]
[1, 2, 3, 4]
```

### IF / ELSE (si / sinon)

```kuc
x = 5
IF x > 3
    PRINT 1
ELSE
    PRINT 0
END
```

```text
1
```

### WHILE (tant que)

```kuc
i = 0
WHILE i < 3
    PRINT i
    i = i + 1
END
```

```text
0
1
2
```

### ELSE IF (sinon si)
Plusieurs cas à la suite, avec **un seul `END`**. Écris `ELSE IF` sur la même ligne.

```kuc
note = 14
IF note >= 16
    PRINT "très bien"
ELSE IF note >= 12
    PRINT "bien"
ELSE
    PRINT "à revoir"
END
```

```text
bien
```

### FOR (pour chaque valeur de … à …)
`FOR i = début UNTIL fin` compte de `début` à `fin - 1` : **`fin` est exclue**, comme dans `ZEROS(n)`. C'est un `WHILE` déjà écrit.

```kuc
FOR i = 1 UNTIL 4
    PRINT i * i
END
```

```text
1
4
9
```

Un `FOR` **ne descend jamais** : `FOR i = 10 UNTIL 0` ne ferait aucun tour. Quand les deux bornes sont écrites en nombres, KuC le refuse avec un message qui donne la solution : pour descendre, écris `FOR i = 0 UNTIL 10` et utilise `9 - i`.

### COPIE (un vrai double d'un tableau)
`b = a` ne copie pas un tableau : `a` et `b` sont alors **le même** tableau, et changer `b[0]` change aussi `a[0]`. Pour un vrai double, écris `c = COPIE(a)`.

```kuc
a = [1, 2, 3]
b = a
c = COPIE(a)
b[0] = 99
PRINT a
PRINT c
```

```text
[99, 2, 3]
[1, 2, 3]
```

### Répéter un texte (`"=" * 20`)
Un texte multiplié par un nombre se répète. Pratique pour tracer un trait. (Un tableau, lui, n'est pas répété : `[0] * 3` donne une erreur claire.)

```kuc
PRINT "=" * 10
PRINT "ab" * 3
```

```text
==========
ababab
```

### Nombres et bits (`0xFF`, `0b101`, `1e-9`, `&`, `|`, `^`, `~`, `<<`, `>>`)
`0xFF` est 255 écrit en hexadécimal, `0b101` est 5 écrit en binaire, `1e-9` est 0,000000001. Les opérateurs **bit à bit** travaillent sur les `0` et les `1` d'un entier : `&` garde les bits communs, `|` garde les bits d'un des deux, `^` ceux qui diffèrent, `~` inverse tout, `x << n` décale de `n` bits vers la gauche (multiplie par 2 à la puissance `n`), `x >> n` vers la droite. Seulement sur des `INT`.

```kuc
PRINT 0xFF & 0b1010
PRINT 5 | 2, 5 ^ 1, ~5
PRINT 1 << 4, 100 >> 2
PRINT 1e-3 * 1000
```

```text
10
7 4 -6
16 25
1.0
```

### END
`END` ferme un bloc : `KERNEL`, `FUNC`, `IF` (avec tous ses `ELSE IF`), `WHILE`, `FOR`. C'est l'équivalent des accolades `}` du C.

### IMPORT (la boîte à outils)
Charge des kernels et des fonctions déjà écrits : `vecteurs`, `matrices`, `reductions`, `statistiques`, `tableaux`, `tri`, `cumuls`, `images`, `histogrammes`, `maths`, `aleatoire`, `fourier`, `sons`, `video`, `complexes`, `equadiff`, `calcul`, `polynomes`, `algebre`. La liste complète, avec les types : `python kuc.py --bibliotheque`. **Le mode d'emploi de chaque module, avec un exemple chacun : [BIBLIOTHEQUE.md](BIBLIOTHEQUE.md).**

```kuc
IMPORT vecteurs

a = [1, 2, 3]
b = [4, 5, 6]
c = ZEROS(3)
LAUNCH add_i <<<1, 3>>> (a, b, c, 3)
PRINT c
```

```text
[LAUNCH add_i] 1 bloc(s) x 3 thread(s) = 3 threads
[5, 7, 9]
```

## Les mots plus récents

### COMPLEX (les nombres à deux parties)
Un nombre complexe s'écrit avec **deux** nombres : sa partie réelle et sa partie imaginaire. Dans un kernel, `COMPLEX(a, b)` en fabrique un, et on peut les additionner, multiplier… avec `+ - * /`. Une liste `COMPLEX[]` range les paires l'une derrière l'autre : `[réel0, imaginaire0, réel1, imaginaire1…]`, donc 2 cases par nombre. `ABS(z)` donne la distance de `z` à zéro. Ici, `3 + 4i` multiplié par lui-même puis mesuré, et `1 + 1i` de même :

```kuc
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
```

```text
[25.0, 2.0]
```

`(3 + 4i)²` a pour distance au zéro 25, et `(1 + i)²` en a 2. Un exemple complet : la fractale du [TP 7](TP_7.md).

### OUVRIR_VIDEO, AJOUTER_IMAGE, FERMER_VIDEO (écrire une vidéo)
Une vidéo est une suite d'images. `OUVRIR_VIDEO("film.avi", largeur, hauteur, images_par_seconde, canaux)` ouvre le fichier, `AJOUTER_IMAGE(tableau)` y range une image, `FERMER_VIDEO()` le termine et rend le nombre d'images. Voir les [TP 4 à 7](TP.md).

```kuc
img = ZEROS(8 * 8)
OUVRIR_VIDEO("petit.avi", 8, 8, 10, 1)
FOR k = 0 UNTIL 5
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images"
```

```text
5 images
```

### LIRE_SON, ECRIRE_SON, TAUX_SON (les fichiers de son)
`ECRIRE_SON("a.wav", son, taux)` écrit un son (une liste de nombres de -1.0 à 1.0) dans un fichier WAV ; `LIRE_SON("a.wav")` le relit ; `TAUX_SON("a.wav")` dit combien d'échantillons par seconde. Voir le [TP 6](TP_6.md).

### TOUCHE, DOIGT (le clavier et le doigt)
`TOUCHE()` rend le code de la touche appuyée (0 s'il n'y en a pas) ; `DOIGT()` dit si un doigt touche l'écran, `DOIGT_X()` et `DOIGT_Y()` où. Pour les programmes interactifs, comme les jeux : voir le [guide](GUIDE_KUC.md).

## Récapitulatif

| Mot | Rôle | Image |
|---|---|---|
| `KERNEL` | programme exécuté par tous les threads | la consigne des peintres |
| `FUNC` | fonction réutilisable | la recette |
| `LAUNCH` | lance un kernel | donner l'ordre |
| `threadIdx`, `blockIdx` | numéros du thread et du bloc | le numéro du peintre et de l'équipe |
| `SHARED` | mémoire partagée du bloc | le tableau blanc |
| `SYNC` | barrière | le feu rouge |
| `ATOMIC_ADD` | addition sans conflit | le tourniquet |
| `WARP_SUM` | somme sur 32 threads | l'équipe de 32 qui se parle |
| `IMPORT` | charge la bibliothèque | la boîte à outils |

### SLEEP et EFFACER (attendre, effacer l'écran)
`SLEEP(0.5)` fait une pause d'une demi-seconde (de 0 à 60 secondes). `EFFACER()` efface l'écran du terminal. Ensemble, ils permettent d'animer : on dessine une image, on fait `SLEEP`, on fait `EFFACER`, on redessine. Ils ne s'écrivent que dans le programme principal, jamais dans un `KERNEL` ni une `FUNC`.
