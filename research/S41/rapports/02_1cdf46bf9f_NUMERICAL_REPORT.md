
## Voie2 et qualification du panneau

272/272 profils F2 uniques exécutés (mode complete); 64 points, B_boot=B_iaaft=B_perm=3, stress étendu non exécuté: insuffisant pour valider une décision à 5 %.
Verdicts hypothèse de référence : {'pas de plateau': 241, 'indéterminé': 19, 'indéterminé (porte C4)': 12}. Plateaux D2 disponibles (existence seule, non qualification inférentielle): 22.
Porte C4 : {'NON_APPLICABLE_NON_POWERLAW': 218, 'PASS': 17, 'FAIL': 12, 'DEGRADED': 25}.

Relation T_log=(d−4) ln n vérifiée sur 336/336 références; n fixe donc pas d’information de classement indépendante de d. Le T_log est conservé dans les sorties mais n’est pas ajouté comme duplicata de d dans les modèles.

Diagnostics natifs, nombre évaluables sur 272 profils uniques : {'autocorr_lag1': 272, 'sample_en_vs_perm': 241, 'spectral_non_flat': 272, 'time_reversal_asymmetry': 272}.

## Validation sur les deux familles indépendantes (réserve)

### Origine trois classes (physique, instrument, aucun saut)
| Modèle fixé | Comparateur / ajout | Perte log (nats) | Erreurs | Alertes sur aucun saut |
|---|---|---:|---:|---:|
| ridge | simple | 0.12968 | 1/28 | 1 |
| ridge | simple+F1+F2 | 0.06202 | 1/28 | 1 |
| ridge | simple+F1+F2+F3_original | 0.06404 | 0/28 | 0 |
| ridge | simple+F1+F2+F3_candidate | 0.06227 | 0/28 | 0 |
| ridge | simple+F1+F2+F3_candidate+contradictions | 0.04991 | 0/28 | 0 |
| ridge | simple+contradictions | 0.02437 | 0/28 | 0 |

ridge: ajout complet vs simple Δlogloss -0.07977, IC bootstrap groupes 95 % [-0.23462;+0.03453], Δerreurs -1, Δalertes -1, grille exploratoire satisfaite: False. Ajout des contradictions après F1/F2/F3 R2 : Δlogloss -0.01236, IC [-0.03227;+0.00748], Δerreurs +0.

| Modèle fixé | Comparateur / ajout | Perte log (nats) | Erreurs | Alertes sur aucun saut |
|---|---|---:|---:|---:|
| trees | simple | 0.30397 | 0/28 | 0 |
| trees | simple+F1+F2 | 0.38220 | 7/28 | 0 |
| trees | simple+F1+F2+F3_original | 0.40873 | 7/28 | 0 |
| trees | simple+F1+F2+F3_candidate | 0.40414 | 8/28 | 0 |
| trees | simple+F1+F2+F3_candidate+contradictions | 0.41935 | 8/28 | 0 |
| trees | simple+contradictions | 0.34134 | 3/28 | 0 |

trees: ajout complet vs simple Δlogloss +0.11539, IC bootstrap groupes 95 % [+0.09381;+0.13881], Δerreurs +8, Δalertes +0, grille exploratoire satisfaite: False. Ajout des contradictions après F1/F2/F3 R2 : Δlogloss +0.01521, IC [-0.00084;+0.03194], Δerreurs +0.

### Origine physique contre instrument uniquement
| Modèle fixé | Comparateur / ajout | Perte log (nats) | Erreurs | Alertes sur aucun saut |
|---|---|---:|---:|---:|
| ridge | simple | 0.06127 | 0/8 | 0 |
| ridge | simple+F1+F2 | 0.09382 | 0/8 | 0 |
| ridge | simple+F1+F2+F3_original | 0.11363 | 1/8 | 0 |
| ridge | simple+F1+F2+F3_candidate | 0.11328 | 1/8 | 0 |
| ridge | simple+F1+F2+F3_candidate+contradictions | 0.19117 | 0/8 | 0 |
| ridge | simple+contradictions | 0.10146 | 0/8 | 0 |

ridge: ajout complet vs simple Δlogloss +0.12990, IC bootstrap groupes 95 % [+0.06240;+0.17284], Δerreurs +0, Δalertes +0, grille exploratoire satisfaite: False. Ajout des contradictions après F1/F2/F3 R2 : Δlogloss +0.07789, IC [+0.01208;+0.14370], Δerreurs -1.

| Modèle fixé | Comparateur / ajout | Perte log (nats) | Erreurs | Alertes sur aucun saut |
|---|---|---:|---:|---:|
| trees | simple | 0.31801 | 0/8 | 0 |
| trees | simple+F1+F2 | 0.39913 | 0/8 | 0 |
| trees | simple+F1+F2+F3_original | 0.41499 | 0/8 | 0 |
| trees | simple+F1+F2+F3_candidate | 0.41951 | 0/8 | 0 |
| trees | simple+F1+F2+F3_candidate+contradictions | 0.44882 | 0/8 | 0 |
| trees | simple+contradictions | 0.43429 | 0/8 | 0 |

trees: ajout complet vs simple Δlogloss +0.13081, IC bootstrap groupes 95 % [+0.10503;+0.15658], Δerreurs +0, Δalertes +0, grille exploratoire satisfaite: False. Ajout des contradictions après F1/F2/F3 R2 : Δlogloss +0.02931, IC [+0.00873;+0.04434], Δerreurs +0.

Les IC sont indicatifs (quatre groupes latents de réserve), non des preuves de généralité. Les erreurs sont évaluées au seuil de décision de classe maximale fixé, les scores probabilistes restent strictement distincts de l’exactitude. Le test préétabli exige des gains convergents des deux algorithmes; aucun choix rétrospectif du meilleur score ne permet l’adoption.

## Ablations de flux et résidus de contradictions

**ridge**
| Variante | Perte log | Erreurs |
|---|---:|---:|
| A | 0.38166 | 5/28 |
| B | 0.65625 | 6/28 |
| simple_both | 0.12968 | 1/28 |
| A_profile | 0.27537 | 4/28 |
| B_profile | 0.72434 | 5/28 |
| AA_profile | 0.25933 | 4/28 |
| BB_profile | 0.78306 | 5/28 |
| both_profile | 0.04779 | 0/28 |
| simple_raw_contradictions | 0.02437 | 0/28 |
| simple_residual_contradictions | 0.07842 | 1/28 |

Ajout résidus après simple : Δlogloss -0.05126, IC [-0.20016;+0.04630].

**trees**
| Variante | Perte log | Erreurs |
|---|---:|---:|
| A | 0.46507 | 8/28 |
| B | 0.48656 | 4/28 |
| simple_both | 0.30397 | 0/28 |
| A_profile | 0.55527 | 8/28 |
| B_profile | 0.56684 | 8/28 |
| AA_profile | 0.53456 | 8/28 |
| BB_profile | 0.57058 | 8/28 |
| both_profile | 0.43566 | 8/28 |
| simple_raw_contradictions | 0.33632 | 2/28 |
| simple_residual_contradictions | 0.37805 | 5/28 |

Ajout résidus après simple : Δlogloss +0.07408, IC [+0.05218;+0.10694].

Résidus calculables : 15120/15120 emplacements. Résidualisation Ridge α=10, cross-fit par groupe DEV, support/centrage sans labels sur DEV, aucune consultation HELD. Ce n’est pas une séparation physique de cause; teste l’information au-delà d’une représentation statistique simple. A/B solo comparables en coût d’observation; ajout B à A coûte davantage, AA/BB sont copies sans nouvelle information et non mesures réellement répétées.

## Sensibilité à la déduplication algébrique
456/528 relations non orientées conservées dans le modèle de sensibilité (atlas brut inchangé). C3=LevinaBickel et C4=SpectralDimension supprimés comme nœuds d’ancre dupliqués, comparaisons de C1/C2 à leurs contributeurs directs exclues.
- ridge, Δlogloss ajout de contradictions dédupliquées après profils : -0.00577, IC [-0.02011;+0.00743], Δerreurs +0.
- trees, Δlogloss ajout de contradictions dédupliquées après profils : +0.00802, IC [-0.01922;+0.02784], Δerreurs +0.

## Analyse secondaire exploratoire des quatre propriétés de générateur
Décidée après le constat F1 toutes saturation; les labels sont propres aux générateurs, pas les quatre classes physiques universelles. Test seulement 16 cas réservés (4 groupes).
- ridge / simple: perte 0.97468, erreurs 3/16.
- ridge / native: perte 0.35994, erreurs 3/16.
- ridge / contradictions: perte 0.33613, erreurs 3/16.
- ridge / simple+native+F2+F3+contradictions: perte 0.13913, erreurs 0/16.
- trees / simple: perte 0.69058, erreurs 2/16.
- trees / native: perte 0.67721, erreurs 4/16.
- trees / contradictions: perte 0.79603, erreurs 2/16.
- trees / simple+native+F2+F3+contradictions: perte 0.51594, erreurs 1/16.

## Décision
Conserver C1–C4 et les trois outils inchangés. L’atlas permet d’objectiver des désaccords fortement dépendants du générateur et du support, et de distinguer une incompatibilité de qualification d’une conclusion négative. Il ne démontre ni une nouvelle phase physique, ni une classe supplémentaire, ni une capacité universelle de distinguer la source d’un gain. Le nombre de groupes, le caractère simulé du banc et les faibles budgets F2 empêchent une adoption confirmatoire. Toute augmentation de complexité doit démontrer un bénéfice indépendant contre les comparateurs physiques et statistiques simples.
