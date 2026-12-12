# KuC dans ton éditeur : la coloration

Un éditeur colorie le code (mots-clés, nombres, textes, commentaires) grâce à une **grammaire** : un fichier qui décrit à quoi ressemble chaque catégorie de mots. KuC n'en a pas besoin pour fonctionner : c'est seulement pour rendre les programmes plus lisibles.

Ce dossier contient une grammaire au format **TextMate** (utilisé par VS Code, Sublime Text, et beaucoup d'autres éditeurs) :

- `vscode-kuc/syntaxes/kuc.tmLanguage.json` : la grammaire
- `vscode-kuc/language-configuration.json` : le commentaire `#`, les parenthèses et les guillemets
- `vscode-kuc/package.json` : la description minimale d'une extension VS Code

## VS Code : l'installer à la main

1. Copie le dossier `vscode-kuc` dans le dossier des extensions de VS Code :
   - Linux et macOS : `~/.vscode/extensions/`
   - Windows : `%USERPROFILE%\.vscode\extensions\`
2. Relance VS Code, ouvre un fichier `.kuc` : les mots-clés (`KERNEL`, `IF`, `WHILE`, `LAUNCH`…), les types, les nombres, les textes et les commentaires sont coloriés.

## Autres éditeurs

- **Sublime Text** : convertis `kuc.tmLanguage.json` avec l'outil de ton choix, ou copie-le comme grammaire TextMate.
- **Pydroid3, CodeBlocks, Notepad++** : chacun a son propre format de coloration ; cette grammaire ne s'y installe pas directement. Les contributions sont bienvenues.

## Ce que cette grammaire ne fait pas

Elle colorie des mots, elle ne comprend pas le programme : elle ne signale pas d'erreur, ne complète pas les noms. Les erreurs, c'est KuC qui les donne, avec la ligne et la colonne.

Version de la grammaire : 0.1 (colorie tous les mots réservés de KuC v2.31, y compris `BREAK`, `CONTINUE` et `CAR`). **Non vérifiée dans VS Code par l'auteur de ce fichier** : si quelque chose est mal colorié, ouvre une *issue* avec un petit exemple.
