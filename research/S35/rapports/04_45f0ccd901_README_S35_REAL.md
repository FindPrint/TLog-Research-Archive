# S35-R — Mesure supplémentaire conditionnelle : banc hydraulique ZeMA
## Périmètre scientifique
Source : [UCI 10.24432/C5CW21](https://doi.org/10.24432/C5CW21), [ZeMA Zenodo](https://zenodo.org/records/1323611), expérience Helwig et al. [10.1109/I2MTC.2015.7151267](https://doi.org/10.1109/I2MTC.2015.7151267). 2 205 cycles de 60 s avec réglages physiques imposés. Fuite de pompe comme cible P, réglage expérimental réel (niveau 0 contre 1/2). Les perturbations affines I sont numériques, pas pannes réelles. La lecture propre PS1 archivée est un **témoin de calibration parfaite virtuelle** : elle ne constitue ni étalonnage documenté ni référence métrologique indépendante. Les autres canaux PS2, FS1, EPS1 sont de vraies mesures contemporaines, rejouées hors ligne. Le choix est rétrospectif simulé; aucune acquisition active. Même plateforme, séparation par quadruplet de réglages, pas réplication sur autres matériels. P/I ne sont pas C1–C4.
Budget identique : PS1 initial 128 points, action 128 points, total 256 lectures/cas. Échantillonnage 2,5 Hz sur [0,50.8]s à index nominal synchronisé, pas de contrôle de skew physique, aliasing possible. État de pompe et autres réglages jamais features; les capteurs virtuels de rendement ne sont pas fournis. Un cycle par quadruplet; si possible stable flag=0. Appariement deux mondes I et référence physique inchangée.
- train: 48 groupes, 96 cas appariés, 48 cycles stables retenus, groupes par niveau pompe [16, 16, 16].
- cal: 18 groupes, 36 cas appariés, 18 cycles stables retenus, groupes par niveau pompe [6, 6, 6].
- held: 30 groupes, 60 cas appariés, 30 cycles stables retenus, groupes par niveau pompe [10, 10, 10].
## Méthodes
Choix fixe meilleur sur calibration, random hash du cycle (même action pour paire), heuristique simple si incertitude I supérieure à P et calibration virtuelle disponible, sinon FS1; sélecteurs ridge sur pertes logarithmiques OOF de développement (3 plis séparés par réglage). Une régression logistique de quatre classes par action, simple ou enrichie native; le sélecteur ne reçoit que PS1 initial. Tous modèles et seuils gelés avant score. L’oracle rétrospectif choisit après vérité connue et ne représente pas un accès faisable. En particulier la copie est une action facturée sans information indépendante, traitée comme modèle de base pour éviter double pondération. Les features de chaque paire et axes ne sont fournies au modèle final qu’après le choix de cette action.
## Menu physical — résultats des 60 cas réservés
| modèle aval | politique de choix | logloss | Brier/4 | erreurs | erreurs P | erreurs I | erreurs P naturelles | décisions | erreurs acceptées | risque | rang moitié err | actions |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
|simple|fixed_pressure|1.36233|0.17477|26|21|6|10|23|8|0.348|10|pressure:60|
|simple|fixed_flow|0.89786|0.13339|16|1|15|0|29|10|0.345|10|flow:60|
|simple|fixed_motor|1.28969|0.16767|24|18|6|9|30|10|0.333|10|motor:60|
|simple|fixed_copy|1.36782|0.17641|26|21|6|10|25|11|0.440|12|copy:60|
|simple|fixed_best_cal|0.89786|0.13339|16|1|15|0|29|10|0.345|10|flow:60|
|simple|random|1.22312|0.16356|23|14|10|7|22|7|0.318|9|copy:16, flow:10, motor:18, pressure:16|
|simple|heuristic|0.89786|0.13339|16|1|15|0|29|10|0.345|10|flow:60|
|simple|selector_simple|0.93373|0.13544|15|1|14|0|30|8|0.267|8|copy:6, flow:52, pressure:2|
|simple|selector_native|0.95922|0.13779|15|2|13|0|29|8|0.276|8|copy:8, flow:45, motor:4, pressure:3|
|simple|oracle_retro|0.89117|0.13261|16|0|16|0|60|16|0.267|10|flow:56, motor:3, pressure:1|
|native|fixed_pressure|1.32429|0.17409|35|17|22|8|44|21|0.477|13|pressure:60|
|native|fixed_flow|0.95611|0.14366|29|3|27|2|39|18|0.462|14|flow:60|
|native|fixed_motor|1.43985|0.18473|31|22|16|8|33|16|0.485|14|motor:60|
|native|fixed_copy|1.43190|0.18238|35|22|19|11|50|27|0.540|13|copy:60|
|native|fixed_best_cal|0.95611|0.14366|29|3|27|2|39|18|0.462|14|flow:60|
|native|random|1.42670|0.19014|36|20|24|10|39|23|0.590|19|copy:16, flow:10, motor:18, pressure:16|
|native|heuristic|0.95611|0.14366|29|3|27|2|39|18|0.462|14|flow:60|
|native|selector_simple|0.99026|0.14668|29|5|25|3|49|22|0.449|12|copy:8, flow:52|
|native|selector_native|1.13107|0.15577|30|11|20|5|44|19|0.432|11|copy:9, flow:33, motor:11, pressure:7|
|native|oracle_retro|0.90222|0.13238|22|4|19|2|60|22|0.367|8|copy:4, flow:35, motor:14, pressure:7|
Portes du sélecteur enrichi (comparaisons sur même modèle aval enrichi) : {"coverage": true, "errors_no_increase": false, "fixed_best_cal": false, "random": true, "risk": false, "selector_simple": false}. Le rang moitié reste descriptif; le risque parmi décisions nulles est non estimable; seuil confiance médian sur calibration. Pour oracle seul, la décision est toujours comptée, sans prétention de seuil opérationnel. Aucune adoption automatique. Les coûts de relecture ou de mobilisation réelle des instruments ne sont pas représentés par cette simple égalité de points.
## Menu virtual — résultats des 60 cas réservés
Calibration virtuelle incluse : cette étude de plafond ne prouve rien sur une recalibration physique.
| modèle aval | politique de choix | logloss | Brier/4 | erreurs | erreurs P | erreurs I | erreurs P naturelles | décisions | erreurs acceptées | risque | rang moitié err | actions |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
|simple|fixed_pressure|1.36233|0.17477|26|21|6|10|23|8|0.348|10|pressure:60|
|simple|fixed_flow|0.89786|0.13339|16|1|15|0|29|10|0.345|10|flow:60|
|simple|fixed_motor|1.28969|0.16767|24|18|6|9|30|10|0.333|10|motor:60|
|simple|fixed_copy|1.36782|0.17641|26|21|6|10|25|11|0.440|12|copy:60|
|simple|fixed_calibration|0.88161|0.11912|21|21|0|10|18|2|0.111|6|calibration:60|
|simple|fixed_best_cal|0.88161|0.11912|21|21|0|10|18|2|0.111|6|calibration:60|
|simple|random|1.13919|0.15633|23|16|7|7|25|8|0.320|11|calibration:12, copy:20, flow:14, motor:8, pressure:6|
|simple|heuristic|0.87911|0.12059|22|20|2|10|20|4|0.200|5|calibration:57, flow:3|
|simple|selector_simple|0.85805|0.12312|12|1|11|0|24|5|0.208|7|calibration:8, flow:52|
|simple|selector_native|0.88731|0.12369|16|9|7|3|28|6|0.214|7|calibration:23, copy:3, flow:32, motor:2|
|simple|oracle_retro|0.75208|0.09973|11|5|6|0|60|11|0.183|1|calibration:36, flow:24|
|native|fixed_pressure|1.32429|0.17409|35|17|22|8|44|21|0.477|13|pressure:60|
|native|fixed_flow|0.95611|0.14366|29|3|27|2|39|18|0.462|14|flow:60|
|native|fixed_motor|1.43985|0.18473|31|22|16|8|33|16|0.485|14|motor:60|
|native|fixed_copy|1.43190|0.18238|35|22|19|11|50|27|0.540|13|copy:60|
|native|fixed_calibration|1.04296|0.12664|21|20|1|10|29|7|0.241|7|calibration:60|
|native|fixed_best_cal|0.95611|0.14366|29|3|27|2|39|18|0.462|14|flow:60|
|native|random|1.33943|0.16598|29|16|15|7|45|22|0.489|12|calibration:12, copy:20, flow:14, motor:8, pressure:6|
|native|heuristic|1.02810|0.12409|20|19|1|9|34|8|0.235|7|calibration:58, flow:2|
|native|selector_simple|0.91195|0.13459|27|5|23|3|38|14|0.368|10|calibration:8, flow:52|
|native|selector_native|0.96518|0.12115|22|9|13|4|38|8|0.211|5|calibration:27, flow:32, pressure:1|
|native|oracle_retro|0.70232|0.09020|13|7|7|3|60|13|0.217|1|calibration:40, flow:16, motor:4|
Portes du sélecteur enrichi (comparaisons sur même modèle aval enrichi) : {"coverage": true, "errors_no_increase": true, "fixed_best_cal": false, "random": true, "risk": false, "selector_simple": false}. Le rang moitié reste descriptif; le risque parmi décisions nulles est non estimable; seuil confiance médian sur calibration. Pour oracle seul, la décision est toujours comptée, sans prétention de seuil opérationnel. Aucune adoption automatique. Les coûts de relecture ou de mobilisation réelle des instruments ne sont pas représentés par cette simple égalité de points.
## Lecture des résultats
*Menu physique*: la mesure FS1 est manifestement utile pour la fuite pompe (modèle simple fixe 1 erreur P/60), mais ne résout pas l’origine instrumentale de PS1 (15 erreurs I). Le témoin redondant donne 21 erreurs P. Le sélecteur simple dégrade la perte probabiliste par rapport à FS1 fixe malgré une erreur jointe de moins. Le sélecteur enrichi ne bat pas le fixe ni le sélecteur simple à aval identique.
*Menu virtuel*: calibration parfaite résout par construction la perturbation numérique, simple 0 erreur I, mais laisse 21 erreurs P. Le simple adaptatif OOF combine 52 actions débit et 8 calibrations, réduit les erreurs conjointes à 12 contre 21 pour la calibration fixe, toutefois gain de logloss seulement .0235 au lieu de .05 exigé, risque 5/24. Le natif adaptatif, avec 27 calibrations et 32 débits, donne 22 erreurs contre 29 pour son fixe, mais logloss se dégrade .9561→.9652 et risque 8/38. L’oracle inaccessible confirme une marge théorique de choix, sans prouver que l’initial PS1 porte l’information suffisante pour identifier la bonne mesure. Aucune nouvelle loi ni adoption; spécificité du mécanisme de mesure démontrée descriptivement, pas robustesse opérationnelle.
## Ablations et diagnostics
68 modèles d’ablation sur action FS1 fixée à l’avance : ajout/retrait de 29 champs bruts, quatre classes brutes, retrait axes, remplacement ancres par T_log. L’ajout/retrait de classe porte sur colonnes brutes, pas les interactions indirectes d’ancres/C4. Les effets de retrait ne réduisent pas le budget de lectures; aucun tri de modèle sur la réserve. T_log à n constant est redondant avec ancre; le remplacement n’est pas une découverte, et le signe est descriptif seulement.
480 batteries uniques; 1152 références de batterie (copie/redondance exclues de prétention indépendance); 1728 orientations distinctes de couples selon hash; 1920 orientations référencées. 13920 champs, 13398 non-None. Ancres disponibles [480, 480, 480, 425]. Diagnostics par type [480, 480, 480, 480]. Les axes même-PS1 copy/calibration naturelle sont des identités, non de véritables deux instruments. Axe directionnel descriptif, pas preuve de causalité.
F1/F2 exploratoire B=3 : flux 0, plage [0, 48], F1 saturation, F2 pas de plateau.
F1/F2 exploratoire B=3 : flux 0, plage [40, 88], F1 saturation, F2 pas de plateau.
F1/F2 exploratoire B=3 : flux 0, plage [80, 128], F1 saturation, F2 pas de plateau.
F1/F2 exploratoire B=3 : flux 2, plage [0, 48], F1 saturation, F2 pas de plateau.
F1/F2 exploratoire B=3 : flux 2, plage [40, 88], F1 saturation, F2 pas de plateau.
F1/F2 exploratoire B=3 : flux 2, plage [80, 128], F1 saturation, F2 pas de plateau.
## Rejeu et validité
Source originale non incluse : fetch.sh la récupère et vérifie SHA256; tranches X,Y, registres et empreintes de chaque fichier source archivés. 5 fichiers extraction, modèle et score rejoués exactement; empoisonnement de la vérité réserve sans effet sur verrou ou politiques non-oracles. Les deux batteries et quatre axes recalculés sélectionnés sont séparés d’un rejeu natif complet; F2 pas rejoué. Verrou et script source immuables après score. Aucune mesure instrumentale recalibrée réelle; la calibration virtuelle est favorable par construction et ne justifie aucune revendication d’avantage matériel.
{'axis_recomputed': 4, 'extraction_exact': ['source_manifest.json', 'rows.json', 'ledger.json', 'X.npy', 'Y.npy'], 'native_recomputed': 2, 'no_reference_inference': 38, 'numpy': '2.3.5', 'paired_injections': 96, 'panel_replayed': False, 'poisoned_held_labels_lock_exact': True, 'python': '3.12.16 (main, Dec  8 2026, 22:30:23) [Clang 23.1.3 ]', 'replay': {'LOCK.json': 'a239f900964fe5026fd93c444c8fc65581a9ce4895eb3ded65b0ae50333618bb', 'predictions.json': 'cf883753252e133ac7bfdf87150942e8e993d90e16d017a6c6a1f2479f7640d3', 'results.json': '6915383477f6ab7d18631112996cd59f09144ff786f7dc194aee3da81743b401'}}
