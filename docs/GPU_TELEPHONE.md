# KuC sur un GPU de téléphone : ce qui est mesuré

Cette page dit ce qu'on sait, avec ses limites. Un seul appareil a été essayé.

## L'appareil essayé
Qualcomm Adreno 506 (OpenCL 2.0, pas de `FLOAT` 64 bits, pas d'`ATOMIC` 64 bits).

## Ce qui marche
Avec `python kuc.py programme.kuc --opencl-reel`, le résultat est **exactement** celui de l'émulateur pour : `mandelbrot`, `sobel_cercle`, la plupart des kernels de la bibliothèque, trois programmes de diagnostic et un fuzzer de programmes aléatoires (graines 10, 11, 12, mode « appareil limité »).

## Ce qui ne marche pas
Le compilateur OpenCL de cet appareil calcule faux certains entiers 64 bits (`INT`) : produits avec un entier négatif, différences qui deviennent négatives, divisions exactes par une constante. Les erreurs **changent de place** quand on modifie la forme du programme, même de quelques parenthèses. Le programme `raytracer` des exemples y donne des résultats faux ; KuC le signale (`DIVERGENCE`).

## Ce que fait KuC
- Un **auto-test** teste l'appareil à la première ouverture et applique un contournement (`KUC_CL_MUL=mem`, `KUC_CL_DIV=soft`…) si l'un d'eux passe ses 13 cas. **Un auto-test réussi ne garantit rien pour un autre programme.**
- `--opencl-reel` compare le résultat de l'appareil à celui de l'émulateur et s'arrête en cas de différence : **c'est le contrôle à utiliser.**

## Conseils sur un GPU de téléphone
1. Lance toujours avec `--opencl-reel` et lis l'avertissement éventuel.
2. Préfère les types étroits : `INT32[]` et `FLOAT32` sont des types natifs du GPU (cette hypothèse n'est pas mesurée sur d'autres programmes).
3. Si une `DIVERGENCE` apparaît, c'est le résultat de l'émulateur qui fait foi.
4. Réglages manuels (essais) : `KUC_AUTO_TEST=non|voir|voir+`, `KUC_CL_MUL=mem|sur|signe|vect|non`, `KUC_CL_DIV=soft|opaque|non`, `KUC_CL_IDS=int`, `KUC_CL_CST=oui`, `KUC_CL_ADD=oui|non` (essai : ne répare rien de fiable).

## Aide demandée
Un rapport sur un autre appareil (Mali, PowerVR, autre Adreno) est précieux : ouvre une *issue* avec le modèle « Rapport GPU » et le résultat de `python kuc.py --sonde-opencl`.
