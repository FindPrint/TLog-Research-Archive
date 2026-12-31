# S49 — Oracle binaire de budget et identifiabilité
105 combinaisons de paramètres (7 probabilités d'erreur, 5 dépendances d'erreurs, 3 modèles d'observation). 352 contrôles fixés, tous réussis. Deux exécutions du JSON identiques à l'octet. Les lois jointes sont des fractions rationnelles exactes, les entropies en bits des calculs flottants. Ni portage ni changement du monolithe.

| Modèle, p | Corrélation mélange rho | Info Y (bits) | Erreur Bayes | Décisions à risque conditionnel ≤0,10 |
|---|---:|---:|---:|---:|
| Redondant 0,10 | 0 | 0 | 50 % | 0 % |
| Complémentaire 0,10 | 0 | 0,31992 | 18 % | 0 % |
| Complémentaire 0,10 | 1 | 1 | 0 % | 100 % |
| Complémentaire 0,50 | 0 | 0 | 50 % | 0 % |
| Complémentaire 0,50 | 1 | 1 | 0 % | 100 % |

Le XOR entre une mesure Y⊕U⊕E et une mesure U⊕E élimine la nuisance et le bruit commun exact **par construction**, même lorsque chaque erreur E est maximale individuellement. Ce n'est ni une propriété universelle des erreurs corrélées, ni un conseil général de fusion : un bruit commun peut au contraire masquer les changements physiques selon l'architecture. Sans mesure complémentaire, le changement latent Y est indépendant des observations redondantes dans les 35 réglages étudiés. Ajouter une mesure contextuelle U bruitée peut apporter de l'information, mais augmente le budget d'acquisition. Ajouter les quatre transformations déterministes d'observations (XOR, somme, égalité, encodage) ne modifie aucune des lois conditionnelles de Y une fois A,B connus, quelle que soit la grille. L'amélioration d'un modèle fini peut être utile sans être une création d'information.

Pour chaque configuration, construire une autre loi avec Y inversé et un même marginal des mesures. Le mélange équiprobable sans information sur le modèle donne 50 % d'erreur pour toute décision forcée et 0 % de couverture au risque conditionnel ≤10 %. C'est une borne d'identifiabilité dans ce modèle, pas une limite universelle quantitative. Ce contre-exemple explique la nécessité de documenter les hypothèses et le contexte d'instrumentation, et non simplement le score de contradiction.

Rejeu : `python oracle49.py` (Python standard, aucune dépendance); vérifier `GEL_ORACLE.sha256` avant exécution. La matrice complète des 105 cas est dans oracle49.json. Le script ne fait aucune classification physique ni clinique.
