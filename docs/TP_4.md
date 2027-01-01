# TP 4 — Faire bouger : ma première vidéo

⏱ 25 minutes · **Tu auras à la fin :** un fichier `balle.avi` de deux secondes où une balle rebondit, écrit entièrement par ton programme KuC.

## L'idée

Une **vidéo**, c'est une suite d'images montrées assez vite (10, 20, 30 par seconde) pour que l'œil voie du mouvement. Tu sais déjà fabriquer **une** image (TP 3). Il suffit d'en fabriquer **plusieurs**, en changeant un peu quelque chose à chaque fois (la position d'une balle, par exemple), et de les ranger dans un fichier vidéo.

KuC a trois instructions pour ça, à utiliser **dans le programme principal** (pas dans un kernel) :

| Instruction | Ce qu'elle fait |
|---|---|
| `OUVRIR_VIDEO("film.avi", largeur, hauteur, images_par_seconde, canaux)` | ouvre un fichier vidéo. `canaux` vaut `1` (gris) ou `3` (couleur : tu verras ça au TP 5) |
| `AJOUTER_IMAGE(tableau)` | ajoute **une image** à la vidéo ; elle est écrite tout de suite sur le disque, donc la mémoire ne grossit pas |
| `FERMER_VIDEO()` | termine le fichier (et rend le nombre d'images) |

## Étape 1 — Une barre qui avance

(Rappel du TP 3 : `larg` = largeur = nombre de colonnes, `haut` = hauteur = nombre de lignes, la case du pixel `(x, y)` est `y * larg + x`.)

On commence par le plus simple : un fond gris foncé et une barre blanche de 4 pixels qui avance d'une colonne à chaque image.

```kuc
KERNEL barre(INT[] img, INT larg, INT haut, INT pos)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        v = 40
        IF (x >= pos) AND (x < pos + 4)
            v = 255
        END
        img[y * larg + x] = v
    END
END

larg = 64
haut = 48
img = ZEROS(larg * haut)
OUVRIR_VIDEO("barre.avi", larg, haut, 10, 1)
FOR im = 0 UNTIL 40
    LAUNCH barre <<<(4, 3), (16, 16)>>> (img, larg, haut, im)
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images ecrites dans barre.avi"
```

```bash
python kuc.py tp4.kuc
```

```text
40 images ecrites dans barre.avi
```

**Le kernel `barre`, ligne par ligne** (c'est lui qui peint une image ; tu connais déjà le début, TP 3) :

| Ligne | Ce qu'elle fait |
|---|---|
| `x = …` et `y = …` | ma colonne et ma ligne (comme au TP 3) |
| `IF (x < larg) AND (y < haut)` | les peintres en trop ne font rien |
| `v = 40` | `v` est **la couleur de mon pixel** (une variable à moi, que j'invente : je l'aurais appelée `couleur`). On part de 40, un gris très sombre (0 = noir, 255 = blanc) : c'est le **fond**, ce que tout le monde aura s'il n'est pas dans la barre |
| `IF (x >= pos) AND (x < pos + 4)` | suis-je dans la barre ? Elle commence à la colonne `pos` et fait **4 colonnes** de large |
| `v = 255` | si oui, je deviens **blanc** : je remplace le 40 |
| `img[y * larg + x] = v` | j'écris ma couleur dans ma case de l'image |

`pos` est un paramètre du kernel : dans la boucle on lui donne `im`, le numéro de l'image (0, 1, 2…). La barre avance donc d'une colonne à chaque image. **À toi :** change `v = 40` en `v = 0` (fond noir) ou en `v = 120` (fond gris clair), et `pos + 4` en `pos + 10` (barre plus large).

Tout est là : on **ouvre**, on **répète** « calculer une image, l'ajouter », on **ferme**. Les 40 images à 10 par seconde font 4 secondes de vidéo. Ouvre `barre.avi` avec ton lecteur (VLC, MX Player, ou la galerie du téléphone).

> **Quel lecteur ?** Si la bibliothèque d'images **PIL** (Pillow) est installée sur ton appareil, KuC compresse les images en JPEG et n'importe quel lecteur ouvre le fichier. Sans PIL, les images sont enregistrées brutes (le fichier est plus lourd) et seuls certains lecteurs, comme VLC, les lisent.

## Étape 2 — Une balle qui rebondit

Le kernel dessine un disque de centre `(bx, by)` : on connaît déjà (TP 3). On le rend plus joli avec un petit dégradé, et on calcule la position à chaque image, dans le programme principal, avec `sin_f` (le sinus, du module `maths`). `ABS(sin_f(…))` fait des « bosses » qui reviennent toujours à zéro : exactement un rebond.

```kuc
IMPORT maths

KERNEL balle(INT[] img, INT larg, INT haut, INT bx, INT by, INT r)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        dx = x - bx
        dy = y - by
        d2 = dx * dx + dy * dy
        v = 30
        IF d2 < r * r
            v = 255 - d2 * 150 / (r * r)
        END
        img[y * larg + x] = v
    END
END

larg = 64
haut = 48
rayon = 6
img = ZEROS(larg * haut)
OUVRIR_VIDEO("balle.avi", larg, haut, 15, 1)
FOR im = 0 UNTIL 30
    bx = 8 + im * 2
    hauteur = ABS(sin_f(FLOAT(im) * 0.21))
    by = haut - rayon - 2 - INT(30.0 * hauteur)
    LAUNCH balle <<<(4, 3), (16, 16)>>> (img, larg, haut, bx, by, rayon)
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images,", n / 15, "secondes : balle.avi"
```

```text
30 images, 2 secondes : balle.avi
```

**Le kernel `balle`, ligne par ligne :**

| Ligne | Ce qu'elle fait |
|---|---|
| `dx = x - bx` et `dy = y - by` | de combien je suis décalé, en colonnes et en lignes, par rapport au **centre** de la balle `(bx, by)` |
| `d2 = dx * dx + dy * dy` | ma **distance au centre, au carré** (Pythagore, sans racine carrée : on compare des carrés, c'est plus simple) |
| `v = 30` | la couleur de **fond** : gris très sombre (un peu plus noir que dans l'étape 1, pour que la balle ressorte) |
| `IF d2 < r * r` | suis-je **dans** la balle ? Oui si ma distance est plus petite que le rayon `r` (on compare les carrés des deux) |
| `v = 255 - d2 * 150 / (r * r)` | oui : je suis clair. Au centre (`d2 = 0`) je vaux 255, blanc ; au bord (`d2` presque `r * r`) je vaux environ 105 : la balle est **plus claire au milieu**, comme une boule éclairée |

La balle avance de 2 pixels par image vers la droite (`bx = 8 + im * 2`) et monte et descend avec `ABS(sin_f(...))` : `by` est le centre de la balle, `haut - rayon - 2` est le sol.

## Étape 3 — Une traînée

Pour laisser une **traînée**, on n'efface plus l'image entière avant de redessiner : on **l'assombrit un peu** (on garde 85 % de ce qu'il y avait), puis on dessine la balle par-dessus, avec la valeur la plus claire entre l'ancien pixel et la balle (`MAX`).

```kuc
IMPORT maths

KERNEL balle(INT[] img, INT larg, INT haut, INT bx, INT by, INT r)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        dx = x - bx
        dy = y - by
        d2 = dx * dx + dy * dy
        v = img[y * larg + x] * 85 / 100
        IF d2 < r * r
            v = MAX(v, 255 - d2 * 150 / (r * r))
        END
        img[y * larg + x] = v
    END
END

larg = 64
haut = 48
rayon = 6
img = ZEROS(larg * haut)
OUVRIR_VIDEO("traine.avi", larg, haut, 15, 1)
FOR im = 0 UNTIL 45
    bx = 8 + im
    hauteur = ABS(sin_f(FLOAT(im) * 0.14))
    by = haut - rayon - 2 - INT(30.0 * hauteur)
    LAUNCH balle <<<(4, 3), (16, 16)>>> (img, larg, haut, bx, by, rayon)
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images dans traine.avi"
```

```text
45 images dans traine.avi
```

**Ce qui change par rapport à l'étape 2** : `v = 30` devient `v = img[y * larg + x] * 85 / 100` : au lieu de repartir d'un fond sombre, mon pixel **reprend sa couleur de l'image précédente** (le tableau `img` n'est plus remis à zéro), multipliée par 85 / 100, donc un peu moins claire : c'est ce qui fait une traînée qui s'éteint en quelques images. Et dans la balle, `MAX(v, …)` garde la plus claire des deux valeurs : la traînée ou la balle.


Ici, le kernel **lit** l'ancien pixel (`img[y * larg + x]`) avant d'y **écrire** le nouveau : c'est permis, car chaque peintre ne touche qu'**à sa propre case**.

## À toi de jouer

1. **Deux balles.** Une deuxième balle qui part de la droite et va vers la gauche, plus petite, avec un autre rythme de rebond.
2. **Plus vite, plus lent.** Que se passe-t-il si tu passes `15` à `30` images par seconde sans changer le nombre d'images ? Et si tu changes le `0.21` en `0.4` ?
3. **Un rebond sur les murs.** La balle ne sort plus de l'image : elle va de gauche à droite, puis revient. Astuce : calcule `p = (im * 2) % 112`, puis, si `p > 56`, remplace `p` par `112 - p`.

<details>
<summary>Corrigés</summary>

**1. Deux balles** (le kernel dessine les deux disques)

```kuc
IMPORT maths

KERNEL balles(INT[] img, INT larg, INT haut, INT ax, INT ay, INT ra, INT bx, INT by, INT rb)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        v = 30
        d2 = (x - ax) * (x - ax) + (y - ay) * (y - ay)
        IF d2 < ra * ra
            v = 255 - d2 * 150 / (ra * ra)
        END
        e2 = (x - bx) * (x - bx) + (y - by) * (y - by)
        IF e2 < rb * rb
            v = MAX(v, 200 - e2 * 100 / (rb * rb))
        END
        img[y * larg + x] = v
    END
END

larg = 64
haut = 48
img = ZEROS(larg * haut)
OUVRIR_VIDEO("deux_balles.avi", larg, haut, 15, 1)
FOR im = 0 UNTIL 45
    ax = 8 + im
    ay = haut - 8 - INT(30.0 * ABS(sin_f(FLOAT(im) * 0.14)))
    bx = 56 - im
    by = haut - 5 - INT(20.0 * ABS(sin_f(FLOAT(im) * 0.3)))
    LAUNCH balles <<<(4, 3), (16, 16)>>> (img, larg, haut, ax, ay, 6, bx, by, 3)
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images dans deux_balles.avi"
```

```text
45 images dans deux_balles.avi
```

**3. Un rebond sur les murs**

```kuc
KERNEL balle(INT[] img, INT larg, INT haut, INT bx, INT by, INT r)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        dx = x - bx
        dy = y - by
        d2 = dx * dx + dy * dy
        v = 30
        IF d2 < r * r
            v = 255 - d2 * 150 / (r * r)
        END
        img[y * larg + x] = v
    END
END

larg = 64
haut = 48
img = ZEROS(larg * haut)
OUVRIR_VIDEO("murs.avi", larg, haut, 15, 1)
FOR im = 0 UNTIL 60
    p = (im * 2) % 112
    IF p > 56
        p = 112 - p
    END
    LAUNCH balle <<<(4, 3), (16, 16)>>> (img, larg, haut, 4 + p, 24, 4)
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images dans murs.avi"
```

```text
60 images dans murs.avi
```

</details>

## Si ça ne marche pas

- **`OUVRIR_VIDEO : une video est deja ouverte`** : tu as oublié `FERMER_VIDEO()` avant d'en ouvrir une autre (une seule vidéo à la fois). Si tu l'oublies à la fin du programme, KuC termine la vidéo pour toi et te prévient.
- **`le nom doit finir par .avi`** : KuC écrit des fichiers **AVI**. (Pas de MP4 : il demanderait un programme de compression à installer.)
- **`AJOUTER_IMAGE : … il en faut …`** : le tableau n'a pas la bonne taille : il lui faut `largeur × hauteur × canaux` nombres. Pour une image en gris, `ZEROS(larg * haut)`.
- **La vidéo s'ouvre mais reste noire** : le kernel n'a pas écrit les pixels (grille trop petite, ou garde trop stricte). Le TP 3 explique comment compter les équipes.
- **`OUVRIR_VIDEO ne s'utilise que dans le programme principal`** : on ne peut pas ouvrir une vidéo depuis un kernel ; le kernel dessine, le programme principal ajoute.

## Ce que tu as appris

`OUVRIR_VIDEO`, `AJOUTER_IMAGE`, `FERMER_VIDEO`, la boucle « calculer une image, l'ajouter », `IMPORT maths` et `sin_f`, la traînée (assombrir puis redessiner), et le fait qu'**un kernel peut lire puis écrire sa propre case**.

➡ **Suite :** [TP 5 — La couleur](TP_5.md).
