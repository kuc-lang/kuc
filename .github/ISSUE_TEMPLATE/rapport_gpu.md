---
name: Rapport GPU (résultat sur ton appareil)
about: Tu as essayé KuC sur un vrai GPU (téléphone, PC, Colab) : dis-nous ce que ça donne
labels: gpu
---

**Version** (`python kuc.py --version`) :

**Appareil** (marque, modèle, puce graphique si tu la connais) :

**Résultat de** `python kuc.py --sonde-opencl` (colle le texte) :

```
```

**Résultat de** `python tools/valider_opencl_reel.py court` (les dernières lignes : « identiques / proches / DIVERGENCES / non lancés ») :

```
```

**Si une DIVERGENCE apparaît** : le petit programme `.kuc`, la commande lancée (`python kuc.py --opencl-reel ton_programme.kuc`) et la ligne `DIVERGENCE …` complète :

```
```

Un appareil qui donne « 0 divergence » est aussi une bonne nouvelle : dis-le-nous.
