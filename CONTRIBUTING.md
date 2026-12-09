# Contribuer à KuC

Merci ! KuC est un projet ouvert, né d'une personne seule sur un téléphone : toute aide, petite ou grande, compte. Le français est la langue du projet ; les messages en anglais sont bienvenus.

## Principes du projet

1. **Aucune dépendance.** Python standard seulement (`gcc` et OpenCL sont optionnels, détectés à l'exécution). N'ajoute pas de paquet à installer.
2. **L'émulateur est l'oracle.** Tout ce que le C ou le GPU calculent doit être identique à l'émulateur. Une divergence est un bug, jamais « une différence acceptable ».
3. **Tout changement a un test.** Un bug corrigé = un test qui échoue avant et passe après.
4. **Les erreurs parlent clairement** (ligne, colonne, ce qui ne va pas, comment corriger).
5. **Mesurer avant d'affirmer.** Une amélioration de vitesse vient avec sa mesure (`tools/bench_*.py`) ; une limite est écrite honnêtement dans le README.

## Lancer les tests

```bash
python tests/test_kuc.py          # doit finir par « N/N tests passent »
python tools/fuzz_c.py 300 10     # programmes aléatoires : émulateur contre C
```

Tu peux aussi tout mettre dans un seul dossier (à plat) : `tests/` et `tools/` retrouvent `kuc.py` à côté d'eux.

## Proposer un changement

1. Ouvre une *issue* (bug, idée, question). Pour un bug, joins le petit programme `.kuc` qui le reproduit, la commande lancée et la sortie.
2. Fais une branche, change peu de choses à la fois, ajoute les tests.
3. Ouvre une *pull request* qui dit : le problème, la solution, les tests, les mesures s'il y en a.
4. Chaque commit porte une ligne **`Signed-off-by`** (voir « Certificat d'origine » ci-dessous).
5. Les contributions sont publiées sous la licence du projet (Apache-2.0) ; en contribuant, tu acceptes que ton code le soit.

## Certificat d'origine (DCO)

Pour contribuer, tu certifies que tu as le droit de proposer ton code sous la licence du projet. Le texte, court, est dans le fichier [`DCO`](DCO) (le *Developer Certificate of Origin* 1.1). Il n'y a **aucun papier à signer** : il suffit d'ajouter une ligne à chaque commit.

- **Avec git** : `git commit -s -m "ton message"` ajoute automatiquement
  `Signed-off-by: Ton Nom <ton@email>`
  (utilise le nom et l'adresse e-mail de ton compte GitHub ; l'adresse « noreply » de GitHub convient).
- **Dans l'éditeur web de GitHub** : la ligne est ajoutée automatiquement, car le dépôt exige la signature des commits web.
- **Tu as oublié ?** Pour le dernier commit : `git commit --amend -s --no-edit`, puis `git push --force-with-lease`. Pour plusieurs commits : dis-le dans la pull request, le mainteneur t'expliquera.

Une pull request dont les commits n'ont pas de `Signed-off-by` n'est pas fusionnée.

## Qui décide

Le mainteneur du projet décide de ce qui est fusionné et de l'orientation de KuC. Il lit chaque pull request, répond, et peut refuser une idée, même bonne, si elle ne va pas dans le sens du projet : dans ce cas il explique pourquoi. Les petites contributions (documentation, exemples, mesures sur d'autres appareils, messages d'erreur, tests) sont toujours les bienvenues.

## Où aider (par ordre de facilité)

- Relire le **tutoriel** et le **glossaire** en débutant : tout mot ou toute étape qui t'arrête est un bug de documentation.
- Écrire des **exemples** `.kuc` commentés (`exemples/`).
- Ajouter des **kernels de bibliothèque** (softmax, convolution, `int8`…) avec leurs tests.
- **Mesurer** sur d'autres appareils OpenCL (GPU bas de gamme, téléphones, CPU) avec `tools/valider_opencl_reel.py` et `tools/bench_gpu.py`, et envoyer la sortie.
- Améliorer les messages d'erreur, la documentation, les traductions.

## Style

Python simple et lisible, noms en français comme dans le code existant, pas d'abstraction inutile. Le fichier `kuc.py` reste utilisable seul : un seul fichier à copier.

## Conduite

Sois respectueux et patient : beaucoup de gens apprennent ici. Les critiques portent sur le code, jamais sur les personnes. Voir [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
