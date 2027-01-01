# TP 2 — Mon premier kernel : des milliers de peintres

⏱ 20 minutes · **Tu auras à la fin :** un programme où mille « peintres » travaillent en même temps, chacun sur sa case.

## L'idée

Imagine un grand mur à peindre, divisé en mille cases numérotées. Tu peux le peindre case après case, tout seul : c'est ce que fait un programme ordinaire (comme au TP 1). Ou tu peux embaucher **mille peintres**, donner à chacun la même consigne (« peins ta case ») et leur dire de commencer ensemble. Chaque peintre se reconnaît à son **numéro**.

En KuC :

- la **consigne** s'appelle un **kernel** (`KERNEL … END`) ;
- les **peintres** s'appellent des **threads** ;
- le mot `threadIdx` donne à chaque peintre son **numéro** ;
- `LAUNCH` embauche les peintres et les met au travail.

## Étape 1 — Dix peintres, dix carrés

Crée `tp2.kuc` :

```kuc
KERNEL carre(INT[] t)
    i = threadIdx
    t[i] = i * i
END

t = ZEROS(10)
LAUNCH carre <<<1, 10>>> (t)
PRINT t
```

```bash
python kuc.py tp2.kuc
```

```text
[0, 1, 4, 9, 16, 25, 36, 49, 64, 81]
```

Ligne par ligne :

1. `KERNEL carre(INT[] t)` : « Voici une consigne qui s'appelle `carre`. Elle reçoit un tableau d'entiers (`INT[]`) qu'elle appelle `t`. »
2. `i = threadIdx` : « Mon numéro de peintre, je le note `i`. »
3. `t[i] = i * i` : « Dans **ma** case du tableau, j'écris mon numéro au carré. »
4. `t = ZEROS(10)` : un tableau de 10 cases, toutes à 0.
5. `LAUNCH carre <<<1, 10>>> (t)` : « Lance la consigne `carre` avec **1 équipe** (un *bloc*) de **10 peintres**, sur le tableau `t`. »

> En lançant le programme, tu verras aussi une ligne qui commence par `[LAUNCH carre]` : c'est KuC qui te dit ce qu'il a lancé. Je ne la montre plus dans la suite du TP.

Chaque peintre a écrit dans sa case, **en même temps** que les autres : personne n'a attendu son voisin.

## Étape 2 — Plus de peintres : les équipes

Un kernel peut mobiliser des milliers de peintres. On les organise en **équipes** (des *blocs*) de même taille. `<<<4, 256>>>` veut dire « 4 équipes de 256 peintres » : 1024 peintres en tout. Le numéro de **peintre dans son équipe** est `threadIdx` ; le numéro de **l'équipe** est `blockIdx` ; la taille d'une équipe est `blockDim`. Le numéro de peintre **sur tout le mur** est donc :

`i = blockIdx * blockDim + threadIdx`

Si on veut seulement 1000 cases alors qu'il y a 1024 peintres, les 24 derniers n'ont pas de case : on leur dit de ne rien faire avec `IF i < n`. C'est la **garde**, un réflexe à prendre pour tous tes kernels.

```kuc
KERNEL carre(INT[] t, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t[i] = i * i
    END
END

n = 1000
t = ZEROS(n)
LAUNCH carre <<<4, 256>>> (t, n)
PRINT "case 0 :", t[0]
PRINT "case 31 :", t[31]
PRINT "case 999 :", t[999]
```

```text
case 0 : 0
case 31 : 961
case 999 : 998001
```

`999 × 999 = 998001` : le dernier peintre a bien fait son travail.

## Étape 3 — Sans la garde : ce que KuC te dit

Voyons ce qui arrive si on oublie la garde. Les peintres 1000 à 1023 écrivent dans des cases qui n'existent pas.

<!-- erreur-voulue -->
```kuc
KERNEL carre(INT[] t)
    i = blockIdx * blockDim + threadIdx
    t[i] = i * i
END

t = ZEROS(1000)
LAUNCH carre <<<4, 256>>> (t)
PRINT t[999]
```

```text
ERREUR : [ligne 3, col 5 | bloc 3, thread 232] acces hors limites : indice 1000 pour un tableau de taille 1000
  3 |     t[i] = i * i
    |     ^
```

Sur un vrai GPU, cette erreur donnerait des résultats faux ou un plantage sans explication. KuC, lui, **s'arrête et te montre qui s'est trompé** : le bloc, le thread, la ligne, la colonne. Garde ce réflexe : *quand KuC refuse un programme, c'est qu'il t'évite un bug difficile à trouver.*

## Étape 4 — Donner des réglages au kernel

Un kernel peut recevoir des nombres en plus des tableaux. Ici, un `facteur` :

```kuc
KERNEL multiples(INT[] t, INT n, INT facteur)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t[i] = i * facteur
    END
END

t = ZEROS(8)
LAUNCH multiples <<<1, 8>>> (t, 8, 5)
PRINT t
LAUNCH multiples <<<1, 8>>> (t, 8, 100)
PRINT t
```

```text
[0, 5, 10, 15, 20, 25, 30, 35]
[0, 100, 200, 300, 400, 500, 600, 700]
```

On peut lancer le même kernel autant de fois qu'on veut, avec des réglages différents : c'est la base de tout ce qui suit (une image est un kernel lancé 30 fois avec un `t` différent).

## À toi de jouer

1. **Les cubes.** Écris un kernel qui met `i × i × i` dans la case `i`, pour 20 cases. Affiche le tableau.
2. **Pairs et impairs.** Un kernel qui écrit `1` dans les cases de numéro pair et `0` dans les autres (pour 12 cases). Astuce : `IF i % 2 == 0`.
3. **Une table.** Réécris la table de multiplication de 7 du TP 1 avec un kernel : le peintre `i` écrit `7 × i`, pour `i` de 0 à 10.

<details>
<summary>Corrigés</summary>

**1. Les cubes**

```kuc
KERNEL cube(INT[] t, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t[i] = i * i * i
    END
END

t = ZEROS(20)
LAUNCH cube <<<1, 32>>> (t, 20)
PRINT t
```

```text
[0, 1, 8, 27, 64, 125, 216, 343, 512, 729, 1000, 1331, 1728, 2197, 2744, 3375, 4096, 4913, 5832, 6859]
```

**2. Pairs et impairs**

```kuc
KERNEL parite(INT[] t, INT n)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        IF i % 2 == 0
            t[i] = 1
        ELSE
            t[i] = 0
        END
    END
END

t = ZEROS(12)
LAUNCH parite <<<1, 16>>> (t, 12)
PRINT t
```

```text
[1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0]
```

**3. Une table**

```kuc
KERNEL table(INT[] t, INT n, INT base)
    i = blockIdx * blockDim + threadIdx
    IF i < n
        t[i] = base * i
    END
END

t = ZEROS(11)
LAUNCH table <<<1, 16>>> (t, 11, 7)
PRINT t
```

```text
[0, 7, 14, 21, 28, 35, 42, 49, 56, 63, 70]
```

</details>

## Si ça ne marche pas

- **`acces hors limites`** : un peintre écrit dans une case qui n'existe pas. Il manque sans doute la garde `IF i < n`, ou `n` est plus grand que la taille du tableau.
- **`variable inconnue` dans un kernel** : un kernel **ne voit pas** les variables du programme principal. Tout ce dont il a besoin doit lui être passé entre les parenthèses de `LAUNCH`.
- **`kernel inconnu`** : le nom après `LAUNCH` n'est pas celui d'un `KERNEL` écrit plus haut. Les majuscules comptent.
- **`course de donnees`** : deux peintres écrivent (ou un écrit et un lit) la même case sans s'être mis d'accord. Chaque peintre doit écrire **dans sa propre case** ; le [tutoriel 2](TUTORIEL_2.md) explique comment faire quand on a vraiment besoin de partager.

## Ce que tu as appris

`KERNEL … END`, `LAUNCH nom <<<équipes, peintres>>> (arguments)`, `threadIdx`, `blockIdx`, `blockDim`, le numéro global `i = blockIdx * blockDim + threadIdx`, la garde `IF i < n`, `ZEROS`, les réglages passés au kernel, et la façon dont KuC t'arrête quand un peintre sort de son mur.

➡ **Suite :** [TP 3 — Dessiner](TP_3.md) : un peintre par pixel, et tes premières images.
