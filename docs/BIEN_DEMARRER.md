# Bien démarrer pour contribuer à KuC

Ce document te mène de « je n'ai jamais vu le projet » à « j'ai proposé mon premier changement ». Il ne demande rien d'autre que Python 3.11 ou plus récent.

## 1. Récupérer le projet et vérifier que tout marche (10 minutes)

```bash
git clone https://github.com/kuc-lang/kuc
cd kuc
python tests/test_kuc.py
```

La dernière ligne doit ressembler à `N/N tests passent`. Si `gcc` ou un appareil OpenCL manque, quelques tests sont **ignorés** : c'est normal. Sans `git`, tu peux télécharger le dépôt en ZIP depuis GitHub ; ou installer le paquet avec `pip install kuc` pour seulement l'utiliser.

## 2. Comprendre comment c'est fait (15 minutes)

- [README.md](../README.md) : ce que fait KuC et ses limites.
- [ARCHITECTURE.md](ARCHITECTURE.md) : le chemin d'un programme (lecture, vérification des types, émulateur, C, OpenCL).
- [TUTORIEL.md](TUTORIEL.md) : écris ton premier programme `.kuc`.

Une règle simple guide tout : **l'émulateur est l'arbitre**. Le C et le GPU doivent donner exactement ce que donne l'émulateur ; sinon, c'est un bug.

## 3. Choisir une première contribution

Aucune n'est trop petite. Quelques idées pour commencer :

- **Un exemple** : un programme `.kuc` court qui fait quelque chose d'amusant ou d'utile (voir `exemples/` et la liste `EXEMPLES` de `kuc.py`).
- **Une phrase du guide ou du tutoriel** que tu as trouvée peu claire quand tu as débuté.
- **Un rapport GPU** : lance `python tools/valider_opencl_reel.py court` sur ton appareil et ouvre une issue « Rapport GPU ». C'est utile même si tout va bien.
- **Un bug** : un programme `.kuc` qui donne un résultat faux ou un message d'erreur peu clair, avec la commande lancée.
- **Un test** qui manque.

## 4. Proposer ton changement

1. Ouvre une issue pour en parler si le changement est gros (pas besoin pour une faute de frappe).
2. Fais une branche et change **peu de choses à la fois**.
3. Ajoute un test (voir `tests/test_kuc.py` : une fonction avec `@test`). Un bug corrigé = un test qui échouait avant.
4. Relance `python tests/test_kuc.py`.
5. Signe tes commits avec `git commit -s` (voir [CONTRIBUTING.md](../CONTRIBUTING.md), partie « Certificat d'origine »).
6. Ouvre une *pull request* qui dit le problème, la solution et les tests.

## 5. Les écueils connus

- Un fichier `kuc.py` laissé dans le dossier où tu travailles **masque** le paquet installé par `pip`. Pour vérifier lequel est utilisé : `python -I -c "import kuc; print(kuc.VERSION, kuc.__file__)"`.
- Les messages d'erreur citent la ligne et la colonne : copie-les tels quels dans une issue (du texte, pas une photo).
- Pose toutes les questions que tu veux, même simples : un projet qui se lit mal est un défaut du projet, pas de toi.
