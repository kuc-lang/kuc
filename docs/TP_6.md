# TP 6 — Le son

⏱ 30 minutes · **Tu auras à la fin :** une petite mélodie dans un fichier `melodie.wav`, et une vidéo `clip.avi` **avec** son. Et tu sauras ce que veut dire chaque nombre qu'on donne pour fabriquer un son.

## L'idée : un son, ce sont des nombres

Une image, c'est un tableau de nombres (la clarté de chaque pixel). **Un son aussi.** Quand ton téléphone joue un son, son haut-parleur avance et recule : à chaque instant, un nombre dit « de combien il est avancé », entre **-1.0** (tout en arrière) et **+1.0** (tout en avant).

On mesure ça très souvent : **8000 fois par seconde** dans ce TP. Chaque mesure s'appelle un **échantillon**. Le nombre de mesures par seconde s'appelle le **taux** (ici `taux = 8000`). Donc :

- un son d'**une seconde** = 8000 nombres ;
- un son de **quatre secondes** = 32000 nombres ;
- la durée en secondes = nombre d'échantillons ÷ taux.

Le **grave** et l'**aigu** viennent de la vitesse à laquelle les nombres montent et descendent : lentement = grave, vite = aigu. C'est la **fréquence**, en Hz (hertz) : le nombre d'allers-retours par seconde. Le *la* du diapason fait 440 allers-retours par seconde : 440 Hz.

## Étape 1 — Ton premier son, écrit à la main

Pas de kernel, pas de bibliothèque : une boucle `FOR` qui remplit le tableau. Les 9 premiers nombres valent +0.5, les 9 suivants -0.5, puis +0.5 encore, et ainsi de suite : le haut-parleur fait des allers-retours. (`i / 9` donne 0 pour les cases 0 à 8, 1 pour 9 à 17, etc. ; `% 2` dit si ce numéro est pair ou impair.)

```kuc
taux = 8000
n = taux
son = ZEROS(n)

FOR i = 0 UNTIL n
    IF (i / 9) % 2 == 0
        son[i] = 0.5
    ELSE
        son[i] = -0.5
    END
END

ECRIRE_SON("buzz.wav", son, taux)
PRINT "cases 0, 8, 9, 17, 18 :", son[0], son[8], son[9], son[17], son[18]
PRINT n, "echantillons =", n / taux, "seconde"
```

```bash
python kuc.py tp6.kuc
```

```text
cases 0, 8, 9, 17, 18 : 0.5 0.5 -0.5 -0.5 0.5
8000 echantillons = 1 seconde
```

`ECRIRE_SON("buzz.wav", son, taux)` écrit le fichier : **le nom**, **le tableau** des nombres, et **le taux**. Ouvre `buzz.wav` avec le lecteur de ton téléphone : un bourdonnement d'une seconde. (Le chiffre 9 donne environ 444 allers-retours par seconde : 8000 ÷ 18.)

**À toi tout de suite :** remplace les deux `9` par `18` : le son devient plus grave (la moitié de la vitesse). Avec `4` : plus aigu. Remplace `0.5` / `-0.5` par `0.1` / `-0.1` : même note, mais moins forte.

## Étape 2 — Une note douce : `son_sinus_f`

Ton bourdonnement saute d'un coup de +0.5 à -0.5 : ça gratte. Une note **douce** monte et descend en courbe : c'est un **sinus**. Plutôt que de le calculer toi-même, le module `sons` a un kernel tout prêt :

```
son_sinus_f(sortie, n, freq, taux, amplitude)
```

Chaque argument, un par un :

| Argument | Ce que c'est | Dans notre exemple |
|---|---|---|
| `sortie` | le tableau à remplir | `note` |
| `n` | combien de nombres il y a dans le tableau | `n = 8000` |
| `freq` | la fréquence en Hz (grave ou aigu) | `440.0` (le *la*) |
| `taux` | le taux : combien de nombres par seconde | `8000.0` |
| `amplitude` | le volume, de 0.0 (silence) à 1.0 (maximum) | `0.5` |

On écrit `440.0` et `8000.0` **avec un point** : le kernel attend des nombres à virgule (`FLOAT`). Et la ligne `LAUNCH` est celle des TP précédents : un peintre par nombre, par paquets de 256 (`(n + 255) / 256` paquets : tu peux la recopier telle quelle).

```kuc
IMPORT sons

taux = 8000
n = taux
note = ZEROS(n)
LAUNCH son_sinus_f <<<(n + 255) / 256, 256>>> (note, n, 440.0, 8000.0, 0.5)
ECRIRE_SON("la.wav", note, taux)

relu = LIRE_SON("la.wav")
PRINT LEN(relu), "echantillons a", TAUX_SON("la.wav"), "par seconde"
```

```text
8000 echantillons a 8000 par seconde
```

Ouvre `la.wav` : un *la* d'une seconde, bien plus doux que le bourdonnement. (`python kuc.py --jouer la.wav` essaie de le jouer sans quitter KuC ; sur Pydroid3, voir le [tutoriel 5](TUTORIEL_5.md), section 7.)

**À toi tout de suite :** change `440.0` en `880.0` (une octave plus haut), puis en `220.0` (une octave plus bas). Change `0.5` en `0.1`. Une seule chose à la fois, et écoute à chaque fois.

## Étape 3 — Deux notes ensemble, puis un accord

Pour faire sonner **deux notes en même temps**, on **additionne** leurs nombres. `son_ajouter_sinus_f` s'utilise comme `son_sinus_f`, mais au lieu de **remplacer** ce qu'il y a dans le tableau, il **ajoute** son onde par-dessus.

Pour ne pas dépasser 1.0 (le son serait écrasé), on baisse le volume de chacune : deux notes à 0.4, ça fait au plus 0.8.

```kuc
IMPORT sons

taux = 8000
n = taux * 2
duo = ZEROS(n)
blocs = (n + 255) / 256
LAUNCH son_ajouter_sinus_f <<<blocs, 256>>> (duo, n, 440.0, 8000.0, 0.4)
LAUNCH son_ajouter_sinus_f <<<blocs, 256>>> (duo, n, 660.0, 8000.0, 0.4)
ECRIRE_SON("duo.wav", duo, taux)
PRINT n, "echantillons =", n / taux, "secondes"
PRINT "le plus fort (sur 100) :", INT(100.0 * son_crete_f(duo, n))
```

```text
16000 echantillons = 2 secondes
le plus fort (sur 100) : 76
```

Le deuxième `LAUNCH` n'efface pas le premier : le tableau contient les deux notes. `son_crete_f` donne le nombre le plus grand du tableau : il reste sous 100 (donc sous 1.0), le son n'est pas écrasé.

Pour un **accord**, on met trois notes. Au lieu de chercher les fréquences, `son_note_f(k)` donne la fréquence de la note qui est à `k` demi-tons au-dessus du *la* : `0` = la, `3` = do, `7` = mi, `10` = sol. Do-mi-sol, c'est l'accord de do majeur.

```kuc
IMPORT sons

taux = 8000
n = taux * 2
accord = ZEROS(n)
blocs = (n + 255) / 256
LAUNCH son_ajouter_sinus_f <<<blocs, 256>>> (accord, n, son_note_f(3), 8000.0, 0.3)
LAUNCH son_ajouter_sinus_f <<<blocs, 256>>> (accord, n, son_note_f(7), 8000.0, 0.3)
LAUNCH son_ajouter_sinus_f <<<blocs, 256>>> (accord, n, son_note_f(10), 8000.0, 0.3)
ECRIRE_SON("accord.wav", accord, taux)
PRINT "plus fort (sur 100) :", INT(100.0 * son_crete_f(accord, n))
```

```text
plus fort (sur 100) : 89
```

## Étape 4 — Une mélodie : les notes, l'une après l'autre

Une mélodie, c'est une note qui **change avec le temps**. Cette fois on écrit **notre propre kernel** : chaque peintre (thread) calcule **un seul échantillon**, le numéro `i`. Lis les lignes une par une :

| Ligne | Ce qu'elle fait |
|---|---|
| `i = blockIdx * blockDim + threadIdx` | le numéro de mon échantillon (comme au TP 2) |
| `t = FLOAT(i) / FLOAT(taux)` | à quelle **seconde** il se trouve (échantillon 4000 → 0,5 s) |
| `num = INT(t * 4.0)` | le numéro de la note : on en joue **4 par seconde** (0 pendant le premier quart de seconde, 1 pendant le suivant…) |
| `f = son_note_f(gamme[num % nb_notes])` | la fréquence de cette note, lue dans la liste `gamme` (le `%` recommence au début quand la liste est finie) |
| `son[i] = 0.5 * sin_f(6.2831853 * f * t)` | le nombre du haut-parleur à cet instant : un sinus de fréquence `f` |

(`6.2831853` est 2π : un tour complet de sinus. `f * t` compte les allers-retours depuis le début.)

La **gamme** est une liste de demi-tons au-dessus du *la* : `[0, 3, 5, 7, 10, 7, 5, 3]`.

```kuc
IMPORT maths
IMPORT sons

KERNEL melodie(FLOAT[] son, INT n, INT taux, INT[] gamme, INT nb_notes)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = FLOAT(i) / FLOAT(taux)
        num = INT(t * 4.0)
        f = son_note_f(gamme[num % nb_notes])
        son[i] = 0.5 * sin_f(6.2831853 * f * t)
    END
END

taux = 8000
n = taux * 4
gamme = [0, 3, 5, 7, 10, 7, 5, 3]
son = ZEROS(n)
LAUNCH melodie <<<(n + 255) / 256, 256>>> (son, n, taux, gamme, 8)
ECRIRE_SON("melodie_brute.wav", son, taux)
PRINT "melodie_brute.wav :", n / taux, "secondes, 16 notes"
```

```text
melodie_brute.wav : 4 secondes, 16 notes
```

Écoute `melodie_brute.wav` : on entend bien les notes, mais avec un petit « clac » à chaque changement de note. L'étape suivante le supprime.

**À toi tout de suite :** change la `gamme` (par exemple `[0, 2, 4, 5, 7, 9, 11, 12]`, une montée) et écoute.

## Étape 5 — Supprimer les « clacs » : l'enveloppe

Le « clac » vient d'une note qui commence ou finit **d'un coup**. Solution : faire **monter** le volume vite au début de chaque note et le faire **redescendre** doucement : c'est l'**enveloppe**. Deux lignes de plus dans le kernel :

- `pos = temps - FLOAT(num)` : où on en est **dans la note**, de 0.0 (début) à 1.0 (fin) ;
- `env = MIN(1.0, pos * 30.0) * (1.0 - pos)` : `MIN(1.0, pos * 30.0)` monte de 0 à 1 pendant le premier trentième de la note, puis reste à 1 ; `(1.0 - pos)` descend de 1 à 0 pendant toute la note. On multiplie les deux.

Et on multiplie le sinus par `env`. (Ici on remplace aussi `f * t` par `son_phase_f(f * t)`, qui ne garde que la partie après la virgule : c'est plus précis quand `t` devient grand. Tu peux l'ignorer, c'est juste une précaution.)

```kuc
IMPORT maths
IMPORT sons

KERNEL melodie(FLOAT[] son, INT n, INT taux, INT[] gamme, INT nb_notes)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = FLOAT(i) / FLOAT(taux)
        temps = t * 4.0
        num = INT(temps)
        pos = temps - FLOAT(num)
        f = son_note_f(gamme[num % nb_notes])
        env = MIN(1.0, pos * 30.0) * (1.0 - pos)
        son[i] = 0.5 * env * sin_f(6.2831853 * son_phase_f(f * t))
    END
END

taux = 8000
n = taux * 4
gamme = [0, 3, 5, 7, 10, 7, 5, 3]
son = ZEROS(n)
LAUNCH melodie <<<(n + 255) / 256, 256>>> (son, n, taux, gamme, 8)
ECRIRE_SON("melodie.wav", son, taux)
PRINT "melodie.wav :", n / taux, "secondes, 16 notes"
```

```text
melodie.wav : 4 secondes, 16 notes
```

Écoute `melodie.wav` : plus de « clacs ».

## Étape 6 — Une vidéo avec du son

Tu sais écrire une vidéo (TP 4) et un son (ci-dessus). Pour les **réunir** : `FERMER_VIDEO(son, taux)` ferme la vidéo **et** y met le son. Pour que la musique finisse en même temps que l'image, on calcule `n = images * taux / fps` : 40 images à 10 par seconde = 4 secondes = 32000 échantillons.

```kuc
IMPORT maths
IMPORT sons

KERNEL melodie(FLOAT[] son, INT n, INT taux, INT[] gamme, INT nb_notes)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = FLOAT(i) / FLOAT(taux)
        temps = t * 4.0
        num = INT(temps)
        pos = temps - FLOAT(num)
        f = son_note_f(gamme[num % nb_notes])
        env = MIN(1.0, pos * 30.0) * (1.0 - pos)
        son[i] = 0.5 * env * sin_f(6.2831853 * son_phase_f(f * t))
    END
END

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

taux = 8000
images = 40
fps = 10
n = images * taux / fps
gamme = [0, 3, 5, 7, 10, 7, 5, 3]
son = ZEROS(n)
LAUNCH melodie <<<(n + 255) / 256, 256>>> (son, n, taux, gamme, 8)

larg = 64
haut = 48
img = ZEROS(larg * haut)
OUVRIR_VIDEO("clip.avi", larg, haut, fps, 1)
FOR im = 0 UNTIL images
    LAUNCH barre <<<(4, 3), (16, 16)>>> (img, larg, haut, im)
    AJOUTER_IMAGE(img)
END
k = FERMER_VIDEO(son, taux)
PRINT k, "images et", n, "echantillons dans clip.avi"
```

```text
40 images et 32000 echantillons dans clip.avi
```

Le kernel `barre` est celui du **TP 4** (étape 1) : `v` est la couleur de mon pixel, 40 = le fond gris sombre, 255 = la barre blanche de 4 colonnes qui commence à `pos`. Ici `pos` vaut le numéro de l'image, donc la barre avance d'une colonne à chaque image.

Ouvre `clip.avi` : la barre avance pendant que la mélodie joue. C'est exactement ce qu'on fera pour ton film, au TP suivant.

## À toi de jouer

1. **Ta mélodie.** Invente une `gamme` de 8 notes (par exemple une montée : `[0, 2, 4, 5, 7, 9, 11, 12]`) et écoute-la (c'est le défi de l'étape 4 : ici, avec l'enveloppe).
2. **Plus vite.** Dans `melodie`, joue 8 notes par seconde au lieu de 4 (une seule ligne à changer : laquelle ?).
3. **Un écho (plus difficile).** Ajoute un écho à la mélodie avec `son_echo_f(entree, sortie, n, retard, gain)`. Astuce : `retard = taux / 4` fait revenir le son un quart de seconde plus tard ; `gain = 0.5`, moitié moins fort. L'entrée et la sortie sont deux tableaux différents.

<details>
<summary>Corrigés</summary>

**1. Ta mélodie** : on change seulement la gamme. Avec la montée :

```kuc
IMPORT maths
IMPORT sons

KERNEL melodie(FLOAT[] son, INT n, INT taux, INT[] gamme, INT nb_notes)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = FLOAT(i) / FLOAT(taux)
        temps = t * 4.0
        num = INT(temps)
        pos = temps - FLOAT(num)
        f = son_note_f(gamme[num % nb_notes])
        env = MIN(1.0, pos * 30.0) * (1.0 - pos)
        son[i] = 0.5 * env * sin_f(6.2831853 * son_phase_f(f * t))
    END
END

taux = 8000
n = taux * 4
gamme = [0, 2, 4, 5, 7, 9, 11, 12]
son = ZEROS(n)
LAUNCH melodie <<<(n + 255) / 256, 256>>> (son, n, taux, gamme, 8)
ECRIRE_SON("montee.wav", son, taux)
PRINT "montee.wav :", n / taux, "secondes"
```

```text
montee.wav : 4 secondes
```

**2. Plus vite** : une seule ligne du kernel : `temps = t * 4.0` devient `temps = t * 8.0`. (Et il y a alors 32 notes en 4 secondes.)

**3. Un écho** : on garde la mélodie dans `son`, et on écrit le résultat dans un autre tableau.

```kuc
IMPORT maths
IMPORT sons

KERNEL melodie(FLOAT[] son, INT n, INT taux, INT[] gamme, INT nb_notes)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t = FLOAT(i) / FLOAT(taux)
        temps = t * 4.0
        num = INT(temps)
        pos = temps - FLOAT(num)
        f = son_note_f(gamme[num % nb_notes])
        env = MIN(1.0, pos * 30.0) * (1.0 - pos)
        son[i] = 0.5 * env * sin_f(6.2831853 * son_phase_f(f * t))
    END
END

taux = 8000
n = taux * 4
gamme = [0, 3, 5, 7, 10, 7, 5, 3]
son = ZEROS(n)
avec_echo = ZEROS(n)
LAUNCH melodie <<<(n + 255) / 256, 256>>> (son, n, taux, gamme, 8)
LAUNCH son_echo_f <<<(n + 255) / 256, 256>>> (son, avec_echo, n, taux / 4, 0.5)
ECRIRE_SON("echo.wav", avec_echo, taux)
PRINT "echo.wav :", n / taux, "secondes"
```

```text
echo.wav : 4 secondes
```

</details>

## Si ça ne marche pas

- **Des « clacs » dans le son** : une note qui commence ou finit d'un coup. Utilise une enveloppe, comme à l'étape 3.
- **Le son est coupé ou saturé** : les valeurs doivent rester entre -1.0 et 1.0. Plusieurs notes à 0.3 ou moins.
- **Le son finit avant (ou après) l'image** : le nombre d'échantillons doit être `images * taux / fps`.
- **Rien ne joue avec `--jouer`** : c'est normal sur certains appareils ; ouvre simplement le fichier avec le lecteur du téléphone.

## Ce que tu as appris

- Un son est un tableau de nombres de -1.0 à 1.0 ; le **taux** dit combien il y en a par seconde ; la **fréquence** dit grave ou aigu.
- `son_sinus_f(sortie, n, freq, taux, amplitude)` fait une note douce ; `son_ajouter_sinus_f` ajoute une note par-dessus (accord) ; `son_note_f` donne la fréquence d'une note.
- Dans un kernel, on calcule l'échantillon `i` à partir du temps `t = i / taux` ; une enveloppe évite les « clacs ».
- `ECRIRE_SON` écrit un WAV ; `FERMER_VIDEO(son, taux)` met le son dans une vidéo.

➡ **Suite :** [TP 7 — Mon film](TP_7.md).
