# TP 5 — La couleur

⏱ 25 minutes · **Tu auras à la fin :** une vidéo en couleurs (`plasma.avi`) avec un fondu enchaîné entre deux images, et tu sauras fabriquer n'importe quelle couleur avec trois nombres.

## L'idée

Jusqu'ici, un pixel était **un** nombre (0 = noir, 255 = blanc). En couleur, un pixel est **trois** nombres : la quantité de **rouge**, de **vert** et de **bleu** (de 0 à 255 chacune). Quelques exemples :

| Rouge | Vert | Bleu | Couleur |
|---|---|---|---|
| 255 | 0 | 0 | rouge |
| 255 | 255 | 0 | jaune |
| 0 | 150 | 0 | vert |
| 0 | 0 | 0 | noir |
| 255 | 255 | 255 | blanc |

(Rappel : `larg` = largeur, `haut` = hauteur, voir TP 3.) Dans une image KuC en couleur, les trois nombres d'un pixel sont rangés **l'un derrière l'autre**. Le pixel `(x, y)` commence donc à la case `p = (y * larg + x) * 3` :

- `img[p]` = rouge ;
- `img[p + 1]` = vert ;
- `img[p + 2]` = bleu.

Le tableau est trois fois plus grand : `larg * haut * 3` cases. Et on ouvre la vidéo avec `canaux = 3`.

## Étape 1 — Ton premier drapeau (le plus simple possible)

On part de zéro : **pas de kernel, pas de sinus**, juste une petite image qu'on remplit avec deux boucles `FOR`, comme au TP 2. Notre image fait 60 pixels de large et 40 de haut. On la coupe en **trois bandes verticales** de 20 pixels : vert, rouge, jaune (les couleurs du drapeau du Cameroun, sans l'étoile).

Pour chaque pixel `(x, y)` :

1. on calcule sa case `p = (y * larg + x) * 3` (c'est la case de son rouge) ;
2. on regarde dans quelle bande il est : `x` plus petit que 20, plus petit que 40, ou plus loin ;
3. on écrit ses trois nombres : rouge dans `img[p]`, vert dans `img[p + 1]`, bleu dans `img[p + 2]`.

Un exemple de calcul : dans une image large de 4 pixels, le pixel `(2, 1)` commence à la case `(1 * 4 + 2) * 3 = 18`. Son rouge est dans la case 18, son vert dans la 19, son bleu dans la 20.

```kuc
larg = 60
haut = 40
img = ZEROS(larg * haut * 3)

FOR y = 0 UNTIL haut
    FOR x = 0 UNTIL larg
        p = (y * larg + x) * 3
        IF x < 20
            img[p] = 0
            img[p + 1] = 150
            img[p + 2] = 0
        ELSE IF x < 40
            img[p] = 255
            img[p + 1] = 0
            img[p + 2] = 0
        ELSE
            img[p] = 255
            img[p + 1] = 220
            img[p + 2] = 0
        END
    END
END

# on regarde un pixel de chaque bande, sur la premiere ligne
PRINT "bande 1 :", img[10 * 3], img[10 * 3 + 1], img[10 * 3 + 2]
PRINT "bande 2 :", img[30 * 3], img[30 * 3 + 1], img[30 * 3 + 2]
PRINT "bande 3 :", img[50 * 3], img[50 * 3 + 1], img[50 * 3 + 2]

# une video de 20 images, 10 images par seconde = 2 secondes, toutes pareilles
OUVRIR_VIDEO("drapeau.avi", larg, haut, 10, 3)
FOR k = 0 UNTIL 20
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images dans drapeau.avi"
```

```bash
python kuc.py tp5.kuc
```

```text
bande 1 : 0 150 0
bande 2 : 255 0 0
bande 3 : 255 220 0
20 images dans drapeau.avi
```

Ouvre `drapeau.avi` : trois bandes, vert, rouge, jaune. (Pourquoi une vidéo et pas une image ? `ECRIRE_IMAGE` ne sait écrire que le gris ; la vidéo, elle, sait la couleur. Notre « vidéo » montre la même image 20 fois.)

**À toi tout de suite :** change les chiffres pour fabriquer **ton** drapeau. Chaque bande a trois nombres (rouge, vert, bleu), de 0 à 255. Par exemple, pour trois bandes **bleu, blanc, rouge** : bleu = `0, 0, 255` ; blanc = `255, 255, 255` ; rouge = `255, 0, 0`. Pour des bandes **horizontales**, remplace `x` par `y` dans les deux `IF` et les nombres 20 et 40 par 13 et 27.

Quand tu as compris ça, tu sais déjà tout ce qu'il faut sur la couleur : le reste du TP fait la même chose avec un kernel, pour que ce soit rapide, et avec des calculs plutôt que des bandes.

## Étape 2 — Un dégradé de couleurs

Maintenant, au lieu de trois bandes, la couleur **change doucement** d'un pixel à l'autre. Et au lieu de deux boucles `FOR`, un **kernel** : un thread par pixel (comme au TP 3).

Le rouge augmente vers la droite, le bleu vers le bas, le vert reste à 80.

```kuc
KERNEL degrade(INT[] img, INT larg, INT haut)
    # ma colonne x et ma ligne y (TP 3)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    # les peintres en trop ne font rien
    IF (x < larg) AND (y < haut)
        # la case du ROUGE de mon pixel ; le vert est en p + 1, le bleu en p + 2
        p = (y * larg + x) * 3
        # rouge : 0 tout a gauche (x = 0), 255 tout a droite (x = larg - 1)
        img[p] = x * 255 / (larg - 1)
        # vert : toujours 80
        img[p + 1] = 80
        # bleu : 0 tout en haut (y = 0), 255 tout en bas (y = haut - 1)
        img[p + 2] = y * 255 / (haut - 1)
    END
END

larg = 64
haut = 48
img = ZEROS(larg * haut * 3)
LAUNCH degrade <<<(4, 3), (16, 16)>>> (img, larg, haut)

# on regarde trois pixels : en haut a gauche, en haut a droite, en bas a gauche
PRINT "haut-gauche :", img[0], img[1], img[2]
p = (larg - 1) * 3
PRINT "haut-droite :", img[p], img[p + 1], img[p + 2]
p = (haut - 1) * larg * 3
PRINT "bas-gauche  :", img[p], img[p + 1], img[p + 2]

OUVRIR_VIDEO("degrade.avi", larg, haut, 10, 3)
FOR k = 0 UNTIL 20
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images dans degrade.avi"
```

```bash
python kuc.py tp5.kuc
```

```text
haut-gauche : 0 80 0
haut-droite : 255 80 0
bas-gauche  : 0 80 255
20 images dans degrade.avi
```

**Ligne par ligne.** Chaque peintre s'occupe d'un pixel ; il calcule sa place `(x, y)`, puis la case `p` de son rouge. Pour le rouge, `x * 255 / (larg - 1)` vaut 0 quand `x` vaut 0 et 255 quand `x` est la dernière colonne : le rouge **augmente en allant vers la droite**. Pour le bleu, c'est la même idée avec `y` : il augmente **en descendant**. Le vert ne dépend de rien : 80 partout.

En haut à gauche : tout est à 0 sauf le vert (80), un vert très sombre. En haut à droite, le rouge est à fond. En bas à gauche, c'est le bleu. Ouvre `degrade.avi` : c'est une image fixe (la même 20 fois), mais en couleur.

## Étape 3 — Le plasma

Le **plasma** est un effet classique : on calcule chaque couleur avec des sinus qui dépendent de la position et du temps. Rien de compliqué : un `sin_f` donne un nombre entre -1 et 1, donc `0.5 + 0.5 * sin_f(...)` donne un nombre entre 0 et 1, qu'on multiplie par 255.

**Ligne par ligne.** `fx` et `fy` sont la position du pixel, réduite pour que les vagues soient larges. `u` est un nombre qui change avec la position **et** avec le temps `t` : c'est lui qui fait bouger les vagues. Puis on fabrique chaque couleur à partir de `u` : `sin_f` donne un nombre entre -1 et 1, `0.5 + 0.5 * sin_f(...)` le ramène entre 0 et 1, et `255.0 *` entre 0 et 255.

Les trois couleurs utilisent le même calcul, décalé : c'est ce décalage (`0`, `2.1`, `4.2`) qui fait varier la teinte.

```kuc
IMPORT maths

KERNEL plasma(INT[] img, INT larg, INT haut, FLOAT t)
    # ma colonne x et ma ligne y
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        # ma position, en nombres a virgule, un peu reduite (x = 10 -> fx = 1.5)
        fx = FLOAT(x) * 0.15
        fy = FLOAT(y) * 0.15
        # un nombre u qui ondule avec la position ET avec le temps t
        u = sin_f(fx + t) + sin_f(fy + t * 0.7) + sin_f((fx + fy) * 0.7 + t * 0.5)
        # la case du ROUGE de mon pixel
        p = (y * larg + x) * 3
        # 0.5 + 0.5 * sin_f(...) est entre 0 et 1 ; fois 255 : entre 0 et 255
        img[p] = INT(255.0 * (0.5 + 0.5 * sin_f(u)))
        # meme calcul decale de 2.1 pour le vert, de 4.2 pour le bleu
        img[p + 1] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 2.1)))
        img[p + 2] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 4.2)))
    END
END

larg = 96
haut = 54
img = ZEROS(larg * haut * 3)
OUVRIR_VIDEO("plasma.avi", larg, haut, 20, 3)
FOR im = 0 UNTIL 60
    t = FLOAT(im) * 0.12
    LAUNCH plasma <<<(6, 4), (16, 16)>>> (img, larg, haut, t)
    AJOUTER_IMAGE(img)
END
n = FERMER_VIDEO()
PRINT n, "images,", n / 20, "secondes : plasma.avi"
```

```text
60 images, 3 secondes : plasma.avi
```

Regarde `plasma.avi` : des vagues de couleurs qui bougent. Le temps `t` grandit à chaque image, et le kernel le reçoit comme n'importe quel autre paramètre (ici un `FLOAT`).

> **Les `FLOAT` et les `INT`.** Un pixel doit être un nombre **entier** (`INT`). Les sinus sont des nombres **à virgule** (`FLOAT`). `INT(...)` convertit l'un en l'autre : c'est pour ça qu'il y a un `INT(255.0 * ...)` autour de chaque couleur.

## Étape 4 — Un fondu enchaîné

Un **fondu enchaîné** passe doucement d'une image `A` à une image `B`. Le module `video` a un kernel tout prêt : `video_fondu_i(a, b, sortie, n, num, den)`. Quand `num` vaut 0, la sortie est l'image `a` ; quand `num` vaut `den`, c'est l'image `b` ; entre les deux, c'est un mélange.

Ici, `A` est le dégradé de l'étape 2 et `B` un plasma figé. Il faut que `a`, `b` et `sortie` aient la **même taille** `n` (ici `larg * haut * 3`).

```kuc
IMPORT maths
IMPORT video

KERNEL degrade(INT[] img, INT larg, INT haut)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        p = (y * larg + x) * 3
        img[p] = x * 255 / (larg - 1)
        img[p + 1] = 80
        img[p + 2] = y * 255 / (haut - 1)
    END
END

KERNEL plasma(INT[] img, INT larg, INT haut, FLOAT t)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        fx = FLOAT(x) * 0.15
        fy = FLOAT(y) * 0.15
        u = sin_f(fx + t) + sin_f(fy + t * 0.7) + sin_f((fx + fy) * 0.7 + t * 0.5)
        p = (y * larg + x) * 3
        img[p] = INT(255.0 * (0.5 + 0.5 * sin_f(u)))
        img[p + 1] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 2.1)))
        img[p + 2] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 4.2)))
    END
END

larg = 96
haut = 54
n = larg * haut * 3
A = ZEROS(n)
B = ZEROS(n)
S = ZEROS(n)
LAUNCH degrade <<<(6, 4), (16, 16)>>> (A, larg, haut)
LAUNCH plasma <<<(6, 4), (16, 16)>>> (B, larg, haut, 1.5)

OUVRIR_VIDEO("fondu.avi", larg, haut, 20, 3)
FOR im = 0 UNTIL 40
    LAUNCH video_fondu_i <<<(n + 255) / 256, 256>>> (A, B, S, n, im, 39)
    AJOUTER_IMAGE(S)
END
k = FERMER_VIDEO()
PRINT k, "images dans fondu.avi"
PRINT "premiere image, pixel 0 :", S[0]
```

```text
40 images dans fondu.avi
premiere image, pixel 0 : 198
```

Le fondu dure 40 images (2 secondes) : `num` va de 0 à 39 et `den` vaut 39.

> **Pourquoi `(n + 255) / 256` blocs ?** On lance autant de threads que de cases (un par nombre), par paquets de 256. Le `+ 255` arrondit vers le haut, pour ne rien oublier. Tu l'as déjà vu au TP 2.

## À toi de jouer

0. **Ton drapeau** : voir l'étape 1 (c'est le plus important).
1. **Ta couleur.** Change les trois lignes de `degrade` pour obtenir un dégradé **vert** vers **violet** (violet = rouge et bleu mélangés).
2. **Plasma plus lent, plus fin.** Dans `plasma`, change `0.15` en `0.4` : que se passe-t-il ? Et `t = FLOAT(im) * 0.12` en `0.03` ?
3. **Un fondu aller-retour.** Fais un fondu de `A` vers `B` (40 images), puis de `B` vers `A` (40 images), dans la même vidéo. Astuce : une deuxième boucle `FOR`, avec les rôles de `A` et `B` échangés.

<details>
<summary>Corrigés</summary>

**1. Vert vers violet**

```kuc
KERNEL degrade(INT[] img, INT larg, INT haut)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        p = (y * larg + x) * 3
        t = x * 255 / (larg - 1)
        img[p] = t
        img[p + 1] = 255 - t
        img[p + 2] = t
    END
END

larg = 64
haut = 48
img = ZEROS(larg * haut * 3)
LAUNCH degrade <<<(4, 3), (16, 16)>>> (img, larg, haut)
PRINT "gauche :", img[0], img[1], img[2]
p = (larg - 1) * 3
PRINT "droite :", img[p], img[p + 1], img[p + 2]
```

```text
gauche : 0 255 0
droite : 255 0 255
```

À gauche : du vert pur. À droite : rouge et bleu à fond, sans vert, donc du violet (magenta).

**2. Plasma plus lent, plus fin** : un nombre plus grand à la place de `0.15` donne des vagues **plus serrées** (le sinus tourne plus vite quand on avance d'un pixel). Un `0.03` à la place de `0.12` ralentit le temps : l'animation est plus calme.

**3. Un fondu aller-retour** : on remplace simplement la boucle de l'étape 4 par deux boucles.

```kuc
IMPORT maths
IMPORT video

KERNEL plasma(INT[] img, INT larg, INT haut, FLOAT t)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < larg) AND (y < haut)
        fx = FLOAT(x) * 0.15
        fy = FLOAT(y) * 0.15
        u = sin_f(fx + t) + sin_f(fy + t * 0.7)
        p = (y * larg + x) * 3
        img[p] = INT(255.0 * (0.5 + 0.5 * sin_f(u)))
        img[p + 1] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 2.1)))
        img[p + 2] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 4.2)))
    END
END

larg = 96
haut = 54
n = larg * haut * 3
A = ZEROS(n)
B = ZEROS(n)
S = ZEROS(n)
LAUNCH plasma <<<(6, 4), (16, 16)>>> (A, larg, haut, 0.0)
LAUNCH plasma <<<(6, 4), (16, 16)>>> (B, larg, haut, 4.0)

OUVRIR_VIDEO("aller_retour.avi", larg, haut, 20, 3)
FOR im = 0 UNTIL 40
    LAUNCH video_fondu_i <<<(n + 255) / 256, 256>>> (A, B, S, n, im, 39)
    AJOUTER_IMAGE(S)
END
FOR im = 0 UNTIL 40
    LAUNCH video_fondu_i <<<(n + 255) / 256, 256>>> (B, A, S, n, im, 39)
    AJOUTER_IMAGE(S)
END
k = FERMER_VIDEO()
PRINT k, "images dans aller_retour.avi"
```

```text
80 images dans aller_retour.avi
```

</details>

## Si ça ne marche pas

- **« l'image a … nombres, il en faut … »** : en couleur, le tableau doit faire `larg * haut * 3` cases, et la vidéo doit être ouverte avec `canaux = 3`.
- **Des couleurs bizarres, des bandes obliques** : l'indice `p` doit être `(y * larg + x) * 3` ; si tu oublies le `* 3`, les pixels se marchent dessus.
- **La vidéo ne s'ouvre pas dans la galerie du téléphone** : essaie VLC. Sans la bibliothèque PIL, les images sont enregistrées brutes et certains lecteurs ne les lisent pas.

## Ce que tu as appris

- Un pixel couleur = 3 nombres (rouge, vert, bleu), rangés l'un derrière l'autre : `p = (y * larg + x) * 3`.
- On ouvre une vidéo en couleur avec `canaux = 3`.
- Les sinus (`sin_f`) fabriquent des couleurs qui varient en douceur.
- `video_fondu_i` mélange deux images : c'est ta première **transition**.

➡ **Suite :** [TP 6 — Le son](TP_6.md).
