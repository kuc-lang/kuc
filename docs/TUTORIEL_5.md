# Tutoriel 5 — Les outils pour comprendre ton programme

Quand un programme KuC ne donne pas ce que tu attends, quatre outils t'aident. Chacun se lance avec `python kuc.py` et un nom de fichier. On utilise le programme `somme.kuc` :

```kuc
KERNEL somme(INT[] a, INT n)
    total = 0
    FOR i = 0 UNTIL n
        total = total + i
    END
    IF total > 3
        a[threadIdx.x] = total
    END
END

a = ZEROS(4)
LAUNCH somme <<<1, 4>>> (a, 4)
PRINT a
```

```text
[6, 6, 6, 6]
```

## 1. `--verifier` : chercher les soupçons avant de lancer

```bash
python kuc.py somme.kuc --verifier
```

```text
verifier : rien de suspect trouve (ce n'est pas une preuve : un test reste necessaire).
```

Il lit le programme **sans l'exécuter** et signale : un kernel jamais lancé, une fonction jamais appelée, un `IMPORT` inutile, une variable ou un paramètre inutilisé, **tous les threads qui écrivent la même case** (une course probable), un `SYNC` dans un `IF` qui dépend du thread, une boucle sans fin, une division par zéro écrite en clair. Ce sont des **soupçons**, pas des preuves : c'est le lancement du programme qui tranche.

Essaie sur ce programme (`suspect.kuc`). Il est volontairement mauvais : huit threads écrivent dans la même case.

<!-- erreur-voulue -->
```kuc
IMPORT maths

KERNEL compter(INT[] c, INT n)
    c[0] = c[0] + 1
END

KERNEL jamais_lance(INT[] a)
    a[0] = 1
END

c = ZEROS(1)
LAUNCH compter <<<1, 8>>> (c, 8)
PRINT c
```

```text
ERREUR : [ligne 4, col 12 | bloc 0, thread 1] course de donnees sur c[0] : ecrit par bloc 0, thread 0 / lu par bloc 0, thread 1 (aucun SYNC entre les deux)
```

Le lancement trouve la course (c'est lui l'arbitre). `--verifier` la voyait **avant** de lancer, avec d'autres remarques :

```bash
python kuc.py suspect.kuc --verifier
```

```text
ligne 1, col 1 : attention : IMPORT maths : aucune de ses fonctions ou de ses kernels n'est utilisee
      IMPORT maths
ligne 3, col 1 : attention : le parametre 'n' de kernel 'compter' n'est jamais utilise
      KERNEL compter(INT[] c, INT n)
ligne 4, col 5 : attention : tous les threads ecrivent la meme case c[...] : course probable. Ecris c[threadIdx.x] (une case par thread), ou ATOMIC_ADD, ou garde un seul thread avec IF threadIdx.x == 0
      c[0] = c[0] + 1
ligne 7, col 1 : attention : le kernel 'jamais_lance' n'est jamais lance (aucun LAUNCH jamais_lance ...)
      KERNEL jamais_lance(INT[] a)
ligne 8, col 5 : attention : tous les threads ecrivent la meme case a[...] : course probable. Ecris a[threadIdx.x] (une case par thread), ou ATOMIC_ADD, ou garde un seul thread avec IF threadIdx.x == 0
      a[0] = 1

verifier : 5 point(s) a regarder. Ce sont des soupcons, pas des preuves : lance le programme (le detecteur de courses est l'arbitre).
```

Cinq points : l'`IMPORT maths` jamais utilisé, le paramètre `n` jamais lu, la course sur `c[0]`, le kernel `jamais_lance`, et sa case `a[0]`. Le code de sortie est 1 quand il trouve quelque chose, 0 sinon (utile dans un script).

## 2. `--formater` : ranger le programme

```bash
python kuc.py somme.kuc --formater
```

Affiche le programme avec **4 espaces par niveau** et **une instruction par ligne**. Il accepte même un programme écrit sur une seule ligne :

```text
KERNEL somme(INT[] a, INT n) total = 0 FOR i = 0 UNTIL n total = total + i END IF total > 3 a[threadIdx.x] = total END END a = ZEROS(4) LAUNCH somme <<<1, 4>>> (a, 4) PRINT a
```

Ce texte (écrit sur une seule ligne dans un fichier) devient le programme `somme.kuc` du début (aux lignes vides près). Avec `--formater-ecrire`, KuC **réécrit le fichier** et garde l'ancien dans `somme.kuc.avant`. Le formateur vérifie que les « mots » du programme sont les mêmes avant et après (seule la mise en page change) ; si le programme **ne se lit pas** (par exemple `0FOR` collé), il montre l'erreur et refuse : il ne range que ce qui est correct.

## 3. `--pas-a-pas` : suivre un thread ligne par ligne

```bash
python kuc.py somme.kuc --pas-a-pas=2 --point=7
```

`=2` : on suit le **thread 2** (le premier kernel lancé). `--point=7` : on s'arrête à la **ligne 7**. À l'invite `pas>` :

| Tu tapes | Effet |
|---|---|
| Entrée (ou `n`) | exécute la ligne montrée, s'arrête à la suivante |
| `v` | montre les variables de ce thread |
| `p total` | calcule une expression (`p a[2]`, `p i * 2`) |
| `b 5` / `d 5` | pose / enlève un point d'arrêt ligne 5 |
| `l` | liste le programme avec la ligne en cours |
| `c` | continue jusqu'au prochain point d'arrêt (ou la fin) |
| `q` | quitte le pas-à-pas : le programme continue normalement |
| `h` | l'aide |

Dans notre exemple, KuC s'arrête avant `a[threadIdx.x] = total`. Tape `v` : le thread voit `total = 6`. Tape Entrée : la ligne s'exécute et KuC montre ce qui a changé (`a[2] = 6 (avant : 0)`).

Ce que l'outil **ne fait pas** : il suit **un** thread d'**un** kernel dans l'émulateur ; il ne suit pas le programme principal. Un point d'arrêt sur un `END` ou une ligne vide est déplacé ou signalé.

## 4. `--console` : essayer une ligne

```bash
python kuc.py --console
```

Tu tapes du KuC ligne par ligne ; les variables et les kernels restent d'une ligne à l'autre. Un nombre ou une expression seule s'affiche (comme `PRINT`). Les blocs (`KERNEL`, `IF`, `WHILE`, `FOR`) se terminent à leur `END`. Commandes : `:vars`, `:kernels`, `:effacer`, `:charger fichier.kuc`, `:aide`, `:quitter` (les mots `aide` et `quitter` marchent aussi sans les deux-points).

```text
kuc> x = 3
kuc> x * 10
30
kuc> x % 2
1
kuc> :vars
  x = 3
```

## 5. `--tester-bibliotheque` : emulateur contre C, sur toute la bibliothèque

```bash
python kuc.py --tester-bibliotheque
python kuc.py --tester-bibliotheque sons fourier --essais=5 --graine=7
```

Pour chaque kernel et chaque `FUNC` des modules `IMPORT`, KuC fabrique des entrées au hasard (la même graine redonne les mêmes), fait le calcul dans l'émulateur **et** dans le C, puis compare : exactement pour les entiers, à 1e-9 près pour les décimaux. Il affiche une ligne par module et un total. Il faut un compilateur C (gcc ou clang) ; sans lui, KuC le dit.

Si une différence apparaît, KuC cherche un **cas réduit** : les entrées les plus simples qui montrent encore l'écart, pour que tu puisses le lire et le recopier dans un test. Code de sortie : 0 = aucun écart, 1 = au moins un écart.

Ce que l'outil **ne fait pas** : des entrées au hasard cherchent des écarts, elles ne prouvent pas qu'il n'y en a pas. Les cas où les deux côtés s'arrêtent (une FFT dont la taille n'est pas une puissance de 2, un entier trop grand) sont comptés à part, comme « non comparés ».

## 6. `--delai` et `--memoire` : un bac à sable pour tes essais

Un programme qui tourne trop longtemps, ou qui demande trop de mémoire, peut bloquer le téléphone. Tu peux lui mettre des limites :

```bash
python kuc.py --delai=30 programme.kuc
python kuc.py --c --memoire=512 programme.kuc
```

- `--delai=SECONDES` : un `LAUNCH` qui dépasse ce temps est **arrêté** (dans l'émulateur comme en C) avec un message qui dit comment monter la limite. C'est le temps d'**un** `LAUNCH`, pas du programme entier ; la compilation gcc n'est pas comptée. Nombres décimaux permis (`--delai=0.5`).
- `--memoire=MO` : le programme **C** ne peut pas dépasser ce nombre de Mo (au moins 64). Si la limite est atteinte, il s'arrête et KuC t'en parle. Ça ne limite pas la mémoire de Python.
- `0` veut dire « aucune limite », et c'est le défaut : sans option, rien ne change. Aussi : `KUC_DELAI=30`, `KUC_MEMOIRE=512`, ou `kuc.Session(source, delai=30, memoire=512)`.

## 7. `--jouer` : écouter un son sans quitter KuC

```bash
python kuc.py --lecteurs-audio        # quels moyens de jouer un son existent sur cet appareil ?
python kuc.py --jouer accord.wav      # joue le fichier
```

Depuis Python : `kuc.jouer("accord.wav")`, ou `kuc.jouer(mon_son, 44100)` avec une liste de nombres de -1.0 à 1.0. KuC essaie, dans l'ordre : ta propre commande (variable `KUC_LECTEUR`), sur Android `pyjnius` (AudioTrack, puis MediaPlayer), `termux-media-player` et `am start`, `pygame` s'il est installé, sur Windows `winsound`, ailleurs `afplay`, `paplay`, `aplay`, `play`, `ffplay`, `mpv`, `cvlc`. Le premier qui marche joue ; si tous échouent, le message donne le texte exact de chaque erreur.

**Pydroid3 (testé sur un Tecno Camon 19) :** dans le **Terminal**, aucun moyen ne marche (`pyjnius` répond « No JNIEnv », `am start` est refusé, `pygame` ne démarre pas). Avec le bouton **▶ de l'éditeur** et un programme dont une ligne est `import pygame`, **le son joue**. Installe `pygame` (menu *Pip*), puis lance `exemples/jouer_un_son.py` ou `exemples/spectre_son.py` avec ▶. Sans la ligne `import pygame` dans le programme lancé, Pydroid3 ne donne pas accès au son. Donc `python kuc.py --jouer a.wav` tapé dans le Terminal ne joue pas sur Pydroid3.

**Les autres appareils (PC, Linux, Mac, Termux) :** les lecteurs habituels sont écrits d'après leur documentation et n'ont pas été essayés sur ces machines. Si rien ne se joue, ton fichier WAV est quand même écrit : ouvre-le avec ta galerie ou ton lecteur de musique. Tu peux aussi donner ta commande : `KUC_LECTEUR="ta_commande {fichier}"` (`{fichier}` est remplacé par le nom du fichier ; sans `{fichier}`, le nom est ajouté à la fin).

## Pour aller plus loin : la limite de tours

Une boucle qui dépasse un million de tours est arrêtée (« boucle infinie probable »). Pour un calcul long **voulu**, monte la limite : `python kuc.py prog.kuc --tours-max=50000000` (ou `0` : aucune limite), ou `tours_max=` dans `Session`. Le [guide](GUIDE_KUC.md) décrit le reste. Pour les mathématiques (complexes, équations différentielles, systèmes), voir le [tutoriel 6](TUTORIEL_6.md).
