# S90-G/G2 — atlas conditionnel des 29 champs

**Résultat : gain local du mélange présélectionné, pas de loi ni de détecteur universel.**
V3.3.1 natif inchangé, SHA-256 d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c. Les 600 batteries correspondent à 40 groupes indépendants (12 DEV, 12 CAL, 16 HELD), 5 batteries/grille ×3 grilles. Les 480 décisions représentent des vues répétées, pas 480 systèmes. Le modèle évalue une modification physique injectée vs nul/instrument seul; pas de mesure de phase, ni diagnostic universel.
Préfixe et bruit appariés, rupture connue. Grilles (48,dt1), (48,dt2), (96,dt1). Le support temporel exact diffère d’un pas de cadence entre 48×2 et 96×1; durée nominale identique, pas identité de tous timestamps. Postfixes 48/96 dt1 emboîtés. Acquisition 192 points par cas, 40×4×192=30 720 lectures si tous cas acquis, sur trajectoires contre-factuelles simulées. Les représentations sont des calculs sur le même canal, pas des mesures physiques additionnelles. Préfixe partagé, 600 calculs natifs, 29 champs par batterie. Aucun nouveau support acquis par combinaison.

## 1. Modèles et critère pré-enregistré

517 modèles logistiques régularisés : les unités propres sont conservées, standardisées individuellement pour apprentissage DEV; aucune moyenne de dimension ou fusion dimensionnelle. Les champs catégoriels utilisent indicatrices; données manquantes conservées brutes et imputation DEV uniquement dans modèle, masque explicite. Les rangs HELD sont descriptifs, jamais utilisés pour sélectionner. Comparateur S : 36 statistiques simples (12 pré, 12 post, 12 différences). Un seul type de classifieur, pas de conclusion contre tous comparateurs. CV interne DEV par groupe, sélection MIX12, modèle gelé avant CAL et réserve.

| Modèle | Brier CAL | Brier HELD | Erreurs HELD/192 |
|---|---:|---:|---:|
| S | 0.15734 | 0.24304 | 71 |
| ALL | 0.08424 | 0.13006 | 40 |
| S_ALL | 0.10967 | 0.16093 | 43 |
| MASK | 0.23039 | 0.23481 | 75 |
| MIX3 | 0.12074 | 0.20174 | 58 |
| MIX5 | 0.11222 | 0.18914 | 54 |
| MIX8 | 0.10361 | 0.18286 | 52 |
| MIX12 | 0.09083 | 0.17871 | 53 |
| BESTPAIR_PLUS | 0.12493 | 0.19149 | 57 |

Gain primaire 0.06433; IC bootstrap au niveau groupe [0.02457; 0.10438]; p permutation 0.001998; critère unique PASS. 31/96 fausses alertes avec MIX12 parmi les négatifs, aucun critère préalable de FPR opérationnelle; couverture complète, sans abstention certifiée. Le modèle ALL (29 seuls) fait mieux descriptivement que MIX12 mais ne devient pas un nouveau gagnant pré-enregistré. Restreindre à un mélange ne suffit donc pas toujours.

MIX12 : PermutationEntropy, SampleEn, LZ76_Witness, InformationD1, GraphDimension, Higuchi, Petrosian, LocalPCA, Sevcik, CorrelationD2, LevinaBickel, DFA_Dim.

| Famille (HELD 48 vues chacune) | S | MIX12 | ALL |
|---|---:|---:|---:|
| response | 0.25792 | 0.26108 | 0.19834 |
| spectrum | 0.23214 | 0.19565 | 0.13487 |
| geometry | 0.28464 | 0.23691 | 0.17893 |
| expansion | 0.19744 | 0.02119 | 0.00810 |

Le bénéfice est surtout concentré sur expansion; réponse se dégrade. Les familles sont quatre constructions synthétiques et non une population de domaines indépendante. L’IC par groupes conditionne sur ces quatre familles. Le nul de permutation est un contrôle d’échangeabilité du bit physique; pas une preuve d’efficacité générale.

## 2. Les 29 champs, un par un; ajout et retrait

| Champ | H8 pilote | Support pré+post/192 | Brier seul | Gain S+champ vs S | Gain retrait vs S+29 |
|---|---|---:|---:|---:|---:|
| Higuchi | C2 | 192 | 0.23399 | 0.03455 | -0.00261 |
| Katz | C2 | 192 | 0.24973 | -0.00091 | -0.00467 |
| Petrosian | C2 | 192 | 0.22305 | 0.03015 | -0.00128 |
| Sevcik | C2 | 192 | 0.24865 | 0.01750 | 0.00044 |
| BoxCounting | C2 | 192 | 0.24702 | 0.00687 | -0.00535 |
| DFA_Dim | C2 | 192 | 0.23904 | -0.00149 | 0.00122 |
| PermutationEntropy | C2 | 192 | 0.19445 | 0.04599 | -0.00571 |
| CorrelationD2 | C3 | 29 | 0.21684 | 0.00659 | -0.00064 |
| InformationD1 | C3 | 192 | 0.23233 | 0.00638 | -0.00417 |
| TwoNN | C3 | 192 | 0.25071 | -0.00562 | -0.00315 |
| VisibilityGraph | C3 | 192 | 0.24804 | -0.01278 | 0.00344 |
| FisherInfo | C3 | 192 | 0.25324 | -0.00082 | -0.00283 |
| LevinaBickel | C5 | 192 | 0.23933 | -0.00388 | 0.00055 |
| PCAIntrinsic95 | C5 | 192 | 0.24978 | 0.00006 | -0.00001 |
| LocalPCA | C5 | 192 | 0.23808 | -0.00667 | 0.00010 |
| GraphDimension | C5 | 192 | 0.21933 | 0.02281 | -0.00633 |
| MFA_Dim | C5 | 64 | 0.24538 | -0.00200 | -0.00094 |
| LZ76_Witness | C5 | 192 | 0.24839 | 0.01104 | 0.00235 |
| SpectralBeta | C6 | 192 | 0.25173 | -0.00412 | 0.00077 |
| SpectralR2 | C6 | 192 | 0.24676 | 0.00244 | -0.00067 |
| SpectralDimension | C6 | 0 | 0.23859 | -0.03862 | 0.01227 |
| SpectralDimensionBruteInfo | C6 | 192 | 0.25173 | -0.00412 | 0.00077 |
| SpectralRegime | C6 | 192 | 0.23591 | 0.03043 | -0.01563 |
| Hurst | C6 | 192 | 0.23904 | -0.00149 | 0.00122 |
| HurstRS_Raw | C6 | 192 | 0.24862 | -0.00143 | -0.00517 |
| SampleEn | C6 | 175 | 0.23352 | 0.02109 | -0.00494 |
| MaxLyapunov | C6 | 64 | 0.24415 | 0.01283 | -0.01120 |
| MultifractalDeltaAlpha | C6 | 64 | 0.22648 | 0.00896 | -0.00175 |
| SingularityFmax | C6 | 64 | 0.24656 | -0.00010 | -0.00015 |

Un gain de retrait positif signifie que supprimer le champ améliore ici le modèle; un gain d’ajout positif signifie qu’il améliore le comparateur simple. Aucune de ces 58 différences n’est un test confirmatoire indépendant. Le registre REGISTRY.json documente estimand, unité, type et dépendances natives; C1/C4 ne sont pas directement estimés, C7 = nuls, C8 = qualité; C6 témoins historiques, pas preuve de chaos.

## 3. Paires et sous-ensembles

406 paires toutes énumérées; 28 sans support conjoint; 251 à gain descriptif positif vs meilleur singleton avec au moins un support conjoint. Les modèles peuvent exploiter masques et imputation même quand un champ n’a pas de valeur disponible : les paires concernées ne constituent pas une preuve de complémentarité métrique.

| Groupe H8 pilote | Brier HELD |
|---|---:|
| C2 | 0.14555 |
| C2_C3 | 0.13927 |
| C2_C3_C5 | 0.13995 |
| C2_C3_C5_C6 | 0.13006 |
| C2_C3_C6 | 0.13760 |
| C2_C5 | 0.14375 |
| C2_C5_C6 | 0.13018 |
| C2_C6 | 0.13855 |
| C3 | 0.20554 |
| C3_C5 | 0.18307 |
| C3_C5_C6 | 0.15315 |
| C3_C6 | 0.16662 |
| C5 | 0.19001 |
| C5_C6 | 0.16024 |
| C6 | 0.18693 |

Paires à plus fort gain **exploratoire** parmi celles ayant au moins 96 vues avec support conjoint :

| Paire | Support conjoint | Gain vs meilleur singleton |
|---|---:|---:|
| Higuchi + SpectralRegime | 192 | 0.04654 |
| Higuchi + Katz | 192 | 0.04354 |
| PCAIntrinsic95 + LocalPCA | 192 | 0.03745 |
| Petrosian + SpectralRegime | 192 | 0.03250 |
| Petrosian + GraphDimension | 192 | 0.02863 |
| LocalPCA + SpectralRegime | 192 | 0.02547 |
| InformationD1 + GraphDimension | 192 | 0.02540 |
| Higuchi + PCAIntrinsic95 | 192 | 0.02540 |
| Sevcik + SpectralRegime | 192 | 0.02510 |
| LevinaBickel + SpectralRegime | 192 | 0.02503 |

Les fichiers HELD_AUDIT.json.gz et HELD_SCORE.json.gz contiennent chaque paire, rang, disponibilité, données par cas/famille/grille et corrélations de Spearman conditionnelles. Les corrélations sur 4 groupes sont descriptives, non preuves de redondance universelle.

## 4. G2 — signes qui s’opposent ou convergent, sensibilité et horizon

| Quantité | Effectif |
|---|---:|
| valid | 50725 |
| same_sign | 21636 |
| opposite_sign | 20236 |
| zero | 8853 |
| threshold_valid | 40626 |
| both_cross_same | 0 |
| both_cross_opposite | 0 |

Ces effectifs cumulent plusieurs paires des mêmes groupes : pas d’indépendance. L’opposition des signes est fréquente, mais ne signifie ni antagonisme physique ni même information. Pour démontrer complémentarité : gain conditionnel, stabilité de signe orienté par cible, support qualifié, nouvelle réserve; on ne retourne pas les signes post-hoc.

Seuil G2 max CAL = 55.72234; nul DEV centré médiane/MAD par champ et grille, maximum CAL sur l’ensemble des champs. 12 CAL, résolution minimale 1/13 sous échangeabilité. Les transferts entre familles restent non garantis. Pour cas physique et mixte, 7/16 groupes chacun franchissent au moins un seuil; nul et instrument 0/16 chacun. Aucun franchissement conjoint de paire, malgré les désaccords bruts. 0/16 ne prouve pas un taux de faux positifs nul (borne unilatérale exacte 95% ≈17,1%).

| Horizon | Nul | Physique | Instrument | Mixte |
|---|---:|---:|---:|---:|
| EARLY | 0 | 3 | 0 | 3 |
| LATER_ONLY | 0 | 3 | 0 | 4 |
| NONE | 302 | 297 | 302 | 296 |
| CENSORED | 162 | 161 | 162 | 161 |

Des signaux franchissent au premier ou second horizon, mais 646 cas censurés (sur 1856 combinaisons groupe/cas/champ). Une fenêtre 48 puis 96 ne permet pas d’inférer le temps exact d’apparition ni une cascade directionnelle. Pas de fenêtres futures utilisées au premier horizon. G2 ne prétend pas démontrer une loi. L’approche H8 demande observables directes de confinement et de réponse, non fabriquées à partir des mêmes 29 champs.

## 5. Reproductibilité

PREHELD.zip sauvegardé privé par parent avant exécution réserve, SHA ba3bdf1e75215f6a1798b4cea5583aa208770f914271a11e319ab37c37a3ba06. Les données sont intégralement synthétiques et les séries sources sont dans les JSON compressés. CAL audit: 75 182 assertions, HELD audit: 100070. Rejeu et périmètre documentés dans REPLAY.json. Monolithe référencé par SHA et emplacement de projet, pas redistribué dans ce ZIP expérimental. Les codes sont séparés. Aucun changement du monolithe, ni règle d’adoption opérationnelle.

**Conclusion :** la combinaison peut fournir de l’information additionnelle sans moyenne dimensionnelle. L’importance et le sens d’un champ varient selon le mécanisme, la cadence, la durée et le comparateur. Ni la réduction à un mélange, ni les 29 ensemble, ni les signes contradictoires ne constituent automatiquement un instrument universel. Priorité : confirmer sur familles réellement nouvelles, réduire les fausses alertes, mesurer la réponse causale par intervention indépendante, et calibrer des délais avec davantage de groupes et fenêtres prospectives.
