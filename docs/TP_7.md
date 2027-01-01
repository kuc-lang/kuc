# TP 7 — Mon film

⏱ 45 minutes · **Tu auras à la fin :** `film.avi`, un petit film d'une dizaine de secondes, **avec ton propre texte**, composé de trois scènes, de fondus entre elles, d'une musique, entièrement calculé par un programme KuC que tu auras écrit.

## L'idée

Tu as maintenant toutes les pièces :

| Pièce | Vu au |
|---|---|
| un kernel peint une image, un thread par pixel | TP 3 |
| une boucle fabrique les images d'une vidéo | TP 4 |
| la couleur, le fondu | TP 5 |
| la musique, le son dans la vidéo | TP 6 |

Ce TP les assemble. Le film aura **trois scènes** de 3,5 secondes :

1. **Un champ d'étoiles** : on voyage dans l'espace, les étoiles viennent vers nous ;
2. **Une fractale** : un zoom dans l'ensemble de Mandelbrot, calculé avec le type `COMPLEX` ;
3. **Un titre** : ton mot, écrit en grosses lettres, sur les étoiles.

On construit chaque scène **séparément** dans un petit programme (tu la vois tourner), puis on assemble les trois avec des fondus et de la musique.

Les petits programmes des étapes 1 à 3 font des vidéos de 160 × 90 pixels : elles se calculent en quelques secondes. Le film final fait 320 × 180.

## Étape 1 — Scène 1 : les étoiles

Chaque **thread est une étoile**. Il choisit, au hasard, une direction et une position de départ ; puis, à chaque image, il la fait avancer du centre vers le bord, en allant de plus en plus vite et de plus en plus clair. Le hasard vient du module `aleatoire` : `rand_graine(i, 2026)` donne à l'étoile numéro `i` son propre départ. **Chaque étoile aura donc toujours le même trajet**, d'une exécution à l'autre.

Deux étoiles peuvent tomber sur le même pixel : pour garder la plus claire sans se marcher dessus, on écrit avec `ATOMIC_MAX` (« garde le maximum », sans conflit entre threads).

<!-- c -->
```kuc
IMPORT maths
IMPORT aleatoire

KERNEL noir(INT[] rgb, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        rgb[i] = 0
    END
END

KERNEL etoiles(INT[] rgb, INT w, INT h, INT t, INT n, FLOAT lum)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        s = rand_graine(i, 2026)
        angle = 6.2831853 * rand_unite_f(s)
        s = rand_suivant(s)
        depart = rand_unite_f(s)
        s = rand_suivant(s)
        vitesse = 0.6 + rand_unite_f(s)
        zz = depart + FLOAT(t) * vitesse * 0.012
        z = zz - FLOAT(INT(zz))
        rayon = z * z * FLOAT(w) * 0.6
        px = w / 2 + INT(rayon * cos_f(angle))
        py = h / 2 + INT(rayon * sin_f(angle))
        IF (px > 0) AND (px < w - 1) AND (py > 0) AND (py < h - 1)
            v = INT(lum * 255.0 * z)
            q = (py * w + px) * 3
            ATOMIC_MAX rgb[q], v / 2
            ATOMIC_MAX rgb[q + 1], v
            ATOMIC_MAX rgb[q + 2], v
        END
    END
END

W = 160
H = 90
NPIX = W * H * 3
rgb = ZEROS(NPIX)
OUVRIR_VIDEO("scene1.avi", W, H, 20, 3)
FOR im = 0 UNTIL 40
    LAUNCH noir <<<(NPIX + 255) / 256, 256>>> (rgb, NPIX)
    LAUNCH etoiles <<<8, 256>>> (rgb, W, H, im, 2048, 1.0)
    AJOUTER_IMAGE(rgb)
END
n = FERMER_VIDEO()
PRINT n, "images dans scene1.avi"
```

```bash
python kuc.py --c tp7_scene1.kuc
```

```text
40 images dans scene1.avi
```

**Lance-le avec `--c`** : cette option compile les kernels en C, ce qui va bien plus vite qu'à l'interprétation, et ces scènes calculent beaucoup de pixels. Pour les petits programmes des TP précédents, on s'en passait ; ici, on s'en sert. (Pour la suite, on ajoutera `--omp` : tous les cœurs du processeur.)

À chaque image : on **efface** (`noir`), on **dessine** les étoiles à l'instant `im`, on **ajoute** l'image. Ouvre `scene1.avi`.

## Étape 2 — Scène 2 : la fractale

On a vu les nombres complexes au tutoriel 3. Pour chaque pixel, on choisit un nombre complexe `c`, on répète `z = z * z + c` en partant de `z = 0`, et on compte combien de tours il faut avant que `z` s'échappe (`ABS(z) >= 2`). Ce nombre de tours donne la couleur. Pour les points qui ne s'échappent jamais, on laisse noir.

Pour faire un **zoom**, on diminue le « pas » (la distance entre deux pixels) à chaque image, vers un point précis de la fractale où il y a beaucoup de détails.

<!-- c -->
```kuc
IMPORT maths

KERNEL fractale(INT[] rgb, INT w, INT h, FLOAT cx0, FLOAT cy0, FLOAT pas, INT maxi)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < w) AND (y < h)
        c = COMPLEX(cx0 + FLOAT(x - w / 2) * pas, cy0 + FLOAT(y - h / 2) * pas)
        z = COMPLEX(0.0, 0.0)
        k = 0
        WHILE k < maxi AND ABS(z) < 2.0
            z = z * z + c
            k = k + 1
        END
        p = (y * w + x) * 3
        IF k == maxi
            rgb[p] = 0
            rgb[p + 1] = 0
            rgb[p + 2] = 0
        ELSE
            u = FLOAT(k) * 0.15
            rgb[p] = INT(255.0 * (0.5 + 0.5 * sin_f(u)))
            rgb[p + 1] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 2.1)))
            rgb[p + 2] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 4.2)))
        END
    END
END

W = 160
H = 90
NPIX = W * H * 3
rgb = ZEROS(NPIX)
OUVRIR_VIDEO("scene2.avi", W, H, 20, 3)
FOR im = 0 UNTIL 40
    zoom = exp_f(0.0 - 0.04 * FLOAT(im))
    LAUNCH fractale <<<(10, 6), (16, 16)>>> (rgb, W, H, 0.0 - 0.7436447860, 0.1318252536, 3.0 * zoom / FLOAT(W), 40 + im)
    AJOUTER_IMAGE(rgb)
END
n = FERMER_VIDEO()
PRINT n, "images dans scene2.avi"
```

```text
40 images dans scene2.avi
```

`exp_f(-0.04 * im)` diminue régulièrement : de 1 (pas de zoom) à environ 0,2 à la dernière image. On augmente aussi le nombre maximum de tours (`40 + im`) pour garder du détail quand on zoome.

## Étape 3 — Scène 3 : ton titre

Pour écrire un mot, il faut des **lettres**. On les dessine avec une police de **5 × 5 cases** : chaque lettre est un nombre dont les 25 bits disent quelles cases sont allumées. La police tient dans une seule liste de 27 nombres (26 lettres et l'espace). Le kernel `titre` regarde, pour chaque pixel, dans quelle case de quelle lettre il tombe, et le colorie en doré si la case est allumée.

Le mot est dans `MOT`, et on retrouve la place de chaque lettre dans l'`alphabet` avec la fonction `CAR` (qui donne le caractère numéro `i` d'un texte). **Ici, tu peux déjà mettre ton mot** : des lettres **majuscules sans accent**, des espaces permis. `NB` doit valoir le nombre de caractères.

<!-- c -->
```kuc
IMPORT maths

KERNEL noir(INT[] rgb, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        rgb[i] = 0
    END
END

KERNEL titre(INT[] rgb, INT w, INT h, INT[] police, INT[] lettres, INT nb, INT taille, FLOAT lum)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < w) AND (y < h)
        largeur = nb * 6 * taille - taille
        dx = x - (w - largeur) / 2
        dy = y - (h - 5 * taille) / 2
        IF (dx >= 0) AND (dx < largeur) AND (dy >= 0) AND (dy < 5 * taille)
            cx = dx / taille
            col = cx % 6
            IF col < 5
                g = police[lettres[cx / 6]]
                bit = (g >> ((dy / taille) * 5 + col)) & 1
                IF bit == 1
                    p = (y * w + x) * 3
                    rgb[p] = INT(lum * 255.0)
                    rgb[p + 1] = INT(lum * 200.0)
                    rgb[p + 2] = INT(lum * 90.0)
                END
            END
        END
    END
END

W = 160
H = 90
NPIX = W * H * 3
police = [18415150, 16301615, 31491134, 16303663, 32554047, 1096767, 15262782, 18415153, 32641183, 6594844, 18128177, 32539681, 18405233, 18667121, 15255086, 1097263, 23385646, 18136623, 16267326, 4329631, 15255089, 4539953, 18732593, 18157905, 4329809, 32575775, 0]
alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
MOT = "KUC"
NB = 3
lettres = ZEROS(NB)
FOR i = 0 UNTIL NB
    FOR j = 0 UNTIL 27
        IF CAR(MOT, i) == CAR(alphabet, j)
            lettres[i] = j
        END
    END
END

rgb = ZEROS(NPIX)
OUVRIR_VIDEO("scene3.avi", W, H, 20, 3)
FOR im = 0 UNTIL 30
    lum = MIN(1.0, FLOAT(im) / 20.0)
    LAUNCH noir <<<(NPIX + 255) / 256, 256>>> (rgb, NPIX)
    LAUNCH titre <<<(10, 6), (16, 16)>>> (rgb, W, H, police, lettres, NB, 6, lum)
    AJOUTER_IMAGE(rgb)
END
n = FERMER_VIDEO()
PRINT n, "images dans scene3.avi"
```

```text
30 images dans scene3.avi
```

Le texte apparaît en fondu : `lum` monte de 0 à 1 pendant les 20 premières images, puis reste à 1.

> **Pourquoi `NB = 3` à la main ?** `LEN` ne compte que les tableaux, pas les textes. Si ton mot change de longueur, change `NB`. Avec un mot trop long, les lettres sortent de l'image : réduis alors la taille (le `6`, ou le `12` du film complet).

## Étape 4 — La musique

On reprend la mélodie du TP 6, plus lente (une note par quart de seconde, en une octave plus grave), et on lui ajoute, après 6 secondes, un **accord** qui monte doucement : la fin du film sonne comme une conclusion.

<!-- c -->
```kuc
IMPORT maths
IMPORT sons

KERNEL musique(FLOAT[] son, INT n, INT taux, INT[] gamme)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = FLOAT(i) / FLOAT(taux)
        v = 0.0
        IF t < 7.0
            temps = t * 4.0
            note = INT(temps)
            pos = temps - FLOAT(note)
            f = son_note_f(gamme[note % 8]) * 0.5
            env = MIN(1.0, pos * 30.0) * (1.0 - pos) * (1.0 - pos)
            v = 0.5 * env * sin_f(6.2831853 * son_phase_f(f * t))
        END
        IF t >= 6.0
            montee = MIN(1.0, (t - 6.0) / 2.0)
            v = v + montee * 0.3 * (sin_f(6.2831853 * son_phase_f(220.0 * t)) + sin_f(6.2831853 * son_phase_f(277.18 * t)) + sin_f(6.2831853 * son_phase_f(329.63 * t)))
        END
        son[i] = v
    END
END

TAUX = 8000
N = 7 * TAUX
gamme = [0, 3, 5, 7, 10, 12, 15, 12]
son = ZEROS(N)
LAUNCH musique <<<(N + 255) / 256, 256>>> (son, N, TAUX, gamme)
ECRIRE_SON("musique.wav", son, TAUX)
PRINT N / TAUX, "secondes de musique dans musique.wav"
```

```text
7 secondes de musique dans musique.wav
```

Écoute `musique.wav`. Le `MIN(1.0, (t - 6.0) / 2.0)` fait monter l'accord de 0 à 1 entre la 6ᵉ et la 8ᵉ seconde, et `IF t >= 6.0` l'allume.

## Étape 5 — Le film complet

Maintenant on assemble. Le programme principal :

- fabrique la **musique** une fois pour toutes ;
- boucle sur les **210 images** (3 scènes × 70) ;
- pour chaque image, dessine la scène en cours ;
- pendant les **10 dernières images d'une scène**, dessine **aussi** la scène suivante dans un deuxième tableau `B`, et les mélange avec `video_fondu_i` : c'est le fondu enchaîné du TP 5 ;
- dans les 10 dernières images du film, assombrit tout (fondu au noir) ;
- ajoute l'image, et à la fin, ferme la vidéo **avec la musique**.

C'est long, mais **tout** y a déjà été vu. Prends ton temps pour le lire de haut en bas : chaque morceau est un des programmes des étapes 1 à 4.

<!-- c -->
```kuc
IMPORT maths
IMPORT aleatoire
IMPORT sons
IMPORT video

# ---------- scene 1 : un champ d'etoiles (un thread = une etoile)
KERNEL noir(INT[] rgb, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        rgb[i] = 0
    END
END

KERNEL etoiles(INT[] rgb, INT w, INT h, INT t, INT n, FLOAT lum)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        s = rand_graine(i, 2026)
        angle = 6.2831853 * rand_unite_f(s)
        s = rand_suivant(s)
        depart = rand_unite_f(s)
        s = rand_suivant(s)
        vitesse = 0.6 + rand_unite_f(s)
        zz = depart + FLOAT(t) * vitesse * 0.012
        z = zz - FLOAT(INT(zz))
        rayon = z * z * FLOAT(w) * 0.6
        px = w / 2 + INT(rayon * cos_f(angle))
        py = h / 2 + INT(rayon * sin_f(angle))
        IF (px > 0) AND (px < w - 1) AND (py > 0) AND (py < h - 1)
            v = INT(lum * 255.0 * z)
            q = (py * w + px) * 3
            ATOMIC_MAX rgb[q], v / 2
            ATOMIC_MAX rgb[q + 1], v
            ATOMIC_MAX rgb[q + 2], v
        END
    END
END

# ---------- scene 2 : Mandelbrot avec le type COMPLEX
KERNEL fractale(INT[] rgb, INT w, INT h, FLOAT cx0, FLOAT cy0, FLOAT pas, INT maxi)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < w) AND (y < h)
        c = COMPLEX(cx0 + FLOAT(x - w / 2) * pas, cy0 + FLOAT(y - h / 2) * pas)
        z = COMPLEX(0.0, 0.0)
        k = 0
        WHILE k < maxi AND ABS(z) < 2.0
            z = z * z + c
            k = k + 1
        END
        p = (y * w + x) * 3
        IF k == maxi
            rgb[p] = 0
            rgb[p + 1] = 0
            rgb[p + 2] = 0
        ELSE
            u = FLOAT(k) * 0.15
            rgb[p] = INT(255.0 * (0.5 + 0.5 * sin_f(u)))
            rgb[p + 1] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 2.1)))
            rgb[p + 2] = INT(255.0 * (0.5 + 0.5 * sin_f(u + 4.2)))
        END
    END
END

# ---------- scene 3 : un titre, ecrit avec une police de 5 x 5 cases
KERNEL titre(INT[] rgb, INT w, INT h, INT[] police, INT[] lettres, INT nb, INT taille, FLOAT lum)
    x = blockIdx.x * blockDim.x + threadIdx.x
    y = blockIdx.y * blockDim.y + threadIdx.y
    IF (x < w) AND (y < h)
        largeur = nb * 6 * taille - taille
        dx = x - (w - largeur) / 2
        dy = y - (h - 5 * taille) / 2
        IF (dx >= 0) AND (dx < largeur) AND (dy >= 0) AND (dy < 5 * taille)
            cx = dx / taille
            col = cx % 6
            IF col < 5
                g = police[lettres[cx / 6]]
                bit = (g >> ((dy / taille) * 5 + col)) & 1
                IF bit == 1
                    p = (y * w + x) * 3
                    rgb[p] = INT(lum * 255.0)
                    rgb[p + 1] = INT(lum * 200.0)
                    rgb[p + 2] = INT(lum * 90.0)
                END
            END
        END
    END
END

KERNEL assombrir(INT[] rgb, INT n, FLOAT lum)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        rgb[i] = INT(lum * FLOAT(rgb[i]))
    END
END

# ---------- le son : un arpege puis un accord
KERNEL musique(FLOAT[] son, INT n, INT taux, INT[] gamme)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = FLOAT(i) / FLOAT(taux)
        v = 0.0
        IF t < 7.0
            temps = t * 4.0
            note = INT(temps)
            pos = temps - FLOAT(note)
            f = son_note_f(gamme[note % 8]) * 0.5
            env = MIN(1.0, pos * 30.0) * (1.0 - pos) * (1.0 - pos)
            v = 0.5 * env * sin_f(6.2831853 * son_phase_f(f * t))
        END
        IF t >= 6.0
            montee = MIN(1.0, (t - 6.0) / 2.0)
            v = v + montee * 0.3 * (sin_f(6.2831853 * son_phase_f(220.0 * t)) + sin_f(6.2831853 * son_phase_f(277.18 * t)) + sin_f(6.2831853 * son_phase_f(329.63 * t)))
        END
        son[i] = v
    END
END

# ================= PROGRAMME PRINCIPAL =================
W = 320
H = 180
FPS = 20
PAR_SCENE = 70
IMAGES = 3 * PAR_SCENE
TRANSITION = 10
NPIX = W * H * 3
TAUX = 8000
NECH = IMAGES * TAUX / FPS
GX = (W + 15) / 16
GY = (H + 15) / 16
BN = (NPIX + 255) / 256

# la police : A a Z, puis l'espace
police = [18415150, 16301615, 31491134, 16303663, 32554047, 1096767, 15262782, 18415153, 32641183, 6594844, 18128177, 32539681, 18405233, 18667121, 15255086, 1097263, 23385646, 18136623, 16267326, 4329631, 15255089, 4539953, 18732593, 18157905, 4329809, 32575775, 0]
alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
MOT = "KUC"
NB = 3
nb = NB
lettres = ZEROS(nb)
FOR i = 0 UNTIL nb
    FOR j = 0 UNTIL 27
        IF CAR(MOT, i) == CAR(alphabet, j)
            lettres[i] = j
        END
    END
END

gamme = [0, 3, 5, 7, 10, 12, 15, 12]
son = ZEROS(NECH)
LAUNCH musique <<<(NECH + 255) / 256, 256>>> (son, NECH, TAUX, gamme)

A = ZEROS(NPIX)
B = ZEROS(NPIX)
SORTIE = ZEROS(NPIX)
OUVRIR_VIDEO("film.avi", W, H, FPS, 3, 75)
FOR im = 0 UNTIL IMAGES
    scene = im / PAR_SCENE
    local = im - scene * PAR_SCENE
    nfonds = 1
    IF (local >= PAR_SCENE - TRANSITION) AND (scene < 2)
        nfonds = 2
    END
    FOR fond = 0 UNTIL nfonds
        sc = scene + fond
        tl = local
        cible = A
        IF fond == 1
            tl = 0
            cible = B
        END
        IF sc == 0
            LAUNCH noir <<<BN, 256>>> (cible, NPIX)
            LAUNCH etoiles <<<16, 256>>> (cible, W, H, im, 4096, 1.0)
        END
        IF sc == 1
            zoom = exp_f(0.0 - 0.04 * FLOAT(tl))
            LAUNCH fractale <<<(GX, GY), (16, 16)>>> (cible, W, H, 0.0 - 0.7436447860, 0.1318252536, 3.0 * zoom / FLOAT(W), 40 + tl)
        END
        IF sc == 2
            lum = MIN(1.0, FLOAT(tl) / 20.0)
            LAUNCH noir <<<BN, 256>>> (cible, NPIX)
            LAUNCH etoiles <<<16, 256>>> (cible, W, H, im, 4096, 0.5)
            LAUNCH titre <<<(GX, GY), (16, 16)>>> (cible, W, H, police, lettres, nb, 12, lum)
        END
    END
    IF nfonds == 2
        LAUNCH video_fondu_i <<<BN, 256>>> (A, B, SORTIE, NPIX, local - (PAR_SCENE - TRANSITION), TRANSITION)
    ELSE
        LAUNCH video_luminosite_i <<<BN, 256>>> (A, SORTIE, NPIX, 0)
    END
    IF im >= IMAGES - 10
        LAUNCH assombrir <<<BN, 256>>> (SORTIE, NPIX, FLOAT(IMAGES - 1 - im) / 10.0)
    END
    AJOUTER_IMAGE(SORTIE)
END
n = FERMER_VIDEO(son, TAUX)
PRINT "film.avi :", n, "images,", n / FPS, "secondes"
```

```bash
python kuc.py --c --omp tp7_film.kuc
```

```text
film.avi : 210 images, 10 secondes
```

> **Pourquoi `--c --omp` ?** Ce film calcule 210 images de 320 × 180 pixels. Les options `--c --omp` font tourner les kernels en C sur **tous les cœurs** du processeur : c'est nettement plus rapide que sans. Sans elles, le même film prend bien plus longtemps. Le temps dépend de ton appareil : laisse-le travailler, le programme n'affiche rien avant la fin. (Les TP précédents sont assez petits pour s'en passer.)

Ouvre `film.avi` : 210 images à 20 par seconde, soit 10,5 secondes (le programme affiche `10` car la division de deux entiers arrondit vers le bas), avec la musique.

## Étape 6 — Fais-en TON film

Voici ce que tu peux changer **sans casser le reste** (relance après chaque changement) :

| Pour changer… | Modifie… |
|---|---|
| le mot du titre | `MOT = "KUC"` **et** `NB = 3` |
| la couleur du titre | les trois nombres `255.0`, `200.0`, `90.0` dans le kernel `titre` |
| la vitesse des étoiles | le `0.012` dans le kernel `etoiles` |
| le nombre d'étoiles | `4096` dans le `LAUNCH etoiles` (et le nombre de blocs avant `256`) |
| l'endroit du zoom | les deux nombres `-0.7436447860` et `0.1318252536` |
| la musique | la liste `gamme` |
| la durée d'une scène | `PAR_SCENE = 70` |
| la taille de la vidéo | `W = 320` et `H = 180` |

## À toi de jouer

1. **Ton film.** Mets ton prénom (ou le nom de ton quartier, de ton équipe…) comme titre, et change au moins une couleur et la musique.
2. **Une quatrième scène.** Une scène en plus : par exemple, le plasma du TP 5. Il faut changer `IMAGES = 3 * PAR_SCENE` (pour 4), la condition `scene < 2` (pour 3), et ajouter un `IF sc == 3` avec le `LAUNCH plasma` correspondant.
3. **Ton idée.** Invente une scène à toi : la balle du TP 4, un dégradé qui change, des cercles qui grandissent… Écris-la d'abord dans un petit programme seul (comme aux étapes 1 à 3), puis intègre-la au film.

Les solutions de ce TP, c'est **ton film** : il n'y en a pas de « bonne », et elles sont toutes à toi.

<details>
<summary>Aide pour le défi 2 (quatrième scène)</summary>

Dans le programme du film, voici les trois endroits à changer. Avant la boucle : `IMAGES = 4 * PAR_SCENE`. Dans la boucle, la condition du fondu devient `IF (local >= PAR_SCENE - TRANSITION) AND (scene < 3)`. Et on ajoute à côté des autres `IF sc == …` :

```text
IF sc == 3
    LAUNCH plasma <<<(GX, GY), (16, 16)>>> (cible, W, H, FLOAT(tl) * 0.12)
END
```

Il faut bien sûr recopier le kernel `plasma` du TP 5 dans ton fichier (avec `IMPORT maths`), en changeant `larg` et `haut` en `W` et `H`... ou en gardant `larg` et `haut` comme noms de paramètres : seul compte ce que tu **donnes** au `LAUNCH`.

**Attention à la durée de la musique** : elle fait `NECH = IMAGES * TAUX / FPS` échantillons, donc elle suit toute seule ; la partie de l'arpège est elle prévue pour 7 secondes : si ton film dépasse, la gamme continue de boucler (`note % 8`), et c'est très bien.

</details>

## Si ça ne marche pas

- **Une erreur au lancement** : lis le message, il donne la ligne et la colonne. Les plus fréquentes : un `END` oublié, une faute dans un nom (`IMPORT video` oublié pour `video_fondu_i`).
- **Le titre n'est pas lisible ou sort de l'image** : mot trop long pour la taille de lettre. Mets une `taille` plus petite (le `12`).
- **Une lettre est un trou** : la police ne contient que les **majuscules sans accent** et l'espace.
- **C'est long** : utilise `--c --omp`, ou réduis la vidéo (`W = 160`, `H = 90`, `PAR_SCENE = 35`).
- **La galerie du téléphone n'ouvre pas la vidéo** : essaie VLC ; avec la bibliothèque PIL, le fichier est lisible partout.

## Ce que tu as appris

Tu as écrit, avec un seul langage, un film complet : des images calculées en parallèle, des transitions, une fractale, du texte, un son synthétisé, le tout dans un fichier vidéo. Tu peux maintenant utiliser KuC pour **tes** idées.

Pour aller plus loin :

- [BIBLIOTHEQUE.md](BIBLIOTHEQUE.md) : tous les outils (159) : cherche-y de nouvelles idées de scènes ;
- [GUIDE_KUC.md](GUIDE_KUC.md) : le langage en détail ;
- [TUTORIEL_5.md](TUTORIEL_5.md) : l'analyse du son (FFT).

🎬 **Bravo !**
