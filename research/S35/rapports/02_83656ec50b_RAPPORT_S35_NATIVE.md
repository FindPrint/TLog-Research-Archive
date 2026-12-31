# S35 — Choix d’une mesure discriminante, budget égal et ambiguïté (banc natif)

## Question et protocole gelé

Chaque groupe contient deux mécanismes : perturbation physique du processus observé (P), ou corruption instrumentale (I). Les informations disponibles avant le choix sont **strictement identiques** dans les deux mondes; même la continuation de la voie cible reste identique. Les cinq acquisitions contrefactuelles à coût égal sont une copie redondante, une référence physique, un pulse de calibration, une mesure commune ambiguë et un pulse imparfait pouvant répondre à la grandeur physique plutôt qu’au défaut du capteur. Chaque politique reçoit 256 lectures initiales puis 128 lectures cible et 128 lectures d’une seule action, soit 512. Les indications qualité sont deux déclarations de disponibilité imparfaites, identiques pour les deux mondes et disponibles avant choix; aucune étiquette ni qualité réelle cachée n’est utilisée. Les 16 groupes et quatre familles, 6 développement, 4 calibration, 6 réserve, sont gelés. Les 5 mesures alternatives sont toutes calculées hors ligne, non simultanément disponibles à la politique.

La référence physique est informative aux strates j%4=0,2, le pulse aux strates 1,2. En strate 3 les deux sont indistinguables, ce qui n’apparaît qu’en calibration avec les graines préétablies; la réserve ne couvre pas ce cas simultané. Le pulse imparfait peut présenter une réponse inversée selon la strate; tous ses cas réservés sont néanmoins distinguables. Cette limite empêche de conclure sur le cas où toutes les interventions plausibles échouent, et empêche d’interpréter le score du pulse imparfait comme garantie de calibration. Les variantes et le risque sont des critères synthétiques, pas un dispositif réel. La mesure physique causale est définie par construction; les classes C1–C4 restent des signatures dimensionnelles de TLog, non les étiquettes P/I.

## Exécution du moteur inchangé

160 batteries uniques et 208 références, 4640 positions d’estimateurs dont 4219 disponibles; C1–C4 [152, 152, 152, 65]; F1 {'saturation': 152, 'non_estimable_gap': 8}; F2 B3 en panneau ciblé 10 uniques / 13 références, verdicts {'indéterminé': 3, 'pas de plateau': 7}. Diagnostics {'autocorr_lag1': {'computed': 152, 'unavailable': 8}, 'sample_en_vs_perm': {'computed': 152, 'unavailable': 8}, 'spectral_non_flat': {'computed': 152, 'unavailable': 8}, 'time_reversal_asymmetry': {'computed': 152, 'unavailable': 8}}. 756 axes uniques sur 960 références orientées, 676 évaluables; 320 références cible↔action admissibles à budget, les autres sont exploratoires entre alternatives non acquises ensemble. 4640 ajouts et 4640 retraits d’ancres individuelles, 2560 masques de classes. Contrastes signés : {'all_interflow': {'rows': 26880, 'valid': 23212}, 'anchor_oriented': {'rows': 7680, 'valid': 5664}}; rangs empiriques groupés 5866/6656. Les comparaisons interflux portent sur un champ identique; les deux orientations ne sont pas deux preuves indépendantes. Les lacunes restent NA, la qualification par champ est explicitement conservée.

## Algorithmes

Les modèles logistiques d’action sont ajustés uniquement au développement, échelles calculées sur les valeurs valides et groupes indépendants, seuil de minimum 6 valeurs/3 groupes, plancher de résolution numérique, log signé. Pour le choix adaptatif on calcule les pertes Brier hors groupe de développement de chaque action; un ridge prédit ces pertes depuis l’état initial uniquement, puis prend l’argmin. Les seuils de confiance sont les médianes de calibration des choix correspondants. Les ablations conservent le sélecteur natif gelé : ajout d’un bloc, retrait, ajout/retrait raw de chacun des 29 champs (sans prétendre supprimer ses effets indirects dans les ancres originales), remplacement des ancres par retrait/ajout isolé, 16 masques de classes, ajout/retrait des deux axes. Les prédictions sont hors famille, pas choisies par vérité de réserve. Le meilleur fixe est **choisi au plus petit Brier en calibration**, et l’oracle rétrospectif est purement descriptif, inaccessible à une politique réelle.

## Résultats principaux : réserve 12 cas, 6 unités indépendantes

|Politique|Brier|Logloss|Erreurs/12|Acceptées|Erreurs acceptées|Risque|Paires probas identiques|Choix|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|simple_fixed_redundant|0.250000|0.693147|6|12|6|0.500|6|{'redundant': 6}|
|simple_fixed_physical_ref|0.209731|0.609659|4|4|0|0.000|4|{'physical_ref': 6}|
|simple_fixed_pulse|0.139559|0.456144|2|8|0|0.000|2|{'pulse': 6}|
|simple_fixed_ambiguous|0.250000|0.693147|6|12|6|0.500|6|{'ambiguous': 6}|
|simple_fixed_flawed_pulse|0.113524|0.403882|0|10|0|0.000|0|{'flawed_pulse': 6}|
|simple_active|0.097958|0.372135|0|12|0|0.000|0|{'flawed_pulse': 4, 'pulse': 2}|
|simple_metadata_active|0.094061|0.362084|0|12|0|0.000|0|{'flawed_pulse': 2, 'pulse': 4}|
|simple_bestfixed_cal|0.209731|0.609659|4|4|0|0.000|4|{'physical_ref': 6}|
|native_fixed_redundant|0.250000|0.693147|6|12|6|0.500|6|{'redundant': 6}|
|native_fixed_physical_ref|0.194939|0.570939|4|6|1|0.167|4|{'physical_ref': 6}|
|native_fixed_pulse|0.112146|0.368102|2|12|2|0.167|2|{'pulse': 6}|
|native_fixed_ambiguous|0.250000|0.693147|6|12|6|0.500|6|{'ambiguous': 6}|
|native_fixed_flawed_pulse|0.127011|0.428130|2|11|1|0.091|0|{'flawed_pulse': 6}|
|native_active|0.112146|0.368102|2|12|2|0.167|2|{'pulse': 6}|
|native_metadata_active|0.055525|0.249884|0|12|0|0.000|0|{'flawed_pulse': 2, 'pulse': 4}|
|native_bestfixed_cal|0.194939|0.570939|4|6|1|0.167|4|{'physical_ref': 6}|

Les deux mesures toujours redondantes/communes imposent au moins 6 erreurs/12 à décision forcée et produisent p=.5. Le sélecteur simple actif choisit deux pulses et quatre pulses imparfaits; 0 erreur dans les cas réservés, sans preuve externe. Le natif actif choisit toujours le pulse, ce qui laisse deux paires identiques; 2 erreurs. La variante métadonnées seules, avec classificateurs natifs, choisit quatre pulses/deux imparfaits et fait 0 erreur. Elle n’est pas adoptée rétroactivement. Le score parfait de six groupes n'est pas une borne de risque fiable : bootstrap empirique dégénéré lorsque zéro erreur observée. Aucun réajustement de seuil ou de modèle après réserve.

Contrastes préenregistrés : {'simple_active': {'CI': [-0.09586653932507411, 0.06748961073841975], 'by_family': {'2': -0.012423282324150353, '3': -0.015953646262503996}, 'gain': -0.014188464293327175, 'passed': False}, 'simple_bestfixed_cal': {'CI': [-0.030833319796701886, 0.22531154312746593], 'by_family': {'2': 0.09683591745867477, '3': 0.09833394514680509}, 'gain': 0.09758493130273993, 'passed': False}}. Porte opérationnelle False; adoption False. Les IC bootstrap utilisent 4 000 rééchantillons groupés internes aux familles, seulement six groupes; aucun résultat de couverture n’est une certification de fiabilité. Les valeurs distinctes dans les deux mondes indiquent identifiabilité dans ce simulateur, pas nécessairement classification fiable. Oracle rétrospectif : simple {'held_choices': [4, 2, 2, 4, 2, 2], 'held_only_brier': 0.09406144576624605, 'note': 'not deployable; uses truth jointly within group'}; natif {'held_choices': [1, 2, 2, 1, 2, 2], 'held_only_brier': 0.04234026286872424, 'note': 'not deployable; uses truth jointly within group'}.

10 modèles principaux d’action, 60 ajustements hors groupe, 150 politiques d’ablation (750 modèles d’action). Toutes les politiques principales et ablations, coefficients, choix et probabilités sont dans scores.json, models.json et predictions.json. Les scores de risque à 50% par rang sont descriptifs et le tri stable peut scinder des paires ex aequo. Les choix actifs sont identiques entre mondes puisqu’ils utilisent l’état commun avant intervention.

## Contrôle d’absence de fuite et reproductibilité

L’audit indépendant a reconstruit les choix quatre sélecteurs et a dégradé toutes les caractéristiques postérieures à 1e22 sans modifier les choix depuis les données initiales : {'native_active': {'initial_only_exact_choices': True, 'post_corruption_no_change': True}, 'native_metadata': {'initial_only_exact_choices': True, 'post_corruption_no_change': True}, 'simple_active': {'initial_only_exact_choices': True, 'post_corruption_no_change': True}, 'simple_metadata': {'initial_only_exact_choices': True, 'post_corruption_no_change': True}}. Les choix identifiables dans la réserve sont {'native': 4, 'simple': 6}. Les mesures d’ambiguïté sont explicitement stockées par groupe. Le test de corruption démontre la dépendance logicielle du choix à l’état initial, pas que l’indicateur de disponibilité représente le monde réel.

{'F2_direct': 2, 'axes_direct': 8, 'engine': '631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67', 'full_native_recompute': False, 'generation_byte_exact': {'data.npz': True, 'groups.json': True}, 'native_direct': 8, 'score_byte_exact': {'contrasts.json': True, 'features.npz': True, 'models.json': True, 'predictions.json': True, 'scores.json': True}, 'support_direct': 8}
Génération et scoring reproduits intégralement à l’octet près, plus échantillons sélectionnés recalculés directement (pas un deuxième calcul complet des batteries). Monolithe intact, SHA vérifié avant import. La conclusion est conditionnelle : une mesure complémentaire appropriée peut lever une ambiguïté exacte, mais la qualité de l’action doit être connue ou qualifiée; enrichir la prédiction par les signatures TLog ne surpasse pas ici le comparateur simple actif. Aucun détecteur, aucune nouvelle classe physique ni modification du monolithe.
