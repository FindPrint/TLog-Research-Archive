# S33 — Banc natif de contradictions et qualification hors famille

Monolithe gelé V2.5.4: 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67

## Protocole

18 groupes/semences indépendants, quatre familles nouvelles pour ce banc: rotateur forcé, rétroaction stochastique bornée, logistique couplée, mémoire excitable bornée. Six groupes de développement et quatre de calibration des deux premières familles; huit groupes réservés des deux dernières familles. Les quatre mondes appariés de chaque groupe correspondent à absence de changement, changement instrumental, changement physique, les deux; ce ne sont pas des étiquettes de saturation, criticité, divergence ou null. Le seuil physique nominal est t=512, trois fenêtres avant/autour/après. Les mesures A/B/C sont simultanées (A cible, B témoin x indépendant en bruit, C variable complémentaire y). Les supports de 128 ou 192 points, les quantifications, faibles amplitudes, lacunes et bruit additif sont introduits indépendamment des étiquettes par groupe. Chaque modèle utilise les mêmes acquisitions: pré et post sur les trois canaux, ou masque de représentation pour les ablations de flux. Les temps sont des indices discrets; les grilles 128/192 obtenues par arrondi de linspace peuvent être non uniformes; le noyau natif ne reçoit pas la cadence. Aucun flux manquant n’est compacté.

Les paramètres sont gelés dans protocol.json avant le calcul. L’amendement pré-score de l’imputation est conservé; aucun score n’était calculé. Aucune sélection de meilleur modèle de réserve. Comparaisons et intervalles par groupe stratifié sur seulement huit groupes: résultats exploratoires. Seuils de confiance: médiane calibration, jamais réglés sur réserve.

## Comptabilité des calculs

- 342 batteries uniques, 648 références, 9918 champs dont 8993 qualifiés comme points/catégories. Ancres disponibles C1–C4: [326, 326, 326, 105]. Préflight: {'ok': 326, 'non_estimable_gap': 16}.
- 9918 retraits et 9918 ajouts individuels des 29 champs, 5472 combinaisons dont la sélection vide; recalcul des ancres. Les sorties inchangées ne sont pas prises pour un test significatif.
- 1296 orientations contrôle→cible, 828 distinctes, 732 évaluables. Les autres sont explicitement indisponibles. Ce scan n’est pas causal.
- 7776 contrastes orientés des quatre ancres dont 4944 disponibles; 36288 différences mêmes champs entre flux dont 30840 calculables; 20736 résidus de rang de champ/ancre par rapport à la fenêtre pré sur CDF indépendante de réserve, 17792 disponibles.
- F1: {'saturation': 326, 'non_estimable_gap': 16}; F2 panneau cible, 18 uniques et 24 références, verdicts {'pas de plateau': 13, 'indéterminé': 5}, plateaux 5; budgets B=3 explicitement insuffisants pour inférence confirmatoire, stress complet non exécuté. Les quatre tests natifs de bruit par batterie, sous préflight: {'autocorr_lag1': {'computed': 326, 'unavailable': 16}, 'sample_en_vs_perm': {'computed': 326, 'unavailable': 16}, 'spectral_non_flat': {'computed': 326, 'unavailable': 16}, 'time_reversal_asymmetry': {'computed': 326, 'unavailable': 16}}.
- Support par champ via observation_support_metadata du monolithe: valeurs, préflight, cadence, détails déterministes, n_eff individuel et IC par champ restent non estimables. 342 objets. Le registre statique est inclus une seule fois. Les candidats de support ne valent pas des points indépendants.

## Résultats hors famille

| Représentation | Brier moyen/4 | Logloss | Erreurs /32 | Acceptées /32 | Erreurs acceptées | Hors support (num.) |
|---|---:|---:|---:|---:|---:|---:|
| simple | 0.23781 | 2.53824 | 21 | 21 | 13 | 28 |
| historical_duplicate | 0.27576 | 5.45704 | 23 | 24 | 18 | 32 |
| legacy_canonical | 0.28517 | 5.29062 | 21 | 23 | 18 | 32 |
| valid_canonical | 0.26615 | 4.03767 | 20 | 24 | 17 | 32 |
| robust_canonical | 0.35932 | 25.34855 | 23 | 30 | 22 | 32 |
| qualified_duplicate | 0.25940 | 5.54310 | 18 | 26 | 15 | 32 |
| qualified_canonical | 0.26168 | 5.25603 | 19 | 25 | 14 | 32 |
| qualified_canonical_ood_gate | 0.26168 | 5.25603 | 19 | 0 | 0 | 32 |

Sur 795 caractéristiques numériques du modèle qualifié, 705 sont retenues (les masques d’absence sont séparés), 72 manquent de huit valeurs finies ou de quatre groupes. Valeur absolue maximale normalisée (tous tableaux, non exclusivement réserve): legacy doublé 208.11, qualifié 161. L'échelle régularisée est en unités du champ préparé, non une incertitude physique; la marge OOD est descriptive.

Contrastes primaires: {'historical_duplicate': {'CI': [-0.017720694194538852, 0.04483862126147534], 'by_family': {'2': 0.08479551550971406, '3': -0.056650641648838325}, 'gain': 0.01407243693043787, 'pass_gate': False}, 'simple': {'CI': [-0.0976232134130465, 0.0441991799010666], 'by_family': {'2': 0.0897955899196469, '3': -0.13754861708738736}, 'gain': -0.023876513583870232, 'pass_gate': False}}. Porte opérationnelle: False; adoption dans ce banc: False. Aucun changement du monolithe. Les 170 modèles appris sont archivés avec normalisateur, coefficients, supports, seuils, probabilités et décisions; les ablations supplémentaires ne sont pas des tests confirmatoires indépendants.

## Diagnostic a posteriori (sans réajustement)

{'historical_duplicate': {'feature': 'e12/rel/CorrelationD2/post/0', 'group': 330301, 'groups': 3, 'median': -0.026051607168066204, 'raw': 2.9821101491907003, 'raw_sd': 0.02012225665166843, 'rows': 12, 'scale': 0.014467475439270813, 'world': 2, 'z': 208.10679929408076}, 'legacy_canonical': {'feature': 'e12/rel/CorrelationD2/post/0', 'group': 330301, 'groups': 3, 'median': -0.026051607168066204, 'raw': 2.9821101491907003, 'raw_sd': 0.02012225665166843, 'rows': 12, 'scale': 0.014467475439270813, 'world': 2, 'z': 208.10679929408076}, 'qualified_canonical': {'feature': 'e01/rel/LocalPCA/pre/0', 'group': 330302, 'groups': 6, 'median': 0.0, 'raw': -3.0, 'raw_sd': 0.1863389981249825, 'rows': 24, 'scale': 0.01863389981249825, 'world': 0, 'z': -160.9968943799848}, 'robust_canonical': {'feature': 'c2/con/23/post/0', 'group': 330302, 'groups': 0, 'median': 0.0, 'raw': 4.81812824479787, 'raw_sd': 0.0, 'rows': 0, 'scale': 1e-06, 'world': 2, 'z': 4818128.24479787}, 'valid_canonical': {'feature': 'e01/axis/scan/pre/0', 'group': 330303, 'groups': 6, 'median': 3.465881489528, 'raw': 12.376169280366712, 'raw_sd': 0.05711689202734047, 'rows': 24, 'scale': 0.05711689202734047, 'world': 0, 'z': 155.97477459141848}}
La variante robuste sans support a atteint la limite de 2000 itérations (voir logs_score.txt). Elle est conservée mais ne constitue pas une solution convergée. Le plancher numérique seul ne corrige pas l’absence totale de valeurs d’apprentissage. La qualification élimine ce champ, mais des champs suffisamment supportés restent sujets à forte extrapolation; le garde OOD strict s’abstient alors sur toute la réserve.

## Vérification

{'F2_exact': 2, 'axis_exact': 12, 'engine': '631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67', 'full_native_second_run': False, 'generation_byte_exact': ['data.npz', 'groups.json'], 'native_direct_exact': 12, 'score_byte_exact': ['scores.json', 'models.json', 'predictions.json', 'features.npz', 'contradictions.json'], 'support_exact': 12}

## Limites explicites

Le générateur ne prouve pas la nouveauté physique d’une famille; il diffère du banc S32 et le transfert est contrôlé en changeant de famille génératrice. Les valeurs d’ancres sont des signatures dimensionnelles hétérogènes et leurs différences descriptives; les comparaisons raw interflux ne soustraient que le même champ. Les couples i→j et j→i de différence sont exactement redondants; les scans d’effet directionnel ne le sont pas nécessairement. Aucune attribution causale d’une relation de flux, validation indépendante externe ou démonstration universelle. La qualification est un mécanisme expérimental, pas une nouvelle loi. Brier divisé par quatre, logloss multiclasses nats. Les intervalles bootstrap à huit groupes sont trop fragiles pour adoption universelle. F2 exécuté sur panneau seulement. Aucun calcul d’IC individuels non fournis par le noyau. Pas de rejeu exhaustif intégral des batteries: la sélection déterministe et la génération/scoring complets sont distingués.

Certaines innovations latentes et le bruit additif A utilisent des composantes aléatoires communes dans les modèles stochastiques: le bruit B est indépendant des composantes A, sans supposer que A est indépendant de la dynamique latente. Les conditions de développement et de réserve diffèrent volontairement; le mode de nuisance j=4 n'existe que dans la calibration.

Les 342 checkpoints de calcul ont été comparés au fichier natif consolidé, sans perte de contenu, puis les doublons de cache et de rejeu ont été retirés; leurs empreintes figurent dans results/consolidation.json et results/replay_hashes.json. Reproduction: bash reproduce.sh destination_neuve (l'outil gelé doit être au chemin relatif S28/architecture).
