# S125-D — Réponse réelle à une commande de charge dans une soufflerie instrumentée

**Conclusion : 1/4 contraste local franchit sa porte, 0 porte conjointe ; l'observation directe de pression reste meilleure que toutes les variantes apprises.** Le résultat explique en partie pourquoi une mesure classique de retour vers un plateau peut surpasser une batterie générale. Il ne modifie pas V3.6.2, les 29 estimateurs ni la référence 4.

## Source primaire, licence et qualification

Juan L. Gamella, Jonas Peters, Peter Bühlmann, *Causal chambers as a real-world physical testbed for AI methodology*, Nature Machine Intelligence (2025), [DOI 10.1038/s42256-024-00964-x](https://doi.org/10.1038/s42256-024-00964-x). Jeu [wt_changepoints_v1](https://github.com/juangamella/causal-chamber/tree/main/datasets/wt_changepoints_v1), release du 15 avril 2024, licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Le lien original de téléchargement et le MD5 annoncé sont consignés dans `source_metadata.json`; source effectivement téléchargée MD5 7e9f26d192674f2aaa6481f4415007eb, SHA-256 a247ecd867aadb99f524f4cfcb22ded28e550b069ffd10f4df477c036e8a3979. Les dix CSV sont vérifiés par SHA-256 dans les résultats. Aucun CSV brut ou identifiant individuel ne se trouve dans les archives publique ou privée.

Les auteurs réalisent des interventions de charge du ventilateur d'entrée à intervalles et niveaux aléatoires (niveaux prévus 0,01, 0,1, 0,2 et 0,5), sur dix enregistrements de graines distinctes. Ils maintiennent les autres actionneurs et paramètres constants, ce que le contrôle retrouve pour 19 commandes par fichier. Les mesures upwind et downwind sont effectuées par deux baromètres physiquement distincts ; un tachymètre mesure la vitesse du ventilateur. La charge commandée et le drapeau d'intervention proviennent du protocole d'actionnement, distinct des mesures de pression. Les dispositifs, la chambre et le système de mesure sont communs aux essais : **90 changements ne sont pas 90 unités physiques ou statistiques indépendantes**, et aucun deuxième site/cohorte n'est disponible. L'unité de regroupement et de validation est l'enregistrement (10). La randomisation des commandes n'établit pas à elle seule l'indépendance des erreurs entre capteurs ni une causalité identifiée pour les estimateurs.

Les 20 297 instants réels et 90 changements de charge (9 par enregistrement, le premier niveau étant l'initialisation non retenue) sont retrouvés. Le champ horodatage du source est documenté comme Unix, mais son origine absolue n'est pas vérifiée et ses valeurs de cet export ne sont pas utilisées pour établir une date civile. Les différences temporelles et les drapeaux de changement suffisent pour définir un axe chronologique relatif. La fréquence nominale est d'environ 7 Hz ; médiane observée ~0,15155 s entre mesures. On ne remplace pas cette cadence réelle par une grille interpolée. L'unité absolue de pression n'a pas été recalibrée de façon indépendante ; les erreurs sont exprimées en unités numériques de pression du CSV d'origine, sans conversion.

## Protocole gelé

Avant téléchargement des signaux, séparation par enregistrement : graines 0–5 DEV, 6–9 HELD. Pas de tuning/réglage sur HELD. Définition de l'événement : changement de charge effectivement enregistré et drapeau d'intervention correspondant, 16 observations préalables de niveau constant, 100 observations postérieures de niveau constant, compteurs consécutifs, temps strictement croissant, aucune lacune temporelle supérieure à trois fois la médiane interne, signal fini. Pas d'imputation d'onde. 89/90 événements qualifiés par cette porte : 53 sur 6 enregistrements DEV et 36 sur 4 HELD. Un événement DEV est refusé pour lacune temporelle (graine 5, indice 1123). Aucun refus HELD.

**Cible :** différence entre la moyenne des huit observations de pression downwind aux indices post-événement [92,100) et la moyenne des 16 observations pré-événement. C'est un décalage de lecture tardive, pas un véritable équilibre thermodynamique ni un temps de récupération causal certifié. Les entrées utilisent exclusivement les fenêtres de 48 ou 80 points (durées médianes 7,12 et 11,97 s entre premier et dernier point). L'évaluation est toujours postérieure, sans accès au futur de cette lecture. L'issue de pression est distincte des capteurs externes dans le scénario EXTERNAL ; dans le scénario ALL, l'historique du capteur cible est disponible. **La persistance de la pression est donc un comparateur direct particulièrement fort et légitime**, car elle prédit une mesure future du même capteur.

Comparateurs prédéfinis :

- PERSIST : moyenne des huit dernières observations autorisées du capteur cible, moins son niveau pré-événement.
- LOAD_DEV_MEAN : réponse moyenne observée en DEV pour le couple ancienne/nouvelle charge, avec fallback de moyenne DEV.
- BASE_EXTERNAL : charge ancienne, nouvelle et différence ; caractéristiques classiques des séries upwind et vitesse du fan : dispersion, autocorrélation de rang 1, pente, déplacement moyen/précoce/tardif, EMA, ajustement de pente de décroissance exponentielle vers un niveau estimé sur les huit derniers points autorisés. Ce sont des descripteurs CSD/relaxation, **pas** des signatures spécifiques de criticité.
- BASE_ALL : même ensemble incluant l'historique pression downwind.
- F3_EXTERNAL/F3_ALL : caractéristiques classiques identiques + 29 entrées F3 par canal (sans mélange ou moyenne inter-estimateurs, statut/catégorie et non-estimabilité préservés). Mesures sur séquence d'indices, ordre physique non certifié en raison de la grille temporelle non uniforme ; aucun taux d'évolution par seconde n'est revendiqué via F3.

Ridge alpha=10 et ExtraTrees 160 arbres, feuilles min. 4, graine 1250421, fixes. Préparation des matrices uniquement sur DEV : catégories et échelles d'entraînement ; médiane DEV uniquement pour valeur de caractéristique manquante, avec masque de disponibilité explicite. Cette opération prédictive ne modifie pas les 29 valeurs originelles et n'impute aucun échantillon temporel. Colonnes sous résolution numérique non standardisées artificiellement.

Porte principale : sur les quatre enregistrements HELD et ≥3 événements chacun, F3_ALL doit réduire d'au moins 10 % la MAE macro par rapport à BASE_ALL, gagner ≥3/4 groupes, aux deux horizons et pour les deux modèles. Ce test interne de valeur ajoutée ne dispense pas de battre PERSIST. Quatre enregistrements réservés ne suffisent pas à une inférence générale ; aucune p-valeur n'est construite à partir d'événements pseudo-indépendants.

## Résultats HELD (moyenne des MAE de chaque enregistrement)

| Entrées | Modèle | 48 points | 80 points |
|---|---|---:|---:|
| Niveau de charge seul | Moyenne DEV | 1,0526 | 1,0526 |
| **Pression directe** | **PERSIST** | **0,3882** | **0,2317** |
| BASE_EXTERNAL | Ridge | 0,5931 | 0,4392 |
| F3_EXTERNAL | Ridge | 1,0150 | 0,6401 |
| BASE_EXTERNAL | ExtraTrees | 0,6323 | 0,5030 |
| F3_EXTERNAL | ExtraTrees | 0,7561 | 0,4703 |
| BASE_ALL | Ridge | 0,7566 | 0,3851 |
| F3_ALL | Ridge | 0,9451 | 0,5642 |
| BASE_ALL | ExtraTrees | 0,6306 | 0,4749 |
| F3_ALL | ExtraTrees | 0,7642 | 0,4178 |

F3_ALL ExtraTrees à 80 points améliore son comparateur immédiat de 12,04 % (4/4 enregistrements). Les trois autres contrastes principaux échouent ; la porte conjointe reste fermée. Même cette amélioration locale ne bat pas la persistance directe, qui est ici le meilleur comparateur des méthodes testées aux deux horizons.

## Pourquoi ? Diagnostic descriptif

Sur les 36 événements HELD, l'écart absolu moyen entre le déplacement des quatre derniers points d'une fenêtre et l'issue tardive est de 4,0004, 1,5524, 0,3934 et 0,2213 aux fenêtres de 4, 16, 48 et 80 points respectivement. Ce calcul descriptif emploie quatre points (et non les huit points de PERSIST) et une moyenne d'événements (et non l'inférence macro par enregistrement). Une observation plus longue suit directement la stabilisation approximative du capteur ; les descripteurs géométriques ne créent pas de nouvelle mesure physique et peuvent être redondants avec le capteur et la commande déjà acquis.

L'autre limite est la qualification des fenêtres et la complexité statistique. Sur 3 132 slots F3 HELD à 48 points, 727 sont non estimables (23,2 %) ; à 80 points, 336/3132 (10,7 %). Les champs restent séparés, l'augmentation d'information disponible ne démontre pas leur valeur ajoutée. Le modèle F3_ALL dispose de 426 puis 440 colonnes après encodage et masques, mais seulement 53 événements DEV issus de six enregistrements, contre 72 colonnes classiques. Ces conditions sont compatibles avec de la variance d'estimation et de la redondance, mais ne démontrent pas leur contribution causale unique à l'erreur.

Le système subit une variation de commande avec un régime forcé stable approximatif ; aucun point critique connu, bifurcation, état intrinsèque CSD, ni référence dimensionnelle n'est manipulé ou mesuré. Autocorrélation et variance peuvent caractériser la relaxation sans signifier ralentissement critique. Pas de reconstruction de temps à partir de données transversales, ni extrapolation clinique.

## Audit et reproduction

534 batteries F3 (89 événements × 2 horizons × 3 canaux), 15 486 slots typés, 720 prédictions HELD et 34 314 assertions indépendantes d'audit des données sources, intervalles, estimands, coûts temporels et scores. Aucun résultat individuel tiers ou waveform n'est redistribué. Les preuves détaillées dérivées non brutes demeurent dans le ZIP privé. Les sorties générées et leur rejeu sont vérifiés à l'octet près dans le même environnement logiciel.

```sh
python fetch_source.py DATA.zip
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --source DATA.zip --core /chemin/TLog_V3_6_2_Universel_Candidate.py --output results.json --detailed detailed.json
python audit.py --data DATA.zip --result results.json --detailed detailed.json --output audit.json
```

Le moteur est gelé au SHA-256 c30565f7d5cb82f1a817515dc27622dd445f26491299b9ece0d95ccf084ac259. La licence du jeu autorise l'usage avec attribution, mais ici le fichier original reste hors livrable public et privé. L'analyse est un test local et reproduisible des limites du pipeline, non une validation générale de TLog.
