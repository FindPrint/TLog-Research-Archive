# S37-R — Calibration de terrain et limites de transfert de la mesure du CO

**Banc exécuté sur données publiques réelles, sans aucune panne injectée.** Le moteur universel est inchangé. Les corrections et intervalles ci-dessous restent du code de recherche séparé.

## Provenance et qualifications

- Déposant : Saverio De Vito, *Air Quality*, UCI Machine Learning Repository, DOI [10.24432/C59K5F](https://doi.org/10.24432/C59K5F), [description officielle](https://archive.ics.uci.edu/dataset/360/air%20quality). L'archive originale est référencée par son SHA-256 et n'est pas redistribuée ici : `fetch.sh` la récupère directement.
- La documentation de la source indique des mesures horaires de cinq MOX et des concentrations de référence provenant d'un analyseur de référence certifié co-localisé. CO(GT) est exprimé en mg/m³ ; les variables PT08.S1(CO), T et RH sont les seules variables d'entrée. Il s'agit d'un transfert temporel sous saisons et dérives possibles, non d'un transfert vers un appareil différent. Le certificat, le modèle d'erreur ou la traçabilité de l'analyseur et la granularité des horloges ne sont pas disponibles dans les données.
- Les valeurs manquantes de la source sont encodées -200. Aucun événement de panne ou vérité de cause n'est fourni, aucune cause instrumentale ne peut donc être attribuée. Pas d'injection artificielle.
- Les fenêtres sont contiguës sans chevauchement au sein de mois disjoints ; cela n'implique pas leur indépendance statistique (même instrument, même site, autocorrélation). Les intervalles aux niveaux point et fenêtre sont descriptifs ; le niveau mois est un contrôle de la faiblesse du nombre de groupes, pas une certification métrologique.
- Les 34 fenêtres de réserve contiennent 2 176 points horaires et 2 024 références connues (152 références absentes). Les 53 fenêtres train contiennent 2 623 références et les 31 fenêtres cal 1 498. L'outil prédit tous les points admissibles, que la référence soit connue ou non.
- L'archive source comprend des lignes sans date qui sont examinées dans le manifeste d'extraction. La dernière date réellement présente est avril 2005 (la fiche UCI indique une période finissant en février 2005 dans le texte descriptif) : la partition se fonde sur les dates du CSV et enregistre les mois effectivement observés.

## Comparaison à budget identique

64 lectures horaires de chacun des trois flux (192 valeurs par fenêtre pour chaque méthode). Les modèles directs ne consomment pas forcément toutes les variables, mais aucun n’a accès à des acquisitions supplémentaires. Les corrections apprennent le résidu moyen OOF par fenêtre train puis l’ajoutent à toutes les prévisions du bloc. Le modèle enrichi ajoute les 29 champs, ancres, contrastes canoniques, diagnostics et axes : aucune cible réservée n’est entrée dans ce calcul.

| Modèle | MAE | RMSE | Biais (prédit − réf.) | MAE dans boîte | MAE hors boîte | Prédictions négatives (toutes) |
|---|---:|---:|---:|---:|---:|---:|
| constant | 1.0814 | 1.4251 | -0.1946 | 1.0839 | 1.0721 | 0 |
| affine_s1 | 0.5608 | 0.7752 | -0.0368 | 0.5919 | 0.4479 | 8 |
| affine_multi | 0.5528 | 0.7741 | -0.1431 | 0.5760 | 0.4683 | 5 |
| poly | 0.6097 | 0.8427 | -0.2700 | 0.6122 | 0.6007 | 14 |
| corr_simple | 0.6992 | 0.9332 | -0.5042 | 0.6965 | 0.7094 | 34 |
| corr_full | 0.7123 | 0.9572 | -0.4438 | 0.7079 | 0.7284 | 63 |

Réserve : 34 fenêtres ; 2176 points, 2024 références ; 489 points hors boîte brute, dont 436 avec référence connue. Les valeurs dans la boîte ne sont pas nécessairement dans la distribution d’apprentissage. Les erreurs et biais utilisent l’unité mg/m³. Aucun écrêtage post hoc.
Gain relatif de la correction complète par rapport à l’affine multivariée : -28.86 %. Face à la correction simple : -1.87 %. Un gain négatif correspond à une dégradation.

## Transfert par mois (MAE)

| Mois | n réf. | Affine multi | Correction simple | Correction TLog |
|---|---:|---:|---:|---:|
| 2004-12 | 450 | 0.6489 | 0.8183 | 0.9794 |
| 2005-01 | 449 | 0.5955 | 0.8191 | 0.8462 |
| 2005-02 | 441 | 0.4544 | 0.6602 | 0.5893 |
| 2005-03 | 621 | 0.5573 | 0.6071 | 0.5637 |
| 2005-04 | 63 | 0.2068 | 0.1760 | 0.1760 |

## Intervalles de prédiction empiriques

Intervalle centré sur la prédiction, avec demi-largeur q obtenue sur la calibration, jamais sur la réserve. Chaque maximum par fenêtre porte uniquement sur les points de référence observés. Alpha 0,2 est la cible nominale primaire de couverture simultanée par fenêtre (80 %); elle ne constitue pas une garantie sur ces séries temporelles. Les groupes mensuels sont trois au total en calibration : le rang conformal donne un intervalle non borné aux niveaux 90 % et 80 % ; il serait faux de présenter leur couverture de 100 % comme une qualité de calibration.

| Modèle | Largeur 80 % fenêtre | Couverture points | Fenêtres entières | Mois entiers | Garde hors boîte : proportion non bornée |
|---|---:|---:|---:|---:|---:|
| constant | 14.5368 | 99.90 % | 94.12 % | 80.00 % | 22.47 % |
| affine_s1 | 7.2498 | 99.85 % | 91.18 % | 60.00 % | 22.47 % |
| affine_multi | 7.5879 | 99.85 % | 91.18 % | 60.00 % | 22.47 % |
| poly | 6.8370 | 99.80 % | 91.18 % | 60.00 % | 22.47 % |
| corr_simple | 7.6430 | 99.85 % | 91.18 % | 60.00 % | 22.47 % |
| corr_full | 8.0026 | 99.80 % | 91.18 % | 60.00 % | 22.47 % |

La garde hors boîte retourne un intervalle non borné pour points extrapolés, sans modifier la prédiction. Les fractions non bornées sont distinguées de la couverture. Les niveaux 90/70 %, les scores d’intervalle par point et par mois sont dans les résultats machine (pas de couverture garantie).

## Critères d’adoption préétablis

| Critère | Résultat |
|---|---|
| coverage | PASS |
| extrapolation | FAIL |
| gain_affine | FAIL |
| gain_simple | FAIL |
| nonnegative_months | FAIL |
| width | FAIL |

**Adoption : non. Le monolithe n’est pas modifié.**

## Ablations descriptives (réserve, aucune sélection a posteriori)

97 modèles total : cinq modèles de correction par ajout/retrait de blocs, ajout/retrait individuel des 29 champs, 16 masques de classes y compris masque vide, six variantes de flux dérivés, remplacement de l’ancre par T_log, comparateurs. Les inverses des contrastes restent enregistrés descriptivement mais ne sont pas doublés dans l’apprentissage.

| Bloc/variant | MAE |
|---|---:|
| add_anchor | 0.6935 |
| add_axes | 0.7193 |
| add_contrast | 0.6948 |
| add_diagnostics | 0.6993 |
| add_native_flux_0 | 0.6881 |
| add_native_flux_1 | 0.7310 |
| add_native_flux_2 | 0.6847 |
| add_raw | 0.7025 |
| classmask_0 | 0.6992 |
| classmask_1 | 0.6995 |
| classmask_10 | 0.6979 |
| classmask_11 | 0.7159 |
| classmask_12 | 0.7070 |
| classmask_13 | 0.7151 |
| classmask_14 | 0.6935 |
| classmask_15 | 0.7025 |
| classmask_2 | 0.6824 |
| classmask_3 | 0.6864 |
| classmask_4 | 0.7187 |
| classmask_5 | 0.7031 |
| classmask_6 | 0.7061 |
| classmask_7 | 0.6914 |
| classmask_8 | 0.7193 |
| classmask_9 | 0.7315 |
| drop_anchor | 0.7117 |
| drop_axes | 0.7051 |
| drop_contrast | 0.7080 |
| drop_diagnostics | 0.7132 |
| drop_native_flux_0 | 0.7216 |
| drop_native_flux_1 | 0.6845 |
| drop_native_flux_2 | 0.7117 |
| drop_raw | 0.7239 |
| replace_anchor_tlog | 0.7123 |

Les 58 variantes individuelles sont conservées dans JSON ; aucune sélection de meilleur sous-ensemble sur la réserve. Le retrait d’un flux de signatures ne retire pas ses lectures physiques de la base simple : c’est une ablation d’information dérivée à budget fixe. T_log à 64 points est une transformation affine de la dimension, pas un observable indépendant.

## Loupe native et contrôles

- 354 batteries natives uniques, 10266 champs, 1416 positions d’ancres, 4248 contrastes orientés, 10266 décompositions LOO, 1416 diagnostics et 708 orientations d’axes statistiques (pas de causalité). Les statuts indisponibles sont conservés.
- Ancres disponibles C1/C2/C3/C4 : 354, 354, 354, 164 sur 354.
- Axes évaluables : 708/708.
- Panneau F1/F2 [0, 32]: ok, régime F1 saturation; F2 insufficient_data. Fenêtres exploratoires 32 points, aucun seuil physique disponible.
- Panneau F1/F2 [16, 48]: ok, régime F1 saturation; F2 insufficient_data. Fenêtres exploratoires 32 points, aucun seuil physique disponible.
- Panneau F1/F2 [32, 64]: ok, régime F1 saturation; F2 insufficient_data. Fenêtres exploratoires 32 points, aucun seuil physique disponible.

## Reproductibilité et limites

Le protocole, extracteur, code de modèles et audit ont chacun une empreinte gelée. Le modèle final dispose d’une empreinte avant score. Le rejeu complet depuis la source est disponible avec reproduce.sh ; l’audit réalisé a reproduit l’extraction, empoisonné toutes les références de réserve avant fit (lock et prédictions inchangés), puis restauré les références et reproduit le score byte à byte. Les deux batteries et quatre axes recalculés concordent. F1/F2 n’a pas été rejoué dans l’audit rapide.

- Pas de certificat d’incertitude de l’analyseur : ces intervalles décrivent les résidus par rapport à la référence mesurée, non une incertitude SI de concentration.
- Pas de validation sur nouvel appareil, pas de causalité, pas de prétention de nouvelle structure physique.
- Cinq mois de test, trois mois de calibration : le nombre de groupes pour couverture transférable est très limité ; les fenêtres consécutives ne doivent pas être traitées artificiellement comme des appareils indépendants.
- Les prévisions utilisent les 64 heures entières pour le calcul de correction : ce n’est pas un prédicteur causal en temps réel, mais une calibration rétrospective.
- Le code de recherche reste séparé du monolithe universel V2.5.4.
