# Tutoriel 4 — Images animées et vidéo

Une **vidéo**, c'est une suite d'images montrées assez vite pour qu'on voie du mouvement (10, 25, 30 images par seconde). Chaque image est un travail pour un kernel : **un thread par pixel**. Ce tutoriel suppose le [tutoriel 1](TUTORIEL.md) ; pour le son, voir le [tutoriel 3](TUTORIEL_3.md).

## Étape 1 — Une image est une liste de pixels

Une image en niveaux de gris est une liste de nombres de 0 (noir) à 255 (blanc), ligne après ligne. Une image de 8 colonnes et 2 lignes a 16 cases. Voici un dégradé du noir au blanc, écrit dans un fichier puis relu :

```kuc
KERNEL degrade(INT[] gris, INT larg, INT haut)
    i = blockIdx * blockDim + threadIdx
    IF i < larg * haut
        x = i % larg
        gris[i] = x * 255 / (larg - 1)
    END
END

larg = 8
haut = 2
img = ZEROS(16)
LAUNCH degrade <<<1, 16>>> (img, larg, haut)
PRINT img
ECRIRE_IMAGE("degrade.pgm", img, larg, haut)
PRINT "relue :", LIRE_IMAGE("degrade.pgm")
```

```text
[0, 36, 72, 109, 145, 182, 218, 255, 0, 36, 72, 109, 145, 182, 218, 255]
relue : [0, 36, 72, 109, 145, 182, 218, 255, 0, 36, 72, 109, 145, 182, 218, 255]
```

Le thread `i` s'occupe du pixel `i` : sa colonne est `i % larg`, sa ligne `i / larg`. Pour de la **couleur**, on met **3 nombres par pixel** (rouge, vert, bleu) : une image de `larg × haut` pixels a `3 × larg × haut` cases.

## Étape 2 — Passer d'une image à l'autre : le fondu

Un **fondu enchaîné** mélange deux images : au début on ne voit que la première, à la fin que la seconde. `video_fondu_i(a, b, out, n, num, den)` calcule `(a × (den − num) + b × num) / den` : `num` va de 0 à `den`.

```kuc
IMPORT video

noir = [0, 0, 0, 0]
blanc = [200, 200, 200, 200]
milieu = ZEROS(4)
FOR etape = 0 UNTIL 5
    LAUNCH video_fondu_i <<<1, 4>>> (noir, blanc, milieu, 4, etape, 4)
    PRINT "etape", etape, ":", milieu[0]
END
```

```text
etape 0 : 0
etape 1 : 50
etape 2 : 100
etape 3 : 150
etape 4 : 200
```

Les autres outils du module `video` : `video_luminosite_i` (plus clair, plus sombre), `video_defiler_i` (faire défiler une image), `video_gris_vers_rgb_i` (gris vers couleur).

## Étape 3 — Écrire la vidéo

> **Depuis la 2.38 :** KuC écrit aussi les vidéos **directement**, image par image, sans Python : `OUVRIR_VIDEO`, `AJOUTER_IMAGE`, `FERMER_VIDEO` (voir le [TP 4](TP_4.md), puis le [TP 7](TP_7.md) pour un film complet). Ce qui suit montre la voie par Python, toujours valable.

Pour écrire un fichier vidéo, on passe par Python : `kuc.ecrire_avi(nom, images, largeur, hauteur, fps, canaux, son, taux_son, jpeg)`. Le fichier est un **AVI** : aucun codec à installer, VLC et MX Player le lisent. Voici une barre blanche qui traverse l'image : un kernel calcule chaque image, Python assemble.

```python
import os, sys
import kuc

L, H, IMAGES = 32, 24, 10
session = kuc.Session("""IMPORT video
KERNEL barre(INT[] gris, INT larg, INT haut, INT pos)
    i = blockIdx * blockDim + threadIdx
    IF i < larg * haut
        x = i % larg
        gris[i] = 40
        IF x >= pos
            IF x < pos + 4
                gris[i] = 255
            END
        END
    END
END
LAUNCH barre <<<(larg * haut + 63) / 64, 64>>> (gris, larg, haut, pos)
LAUNCH video_gris_vers_rgb_i <<<(larg * haut + 63) / 64, 64>>> (gris, rgb, larg * haut)
""", omp=False)
images = []
for n in range(IMAGES):
    r = session.appeler(gris=[0] * (L * H), rgb=[0] * (L * H * 3), larg=L, haut=H, pos=n * 3)
    images.append(r['rgb'])
session.fermer()
nb = kuc.ecrire_avi("barre.avi", images, L, H, 10, 3)
print(nb, "images ecrites,", os.path.getsize("barre.avi"), "octets")
```

```text
10 images ecrites, 23512 octets
```

Les arguments, un par un :

- `images` : une liste d'images ; chaque image est la liste de ses `largeur × hauteur × canaux` nombres.
- `fps` : images par seconde. 10 images à 10 par seconde = une vidéo d'une seconde.
- `canaux` : `1` = gris, `3` = couleur (rouge, vert, bleu).
- `son` : facultatif, un son comme dans le [tutoriel 3](TUTORIEL_3.md) (liste de -1.0 à 1.0), avec son `taux_son`.
- `jpeg` : `0` = images brutes (lourdes) ; `80` = compressées en JPEG (environ 10 fois plus léger ici ; demande **PIL**). **Lecteurs :** VLC lit les deux ; le lecteur d'une galerie de téléphone (testé : Vista) ne lit que le JPEG. Pour montrer ta vidéo à quelqu'un, prends `jpeg=80`.

## Étape 4 — Une vraie démonstration, avec du son

`exemples/video_demo.py` fabrique 5 secondes de **plasma coloré** (160 × 120, 20 images par seconde) avec une note qui l'accompagne. Chaque image vient d'un kernel : un thread par pixel, trois `sin_f` par pixel.

```bash
python video_demo.py
python video_demo.py jpeg
```

Dans l'essai fait pendant l'écriture de ce tutoriel, le calcul des 100 images prenait environ 2 secondes (C activé, voir [le guide](GUIDE_KUC.md)). Le fichier brut pèse 6 Mo, le JPEG 0,6 Mo.

## Et un GIF ?

`kuc.ecrire_gif("a.gif", images, largeur, hauteur, fps)` écrit un **GIF animé** (PIL requis). Un GIF est une **image** animée, pas une vidéo : 256 couleurs, pas de son, et un fichier plus lourd qu'un AVI JPEG. Pratique pour un petit graphique qui bouge, à partager partout ; pour un film avec du son, prends l'AVI.

## Étape 5 — Et maintenant ?

- La [bibliothèque](BIBLIOTHEQUE.md) : les modules `images` (flou, seuil, histogramme) et `video`.
- Le [tutoriel 5](TUTORIEL_5.md) : trouver ce qui ne va pas dans un programme.
