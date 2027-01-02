# S117-G — Contrôle d'intégration sur la candidate finale R2

Le même script `catalog_demo.py` de l'archive S117-G originale a été exécuté sans modification sur la candidate V3.6.0 R2, SHA256 `4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a`. Deux rejeux complets produisent les mêmes octets (requête et résultat). Les trois scénarios sont exactement identiques à ceux obtenus sur R1, hors empreinte identifiant la candidate.

- Observation seule : 4 hypothèses compatibles.
- Intervention sur le système : 2 compatibles.
- Intervention instrumentale indépendante : 1 compatible, statut CONDITIONAL_SINGLETON_NOT_CERTIFIED, qualification physique NOT_ESTABLISHED.
- Les futurs résultats demeurent indisponibles avant leurs coupures déclarées.
- Le tirage Monte-Carlo de catalogue ne réduit jamais l'ensemble exact.

Ce test d'intégration synthétique vérifie la conservation des ensembles conditionnels, pas une causalité réelle. Le moteur et les preuves R1 sont inchangés.
