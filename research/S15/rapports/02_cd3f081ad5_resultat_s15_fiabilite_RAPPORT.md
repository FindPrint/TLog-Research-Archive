# S15 — Contradictions entre estimateurs et fiabilité de l'observation

Campagne synthétique indépendante, graine OS unique 98652283 après gel. Le noyau S14 reste intact. 36 cas d'entraînement, 12 calibration, 48 cas réservés de familles distinctes, dont 24 défauts d'instrument A. 8 paires supplémentaires d'ambiguïté contrôlée, hors ajustement et contraste primaire. Chaque observation comporte trois époques de 64 ou 96 mesures et deux capteurs synchrones : 624 batteries natives, 81 variantes.

Le label indique le défaut instrumental injecté sur A, non une classification universelle de régime ou une erreur RMS dépassant un seuil. Six mécanismes sont distingués : défaut A persistant, A intermittent, défaut gain commun, changement physique, défaut B seul, stationnaire/bruit. Les vérités physiques et RMS restent archivées indépendamment des descripteurs.

Les contradictions sont calculées sur les variations numériques standardisées par la seule population de développement, par comparaison avec la médiane des autres champs de la même classe (leave-one-field-out), différences intercapteurs, signes, deux époques de persistance, contrastes de médianes de classes et interactions triples. Les médianes de classe sont des profils dérivés, non les ancres physiques natives et non des mesures indépendantes. Aucune persistance de longue durée n'est inférée. Le champ spectral catégoriel n'est pas converti en pseudo-dimension. Les retraits reconstruisent tous les agrégats sans le champ retiré. Les valeurs N/A subsistent jusqu'au modèle, avec imputation et indicateurs réservés à l'apprentissage.

| Variante | Brier réservé (48) | Erreurs parmi 24 retenus | Couverture opérationnelle | Risque opérationnel |
|---|---:|---:|---:|---:|
| Simple | 0,252262 | 8 | 19/48 | 6/19 |
| Profils bruts | 0,408636 | 12 | 24/48 | 12/24 |
| Contradictions seules + simple | 0,403875 | 12 | 34/48 | 16/34 |
| Profils + contradictions + simple | 0,432073 | 13 | 29/48 | 15/29 |
| C4 indirecte | 0,404663 | 10 | 26/48 | 12/26 |
| d + simple | 0,250313 | 8 | 21/48 | 7/21 |
| T_log + simple | 0,239785 | 8 | 21/48 | 7/21 |
| d et interaction avec ln(n) + simple | 0,253579 | 9 | 24/48 | 9/24 |

Deux contrastes gelés testent le profil combiné. Différence de Brier vis-à-vis du simple +0,179811, IC97,5 % [+0,040583 ; +0,330424]. Vis-à-vis du profil brut +0,023437, IC [-0,055123 ; +0,109102]. Aucun des deux ne satisfait les critères d'adoption. Le second ne démontre ni amélioration ni équivalence. Le premier montre une détérioration dans ce banc pilote. La faible taille d'apprentissage et le grand nombre de dimensions constituent des limites importantes. Les 29 ajouts, 29 retraits, 15 sous-ensembles et toutes les strates figurent dans results.json. Les résultats localement favorables à certains champs sont descriptifs, non corrigés pour sélection multiple.

À n variable, le modèle T_log obtient un Brier légèrement inférieur à celui du modèle d, mais les erreurs au risque sélectif sont identiques. Ce contraste est secondaire. T=(d−4)ln(n) est déterministe conditionnellement à d,n ; inverse maximale mesurée à 4,44×10⁻¹⁶. Un changement de paramétrisation peut changer un modèle régularisé sans ajouter d'information.

Pour les huit paires ambiguës, les signaux complets des deux capteurs sont strictement identiques dans les mondes « changement d'amplitude physique » et « gain instrumental commun ». Tous les 81 modèles produisent des scores identiques sous les labels opposés. Une décision binaire déterministe sur ces seuls signaux commet une erreur sur deux au total des paires équilibrées. Ce contrôle isole une impossibilité d'identification pour le générateur, pas un échec universel du calcul de profils.

Disponibilité réservée : 288 profils, CorrelationD2 19/288, dimension spectrale physique 34/288, MFA et MaxLyapunov 281/288, SampleEn 284/288. Les autres champs sont présents, sans garantie de validité physique pour toute application. Aucune nouvelle classe ni règle de décision adoptée.

Rejeu cache exact : 104 observations/624 profils conservés, toutes empreintes de signaux et vérités régénérées, modèles/seuils/scores/métriques identiques, mutation des labels réservés sans modification des scores, ambiguïtés exactes. Pas de seconde exécution native de chaque batterie. Voir replay_verification.json. Le gel est dans GEL.sha256, le verrou dans LOCK.json, les sorties scellées dans SEALED_SCORES.json. Les checkpoints sont suffisants pour rejouer l'évaluation sans recalcul des batteries.
