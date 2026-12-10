# Journal des changements

Les décisions et les mesures de chaque version sont consignées par l'auteur dans un Document Maître (DM) ; les points importants sont repris ici.
Les versions 1 à 2.21 s'appelaient `mini_cuda.py` (API : `kuda.py`, extension `.kuda`) ; le projet s'appelle KuC depuis la 2.22.

## 2.30 — GPU de téléphone : Adreno 506 juste
- Le calcul 64 bits « sûr » existe en quatre variantes qui diffèrent par la façon de couper un `long` en deux moitiés de 32 bits : `mem`, `sur`, `signe`, `vect`. L'auto-test les essaie l'une après l'autre (avec les numéros de thread lus en `int` ou non) et garde la première qui réussit les sept cas de la sonde (dont un produit de décalage). `KUC_CL_MUL=mem|sur|signe|vect|non` force un choix ; `KUC_AUTO_TEST=voir` affiche le verdict de chaque essai (`voir+` ajoute les valeurs brutes).
- Mesuré sur un Adreno 506 (un seul appareil) : seule `mem` réussit ; les trois cas qui divergeaient (`diag_p118`, `diag_p120`, `diag_p136`) donnent exactement le résultat de l'émulateur, et deux séries de 300 programmes de fuzz (graines 10 et 12, `reel-limite`) n'ont aucune divergence. D'autres GPU peuvent se comporter autrement : l'auto-test et `--opencl-reel` restent la référence.
- `CAR(" .:-=+*#%@", i)` donne le i-ème caractère d'un texte (premier = 0) : on dessine en ASCII dans un `PRINT` du programme principal. Un texte peut maintenant se ranger dans une variable (`rampe = " .:-=+*#%@"`) ; ni `CAR` ni les textes ne s'utilisent dans un kernel (message clair). `CAR` devient un mot réservé.
- Deux exemples de plus (24 au total) : `mandelbrot` (ensemble de Mandelbrot en entiers, un thread par point) et `raytracer` (lancer de rayons : deux sphères éclairées, un thread par pixel, tout en entiers).

## 2.29 — BREAK, CONTINUE, exemples
- `BREAK` (sortir de la boucle) et `CONTINUE` (passer au tour suivant) dans `WHILE` et `FOR`. Ils agissent sur la boucle la plus proche ; dans un `FOR`, `CONTINUE` fait quand même le pas (`i = i + 1`), `BREAK` non. Hors d'une boucle : message clair. Identiques dans l'émulateur, en C et en OpenCL (le programme est traduit à la lecture en instructions déjà connues : aucun changement dans les générateurs).
- `python kuc.py --exemples` écrit 23 exemples : quatre nouveaux, `vie` (jeu de la vie), `table` (table de multiplication), `premiers` (nombres premiers) et `collatz`, plus `mandelbrot` (l'ensemble de Mandelbrot en entiers, un thread par point).
- Calcul 64 bits « sûr » pour les GPU dont le compilateur calcule mal les multiplications ou les décalages d'entiers : `KUC_CL_MUL=sur|non`. Chaque produit `INT` et chaque décalage `<<` `>>` est refait avec des morceaux de 32 bits (`mul`, `mul_hi`, décalages 32 bits). L'auto-test de l'appareil l'essaie en dernier recours ; la sonde contrôle trois cas de plus (dont un produit dont un facteur est un décalage).
- Dépôt : logo (`docs/logo/`), modèle de rapport GPU, `SECURITY.md`, `docs/BIEN_DEMARRER.md`.

## 2.28 — Appareil limité
- `ATOMIC_ADD`, `ATOMIC_MIN`, `ATOMIC_MAX` acceptent les tableaux `INT32[]` (avant : refusés). En OpenCL ils utilisent les atomiques 32 bits de base : ils tournent sur un GPU de téléphone sans `cl_khr_int64_base_atomics` (mesuré : Adreno 506). Dépassement 32 bits = erreur claire, identique dans l'émulateur, en C et en OpenCL.
- Fuzzer « appareil limité » (`python fuzz_c.py 300 10 limite`, `opencl-limite`, `reel-limite`) : génère seulement des programmes sans `FLOAT` double ni atomique 64 bits, donc réellement lancés et comparés sur un petit GPU (le fuzzer précédent ne comparait rien sur l'Adreno).
- Guide : encadré « Sur un téléphone ou un petit GPU ».
- Auto-test de l'appareil : à la première ouverture d'un GPU, KuC lance un mini-noyau qui vérifie quelques calculs sur entiers 64 bits. Certains compilateurs de GPU se trompent sur « entier négatif × constante écrite dans le programme » (mesuré : Adreno 506). KuC rend alors la constante opaque pour le compilateur (valeur inchangée) et lit les numéros de thread en `int`, puis les résultats concordent avec l'émulateur. Si le contournement ne suffit pas, KuC avertit que l'appareil est peu fiable. Réglages manuels : `KUC_CL_CST=opaque|non`, `KUC_CL_IDS=int|non`, `KUC_AUTO_TEST=non`.

## 2.27 — PRINT plus souple, guide plus clair
- `PRINT` : `\n` (retour à la ligne) et `\t` dans les textes, textes entre apostrophes `'…'`, `;` pour coller sans espace (`PRINT x; " kg"`), message clair quand la virgule manque (`PRINT "a" b`).
- Guide : ATOMIC expliqué avec l'image des boîtes, le pas à pas de l'histogramme et le choix de la largeur des casiers (avec l'erreur « hors limites » montrée) ; « FUNC pas à pas » (écrire sa FUNC, l'appeler dans un kernel, la calculer une fois côté hôte) ; `ELSE IF` (une seule branche par passage) ; `RANGE` contre une liste écrite à la main.

## 2.26 — Un langage plus confortable
- `ELSE IF` (même ligne, un seul `END`) ; `FOR i = début UNTIL fin` (fin exclue) ; nombres `0xFF`, `0b1010`, `1e-9` ; opérateurs bit à bit `& | ^ ~ << >>` (`INT` seulement, décalage 0 à 63, `<<` ne déborde jamais en silence) ; `PRINT a, "texte", b`.
- `a < b < c` est refusé avec une explication ; les `()` oubliés après `KERNEL nom` ou `LAUNCH …>>>` donnent un message qui montre quoi écrire ; un nombre `FLOAT` trop grand (`1e999`) est refusé au lieu de devenir un infini silencieux.
- Les bits sont identiques dans l'émulateur, en C et en OpenCL (le fuzzer en génère maintenant, avec `ELSE IF` et `FOR`). Le chemin rapide de l'émulateur les connaît aussi.
- Guide : « Écrire plus confortablement » et « `ATOMIC_*` pas à pas » (trois exemples exécutés par les tests) ; glossaire : `ELSE IF`, `FOR`, nombres et bits.
- Changement : `ELSE IF` sur une ligne ne demande plus qu'un `END` (avant : un `END` de plus).

## 2.25 — Aide plus claire, tutoriel 2, bibliothèque expliquée
- `--aide` (aussi `--help` et `-h`) ne montre plus que les commandes ; l'historique détaillé est dans `--nouveautes`.
- Donner un fichier `.py` à `kuc.py` explique que c'est du Python et comment le lancer.
- Nouveaux : `docs/TUTORIEL_2.md` (`ATOMIC`, `SYNC`/`SHARED`, warps, grilles 2D, types étroits : chaque outil présenté par le problème qu'il résout, avec l'erreur que KuC détecte sans lui) et `docs/BIBLIOTHEQUE.md` (le mode d'emploi de chaque `IMPORT`, un exemple par module). Tous les extraits sont des programmes exécutés par les tests, et chaque fonction de la bibliothèque est citée.
- Guide : nouvelle section « Les grilles 2D et 3D » ; les retraits libres sont expliqués (tutoriel, glossaire, guide).
- README : section « Pourquoi KuC ? ».
- Le langage et les résultats ne changent pas.

## 2.24 — Tutoriel et glossaire
- `docs/TUTORIEL.md` (10 minutes, pas à pas) et `docs/GLOSSAIRE.md` (chaque mot de KuC) : **tous leurs extraits sont des programmes complets, exécutés par les tests**, avec la sortie annoncée vérifiée.
- Les petits fichiers de redirection des anciens noms (`mini_cuda.py`, `kuda.py`) ne sont plus dans le dépôt public ; `kuc.py` accepte encore les anciens noms de variables d'environnement et d'erreurs.
- Le langage et les résultats ne changent pas.

## 2.23 — Paquet ouvert (point F)
- Licence **Apache-2.0** (`LICENSE`, `NOTICE`, en-têtes SPDX dans les fichiers Python).
- Dépôt : `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/ARCHITECTURE.md`, intégration continue, `exemples/`, `tests/`, `tools/`, `notebooks/`.
- Les tests et les outils marchent à plat (tout dans un dossier) comme dans le dépôt.
- Le langage, les kernels et les résultats ne changent pas.

## 2.22 — Nouveau nom : KuC (Kernel Unified Compiler)
- `mini_cuda.py` → `kuc.py` ; `kuda.py` → `kuc_api.py` ; extension `.kuda` → `.kuc` (toute extension reste acceptée).
- Variables `KUC_OPENCL_LIB` / `KUC_OPENCL_APPAREIL` (les anciennes `KUDA_*` marchent encore) ; `ErreurKuda` reste un alias d'`ErreurKuc`.
- Les anciens `mini_cuda.py` et `kuda.py` redirigent vers les nouveaux.

## 2.21 — Produit de matrices en tuiles
- `matmul_tuiles_i` / `matmul_tuiles_f` (tuiles 16 × 16 en `SHARED`, mêmes résultats au bit près). Sur T4 en 64 bits : aucun gain mesuré.

## 2.20 — Vitesse de l'hôte
- Vérification et conversion des tableaux faites en C au `LAUNCH` : programmes entiers jusqu'à ×3,8 plus rapides sur GPU.

## 2.19 — Mesurer le GPU contre le C
- Profilage OpenCL, `--opencl-seul`, `bench_gpu.py`.

## 2.18 — Validation en grand sur vrai OpenCL
- `valider_opencl_reel.py`, fuzzer en mode `reel` : 116 kernels identiques à l'émulateur sur Tesla T4.

## 2.17 — Vrai appareil OpenCL
- `--sonde-opencl`, `--opencl-reel` : hôte OpenCL en `ctypes`, sans dépendance.

## 2.16 — Planificateur plus léger (kernels à `SYNC` ≈ 1,3× plus rapides) ; bilan d'écart n°2.
## 2.15 — Kernels à `SYNC`/`WARP` ≈ 2,4× plus rapides ; `FLOAT32` en vrai `float` dans le `.cl`.
## 2.14 — Exemples `warp_par_warp` et `gros_tableau`.
## 2.13 — Warps par warp dans `IF`/`WHILE` ; chemin rapide de l'hôte (≈ 4× plus rapide, mémoire ÷ 2,6).
## 2.12 — Fonctions de warp : `WARP_SUM/MIN/MAX/ANY/ALL/BALLOT/SHFL*`.
## 2.11 — Sortie OpenCL (`--ecrire-opencl`) et simulateur CPU (`--opencl`).
## 2.10 — `SHARED` 2D, `warpSize`/`laneIdx`/`warpIdx`, modules `statistiques`, `tri`, `images`.
## 2.9 — Tableaux en paramètres de `FUNC`, `FUNC` de bibliothèque, `--exemples`, `--bibliotheque`, guide.
## 2.8 — `FUNC` : fonctions appelables dans les kernels.
## 2.7 — Types étroits : `INT32`, `UINT8`, `FLOAT32`.
## 2.6 — `IMPORT` et bibliothèque de kernels, API Python.
## 2.5 — Grilles 2D et 3D.
## 2.4 — `SYNC` dans `IF`/`WHILE` traduit en C.
## 2.3 — Générateur de C (`--c`, `--comparer`, `--omp`) ; fuzzer.
## 2.2 — Types `INT` / `FLOAT`.
## 2.1 — `ATOMIC_ADD/MIN/MAX`.
## 2.0 — Colonnes dans les erreurs, directives `PRAGMA`.
## 1.0 — Lexer, parser, premier émulateur.
