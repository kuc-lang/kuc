# Sécurité

Si tu penses avoir trouvé une faille de sécurité dans KuC (par exemple une exécution de code inattendue à partir d'un fichier `.kuc`, ou un problème dans les outils d'envoi), **ne l'écris pas dans une issue publique**.

Utilise le signalement privé de GitHub : onglet **Security** du dépôt → **Report a vulnerability**. Décris ce que tu as vu, la version (`python kuc.py --version`) et, si possible, un petit programme qui reproduit le problème.

Un résultat faux sur un GPU (une `DIVERGENCE` entre l'émulateur et l'appareil) n'est **pas** une faille : ouvre un « Rapport GPU » ordinaire, il aide le projet.
