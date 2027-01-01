<p align="center"><img src="https://raw.githubusercontent.com/kuc-lang/kuc/main/docs/logo/kuc_logo_principal.png" alt="KuC - Kernel Unified Compiler" width="420"></p>

# KuC — Kernel Unified Compiler

**Un langage de kernels parallèles, ouvert, en Python pur, sans dépendance.**
Un même programme tourne dans un **émulateur** (qui détecte les courses de données), en **C** (gcc, OpenMP) et en **OpenCL** (GPU réel).

> *English summary at the bottom.*

KuC est né sur un téléphone Android (un Tecno Camon 19), avec un seul outil : Python. Ce n'est pas un détail : il n'a besoin ni de CUDA, ni d'un pilote propriétaire, ni de numpy, ni d'un PC puissant. L'objectif à long terme : une **infrastructure de calcul parallèle ouverte**, que n'importe qui peut lire, vérifier, exécuter et améliorer.

```
IMPORT vecteurs

a = [1, 2, 3, 4]
b = [10, 20, 30, 40]
c = ZEROS(4)
LAUNCH add_i <<<1, 4>>> (a, b, c, 4)
PRINT c                      # [11, 22, 33, 44]
```

## Pourquoi KuC ?

Écrire du code qui tourne sur un GPU demande aujourd'hui du matériel précis (CUDA : des cartes NVIDIA, souvent un PC puissant), des outils lourds à installer, et beaucoup de code autour du calcul lui-même (OpenCL : plateformes, contextes, files, tampons). Pour apprendre, c'est une barrière ; pour quelqu'un qui n'a qu'un téléphone, c'est souvent un mur.

KuC prend le chemin inverse : un **langage court et lisible**, **un seul fichier Python** à copier, **aucun GPU nécessaire pour apprendre** (l'émulateur calcule *et* détecte les erreurs de parallélisme), et le **même programme** traduit en C, puis en OpenCL quand un vrai GPU est disponible. Son but : rendre le calcul parallèle accessible à ceux qui n'ont ni GPU NVIDIA ni PC puissant, et en faire une infrastructure ouverte que chacun peut lire, vérifier et améliorer.

KuC ne cherche pas (encore) à égaler la vitesse de CUDA sur du matériel haut de gamme : voir les limites plus bas.

## Tu débutes ? Commence ici

1. [docs/TUTORIEL.md](docs/TUTORIEL.md) : ton premier programme, en 10 minutes, sans rien connaître des GPU.
   (English readers: [docs/QUICKSTART_EN.md](docs/QUICKSTART_EN.md), a one-page quick start.)
2. [docs/TUTORIEL_2.md](docs/TUTORIEL_2.md) : `ATOMIC`, `SYNC`, `SHARED`, les warps et les grilles 2D, chacun par **le problème qu'il résout**.
   Pour apprendre **en écrivant ses propres programmes**, jusqu'à un petit film : [docs/TP.md](docs/TP.md) (sept Travaux Pratiques).

   Puis, au choix : [docs/TUTORIEL_3.md](docs/TUTORIEL_3.md) (le son et la FFT), [docs/TUTORIEL_4.md](docs/TUTORIEL_4.md) (images animées et vidéo), [docs/TUTORIEL_5.md](docs/TUTORIEL_5.md) (les outils pour comprendre un programme), [docs/TUTORIEL_6.md](docs/TUTORIEL_6.md) (complexes, équations différentielles, racines, systèmes).
3. [docs/BIBLIOTHEQUE.md](docs/BIBLIOTHEQUE.md) : le mode d'emploi de chaque `IMPORT`, un exemple par module.
4. [docs/GLOSSAIRE.md](docs/GLOSSAIRE.md) : chaque mot de KuC expliqué. [docs/GUIDE_KUC.md](docs/GUIDE_KUC.md) : le guide complet du langage.

## En 30 secondes

```bash
python kuc.py                        # les 38 démonstrations intégrées
python kuc.py --exemples             # écrit des exemples dans exemples/
python kuc.py exemples/addition.kuc  # émulateur : le plus sûr (détecte les courses)
python kuc.py --c exemples/addition.kuc          # en C : beaucoup plus rapide
python kuc.py --comparer exemples/addition.kuc   # émulateur ET C : sont-ils d'accord ?
python kuc.py --ecrire-opencl exemples/opencl.kuc # écrit le .cl pour un GPU
python kuc.py --opencl-reel exemples/appareil_reel.kuc  # lance sur un vrai appareil OpenCL
python kuc.py --bibliotheque         # la bibliothèque (IMPORT) avec les types
python kuc.py --aide ABS             # l'aide d'un mot du langage (ou d'un outil : --aide tri_i), avec exemple
python kuc.py --aide                 # les commandes (aussi --help, -h) ; --nouveautes : l'historique
```

Il faut Python 3.11+ (testé sur 3.11, 3.12, 3.13) ; `gcc` est optionnel (pour `--c`), une bibliothèque OpenCL aussi (pour `--opencl-reel`). **Aucune dépendance.** Pour avoir la commande `kuc` partout : `pip install kuc` (puis `kuc --version`, `kuc exemples/addition.kuc`) ; sinon, un seul fichier : `kuc.py`.

## Ce qui marche aujourd'hui (v2.39.1)

| Domaine | État |
|---|---|
| Langage | `IF`/`ELSE IF`, `WHILE`, `FOR`, nombres `0xFF` `1e-9`, opérateurs bit à bit, `PRINT` de plusieurs valeurs, `KERNEL`, `FUNC`, grilles 1D/2D/3D, `SHARED` (1D/2D), `SYNC`, `ATOMIC_*`, fonctions de warp (`WARP_SUM`…), types `INT`, `FLOAT`, `INT32`, `UINT8`, `FLOAT32`, `COMPLEX` (nombres complexes dans les kernels), `TOUCHE()`/`DOIGT()` (clavier, doigt) |
| Émulateur | exécute tout, **détecte les courses** (deux threads qui écrivent la même case) : c'est l'oracle de correction |
| Générateur C | kernels typés, OpenMP, `--comparer` contre l'émulateur |
| Générateur OpenCL | OpenCL C 1.2 ; simulateur CPU intégré ; hôte OpenCL réel en `ctypes` (aucune dépendance) |
| Bibliothèque | `aleatoire`, `cumuls`, `fourier` (FFT), `histogrammes`, `images`, `maths`, `matrices` (dont produit en tuiles), `reductions`, `sons` (notes, écho, filtres, WAV), `video` (images, AVI avec son), `complexes`, `equadiff` (Runge-Kutta, Lorenz…), `calcul` (intégrales, dérivées, interpolation), `polynomes` (racines complexes), `algebre` (systèmes, inverse, valeurs propres), `statistiques`, `tableaux`, `tri`, `vecteurs` |
| Fichiers | lire et écrire des images (`.png`, `.pgm`), des tables (`.csv`), des sons (`.wav`) et des vidéos (`.avi`, image par image) dans le programme principal |
| Tests | 426 tests, fuzzer émulateur/C/OpenCL |

**Validé sur un vrai GPU** (Tesla T4, OpenCL 3.0 via Colab) : plus de 110 kernels (bibliothèque, démos, exemples, programmes aléatoires) donnent exactement les mêmes résultats que l'émulateur.

**Sur un GPU de téléphone** (Qualcomm Adreno 506, mesuré sur un seul téléphone) : mandelbrot, sobel et plusieurs kernels de la bibliothèque et des exemples donnent exactement les mêmes résultats que l'émulateur, mais le compilateur OpenCL de cet appareil calcule **faux des entiers 64 bits, d'une façon qui dépend de la forme du programme** : le raytracer des exemples y donne des résultats faux. KuC détecte une partie de ces défauts à la première ouverture de l'appareil (auto-test) et applique un contournement, mais **un auto-test réussi ne garantit rien pour un autre programme**. Sur un GPU de téléphone, ne te fie jamais à un résultat sans `--opencl-reel`, qui compare à l'émulateur et signale une `DIVERGENCE` ; préfère `INT32` et `FLOAT32`. Détails mesurés : [docs/GPU_TELEPHONE.md](docs/GPU_TELEPHONE.md). Les rapports sur d'autres appareils (Mali, PowerVR, autres Adreno) sont précieux : voir le modèle « Rapport GPU » des *issues*.

## Chiffres mesurés — et leurs limites

- Noyau seul, GPU T4 contre C sur 2 cœurs : de ×23 à ×3 300 selon le programme. Attention : le C garde ses vérifications d'exécution, le GPU non.
- Programme entier (listes Python comprises) : seulement ×1,0 à ×4,5, car le temps est dominé par les listes Python et les copies.
- Un exemple complet, `industrial_vision` (contrôle qualité de 6 images) à 2048 × 2048, sur une T4 (Colab, un seul programme, version 2.32) : environ 3,7 ms dans les noyaux GPU, mais environ 13 s pour le programme entier, parce que le côté hôte est fait de listes Python. Refais la mesure chez toi : `python tools/bench_industriel.py`.
- Sur un GPU de téléphone (Adreno 506, un seul appareil) : environ 1 s de noyaux à 256 × 256 pour ce même programme, soit pas plus rapide que le C sur le processeur du téléphone.
- `FLOAT` est un `double` : une T4 y est limitée par ses unités 64 bits (≈ 39 Gflops mesurés). Utilise `FLOAT32` pour un vrai `float`.
- L'émulateur est un interpréteur Python : sûr, **lent** (de l'ordre de la dizaine de microsecondes par thread).

## Limites actuelles (honnêtes)

- Pas de passe d'**optimisation** sur l'AST (seulement des chemins rapides à l'exécution).
- Deux sorties seulement : le C et l'OpenCL.
- Tout le compilateur tient dans **un seul fichier** (`kuc.py`, plus de 8 000 lignes) : pratique à copier et à lire d'une traite.
- Pas de vraie mémoire d'appareil persistante : les tableaux repartent des listes Python à chaque `LAUNCH`.
- Le détecteur de courses est dynamique (il voit les courses *qui se produisent*, pas toutes celles qui pourraient se produire).

## Structure du dépôt

```
kuc.py            le compilateur (lexer, parser, vérificateur, émulateur, générateurs C et OpenCL, hôte OpenCL, CLI)
kuc_api.py        l'API Python (import kuc_api ; kuc_api.add(a, b), matmul, somme…)
tests/            les tests          →  python tests/test_kuc.py
tools/            fuzz_c.py (fuzzer), bench_*.py (mesures), valider_opencl_reel.py (validation sur vrai GPU)
exemples/         programmes .kuc prêts à lancer
CONTRIBUTING.md   comment contribuer (dont le certificat d'origine : fichier DCO) ; CODE_OF_CONDUCT.md
notebooks/        carnets Google Colab (GPU réel)
docs/             TUTORIEL.md, QUICKSTART_EN.md, TUTORIEL_2.md, TUTORIEL_3.md, TUTORIEL_4.md, TUTORIEL_5.md, TUTORIEL_6.md, TP.md et TP_1.md à TP_7.md (Travaux Pratiques), UN_PROGRAMME_PLUSIEURS_CIBLES.md (émulateur, C, OpenCL : ce qui est vérifié), BIBLIOTHEQUE.md, GLOSSAIRE.md, GUIDE_KUC.md (tout le langage), ARCHITECTURE.md
```

## Tests

```bash
python tests/test_kuc.py          # tout (gcc recommandé ; les tests sans gcc/clang sont ignorés)
python tools/fuzz_c.py 300 10     # 300 programmes aléatoires, émulateur contre C
python tools/bench_gpu.py court   # mesure GPU contre C (nécessite un appareil OpenCL)
```

## Contribuer

Lis [docs/BIEN_DEMARRER.md](docs/BIEN_DEMARRER.md) puis [CONTRIBUTING.md](CONTRIBUTING.md). Les bienvenues : exemples, bibliothèque de kernels, tests, traductions, mesures sur d'autres GPU (surtout bas de gamme), rapports d'erreurs avec le programme `.kuc` qui les reproduit.

## Licence

[Apache License 2.0](LICENSE) — copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC.

---

## English summary

**KuC (Kernel Unified Compiler)** is an open-source, dependency-free kernel language written in pure Python. One program runs in an emulator (with a data-race detector, used as the correctness oracle), compiles to C (gcc/OpenMP) and to OpenCL C 1.2, and runs on real OpenCL devices through a `ctypes` host. It was built entirely on an Android phone (a Tecno Camon 19). It is validated against a real GPU (Tesla T4) on 110+ kernels with bit-identical results. Current limits: the emulator is slow, there is no AST optimizer yet, and the compiler is a single ~8,400-line file. Quick start: `python kuc.py --exemples && python kuc.py exemples/addition.kuc`. Licensed under Apache-2.0. See [CONTRIBUTING.md](CONTRIBUTING.md) (French, English welcome).
