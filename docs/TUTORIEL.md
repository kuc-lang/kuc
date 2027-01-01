# Ton premier programme KuC (en 10 minutes)

Ce tutoriel est pour ceux qui n'ont **jamais** programmé, ou qui ne connaissent **rien** aux GPU. On avance **pas à pas**, avec des exemples que tu peux lancer toi-même. Pour les mots techniques, il y a le [glossaire](GLOSSAIRE.md).

## Étape 0 — C'est quoi un GPU, et pourquoi c'est utile ?

Imagine que tu dois **peindre 1000 murs**.

- **Le CPU** (le processeur de ton téléphone) = **un peintre très rapide, mais seul**. Il peint un mur à la fois.
- **Le GPU** (le processeur graphique) = **1000 peintres**, un peu plus lents chacun, mais qui peignent **tous en même temps**.

Le GPU est bien plus rapide pour les tâches **répétitives** : peindre 1000 murs, faire 1000 additions, éclaircir 1 000 000 de pixels.

**KuC** est un langage qui te permet de **donner une consigne à tous ces peintres** à la fois. Cette consigne s'appelle un **KERNEL**. Chaque peintre s'appelle un **thread**. Même sans GPU, KuC les simule sur ton téléphone : c'est l'**émulateur**.

## Étape 1 — Le programme le plus simple

Crée un fichier `bonjour.kuc` :

```kuc
KERNEL salut()
    PRINT threadIdx
END

LAUNCH salut <<<1, 4>>> ()
```

Ce que ça fait :

1. `KERNEL salut()` : « Je crée une consigne qui s'appelle `salut`. »
2. `PRINT threadIdx` : « Chaque peintre dit son numéro. »
3. `LAUNCH salut <<<1, 4>>> ()` : « Je lance **1 équipe** de **4 peintres**. »

Lance-le :

```bash
python kuc.py bonjour.kuc
```

Tu vois (après quelques lignes d'en-tête) :

```text
[LAUNCH salut] 1 bloc(s) x 4 thread(s) = 4 threads
  [bloc 0, thread 0] 0
  [bloc 0, thread 1] 1
  [bloc 0, thread 2] 2
  [bloc 0, thread 3] 3
```

Tu viens de faire ton premier programme parallèle : 4 peintres ont dit leur numéro.

> **À savoir : les retraits sont libres.** Les espaces au début des lignes ne servent qu'à la lisibilité : KuC les **ignore**. Ce sont les mots `END` qui ferment les blocs (`KERNEL`, `IF`, `WHILE`, `FUNC`). Tu peux donc indenter comme tu veux, ou pas du tout ; on met 4 espaces par habitude, parce que c'est plus facile à relire.

## Étape 2 — Additionner deux tableaux

Crée `addition.kuc` :

```kuc
IMPORT vecteurs

a = [1, 2, 3, 4]
b = [10, 20, 30, 40]
c = ZEROS(4)
LAUNCH add_i <<<1, 4>>> (a, b, c, 4)
PRINT c
```

1. `IMPORT vecteurs` : « Je charge la boîte à outils des vecteurs » (la consigne `add_i` y est déjà écrite).
2. `a` et `b` : deux tableaux de nombres.
3. `c = ZEROS(4)` : un tableau de 4 zéros, qui recevra le résultat.
4. `LAUNCH add_i <<<1, 4>>> (a, b, c, 4)` : « 4 peintres : le peintre n additionne `a[n]` et `b[n]` et écrit dans `c[n]`. »
5. `PRINT c` : on affiche le résultat.

```bash
python kuc.py addition.kuc
```

```text
[LAUNCH add_i] 1 bloc(s) x 4 thread(s) = 4 threads
[11, 22, 33, 44]
```

Quatre additions ont été faites en même temps.

## Étape 3 — Faire une somme avec un tableau blanc

Les peintres d'une même équipe peuvent partager un **tableau blanc** (la mémoire `SHARED`). Mais attention : avant de lire ce que les autres ont écrit, il faut attendre qu'ils aient fini. C'est le rôle du **feu rouge** `SYNC`.

Crée `somme.kuc` :

```kuc
KERNEL somme(INT[] a, INT[] r)
    SHARED INT partiel[4]
    partiel[threadIdx] = a[threadIdx]
    SYNC
    IF threadIdx == 0
        total = 0
        k = 0
        WHILE k < 4
            total = total + partiel[k]
            k = k + 1
        END
        r[0] = total
    END
END

a = [1, 2, 3, 4]
r = ZEROS(1)
LAUNCH somme <<<1, 4>>> (a, r)
PRINT r[0]
```

1. `SHARED INT partiel[4]` : le tableau blanc de l'équipe, 4 cases.
2. `partiel[threadIdx] = a[threadIdx]` : chaque peintre écrit sa valeur dans **sa** case.
3. `SYNC` : tout le monde s'arrête et attend que tous aient écrit.
4. `IF threadIdx == 0` : **seul** le peintre 0 continue.
5. `WHILE k < 4` : il additionne les 4 cases.
6. `r[0] = total` : il écrit le résultat.

```bash
python kuc.py somme.kuc
```

```text
[LAUNCH somme] 1 bloc(s) x 4 thread(s) = 4 threads
10
```

## Étape 4 — Quand deux peintres se bousculent

Que se passe-t-il si **tous** les peintres écrivent dans la **même** case ? Sur un vrai GPU, les peintres ne passent pas dans un ordre fixe : **le résultat dépend de qui passe en dernier, donc il est imprévisible** (il peut changer d'une exécution à l'autre, et rien ne prévient). C'est une **course de données**, le bug classique du calcul parallèle. KuC la **détecte** et te l'explique.

<!-- erreur-voulue -->
```kuc
KERNEL gagnant(INT[] sortie)
    sortie[0] = threadIdx
END

s = [0, 0, 0, 0]
LAUNCH gagnant <<<1, 4>>> (s)
PRINT s
```

```text
[LAUNCH gagnant] 1 bloc(s) x 4 thread(s) = 4 threads
ERREUR : [ligne 2, col 5 | bloc 0, thread 1] course de donnees sur sortie[0] : ecrit par bloc 0, thread 0 / ecrit par bloc 0, thread 1 (aucun SYNC entre les deux)
```

La correction : chaque peintre écrit dans **sa** case, `sortie[threadIdx] = threadIdx`.

## Étape 5 — Et maintenant ?

Tu sais écrire une consigne, la lancer, partager un tableau blanc et éviter une course. Pour aller plus loin :

- [**Tutoriel 2**](TUTORIEL_2.md) : `ATOMIC`, `SYNC`, `SHARED`, les warps et les grilles 2D, chacun présenté par **le problème qu'il résout**.
- [**Tutoriel 3**](TUTORIEL_3.md) (le son et la FFT), [**tutoriel 4**](TUTORIEL_4.md) (images animées et vidéo) et [**tutoriel 5**](TUTORIEL_5.md) (les outils pour comprendre un programme : `--verifier`, `--pas-a-pas`, `--formater`, `--console`) ; [**tutoriel 6**](TUTORIEL_6.md) : les mathématiques (complexes, équations différentielles, racines, systèmes).
- Quand tu fais une faute de frappe, KuC propose le bon mot (« Tu voulais peut-être 'total' ? »). Un programme qui ne marche pas : `python kuc.py prog.kuc --verifier` cherche les soupçons avant de lancer.
- [**La bibliothèque**](BIBLIOTHEQUE.md) : le mode d'emploi de chaque `IMPORT`, avec un exemple pour chacun.
- `python kuc.py --exemples` écrit 27 exemples dans `exemples/`, du plus simple au plus complexe.
- `python kuc.py --aide` (ou `--help`, ou `-h`) liste les commandes.
- `python kuc.py --c addition.kuc` : le même programme, traduit en C (plus rapide sur de gros tableaux).
- `python kuc.py --comparer addition.kuc` : vérifie que l'émulateur et le C donnent le **même** résultat.
- Le [guide](GUIDE_KUC.md) détaille tout le langage.
