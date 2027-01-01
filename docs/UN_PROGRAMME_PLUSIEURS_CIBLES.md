# Un même programme, plusieurs cibles

Un programme KuC s'écrit **une seule fois**. Ensuite, KuC peut le faire tourner de plusieurs façons : dans l'**émulateur**, en **C** sur le processeur (un cœur, ou tous), et en **OpenCL**, le langage que comprennent la plupart des GPU. Cette page montre comment, avec un seul petit programme, et dit **ce qui est vérifié et ce qui ne l'est pas**.

## À qui s'adresse cette page

Cette page suppose que tu as déjà fait au moins les **TP 1 à 3** ([TP.md](TP.md)) : tu sais écrire un kernel, le lancer avec `LAUNCH`, et tu sais ce que veulent dire `blockIdx`, `threadIdx` et `<<<blocs, threads>>>`. Si ce n'est pas le cas, commence par là : cette page ne réexplique pas ces mots. Elle répond à une autre question : *« une fois mon programme écrit, où peut-il tourner ? »*

## Pourquoi c'est utile

Les programmes écrits pour le GPU d'un seul fabricant sont difficiles à emporter ailleurs : il faut les réécrire. KuC choisit le chemin inverse : le langage est **petit et bien défini**, et le résultat est **comparé** entre les cibles. Si deux cibles donnent le même résultat, tu peux changer de cible sans réécrire ton programme.

Ce que cette page **ne dit pas** : KuC ne lit pas les fichiers d'un autre langage de GPU (il n'est pas compatible avec CUDA), et il n'est pas fait pour entraîner de très grands modèles. C'est un langage à lui, simple, pour apprendre et pour des calculs en parallèle de taille raisonnable.

## Le programme

Un kernel classique : `y = alpha × x + y`, un thread par case.

```kuc
KERNEL saxpy(FLOAT alpha, FLOAT[] x, FLOAT[] y, INT n)
    i = blockIdx.x * blockDim.x + threadIdx.x
    IF i < n
        y[i] = alpha * x[i] + y[i]
    END
END

n = 8
x = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
y = [10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0]
LAUNCH saxpy <<<2, 4>>> (2.0, x, y, n)
PRINT y
```

Copie-le dans `saxpy.kuc`. Les quatre commandes ci-dessous lancent **le même fichier**, sans le modifier.

## Cible 1 : l'émulateur (la référence)

```bash
python kuc.py saxpy.kuc
```

```text
[12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0]
```

L'émulateur exécute chaque thread, un par un, **et vérifie tout** : indices hors limites, courses entre threads, débordements. Il est lent mais sûr : c'est **lui qui fait foi**.

## Cible 2 : le C, sur le processeur

```bash
python kuc.py --c saxpy.kuc
python kuc.py --c --omp saxpy.kuc
```

`--c` traduit le kernel en C et le compile avec `gcc` (il en faut un ; sinon KuC retombe sur l'émulateur et le dit). `--omp` répartit les blocs sur tous les cœurs du processeur. Le résultat affiché est le même : `[12.0, 14.0, …]`.

## Les comparer : c'est le contrôle important

```bash
python kuc.py --comparer saxpy.kuc
```

```console
[LAUNCH saxpy] 2 bloc(s) x 4 thread(s) = 8 threads
  [COMPARER saxpy] le C donne exactement le meme resultat que l'emulateur (16 valeurs)
[12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0]
```

`--comparer` lance le programme dans l'émulateur **et** en C, puis compare **chaque valeur**. S'il y a une différence, il s'arrête et le dit. C'est ce contrôle qui permet de croire le résultat d'une cible rapide.

## Cible 3 : OpenCL

```bash
python kuc.py --ecrire-opencl saxpy.kuc
```

KuC écrit le fichier `opencl/saxpy.cl` : le même kernel en OpenCL C. Voici le cœur du fichier (le reste, ce sont les numéros de threads et de blocs, calculés comme dans KuC) :

```console
__kernel void saxpy(double p_alpha, __global double* a_x, long n_x, __global double* a_y, long n_y, long p_n) {
    ...
    long v_i = ((((blockIdx_x) * (blockDim_x))) + (threadIdx_x));
    if (((((long)((v_i) < (v_n)))) != 0)) {
        a_y[v_i] = (double)(((((v_alpha) * (a_x[v_i]))) + (a_y[v_i])));
    }
}
```

On retrouve la même formule. Ce fichier peut être donné à n'importe quel programme qui sait lancer un kernel OpenCL.

Pour le **tester** sans GPU, KuC embarque un **simulateur OpenCL sur le processeur** :

```bash
python kuc.py --comparer --opencl saxpy.kuc
```

```console
  [COMPARER saxpy] le OpenCL (simule sur le CPU) donne exactement le meme resultat que l'emulateur (16 valeurs)
```

Et s'il y a un **vrai** appareil OpenCL (un GPU), `python kuc.py --opencl-reel saxpy.kuc` y envoie le kernel et compare son résultat à celui de l'émulateur. `python kuc.py --sonde-opencl` dit ce que ton appareil propose.

## Ce qui est vérifié, et ce qui ne l'est pas

| Cible | Ce qui est mesuré |
|---|---|
| Émulateur, C, C + OpenMP | résultats identiques sur toute la suite de tests (plus de 400) et sur un fuzzer (programmes aléatoires) |
| OpenCL simulé sur le processeur | identique à l'émulateur sur les mêmes tests |
| Vrai GPU, Tesla T4 (OpenCL 3.0, via Colab) | plus de 110 kernels (bibliothèque, démos, exemples, programmes aléatoires) identiques à l'émulateur |
| Vrai GPU de téléphone, Adreno 506 | beaucoup de kernels identiques, mais le compilateur de cet appareil calcule **faux** certains entiers 64 bits : voir [GPU_TELEPHONE.md](GPU_TELEPHONE.md) |
| Autres GPU (AMD, Intel, Mali…) | **pas essayés** : si tu en as un, ton rapport (`--sonde-opencl`) est le bienvenu |

Deux limites à garder en tête :

- **Même résultat n'est pas même vitesse.** KuC ne promet rien sur la rapidité d'un GPU : sur le GPU de téléphone essayé, ce n'était pas plus rapide que le C sur le processeur. Mesure sur ton appareil.
- **Le résultat de l'émulateur fait foi.** Quand une cible diverge, c'est la cible qui est fautive, pas le programme.

## Le vocabulaire est celui du GPU

Si tu connais un autre langage de GPU, les mots changent peu :

| KuC | OpenCL |
|---|---|
| `threadIdx.x` | `get_local_id(0)` |
| `blockIdx.x` | `get_group_id(0)` |
| `blockDim.x` | `get_local_size(0)` |
| `SHARED` | mémoire `__local` |
| `SYNC` | `barrier(...)` |
| `ATOMIC_ADD` | opérations atomiques |

Un programme KuC est donc un bon point de départ pour apprendre les idées d'un GPU (threads, blocs, mémoire partagée, courses) **avant** de s'attaquer à un langage plus lourd.

## À toi de jouer

1. Change `LAUNCH saxpy <<<2, 4>>>` en `<<<1, 8>>>` et relance `--comparer` : le résultat ne doit pas changer. Pourquoi ?
2. Retire la ligne `IF i < n` et lance `<<<2, 5>>>` (10 threads pour 8 cases) : que dit l'émulateur ? (tu l'as vu au [TP 2](TP_2.md))
3. Écris ton propre kernel (par exemple le carré de chaque case) et fais-le passer par `--comparer` puis `--comparer --opencl`.

➡ Pour la suite : [TP.md](TP.md) (apprendre pas à pas), [GUIDE_KUC.md](GUIDE_KUC.md) (tout le langage), [GPU_TELEPHONE.md](GPU_TELEPHONE.md) (le GPU d'un téléphone).
