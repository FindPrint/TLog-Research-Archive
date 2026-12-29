# S91-B — Réplication indépendante du mélange S90-G et acquisition à coût égal

**0/4 critères pré-enregistrés. Le gain S90-G ne se reproduit pas sur ce banc F3 et ses nouvelles familles.** V3.3.2 inchangé, SHA ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225. Ce test n’est pas une réplique strictement numérique du noyau natif de S90-G, car F3 est une implémentation différente (audit séparé). La généralisation de l’idée conditionnelle, et non la reproduction du résultat natif exact, est testée.

48 groupes : 12 DEV et 12 CAL (AR2, OU, double puits, tanh forcée), 24 HELD (MA, réponse résonante, logistique, dynamique amortie non linéaire). Graines et familles HELD distinctes, quatre cas appariés (nul, intervention physique, perturbation instrumentale, mixte). 720 batteries F3 : 5 par grille et groupe (préfixe partagé plus 4 post), 3 grilles 48 dt1 /48 dt2 /96 dt1, durée nominale égale des deux dernières, timestamps non identiques. 288 vues HELD, 1052 modèles, 302 976 prédictions. L’unité indépendante est le groupe, non la vue. Les séries simulées sont incluses en clair dans les JSON compressés.

Une mesure primaire et deux alternatives sont simulées : redondante partageant la déformation d’instrument avec bruit indépendant; complémentaire avec calibration indépendante du défaut. RED/COMP observent exactement deux canaux et le même nombre de lectures, 4n (deux fenêtres × deux canaux) par vue. S utilise 2n; ajouter des champs S+mix n’ajoute aucune lecture. Le complément privilégié est construit pour être informatif; il ne garantit pas qu’un instrument réel inconnu l’est. Le label est l’intervention injectée, pas une phase ou une propriété universelle.

## Critères primaires

| Modèle et contraste | Gain Brier | IC95 % groupé | Fausse alerte groupes | Puissance groupes | Wilson haut | Gate |
|---|---:|---|---:|---:|---:|---|
| ETacq: RED→COMP | 0.06623 | [0.04851, 0.08388] | 13/24 | 24/24 | 0.72109 | FAIL |
| ETmix: S→MIX8 | -0.01402 | [-0.03651, 0.00960] | 8/24 | 19/24 | 0.53294 | FAIL |
| LRacq: RED→COMP | -0.08961 | [-0.13872, -0.04222] | 10/24 | 8/24 | 0.61166 | FAIL |
| LRmix: S→MIX12 | -0.15021 | [-0.21993, -0.08094] | 7/24 | 6/24 | 0.49168 | FAIL |

Le gate exige gain≥.01, IC basse>0, FPR≤.10, Wilson haut≤.25 et puissance≥.5. Le seuil global est fixé sur le maximum CAL des 12 groupes négatifs (nul ET instrument, toutes grilles), sans retouche HELD. Puissance = une alerte au moins parmi les cas physique/mixte de chaque groupe. La résolution CAL est limitée à 1/13 sous échangeabilité; les nouvelles familles violent potentiellement cette hypothèse. ET acquisition améliore nettement le Brier, mais 13/24 groupes faux; LR acquisition se dégrade. Cette contradiction interdit toute adoption opérationnelle. Les permutations du bit physique par groupe sont descriptives, non correction des tests multiples.

## Modèles principaux (tous conservés)

| Modèle | LR Brier | LR erreurs /288 | ET Brier | ET erreurs /288 |
|---|---:|---:|---:|---:|
| S | 0.22378 | 114 | 0.18007 | 68 |
| ALL | 0.41291 | 136 | 0.23692 | 105 |
| S_ALL | 0.39836 | 135 | 0.20528 | 106 |
| S_INDEP | 0.40237 | 139 | 0.20117 | 101 |
| MASK | 0.26252 | 154 | 0.30763 | 152 |
| RED | 0.24017 | 112 | 0.17176 | 73 |
| COMP | 0.32978 | 134 | 0.10553 | 33 |
| COMP_INDEP | 0.41466 | 150 | 0.10711 | 28 |
| MIX3 | 0.24287 | 109 | 0.19534 | 92 |
| MIX5 | 0.25476 | 116 | 0.18488 | 91 |
| MIX8 | 0.26419 | 114 | 0.19409 | 97 |
| MIX12 | 0.37399 | 141 | 0.19631 | 91 |
| BESTPAIR_PLUS | 0.24811 | 121 | 0.19950 | 93 |
| FULLMIX3 | 0.24423 | 113 | 0.19534 | 92 |
| FULLMIX5 | 0.26204 | 112 | 0.19654 | 94 |
| FULLMIX8 | 0.26892 | 114 | 0.18929 | 83 |
| FULLMIX12 | 0.29518 | 118 | 0.19455 | 87 |
| FULLPAIR_PLUS | 0.24811 | 121 | 0.18365 | 81 |

Erreurs au seuil .5, descriptives; les gates utilisent seuil CAL différent. S = 36 statistiques simples. LR régularisation, ET 24 arbres profondeur 4, feuilles ≥3. Aucun meilleur comparateur universel revendiqué. Les champs sont traités séparément, pas de moyenne dimensionnelle. Masques et catégories distincts; imputation uniquement dans modèle, valeurs brutes intactes. Toutes décisions de mix prises CV DEV au niveau groupe, CAL sans sélection.

- LR MIX12 (déredondant): DFA_Dim, BoxCounting, LocalPCA, Petrosian, Katz, HurstRS_Raw, SpectralBeta, Higuchi, Sevcik, LZ76_Witness, CorrelationD2, PCAIntrinsic95
- LR FULLMIX12 (non filtré): DFA_Dim, Hurst, BoxCounting, LocalPCA, Petrosian, Katz, HurstRS_Raw, SpectralBeta, SpectralDimensionBruteInfo, Higuchi, Sevcik, LZ76_Witness
- ET MIX8 (déredondant): Higuchi, Katz, PCAIntrinsic95, DFA_Dim, Sevcik, SpectralBeta, SpectralR2, LocalPCA
- ET FULLMIX12 (non filtré): Higuchi, Katz, PCAIntrinsic95, DFA_Dim, Hurst, Sevcik, SpectralDimensionBruteInfo, SpectralBeta, SpectralR2, LocalPCA, HurstRS_Raw, Petrosian

### Transfert par famille

| Famille HELD | LR S | LR mix | ET S | ET mix | ET RED | ET COMP |
|---|---:|---:|---:|---:|---:|---:|
| MA_filter | 0.20452 | 0.12319 | 0.07467 | 0.10208 | 0.07935 | 0.02897 |
| resonant_response | 0.23707 | 0.44327 | 0.22620 | 0.19788 | 0.25108 | 0.18996 |
| logistic_map | 0.22780 | 0.59208 | 0.20162 | 0.21562 | 0.16907 | 0.10137 |
| nonlinear_damped | 0.22575 | 0.33744 | 0.21778 | 0.26078 | 0.18754 | 0.10183 |

## Les 29 champs individuels et ablation

Les identifiants H8 restent descriptifs : C2 rugosité, C3 géométrie, C5 complexité, C6 témoins dynamiques. C1 confinement et C4 réponse ne possèdent pas d’estimand direct universel parmi les 29; étendue/lag seulement proxys. C7 contrôle nul statistique, C8 qualification transversale. Le registre contient toutes unités et dépendances.

| Champ | H8 | Support conjoint /288 | LR seul | ET seul | LR Δajout | ET Δajout | LR Δretrait | ET Δretrait |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Higuchi | C2 | 288 | 0.23245 | 0.25278 | -0.00027 | -0.00631 | -0.00023 | 0.00359 |
| Katz | C2 | 288 | 0.24788 | 0.21737 | -0.00029 | 0.00313 | 0.00012 | -0.00013 |
| Petrosian | C2 | 288 | 0.24645 | 0.26526 | -0.00110 | 0.00786 | 0.00172 | -0.00138 |
| Sevcik | C2 | 288 | 0.24228 | 0.22740 | -0.00143 | 0.01005 | 0.00177 | -0.00338 |
| BoxCounting | C2 | 288 | 0.28972 | 0.27696 | -0.00767 | -0.00552 | 0.00509 | -0.00066 |
| DFA_Dim | C2 | 286 | 0.25054 | 0.25781 | -0.01666 | -0.00954 | 0.00081 | 0.01375 |
| PermutationEntropy | C2 | 288 | 0.27170 | 0.32729 | 0.00339 | -0.00150 | -0.00529 | 0.00545 |
| CorrelationD2 | C3 | 288 | 0.31641 | 0.31184 | -0.09831 | 0.00353 | 0.01442 | 0.00570 |
| InformationD1 | C3 | 288 | 0.28007 | 0.29229 | -0.05128 | 0.00410 | 0.00237 | 0.00452 |
| TwoNN | C3 | 288 | 0.26454 | 0.26267 | -0.01295 | 0.00660 | -0.00031 | 0.00287 |
| VisibilityGraph | C3 | 288 | 0.24821 | 0.24954 | -0.00051 | 0.00637 | -0.00062 | 0.00311 |
| FisherInfo | C3 | 288 | 0.25075 | 0.24787 | 0.00325 | 0.00642 | 0.00115 | 0.00228 |
| LevinaBickel | C5 | 288 | 0.28480 | 0.23711 | -0.03585 | 0.00582 | 0.00071 | 0.00187 |
| PCAIntrinsic95 | C5 | 288 | 0.26015 | 0.23818 | -0.00185 | 0.00104 | 0.02558 | 0.00645 |
| LocalPCA | C5 | 195 | 0.30648 | 0.26039 | -0.00939 | -0.01093 | 0.00357 | 0.01072 |
| GraphDimension | C5 | 237 | 0.28228 | 0.26936 | -0.01798 | -0.01007 | 0.00686 | 0.01001 |
| MFA_Dim | C5 | 96 | 0.26106 | 0.23880 | 0.00687 | -0.01098 | -0.00329 | 0.01747 |
| LZ76_Witness | C5 | 288 | 0.28086 | 0.28262 | -0.01392 | 0.00616 | 0.01565 | 0.01145 |
| SpectralBeta | C6 | 288 | 0.22548 | 0.23386 | -0.00329 | 0.00143 | -0.00401 | 0.00635 |
| SpectralR2 | C6 | 288 | 0.25413 | 0.27883 | 0.00305 | 0.00501 | -0.00061 | 0.02407 |
| SpectralDimension | C6 | 13 | 0.26028 | 0.27005 | -0.01558 | -0.01394 | -0.00229 | 0.01000 |
| SpectralDimensionBruteInfo | C6 | 288 | 0.22548 | 0.25439 | -0.00329 | 0.00530 | -0.00401 | 0.01442 |
| SpectralRegime | C6 | 288 | 0.25255 | 0.25359 | 0.00452 | 0.00355 | -0.00272 | 0.01755 |
| Hurst | C6 | 286 | 0.25054 | 0.25518 | -0.01666 | -0.01371 | 0.00081 | 0.01166 |
| HurstRS_Raw | C6 | 288 | 0.23103 | 0.21255 | -0.00265 | -0.00401 | 0.00514 | 0.00549 |
| SampleEn | C6 | 288 | 0.24893 | 0.23865 | 0.00552 | 0.00686 | -0.00594 | 0.00261 |
| MaxLyapunov | C6 | 96 | 0.25695 | 0.23610 | -0.02716 | -0.00957 | 0.03029 | -0.00656 |
| MultifractalDeltaAlpha | C6 | 96 | 0.25376 | 0.26307 | -0.00039 | -0.00891 | 0.00904 | -0.00662 |
| SingularityFmax | C6 | 96 | 0.25019 | 0.25492 | -0.00444 | -0.00959 | 0.00012 | -0.00620 |

Δajout positif = amélioration après ajout au comparateur; Δretrait positif = amélioration après suppression de S+29. Les valeurs individuelles exploratoires ne sont pas des 58 tests validés. 0 paire sans aucun support, mais beaucoup ont couverture faible; un modèle peut utiliser un masque lorsque la valeur manque.

### Les 15 sous-ensembles de familles

| Sous-ensemble | LR | ET |
|---|---:|---:|
| C2 | 0.29506 | 0.21533 |
| C2_C3 | 0.35473 | 0.22670 |
| C2_C3_C5 | 0.41097 | 0.22024 |
| C2_C3_C5_C6 | 0.41291 | 0.23692 |
| C2_C3_C6 | 0.34562 | 0.21738 |
| C2_C5 | 0.36986 | 0.22698 |
| C2_C5_C6 | 0.38804 | 0.21107 |
| C2_C6 | 0.31203 | 0.21223 |
| C3 | 0.32429 | 0.29309 |
| C3_C5 | 0.47366 | 0.26593 |
| C3_C5_C6 | 0.41932 | 0.22539 |
| C3_C6 | 0.32436 | 0.21685 |
| C5 | 0.41750 | 0.25037 |
| C5_C6 | 0.37310 | 0.21759 |
| C6 | 0.28330 | 0.21998 |

### Paires

406 paires pour chaque méthode. Classements exploratoires exclusivement :

LR: 30/406 paires gagnent descriptivement contre le meilleur de leurs deux singletons; aucune sélection HELD. Top 5 avec ≥144 vues conjointement valides et sans membre dérivé :

| Paire | Gain | Support |
|---|---:|---:|
| Higuchi + SpectralR2 | 0.00568 | 288 |
| DFA_Dim + PermutationEntropy | 0.00294 | 286 |
| SpectralBeta + SpectralR2 | 0.00271 | 288 |
| PermutationEntropy + HurstRS_Raw | 0.00170 | 288 |
| VisibilityGraph + SampleEn | 0.00155 | 288 |

ET: 134/406 paires gagnent descriptivement contre le meilleur de leurs deux singletons; aucune sélection HELD. Top 5 avec ≥144 vues conjointement valides et sans membre dérivé :

| Paire | Gain | Support |
|---|---:|---:|
| Higuchi + PCAIntrinsic95 | 0.02233 | 288 |
| Higuchi + DFA_Dim | 0.02199 | 286 |
| DFA_Dim + GraphDimension | 0.02106 | 235 |
| Katz + SampleEn | 0.01820 | 288 |
| Higuchi + LocalPCA | 0.01764 | 195 |

## Signes opposés, dépendances algébriques et mesure d’information

| Paires conditionnelles (vues cumulées) | Valides | Même signe | Signe opposé | Zéro |
|---|---:|---:|---:|---:|
| all | 79404 | 36805 | 36076 | 6523 |
| dedup | 66253 | 30906 | 29392 | 5955 |
| derived | 13151 | 5899 | 6684 | 568 |

Les paires partagent données et individus; aucun de ces comptages n’est une preuve indépendante. Les signes opposés peuvent refléter des transformations algébriques exactes : Hurst=2−DFA_Dim, SpectralDimensionBruteInfo=(5−Beta)/2, SpectralDimension=brute si qualifiée. Relevés HELD : {'Brute': 576, 'Hurst': 574, 'Qualified': 84}, résidu exactement zéro. SpectralRegime dépend de Beta/R². Ces quatre dérivés sont retirés seulement du mix déredondant, jamais de l’atlas. DeltaAlpha/Fmax partagent le même ajustement multifractal, non indépendants. Les signes opposés persistent hors dérivés, mais leur signification nécessite une validation physique spécifique. Aucun axe causal déduit. Les vues pré/post sont autour d’un instant connu, pas une prédiction prospective de transition.

## Audit natif distinct

8 batteries natives DEV et 8 HELD, premier groupe de chaque famille et première grille, préfixe et post physique. Sur les 116 comparaisons HELD, 70 mêmes signes et 13 opposés, 33 non comparables. F3/natif diffèrent sur estimands/qualifications : aucune interchangeabilité affirmée. Les 29 champs restent présents dans les deux relevés ciblés.

## Reproductibilité

Checkpoint pré-HELD SHA fac520f41508dcd79225e032417c10b545239384937d439478557296c86c85f5, sauvegardé privé et relu octet à octet avant GO. 174845 assertions CAL, 329073 HELD, prédictions recalculées depuis coefficients et arbres sérialisés explicitement (pas pickle). Parité ExtraTrees de chaque modèle avec son implémentation sérialisée testée au fit. Rejeu détaillé dans REPLAY.json (périmètre délimité). La V3.3.2 reste intacte; résultats locaux négatifs conservés.

**Conclusion.** Le signal de S90-G ne se généralise pas ici, même après élimination des dérivés algébriques et comparaison non linéaire. Le gain d’acquisition ET est prometteur à coût égal, mais non fiable en fausses alertes et non reproduit par LR. La priorité reste la métrologie, la diversité physique des instruments, la calibration par domaine et la validation indépendante des conditions de décision; aucun changement des classes ou du monolithe.
