# S95-B — Qualifier la réponse mesurée, pas pondérer TLog

## Question scientifique
Le paramètre w de résolution est-il réellement mesurable et prédictif d’une erreur de réponse, sans adaptation au domaine ni déplacement du seuil 4 ? Nous testons ici une borne conditionnelle d’erreur de mesure, et non une nouvelle loi de régime.

La réponse centrale observée est R = [med(Y(+h)) − med(Y(−h))]/(2h r_y). Si les deux mesures sont uniquement arrondies au plus proche avec pas connu q, sans écrêtage, et si h et r_y sont indépendamment connus et positifs, la différence avec la même acquisition analogique est bornée par B = q/(2h r_y). Chaque médiane varie d’au plus q/2 par la propriété 1-Lipschitz en norme sup. Des magnitudes différentes ε+ et ε− donneraient plus généralement (ε+ + ε−)/(2h r_y). Ce n’est pas une garantie contre erreur de référence, bruit, biais, dérive, saturation ni erreur de population.

**Témoin exact :** les lois y=u et y=0,8u sur u={−2,−1,0,1,2}, arrondi à pas 1, donnent la même observation [−2,−1,0,1,2]. q/IQR=0,5 dans les deux cas, alors que l’erreur de pente vaut 0 ou 0,2. Le diagnostic d’erreur n’est pas identifiable par l’observation seule, même après répétition déterministe.

## Protocole gelé
32 DEV / 48 CAL / 96 HELD, cinq conditions instrumentales appariées (ROUND, NOISE, GAIN, DRIFT, CLIP), trois demi-interventions h=0,25/0,5/1, 96 observations et 48 points de référence pour répétabilité par acquisition. Toutes les conditions utilisent le même coût, le même ordre explicite et la même vérité intrinsèque par monde. Les familles HELD ainsi que pas et cadences diffèrent de ceux du développement. 880 batteries F3 du monolithe V3.4.1 intactes, 25 520 sorties du registre 29, masques conservés. Les trois h ne sont jamais traités comme trois mondes indépendants. Aucune classification physique, aucune revendication clinique, et aucun moyennage inter-ancres.

Seuils gelés à 60% de couverture sur CAL ROUND uniquement sans étiquettes d’erreur. Une erreur >0,15 est un seuil de simulation fixé avant HELD, pas une tolérance universelle. Comparaison à couverture commune 60% par classement HELD descriptive seulement ; seuil CAL opérationnel évalué séparément. IC99% par 2 000 bootstrap de mondes entiers.

## 1. Qualification mathématique
4096 contrôles randomisés de la borne : aucune violation ; excès maximal -1.0988e-05. Erreur d’invariance d’unité affine positive maximale 3.3751e-14.

| Condition | N réponses | Violations sur quantifié – analogique | Violations vs vérité finie | Violations vs vérité sans bruit |
|---|---:|---:|---:|---:|
| CLIP | 288 | 0 | 126 | 128 |
| DRIFT | 288 | 0 | 108 | 109 |
| GAIN | 288 | 0 | 183 | 184 |
| NOISE | 288 | 0 | 17 | 24 |
| ROUND | 288 | 0 | 0 | 6 |

La colonne « quantifié – analogique » mesure exclusivement la contribution numérique d’arrondi, y compris lorsqu’un capteur est déjà biaisé avant ADC. La colonne « vérité finie » mesure l’écart avec les mêmes signaux intrinsèques avant toute distorsion instrumentale. La vérité sans bruit n’est pas la même cible.

## 2. Comparateurs, ROUND HELD, erreur de réponse finie
| Méthode | Seuil CAL | Couverture HELD fixe | Risque fixe | AUC erreur | Couverture par rang | Risque par rang | IC99% du risque de méthode moins B |
|---|---:|---:|---:|---:|---:|---:|---|
| BOUND | 0.175 | 45.14 % | 0/130 (0.00 %) | 0.92222 | 59.72 % | 1/172 (0.58 %) | — |
| EMP_SE | 0.0262946 | 62.15 % | 14/179 (7.82 %) | 0.70922 | 59.72 % | 14/172 (8.14 %) | [0.01813 ; 0.14661] |
| INV_IQR | 1.93655 | 69.79 % | 32/201 (15.92 %) | 0.56051 | 59.72 % | 24/172 (13.95 %) | [0.05729 ; 0.21515] |
| Q | 0.154042 | 52.08 % | 14/150 (9.33 %) | 0.68994 | 59.72 % | 19/172 (11.05 %) | [0.04819 ; 0.17199] |
| Q_IQR | 0.16 | 52.08 % | 8/150 (5.33 %) | 0.77064 | 59.72 % | 12/172 (6.98 %) | [0.01761 ; 0.11602] |
| Q_REF | 0.15 | 44.79 % | 0/129 (0.00 %) | 0.84200 | 59.72 % | 10/172 (5.81 %) | [0.01546 ; 0.09459] |
| REP_IQR | 0 | 98.96 % | 50/285 (17.54 %) | 0.50000 | 59.72 % | 32/172 (18.60 %) | [0.10564 ; 0.26052] |
| REP_REF | 0 | 100.00 % | 52/288 (18.06 %) | 0.50000 | 59.72 % | 34/172 (19.77 %) | [0.11243 ; 0.27617] |

La comparaison à couverture fixe ne signifie pas couverture identique. La méthode par rang est descriptive et ne constitue pas une règle prospective. AUC mesure seulement un classement de grandes erreurs, pas le risque à couverture donnée. Les égalités de score (notamment répétabilité nulle sous quantification) sont nombreuses; la couverture sur seuil CAL peut donc différer considérablement de la cible.

## 3. Contrat analytique B<=0,15 : distorsions déclarées ou cachées
| Condition | Accepté si on suppose l’arrondi seul | Erreur finie sous hypothèse cachée | Erreur population sous hypothèse cachée | Accepté si condition déclarée |
|---|---:|---:|---:|---:|
| CLIP | 130/288 (45.14 %) | 74/130 (56.92 %) | 74/130 (56.92 %) | 0 |
| DRIFT | 130/288 (45.14 %) | 22/130 (16.92 %) | 25/130 (19.23 %) | 0 |
| GAIN | 130/288 (45.14 %) | 106/130 (81.54 %) | 106/130 (81.54 %) | 0 |
| NOISE | 130/288 (45.14 %) | 1/130 (0.77 %) | 0/130 (0.00 %) | 0 |
| ROUND | 130/288 (45.14 %) | 0/130 (0.00 %) | 0/130 (0.00 %) | 130 |

Le refus automatique sur distorsions connues est un contrat de portée, pas un détecteur de défaut inconnu. Un « zéro erreur » objectif sur ROUND est expliqué par la construction mathématique quand B<=tolérance, pas par une découverte empirique de TLog. Les colonnes de risque ne découpent jamais chaque h en échantillon indépendant. Aucun seuil n’est déplacé après HELD.

## 4. Effet de l’échelle d’intervention
| h | Couverture de B, seuil CAL | Risque réponse finie | Couverture q/IQR, seuil CAL | Risque q/IQR |
|---:|---:|---:|---:|---:|
| 0.25 | 16.67 % | 0/16 (0.00 %) | 52.08 % | 8/50 (16.00 %) |
| 0.5 | 44.79 % | 0/43 (0.00 %) | 52.08 % | 0/50 (0.00 %) |
| 1.0 | 73.96 % | 0/71 (0.00 %) | 52.08 % | 0/50 (0.00 %) |

Une même résolution q n’implique pas une même erreur de pente: l’écart entre niveaux 2h et l’unité r_y comptent. q seul dépend de l’unité du signal; q/IQR décrit plutôt le rapport de résolution à la dispersion globale acquise. Les deux peuvent classer différemment des acquisitions ayant le même support. Le seuil B<=tolérance est une condition suffisante pour l’arrondi seul, jamais nécessaire pour une acquisition particulière.

## 5. Portes préfixées
- G1_math_rounding_contribution : PASS
- G2_finite_truth_round_only : PASS
- G3_frozen_bound_coverage_risk : FAIL
- G4_matched_bound_beats_Q_IQR : PASS
- G5_no_certification_nonround : PASS
Total : 4/5. G1, G2 et G5 vérifient une propriété technique et le domaine de validité, non la supériorité statistique ni une nouvelle théorie physique.

## 6. Registre de métrologie
| Champ F3 | ROUND | NOISE | GAIN | DRIFT | CLIP |
|---|---:|---:|---:|---:|---:|
| BoxCounting | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| CorrelationD2 | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| DFA_Dim | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| FisherInfo | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| GraphDimension | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| Higuchi | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| Hurst | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| HurstRS_Raw | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| InformationD1 | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| Katz | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| LZ76_Witness | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| LevinaBickel | 94/96 | 96/96 | 95/96 | 96/96 | 67/96 |
| LocalPCA | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| MFA_Dim | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| MaxLyapunov | 95/96 | 96/96 | 95/96 | 96/96 | 72/96 |
| MultifractalDeltaAlpha | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| PCAIntrinsic95 | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| PermutationEntropy | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| Petrosian | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| SampleEn | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| Sevcik | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| SingularityFmax | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| SpectralBeta | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| SpectralDimension | 0/96 | 0/96 | 0/96 | 0/96 | 0/96 |
| SpectralDimensionBruteInfo | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| SpectralR2 | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| SpectralRegime | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| TwoNN | 92/96 | 91/96 | 93/96 | 96/96 | 60/96 |
| VisibilityGraph | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |

Ces champs servent à conserver les observations de métrologie et de sécurité, pas à établir une nouvelle dimension moyenne ou à créer une validation factice. La catégorie SpectralRegime reste catégorielle. Les ND et exactes dépendances du registre ne sont pas imputés pour cette étude. Les scores d’erreur n’utilisent pas les 29 champs pour ne pas confondre la qualification de l’observation avec une prédiction de régime.

## 7. Vérification et limites
L’audit arithmétique indépendant recalcule 16997 assertions à partir des enregistrements, et contrôle les sept fichiers du gel. Quatre mondes réservés et leurs 20 batteries sont reproduits à l’octet près, et tous les scores/statistiques du résumé sont recalculés exactement.

Ce test simulé contrôle une hypothèse métrologique précisément mesurable, non l’erreur d’un instrument réel sans calibration indépendante. Pour tester le risque physique d’un défaut masqué, il faut une référence supplémentaire/une intervention réelle indépendante, et un nombre suffisant d’essais indépendants. La procédure n’est pas une garantie générale de réponse linéaire, de criticité, de causalité, d’identification de la dimension d ou de la référence 4. Le monolithe reste intact et le modèle TLog original ne reçoit aucun poids w universel.

## Incident logiciel post-gel, R1
Le script gelé a écrit la totalité de HELD (480 acquisitions), puis a échoué dans summarize avant d’émettre le résultat : UnboundLocalError, le nom local m dans la dernière ligne masquait le module du registre. L’adaptateur R1 remplace exclusivement 6 occurrences de ce nom local par matched_scores ; aucun seuil, formule, critère, modèle, donnée ou observation n’a changé. Les journaux, le fichier gelé, le diff, le SHA256 du code et le SHA256 des données sont conservés. Les statistiques sont recalculées à partir de HELD déjà écrit, non régénéré pour la récupération.
Le gel est conservé à l’octet près et la sauvegarde privée a été relue avant l’ouverture HELD. Le rejeu a lieu après le gel et ne constitue pas une réserve supplémentaire.

Contrôle complémentaire : 96/96 mondes HELD, 480 batteries, toutes les acquisitions, champs et scores conservés rejoués à l’octet près.
