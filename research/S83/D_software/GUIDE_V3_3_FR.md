# TLog V3.3.0 candidate — Guide utilisateur

**Un fichier autonome** : TLog_V3_3_0_Universel_Candidate.py. Python 3.10+, NumPy et SciPy requis. Aucun téléchargement automatique, aucune dépendance au dépôt ou aux fragments de construction pour utiliser le fichier. Les campagnes S80–S83 et leurs données restent externes. Cette version est une **candidate technique**, pas une validation physique de TLog ni une promotion implicite de la référence 4.

## Premiers pas

    python TLog_V3_3_0_Universel_Candidate.py --doctor
    python TLog_V3_3_0_Universel_Candidate.py --verify
    python TLog_V3_3_0_Universel_Candidate.py --help-all
    python TLog_V3_3_0_Universel_Candidate.py --selftest-unified

Le contrôle d'intégrité confirme la concordance du code, du registre et des textes théoriques ; les tests logiciels ne prouvent pas les hypothèses physiques.

### Quelle route choisir ?

| Objectif | Entrée | Sorties et limites |
|---|---|---|
| Analyse native historique | --mode voie1, --mode voie2 | Mesures et diagnostics natifs, théorie conservée |
| Géométrie ou axe | --mode nuage, --mode axe | Estimands et supports distincts |
| Voie F3 | --f3 (alias --blackbox) | Batterie exploratoire et diagnostics ; pas de régime certifié |
| Qualification | --qualified-battery, --qualified-growth, --s57-multiflux | Métrologie, supports, garde ; pas d'identification de causalité |
| Loupe multiscalaire | --loupe, --multiaxis | Rapports détaillés, éventuellement volumineux |
| Décomposition explicite (nouveau) | --detrend | Brut, tendance affine, résidu et mêmes slots de calcul |
| Calibration conditionnelle (nouveau) | --calibrate-flow | Flot d'un couplage physique positif, étalons indépendants et réserve déclarée |

Aucune route historique n'appelle automatiquement les nouveaux modules. Les routes optionnelles sont placées en premier dans la ligne de commande.

## 1. Décomposer sans effacer les observations

### À partir d'un CSV (exemple)

Le fichier signal.csv contient deux colonnes nommées t,x. L'axe est déclaré, pas inféré de la position des lignes.

    python TLog_V3_3_0_Universel_Candidate.py --detrend --input signal.csv --column x --axis-column t --axis-kind time --axis-unit s --value-unit V --order ordered --clock-provenance "horloge déclarée" --method causal_rolling_affine --window 64 --min-support 16 --expected-step 1 --battery --backend native --output signal_decompose.json

- retrospective_affine : ajustement affine de toute la série continue, **jamais une prédiction**. Une donnée ajoutée en fin de série peut changer la tendance des points précédents.
- causal_rolling_affine : estimation au pas i depuis au plus window points antérieurs à i, avec min_support déclaré. La valeur x_i n'est pas dans l'ajustement. Le résidu est calculé ensuite à partir de x_i.
- causal_prefix_affine : même principe avec tout le préfixe continu disponible depuis le dernier reset, sans paramètre window.

L'axe peut être time, index ou scale, explicitement ordonné ; un axe time exige provenance de l'horloge et cadence expected_step. Pour l'index ou l'échelle ordonnée, déclarer au moins expected_step ou gap_limit. Une échelle n'est pas une durée. Les coordonnées numériques CSV sont traitées par soustraction d'origine décimale avant float64 ; dans une requête JSON, fournir des chaînes décimales exactes pour les horodatages très grands (ex. ns d'époque). Aucun tri, interpolation ou suppression de ligne.

Le JSON tlog-detrend-v1 peut porter les mêmes paramètres et un champ null_series (liste de vecteurs de même longueur explicitement fournis). Voir example_detrend.json. Aucun mélange d'options CLI de transformation avec ce fichier, qui contient le contrat complet.

    python TLog_V3_3_0_Universel_Candidate.py --detrend --input example_detrend.json --output detrend_result.json

### Lecture des résultats

- raw : la série décodée float64 d'origine, même nombre de slots ; null pour les valeurs non finies avec raw_state séparé et hash du tableau.
- trend : la tendance affine représentée en float64 ; trend_anchor et trend_offset_from_anchor documentent le calcul stabilisé. residual est calculé dans ces coordonnées ancrées pour éviter l'annulation due à un grand décalage. La recomposition est qualifiée à l'arrondi près.
- available_mask et row_status : un refus ou un échauffement demeure visible et ne devient jamais un zéro.
- fit_source_indices_half_open : support d'ajustement exact [début,fin), en indices source. Le mode causal n'utilise jamais i ni ses successeurs dans l'ajustement au pas i.
- common_source_runs_half_open : segments de source valides. Une rupture d'axe ou une lacune déclenche un reset causal ; le mode rétrospectif refuse une série discontinue.
- battery : option, calcul des 29 champs de chaque représentation sur **une seule tranche contiguë commune**. Si plusieurs segments valides existent, cette batterie globale est refusée plutôt que recomposer les segments ou en choisir un favorable. Les trois représentations gardent leurs 29 champs, catégories, refus et supports internes de calcul distincts. Une série constante peut être transformée en résidu zéro sans créer un faux estimateur disponible.
- null_replays : même transformation explicite appliquée aux vecteurs substituts fournis, avec qualification de l'égalité des supports externes. Il n'y a ni génération automatique de substituts, ni p-valeur, ni test familial calibré.

Le brut est indispensable : une tendance réelle peut être détruite par le detrending ; une vraie marche persistante peut disparaître du résidu causal lorsque l'historique s'adapte. Une analogie C7/C8 entre brut, tendance et résidu demande un protocole de nulls et un contrôle de support. Ne pas interpréter une réduction de l'énergie/covariance du résidu comme une loi physique. Une batterie résumée reste descriptive sur son intervalle complet, même si les résidus ont été construits sans futur.

## 2. Calibration d'un flot scalaire explicite

**Ne pas donner au calibrateur le résidu du module précédent.** Il faut un couplage brut positif u mesuré à différents rapports de longueurs physiques b, un mécanisme d'interaction déclaré et des D externes connus indépendamment. Le modèle expérimental conditionnel est :

    du/dln(b) = c (dc - D) u - a u²

Avec b0=1 et l=ln(b), k=c(dc−D), l'inverse du couplage intégré vaut exp(−kl)/u0 + a (1−exp(−kl))/k ; à k=0 le second terme est a*l. L'ajustement ne présuppose pas dc=4 : c, dc et a sont ajustés sur TRAIN uniquement, dans des bornes déclarées. La première mesure u0 est une ancre ; son erreur de mesure n'est pas modélisée. Le modèle suppose un flux scalaire de même interaction (pas plusieurs couplages ou changements de mécanisme non observables).

Le fichier example_flow_calibration.json illustre le schéma tlog-flow-calibration-v1 sur un témoin **synthétique uniquement logiciel**.

    python TLog_V3_3_0_Universel_Candidate.py --calibrate-flow --input example_flow_calibration.json --output flow_result.json

Contrat obligatoire : axis_kind=length_ratio, axis_unit=dimensionless, coupling_unit, coupling_source, measurement_representation=raw_positive_coupling, geometry_source, geometry_independent=true, interaction, split_provenance. Déclarer les bornes c,dc,a (c strictement positif), max_condition, max_holdout_group_log_mae, max_holdout_D_mae, min_holdout_inverse_coverage.

- train : au moins 3 niveaux externes D (dimension sans unité), au moins deux groupes par niveau. Chaque groupe a un identifiant unique, un D déclaré et des tableaux b,u de même taille (≥4 points), b part de 1 et augmente strictement, u positif et résolu. Une courbe constante/non résolue est refusée.
- holdout : au moins trois nouveaux groupes, au moins deux niveaux D, distincts de toutes les acquisitions TRAIN. Figer les sorties TRAIN ; le HOLDOUT ne les réajuste pas. Vérifier le rang du Jacobien normalisé, son conditionnement, les bornes actives, les erreurs prédictives indépendantes et la couverture d'inversion. Les limites sont déclarées par l'utilisateur avant le test, pas sélectionnées a posteriori.
- targets (optionnel) : nouvel identifiant, b,u, d_geometry et geometry_estimand/geometry_source, c'est-à-dire une mesure géométrique indépendamment déclarée ; elle n'entre pas dans le calcul inverse D_dyn. Aucune cible n'est admise si HOLDOUT échoue. Les valeurs u0, b et D inverse hors support ou en bord sont refusées, pas tronquées.
- La valeur dc ajustée, D_declared, D_dyn et d_geometry demeurent distinctes. Une source commune des deux mesures est signalée ; l'indépendance est déclarative, jamais certifiée automatiquement. Les diagnostics d'incertitude ne sont pas calibrés par ce logiciel.

La route ne certifie pas un régime, la dimension physique, une universalité de dc, une causalité ou l'indépendance statistique. Elle n'injecte pas automatiquement la calibration dans T_log. Les formules, classes et valeurs des voies natives historiques et de F3 demeurent intactes.

## 3. Sécurité et portabilité

Les nouvelles routes produisent du JSON strict sur stdout, des erreurs de paramètres sur stderr, et refusent d'écraser une sortie existante, le fichier source ou une entrée (liens et alias inclus). Choisir un nouveau nom de sortie ; la publication atomique exclusive demande un système de fichiers qui accepte les liens physiques. En cas de refus, utiliser stdout et sauvegarder explicitement dans un nouveau fichier. Aucune installation ni exécution distante intégrée.

Le candidat ne prétend pas une validation matérielle Windows/macOS/AMD ; la validation actuelle a lieu sous Linux x86-64. Les limites de calcul (max 100 000 slots, budgets causaux, batterie ≤4096 points, nulls explicites limités, groupes de calibration bornés) évitent un traitement imprudent. Les sorties peuvent être volumineuses.

## 4. Architecture du fichier unique

Les marqueurs BEGIN/END TLOG et les sceaux par section permettent une revue ciblée. Les sections historiques sont conservées dans leurs familles logiques.

| Sections | Rôle |
|---|---|
| 01 | Théorie originale, formules, contrats |
| 02,02A | Numérique, ingestion et qualification des observations |
| 03 | Registre 29 estimateurs |
| 04 | Références nulles, incertitude |
| 05–06 | Triangulation et axes natifs |
| 07A,08 | Outils et tests logiciels historiques |
| 09 | Voie F3 statique |
| 10 | Interface et information des capacités |
| 11–13 | Multi-axes, loupe et périodicité |
| 14–20 | Contrats, métrologie, prospective, nuages non ordonnés |
| 21 | Décomposition contrôlée brut/tendance/résidu et CLI |
| 22 | Calibration scalaire conditionnelle et CLI |
| 23 | Une seule table statique des routes et auto-tests |

Les anciens enregistrements dispersés sont retirés et les fonctions sont référencées une seule fois dans les tables de la dernière section. Aucun code source historique n'est chargé, aucun wrapper dynamique ne remplace les fonctions scientifiques. Les fichiers de génération dans l'archive de recherche sont des preuves de construction, pas des dépendances de l'outil.
