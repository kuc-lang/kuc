# TP 1 — Mon premier programme

⏱ 15 minutes · **Tu auras à la fin :** un petit programme qui calcule, répète et choisit, sans rien savoir de la programmation parallèle.

Ce TP est le début d'une série de sept : à la fin du dernier, **tu auras réalisé ta propre vidéo**, avec de la couleur, du son et ton nom en titre, entièrement écrite en KuC. Ici on commence tout doucement, avec des programmes ordinaires.

## Avant de commencer

Il te faut deux choses : le fichier `kuc.py` et un éditeur de texte (n'importe lequel). Mets les deux dans le même dossier. Pour chaque programme du TP, tu crées un fichier qui finit par `.kuc` (par exemple `tp1.kuc`), tu y recopies le programme, puis dans un terminal, **dans ce dossier** :

```bash
python kuc.py tp1.kuc
```

KuC écrit d'abord quelques lignes d'en-tête (la version, le nom du fichier), puis ce que ton programme affiche. Dans ce TP, je ne montre que ce que ton programme affiche.

> **Recopie à la main au lieu de copier-coller** : c'est comme ça qu'on retient. Si tu te trompes, KuC te dit à quelle ligne et à quelle colonne ; la section « Si ça ne marche pas » en bas t'aide.

## Étape 1 — Dire bonjour et calculer

`PRINT` affiche ce qu'on lui donne : du texte entre guillemets, ou le résultat d'un calcul.

```kuc
PRINT "Bonjour, je suis un programme KuC"
PRINT 6 * 7
```

```bash
python kuc.py tp1.kuc
```

```text
Bonjour, je suis un programme KuC
42
```

Les opérations sont `+ - * /`, et `%` donne le reste d'une division : `17 % 5` fait `2`. Attention : entre deux **entiers**, `/` donne un entier (`7 / 2` fait `3`). Pour un résultat avec virgule, écris un nombre avec un point : `7.0 / 2` fait `3.5`.

## Étape 2 — Des variables

Une **variable** est une case qui porte un nom et contient une valeur. On la crée en lui donnant une valeur avec `=`.

```kuc
prix = 250
quantite = 4
total = prix * quantite
PRINT "Total a payer :", total, "francs"
```

```text
Total a payer : 1000 francs
```

Remarque : `PRINT` accepte **plusieurs choses séparées par des virgules** et les écrit côte à côte. Change `prix` et `quantite`, relance, regarde le résultat changer.

## Étape 3 — Répéter avec `FOR`

Pour répéter, on écrit `FOR variable = début UNTIL fin` : la variable prend les valeurs de `début` jusqu'à `fin - 1` (la fin est **exclue**). Un `END` ferme la boucle.

```kuc
n = 7
FOR i = 1 UNTIL 11
    PRINT n, "x", i, "=", n * i
END
```

```text
7 x 1 = 7
7 x 2 = 14
7 x 3 = 21
7 x 4 = 28
7 x 5 = 35
7 x 6 = 42
7 x 7 = 49
7 x 8 = 56
7 x 9 = 63
7 x 10 = 70
```

Les espaces au début des lignes (les « retraits ») ne servent qu'à la lisibilité ; ce sont les `END` qui disent où finissent les blocs. Garde quand même l'habitude de décaler : tu te relis plus vite.

## Étape 4 — Choisir avec `IF`

`IF condition` fait quelque chose seulement si la condition est vraie ; `ELSE` dit quoi faire sinon. Les comparaisons s'écrivent `==` (égal), `!=` (différent), `<`, `>`, `<=`, `>=`.

```kuc
FOR i = 1 UNTIL 8
    IF i % 2 == 0
        PRINT i, "est pair"
    ELSE
        PRINT i, "est impair"
    END
END
```

```text
1 est impair
2 est pair
3 est impair
4 est pair
5 est impair
6 est pair
7 est impair
```

Un nombre est pair quand son reste dans la division par 2 est 0. Pour plus de deux cas, il existe `ELSE IF` ; pour combiner des conditions : `AND`, `OR`, `NOT`.

## Étape 5 — Une liste de nombres

Un **tableau** est une rangée de cases numérotées **à partir de 0**. On l'écrit entre crochets ; `LEN(t)` donne sa taille ; `t[2]` est la troisième case.

```kuc
notes = [12, 15, 9, 18, 6]
somme = 0
plus_grande = notes[0]
FOR k = 0 UNTIL LEN(notes)
    somme = somme + notes[k]
    IF notes[k] > plus_grande
        plus_grande = notes[k]
    END
END
PRINT "somme :", somme
PRINT "plus grande :", plus_grande
PRINT "moyenne :", FLOAT(somme) / LEN(notes)
```

```text
somme : 60
plus grande : 18
moyenne : 12.0
```

`FLOAT(somme)` transforme l'entier en nombre « à virgule » pour que la division donne un vrai résultat décimal. Tu retrouveras ces tableaux partout dans KuC : une image, un son, une vidéo sont des tableaux de nombres.

## À toi de jouer

Essaie d'abord, sans regarder les corrigés ! Chaque défi se résout en moins de dix lignes.

1. **L'escalier.** Affiche cinq lignes : `*`, puis `**`, puis `***`, jusqu'à cinq étoiles. (Astuce : `"*" * 3` écrit `***`.)
2. **La somme des carrés.** Calcule `1×1 + 2×2 + … + 10×10`.
3. **Le plus petit.** Avec la liste `[40, 7, 23, 3, 88]`, affiche le plus petit nombre et sa position (son numéro de case).

<details>
<summary>Corrigés</summary>

**1. L'escalier**

```kuc
FOR i = 1 UNTIL 6
    PRINT "*" * i
END
```

```text
*
**
***
****
*****
```

**2. La somme des carrés**

```kuc
somme = 0
FOR i = 1 UNTIL 11
    somme = somme + i * i
END
PRINT "somme des carres :", somme
```

```text
somme des carres : 385
```

**3. Le plus petit**

```kuc
t = [40, 7, 23, 3, 88]
petit = t[0]
place = 0
FOR k = 1 UNTIL LEN(t)
    IF t[k] < petit
        petit = t[k]
        place = k
    END
END
PRINT "plus petit :", petit, "a la case", place
```

```text
plus petit : 3 a la case 3
```

</details>

## Si ça ne marche pas

- **`ERREUR : [ligne 3, col 7] …`** : le message donne la ligne et la colonne. Regarde juste là, et sur la ligne d'avant (un `END` oublié se voit souvent à la ligne suivante).
- **`variable inconnue`** : tu as écrit un nom un peu différent de celui que tu as créé (`prix` et `Prix` sont deux noms différents).
- **`dans un PRINT, les valeurs se separent par une virgule`** : il manque une virgule entre deux choses à afficher.
- Un `PRINT` qui n'affiche rien : tu as peut-être oublié de relancer après avoir enregistré le fichier.

## Ce que tu as appris

`PRINT`, les calculs `+ - * / %`, les variables, `FOR … UNTIL … END`, `IF / ELSE / END`, les comparaisons, les tableaux `[…]`, `LEN`, `FLOAT`.

➡ **Suite :** [TP 2 — Mon premier kernel](TP_2.md), où des milliers de « peintres » travaillent en même temps.
