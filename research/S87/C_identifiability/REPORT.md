# S87-C — Géométrie transversale et limites de l'identification du temps

**4/6 critères préfixés franchis.** Les paramètres ont été gelés sur 80 groupes de développement, puis l'archive privée S87-ABC (SHA-256 `98a63df1deb1c98213a1eb74db7bb801d7a744935c40e71fd295638c4021035c`) a été publiée et relue à l'octet avant la première ouverture de la réserve. 480 nouveaux groupes × deux orientations (960) ; chaque orientation partage le même nuage que son inverse, donc les groupes, non les orientations, sont les unités indépendantes.

| Famille | Spearman signé, véritable ancre, graphe | Même ancre, distance euclidienne | Couverture graphe |
|---|---:|---:|---:|
| Linéaire | 0,996331 | 0,996514 | 100 % |
| Cubique monotone | 0,997145 | 0,997131 | 100 % |
| Arc | 0,997640 | 0,996202 | 100 % |
| Onde | 0,969900 | 0,967132 | 100 % |
| Repli | 0,003629 | 0,005107 | 100 % |
| Boucle | 0,009014 | 0,009163 | 100 % |

La médiane signée PCA sans ancre vaut zéro dans chaque famille par construction appariée ; cela ne veut pas dire que le rang non orienté ne contient aucune géométrie, mais que le sens n'est pas identifiable à partir du nuage seul. Même propriété pour la fausse ancre, fixée identiquement pour les deux orientations. Avec l'ancre de départ, la médiane des deux familles ouvertes est 0,997145 pour le graphe et 0,997131 pour la distance directe. L'amélioration groupée médiane graphe moins distance vaut -0,00000678 (IC exploratoire groupé 95 % [-0,00000678 ; 0]). Le graphe ne bat pas le comparateur de la marge fixée ; pas d'adoption algorithmique.

## Contre-exemple analytique

Les lois stationnaires des deux mécanismes de retournement d'un bit sont identiques à chaque coupe indépendante dans les dix espaces déclarés, alors que les probabilités de transition sont 0,05 et 0,95. Avec priors équilibrés, risque de Bayes exact 1/2 sans appariement et 1/20 avec deux états du même sujet. L'hypothèse d'indépendance des coupes est nécessaire : un suivi agrégé d'une même population pourrait conserver des corrélations temporelles. Les 4 110 assertions rationnelles réussissent. Égalité du nuage et de l'ordre latent sous deux horloges monotones de durées différentes : l'ordre n'est pas la durée physique.

## Lecture scientifique

Une structure transversale peut porter un ordre partiel, une géométrie, des associations et une information prédictive. Pour la transformer en dynamique orientée, il faut un mécanisme identifiable, une ancre externe, une mesure appariée ou une intervention. Le résultat très faible sur replis et boucles montre que la couverture numérique du graphe ≠ qualification de l'ordre physique : C8 doit distinguer ces notions. Les familles non injectives ne sont pas masquées. Le nombre de coordonnées D=1…10 ne certifie ni dimension fractale ni dimension physique. TLog, la référence 4 et les classes ne sont pas validés par cette expérience.

Le fichier HELD_RESULTS.csv est entièrement synthétique et ne contient aucune donnée humaine. Deux fichiers reproduits à l'octet. Voir PROTOCOL_S87_C.md, DEV_FREEZE.json, SUMMARY.json, experiment.py, PREHELD.sha256 et la carte PNG.
