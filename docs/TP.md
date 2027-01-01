# Les Travaux Pratiques de KuC — de `PRINT` à ton premier film

Sept TP pour apprendre KuC **en écrivant des programmes**, un pas après l'autre, jusqu'à produire **ton propre film** (images, couleurs, fractale, titre, musique), calculé tout entier par ton programme.

Chaque TP : de 25 à 45 minutes, des programmes **complets** à recopier et lancer, la **sortie attendue** pour vérifier que tu es sur la bonne voie, des défis (**« À toi de jouer »**) et leurs corrigés **repliés** : essaie d'abord, ouvre ensuite.

| TP | Tu apprends | Tu obtiens |
|---|---|---|
| [1 — Mon premier programme](TP_1.md) | `PRINT`, variables, `FOR`, `IF`, tableaux | tes premiers calculs |
| [2 — Mon premier kernel](TP_2.md) | `KERNEL`, `LAUNCH`, threads, blocs | un calcul fait par des centaines de threads |
| [3 — Dessiner](TP_3.md) | grilles 2D, images PNG | une galerie d'images |
| [4 — Faire bouger](TP_4.md) | `OUVRIR_VIDEO`, `AJOUTER_IMAGE`, `FERMER_VIDEO` | ta première vidéo |
| [5 — La couleur](TP_5.md) | trois canaux, sinus, fondu | un plasma en couleurs |
| [6 — Le son](TP_6.md) | notes, accords, mélodie, son dans la vidéo | une mélodie, un clip sonore |
| [7 — Mon film](TP_7.md) | tout assembler | **ton film**, avec ton texte |

## Avant de commencer

- Il te faut KuC (le fichier `kuc.py`, rien d'autre à installer) et Python.
- Chaque programme se recopie dans un fichier terminé par `.kuc` (par exemple `tp1.kuc`), dans le dossier de `kuc.py`, puis se lance :

```bash
python kuc.py tp1.kuc
```

- Les messages d'erreur de KuC disent la ligne et la colonne : lis-les, ils t'aident.
- Les TP 3 à 7 écrivent des fichiers (images, vidéos, sons) à côté de ton programme. Pour les ouvrir, utilise le lecteur de ton appareil ; VLC lit tout.
- Le TP 7 calcule beaucoup de pixels : il se lance avec `--c --omp` (kernels compilés en C, tous les cœurs du processeur). Cela demande un compilateur C sur l'appareil ; sans lui, réduis la taille de la vidéo.
- Un doute sur un mot du langage ? [GLOSSAIRE.md](GLOSSAIRE.md) ; sur un outil ? [BIBLIOTHEQUE.md](BIBLIOTHEQUE.md).

## Après les TP

[Un même programme, plusieurs cibles](UN_PROGRAMME_PLUSIEURS_CIBLES.md) montre le même kernel dans l'émulateur, en C et en OpenCL, avec ce qui est vérifié et ce qui ne l'est pas. Les tutoriels [1](TUTORIEL.md) à [6](TUTORIEL_6.md) approfondissent le langage, le son et la FFT, les outils de compréhension, les nombres complexes. [GUIDE_KUC.md](GUIDE_KUC.md) décrit tout le langage.
