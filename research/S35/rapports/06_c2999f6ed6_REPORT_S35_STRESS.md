# S35 — Stress synthétique des interventions discriminantes

## Portée, protocole, budget et causalité
Ce volet éprouve un choix d’intervention abstrait et non les estimateurs TLog natifs. Les quatre hypothèses P/I ne sont pas C1–C4. Il ne pilote pas de capteur réel. 8 scénarios × 3 réplications; par réplication 21 groupes de développement, 12 de calibration, 21 de réserve; 48 cas par groupe. Les 3 024 cas réservés par scénario représentent 63 groupes générés indépendants, mais seulement trois familles de réserve D/E/F. Les familles de développement A/B/C sont disjointes. Les IC de groupe ne sont pas des IC de transfert sur toutes familles physiques possibles.
Quatre vraisemblances ajustées par répétition/scénario (pool et trois familles train), donc 96 ajustements catégoriels. Dix politiques évaluées, 240 exécutions de politique sur réserve (hors les 20 couples candidats calibration et calcul oracle rétrospectif). Chaque politique reçoit la même lecture initiale et exactement deux tentatives distinctes du menu autorisé, réponse éventuellement indisponible. Coût total 9 072 par scénario/politique, 6 048 tentatives. Coût de l’apprentissage complet des réponses potentielles non étudié. Un retard ne devient jamais une valeur disponible a posteriori durant la décision; c’est un code d’indisponibilité à l’échéance. La réponse censurée n’est pas un zéro physique. L’observation de la famille de réserve et la vérité ne sont pas données à la politique.
Le décodeur commun pose une indépendance conditionnelle entre réponses, qui est violée lors des dérives communes. Le critère robuste utilise le minimum de la séparabilité pairwise totale variation pondérée par le produit des probabilités des hypothèses sur trois familles historiques. Cela constitue une famille d’incertitudes apprises, pas une enveloppe garantie de toute dérive. La variante robust_mix change seulement le décodeur et la confiance; robust_guard conserve le décodeur pool mais utilise confiance minimum et garde de discrimination. Aucun réglage selon réserve, aucun choix de meilleur modèle sur les résultats réservés.

## 1. Performances par scénario et politique

Brier quatre classes divisé par quatre, logloss naturelle, erreurs sur 3024 cas, erreurs de classement à 1512 choix, risques parmi acceptées au seuil gelé. La couverture à seuil fixe n’est pas supposée exactement 50 %. Les comparaisons de classement à 50 % ne sont pas une règle opérationnelle.

### clean_no_pair
| Politique | Brier | Logloss | Erreurs | Erreurs à 1512 choix | Acceptées | Erreurs acceptées | Risque | Réponses disponibles / 6048 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| best_fixed_cal | 0.06238 | 0.43740 | 553 | 30 | 1551 | 35 | 0.023 | 5789 |
| confidence | 0.03523 | 0.28041 | 285 | 33 | 1683 | 44 | 0.026 | 5763 |
| nominal_ig | 0.03503 | 0.27240 | 288 | 23 | 1607 | 29 | 0.018 | 5778 |
| random | 0.06875 | 0.48836 | 622 | 57 | 1530 | 56 | 0.037 | 5757 |
| reference_instrument | 0.07033 | 0.55574 | 544 | 117 | 1607 | 134 | 0.083 | 5794 |
| repeat | 0.07747 | 0.47981 | 845 | 77 | 1522 | 82 | 0.054 | 5757 |
| robust_guard | 0.03550 | 0.27900 | 287 | 23 | 1649 | 26 | 0.016 | 5781 |
| robust_mix | 0.03521 | 0.27489 | 280 | 23 | 1649 | 26 | 0.016 | 5781 |
| robust_pair | 0.03550 | 0.27900 | 287 | 23 | 1586 | 29 | 0.018 | 5781 |
| robust_top | 0.03678 | 0.28696 | 296 | 21 | 1568 | 25 | 0.016 | 5780 |

Oracle rétrospectif : 3001/3024 cas avec au moins un couple offrant une prédiction correcte, perte log minimale moyenne 0.07046. La vérité et les sorties futures déterminent ce plafond, qui n’est accessible à aucune politique et ne prouve pas l’identifiabilité.

### combined
| Politique | Brier | Logloss | Erreurs | Erreurs à 1512 choix | Acceptées | Erreurs acceptées | Risque | Réponses disponibles / 6048 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| best_fixed_cal | 0.27971 | 3.88186 | 2004 | 888 | 2037 | 1223 | 0.600 | 5055 |
| confidence | 0.27830 | 2.91859 | 2040 | 858 | 1756 | 1028 | 0.585 | 4716 |
| nominal_ig | 0.28534 | 3.61771 | 2037 | 862 | 1845 | 1098 | 0.595 | 4878 |
| random | 0.26185 | 2.80826 | 2044 | 874 | 1639 | 969 | 0.591 | 4913 |
| reference_instrument | 0.25662 | 2.19700 | 2167 | 1030 | 1226 | 812 | 0.662 | 4695 |
| repeat | 0.28187 | 4.23571 | 2000 | 874 | 2113 | 1255 | 0.594 | 5115 |
| robust_guard | 0.28528 | 3.58789 | 2026 | 866 | 1826 | 1082 | 0.593 | 4883 |
| robust_mix | 0.27800 | 3.31146 | 2026 | 866 | 1826 | 1082 | 0.593 | 4883 |
| robust_pair | 0.28528 | 3.58789 | 2026 | 872 | 1859 | 1104 | 0.594 | 4883 |
| robust_top | 0.27793 | 3.16360 | 2046 | 853 | 1697 | 984 | 0.580 | 4778 |

Oracle rétrospectif : 1611/3024 cas avec au moins un couple offrant une prédiction correcte, perte log minimale moyenne 1.20209. La vérité et les sorties futures déterminent ce plafond, qui n’est accessible à aucune politique et ne prouve pas l’identifiabilité.

### common_drift
| Politique | Brier | Logloss | Erreurs | Erreurs à 1512 choix | Acceptées | Erreurs acceptées | Risque | Réponses disponibles / 6048 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| best_fixed_cal | 0.27272 | 3.96827 | 1939 | 837 | 2049 | 1174 | 0.573 | 5740 |
| confidence | 0.27524 | 3.58769 | 1888 | 860 | 1985 | 1131 | 0.570 | 5745 |
| nominal_ig | 0.27743 | 4.18420 | 1883 | 862 | 2029 | 1165 | 0.574 | 5751 |
| random | 0.25988 | 3.06315 | 1899 | 834 | 1946 | 1114 | 0.572 | 5750 |
| reference_instrument | 0.26938 | 2.66845 | 1949 | 926 | 2106 | 1254 | 0.595 | 5776 |
| repeat | 0.28071 | 4.56211 | 1969 | 868 | 2098 | 1216 | 0.580 | 5741 |
| robust_guard | 0.27703 | 4.16311 | 1886 | 868 | 1998 | 1167 | 0.584 | 5746 |
| robust_mix | 0.27309 | 3.88066 | 1884 | 868 | 1998 | 1167 | 0.584 | 5746 |
| robust_pair | 0.27703 | 4.16311 | 1886 | 868 | 1980 | 1140 | 0.576 | 5746 |
| robust_top | 0.26969 | 3.65378 | 1878 | 855 | 1905 | 1069 | 0.561 | 5752 |

Oracle rétrospectif : 1525/3024 cas avec au moins un couple offrant une prédiction correcte, perte log minimale moyenne 1.33115. La vérité et les sorties futures déterminent ce plafond, qui n’est accessible à aucune politique et ne prouve pas l’identifiabilité.

### flip
| Politique | Brier | Logloss | Erreurs | Erreurs à 1512 choix | Acceptées | Erreurs acceptées | Risque | Réponses disponibles / 6048 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| best_fixed_cal | 0.07601 | 0.46896 | 857 | 72 | 1482 | 61 | 0.041 | 5756 |
| confidence | 0.14315 | 0.94680 | 1238 | 311 | 1683 | 447 | 0.266 | 5771 |
| nominal_ig | 0.13123 | 0.82979 | 1152 | 195 | 1886 | 416 | 0.221 | 5752 |
| random | 0.12009 | 0.82579 | 1127 | 336 | 1485 | 317 | 0.213 | 5757 |
| reference_instrument | 0.17232 | 1.29632 | 1606 | 716 | 1057 | 441 | 0.417 | 5778 |
| repeat | 0.07601 | 0.46896 | 857 | 72 | 1482 | 61 | 0.041 | 5756 |
| robust_guard | 0.13073 | 0.87091 | 1124 | 232 | 1855 | 415 | 0.224 | 5748 |
| robust_mix | 0.12744 | 0.82866 | 1124 | 232 | 1855 | 415 | 0.224 | 5748 |
| robust_pair | 0.13073 | 0.87091 | 1124 | 203 | 1888 | 424 | 0.225 | 5748 |
| robust_top | 0.13468 | 0.94522 | 1164 | 253 | 1651 | 327 | 0.198 | 5753 |

Oracle rétrospectif : 2935/3024 cas avec au moins un couple offrant une prédiction correcte, perte log minimale moyenne 0.22015. La vérité et les sorties futures déterminent ce plafond, qui n’est accessible à aucune politique et ne prouve pas l’identifiabilité.

### hidden_equivalence
| Politique | Brier | Logloss | Erreurs | Erreurs à 1512 choix | Acceptées | Erreurs acceptées | Risque | Réponses disponibles / 6048 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| best_fixed_cal | 0.07957 | 0.48539 | 860 | 89 | 1571 | 123 | 0.078 | 5757 |
| confidence | 0.09342 | 0.58118 | 881 | 103 | 1347 | 53 | 0.039 | 5758 |
| nominal_ig | 0.08873 | 0.53765 | 857 | 100 | 1353 | 45 | 0.033 | 5778 |
| random | 0.09609 | 0.62819 | 952 | 175 | 1462 | 156 | 0.107 | 5771 |
| reference_instrument | 0.11188 | 0.79001 | 1052 | 239 | 1469 | 220 | 0.150 | 5772 |
| repeat | 0.07413 | 0.45181 | 831 | 59 | 1513 | 59 | 0.039 | 5764 |
| robust_guard | 0.09506 | 0.59513 | 876 | 143 | 1455 | 124 | 0.085 | 5766 |
| robust_mix | 0.09351 | 0.58513 | 874 | 143 | 1455 | 124 | 0.085 | 5766 |
| robust_pair | 0.09506 | 0.59513 | 876 | 102 | 1328 | 42 | 0.032 | 5766 |
| robust_top | 0.09828 | 0.62374 | 906 | 108 | 1331 | 49 | 0.037 | 5767 |

Oracle rétrospectif : 2816/3024 cas avec au moins un couple offrant une prédiction correcte, perte log minimale moyenne 0.23037. La vérité et les sorties futures déterminent ce plafond, qui n’est accessible à aucune politique et ne prouve pas l’identifiabilité.

### menu_no_separator
| Politique | Brier | Logloss | Erreurs | Erreurs à 1512 choix | Acceptées | Erreurs acceptées | Risque | Réponses disponibles / 6048 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| best_fixed_cal | 0.07477 | 0.45854 | 837 | 65 | 1534 | 74 | 0.048 | 5790 |
| confidence | 0.07477 | 0.45854 | 837 | 65 | 1356 | 30 | 0.022 | 5790 |
| nominal_ig | 0.07477 | 0.45854 | 837 | 65 | 1336 | 27 | 0.020 | 5790 |
| random | 0.07477 | 0.45854 | 837 | 65 | 1474 | 52 | 0.035 | 5790 |
| reference_instrument | 0.07477 | 0.45854 | 837 | 65 | 1460 | 45 | 0.031 | 5790 |
| repeat | 0.07477 | 0.45854 | 837 | 65 | 1534 | 74 | 0.048 | 5790 |
| robust_guard | 0.07477 | 0.45854 | 837 | 76 | 1233 | 14 | 0.011 | 5790 |
| robust_mix | 0.07369 | 0.45228 | 840 | 76 | 1233 | 14 | 0.011 | 5790 |
| robust_pair | 0.07477 | 0.45854 | 837 | 65 | 1330 | 27 | 0.020 | 5790 |
| robust_top | 0.07477 | 0.45854 | 837 | 65 | 1334 | 27 | 0.020 | 5790 |

Oracle rétrospectif : 2187/3024 cas avec au moins un couple offrant une prédiction correcte, perte log minimale moyenne 0.45854. La vérité et les sorties futures déterminent ce plafond, qui n’est accessible à aucune politique et ne prouve pas l’identifiabilité.

### missing_delay_censor
| Politique | Brier | Logloss | Erreurs | Erreurs à 1512 choix | Acceptées | Erreurs acceptées | Risque | Réponses disponibles / 6048 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| best_fixed_cal | 0.08008 | 0.50503 | 851 | 94 | 1603 | 141 | 0.088 | 5111 |
| confidence | 0.07325 | 0.51617 | 652 | 61 | 1383 | 44 | 0.032 | 4843 |
| nominal_ig | 0.07019 | 0.47662 | 647 | 51 | 1438 | 41 | 0.029 | 4910 |
| random | 0.08940 | 0.61827 | 849 | 152 | 1430 | 123 | 0.086 | 4908 |
| reference_instrument | 0.10119 | 0.75948 | 850 | 221 | 1364 | 174 | 0.128 | 4780 |
| repeat | 0.08008 | 0.50503 | 851 | 94 | 1603 | 141 | 0.088 | 5111 |
| robust_guard | 0.07122 | 0.49114 | 641 | 63 | 1404 | 53 | 0.038 | 4882 |
| robust_mix | 0.06820 | 0.46857 | 618 | 63 | 1404 | 53 | 0.038 | 4882 |
| robust_pair | 0.07122 | 0.49114 | 641 | 57 | 1418 | 47 | 0.033 | 4882 |
| robust_top | 0.07496 | 0.53371 | 659 | 65 | 1350 | 37 | 0.027 | 4847 |

Oracle rétrospectif : 2943/3024 cas avec au moins un couple offrant une prédiction correcte, perte log minimale moyenne 0.19190. La vérité et les sorties futures déterminent ce plafond, qui n’est accessible à aucune politique et ne prouve pas l’identifiabilité.

### nominal
| Politique | Brier | Logloss | Erreurs | Erreurs à 1512 choix | Acceptées | Erreurs acceptées | Risque | Réponses disponibles / 6048 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| best_fixed_cal | 0.07409 | 0.46930 | 756 | 71 | 1526 | 75 | 0.049 | 5810 |
| confidence | 0.05977 | 0.41913 | 495 | 48 | 1522 | 39 | 0.026 | 5814 |
| nominal_ig | 0.05604 | 0.38083 | 472 | 35 | 1601 | 42 | 0.026 | 5798 |
| random | 0.07983 | 0.54136 | 732 | 106 | 1488 | 104 | 0.070 | 5792 |
| reference_instrument | 0.09101 | 0.68062 | 780 | 166 | 1532 | 159 | 0.104 | 5801 |
| repeat | 0.07528 | 0.46276 | 819 | 68 | 1486 | 58 | 0.039 | 5793 |
| robust_guard | 0.05685 | 0.39266 | 494 | 37 | 1517 | 38 | 0.025 | 5795 |
| robust_mix | 0.05630 | 0.38857 | 485 | 37 | 1517 | 38 | 0.025 | 5795 |
| robust_pair | 0.05685 | 0.39266 | 494 | 35 | 1525 | 34 | 0.022 | 5795 |
| robust_top | 0.06016 | 0.42214 | 515 | 41 | 1530 | 40 | 0.026 | 5806 |

Oracle rétrospectif : 2923/3024 cas avec au moins un couple offrant une prédiction correcte, perte log minimale moyenne 0.15941. La vérité et les sorties futures déterminent ce plafond, qui n’est accessible à aucune politique et ne prouve pas l’identifiabilité.

## 2. Contrastes primaires et robustesse hors famille
| Scénario | Contre fixe : Δ Brier robuste−comparateur [IC95%] | Contre IG : Δ Brier [IC95%] |
|---|---:|---:|
| clean_no_pair | -0.02688 [-0.03250; -0.02133] | 0.00047 [-0.00118; 0.00193] |
| combined | 0.00557 [0.00181; 0.00916] | -0.00006 [-0.00217; 0.00239] |
| common_drift | 0.00431 [0.00132; 0.00740] | -0.00041 [-0.00181; 0.00114] |
| flip | 0.05472 [0.05032; 0.05934] | -0.00050 [-0.00242; 0.00146] |
| hidden_equivalence | 0.01549 [0.01340; 0.01774] | 0.00633 [0.00459; 0.00825] |
| menu_no_separator | 0.00000 [-0.00000; 0.00000] | 0.00000 [0.00000; 0.00000] |
| missing_delay_censor | -0.00886 [-0.01140; -0.00609] | 0.00103 [-0.00056; 0.00280] |
| nominal | -0.01724 [-0.02070; -0.01381] | 0.00080 [-0.00042; 0.00207] |

Critères pré-gelés : gain Brier >=0,01, borne haute de l’IC groupé négative, pas de dégradation en erreurs à couverture appariée, contre les deux comparateurs. Garde : couverture >=30 % et risque <=20 % sur combiné.

### combined
- best_fixed_cal: CI_upper_lt0=non, gain_ge01=non, half_errors_nonincrease=oui
- guard: coverage_ge30=oui, risk_le20=non
- nominal_ig: CI_upper_lt0=non, gain_ge01=non, half_errors_nonincrease=non

### nominal
- best_fixed_cal: CI_upper_lt0=oui, gain_ge01=oui, half_errors_nonincrease=oui
- guard: coverage_ge30=oui, risk_le20=oui
- nominal_ig: CI_upper_lt0=non, gain_ge01=non, half_errors_nonincrease=oui

Sur nominal, l’IG et le robuste pairwise font mieux que le meilleur couple fixe calibré, mais le robuste ne démontre pas une amélioration propre sur l’IG. L’écart Brier sous robuste contre IG est +0,000804, IC95% recouvrant zéro. Le logloss est même légèrement moins bon (0,3927 contre 0,3808) : plus d’incertitude n’est pas en soi une assurance de fiabilité. Le témoin propre donne le même enseignement. Dans le scénario d’inversion, les répétitions fixes calibrées évitent une partie du défaut que les politiques adaptatives ne connaissent pas; 857 erreurs fixe vs 1124 robuste. La dérive commune perturbe tous les modèles, la dépendance entre lectures invalide le modèle naïf. Le combiné dépasse 59 % de risque parmi acceptées sous garde; 1826 acceptées, 1082 erreurs. Brier robuste légèrement plus mauvais que fixe mais logloss inférieur; les métriques doivent rester distinctes. Le résultat ne justifie pas d’adopter la règle.

## 3. Indétermination observée et garde
Les paires P-seul/I-seul appariées ont mêmes signal initial, contexte, menu, réponses potentielles et aléa de sélection. Par induction sur l’historique, toute politique dont les choix ne consultent que l’historique et l’aléa également apparié produit les mêmes deux actions, les mêmes réponses et la même prédiction. Au moins une erreur par paire si décision forcée; une prédiction de 0 ou 3 peut compter deux erreurs. Avec abstention, si une paire est acceptée, elle est acceptée entièrement, et son risque est au moins 50%. Une action peut être informative entre 0 et 3 sans rien renseigner sur P-seul/I-seul.
| Scénario | Cas appariés | Erreurs forcées robuste | Acceptées parmi paires / erreurs | Garde: acceptées parmi paires / erreurs |
|---|---:|---:|---:|---:|
| clean_no_pair | 0 | 0 | 0 / 0 | 0 / 0 |
| combined | 504 | 444 | 362 / 346 | 354 / 341 |
| common_drift | 504 | 438 | 346 / 345 | 348 / 341 |
| flip | 504 | 257 | 268 / 135 | 266 / 134 |
| hidden_equivalence | 1512 | 768 | 48 / 27 | 218 / 113 |
| menu_no_separator | 1512 | 780 | 18 / 18 | 10 / 10 |
| missing_delay_censor | 504 | 257 | 32 / 16 | 56 / 28 |
| nominal | 504 | 261 | 14 / 8 | 32 / 17 |

Dans menu_no_separator, seules deux répétitions sont autorisées. Tous les décodeurs pool font exactement 837 erreurs, mêmes probabilités à l’arrondi près (l’ordre de multiplication peut varier), dont 780/1512 parmi les cas appariés. Aucune amélioration par sélection n’est possible. La garde accepte seulement 10 cas appariés, tous mal classés, malgré un faible risque global observé (14/1233) : il faut rapporter le risque ciblé et pas seulement le risque moyen. En équivalence cachée, la garde accepte 218 cas appariés contre 48 pour robuste sans garde, avec 113 contre 27 erreurs; sa confiance est recalibrée et n’est pas un sous-ensemble monotone de la règle pool. Dans combiné, robuste 346/362 cas appariés acceptés sont erronés. Les certitudes apprises peuvent être fausses en absence de support discriminant. Les seuils gelés ne certifient pas un risque réel sous décalage.

## 4. Choix induits, familles et coûts

Ordre des sondes : répétition 0, référence physique 1, vérification instrumentale 2, différentiel 3, répétition 4. Les différences d’actions ne suffisent pas à établir une causalité. Les comptes suivants montrent la sélection adaptative robuste et le comparateur IG; tous ont exactement 6048 tentatives.
| Scénario | Robuste: comptes des 5 actions | IG: comptes | Robuste vs fixe Δ logloss [IC95%] |
|---|---|---|---:|
| clean_no_pair | [2149, 730, 488, 954, 1727] | [2736, 722, 438, 640, 1512] | -0.15840 [-0.19360; -0.12535] |
| combined | [2509, 573, 337, 559, 2070] | [2897, 546, 293, 382, 1930] | -0.29396 [-0.40333; -0.19354] |
| common_drift | [2634, 499, 284, 473, 2158] | [2801, 403, 265, 435, 2144] | 0.19483 [0.09218; 0.28548] |
| flip | [2177, 769, 535, 832, 1735] | [3024, 602, 420, 591, 1411] | 0.40195 [0.35945; 0.44752] |
| hidden_equivalence | [1835, 670, 635, 1368, 1540] | [2513, 659, 494, 694, 1688] | 0.10974 [0.09222; 0.12884] |
| menu_no_separator | [3024, 0, 0, 0, 3024] | [3024, 0, 0, 0, 3024] | 0.00000 [0.00000; 0.00000] |
| missing_delay_censor | [1954, 662, 534, 1028, 1870] | [2517, 606, 458, 599, 1868] | -0.01389 [-0.03183; 0.00528] |
| nominal | [2155, 670, 520, 844, 1859] | [2598, 764, 477, 554, 1655] | -0.07664 [-0.09897; -0.05357] |

La perte Brier par famille réservée D/E/F, les IC de logloss et le gain de couverture/risque de la garde figurent dans summary.json. Les couples sélectionnés, vraisemblances et seuils calibrés sont archivés dans models.json. Les réponses 3/4/5 sont codes absence/retard/censure et sont comptabilisées; les valeurs futures ne sont pas conservées dans une colonne de décision. L’oracle connaît la vérité et la table complète d’issues potentielles et ne constitue qu’une borne rétrospective sous ce même décodeur. Le témoin d’impossibilité demeure valable malgré ce plafond optimiste.

## 5. Audit et limites

Audit intégré : {'menu_budget': 241920, 'no_label': 241920, 'pair': 27720, 'past_only': 241920}. L'empoisonnement des sorties futures maintient inchangés le premier choix et le second choix conditionnel à la première réponse préservée; l'empoisonnement du label réservé ne change pas les observations et les choix. Audit indépendant : {'fit_reconstructed': 96, 'model_decision': 241920, 'p_reconstructed': 240, 'cost_checks': 241920, 'pair_checks': 27720, 'score_checks': 240}, différence maximale de probabilité 0.0. L'identification de modèles n'est pas une preuve de causalité. Dans la génération, « clean » enlève les paires artificielles mais pas le bruit nominal. Cela permet de distinguer un effet de l'ambiguïté construite de l'incertitude probabiliste générale.
Le gel initial a échoué au premier calcul de calibration sur une assertion de forme NumPy (aucune sortie scientifique ni modèle évalué); correction de transposition seule documentée dans AMENDMENT_PRE_SCORE.md, avec source antérieure et échec conservés. Rejeu des cinq fichiers + journal à l'octet près, indépendamment du score principal. Les modèles empiriques lissent les événements rares, ce qui peut donner des probabilités non nulles à une catégorie impossible au sens du modèle physique. Les représentations restent purement discrètes et ne prétendent ni simuler un instrument particulier ni les classes de TLog.
Reproduction : python stress.py --out replay_test ; python audit.py ; python report.py ; sha256sum -c MANIFEST.sha256. Dépendance NumPy. Les données potentielles (simulation autorisée) et l’historique des décisions sont tous archivés; ne jamais les confondre avec des données d’interventions physiques acquises.

**Verdict : choix adaptatif conditionnellement utile, pas de supériorité du critère robuste par rapport à IG nominal, impossibilité de résoudre une équivalence sans intervention distincte.** Aucun changement du moteur ni nouvelle règle adoptée.
