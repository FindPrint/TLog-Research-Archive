# S92-C — Analyse H8 d’un banc hydraulique instrumenté

## Périmètre

InTaSet-ID (Putri et coll., 2025, DOI 10.5281/zenodo.17652851; article 10.1061/9780784486931.058), trois configurations réelles multicanal 3T, 4T-M1 et 4T-M2 du même banc. Un fichier training DEV/CAL et un fichier test officiel HELD par configuration. Il ne s’agit ni d’une réplication indépendante par laboratoire, ni d’une population IID de fenêtres : les intervalles bootstrap par bloc sont descriptifs. Le 2T à un seul canal de commande et la partie FD n’ont pas été étudiés. Attribution/licence CC BY 4.0, téléchargement direct et recette XLSX→CSV local dans SOURCE.md, pas de redistribution brute.

Horloge source 0,1 s vérifiée; pompes de commande (0–100 unités source), deux niveaux de cuves Tank1/Tank3 comme flux observés, pas des mesures indépendantes de débit massique, Tank2 cible future (passé Tank2 autorisé dans tous les modèles). Contrôles peuvent être en boucle fermée : une variation mesurée de commande ne suffit pas à établir exogénéité ou causalité. Les événements sont définis par variation de commande >=10 et stabilité passée 8s; leur landmark est +4s; aucune sélection selon le futur de la cible ou de la commande. La grille à 18s dans les blocs de 30s représente une lecture uniforme, et n’est pas une population « sans événements ». Les supports micro/méso/macro sont de 4/8/16s; la réponse est le changement de Tank2 vers +2/5/10s. Les modèles comparés ont les mêmes données observées dans un même support; le coût d’acquisition diffère entre supports et ablations.

Adaptation de lecture R0→R1→R2 détaillée dans les deux errata : 4T-M1 comporte deux colonnes et 113 lignes terminales entièrement vides. Les refus initiaux sont conservés et le R2 enlève uniquement des emplacements de feuille non renseignés; aucune donnée physique, aucun modèle ou critère changé. 3T R0 est rejoué exactement.

Le moteur H8 V3.4.0 R2 (`e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e`) est utilisé directement pour les 29 champs qualifiés de chacun des deux flux, C1 étendue et C4 ACF lag1 restant proxies non physiques. Aucun mélange d’ancres en dimension moyenne. C7 conditionnel est l’enveloppe des erreurs CAL par bloc/strate, pas une alerte de rupture; C8 conserve l’absence de champs. Le stress C7 permutation à B=19 ne valide pas l’exchangeabilité et sa résolution 1/20 n’autorise pas les tests multiples Holm à 5%. Le contraste chron vs perm modifie à la fois l’ordre et le contrat H8 déclaré.

Gel distant avant HELD `891ba8666dfbb0de2f32d467fd154276351180ddf7cb012476c311b1d016381f` : 6 696 modèles Ridge DEV, 3 × 2 232, critères et scripts préfixés. Les rayons C7 CAL de la strate événement sont tous non estimables (pas assez de blocs admissibles, 2, 3, 0) ; aucune extrapolation ni retouche. Le gel de la strate grille conserve au contraire un rayon estimable.

## 3T

DEV : 57 landmarks (9 événements), 48 blocs; CAL : 24 (2 événements), 22 blocs. HELD : 6000 échantillons, 21 landmarks, 20 blocs, 1 événements, 20 grille. Portes scientifiques : 0/5. Qualification logicielle C7 (non-extrapolation) : 1.

### event

|Support/horizon|n/blocs|MAE persistence|transversal|simple|poly|+29|Gain +29/poly (IC95 delta)|Chron/perm gain|
|---|---:|---:|---:|---:|---:|---:|---|---:|
|micro/2s|1/1|ND|ND|ND|ND|ND|ND ND|ND|
|micro/5s|1/1|ND|ND|ND|ND|ND|ND ND|ND|
|micro/10s|1/1|ND|ND|ND|ND|ND|ND ND|ND|
|meso/2s|1/1|ND|ND|ND|ND|ND|ND ND|ND|
|meso/5s|1/1|ND|ND|ND|ND|ND|ND ND|ND|
|meso/10s|1/1|ND|ND|ND|ND|ND|ND ND|ND|
|macro/2s|1/1|ND|ND|ND|ND|ND|ND ND|ND|
|macro/5s|1/1|ND|ND|ND|ND|ND|ND ND|ND|
|macro/10s|1/1|ND|ND|ND|ND|ND|ND ND|ND|

Ablations descriptives méso h5 : nombres de gains vs poly (+) ou vs joint29 (−). Aucune sélection post-réserve.

|Famille|Ajout|Retrait|
|---|---:|---:|
|individual|0/0|0/0|
|typed|0/0|0/0|
|H8|0/0|0/0|

C7, méso h5, résidu conditionnel par bloc CAL :

|Modèle|N blocs CAL|Rayon|Couverture de l’intervalle|Violation HELD par bloc|
|---|---:|---:|---:|---:|
|simple|2|ND|0.00%|ND|
|poly|2|ND|0.00%|ND|
|joint29|2|ND|0.00%|ND|

### grid

|Support/horizon|n/blocs|MAE persistence|transversal|simple|poly|+29|Gain +29/poly (IC95 delta)|Chron/perm gain|
|---|---:|---:|---:|---:|---:|---:|---|---:|
|micro/2s|20/20|0.0853078|0.0392933|0.0359427|0.0398985|0.0404195|-1.31% [-0.00948, 0.00809879]|27.41%|
|micro/5s|20/20|0.244208|0.110556|0.0854485|0.11472|0.101165|11.82% [-0.00579591, 0.0388493]|28.05%|
|micro/10s|20/20|0.483357|0.331842|0.335392|0.320285|0.270826|15.44% [0.0119651, 0.0913574]|23.27%|
|meso/2s|20/20|0.0853078|0.0484169|0.0435644|0.0424152|0.0541094|-27.57% [-0.0267612, 0.00162349]|16.84%|
|meso/5s|20/20|0.244208|0.133055|0.096537|0.120766|0.130282|-7.88% [-0.0423034, 0.0160472]|14.10%|
|meso/10s|20/20|0.483357|0.374057|0.359404|0.357276|0.358046|-0.22% [-0.0466704, 0.0420399]|12.66%|
|macro/2s|20/20|0.0853078|0.053304|0.0416095|0.0498633|0.054205|-8.71% [-0.0205078, 0.00877166]|9.10%|
|macro/5s|20/20|0.244208|0.158317|0.0916409|0.112431|0.123515|-9.86% [-0.0418958, 0.0123208]|26.69%|
|macro/10s|20/20|0.483357|0.399928|0.35832|0.286842|0.296948|-3.52% [-0.0583642, 0.0269095]|18.08%|

Ablations descriptives méso h5 : nombres de gains vs poly (+) ou vs joint29 (−). Aucune sélection post-réserve.

|Famille|Ajout|Retrait|
|---|---:|---:|
|individual|16/29|14/29|
|typed|11/23|12/23|
|H8|2/6|5/6|

C7, méso h5, résidu conditionnel par bloc CAL :

|Modèle|N blocs CAL|Rayon|Couverture de l’intervalle|Violation HELD par bloc|
|---|---:|---:|---:|---:|
|simple|22|0.288456|100.00%|5.00%|
|poly|22|0.299537|100.00%|10.00%|
|joint29|22|0.36135|100.00%|10.00%|

### Portes gelées (événement, méso h5)

- 29/poly: FAIL
- C7_interval: FAIL
- chron/perm: FAIL
- coverage: FAIL
- poly/persistence: FAIL

Stress C7 monolithe sur premier event HELD : `{'C7_status': 'DECLARED_NULL_FAMILIES_NOT_PHYSICAL', 'C8_status': 'AVAILABLE_DESCRIPTIVE', 'multiplicity': {'available': 22, 'dependence_and_exchangeability_not_verified': 1, 'family_size': 28, 'method': 'HOLM_ALL_DECLARED_NUMERIC_FIELD_WINDOW_REP_NULL_TESTS', 'refused_in_family': 6}, 'physical_qualification': 'NOT_ESTABLISHED', 'status': 'DESCRIPTIVE_PERMUTATION_STRESS'}`.

## 4T-M1

DEV : 55 landmarks (7 événements), 48 blocs; CAL : 24 (3 événements), 21 blocs. HELD : 3000 échantillons, 12 landmarks, 10 blocs, 2 événements, 10 grille. Portes scientifiques : 0/5. Qualification logicielle C7 (non-extrapolation) : 1.

### event

|Support/horizon|n/blocs|MAE persistence|transversal|simple|poly|+29|Gain +29/poly (IC95 delta)|Chron/perm gain|
|---|---:|---:|---:|---:|---:|---:|---|---:|
|micro/2s|2/2|ND|ND|ND|ND|ND|ND ND|ND|
|micro/5s|2/2|ND|ND|ND|ND|ND|ND ND|ND|
|micro/10s|2/2|ND|ND|ND|ND|ND|ND ND|ND|
|meso/2s|2/2|ND|ND|ND|ND|ND|ND ND|ND|
|meso/5s|2/2|ND|ND|ND|ND|ND|ND ND|ND|
|meso/10s|2/2|ND|ND|ND|ND|ND|ND ND|ND|
|macro/2s|2/2|ND|ND|ND|ND|ND|ND ND|ND|
|macro/5s|2/2|ND|ND|ND|ND|ND|ND ND|ND|
|macro/10s|2/2|ND|ND|ND|ND|ND|ND ND|ND|

Ablations descriptives méso h5 : nombres de gains vs poly (+) ou vs joint29 (−). Aucune sélection post-réserve.

|Famille|Ajout|Retrait|
|---|---:|---:|
|individual|0/0|0/0|
|typed|0/0|0/0|
|H8|0/0|0/0|

C7, méso h5, résidu conditionnel par bloc CAL :

|Modèle|N blocs CAL|Rayon|Couverture de l’intervalle|Violation HELD par bloc|
|---|---:|---:|---:|---:|
|simple|3|ND|0.00%|ND|
|poly|3|ND|0.00%|ND|
|joint29|3|ND|0.00%|ND|

### grid

|Support/horizon|n/blocs|MAE persistence|transversal|simple|poly|+29|Gain +29/poly (IC95 delta)|Chron/perm gain|
|---|---:|---:|---:|---:|---:|---:|---|---:|
|micro/2s|10/10|0.049851|0.0314483|0.0307547|0.033475|0.036462|-8.92% [-0.0102206, 0.0031905]|57.37%|
|micro/5s|10/10|0.125969|0.144035|0.106932|0.129053|0.127428|1.26% [-0.0186664, 0.0184008]|29.47%|
|micro/10s|10/10|0.266221|0.296584|0.235331|0.237179|0.221398|6.65% [-0.0198795, 0.0456894]|32.12%|
|meso/2s|10/10|0.049851|0.04319|0.0353529|0.0323397|0.0305132|5.65% [-0.00299343, 0.00676338]|31.27%|
|meso/5s|10/10|0.125969|0.120215|0.0749374|0.0981371|0.0948225|3.38% [-0.0203066, 0.0240127]|17.02%|
|meso/10s|10/10|0.266221|0.229193|0.172262|0.168433|0.168305|0.08% [-0.0489399, 0.0444718]|29.98%|
|macro/2s|10/10|0.049851|0.0384168|0.0294087|0.0280234|0.0300967|-7.40% [-0.0100744, 0.00410522]|44.82%|
|macro/5s|10/10|0.125969|0.109387|0.0693249|0.104414|0.109244|-4.63% [-0.033731, 0.0161261]|38.71%|
|macro/10s|10/10|0.266221|0.213368|0.146284|0.188404|0.198641|-5.43% [-0.0641077, 0.0282915]|38.91%|

Ablations descriptives méso h5 : nombres de gains vs poly (+) ou vs joint29 (−). Aucune sélection post-réserve.

|Famille|Ajout|Retrait|
|---|---:|---:|
|individual|11/29|12/29|
|typed|10/23|9/23|
|H8|3/6|4/6|

C7, méso h5, résidu conditionnel par bloc CAL :

|Modèle|N blocs CAL|Rayon|Couverture de l’intervalle|Violation HELD par bloc|
|---|---:|---:|---:|---:|
|simple|21|0.279453|100.00%|0.00%|
|poly|21|0.223793|100.00%|30.00%|
|joint29|21|0.241082|100.00%|10.00%|

### Portes gelées (événement, méso h5)

- 29/poly: FAIL
- C7_interval: FAIL
- chron/perm: FAIL
- coverage: FAIL
- poly/persistence: FAIL

Stress C7 monolithe sur premier event HELD : `{'C7_status': 'DECLARED_NULL_FAMILIES_NOT_PHYSICAL', 'C8_status': 'AVAILABLE_DESCRIPTIVE', 'multiplicity': {'available': 23, 'dependence_and_exchangeability_not_verified': 1, 'family_size': 28, 'method': 'HOLM_ALL_DECLARED_NUMERIC_FIELD_WINDOW_REP_NULL_TESTS', 'refused_in_family': 5}, 'physical_qualification': 'NOT_ESTABLISHED', 'status': 'DESCRIPTIVE_PERMUTATION_STRESS'}`.

## 4T-M2

DEV : 52 landmarks (4 événements), 48 blocs; CAL : 22 (0 événements), 22 blocs. HELD : 3000 échantillons, 10 landmarks, 10 blocs, 0 événements, 10 grille. Portes scientifiques : 0/5. Qualification logicielle C7 (non-extrapolation) : 1.

### event

|Support/horizon|n/blocs|MAE persistence|transversal|simple|poly|+29|Gain +29/poly (IC95 delta)|Chron/perm gain|
|---|---:|---:|---:|---:|---:|---:|---|---:|
|micro/2s|0/0|ND|ND|ND|ND|ND|ND ND|ND|
|micro/5s|0/0|ND|ND|ND|ND|ND|ND ND|ND|
|micro/10s|0/0|ND|ND|ND|ND|ND|ND ND|ND|
|meso/2s|0/0|ND|ND|ND|ND|ND|ND ND|ND|
|meso/5s|0/0|ND|ND|ND|ND|ND|ND ND|ND|
|meso/10s|0/0|ND|ND|ND|ND|ND|ND ND|ND|
|macro/2s|0/0|ND|ND|ND|ND|ND|ND ND|ND|
|macro/5s|0/0|ND|ND|ND|ND|ND|ND ND|ND|
|macro/10s|0/0|ND|ND|ND|ND|ND|ND ND|ND|

Ablations descriptives méso h5 : nombres de gains vs poly (+) ou vs joint29 (−). Aucune sélection post-réserve.

|Famille|Ajout|Retrait|
|---|---:|---:|
|individual|0/0|0/0|
|typed|0/0|0/0|
|H8|0/0|0/0|

C7, méso h5, résidu conditionnel par bloc CAL :

|Modèle|N blocs CAL|Rayon|Couverture de l’intervalle|Violation HELD par bloc|
|---|---:|---:|---:|---:|
|simple|0|ND|0.00%|ND|
|poly|0|ND|0.00%|ND|
|joint29|0|ND|0.00%|ND|

### grid

|Support/horizon|n/blocs|MAE persistence|transversal|simple|poly|+29|Gain +29/poly (IC95 delta)|Chron/perm gain|
|---|---:|---:|---:|---:|---:|---:|---|---:|
|micro/2s|10/10|0.0572695|0.0173728|0.0165386|0.0448777|0.0433814|3.33% [-0.00642881, 0.0105197]|-90.49%|
|micro/5s|10/10|0.159041|0.0494849|0.0507089|0.116473|0.120193|-3.19% [-0.0243128, 0.0177119]|-120.99%|
|micro/10s|10/10|0.304543|0.123728|0.149303|0.29778|0.251153|15.66% [-0.0188342, 0.111517]|-143.67%|
|meso/2s|10/10|0.0572695|0.023459|0.0136421|0.0233815|0.0247687|-5.93% [-0.00981707, 0.00778865]|22.82%|
|meso/5s|10/10|0.159041|0.0689027|0.0531921|0.0553496|0.075466|-36.34% [-0.0375457, -0.00170135]|29.77%|
|meso/10s|10/10|0.304543|0.148841|0.147677|0.149042|0.147321|1.15% [-0.0476088, 0.0608489]|31.14%|
|macro/2s|10/10|0.0572695|0.0282818|0.0195337|0.0242137|0.0367152|-51.63% [-0.0311407, 0.000350326]|-34.52%|
|macro/5s|10/10|0.159041|0.0883662|0.043207|0.048399|0.107048|-121.18% [-0.118764, -0.0126027]|-69.08%|
|macro/10s|10/10|0.304543|0.212401|0.132698|0.121392|0.244882|-101.73% [-0.266985, -0.00729072]|-47.09%|

Ablations descriptives méso h5 : nombres de gains vs poly (+) ou vs joint29 (−). Aucune sélection post-réserve.

|Famille|Ajout|Retrait|
|---|---:|---:|
|individual|14/29|11/29|
|typed|12/23|9/23|
|H8|3/6|2/6|

C7, méso h5, résidu conditionnel par bloc CAL :

|Modèle|N blocs CAL|Rayon|Couverture de l’intervalle|Violation HELD par bloc|
|---|---:|---:|---:|---:|
|simple|22|0.454132|100.00%|0.00%|
|poly|22|0.402589|100.00%|0.00%|
|joint29|22|0.401636|100.00%|0.00%|

### Portes gelées (événement, méso h5)

- 29/poly: FAIL
- C7_interval: FAIL
- chron/perm: FAIL
- coverage: FAIL
- poly/persistence: FAIL

Stress C7 monolithe sur premier event HELD : `{'status': 'ND_NO_EVENT'}`.

## Contrôles et limites

7048 assertions d’audit indépendantes. Fixture de mutation seule de cible future : invariance exacte des entrées, labels modifiés. Reconstitution de toutes les prédictions à 1e-9. Rejeu source : premier landmark sélectionné dans chaque configuration non vide, exact. Rejeu complet des prédictions sur profils déjà extraits exact. Monolithe et gel non modifiés. Les différences de matériel ne sont pas testées ici.

Les résultats agrégés complets, scores de chaque ablation et statut des champs sont dans `summary_public.json`. Le protocole, code et recette locale sont publics; modèle ajusté et gel préheld restent dans la sauvegarde privée. L’archive brute et les profils par landmark ne sont transférés dans aucun des deux dépôts.

## Conclusion

Sur la grille secondaire, au support méso h5, le modèle simple est meilleur que +29 dans les trois configurations (0,096537 vs 0,130282; 0,074937 vs 0,094822; 0,053192 vs 0,075466). Le modèle +29 bat le poly dans 10/27 comparaisons grille support/horizon; à méso h5, seule M1 présente un faible gain de 3,38% sur le poly, IC incluant zéro; M2 dégrade de 36,34%. Le contraste chron/perm est favorable en M2 (29,77%, IC descriptif excluant zéro), mais la représentation chron +29 reste moins bonne que le comparateur simple et ne prouve pas une structure H8 propre. Les rayons C7 grille +29 sont disponibles pour tous les blocs test; leurs violations sont 10%, 10%, 0%, sans généralisation garantie. Aucun test primaire événement n’est estimable avec respect de l’effectif minimal de quatre blocs: 0/15 portes scientifiques au total, trois contrôles logiciels de non extrapolation réussis. Les contraintes posées par les interventions isolées et les échelles imposent de traiter les insuffisances de support comme un résultat, pas comme une excuse pour extrapoler. La comparaison de grille est descriptive, distincte du test d’événements préfixé. Il n’y a aucune certification universelle de classes H8, de causalité, de criticité ni de référence dimensionnelle 4 à partir des niveaux de cuves.
