# S128-C — Planifier l'acquisition sans confondre intersection et contenance

## Verdict

**0/4 portes positives : la planification conjointe ne surpasse pas le minimax U dans cette nouvelle expérience.** Exact U, exact joint et MC8 joint atteignent chacun 1 134/1 296 étiquettes correctes uniques avec un témoin de contenance. Le progrès est de distinguer les objectifs U, L et K, la calibration statistique, et les erreurs d'acquisition. La V3.6.4 demeure inchangée. Aucune causalité physique ni référence 4 démontrée.

## 1. Nouveau scénario conditionnel

48 groupes indépendants : 12 CAL, 24 HELD (6 groupes par contexte), 12 STRESS. 54 mondes par groupe, **2 592 mondes**, 27 labels (a,b,h), deux gains instrumentaux g. SCM déclaré T=aX+bY+hXY+E. Avec résidus exogènes dépendants, E=Z_observé/g−aX−bY−hXY, les mêmes observations sont compatibles avec tous les états. Cette propriété ne s'étend pas automatiquement à une famille qui impose l'indépendance des exogènes.

Interventions chirurgicales simulées ±1 sur X ou Y, autre variable fixée à zéro, contrastes appariés ; interaction h mesurée par un contraste factoriel de quatre conditions. Gain principal mesure g a/g b/g h, auxiliaire supposé qualifié a/b/h, CAL standard indépendant mesure g. O est seulement une lecture passive sans information causale. STAT est un contraste conjoint distinct, fourni par une enveloppe statistique calibrée, non utilisable comme boîte déterministe. Les erreurs de modèle par coordonnée sont explicitement cartésiennes (nuisance η dans une boîte), non une loi de couplages physiques partagés ; bruits de lecture tirés indépendamment, ordre d'intervention randomisé. Ces déclarations synthétiques ne sont pas une vérification indépendante du monde réel.

Quatre acquisitions distinctes, **32 lectures** (4 paires par action principale/auxiliaire/CAL/STAT/O; 2 contrastes factoriels de 4 lectures pour H). Ce budget compte uniquement les lectures scalaires, pas le coût de mise en place des interventions/actuateurs, qualification ou durée réelle. OBS_ONLY répète quatre lectures-passives appariées et coûte également 32 lectures. Une graine commune par groupe et quatre rangs d'acquisition, indépendants de l'index de monde latent, fixe les tirages MC, random et pondérations. Les données non acquises sont simulées pour évaluer les politiques, pas transmises à celles-ci.

## 2. Les trois ensembles qualifiés distincts

- U : hypothèses non exclues par une boîte exacte ou une enveloppe externe déclarée ; les prédictions inconnues ne sont pas exclues.
- L : témoins avec intersections sur toutes coordonnées exactement déclarées. C'est la notion S120 de témoin compatible sous hypothèse cartésienne, pas contenance.
- K : sous-ensemble de L où **toute la boîte instrumentale observée est contenue dans la boîte modèle exacte**, sans simple enveloppe externe/statistique.
- E : oracle d'intersection de rectangles exacts pour les états connus ; ne contraint pas sur STAT dont aucune boîte déterministe n'est déclarée. Lors d'une classe OTHER inconnue, E ne prétend pas énumérer cet inconnu.

K ⊆ L ⊆ E ⊆ U sous les déclarations. La projection de U doit être une étiquette unique, avec L non vide (attribution conditionnelle d'intersection) ou K non vide (attribution conditionnelle de contenance, critère principal). Une étiquette peut être identifiée sans état de gain unique. Même K n'est ni vérification indépendante de la fidélité des boîtes ni certification physique. Une incomplétude déclarée bloque toute attribution ; le noyau strict retient les ensembles compatibles mais refuse les témoins de contenance qualifiés sous cette déclaration bloquée.

## 3. Comparaison des politiques

EXACT_U minimise la pire cardinalité des labels U. JOINT_EXACT ajoute à cette quantité 4×fraction de scénarios sans L +4×fraction sans K, sur trois points intérieurs* du domaine de prévision et les états canoniques de U. Ces points et pondérations sont fixés avant calcul, pas des probabilités d'états. (*milieu et ± moitié de la demi-largeur augmentée par l'erreur instrumentale.) Un support inconnu contribue à la pénalité, sans consulter de prédiction cachée. MC8_JOINT approxime le même score avec huit tirages à chaque décision, mais **actualise toujours le catalogue complet**. Les variantes poids explicites et poids de duplication partagent les mêmes uniformes. Les politiques fixes/random ne calculent pas le score.

Nombre d'étiquettes correctes K+U singleton sur 324 mondes appariés par contexte :

| Politique | Nominal | Aux. bruité | Externe | Manquant | Total /1296 |
|---|---:|---:|---:|---:|---:|
| EXACT_U | 324 | 324 | 324 | 162 | 1134 |
| JOINT_EXACT | 324 | 324 | 324 | 162 | 1134 |
| MC8_JOINT | 324 | 324 | 324 | 162 | 1134 |
| MC_PRIOR8 | 324 | 324 | 324 | 87 | 1059 |
| MC_DUP8 | 324 | 324 | 324 | 144 | 1116 |
| FIX_MAIN | 324 | 324 | 162 | 162 | 972 |
| FIX_AUX | 324 | 0 | 324 | 0 | 648 |
| RANDOM | 54 | 0 | 63 | 0 | 117 |
| OBS_ONLY | 0 | 0 | 0 | 0 | 0 |

Les **1 296 vérités sont toutes retenues, aucune fausse attribution, pour toutes les méthodes qualifiées**. Portes pré-gelées sur les 24 groupes : JOINT_EXACT et MC8_JOINT ont gain 0 avec IC [0,0]; FIX_MAIN −12,5 points IC [−25, −2,08], FIX_AUX −37,5 points IC [−58,33, −18,75]. Aucun gain positif démontré. Bootstrap percentile groupé, Bonferroni quatre contrastes d'intérêt, intervalles nominaux conditionnels.

**Pourquoi ?** En nominal et sous enveloppes externes des capteurs principaux, EXACT_U sélectionne CAL + trois auxiliaires, tous qualifiés ; en contexte auxiliaire bruité il sélectionne CAL + trois principaux. Dans missing, joint et MC conservent davantage de témoins K (K vide 144/324 contre 162/324 pour exact U), et MC réduit la moyenne d'étiquettes U de 11 à 9,56 (joint 10,0), mais 162/324 étiquettes uniques correctes restent le plafond observé pour les trois : préserver davantage K sans réduire U jusqu'à une seule étiquette ne termine pas l'identification.

Cas décisif : sous bruit auxiliaire large, FIX_AUX obtient **324/324 labels uniques avec L, mais 0/324 avec K**. La demi-largeur instrumentale .35 excède la demi-largeur modèle .30, donc la contenance est impossible même lorsque l'intersection est assurée. Ce n'est ni un changement de mécanisme ni une contradiction à supprimer. C'est une insuffisance de résolution pour l'énoncé plus fort.

Les pondérations MC sont sensibles : en contexte missing, les chemins changent pour 54/324 mondes via duplication et 252/324 via prior, sous uniformes communes ; 144/324 et 87/324 labels K corrects (contre 162/324 uniforme). Le catalogue exact sémantique dédupliqué ne modifie pas sa projection sous duplication de lignes équivalentes. L'effet de prior/multiplicité sur la planification n'est pas une preuve d'un posterior ou d'une fréquence vraie.

## 4. Calibration statistique : ne pas en faire une contenance robuste

STAT utilise 12 groupes CAL, distincts de HELD, score max sur les 54 mondes du groupe de |contraste central mesuré−centre déclaré|, rang 11/12 (alpha=.2, ceil((12+1)*.8)), enveloppe ±0,1674497266. La calibration porte sur le **centre observé**, pas sur l'entière boîte instrumentale, avec échangeabilité des groupes déclarée dans le modèle. Sur HELD : 21/24 groupes couverts simultanément (1 291/1 296 centres), mais seulement 956/1 296 boîtes instrumentales entièrement contenues dans l'enveloppe statistique et 0/24 groupes dont toutes les boîtes le sont. Under hidden_gain/outside_class, où STAT reçoit un décalage caché, 0/8 groupes couverts. Dans les stress d'incomplétude déclarée, 2/4 groupes couverts. Aucune de ces contenances statistiques n'est promue en K. Dans les décisions déterministes, STAT reste inconnu et ne rejette aucun état. Le noyau V3.6.4 distingue effectivement statistical_envelope_contained_ids et robust_contained_ids sur les essais stricts.

## 5. Stress et limites physiques

- Gain principal inversé caché : FIX_MAIN produit 208/216 faux K uniques, MC8 joint 108/216, MC pondérés 36/216, EXACT_U/JOINT_EXACT/fixe auxiliaire 0/216 (choix du capteur auxiliaire valide dans ce scénario particulier, pas détection explicite de l'inversion). Plus de résolution ou de certitude géométrique ne corrige donc pas une déclaration fausse.
- Interaction h=2 hors catalogue dans 72/216 mondes : exact/joint/MC/les fixes refutent ces cas (U vide), les 144 mondes restants inchangés sont qualifiés. Ne pas inférer un nouveau mécanisme physique de la réfutation d'un catalogue.
- Incomplétude déclarée : g2 absent, OTHER à prédictions et label inconnus conservé dans 216/216 mondes. Zéro attribution, même si des rectangles locaux d'états connus sont compatibles. Refus logique obligatoire.
- OBS_ONLY : 27 labels possibles en contexte complet, 28 avec UNKNOWN, jamais d'attribution causale. Cette équivalence dépend de la famille d'exogènes autorisée et ne peut pas être généralisée à un système réel sans intervention et repères indépendants.

C7/C8/C9/C10 restent des rôles de nuls, observabilité, qualification et acquisition candidats. La suite ne devrait pas essayer de sauver MC par un nouveau seuil, mais tester un plan réellement indépendant du catalogue incomplet et mesurer le coût d'obtenir un témoin valide. Pas de modification du noyau, ni de la référence 4.

## 6. Coût et reproductibilité

Sur l'exécuteur, temps médian mesuré pour décisions des 1 296 mondes réservés : EXACT_U 0,919 ms, JOINT_EXACT 2,422 ms, MC8_JOINT 2,036 ms, FIX_MAIN 0,0058 ms, FIX_AUX 0,0053 ms ; temps update séparés. Nombre moyen d'évaluations de lignes 714,64 /719,89/240 pour exact U/joint exact/MC8. Le temps de construction commune des masques (mesuré secondairement, fichier precompute_timing.json) est ~162–209 ms par contexte, réutilisé pour tous les mondes. Les coûts physiques et la qualification instrumentale sont exclus. Aucun coût total universel déduit. Les timings dépendent de l'exécuteur, sont exclus du rejeu scientifique exact.

    python run.py --core /chemin/TLog_V3_6_4_Universel_Candidate.py --output results_rejeu.json --timings timing_rejeu.json
    cmp results.json results_rejeu.json
    python analyze.py --results results_rejeu.json --timing timing_rejeu.json --summary summary_rejeu.json --timing-summary timing_summary_rejeu.json
    cmp summary.json summary_rejeu.json
    python audit.py --core /chemin/TLog_V3_6_4_Universel_Candidate.py --results results_rejeu.json --summary summary_rejeu.json --output audit_rejeu.json
    cmp audit.json audit_rejeu.json
    python plot.py --summary summary.json --timing timing_summary.json --directory .
    python measure_precompute.py --output precompute_timing_rejeu.json

Audit : 503 965 assertions, 98 appels stricts à V3.6.4 (42 cas L/U/K + leurs duplications,14 enveloppes statistiques), 4 374 identités SCM exactes rationnelles. Correction d'une erreur de forme dans la requête audit statistique (méta non imbriquée), sans changer le calcul scientifique ni protocole. Données entièrement synthétiques.
