# Reproduction et périmètre
Les originaux ne sont pas contenus dans ce ZIP; le code n'exécute aucun monolithe. Utiliser Python 3.12 ou compatible, aucune dépendance externe.
- archive publique S73 de référence : dépôt FindPrint/TLog-Research-Archive, outil TLog_V3_2_5_Universel_Candidate.py (SHA dans registry) et dossier public theory/ des deux textes d'origine.
- depuis une copie fraîche de l'audit, vérifier sha256sum -c MANIFEST.sha256.
- exécuter python build_registry.py --source /chemin/TLog_V3_2_5_Universel_Candidate.py --theory-dir /chemin/theory.
- exécuter python analytic_controls.py.
- comparer de nouveau les empreintes du JSON registry et du JSON contrôles. La reproduction publique ne nécessite pas de lire la nouvelle théorie privée; sa vérification initiale se limite à la provenance dans registry. Avec accès autorisé, l'auteur peut fournir --private-original ... --private-projection ... pour vérifier les empreintes et la différence de saut terminal. Aucun contenu privé n'est copié dans la sortie.
- tous les estimands sont des propositions statiques/contrôles analytiques. Aucune exécution des réserves A/B/C ni nouvelle validation expérimentale n'est revendiquée.
