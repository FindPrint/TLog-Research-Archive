# S90-A — Anticipation de premières minutes respiratoires annotées positives

**Étude méthodologique physiologique, sans diagnostic, conseil médical ni promesse clinique.**

## Sources et vraie temporalité

Deux corpus PhysioNet indépendamment collectés : UCDDB [10.13026/C26C7D](https://doi.org/10.13026/C26C7D), [source officielle](https://physionet.org/content/ucddb/1.0.0/), et Apnea-ECG [10.13026/C23W2R](https://doi.org/10.13026/C23W2R), [source officielle](https://physionet.org/content/apnea-ecg/1.0.0/), licence ODC Attribution 1.0. Les répertoires officiels et recettes de conversion locale sont détaillés dans SOURCE.md et convert_local.py. Aucun CSV humain, identité, profil ni prédiction individuelle n'est inclus dans les archives de recherche.

UCDDB technologue : début/durée de chaque apnée ou hypopnée, horodatage relatif aligné sur départ EDF modulo minuit. Apnea-ECG : annotations expertes A/N au début de la minute qui suit (inclut hypopnées selon protocole source). On harmonise en minutes positives chevauchant un événement, pas en secondes exactes, sans prétendre aux mêmes critères de scoring. L'avance est une borne de bin, non un instant d'apparition. Les types UCD non apnée/hypopnée ne sont pas assimilés aux événements ciblés. La cible est une nouvelle minute positive dans les 1/3/5 prochaines minutes après une minute négative de référence. Grille prospective toutes les 10 minutes, jamais fenêtre alignée sur futur événement. La qualification prior minute négative dépend d'une annotation expert et n'est donc pas un détecteur autonome en déploiement. Dernier horizon 5min intégralement annoté requis; aucune fuite de futur dans signaux/normalisations.

L'axe est le temps relatif mesuré. Les deux flux sont enveloppes 1s de l'effort respiratoire thoracique et du flux nasal; témoin observationnel SpO2 moyenne de seconde, en %, variant selon contexte physiologique. Il n'existe pas de contrôle interventionnel indépendant ici. Les labels peuvent reposer sur respiration/désaturation futures, pas une causalité prouvée. Le signal respiratoire est résumé par RMS centré dans chaque seconde native; log1p de son rapport à la médiane causale passée; pas d'égalisation d'amplitude instrumentale affirmée. UCD: 8/s dans les headers; Apnea stockage nominal 100/s, acquisition réelle respiration20Hz et saturation1Hz documentée. Le résumé non linéaire 1Hz est un budget présenté comparable, pas une équivalence anti-alias/bande passante/coût brut. Aucun lissage futur. Supports micro/méso/macro 64/128/256 secondes précédant strictement landmark. NaN et saturation hors support technique ou médiane respiratoire non résolue déclenchent abstention.

Comparateurs : prévalence DEV figée, transversal même multiset sans ordre temporel + relation simultanée et témoin, joint-simple, joint-poly interactions usuelles fixées, joint29 deux batteries de 29 champs F3, joint29+contrastes entre champs du même nom sur flux différents (différences standardisées, non grandeur physique commune ni nouvelle information indépendante). Le contrôle C7 de permutation conjointe ne crée aucune chronologie vraie. C8 disponibilité/support, pas un verdict physique. Les H4/H8/familles typed et les 29 champs individuels restent des ablations exploratoires. Aucun recalibrage après HELD.

## Cohortes, refus et couverture

DEV UCD : 8 enregistrements, 331 landmarks, 238 éligibles; 2340 modèles gelés. 14 premiers enregistrements du registre trié ont été retenus avant consultation des résultats réservés, 8 DEV et 6 HELD-A; les 8 Apnea-ECG multi-flux constituent HELD-B indépendante. Les groupes sont des enregistrements, pas une indépendance des sujets démontrée dans les deux bases.

| Cohorte | Enregistrements source | Landmarks grille | Éligibles | Prior minute positive | Suivi non observable |
|---|---:|---:|---:|---:|---:|
| held_a | 6 | 249 | 190 | 57 | 2 |
| held_b | 8 | 393 | 227 | 160 | 6 |

Les événements UCD hors fenêtre et catégories autres que HYP/APNEA restent comptés dans les agrégats; ils ne sont pas des labels apnée/hypopnée. Les différences de score, populations, types de capteurs et résolution inter-domaines sont conservées.

## Résultats HELD, Brier et discrimination

Brier inférieur préférable; AP = précision moyenne pondérée par enregistrement. La prévalence est celle de la cohorte éligible et supports qualifiés (pas taux populationnel). NE = non estimable.

| Cohorte / support / horizon | n / groupes | Événements | Prévalence | Brier prevalence DEV | Transversal | Joint simple | Joint poly | Joint29 | Joint29+contrastes | AP joint29 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| held_a / micro / 1min | 190 / 6 | 15 | 9.21% | 0.0836 | 0.0819 | 0.0871 | 0.0961 | 0.1019 | 0.1013 | 0.1624 |
| held_a / micro / 3min | 190 / 6 | 39 | 22.53% | 0.1748 | 0.1776 | 0.1916 | 0.1761 | 0.2025 | 0.2093 | 0.2864 |
| held_a / micro / 5min | 190 / 6 | 52 | 29.18% | 0.2069 | 0.2094 | 0.2231 | 0.1978 | 0.2469 | 0.2578 | 0.3729 |
| held_a / meso / 1min | 189 / 6 | 15 | 9.22% | 0.0837 | 0.0884 | 0.0991 | 0.0898 | 0.0870 | 0.0900 | 0.2671 |
| held_a / meso / 3min | 189 / 6 | 39 | 22.58% | 0.1751 | 0.1788 | 0.1833 | 0.1797 | 0.1907 | 0.1971 | 0.3788 |
| held_a / meso / 5min | 189 / 6 | 52 | 29.26% | 0.2072 | 0.2142 | 0.2178 | 0.2133 | 0.2506 | 0.2560 | 0.4006 |
| held_a / macro / 1min | 189 / 6 | 15 | 9.22% | 0.0837 | 0.0868 | 0.0882 | 0.0914 | 0.0921 | 0.0934 | 0.2182 |
| held_a / macro / 3min | 189 / 6 | 39 | 22.58% | 0.1751 | 0.1787 | 0.1783 | 0.1699 | 0.1822 | 0.1852 | 0.3601 |
| held_a / macro / 5min | 189 / 6 | 52 | 29.26% | 0.2072 | 0.2291 | 0.2246 | 0.2271 | 0.2579 | 0.2620 | 0.3444 |
| held_b / micro / 1min | 224 / 8 | 5 | 3.01% | 0.0330 | 0.0544 | 0.0589 | 0.0644 | 0.0499 | 0.0510 | 0.2190 |
| held_b / micro / 3min | 224 / 8 | 11 | 14.14% | 0.1260 | 0.1035 | 0.1002 | 0.2414 | 0.2291 | 0.2323 | 0.2653 |
| held_b / micro / 5min | 224 / 8 | 13 | 20.83% | 0.1746 | 0.1695 | 0.2122 | 0.3791 | 0.3815 | 0.3835 | 0.2198 |
| held_b / meso / 1min | 224 / 8 | 5 | 3.01% | 0.0330 | 0.0925 | 0.0830 | 0.0619 | 0.0582 | 0.0601 | 0.1174 |
| held_b / meso / 3min | 224 / 8 | 11 | 14.14% | 0.1260 | 0.1654 | 0.1502 | 0.1989 | 0.2591 | 0.2727 | 0.3543 |
| held_b / meso / 5min | 224 / 8 | 13 | 20.83% | 0.1747 | 0.2693 | 0.2908 | 0.3618 | 0.3651 | 0.3509 | 0.2131 |
| held_b / macro / 1min | 221 / 8 | 5 | 3.03% | 0.0331 | 0.0786 | 0.0764 | 0.0475 | 0.0461 | 0.0477 | 0.0666 |
| held_b / macro / 3min | 221 / 8 | 10 | 13.89% | 0.1246 | 0.0664 | 0.0638 | 0.1651 | 0.1564 | 0.1638 | 0.3133 |
| held_b / macro / 5min | 221 / 8 | 12 | 20.59% | 0.1737 | 0.1824 | 0.2035 | 0.3732 | 0.3587 | 0.3682 | 0.2582 |

## Duels primaires méso h3

| Cohorte | Critère | Gain / valeur | IC95 différence Brier appariée | Porte |
|---|---|---:|---|---|
| held_a | 29_vs_poly | -6.08% | [-0.01791; -0.00449] | FAIL |
| held_a | contrast_vs_29 | -3.39% | [-0.01039; -0.00214] | FAIL |
| held_a | chron_vs_perm | 8.89% | [-0.00401; 0.04350] | FAIL |
| held_a | joint_vs_transversal | -6.62% | [-0.03388; 0.01456] | FAIL |
| held_a | AP | 0.3788 | NE | PASS |
| held_a | FPR | 3.27% | NE | PASS |
| held_a | TPR | 11.86% | NE | FAIL |
| held_a | support | 99.47% | NE | PASS |
| held_a | decision_coverage | 65.85% | NE | PASS |
| **held_a** | **4/9 portes** | | | |
| held_b | 29_vs_poly | -30.25% | [-0.17565; 0.02758] | FAIL |
| held_b | contrast_vs_29 | -5.26% | [-0.03506; 0.00365] | FAIL |
| held_b | chron_vs_perm | -6.06% | [-0.15266; 0.13883] | FAIL |
| held_b | joint_vs_transversal | -56.61% | [-0.14580; -0.04268] | FAIL |
| held_b | AP | 0.3543 | NE | PASS |
| held_b | FPR | 11.68% | NE | FAIL |
| held_b | TPR | 34.64% | NE | FAIL |
| held_b | support | 98.68% | NE | PASS |
| held_b | decision_coverage | 55.86% | NE | FAIL |
| **held_b** | **2/9 portes** | | | |

## Ordre et abstention

| Cohorte / support / horizon | Chron29 vs perm29 gain | FPR | TPR | Couverture décision | Risque conditionnel | Avance médiane borne min (≥5 vraies alertes) |
|---|---:|---:|---:|---:|---:|---:|
| held_a / micro / 1min | -2.14% | 1.60% | 0.00% | 89.71% | 9.46% | NE |
| held_a / micro / 3min | 9.21% | 3.24% | 8.99% | 63.91% | 22.57% | NE |
| held_a / micro / 5min | -3.36% | 3.71% | 12.74% | 45.77% | 26.47% | 1.0000 |
| held_a / meso / 1min | 14.40% | 1.43% | 0.00% | 86.16% | 7.34% | NE |
| held_a / meso / 3min | 8.89% | 3.27% | 11.86% | 65.85% | 21.00% | NE |
| held_a / meso / 5min | -7.86% | 5.28% | 18.55% | 47.68% | 28.84% | 0.5000 |
| held_a / macro / 1min | 9.94% | 1.32% | 6.23% | 88.43% | 8.05% | NE |
| held_a / macro / 3min | 16.60% | 3.52% | 5.75% | 63.63% | 19.67% | NE |
| held_a / macro / 5min | 5.17% | 9.37% | 10.17% | 50.92% | 28.58% | 0.0000 |
| held_b / micro / 1min | 28.10% | 2.01% | 46.11% | 88.77% | 4.02% | NE |
| held_b / micro / 3min | 11.46% | 9.07% | 22.81% | 62.93% | 27.59% | NE |
| held_b / micro / 5min | 2.40% | 32.06% | 6.67% | 48.77% | 55.81% | NE |
| held_b / meso / 1min | 15.95% | 1.89% | 0.00% | 87.06% | 3.46% | NE |
| held_b / meso / 3min | -6.06% | 11.68% | 34.64% | 55.86% | 32.89% | 0.0000 |
| held_b / meso / 5min | -41.00% | 23.07% | 10.17% | 51.47% | 41.74% | NE |
| held_b / macro / 1min | 24.01% | 1.43% | 0.00% | 95.15% | 4.17% | NE |
| held_b / macro / 3min | 14.30% | 3.63% | 16.43% | 84.03% | 15.35% | NE |
| held_b / macro / 5min | -6.94% | 20.33% | 15.42% | 63.99% | 47.40% | 0.0000 |

Le seuil p≥.8 est une règle de recherche, non un seuil clinique; abstention .2<p<.8. Valeurs d'avance supprimées lorsqu'il y a moins de cinq alertes vraies (protection petits effectifs). Le risque décisionnel exclut les supports refusés ; consulter aussi le taux de couverture technique et les compteurs. Les intervalles bootstrap sont appariés uni­quement par enregistrement, petits n, et ne sont pas des intervalles cliniques.

## Ablations exploratoires méso h3

| Cohorte | Famille | Ajouts qui améliorent joint-poly | Retraits qui améliorent joint29 |
|---|---|---:|---:|
| held_a | H4 | 2/4 | 3/4 |
| held_a | H8 | 2/5 | 3/5 |
| held_a | typed | 8/23 | 14/23 |
| held_a | individual | 8/29 | 17/29 |
| held_b | H4 | 1/4 | 3/4 |
| held_b | H8 | 1/5 | 4/5 |
| held_b | typed | 11/23 | 14/23 |
| held_b | individual | 15/29 | 19/29 |

## Limites, interprétation et rejeu

La nouvelle minute positive est définie indépendamment de notre modèle, mais le diagnostic d'apnée et son début exact ne sont pas établis par les sorties. Les signaux physiologiques et les références peuvent être corrélés par la définition des annotations. La cadence des enveloppes, la résolution de labels, les différences d'instruments et de populations peuvent dominer le transfert. La dimension spatiale D et le seuil 4 ne sont pas évalués. Un ordre temporel utile à l'intérieur d'un modèle enrichi ne prouve pas un avantage absolu par rapport au comparateur simple ou transversal. Les résultats négatifs et abstentions sont conservés.

Monolithe V3.3.1 intact SHA-256 d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c; rejeu exact et 9382 assertions (fixture de modification de vérité future sans influence des features, scores recalculés indépendamment). Les deux dépôts source sont sous licence ODC-BY1.0, fichiers raw locaux seulement; les artefacts publics sont agrégés. Coefficients et paramètres DEV agrégés sauvegardés séparément et gelés avant HELD. Rejouer dans le dossier : récupérer les trois manifestes officiels selon SOURCE.md, python download.py, installer wfdb==4.3.0 et dépendances, python run.py freeze, puis après gel python run.py held, python run.py replay, python analyze.py, python audit.py, python report_R1.py. Recette convert_local.py pour CSV d'enveloppes et minute labels strictement locaux et séparés.

Note documentaire : report_R1.py corrige uniquement une parenthèse de fermeture surnuméraire du générateur report.py gelé. Les modèles, critères, scores et audits demeurent inchangés; original conservé (ERRATUM_REPORT_S90_A.md).

Relecture supplémentaire depuis les sources originales : 3 fenêtres UCD et 3 fenêtres Apnea-ECG reproduites exactement, agrégats seuls (source_replay_public.json).
