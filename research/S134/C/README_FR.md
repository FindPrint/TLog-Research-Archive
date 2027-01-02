# S134-C — Références hétérogènes, vecteur conjoint et acquisition orientée
**Verdict :** une référence R n'est pas un scalaire interchangeable entre observables. On peut obtenir de nombreuses références conditionnelles, y compris fractionnaires, et néanmoins confondre leur mécanisme, l'axe physique et la mesure. L'acquisition d'une réponse indépendante est utile si la question porte sur le mécanisme; si elle porte seulement sur R, cette intervention peut être inutile. Monte-Carlo gagne ici sur le plan exact sous coût déclaré de planification, mais ce n'est pas une supériorité probabiliste générale.

## Modèle et dépendances 
Catalogue synthétique 48 états; Rq=(q+1)a−β q=0,1,2, six couples (a,β), D∈{R1,R1+a/2}, g∈{0,.5}, deux mécanismes LIN/NONLIN. Vecteurs R admissibles :
- (1,2,3), (2,4,6), (3,6,9)
- (3,6.5,10), (2,4.5,7), (2,5,8).

Les marges R0/R1/R2 ont respectivement 3,6,6 valeurs. Leur produit cartésien suggérerait 108 vecteurs, dont **102 inexistants** dans le catalogue. Sélectionner une valeur favorable ou recombiner des marges n'est pas une référence physique valide. Il faut conserver le vecteur conjoint. D physique et axe observé X=D−ag ne coïncident pas toujours; les réponses Sq=(Rq−D)/a+g=(Rq−X)/a. Deux états peuvent partager X et toutes réponses mais avoir D distincts. Les deux mécanismes partagent exactement ces observations et ne diffèrent que par une réponse interventionnelle idéale H (LIN=0, NONLIN=−.5). H représente la vérité d'un simulateur déclaré; une observation ou un MC ne crée pas de causalité.
Les phases signe(Rq−D) sont des étiquettes conditionnelles et non un diagnostic général de saturation/chaos. Les C1–C8 historiques et 29 estimateurs restent intacts; C7 nul/open catalogue, C8 identifiabilité, C9 métrologie/axe/étalon, C10 acquisition et STOP. Aucun estimateur calculé sur quatre répétitions ni moyenne des estimateurs.

### Profils exacts sans bruit
| Mesures | Profils distincts/48 | R-vector identifiable | D identifiable | M identifiable | Joint identifiable |
|---|---:|---:|---:|---:|---:|
| Q0,Q1,Q2 |3|0|0|0|0|
| X,Q0,Q1,Q2 |18|48|24|0|0|
| A,B |6|48|0|0|0|
| X,A,B,G |24|48|48|0|0|
| X,A,G,H |48|48|48|48|48|

Ces valeurs sont des propriétés du *catalogue discret*. En dehors de lui, les observables ne garantissent pas R, D ou le mécanisme. R exact même fractionnaire n'est pas la preuve d'une nouvelle loi universelle. Les réponses Sq seules identifient la phase dans certains profils sans connaître la référence ni D; même cette phase est conditionnelle à la calibration.

## Réserve et budget
80 groupes indépendants (DEV8/CAL24/HELD32/STRESS16), 3840 mondes, 1536 HELD. Quatre lectures idéales par action; bruit indépendant par lecture et nuisance propre au bloc. Toutes les boîtes de prédiction/observation sont représentées en micro-ticks entiers; maximum de chevauchement aux frontières fermées, contrôlé indépendamment aux milieux. U = possible, L = intersection exacte déclarée, K = contenance de toute boîte observée. Nécessaire = singleton de U projeté (même sans K), certifié conditionnel = nécessaire + témoin L/K, catalogue déclaré complet. Ce ne sont pas des nécessités/certificats physiques. UNKNOWN explicitement retenu pour catalogue incomplet. Les scores MC n'éliminent jamais une possibilité et ne sont pas des probabilités physiques.
Budget max 16 lectures et 1100 unités comprenant acquisition et planification (coût déclaré d'une unité par comparaison hypothèse-action, distinct du coût réel/CPU). STOP explicite pour adaptatifs. 
| Politique | R-vector correct/1536 | D correct | M correct | Phase correcte | Joint correct | Lectures moy. | Coût moy. |
|---|---:|---:|---:|---:|---:|---:|---:|
| FIX_AXB |1343|1247|0|1247|0|16|660|
| FIX_Q |0|0|0|1247|0|16|720|
| FIX_CAUSAL |960|864|960|864|864|16|740|
| FIX_OBS |1344|672|0|672|0|16|660|
| GREEDY |1248|1248|768|1248|768|10.25|945.0|
| MC4 |1200|1192|1100|1192|1092|11.16|638.3|
| MC8 |1152|1152|1152|1152|1152|11.44|768.1|
| MC8_REF |1506|758|0|758|0|5.42|339.9|
| MC8_CAUSAL |622|510|1152|478|190|5.77|456.7|
| MC8_NONCAUSAL |1300|1032|0|984|0|5.77|353.6|
| RANDOM |871|715|216|827|152|16|743.1|

Tous les états vrais conservés, zéro faux certificat dans les conditions validement déclarées. Portes préétablies (IC98.75% groupe stratifié): MC8–FIX_CAUSAL joint +18.75pp [18.75;18.75], GREEDY–FIX_CAUSAL −6.25pp [−6.25;−6.25], MC8_REF–MC8 R-vector +23.05pp [20.31;25.00], MC8_CAUSAL–MC8_NONCAUSAL M +75pp [75;75]. 3/4 réussies. Les intervalles dégénérés reflètent des différences exactement constantes dans chaque bloc de contexte apparié, non des certitudes universelles.
Les objectifs ne sont pas interchangeables : MC8_REF obtient 1506/1536 références sans acheter H, mais 0 joint; MC8_CAUSAL privilégie le mécanisme et obtient 1152/1536 M, mais seulement 190 joints. Interdire H conduit à zéro mécanisme certifié, conformément à l'alias exact. MC8_NONCAUSAL reste une sélection observationnelle, pas une causalité par simulation. FIX_Q ne qualifie aucun R-vector, et dans 1536/1536 mondes ses marges permettent des combinaisons R non présentes dans le catalogue.

### Pourquoi le gain vs exact, et quand ne pas intervenir ?
Débit de planification initial exact 9×48=432 contre MC8 9×8=72; greedy dépense en moyenne environ479 en planification, MC8 222. Greedy acquiert H 1056/1536 (864 arrêts budget), MC8 H1536/1536. La supériorité conjointe dans cette construction résulte donc de la disponibilité de budget pour une mesure discriminante, pas d'une probabilité MC intrinsèquement meilleure. Comparaison secondaire MC8–GREEDY +25pp (IC95 descriptif constant), MC8–MC4 +3.91pp [1.30;6.77]. Coût MC4 inférieur; la préférence dépend de la valeur d'une réponse supplémentaire.
Nominal/outer MC8 et FIX_CAUSAL réussissent chacun384/384; en missing, G manque et MC8 choisit souvent D physique à la place (196/384 acquisitions D), réussit384/384 vs fixe96/384. Wide : δ_D/H=.09 > rayon .06, K impossible même si U projeté singleton; MC8 nécessaire joint1536/1536 mais certifié1152/1536, toutes les 384 abstentions viennent de wide. La référence peut être déterminée à coût moindre sans H : MC8_REF1506, coût339.9 et 5.42 lectures, mais impossible de répondre au mécanisme. 
STOP ou arrêt de budget est enregistré dans toutes les traces, pas d'obligation de gaspiller des mesures après un score non positif.

## Choisir le q favorable après coup: banc nul séparé
24 comparaisons corrélées/groupe (8 paquets de 3 Z normaux unité et dépendances déclarées). Seuils pointwise 1.96, Bonferroni 24 comparaisons seuil3.0781, maxT calibré sur 24 groupes (rang24/24, seuil2.8560). 
| Méthode | Faux groupes HELD/32 | Faux points/768 |
|--|--:|--:|
| Pointwise puis sélection d'au moins un q |19|33|
| Bonferroni |0|0|
| maxT CAL |2|2|
Les tests ponctuels ne présument pas que le choix du q a été fixé d'avance. Le bon contrôle porte sur la famille déclarée. Les 32 groupes sont un petit échantillon : 0/32 ne prouve pas zéro erreur, et 2/32 ne suffit pas à invalider la couverture nominale. MaxT conditionnel au mélange échangeable, pas preuve de référence physique. Sous décalage caché +1.5, 6/12 faux groupes même avec Bonferroni ou maxT; contrôler multiplicité ne corrige pas biais instrumental. Ce banc ne constitue pas une p-valeur de TLog.

## Limites et stress
Gain caché +.5 sur les réponses Q, X inchangé : FIX_Q fausse phase96/192, FIX_OBS faux R-vector32/192; l'état vrai exclu dans ces politiques. Référence Q1 cachée et biais commun Q .12 : FIX_Q/FIX_OBS perdent toutes les vraies hypothèses (de nombreuses abstentions, aucun faux joint qui ne puisse être attribué); MC8 conserve les vérités parce qu'il n'achète pas Q dans ces cas. Ce résultat dépend du catalogue et des actions, non preuve de robustesse générale. Catalogue incomplet déclaré : UNKNOWN gardé, 0 réponse malgré vérité absente pour 48/192 états. Les omissions non déclarées et des biais portant sur H/D/X/G pourraient inverser les conclusions. Aucune attribution de mécanisme physique à des observations réelles.
Source gelée V3.6.6 SHA 6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca; API finite_inverse_catalog ne certifie pas causalité. 1 307 271 assertions (32 appels réels V366) dont 216 contrôles frontières/milieux, 90 qualifications scope C10, 28 concordances/4 conflits; scope MC conditionné legacy, ne transfère pas automatiquement C9. Les sélecteurs STOP appartiennent à ce banc externe, pas au moteur.

## Rejeu
GEL.sha256 vérifie code/protocole avant génération.
`python run.py --core /chemin/TLog_V3_6_6_Universel_Candidate.py --output evidence_replay.json`
`python analyze.py --evidence evidence_replay.json --output summary_replay.json`
`python describe.py --evidence evidence_replay.json --output descriptive_replay.json`
`python audit.py --core /chemin/TLog_V3_6_6_Universel_Candidate.py --evidence evidence_replay.json --summary summary_replay.json --output audit_replay.json`
JSON comparés byte exact. Sources et rejeux en archive privée. Données synthétiques uniquement, aucun changement ni publication du monolithe.
