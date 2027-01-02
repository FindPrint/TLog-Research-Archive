# S127-C — Acquisition inverse : minimiser l'ambiguïté n'est pas préserver un témoin exact

## Verdict

**Deux des trois portes comparatives positives : MC8 et un plan fixe principal font mieux que le minimax exact de l'ambiguïté supérieure U, dans ce catalogue simulé.** Le plan fixe principal fait même mieux que MC8. Le résultat apporte une explication précise d'un échec de planification : une acquisition peut éliminer des hypothèses tout en perdant le témoin exact nécessaire à l'attribution. Il ne valide ni une politique Monte-Carlo universelle, ni une causalité physique, ni la référence 4.

## 1. Cadre et qualification

48 groupes distincts (12 DEV, 24 HELD, 12 STRESS), 50 mondes chacun : 2 400 mondes synthétiques. 25 mécanismes (a,b), cinq valeurs possibles par coefficient, avec deux gains instrumentaux g. SCM additif Z=aX+bY+E. En choisissant E=Z_observé/g−aX−bY, les observations reçues sont exactement compatibles avec chacun des mécanismes. Cela autorise la dépendance entre exogènes ; ce n'est pas une équivalence dans une famille imposant leur indépendance. L'audit vérifie cette construction par arithmétique rationnelle indépendante sur 1 350 cas et les contrastes d'intervention sur 2 700 cas.

Sous intervention chirurgicale randomisée ±1 sur X seul, réponse conditionnelle g a ; sur Y seul, g b. L'instrument auxiliaire est supposé qualifié à gain unité, donc observe a ou b ; un standard indépendant mesure g. Bruits bornés tirés indépendamment pour chaque monde, acquisition et chacune des huit paires contrôle/intervention. La mesure passive O a même distribution et centre identique dans tous les mondes, sans contraste d'intervention. La graine du planificateur est commune aux mondes appariés dans un groupe et ne dépend jamais de l'état latent. Les coûts sont 8 couples par acquisition, 3 acquisitions=24 couples ; prix d'activation physique, qualification, contraintes et délais non inclus. OBS_ONLY répète trois lectures passives indépendantes au même coût. Le calcul simule ces interventions, pas un système physique réellement manipulé.

Trois ensembles séparés :
- **L (S120)** : identités dont les prédictions sont toutes des rectangles exacts et dont les intersections avec les intervalles observés sont non vides. C'est un témoin d'intersection sous faisabilité cartésienne déclarée, pas une assertion de contenance ;
- **E** : ensemble compatible exact du catalogue (oracle du banc) ;
- **U** : identités non exclues par les rectangles exacts, enveloppes externes valides ou prédictions manquantes. Un support inconnu ne signifie pas une réfutation.

L ⊆ E ⊆ U sous les hypothèses. Une attribution conditionnelle d'étiquette est possible lorsque L n'est pas vide et la projection de U sur (a,b) est une singleton. Une étiquette unique n'est pas nécessairement un état unique car g peut rester ambigu.

**Distinction de S127-E :** L n'est pas l'ensemble robust_contained_ids. La contenance exige que la boîte d'observation soit entièrement contenue dans la prédiction ; L exige seulement une intersection exacte et la faisabilité jointe déclarée. Notre critère ne garantit donc pas la compatibilité pour toutes valeurs possibles de l'observation. Il n'est valable que dans le modèle/catalogue déclaré, avec ses garanties. Le terme « témoin exact » ci-dessous désigne L au sens intersection. Aucune borne n'est prétendue physiquement validée.

## 2. Résultats au budget égal

Nombre d'étiquettes uniques correctes avec témoin L, 300 mondes appariés (six groupes) pour chaque contexte HELD :

| Politique | Nominal | Auxiliaire bruité | Enveloppes externes | Supports manquants | Total / 1200 |
|---|---:|---:|---:|---:|---:|
| EXACT minimax de U | 300 | 300 | 108 | 0 | 708 |
| MC8, vérification exacte | 300 | 294 | 126 | 110 | 830 |
| MC_PRIOR8 | 300 | 300 | 133 | 109 | 842 |
| MC_ROW_DUP8 | 300 | 295 | 125 | 105 | 825 |
| FIX_MAIN | 300 | 300 | 150 | 150 | 900 |
| FIX_AUX | 300 | 0 | 108 | 0 | 408 |
| RANDOM | 156 | 52 | 91 | 0 | 299 |
| OBS_ONLY | 0 | 0 | 0 | 0 | 0 |

Toutes les vérités sont conservées, aucune fausse unicité, sous les garanties qualifiées des 1 200 mondes HELD et toutes les politiques complètes. Le nul (a=b=0) est conservé ; aucune p-valeur ni inférence de causalité empirique n'est prétendue. OBS_ONLY laisse 25 étiquettes possibles dans tous les cas.

Portes pré-gelées, gain en fréquence de correcte unicité sur EXACT, bootstrap par groupes, intervalles percentiles Bonferroni nominaux pour trois tests :

- MC8 : +10,17 points, IC [1,996 ; 19,945], passe.
- FIX_MAIN : +16,00 points, IC [5,917 ; 25,833], passe.
- FIX_AUX : −25,00 points, IC [−45,833 ; −8,333], échoue.

Les 24 groupes sont l'unité de rééchantillonnage, pas les 1 200 mondes apparentés. Ce résultat porte sur le comparateur EXACT qui optimise le **pire nombre d'étiquettes de U**. Il ne montre pas que le calcul exact est moins correct ou intrinsèquement moins bon que MC, ni que les intervalles bootstrap ont une couverture universelle. Une politique fixe, déjà pré-déclarée, bat les deux ici.

### Pourquoi cette différence ?

Sous enveloppes externes, EXACT laisse U unique en étiquette sur 300/300 cas, mais L est vide dans 192/300, donc 108 certificats conditionnels. MC8 donne 126 et fixe principal 150. Avec prédictions manquantes, EXACT 0, MC8 110, fixe principal 150. Minimiser U n'optimise pas le maintien d'un témoin exact : des mesures dont la prévision est seulement externe ou inconnue peuvent laisser une forte incertitude d'applicabilité malgré un U étroit.

Le stress secondaire exploratoire teste une règle exacte conservant le même critère minimax de U, mais en cas d'égalité privilégie le nombre d'étiquettes de L potentiellement testables exactement. Outer passe de 108 à 150/300, missing reste 0/300. Cela confirme la pertinence du témoin sans prétendre résoudre son optimisation générale : la quantité privilégiée n'est qu'un potentiel, pas une garantie de future intersection. Portes primaires inchangées.

## 3. Priors, duplications et coût de planification

Multiplier les identités de même état et même étiquette ne doit pas changer la projection en étiquettes ni le minimax exact sur cette projection. Cette invariance a été vérifiée à chaque décision EXACT du banc et contre-auditée sur 396 évaluations représentatives. Les 108 appels représentatifs de l'API finite_inverse_catalog V3.6.3 retrouvent les L/U, les étiquettes conditionnelles, l'invariance sémantique aux duplications et le blocage de l'incomplétude déclarée.

Une distribution MC de lignes peut, elle, dépendre de leur multiplicité. Le stress post-hoc utilise rigoureusement les mêmes tirages uniformes par groupe pour toutes les variantes de pondération, indépendamment de l'état vrai. Dans le contexte missing : MC uniforme 75/300, duplication implicite g1 125/300, prior explicite 70/300 ; 250/300 chemins diffèrent uniquement par duplication, 300/300 par pondération explicite. Ces gains/pertes sont une sensibilité à une convention d'échantillonnage, pas une probabilité d'un état vrai. Dans les contextes nominal et auxiliaire bruité, les trois variantes trouvent 300/300 malgré certains chemins différents. Aucun posterior appris.

Coût de planification réel observé sur l'exécuteur de ce banc, médiane des 1 200 mondes HELD :
- Exact : 0,678 ms, moyenne 386,38 évaluations de lignes d'intervalles.
- MC8 : 0,302 ms, 120 évaluations de lignes, 24 tirages.
- Fixe principal : 0,0033 ms, aucune recherche d'action.

Les temps de mise à jour sont mesurés séparément ; les timings varient par exécution/hôte et la qualification externe est hors coût. Ce résultat local n'est pas une garantie de vitesse universelle. Le rejeu scientifique exclut les durées non déterministes.

## 4. Adversaires : déclaration fausse et catalogue incomplet

Gain principal cachément inversé : EXACT et fixe auxiliaire obtiennent 200/200 uniques correctes parce que les actions auxiliaires restent valides dans ce stress particulier, non parce qu'ils détectent l'inversion. FIX_MAIN produit 192/200 fausses unicités, MC8 40/200, MC_ROW_DUP8 120/200. Changer l'acquisition ou le prior peut ainsi modifier radicalement une fausse certification sous des déclarations erronées. Le vrai gain3 hors catalogue entraîne 200/200 ensembles vides pour EXACT et les méthodes comprenant CAL ; aucun état vrai n'existe dans le catalogue déclaré. Une étiquette qui resterait correcte par coïncidence ne restituerait pas le gain absent. Invalidité déclarée : 200/200 refusés sans acquisition par politique.

Catalogue incomplet, g2 supprimé, observations XM,YM et O (sans standard CAL) :
- 48/300 fausses unicités et 96/300 ensembles vides dans chacun des quatre contextes qualifiés, soit 192 fausses unicités au total, si l'on ignore l'incomplétude.
- 1 200/1 200 bloqués si cette incomplétude est déclarée.
- 1 200/1 200 conservent OTHER comme hypothèse inconnue si on l'ajoute explicitement, ce qui empêche une attribution unique.

L'impossibilité d'identifier certains mondes n'est pas un échec des estimateurs, mais un manque d'acquisition, de support ou de modèle. Le C7 nul, le C8 observabilité, le C9 métrologie et le C10 acquisition restent des rôles candidats. La prochaine vraie question est de planifier conjointement la réduction de U, la qualification/refinement de L, le coût externe et le risque d'omission du catalogue, avec contrôles réels indépendants adaptés. Aucun changement de monolithe, aucun seuil 4 affirmé.

## 5. Rejeu

    python run.py --core /chemin/TLog_V3_6_3_Universel_Candidate.py --output results_rejeu.json --timings timing_rejeu.json
    cmp results.json results_rejeu.json
    python analyze.py --results results_rejeu.json --timings timing_rejeu.json --summary summary_rejeu.json --timing-summary timing_summary_rejeu.json
    cmp summary.json summary_rejeu.json
    python audit.py --core /chemin/TLog_V3_6_3_Universel_Candidate.py --results results_rejeu.json --summary summary_rejeu.json --output audit_rejeu.json
    cmp audit.json audit_rejeu.json
    python stress_witness.py --results results_rejeu.json --output stress_witness_rejeu.json
    python stress_weight.py --results results_rejeu.json --output stress_weight_rejeu.json
    python plot.py --summary summary.json --timing timing_summary.json --directory .

347 038 assertions d'audit, dont 108 appels représentatifs à la V3.6.3. Tous les résultats scientifiques, y compris les stress secondaires, sont archivés avec graines, protocole, scripts et empreintes. Les timings bruts et de rejeu, non reproductibles à l'octet, sont en sauvegarde privée ; le résumé de timing primaire est public. Aucune donnée réelle ou individuelle.
