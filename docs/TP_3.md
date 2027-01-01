# TP 3 — Dessiner : un peintre par pixel

⏱ 35 minutes · **Tu auras à la fin :** quatre images (un dégradé, un disque, un damier, un anneau) dessinées par des milliers de threads, que tu pourras ouvrir dans ta galerie, **et** tu sauras exactement comment un peintre trouve sa place dans une image.

Ce TP est le plus important avant la vidéo : tout ce qui suit (TP 4 à 7) repose sur lui. Prends ton temps, relance les petits programmes, change les nombres.

## De la ligne à la grille (du TP 2 au TP 3)

Au TP 2, les peintres étaient rangés **en file** : un seul numéro suffisait pour savoir qui est qui, `i`. On dit que c'est la **dimension 1**. Une image n'est pas une file : elle a des **colonnes** et des **lignes**. Il faut donc **deux** numéros pour désigner un pixel, `x` (la colonne) et `y` (la ligne). On dit que c'est la **dimension 2**.

| | TP 2 : dimension 1 (une file) | TP 3 : dimension 2 (une grille) |
|---|---|---|
| Les peintres sont rangés | en file | en grille de lignes et de colonnes |
| Numéros d'un peintre | un seul : `i` | deux : `x` et `y` |
| Comment il les calcule | `i = blockIdx * blockDim + threadIdx` | `x = blockIdx.x * blockDim.x + threadIdx.x` et `y = blockIdx.y * blockDim.y + threadIdx.y` |
| Le `LAUNCH` | `<<<4, 256>>>` : 4 équipes de 256 | `<<<(8, 8), (16, 16)>>>` : une grille de 8 × 8 équipes, chacune de 16 × 16 peintres |
| La garde | `IF i < n` | `IF (x < larg) AND (y < haut)` |

Le `.x` et le `.y` désignent les **deux directions** : `.x` = vers la droite (le long des colonnes), `.y` = vers le bas (le long des lignes). Au TP 2, `blockIdx` tout seul voulait dire `blockIdx.x` : on n'avait qu'une direction.

> **À retenir :** les peintres sont rangés en grille, mais le **tableau**, lui, reste une simple file de cases numérotées 0, 1, 2, 3… Même pour une image. Il faut donc une formule qui transforme « colonne `x`, ligne `y` » en « numéro de case ». C'est l'objet de la section suivante.

## Une image, ligne après ligne

Voici le vocabulaire, une fois pour toutes :

- **colonne** : un trait vertical de pixels. Le numéro de colonne s'appelle `x`. Il vaut 0 tout à gauche et grandit **vers la droite**.
- **ligne** : un trait horizontal de pixels. Le numéro de ligne s'appelle `y`. Il vaut 0 tout en **haut** et grandit **vers le bas** (comme les lignes d'un texte).
- **`larg`** se lit **« largeur »** : le **nombre de colonnes** de l'image.
- **`haut`** se lit **« hauteur »** : le **nombre de lignes** de l'image.

(`larg` et `haut` sont de simples **noms de variables**, des abréviations pour écrire moins : tu pourrais les appeler `largeur` et `hauteur`, ou `L` et `H`. Dans tous les TP, `larg` et `haut` veulent dire cela.)

Une image de `larg = 6` colonnes et `haut = 3` lignes a 6 × 3 = 18 pixels. On les range **ligne après ligne** dans le tableau : d'abord toute la ligne 0, puis toute la ligne 1, puis la ligne 2. Voici le **numéro de case** de chaque pixel :

| | x = 0 | x = 1 | x = 2 | x = 3 | x = 4 | x = 5 |
|---|---|---|---|---|---|---|
| **y = 0** | 0 | 1 | 2 | 3 | 4 | 5 |
| **y = 1** | 6 | 7 | 8 | 9 | 10 | 11 |
| **y = 2** | 12 | 13 | 14 | 15 | **16** | 17 |

Pour trouver la case, on saute `y` lignes entières (chacune contient `larg` pixels), puis on avance de `x` pixels dans la ligne :

> **case = `y * larg + x`**

Vérification avec le pixel en gras (colonne 4, ligne 2) : on saute 2 lignes de 6 pixels = 12, puis on avance de 4 : `2 * 6 + 4 = 16`. ✔

Et **pour retrouver** la colonne et la ligne à partir d'un numéro de case, on fait l'inverse : la ligne est le **quotient** de la division par `larg`, la colonne est le **reste**.

- `y = case / larg`
- `x = case % larg`

```kuc
larg = 6
haut = 3
x = 4
y = 2
numero = y * larg + x
PRINT "colonne", x, "ligne", y, "-> case", numero
PRINT "retour : case", numero, "-> colonne", numero % larg, "ligne", numero / larg
```

```bash
python kuc.py tp3.kuc
```

```text
colonne 4 ligne 2 -> case 16
retour : case 16 -> colonne 4 ligne 2
```

## Étape 1 — Chaque peintre connaît sa place

On lance 8 × 4 peintres sur une image de 6 × 3 pixels. Chaque peintre calcule sa colonne `x` et sa ligne `y`, puis écrit dans **sa** case le nombre `10 * y + x`. Les dizaines donneront donc la ligne, et les unités la colonne.

```kuc
KERNEL place(INT[] img, INT larg, INT haut)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        img[y * larg + x] = 10 * y + x
    END
END

larg = 6
haut = 3
img = ZEROS(larg * haut)
LAUNCH place <<<(1, 1), (8, 4)>>> (img, larg, haut)

FOR y = 0 UNTIL haut
    PRINT img[y * larg], img[y * larg + 1], img[y * larg + 2], img[y * larg + 3], img[y * larg + 4], img[y * larg + 5]
END
```

```text
0 1 2 3 4 5
10 11 12 13 14 15
20 21 22 23 24 25
```

Lis le résultat comme l'image : la première ligne (`y = 0`) contient `0 1 2 3 4 5`, la deuxième (`y = 1`) contient `10 11 12 13 14 15`, la troisième `20 … 25`. Le pixel de la colonne 4 et de la ligne 2 contient `24` : « ligne 2, colonne 4 ». Chaque peintre a bien trouvé **sa** colonne et **sa** ligne.

Le `LAUNCH place <<<(1, 1), (8, 4)>>>` veut dire : une grille d'**une seule équipe** (1 × 1), faite de 8 peintres en largeur et 4 en hauteur. C'est 32 peintres pour 18 pixels : les 14 en trop sont arrêtés par la garde `IF (x < larg) AND (y < haut)`. Ils auraient sinon écrit **en dehors** de l'image (même erreur qu'au TP 2).

> **Un seul nombre pour la grille ?** `<<<1, (8, 4)>>>` veut dire exactement la même chose que `<<<(1, 1), (8, 4)>>>` : un nombre seul `n` est lu comme `(n, 1)`, donc `<<<4, 256>>>` = `<<<(4, 1), 256>>>`. La 2D vient ici du **bloc** `(8, 4)`, pas de la grille : `blockIdx.y` vaut alors toujours 0.

## Étape 2 — Les équipes en deux dimensions

Quand l'image est grande, on découpe les peintres en plusieurs équipes. Dans `<<<(2, 1), (4, 4)>>>` :

- le **premier** couple `(2, 1)` est la **grille des équipes** : 2 équipes en largeur, 1 en hauteur ;
- le **second** couple `(4, 4)` est la **taille d'une équipe** : 4 peintres en largeur, 4 en hauteur.

L'image fait donc 2 × 4 = 8 colonnes de peintres, et 1 × 4 = 4 lignes. Pour savoir quelle colonne `x` un peintre occupe, il compte : « mon équipe est la numéro `blockIdx.x`, chaque équipe fait `blockDim.x` colonnes, et dans mon équipe je suis le numéro `threadIdx.x` ». Exemple : équipe 1, peintre 3 de cette équipe → `x = 1 * 4 + 3 = 7`.

Pour le **voir**, chaque peintre écrit le numéro de **son équipe** (`blockIdx.x`) :

```kuc
KERNEL equipe(INT[] img, INT larg, INT haut)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        img[y * larg + x] = blockIdx.x
    END
END

larg = 8
haut = 4
img = ZEROS(larg * haut)
LAUNCH equipe <<<(2, 1), (4, 4)>>> (img, larg, haut)

FOR y = 0 UNTIL haut
    PRINT img[y * larg], img[y * larg + 1], img[y * larg + 2], img[y * larg + 3], img[y * larg + 4], img[y * larg + 5], img[y * larg + 6], img[y * larg + 7]
END
```

```text
0 0 0 0 1 1 1 1
0 0 0 0 1 1 1 1
0 0 0 0 1 1 1 1
0 0 0 0 1 1 1 1
```

Les quatre colonnes de gauche (`x` de 0 à 3) appartiennent à l'équipe 0, les quatre de droite (`x` de 4 à 7) à l'équipe 1. Le peintre de la colonne 7 est bien `1 * 4 + 3`.

**Règle pratique pour choisir la grille** : pour une image de `larg` colonnes et `haut` lignes, avec des équipes de 16 × 16, il faut au moins `larg / 16` équipes en largeur et `haut / 16` en hauteur, **arrondies vers le haut**. Pour 128 × 128 : `(8, 8)`. Pour 40 × 20 : `(3, 2)`. Pour 24 × 12 : `(2, 1)`. S'il y en a trop, la garde arrête les surplus.

## Étape 3 — Un dégradé, vu dans le terminal

Pour voir l'image sans quitter le terminal, on la transforme en **dessin avec des caractères** : le nombre 0 devient un espace, le nombre 9 devient `@`, et entre les deux les caractères ` .:-=+*#%@` qui noircissent de plus en plus. `CAR(texte, k)` donne le caractère numéro `k` d'un texte.

```kuc
KERNEL degrade(INT[] img, INT larg, INT haut)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        img[y * larg + x] = x * 9 / (larg - 1)
    END
END

larg = 24
haut = 12
img = ZEROS(larg * haut)
LAUNCH degrade <<<(2, 1), (16, 16)>>> (img, larg, haut)

rampe = " .:-=+*#%@"
FOR y = 0 UNTIL haut
    ligne = ""
    FOR x = 0 UNTIL larg
        ligne = ligne + CAR(rampe, img[y * larg + x])
    END
    PRINT ligne
END
```

```bash
python kuc.py tp3.kuc
```

```text
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
   ...::---==+++**###%%@
```

Le peintre de la colonne `x` écrit `x * 9 / (larg - 1)` : 0 tout à gauche (`x = 0`), 9 tout à droite (`x = larg - 1`). La garde a maintenant **deux** conditions (`AND`) : il y a 2 × 16 = 32 colonnes de peintres pour 24 colonnes de pixels, et 16 lignes de peintres pour 12 lignes de pixels ; ceux qui n'ont pas de pixel ne font rien.

## Étape 4 — Un disque

Un disque, c'est l'ensemble des points **à moins de `rayon` du centre**. Pas à pas :

1. **Le centre** est au milieu de l'image : colonne `cx = larg / 2`, ligne `cy = haut / 2`. Pour une image de 40 colonnes et 20 lignes, le centre est donc le pixel `(20, 10)`. Le programme ci-dessous l'affiche pour que tu le voies.
2. **L'écart** entre un pixel `(x, y)` et le centre : `dx = x - cx` (combien de colonnes d'écart) et `dy = y - cy` (combien de lignes d'écart). Un pixel au centre a `dx = 0` et `dy = 0`.
3. **La distance** est donnée par Pythagore : `distance² = dx² + dy²`. On évite la racine carrée en comparant le **carré** de la distance au carré du rayon : `dx * dx + dy * dy < rayon * rayon`.
4. **Le facteur 2.** Dans un terminal, un caractère est environ deux fois plus haut que large : sans correction, notre disque serait écrasé en ovale. On double donc l'écart vertical (`* 2`) pour qu'il paraisse rond. Pour une vraie image en pixels carrés (étape 5), on ne double pas.

```kuc
KERNEL disque(INT[] img, INT larg, INT haut, INT rayon)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        cx = larg / 2
        cy = haut / 2
        dx = x - cx
        dy = (y - cy) * 2
        IF dx * dx + dy * dy < rayon * rayon
            img[y * larg + x] = 9
        ELSE
            img[y * larg + x] = 0
        END
    END
END

larg = 40
haut = 20
PRINT "centre : colonne", larg / 2, ", ligne", haut / 2
img = ZEROS(larg * haut)
LAUNCH disque <<<(3, 2), (16, 16)>>> (img, larg, haut, 14)

rampe = " .:-=+*#%@"
FOR y = 0 UNTIL haut
    ligne = ""
    FOR x = 0 UNTIL larg
        ligne = ligne + CAR(rampe, img[y * larg + x])
    END
    PRINT ligne
END
```

```text
centre : colonne 20 , ligne 10




             @@@@@@@@@@@@@@@
           @@@@@@@@@@@@@@@@@@@
         @@@@@@@@@@@@@@@@@@@@@@@
        @@@@@@@@@@@@@@@@@@@@@@@@@
       @@@@@@@@@@@@@@@@@@@@@@@@@@@
       @@@@@@@@@@@@@@@@@@@@@@@@@@@
       @@@@@@@@@@@@@@@@@@@@@@@@@@@
       @@@@@@@@@@@@@@@@@@@@@@@@@@@
       @@@@@@@@@@@@@@@@@@@@@@@@@@@
        @@@@@@@@@@@@@@@@@@@@@@@@@
         @@@@@@@@@@@@@@@@@@@@@@@
           @@@@@@@@@@@@@@@@@@@
             @@@@@@@@@@@@@@@
```

Change le `14` (le rayon) et relance : le disque grossit ou rétrécit. Le centre, lui, ne bouge pas : il ne dépend que de `larg` et `haut`.

## Étape 5 — Une vraie image

Maintenant, une vraie image de 128 × 128 pixels, écrite dans un fichier PNG avec `ECRIRE_IMAGE(nom, pixels, largeur, hauteur)`. Les valeurs vont de 0 à 255. On adoucit le bord du disque avec un petit dégradé : le gris dépend de la distance au centre.

```kuc
KERNEL disque(INT[] img, INT larg, INT haut, INT rayon)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        cx = larg / 2
        cy = haut / 2
        dx = x - cx
        dy = y - cy
        d2 = dx * dx + dy * dy
        IF d2 < rayon * rayon
            img[y * larg + x] = 255 - d2 * 200 / (rayon * rayon)
        ELSE
            img[y * larg + x] = 0
        END
    END
END

larg = 128
haut = 128
img = ZEROS(larg * haut)
LAUNCH disque <<<(8, 8), (16, 16)>>> (img, larg, haut, 56)
ECRIRE_IMAGE("disque.png", img, larg, haut)
PRINT "image ecrite : disque.png", larg, "x", haut
```

```text
image ecrite : disque.png 128 x 128
```

Le centre est en `(64, 64)`, le rayon vaut 56 : le disque touche presque les bords. Ouvre `disque.png` dans la galerie de ton téléphone ou dans ton explorateur de fichiers : il est dans le dossier où tu as lancé le programme. Tu viens de dessiner 16 384 pixels « en même temps ».

## Étape 6 — Une galerie de motifs

Un seul kernel, plusieurs motifs : un réglage `mode` choisit lequel. On y ajoute une **racine carrée** (`SQRT`, qui demande des nombres « à virgule » : `FLOAT(...)`) pour un dégradé en couronnes, et le **reste de division** `%` pour un damier.

```kuc
KERNEL motif(INT[] img, INT larg, INT haut, INT mode)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        cx = larg / 2
        cy = haut / 2
        dx = x - cx
        dy = y - cy
        v = 0
        IF mode == 0
            v = x * 255 / (larg - 1)
        END
        IF mode == 1
            v = 255 * ((x / 16 + y / 16) % 2)
        END
        IF mode == 2
            d = SQRT(FLOAT(dx * dx + dy * dy))
            IF d > 30.0 AND d < 56.0
                v = 255
            END
        END
        IF mode == 3
            d = SQRT(FLOAT(dx * dx + dy * dy))
            v = MAX(0, 255 - INT(d * 4.0)) 
        END
        img[y * larg + x] = v
    END
END

larg = 128
haut = 128
img = ZEROS(larg * haut)
LAUNCH motif <<<(8, 8), (16, 16)>>> (img, larg, haut, 0)
ECRIRE_IMAGE("degrade.png", img, larg, haut)
LAUNCH motif <<<(8, 8), (16, 16)>>> (img, larg, haut, 1)
ECRIRE_IMAGE("damier.png", img, larg, haut)
LAUNCH motif <<<(8, 8), (16, 16)>>> (img, larg, haut, 2)
ECRIRE_IMAGE("anneau.png", img, larg, haut)
LAUNCH motif <<<(8, 8), (16, 16)>>> (img, larg, haut, 3)
ECRIRE_IMAGE("lueur.png", img, larg, haut)
PRINT "4 images ecrites : degrade.png, damier.png, anneau.png, lueur.png"
```

```text
4 images ecrites : degrade.png, damier.png, anneau.png, lueur.png
```

Le même tableau `img` est réutilisé quatre fois : chaque `LAUNCH` le réécrit entièrement. Ouvre les quatre fichiers.

## À toi de jouer

1. **Les rayures.** Écris un nouveau kernel qui dessine des rayures verticales de 8 pixels de large, alternativement noires et blanches.
2. **Ton initiale.** Dessine la lettre `L` en blanc sur fond noir, avec des rectangles : une barre verticale (colonnes 30 à 45, lignes 20 à 108) et une barre horizontale (colonnes 30 à 100, lignes 94 à 108). Elle te servira au TP 7 pour comprendre comment on écrit un titre.
3. **Le soleil.** Un disque jaune clair au centre (valeur 255), entouré d'un anneau plus sombre (valeur 120), sur un fond noir.

<details>
<summary>Corrigés</summary>

**1. Les rayures** 

```kuc
KERNEL rayures(INT[] img, INT larg, INT haut)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        img[y * larg + x] = 255 * ((x / 8) % 2)
    END
END

larg = 128
haut = 128
img = ZEROS(larg * haut)
LAUNCH rayures <<<(8, 8), (16, 16)>>> (img, larg, haut)
ECRIRE_IMAGE("rayures.png", img, larg, haut)
PRINT "rayures.png ecrite"
```

```text
rayures.png ecrite
```

**2. La lettre L**

```kuc
KERNEL lettre_l(INT[] img, INT larg, INT haut)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        v = 0
        IF (x >= 30) AND (x <= 45) AND (y >= 20) AND (y <= 108)
            v = 255
        END
        IF (x >= 30) AND (x <= 100) AND (y >= 94) AND (y <= 108)
            v = 255
        END
        img[y * larg + x] = v
    END
END

larg = 128
haut = 128
img = ZEROS(larg * haut)
LAUNCH lettre_l <<<(8, 8), (16, 16)>>> (img, larg, haut)
ECRIRE_IMAGE("lettre_l.png", img, larg, haut)
PRINT "lettre_l.png ecrite"
```

```text
lettre_l.png ecrite
```

**3. Le soleil**

```kuc
KERNEL soleil(INT[] img, INT larg, INT haut)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        cx = larg / 2
        cy = haut / 2
        dx = x - cx
        dy = y - cy
        d2 = dx * dx + dy * dy
        v = 0
        IF d2 < 60 * 60
            v = 120
        END
        IF d2 < 36 * 36
            v = 255
        END
        img[y * larg + x] = v
    END
END

larg = 128
haut = 128
img = ZEROS(larg * haut)
LAUNCH soleil <<<(8, 8), (16, 16)>>> (img, larg, haut)
ECRIRE_IMAGE("soleil.png", img, larg, haut)
PRINT "soleil.png ecrite"
```

```text
soleil.png ecrite
```

</details>

## Si ça ne marche pas

- **Une image toute noire ou toute blanche** : tu as oublié de lancer le kernel, ou la grille est trop petite pour couvrir l'image. Il faut au moins `larg / 16` colonnes d'équipes et `haut / 16` lignes (arrondies vers le haut).
- **`acces hors limites`** : il manque la garde `IF (x < larg) AND (y < haut)`.
- **Une image décalée ou en diagonale** : vérifie la formule de la case, `y * larg + x`. Le **y** se multiplie par la **largeur**.
- **`ECRIRE_IMAGE ne s'utilise que dans le programme principal`** : les fichiers s'écrivent depuis le programme principal, jamais depuis un kernel. Le kernel calcule, c'est le programme principal qui écrit.

## Ce que tu as appris

La différence entre la dimension 1 (une file, un numéro `i`) et la dimension 2 (une grille, deux numéros `x` et `y`) ; ce que sont une colonne, une ligne, `larg` (largeur) et `haut` (hauteur) ; la case d'un pixel `y * larg + x` et son inverse (`x = case % larg`, `y = case / larg`) ; le centre d'une image `(larg / 2, haut / 2)` ; les grilles à deux dimensions (`threadIdx.x`, `threadIdx.y`, `blockIdx.x`, `blockIdx.y`, `blockDim.x`, `blockDim.y`), les distances et les disques, `CAR`, `SQRT`, `MAX`, `INT()` et `FLOAT()`, `ECRIRE_IMAGE`.

➡ **Suite :** [TP 4 — Faire bouger](TP_4.md) : une image, c'est bien ; trente images par seconde, c'est une vidéo.
