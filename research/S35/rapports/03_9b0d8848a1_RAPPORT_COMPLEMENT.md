# S35 — complément post-principal où aucune action ne sépare

Quatre nouveaux groupes (350303,350307,350403,350407), huit mondes, deux familles de réserve déjà définies mais graines non utilisées dans le principal. Le complément a été entrepris après la lecture des résultats principaux pour couvrir explicitement la strate 3 absente de leur réserve. Le verrou contient les empreintes des modèles et scores principaux; aucune nouvelle estimation ni seuil. Le budget reste 512 lectures par politique. Les cinq actions sont strictement égales au niveau des observations entre les mondes P/I, donc les vecteurs de caractéristiques, probabilités et décisions calculées sont égaux. En décision forcée, une erreur minimum par paire, soit 4/8; si la paire est acceptée, une erreur sur deux. Un Brier binaire moyen inférieur à 0,25 est impossible sur une paire équilibrée et identique. Aucun résultat ne peut être extrapolé à une action réellement indépendante qui aurait pu être conçue autrement.

32 batteries distinctes/52 références, 833/928 entrées disponibles, 120 axes uniques/240 réf, 80 réf admissibles au budget. Les mêmes 29 champs, ancres, F1, quatre diagnostics, supports et masques sont calculés; pas de nouveau panneau F2 (principal conservé). Contrastes : {'all_interflow': {'rows': 6720, 'valid': 5268}, 'anchor_oriented': {'rows': 1920, 'valid': 1464}}. Jamais d’ajustement depuis ces données.

|Politique gelée|Brier|Erreurs/8|Acceptées|Erreurs acceptées|Risque|
|---|---:|---:|---:|---:|---:|
|native_active|0.263796|4|4|2|0.500|
|native_bestfixed_cal|0.251877|4|0|0|NA|
|native_fixed_ambiguous|0.250000|4|8|4|0.500|
|native_fixed_flawed_pulse|0.289656|4|8|4|0.500|
|native_fixed_physical_ref|0.251877|4|0|0|NA|
|native_fixed_pulse|0.263796|4|4|2|0.500|
|native_fixed_redundant|0.250000|4|8|4|0.500|
|native_metadata_active|0.282215|4|6|3|0.500|
|simple_active|0.266453|4|6|3|0.500|
|simple_bestfixed_cal|0.250817|4|0|0|NA|
|simple_fixed_ambiguous|0.250000|4|8|4|0.500|
|simple_fixed_flawed_pulse|0.272887|4|8|4|0.500|
|simple_fixed_physical_ref|0.250817|4|0|0|NA|
|simple_fixed_pulse|0.250334|4|0|0|NA|
|simple_fixed_redundant|0.250000|4|8|4|0.500|
|simple_metadata_active|0.261588|4|4|2|0.500|

La politique simple active accepte 6/8, trois erreurs. Le natif actif accepte 4/8, deux erreurs. Aucune des politiques actives gelées ne reconnaît universellement l’impossibilité. Référence physique fixe et simple pulse fixe ne décident jamais (risque NA, non risque nul). Le complément établit une limite démontrée du problème d’observation, pas une invalidation de TLog en tant que signature descriptive.

Rejeu : {'axis_direct': 2, 'full_native_recompute': False, 'generation_exact': {'data.npz': True, 'groups.json': True}, 'model_fit_count': 0, 'native_direct': 2, 'score_exact': {'contrasts.json': True, 'features.npz': True, 'predictions.json': True, 'scores.json': True}, 'support_direct': 2}. Contrôle du verrou principal et chemins normalisés documentés; résultats de la réserve principale inchangés.
