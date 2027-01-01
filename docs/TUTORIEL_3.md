# Tutoriel 3 — Le son et les fréquences

Dans ce tutoriel, tu vas **fabriquer des notes**, les **écrire dans un fichier WAV**, les **relire**, puis demander à KuC **quelle note** contient un son. Il suppose que tu as lu le [tutoriel 1](TUTORIEL.md). Les outils utilisés sont dans la [bibliothèque](BIBLIOTHEQUE.md) : `sons` et `fourier`.

## Étape 1 — Un son, c'est une liste de nombres

Un haut-parleur bouge en avant et en arrière. Pour le décrire, on note **sa position à intervalles très courts** : chaque nombre s'appelle un **échantillon**, il est compris entre `-1.0` et `1.0`. Le nombre d'échantillons par seconde s'appelle le **taux** : 44100 pour un CD, 8000 pour un téléphone fixe. Un son d'une seconde à 8000 = **8000 cases**.

Chaque case se calcule sans regarder les autres : c'est un travail parfait pour un kernel, **un thread par échantillon**.

```kuc
IMPORT sons

son = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
LAUNCH son_carre_f <<<1, 8>>> (son, 8, 2.0, 8.0, 0.5)
PRINT son
LAUNCH son_gain_f <<<1, 8>>> (son, 8, 0.5)
PRINT son
```

```text
[0.5, 0.5, -0.5, -0.5, 0.5, 0.5, -0.5, -0.5]
[0.25, 0.25, -0.25, -0.25, 0.25, 0.25, -0.25, -0.25]
```

`son_carre_f(son, n, freq, taux, amp)` écrit une onde carrée de `freq` Hz, avec le taux `taux` et la hauteur `amp`. Ici : 2 Hz à 8 échantillons par seconde, donc 4 échantillons par période. `son_gain_f` multiplie tout par 0.5 : le son est deux fois moins fort.

## Étape 2 — Les notes de musique

Une note est une **fréquence** en Hertz (Hz) : le *la* du diapason fait 440 Hz. Monter de 12 demi-tons (une octave) **double** la fréquence. `son_note_f(demi_tons)` donne la fréquence de la note située à tant de demi-tons du *la* : `0` = la, `3` = do, `12` = la de l'octave au-dessus.

```kuc
IMPORT sons

PRINT INT(son_note_f(0)), INT(son_note_f(3)), INT(son_note_f(12))
```

```text
440 523 880
```

## Étape 3 — Écrire un fichier, le relire

Les fichiers WAV se lisent et s'écrivent **dans le programme principal**, comme les images : `ECRIRE_SON("nom.wav", son, taux)` écrit, `LIRE_SON("nom.wav")` rend le son, `TAUX_SON("nom.wav")` rend son taux.

```kuc
IMPORT sons

n = 8000
note = ZEROS(n)
LAUNCH son_sinus_f <<<(n + 255) / 256, 256>>> (note, n, 440.0, 8000.0, 0.5)
ECRIRE_SON("la.wav", note, 8000)

relu = LIRE_SON("la.wav")
PRINT LEN(relu), "echantillons a", TAUX_SON("la.wav"), "par seconde"
PRINT "plus fort (sur 100) :", INT(100 * son_crete_f(relu, LEN(relu)))
```

```text
8000 echantillons a 8000 par seconde
plus fort (sur 100) : 50
```

Ouvre `la.wav` avec le lecteur de ton téléphone : c'est un *la* d'une seconde. `son_sinus_f` fait l'onde la plus douce (le sinus), `son_crete_f` donne la valeur la plus forte du son.

> Le nom du fichier est **relatif** au dossier d'où tu lances le programme. KuC ne remplace jamais un `.kuc` ou un `.py`. Un WAV doit être non compressé (8 ou 16 bits) : celui d'un enregistreur de téléphone convient en général.

## Étape 4 — Quelle fréquence contient ce son ? (la FFT)

On te donne un son et on te demande : « quelle note ? ». Regarder les nombres ne sert à rien. La **transformée de Fourier** les transforme en une liste de **« combien de chaque fréquence »**. `fft_f` fait ce calcul vite, `spectre_f` donne la force de chaque fréquence, `son_pic_f` trouve la plus forte.

Deux règles : le nombre de cases doit être une **puissance de 2** (64, 1024, 4096…) et la FFT se lance dans **un seul bloc** (`<<<1, nb_threads>>>`). Un son est « réel », donc la partie imaginaire `im` commence à zéro.

```kuc
IMPORT sons
IMPORT fourier

n = 64
signal = ZEROS(n)
im = ZEROS(n)
mod = ZEROS(n)
LAUNCH son_sinus_f <<<1, 64>>> (signal, n, 8.0, 64.0, 1.0)
LAUNCH fft_f <<<1, 32>>> (signal, im, n, 1)
LAUNCH spectre_f <<<1, 64>>> (signal, im, mod, n)
PRINT "frequence trouvee :", INT(son_pic_f(mod, n, 64.0)), "Hz"
```

```text
frequence trouvee : 8 Hz
```

On a fabriqué 8 Hz, KuC retrouve 8 Hz. Le même programme, avec un vrai fichier, devient un **accordeur** : `exemples/accordeur.py` coupe un WAV en morceaux de 4096 échantillons et dit la note de chaque morceau.

```bash
python synthe3.py
python accordeur.py melodie3.wav
```

La précision de la FFT est d'une case : `taux / n` Hz (5,4 Hz pour 4096 cases à 22050). Pour mieux, `accordeur.py` utilise une **fenêtre de Hann** et une **interpolation** du pic : voir son code, il est commenté.

## Étape 5 — Filtrer : adoucir un bruit

Un **filtre** transforme un son. La **moyenne mobile** remplace chaque échantillon par la moyenne des derniers : elle efface ce qui bouge très vite (les aigus, le bruit) et garde ce qui bouge lentement.

```kuc
IMPORT sons

n = 2000
bruit = ZEROS(n)
doux = ZEROS(n)
LAUNCH son_bruit_f <<<8, 256>>> (bruit, n, 42, 1.0)
LAUNCH son_moyenne_mobile_f <<<8, 256>>> (bruit, doux, n, 8)
avant = son_rms_f(bruit, n)
apres = son_rms_f(doux, n)
IF apres < avant
    PRINT "le filtre a adouci le bruit"
END
```

```text
le filtre a adouci le bruit
```

`son_rms_f` donne le **niveau moyen** d'un son. Le filtre `son_passe_bas_f` fait un travail voisin, mais chaque échantillon dépend du précédent : il se lance donc avec **un seul thread** (`<<<1, 1>>>`).

## Étape 6 — Et maintenant ?

- Un écho, un fondu (`son_enveloppe_f`), un accord (`son_ajouter_sinus_f`) : la [bibliothèque](BIBLIOTHEQUE.md), section `sons`.
- Les images et la vidéo : [tutoriel 4](TUTORIEL_4.md).
- Les outils pour déboguer ton programme : [tutoriel 5](TUTORIEL_5.md).
