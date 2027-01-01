# Architecture de KuC

Ce document décrit comment `kuc.py` est organisé.

## 1. La chaîne de compilation

```
 programme .kuc
       │
  ┌────▼─────────────────────────────┐
  │ FRONTEND                         │
  │  lexer  →  parser  →  AST        │   lexer(), class Parser
  │            VerificateurTypes     │   types, tableaux, FUNC, kernels
  └────┬─────────────────────────────┘
       │ AST
  ┌────▼──────────┬──────────────┬─────────────────┐
  │ EMULATEUR     │ GenerateurC  │ GenerateurOpenCL│
  │ Interprete    │ gcc, OpenMP  │ OpenCL C 1.2    │
  │ + détecteur   │              │ + HoteOpenCL    │
  │ de courses    │              │ (ctypes, réel)  │
  └───────────────┴──────────────┴─────────────────┘
       │
  BIBLIOTHEQUE (IMPORT) : cumuls, histogrammes, images, maths, matrices, reductions,
                          statistiques, tableaux, tri, vecteurs
  OUTILS : émulateur, bench_*.py, fuzz_c.py, valider_opencl_reel.py, CLI
```

L'**émulateur** est la référence : il exécute le programme thread par thread et signale les courses de données. Les générateurs C et OpenCL doivent donner les mêmes résultats ; `--comparer` et le fuzzer le vérifient.

## 2. Où est quoi dans `kuc.py`

| Composant | Dans `kuc.py` | Remarque |
|---|---|---|
| Lexer | section 1, `lexer()` | |
| Parser | section 2, `class Parser` | AST en tuples |
| Vérificateur de types | `class VerificateurTypes` | |
| Émulateur + détecteur de courses | section 3, `class Interprete` | le détecteur est **dynamique** (il observe l'exécution), il n'est pas dans le vérificateur |
| Générateur C | `class GenerateurC` | |
| Générateur OpenCL | `class GenerateurOpenCL(GenerateurC)` | hérite du générateur C |
| Hôte OpenCL réel | `class HoteOpenCL` | `ctypes`, charge `libOpenCL` si elle existe |
| Bibliothèque | `_fabriquer_bibliotheque`, `BIBLIOTHEQUE` | des **modèles de texte Python** |
| API et CLI | section 4, `main(argv)` | |
| API Python | `kuc_api.py` | |

## 3. Un seul fichier

Tout le compilateur tient dans `kuc.py`, volontairement : un seul fichier est pratique à copier, à lire d'une traite et à tester sur un téléphone. Les parties sont rangées dans l'ordre de la chaîne ci-dessus (lexer, parser, vérificateur de types, émulateur, générateurs, hôte OpenCL, bibliothèque, CLI) ; la table de la section 2 dit où trouver chacune.

Règle de travail : tous les tests passent avant et après chaque changement, et les résultats restent identiques entre l'émulateur, le C et l'OpenCL.
