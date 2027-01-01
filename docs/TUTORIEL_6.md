# Tutoriel 6 — Les mathématiques : complexes, équations différentielles, racines, systèmes

Ici tu vas calculer avec des **nombres complexes**, suivre une **équation différentielle**, trouver **toutes les racines** d'un polynôme et **résoudre un système** d'équations. Il suppose que tu as lu le [tutoriel 1](TUTORIEL.md). Les outils sont dans la [bibliothèque](BIBLIOTHEQUE.md) : `complexes`, `equadiff`, `calcul`, `polynomes`, `algebre`.

Une précision pour ce tutoriel : le langage a aussi un vrai type `COMPLEX` dans les kernels (depuis la 2.39, voir le [guide](GUIDE_KUC.md)). Ici, on utilise la **bibliothèque** `complexes`, où un nombre `a + b i` s'écrit avec **deux nombres** `(a, b)`, et une liste de complexes avec **deux tableaux** : `re` (les parties réelles) et `im` (les parties imaginaires).

## Étape 1 — Multiplier des complexes

`(1 + 2i)(3 + 4i) = 3 + 4i + 6i + 8i² = -5 + 10i`, car `i² = -1`. Pour en multiplier trois paires d'un coup, un thread par paire :

```kuc
IMPORT complexes

# deux listes de 3 complexes : a = (1+2i, 0+1i, 2+0i) et b = (3+4i, 0+1i, 0-1i)
ar = [1.0, 0.0, 2.0]
ai = [2.0, 1.0, 0.0]
br = [3.0, 0.0, 0.0]
bi = [4.0, 1.0, -1.0]
cr = ZEROS(3)
ci = ZEROS(3)
LAUNCH c_mul_f <<<1, 4>>> (ar, ai, br, bi, cr, ci, 3)
PRINT cr
PRINT ci
```

```text
[-5.0, -1.0, 0.0]
[10.0, 0.0, -2.0]
```

Les trois produits sont `-5 + 10i`, `-1` (car `i · i = -1`) et `-2i` (car `2 · (-i)`).

## Étape 2 — Le chaos : l'attracteur de Lorenz

Une équation différentielle donne la **vitesse** d'un système en fonction de son état ; on avance par petits pas de temps `h`. La méthode **Runge-Kutta 4** (`_rk4_`) est bien plus précise que celle d'Euler. Le module contient des systèmes classiques, dont celui de **Lorenz** (le « papillon » de la météo).

Test célèbre : on lance **deux** départs qui diffèrent d'un milliardième, et on regarde leur écart un peu plus tard.

```kuc
IMPORT equadiff

# deux departs de Lorenz presque identiques : ils different de 0.000000001 au depart
x = [1.0, 1.000000001]
y = [1.0, 1.0]
z = [1.0, 1.0]
LAUNCH lorenz_rk4_f <<<1, 4>>> (x, y, z, 2, 10.0, 28.0, 2.6666666666666665, 0.005, 1)
PRINT ABS(x[1] - x[0])
LAUNCH lorenz_rk4_f <<<1, 4>>> (x, y, z, 2, 10.0, 28.0, 2.6666666666666665, 0.005, 11999)
PRINT ABS(x[1] - x[0])
```

```text
9.544907086933563e-10
12.268500061531176
```

Après un seul pas, l'écart est toujours de l'ordre du milliardième. Après 12 000 pas (60 unités de temps), il vaut **12** : les deux trajectoires n'ont plus rien à voir. C'est ça, le chaos : une toute petite différence au départ devient énorme. Les chiffres exacts dépendent de l'ordre des opérations, que KuC garde identique dans l'émulateur et en C.

Pour `y' = A y` avec **n'importe quelle** matrice `A`, utilise `euler_lineaire_f` ou `rk4_lineaire_f` (voir la [bibliothèque](BIBLIOTHEQUE.md)). Un thread = un système : tu peux calculer des milliers de conditions initiales en même temps.

## Étape 3 — Toutes les racines d'un polynôme

Le polynôme `x² + 1` n'a **aucune racine réelle** (un carré n'est jamais négatif), mais il a deux racines complexes : `i` et `-i`. Le kernel `racines_poly_f` les trouve toutes. Les coefficients vont **du plus petit au plus grand degré** : `1 + 0·x + 1·x²` s'écrit `[1.0, 0.0, 1.0]`.

```kuc
IMPORT polynomes

# x^2 + 1 n'a aucune racine reelle, mais deux racines complexes : i et -i
c = [1.0, 0.0, 1.0]
re = ZEROS(2)
im = ZEROS(2)
LAUNCH racines_poly_f <<<1, 4>>> (c, 2, re, im, 100)
PRINT re
PRINT im
```

```text
[0.0, 0.0]
[1.0, -1.0]
```

Les deux racines sont `0 + 1i` et `0 - 1i`. Le kernel utilise **un seul bloc** (les threads doivent se synchroniser à chaque tour) : prends au moins autant de threads que le degré.

## Étape 4 — Un système d'équations

`2x + y = 5` et `x + 3y = 10` s'écrit avec une matrice `A = [[2, 1], [1, 3]]` et un second membre `b = [5, 10]`. `resoudre_f` utilise l'élimination de Gauss, rend la solution et le **déterminant** (un déterminant nul veut dire « pas de solution unique »).

```kuc
IMPORT algebre

# 2 x + y = 5  et  x + 3 y = 10
a = [2.0, 1.0, 1.0, 3.0]
b = [5.0, 10.0]
x = ZEROS(2)
det = ZEROS(1)
LAUNCH resoudre_f <<<1, 4>>> (a, b, x, det, 2)
PRINT x
PRINT det
```

```text
[1.0, 3.0]
[5.0]
```

Solution : `x = 1`, `y = 3` ; déterminant `2·3 - 1·1 = 5`. Attention : `a` et `b` sont **modifiés** par le kernel (fais-en des copies si tu en as encore besoin).

## Étape 5 — Une valeur propre

Une matrice étire certaines directions : les facteurs d'étirement sont ses **valeurs propres**. La méthode des puissances trouve la plus grande en valeur absolue : on multiplie un vecteur par la matrice, encore et encore, en le renormalisant.

```kuc
IMPORT algebre

# la plus grande valeur propre de [[2, 1], [1, 3]] est (5 + racine de 5) / 2 = 3.6180339887...
a = [2.0, 1.0, 1.0, 3.0]
v = [1.0, 1.0]
w = ZEROS(2)
lam = ZEROS(1)
LAUNCH puissances_f <<<1, 4>>> (a, v, w, lam, 2, 100)
PRINT lam
```

```text
[3.6180339887498953]
```

C'est `(5 + √5) / 2 = 3.6180339887498949…` : l'écart est de l'ordre de 4·10⁻¹⁶, l'arrondi du calcul.

## Étape 6 — Les démos (des vidéos avec du son)

Trois scripts du dossier `exemples/` utilisent ces modules ; chacun écrit un fichier AVI (JPEG, que les galeries lisent) :

- `python fractale_zoom.py` : zoom de 10 000 fois dans la fractale de Mandelbrot, calculé avec `complexes`, avec une note qui monte de deux octaves pendant la descente. `python fractale_zoom.py julia` : la fractale de Julia dont la constante `c` fait un tour de cercle.
- `python lorenz_video.py` : 3 000 trajectoires de Lorenz calculées en parallèle avec `equadiff`, parties d'une boule de rayon 0,001. On voit d'abord un point, puis le chaos les répartit sur tout le papillon ; la note monte de 220 à 440 Hz quand le nuage s'étale.
- `python mesure_video.py` : mesure où passe le temps quand on fabrique une vidéo (calcul en C, transfert des tableaux, `garder()`, écriture AVI brut ou JPEG).

## Pour vérifier tes propres calculs

`python kuc.py --tester-bibliotheque polynomes algebre` compare l'émulateur et le C sur ces modules avec des entrées au hasard ([tutoriel 5](TUTORIEL_5.md)). Les limites sont dites dans la [bibliothèque](BIBLIOTHEQUE.md) : un seul bloc pour `resoudre_f`, `inverse_f`, `puissances_f` et `racines_poly_f`, pas de racine multiple garantie, pas de matrices énormes.
