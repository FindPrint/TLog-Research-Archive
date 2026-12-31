# S34-E — Information conservée versus information perdue (banc exact)
Les coordonnées des fichiers sont en demi-unités, donc diviser par 2 pour lire les amplitudes physiques du modèle construit. Les 4 mondes P,I et 4 amplitudes sont équiprobables, les poids des bruits ±2,0 sont 1,2,1 (entiers). Le modèle "gain" ajoute trois gains d'étalon indépendants (0,5;1;2), non observés. 256 poids élémentaires pour les conditions nominales, 768 pour gain. Il ne s'agit pas de 256 ou 768 trajectoires physiques effectivement mesurées; dénombrement exact.
| Observation, modèle connu | Erreur Bayes | Couverture à prob. ≥0,9 | Risque sélectif | H(P,I|obs) bits |
|---|---:|---:|---:|---:|
| Complémentaire brut |7,03%|81,25%|0%|0,18396|
| Complémentaire clip8 |23,05%|43,36%|0%|0,54424|
| Complémentaire clip16 |17,97%|57,81%|0%|0,41745|
| Clip8 + indicateur binaire |20,70%|49,61%|0,79%|0,49925|
| Clip8 + dépassement signé continu exact |7,03%|81,25%|0%|0,18396|
| Redondant brut |44,14%|29,69%|0%|1,04140|
| Gain de référence inconnu, brut |18,88%|51,17%|0%|0,47477|
Le signlog bijectif et la paire clip+overflow exact donnent les mêmes partitions et mesures que brut sous oracle. Le clip détruit de l'information quand valeurs brutes distinctes deviennent identiques. Exemple: observations (8,8) et (14,8) en unités initiales correspondent respectivement à vérités P seulement et P+I (supports purs construits); clip±8 conserve (8,8) dans les deux cas. Le flag du seul dépassement distingue ces deux cas, mais pas toutes les amplitudes; son erreur est encore supérieure dans ce banc. Une transformation injective préserve l'information mathématique dans ce modèle, **pas la performance nécessaire d'un classificateur appris**. L'approximation numérique et la couverture d'entraînement doivent être contrôlées indépendamment.
Transfert du postérieur nominal complémentaire dans un monde où les deux instruments reflètent P+I : couverture 77,34%, risque 48,99%; sous gain différentiel inconnu : 67,58% de couverture, 17,92% de risque. Ces règles annoncent une probabilité ≥0,9 sous modèle nominal; elle n'est pas calibrée sous le monde changé. Aucun oracle universel. Un second capteur redondant peut réduire le bruit mais ne distingue pas P de I si la loi d'observation est identique. Comparaison X seul (budget inférieur) explicitement descriptive.
Le code vérifie l'identité des partitions sous représentations inversibles, et l'impossibilité d'améliorer le risque Bayes ou l'information conditionnelle par le seul écrêtage, dans cette distribution. Résultats JSON et CSV et journal reproduits à l'octet près. Aucun modèle TLog exécuté dans ce banc et aucune adoption.
