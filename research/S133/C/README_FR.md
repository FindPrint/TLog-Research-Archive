# S133-C — Retour fini, métrologie, cadence, acquisition et STOP
**Verdict :** l'étalon indépendant résout une partie des ambiguïtés que la répétition du signal ne peut lever. Le choix du moment q et de la cadence détermine aussi les bornes d'erreur. Le plan adaptatif améliore les comparateurs préétablis dans le banc, mais une paire de mesures simple, identifiée après coup, est presque aussi performante à moindre coût. Aucun résultat ne confirme une loi universelle ni un diagnostic de chaos.

## Dispositif
Retour conditionnel P(t)=t^(−p) exp(−λt), 30 états p=1,1.5,2,2.5,3; λ=0 ou1/256; gain log2 g=−.5,0,.5. Pour λ=0, le rapport à deux boîtes dyadiques à grilles relatives identiques vaut exactement z_q=q+1−p+g, même avec nombre fini de points. Le moment q1 est marginal à p=2, non un seuil universel de dimension. Pour λ>0, tous moments asymptotiquement finis; une pente finie n'établit pas le mécanisme. Les lectures de retour sont des valeurs idéales t^(q−p)exp(−λt) dans les boîtes; les erreurs instrumentales sont simulées au niveau du ratio agrégé, non comme huit observations bruitées indépendantes. L'étalon G représente 8 lectures idéales du standard indépendant et une erreur agrégée. Les coûts sont des conventions d'acquisition et n'équivalent pas à un instrument physique, au prix ou au CPU.
72 groupes indépendants DEV8/CAL16/HELD32/STRESS16, 2160 mondes. q0/1/2, T=16/128, 4/8 points par boîte, grille régulière ou irrégulière. Les temps sont perturbés par jitter borné; la borne de dérivée log du retour donne une enveloppe de localisation indépendante, élargie des bornes de mesure et de quantification. Un modèle de nuisance de bloc ±.02 est inscrit dans les boîtes prédictives ±.075001 (outer ±.200001). Les centres, limites et observations sont représentés en micro-ticks entiers pour éviter le défaut de frontière flottante S131.
Questions séparées p, forme (POWER/MARGINAL/CUTOFF selon convention q1), gain, phase, joint. C7 nul/open catalogue, C8 observabilité, C9 résolution/localisation et qualification d'étalon, C10 acquisition et arrêt. Aucun changement des 29 estimateurs/C1–C8 historiques, aucun diagnostic de causalité physique; pas de calcul de dimension fractale sur des boîtes de quatre lectures.

## Alias et compteur de couverture
Sur profils centraux exacts, prendre R0+R1+R2, ou R1+L1+C1 répété, ou R1+L1+I1, laisse 22 profils distincts sur30 (17/30 états dont toutes questions sont identifiables). Cela est dû notamment à l'alias p−g lorsque λ=0. Ajouter G à R1+L1 distingue 30/30 états exacts du catalogue. Cette propriété ne vaut que pour les paramètres discrets déclarés; aucune quantité inconnue continue ou nouvelle loi n'est résolue par décret. 
Pour 13440 paquets de mesures DEV/CAL/HELD, la borne locale annoncée contient toutes les mesures après retrait de la nuisance de bloc (simulé), et la vraie hypothèse n'est jamais exclue sous contrat valide. Sur HELD, 7680 paquets et 32/32 groupes sont couverts. CAL group-max rang16/16 donne 32/32 groupes HELD couverts, seulement 4/16 stress. Le bootstrap groupé ne traite pas les états internes appariés comme indépendants. Une enveloppe statistique n'est pas une contenance K, et les vrais biais peuvent invalider les deux.

## Résultats principaux HELD
Même limite 32 lectures/900 unités acquisition + 1 unité par comparaison candidat-action de planification; arrêts possibles si score≤0. Les politiques fixes exécutent leurs listes déclarées. U compatible, L intersection exacte, K contenance de toute boîte observée dans boîte exacte. Pas de certification si U projeté ambigu, K/L vide ou catalogue ouvert; aucun MC ne prune le catalogue réel.
| Politique | Joint correct/960 | Faux joint | Lectures moy. | Coût total moyen |
|---|---:|---:|---:|---:|
| FIX_CAL R1,L1,G |408|0|24|540|
| FIX_RED R1,L1,C1 |80|0|24|540|
| FIX_Q R0,R1,R2 |96|0|24|540|
| FIX_CUT R1,L1,I1 |80|0|24|540|
| GREEDY |781|0|14.69|592.6|
| MC4 |647|0|15.19|422.6|
| MC8 |721|0|15.94|524.2|
| MC8_FORM |345|0|10.78|378.0|
| OBS_R1 |103|0|8|180|
| RANDOM |260|0|32|695.6|

FIX_CAL–FIX_RED +34.17pp CI98.333% [34.17;34.17] (écart identique dans les groupes stratifiés à cause de la construction et des boîtes), MC8–FIX_CAL +32.60pp [27.71;37.50] ; MC8_FORM–MC8 sur la forme +2.19pp [−7.29;9.90], non confirmé. 2/3 portes. Tous états vrais retenus, zéro faux certificat HELD; l'avantage de MC n'est pas une supériorité sur greedy. MC8–GREEDY joint −6.25pp CI95 non ajusté [−10.94;−1.56]; secondaire descriptif. Question forme MC8_FORM838/960 vs817/960 MC8, mais le joint chute de721 à345 : gains locaux et abstention multicritère, pas un score universel.

### Pourquoi métrologie / acquisition plutôt que nombre de lectures ?
Nominal FIX_CAL/GREEDY/MC8 chacun240/240. Wide : FIX_CAL zéro, adaptatifs237/240; L1 δ=.077654 dépasse rayon .075001 et ne peut donc produire K. R2 δ=.035728 car |q−p|≤1, R1 .061086, R0 .086444; G δ=.008002. L'augmentation n=8 pour F1 réduit δ=.042773, mais coûte plus de lectures. Comparaison q ou cadence conditionnelle à p déclaré dans support. Outer : greedy évite la mesure longue de faible fidélité et certifie 240/240, MC8 180/240, fixe120/240. Missing : le gain G n'est pas toujours qualifié; plusieurs questions restent ambiguës. 
Greedy choisit R2→G dans 208/240 nominal/outer, R2 seul dans 32/240. MC8 alterne R2/C1/I1 et étalon. STOP est effectivement utilisé: greedy958/960 décisions pour score non positif, MC8 830/960 et 130/960 budget insuffisant après réservation; MC4 960/960 nonpositif. Ces arrêts économisent des mesures redondantes, mais la fonction de score est une heuristique de planification dont le coût est déclaré. Le planificateur ne connaît pas le vrai état. 
**Exploratoire post-HELD**, FIX_R2G systématique sur les mêmes preuves : 765/960 joints, coût360, 16 lectures, contre greedy781 (IC95 non ajusté +1.67pp) et MC8721. Le simple comparateur coûte moins et dépasse MC8; comparaison non préenregistrée et non confirmatoire. Ce choix doit être gelé avant une autre réserve. Avec gain caché, FIX_R2G produit 48/120 faux joints; il n'est pas une solution universelle.

## Stress et limites
- Dérive gain cachée +.35 sur toutes lectures de retour, pas sur G : couverture locale120/960 paquets, 0/4 groupes. GREEDY52/120 et MC851/120 faux joints; FIX_CAL ne fait aucune certification ici (abstention totale). 
- Cadence cachée décalée +.15 dans numérateur de boîte longue : couverture locale636/960, 0/4 groupes. GREEDY/MC8 120/120 corrects et aucun faux joint dans cette configuration, car ils peuvent éviter la mesure biaisée; ne pas interpréter ceci comme validation de la cadence. FIX_CAL seulement14/120.
- Hors catalogue λ=1/512 pour 60/120 états cutoff : GREEDY3/120 et MC813/120 faux joints, d'autres réponses peuvent être justes *sur les labels grossiers* même si la vraie valeur λ n'est pas représentée. Pas de garantie de détection des mécanismes omis. Ce stress reste couvert localement par la borne instrumentale, ce qui démontre que validité de mesure et adéquation du modèle sont distinctes.
- Incomplet déclaré : UNKNOWN conservé, aucune attribution.
- Le modèle simule explicitement dérive commune et bruit borné; ne pas extrapoler à des données humaines ou une loi physique universelle.

## Rejeu et compatibilité 
GEL.sha256 valide protocole/code avant réserve. V3.6.5 SHA a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4 (historique gelé). Contrôle secondaire de parité V3.6.6 SHA 6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca, même preuve archivée, pas nouvelle réserve ni recalibration. Audit primaire: 1 112 739 assertions, 32 appels réels V365. Parité secondaire: 633 assertions, 128 appels (64 comparaisons parent/candidat), toutes sorties legacy identiques hors nouveaux champs. 26 concordances conditionnelles, 27 conflits déclarés, 7 inconnus support, 4 complétudes non établies; 138 qualifications C10, 28 conflits C9 locaux, 192 diagnostics MC/classMC/C10. Huit vues acquisition absentes dans les deux versions: aucune qualification ne peut leur être imputée. Le test classMC emploie une étiquette C1 identique factice pour chaque hypothèse uniquement afin de vérifier la portée du logiciel, pas une classification physique. Les diagnostics C9, MC et C10 restent distincts (qualification additive, MC conditionné catalogue legacy, pas de causalité ni optimisation réelle dans le moteur). Le banc STOP/MC est externe au monolithe.
`python run.py --core /chemin/TLog_V3_6_5_Universel_Candidate.py --output evidence_replay.json`
`python analyze.py --evidence evidence_replay.json --output summary_replay.json`
`python audit.py --core /chemin/TLog_V3_6_5_Universel_Candidate.py --evidence evidence_replay.json --summary summary_replay.json --output audit_replay.json`
`python describe.py --evidence evidence_replay.json --output descriptive_replay.json`
`python parity_v366.py --parent /chemin/V365.py --candidate /chemin/V366.py --evidence evidence_replay.json --output parity_replay.json`
Sources gelées dans archives privées, JSON comparés par cmp. Aucune donnée externe ou individuelle, aucun changement monolithe.
