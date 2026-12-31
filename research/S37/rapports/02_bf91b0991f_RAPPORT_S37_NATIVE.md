# S37 — Prédire une erreur de mesure physique après correction directe : banc natif

## Protocole causal apparié et séparation de la référence

20 groupes indépendants : six développement, huit calibration, six réserve sur deux familles non vues. Chaque latent donne neuf mondes appariés : nominal, gain, offset, bruit, quantification, cadence, durée, dérive, gain/offset/bruit/quantification/dérive combinés. L’indicateur cible n’est pas une classe physique supposée mais l’erreur absolue moyenne par rapport au latent réellement généré. La primaire et un proxy imparfait sont observés, pas la vérité. Les perturbations gain, offset, bruit, dérive sont post-événement; la quantification agit sur la série primaire entière. Les sept mondes à budget comparable ont exactement mêmes latents, proxy et timestamps; la variation porte seulement sur la primaire. Les formules gain/offset/dérive/quantification et égalité des supports/proxy ont été auditées.

Les fenêtres pré, autour et post sont gardées. Pré/post : 96 points par flux et phase, intervalle2 durée192, soit 384 lectures dans les sept mondes principaux. Cadence seule intervalle1 n192 à même durée (768 lectures); durée seule256 intervalle2 n128 (512 lectures). Les méthodes ont les mêmes lectures dans un monde, mais pas entre ces deux transferts et les autres. Les sept mondes entraînent et calibrent les modèles; cadence/durée sont évaluées séparément comme transfert de support (sans réajustement). Autour est exploratoire uniquement. Toutes les grilles physiques, résolution des deux capteurs et données brutes sont conservées; le moteur natif observe la séquence d’indices sans interpolation physique.

Décodeur direct ridge alpha10 : deux flux bruts standardisés et intercept ajustés à la vraie quantité latente sur groupes développement seulement, chaque monde/groupe a le même poids. Un décodeur proxy seul distinct et la primaire non corrigée servent de comparateurs physiques. Cibles du développement obtenues via décodeur hors groupe (crossfit à cinq groupes); calibration et réserve utilisent le modèle final à six groupes. Le transfert d’un modèle de correction d’un domaine à un autre peut donc changer sa cible d’erreur. Les sorties du décodeur sont calculées avant extraction des features; les valeurs de référence ne sont lues que pour l’ajustement dev et les cibles physiques. L’erreur des décodeurs est rapportée séparément; toutes les méthodes qui prédisent son incertitude utilisent ensuite **la même correction deux flux**. Les unités sont celles du latent synthétique, pas des unités physiques réelles.

## Qualité de la correction physique directe (MAE sur 42 fenêtres principales)

|Monde|Primaire brute|Proxy calibré seul|Correction deux flux|
|---|---:|---:|---:|
|nominal|0.019934|0.078626|0.063786|
|gain|0.111744|0.078626|0.046708|
|offset|0.329911|0.078626|0.086503|
|noise|0.130060|0.078626|0.071941|
|resolution|0.025670|0.078626|0.063853|
|cadence|0.019561|0.075681|0.061282|
|duration|0.020020|0.076554|0.061835|
|drift|0.187278|0.078626|0.078417|
|combined|0.240492|0.078626|0.065980|

Moyenne des sept mondes : brute 0.149298, proxy 0.078626, correction 0.068170. La correction est véritablement évaluée sur une référence indépendante de la décision. Elle améliore les nuisances fortes mais pénalise le nominal et la quantification seule. Ce gain vient de l’information complémentaire et de la calibration physique, **pas d’un gain attribuable à T_log**.

## Pipeline natif, support et contradictions

640 batteries distinctes / 1080 références; 18560 positions / 17568 champs disponibles; ancres C1–C4 [640, 640, 640, 233]; F1 {'saturation': 640}; F2 B3 sur panneau ciblé 17 uniques/21 références, verdicts {'pas de plateau': 16, 'indéterminé': 1}. Diagnostics {'autocorr_lag1': {'computed': 640}, 'sample_en_vs_perm': {'computed': 636, 'unavailable': 4}, 'spectral_non_flat': {'computed': 640}, 'time_reversal_asymmetry': {'computed': 640}}. 920 axes uniques / 1080 orientations référencées, 920 évaluables. 18560 ajouts et 18560 retraits, 10240 masques. Contrastes signés {'anchor_oriented': {'rows': 12960, 'valid': 8766}, 'field_oriented': {'rows': 30240, 'valid': 28426}}; rangs empiriques 31939/34560. Différences interflux seulement sur un même champ, orientations algébriques conservées mais dédupliquées en modèle principal. Les effets des scans directionnels ne sont pas nécessairement redondants. Les tests de bruit et la qualification native n’établissent pas une vérité physique, les NA restent explicites.

## Estimation d’erreur et calibration de l’intervalle

Réponse supervisée : MAE fenêtre entre correction physique deux flux et latent caché. Comparateurs : médiane dev crossfit, écart direct correction-proxy, simple descripteurs des deux flux et sorties du décodeur, puis simple + TLog natif. Régression log1p(erreur) ridge alpha10, échelle valid-only médiane, dispersion MAD/IQR/.1SD, minimum 8 lignes/3 groupes et plancher numérique, log signé, indicateurs de manque. Tous les nouveaux prédicteurs sont ajustés avant réserve sur les sept mondes développement. Intervalle physique pour la MAE : [max(0,p−q),p+q] avec q issu du maximum d’erreur de prédiction sur les sept mondes de chaque groupe de calibration. m8, α=.20, rang ceil(9*.8)=8. Drapeau hors domaine séparé : maximum |z| qualifié, rang calibré identique; non-OOD ne prouve pas une erreur faible. Intervalle calculé et conservé même OOD. Seule une borne supérieure ≤.20 et non-OOD permet la décision de faible erreur, seuil illustratif. Aucune garantie conformale sous transfert de familles; les mondes appariés d’un groupe ne sont pas indépendants.

|Modèle|MAE prédiction erreur|Couverture intervalle|Largeur moyenne|Groupes tous couverts|OOD|Faible erreur acceptées|Mauvaises parmi acceptées|
|---|---:|---:|---:|---:|---:|---:|---:|
|median_train|0.014856|0.9762|0.080306|0.8333|0|42|0|
|proxy_gap|0.029309|1.0000|0.102011|1.0000|0|42|0|
|simple|0.015174|1.0000|0.070746|1.0000|21|21|0|
|native|0.023126|0.9762|0.082919|0.8333|0|42|0|
|native_duplicate|0.023284|1.0000|0.090031|1.0000|0|42|0|
|flux_c0|0.022615|0.9286|0.083826|0.6667|0|42|0|
|flux_c1|0.018596|0.9762|0.081230|0.8333|0|42|0|

Critères gelés : {'by_family': {'2': -0.006911861062192918, '3': -0.008991595816663084}, 'coverage_pass': False, 'gain': -0.5240316081763795, 'gain_CI': [-0.010633315964179421, -0.00527014091467658], 'gain_abs': -0.007951728439428, 'gain_pass': False, 'risk_pass': True, 'width_pass': False}; adoption = False. Les IC sont rééchantillonnés au niveau de six groupes, stratifiés famille, pas 42 lignes indépendantes. Aucun seuil modifié. Les comparateurs simples sont hypothèses opérationnelles avec référence cachée, pas un modèle universel. Les deux comparateurs directs sans caractéristique n’ont pas de test OOD significatif; leur zéro drapeau indique non-applicabilité. Le seuil .20 ne contient ici aucun cas positif réservé (erreur physique maximale .114752); le zéro erreur de sécurité est non informatif, et ce passage numérique ne justifie aucune adoption. Le natif prédit moins précisément que la médiane simple ou le simple enrichi: le surplus de signatures ne réduit pas l’erreur. Le drapeau natif est absent sur toute la réserve avec seuil |z| beaucoup plus élevé (53.67 contre 12.78 simple), ce qui ne démontre pas une meilleure fiabilité. Les situations de faible erreur restent descriptives, surtout si aucun monde ne dépasse .20. Le bootstrap conditionnel peut être dégénéré avec zéro erreur observée ou peu de groupes, et n’est pas une certification.

## Par nuisance, et transfert de cadence/durée hors calibration principale

|Monde|MAE simple|MAE natif|Couverture simple|Couverture natif|Largeur simple|Largeur natif|
|---|---:|---:|---:|---:|---:|---:|
|nominal|0.015753|0.025475|1.0000|1.0000|0.070786|0.083816|
|gain|0.011281|0.021600|1.0000|1.0000|0.070502|0.077675|
|offset|0.018957|0.028291|1.0000|0.8333|0.070786|0.083816|
|noise|0.015759|0.024363|1.0000|1.0000|0.070786|0.083816|
|resolution|0.014857|0.022651|1.0000|1.0000|0.070786|0.083816|
|cadence|0.013862|0.018742|1.0000|1.0000|0.070786|0.083816|
|duration|0.012048|0.016468|1.0000|1.0000|0.070786|0.083816|
|drift|0.014572|0.018209|1.0000|1.0000|0.070786|0.083816|
|combined|0.015041|0.021292|1.0000|1.0000|0.070786|0.083674|

Audit OOD sur 42 fenêtres principales : simple {'non_ood': {'high_true_error': 0, 'interval_coverage': 1.0, 'mae': 0.013826911900976499, 'n': 21, 'safe_count': 21, 'safe_errors': 0}, 'ood': {'high_true_error': 0, 'interval_coverage': 1.0, 'mae': 0.01652136600958646, 'n': 21, 'safe_count': 0, 'safe_errors': 0}}; natif {'non_ood': {'high_true_error': 0, 'interval_coverage': 0.9761904761904762, 'mae': 0.023125867394709478, 'n': 42, 'safe_count': 42, 'safe_errors': 0}, 'ood': {'high_true_error': 0, 'interval_coverage': None, 'mae': None, 'n': 0, 'safe_count': 0, 'safe_errors': 0}}. Les mondes hors domaine sont conservés dans les scores; ils ne sont pas considérés comme erreurs physiques certaines ni retranchés du bilan. Les deux transferts cadence/durée n’ont pas servi à ajuster les décodeurs, prédicteurs ni seuils, et leur coût diffère des mondes principaux. Les sorties du modèle et le support restent traçables.

153 modèles d’ablation/compare et deux comparateurs directs : 29 ajouts/retraits de champs bruts (effets indirects possibles via ancres), 29 remplacements d’ancres par version sans champ, 29 par version champ isolé, 16 classes masques, blocs et orientations, tests avec duplication inverse et flux descriptifs masqués. La correction de base utilise toujours les deux flux, y compris ablation de flux du prédicteur; il ne s’agit pas d’une acquisition réduite. Aucun classement de méthodes après réserve.

## Reproductibilité et vérification de l’absence de fuite

Reconstruction indépendante des prédictions, q, intervalles et décisions : {'all_pass': True, 'decoder_fit_groups_verified': True, 'max_prediction_error': 0.0, 'models': 155}. Rejeu principal : {'F2_direct': 2, 'axes_direct': 8, 'engine': '631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67', 'full_native_recompute': False, 'generation_byte_exact': {'data.npz': True, 'groups.json': True}, 'held_truth_poison_decoder_invariance': {'decoder_models.json': True, 'decoder_predictions.npz': True}, 'held_truth_poison_features_invariance': {'contrasts.json': True, 'features.npz': True}, 'native_direct': 8, 'score_byte_exact': {'contrasts.json': True, 'decoder_models.json': True, 'decoder_predictions.npz': True, 'features.npz': True, 'models.json': True, 'physical_targets.json': True, 'predictions.json': True, 'scores.json': True}, 'support_direct': 8, 'truth_targets_changed_only_held': True}. L’empoisonnement des références latentes réservées à +1e8 change seulement les cibles réservées, jamais les décodeurs, prédictions de correction, caractéristiques ni les contrastes. Le monolithe reste gelé; aucune modification de théorie, aucun nouveau classificateur causal. Les résultats négatifs sont conservés. Les familles et perturbations synthétiques ne constituent pas une certification de l’incertitude réelle. Le dossier final_results contient les résultats livrés; le journal de reprise identifie leur source.
