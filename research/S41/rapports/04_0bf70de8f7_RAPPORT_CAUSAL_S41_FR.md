# S41 — Alertes chronologiques : qualification indépendante

## Méthode et portée

Voie 3 R2 et Blackbox original sont gelés et lus directement par import. L’essai utilise 640 trajectoires DEV, puis 640 HELD, dont 400 témoins nuls et 240 ruptures abruptes par partition. Les trajectoires correspondent à des graines indépendantes ; les paires de fenêtres de test qui se recouvrent ne sont pas des réplications indépendantes. Tous les détecteurs évalués prospectivement reçoivent la même série scalaire de longueur 320. Les familles réservées sont distinctes des familles d’apprentissage. Les dates sont celles de confirmation, jamais celles de la première fenêtre d’un double dépassement.

L’objectif est de détecter une rupture abrupte connue par construction. Une dérive douce peut refléter une évolution physique, mais elle est nulle pour cet objectif. Saut de gain instrumental et rupture physique ne sont pas identifiables par ce banc seul. Aucune nouvelle classe, propriété physique ni détection universelle de chaos n’est évaluée par cet essai. Le module chronologique natif est une restriction de Voie 3 (Higuchi, dimension par nuage, écart inter-ancres) et non une batterie intégrale des 29 champs. À longueur fixe de 64, un facteur logarithmique commun ne crée pas une variation indépendante; aucun effet propre de T_log n’est attribué à ce test.

Le seuil de chaque score est appris sur le maximum de son score de paire (minimum de deux fenêtres consécutives) pendant l’horizon complet sur les trajectoires DEV nulles. La référence locale contient huit fenêtres, jusqu’à l’indice 119 ; elle est fixe. Les prédicteurs AR et quadratique sont ajustés uniquement sur les 120 points de cette référence. Les résidus de référence sont calculés dans l’échantillon d’ajustement, et les résidus dans les fenêtres postérieures peuvent inclure des points déjà vus pendant cet ajustement ; ils sont donc des écarts à un modèle de référence, pas un score de prévision strictement hors-échantillon pour chaque point. Aucune décision n’utilise de données postérieures à son horodatage. La calibration corrige empiriquement la répétition des regards dans cet horizon; elle ne certifie pas les familles hors distribution. La borne binomiale de Clopper–Pearson préspecifiée est une borne de travail sous modèle binomial commun; le plan stratifié fixe admet des probabilités de fausse alerte différentes selon les familles. Nous fournissons donc aussi la borne de Hoeffding unilatérale à 95% pour la moyenne des taux des unités indépendantes (pas une assurance par famille).

## Résultats réservés (seuils gelés)

| Méthode | Seuil | Fausses alertes/400 | Borne sup. 95% | Détections à +64/240 | Anticipées (échecs) | Tardives (échecs) | Sans alerte | Délai médian | Couverture complète |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deep | 7.52275 | 23 (5.8%) | 8.0% | 9 (3.8%) | 3 | 4 | 224 | 23.0 | 100.0% |
| joint | 24.01285 | 31 (7.8%) | 10.3% | 32 (13.3%) | 0 | 17 | 191 | 55.0 | 100.0% |
| linear | 27.31143 | 53 (13.2%) | 16.4% | 56 (23.3%) | 0 | 33 | 151 | 47.0 | 100.0% |
| linear_deep | 27.31143 | 53 (13.2%) | 16.4% | 56 (23.3%) | 0 | 33 | 151 | 47.0 | 100.0% |
| quadratic | 34.00864 | 51 (12.8%) | 15.8% | 98 (40.8%) | 0 | 28 | 114 | 31.0 | 100.0% |
| quadratic_deep | 34.00864 | 51 (12.8%) | 15.8% | 98 (40.8%) | 0 | 28 | 114 | 31.0 | 100.0% |
| surface | 24.01285 | 31 (7.8%) | 10.3% | 32 (13.3%) | 0 | 17 | 191 | 55.0 | 100.0% |

Borne de Hoeffding 95% (mélange à poids fixes de familles indépendantes) : deep=11.9%, joint=13.9%, linear=19.4%, linear_deep=19.4%, quadratic=18.9%, quadratic_deep=18.9%, surface=13.9%.
Les détections sont comptabilisées uniquement si la première alerte confirmée se produit entre l’événement et +64 points inclus. Les alertes anticipées ne sont pas créditées comme une prédiction. Une absence de score qualifié n’est pas un résultat négatif scientifique.

### Détails par famille

| Famille | N | Critère | deep | joint | linear | linear_deep | quadratic | quadratic_deep | surface |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| ar2 | 80 | FP | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| drift_gain_ar2 | 80 | FP | 7 | 31 | 53 | 53 | 50 | 50 | 31 |
| henon | 80 | FP | 7 | 0 | 0 | 0 | 1 | 1 | 0 |
| iid_gamma | 80 | FP | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| jump_ar2 | 48 | TP à +64 | 1 | 0 | 12 | 12 | 8 | 8 | 0 |
| jump_gain_ar2 | 48 | TP à +64 | 3 | 13 | 25 | 25 | 25 | 25 | 13 |
| jump_henon | 48 | TP à +64 | 3 | 1 | 1 | 1 | 48 | 48 | 1 |
| jump_level_ar2 | 48 | TP à +64 | 1 | 7 | 8 | 8 | 7 | 7 | 7 |
| jump_variance_gamma | 48 | TP à +64 | 1 | 11 | 10 | 10 | 10 | 10 | 11 |
| periodic | 80 | FP | 2 | 0 | 0 | 0 | 0 | 0 | 0 |

### Résultats de développement (sélection avant réserve)

| Méthode | FP/400 | TP à +64/240 | Couverture complète |
|---|---:|---:|---:|
| deep | 19 | 8 | 100.0% |
| joint | 19 | 65 | 100.0% |
| linear | 19 | 92 | 100.0% |
| linear_deep | 19 | 92 | 100.0% |
| quadratic | 19 | 106 | 100.0% |
| quadratic_deep | 19 | 106 | 100.0% |
| surface | 19 | 65 | 100.0% |

La calibration DEV cible 5% globalement, pas chacune des familles; le contrôle de transfert par famille s’effectue sur HELD.

### Références natives, seuil historique 3 (sans calibration)

| Voie | FP/400 | TP/240 | Anticipées | Tardives |
|---|---:|---:|---:|---:|
| original_holo_confirm | 174 | 39 | 52 | 12 |
| original_surface_confirm | 286 | 121 | 105 | 9 |
| r2_holo_confirm | 206 | 44 | 67 | 9 |
| r2_surface_confirm | 298 | 102 | 129 | 6 |

Original : la référence dépend de la longueur totale. Les dates retournées par cette version sont celles de la première fenêtre ; +8 a été appliqué dans le rapport de test pour comptabiliser une confirmation, sans modification du fichier original. Cela ne répare pas sa non-causalité ni son repli univarié. Les scores natifs non calibrés sont conservés à titre de diagnostic, et ne constituent pas des comparateurs à même niveau de risque.

### Invariance de préfixe

| Méthode | Comparaisons | Violations scores | Violations dates |
|---|---:|---:|---:|
| deep | 80 | 0 | 0 |
| joint | 80 | 0 | 0 |
| linear | 80 | 0 | 0 |
| linear_deep | 80 | 0 | 0 |
| original_holo | 80 | N/A | 24 |
| original_surface | 80 | N/A | 53 |
| quadratic | 80 | 0 | 0 |
| quadratic_deep | 80 | 0 | 0 |
| r2_holo | 80 | N/A | 0 |
| r2_surface | 80 | N/A | 0 |
| surface | 80 | 0 | 0 |

### Apport descriptif sans apport décisionnel

| Partition | Base | Ajout deep | Maxima différents | Dates différentes |
|---|---|---|---:|---:|
| DEV | surface | joint | 97/640 | 0/640 |
| DEV | linear | linear_deep | 48/640 | 0/640 |
| DEV | quadratic | quadratic_deep | 34/640 | 0/640 |
| HELD | surface | joint | 147/640 | 0/640 |
| HELD | linear | linear_deep | 75/640 | 0/640 |
| HELD | quadratic | quadratic_deep | 52/640 | 0/640 |

Les scores deep changent la description de certaines trajectoires sans nécessairement franchir le seuil conjoint : cela illustre une différence entre information brute et valeur ajoutée pour cette décision opérationnelle. Les seuils très différents reflètent des distributions nulles de score différentes. Une future expérience indépendante pourrait calibrer d’abord des rangs de queue par canal sur un lot dédié, puis le maximum conjoint sur un autre lot; cela exige un nouveau protocole et de nouvelles réserves, pas un ajustement de S41.

## Verdict sur l’ajout du cisaillement

Le comparateur choisi sur DEV est **quadratic**, son enrichissement présélectionné est **quadratic_deep**.

Différence appariée de détection à +64 : +0.00 points, IC95% [+0.00 ; +0.00] points (bootstrap stratifié des trajectoires positives, 10 000 tirages). Si tous les couples d’issues sont identiques, cet intervalle empirique dégénéré ne prouve pas l’équivalence en population.

| Critère préspecifié | Verdict |
|---|---|
| coverage | PASS |
| null_family | FAIL |
| pooled_fpr | FAIL |
| power_gain | FAIL |
| prefix | PASS |

**Adoption refusée par les critères gelés**.

Les comparateurs, même s’ils se révèlent meilleurs, ne sont pas universellement validés par ce banc. Définir indépendamment le domaine de validité des contrôles et des tailles de référence, qualifier les familles de bruit et conserver les échecs. Les critères de transfert ne sont pas ajustés après observation. Ne pas promouvoir un test de rupture en détecteur de chaos.

## Reproductibilité

Exécuter OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_causal.py --references <répertoire contenant les deux originaux gelés> --out results --workers 2. Les empreintes des sources, protocole, code, scores DEV et seuils sont dans GELE_SEUILS.json. Les graines et empreintes des séries simulées figurent dans les CSV ; les observations exactes se régénèrent par generate. Le programme effectue le gel avant de générer les réserves. Les résultats de rejeu et les empreintes sont consignés à part.

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.

Aucune donnée personnelle ni jeu externe ne fait partie de ce banc.

**Audits exécutés :** 85/85 contrôles arithmétiques et d'intégrité réussis, dont régénération des 1 280 empreintes des données brutes. Les deux exécutions DEV natives sont identiques sur les champs communs. Le rejeu intégral propre avec trois processus (au lieu de deux) reproduit exactement les sept fichiers de résultats, y compris le gel, les décisions HELD et les comparaisons de préfixe. Un contrôle supplémentaire rejoue 20 trajectoires réservées et 220 lignes de préfixe, également à l'identique. Ces rejeux des mêmes graines démontrent la reproductibilité informatique dans l'environnement utilisé, pas une nouvelle réplication scientifique sur d'autres familles.
