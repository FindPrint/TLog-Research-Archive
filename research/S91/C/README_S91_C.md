# S91-C — Réponse de capteurs MOX aux perturbations de gaz commandées

## Périmètre et falsifiabilité

Les deux sources UCI, détaillées dans SOURCE.md, documentent des interventions datées : relâche de gaz dans une soufflerie (309), modifications de consigne dans une chambre (322). L’origine est la commande, non le premier contact du gaz avec le capteur. Deux dispositifs/environnements du même auteur/laboratoire ne représentent ni deux équipes indépendantes, ni une réplication statistique inter-domaines. Chambre : les deux longues acquisitions sont séparées temporellement, DEV avant 8h et réserve après 8h, avec bloc de 30 minutes comme unité descriptive; aucune indépendance IID de blocs voisins n’est garantie. Sélection des commandes isolées avec 60s sans nouveau changement après commande : ce filtre définit un banc rétrospectif de perturbations isolées; il ne rend pas le protocole admissible comme détecteur universel en temps réel. Une prédiction au landmark +20s n’utilise néanmoins aucun futur comme caractéristique.

Flux d’entrée mesurés par des capteurs distincts de celui de la cible : résistances TGS2600, TGS2602; cible TGS2610 non fournie aux modèles, réponse future moins médiane de la seconde avant landmark. Contrôles déclarés de gaz (et température/humidité mesurées en soufflerie); ces contrôles ne mesurent pas la concentration locale au capteur. Fenêtres causales micro/méso/macro de 4/8/16s, cibles à +2/+5/+10s. Bins physiques 0,1s des log-résistances, médiane intra-bin, sans interpolation ni compression des lacunes. Les cadences brutes et bandes passantes diffèrent : aliasing et coûts d’acquisition non alignés restent possibles. Aucune interprétation d’espace D ni causalité certifiée à partir des estimateurs. Les six familles de dynamique n’ont pas de vérité physique indépendante ici; C7 nul précommande et C8 couverture/masques servent à qualifier, et ne sont pas de prétendues dimensions supplémentaires.

Monolithe V3.3.2 conservé SHA-256 `ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225`. Le protocole, les 2 322 modèles par domaine (4 644 au total) et les seuils primaires/individuels DEV ont été figés dans PREHELD (SHA `d26e6e3824692cf758712fb850b080c232b3290a82bfe9b43a32f9ec0c869c7e`), vérifié à distance AVANT la réserve. Aucune retouche de critères ni réapprentissage.

## Soufflerie 309

DEV : 120 événements, 120 groupes. HELD : 60 événements, 60 groupes. Compteurs HELD : `{"bins_present": 57935, "trials": 60}`. 2/6 portes préfixées franchies.

|Support/horizon|n|groupes|Couverture|MAE persistence|MAE transversal|MAE simple|MAE poly|MAE +29|Gain +29/poly (IC95 delta)|Gain chrono/perm|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
|micro/2s|23|23|38.33%|0.00993345|0.00390993|0.00410305|0.00487007|0.00492472|-1.12% [-0.0018237, 0.00162962]|45.41%|
|micro/5s|20|20|33.33%|0.0304653|0.0108061|0.0119231|0.0120395|0.0129537|-7.59% [-0.00533657, 0.00333631]|32.78%|
|micro/10s|20|20|33.33%|0.0686544|0.0172261|0.0190155|0.0188869|0.024635|-30.43% [-0.0119408, 3.75887e-05]|38.43%|
|meso/2s|16|16|26.67%|0.0108536|0.00432317|0.00437486|0.00533622|0.00696484|-30.52% [-0.00361877, 0.000142954]|11.62%|
|meso/5s|14|14|23.33%|0.0338388|0.0122923|0.0119129|0.0112285|0.013592|-21.05% [-0.00792169, 0.00239678]|20.78%|
|meso/10s|13|13|21.67%|0.0738274|0.0213467|0.0265055|0.0347564|0.0360507|-3.72% [-0.0124598, 0.0123437]|34.68%|
|macro/2s|11|11|18.33%|0.0130824|0.00385979|0.00451598|0.00567705|0.00759848|-33.85% [-0.00367328, -0.000251094]|-35.59%|
|macro/5s|9|9|15.00%|0.0417794|0.0106893|0.0119346|0.0151442|0.0175833|-16.11% [-0.00961625, 0.00460045]|-38.69%|
|macro/10s|10|10|16.67%|0.0783081|0.0228955|0.024714|0.0401802|0.0432505|-7.64% [-0.0164137, 0.0109457]|-31.16%|

Ablations / ajouts descriptifs sur le support méso h5, comparés respectivement au modèle +29 / poly. Aucun gagnant sélectionné après réserve. Identiques sur support apparié, champs catégoriels et masques traités distinctement.

|Famille|Ajouts meilleur / comparable|Retraits meilleur / comparable|
|---|---:|---:|
|H4|2/4|4/4|
|H8|2/5|5/5|
|typed|9/23|15/23|
|individual|10/29|16/29|

### Latence décisionnelle après commande

|Méthode|FPR avant commande|Couverture +20s|Détection +5/+10/+20/+40s|Médiane premier franchissement à +40s|
|---|---|---:|---|---:|
|29|0.00% (n=9)|5.00%|11.11% / 0.00% / ND / ND|ND s|
|simple|0.00% (n=14)|10.00%|15.38% / 9.09% / 66.67% / ND|ND s|

Gain apparié +29 vs simple à +20s : ND, IC95 ND, n=0, groupes=0. Détection = premier franchissement parmi fenêtres complètes, après exclusion des préalarmes; pas le temps exact du phénomène. Les FPR par événement peuvent excéder 5% même si chaque comparaison précommande est calibrée au 95e rang : multiplicité de deux fenêtres, dérive et dépendances. Mesures de temps distinctes des MAE de prévision.

Calibrations exploratoires individuelles : 73 champs numériques/catégoriels simples et F3 sur deux flux; 50 champs F3 avec FPR estimable, 20 au plus 5%, 4 avec également au moins 50% de détections à +20s. Ces seuils sont par champ, sans correction multiple; ne constituent ni sélection, ni preuve de régimes. Les latences et échecs complets sont dans `field_latency_public.json`.

### Portes gelées

- 29_vs_poly: FAIL
- poly_vs_persistence: PASS
- chron_vs_perm: FAIL
- latency_detection: FAIL
- latency_FPR: PASS
- coverage: FAIL

## Chambre 322

DEV : 64 événements, 32 groupes. HELD : 32 événements, 16 groupes. Compteurs HELD : `{"bins_present": 32000, "block_boundary": 11, "eligible_events": 175, "other_transition_or_short": 28, "rows_split": 2627682, "selected_events": 32}`. 2/6 portes préfixées franchies.

|Support/horizon|n|groupes|Couverture|MAE persistence|MAE transversal|MAE simple|MAE poly|MAE +29|Gain +29/poly (IC95 delta)|Gain chrono/perm|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
|micro/2s|32|16|100.00%|0.0572833|0.0516735|0.0520246|0.0513843|0.0579752|-12.83% [-0.010805, -0.00229125]|-11.65%|
|micro/5s|32|16|100.00%|0.109063|0.0942405|0.0980859|0.093891|0.106282|-13.20% [-0.0190806, -0.00621433]|-9.82%|
|micro/10s|32|16|100.00%|0.169684|0.140301|0.151959|0.136986|0.158558|-15.75% [-0.0403738, -0.00598935]|-5.38%|
|meso/2s|32|16|100.00%|0.0572833|0.0526589|0.0516982|0.0518193|0.05082|1.93% [-0.00700846, 0.00980268]|12.15%|
|meso/5s|32|16|100.00%|0.109063|0.096879|0.0961848|0.0958374|0.0942016|1.71% [-0.0147051, 0.0194434]|10.94%|
|meso/10s|32|16|100.00%|0.169684|0.145024|0.147077|0.146467|0.141628|3.30% [-0.0236872, 0.0352096]|14.57%|
|macro/2s|32|16|100.00%|0.0572833|0.051554|0.0490878|0.0409187|0.0437558|-6.93% [-0.0111502, 0.00671022]|5.65%|
|macro/5s|32|16|100.00%|0.109063|0.0913897|0.0867682|0.0757053|0.0815618|-7.74% [-0.0236865, 0.013624]|6.38%|
|macro/10s|32|16|100.00%|0.169684|0.136929|0.130287|0.121035|0.128989|-6.57% [-0.0375885, 0.0235769]|5.07%|

Ablations / ajouts descriptifs sur le support méso h5, comparés respectivement au modèle +29 / poly. Aucun gagnant sélectionné après réserve. Identiques sur support apparié, champs catégoriels et masques traités distinctement.

|Famille|Ajouts meilleur / comparable|Retraits meilleur / comparable|
|---|---:|---:|
|H4|2/4|3/4|
|H8|3/5|4/5|
|typed|13/23|10/23|
|individual|17/29|12/29|

### Latence décisionnelle après commande

|Méthode|FPR avant commande|Couverture +20s|Détection +5/+10/+20/+40s|Médiane premier franchissement à +40s|
|---|---|---:|---|---:|
|29|3.12% (n=32)|100.00%|3.12% / 3.12% / 31.25% / 75.00%|40 s|
|simple|0.00% (n=32)|100.00%|3.12% / 6.25% / 28.12% / 78.12%|40 s|

Gain apparié +29 vs simple à +20s : 3.12%, IC95 [-0.1875, 0.25], n=32, groupes=16. Détection = premier franchissement parmi fenêtres complètes, après exclusion des préalarmes; pas le temps exact du phénomène. Les FPR par événement peuvent excéder 5% même si chaque comparaison précommande est calibrée au 95e rang : multiplicité de deux fenêtres, dérive et dépendances. Mesures de temps distinctes des MAE de prévision.

Calibrations exploratoires individuelles : 76 champs numériques/catégoriels simples et F3 sur deux flux; 56 champs F3 avec FPR estimable, 22 au plus 5%, 1 avec également au moins 50% de détections à +20s. Ces seuils sont par champ, sans correction multiple; ne constituent ni sélection, ni preuve de régimes. Les latences et échecs complets sont dans `field_latency_public.json`.

### Portes gelées

- 29_vs_poly: FAIL
- poly_vs_persistence: FAIL
- chron_vs_perm: FAIL
- latency_detection: FAIL
- latency_FPR: PASS
- coverage: PASS

## Vérifications et limites

Audit indépendant : 9311 assertions, fixture où seule la réponse future est modifiée et les caractéristiques restent exactement identiques; reconstruction des prédictions à 1e-10 et MAE à 1e-12. Rejeu exact des scores et prédictions dans les mêmes profils extraits et mêmes coefficients. Ce rejeu ne constitue pas un nouvel environnement matériel ni une répétition indépendante des acquisitions. Les moyennes d’erreurs par groupe sont des statistiques de performance, jamais des moyennes inter-ancres. Les seuils MaxT calibrés sur changements avant commande sont conditionnels au support et au dispositif; la multiplicité et le contexte non mesuré limitent leur interprétation.

Données brutes conservées uniquement localement. Les sources officielles (CC BY 4.0, avertissement historique recherche pour 322) et recette de conversion CSV locale sont dans SOURCE.md et convert_local.py. Publication uniquement code, résultats agrégés, provenance; les paramètres agrégés DEV et archive préheld sont conservés séparément. Rejeu intégral possible en récupérant sources et monolithe exact, puis `python run.py freeze` dans une copie isolée (compléter ensuite par `python field_latency.py freeze` et la commande de fabrication dans REPLAY.md), `python run.py held`, `python run.py replay`, `python analyze.py`, `python field_latency.py held`, `python audit.py`.

## Conclusion

Soufflerie : les 29 champs ne battent le modèle poly à aucun des neuf couples support/horizon; la couverture méso h5 n’est que 14/60, et le FPR nul repose sur neuf essais admissibles. Chambre : les trois gains méso sont faibles, tandis que le support macro donne un meilleur score absolu au modèle poly. Le meilleur score observé à h5 est celui du poly macro (0,0757053 contre 0,0942016 pour +29 méso); cette comparaison descriptive ne modifie pas la porte préfixée. À +40s, le max simple détecte 25/32 commandes contre 24/32 pour +29, sans amélioration du délai médian. Le contraste chronologique/permuté change à la fois l’ordre des lignes et le contrat `ordered_time`/`unordered` de F3; il teste une représentation opérationnelle, pas un effet pur de permutation toutes métadonnées fixes. Les résultats ne valident pas une loi physique universelle, la référence 4, une dimension d’espace, ni l’ordre causal des classes C1–C8. Une commande datée, des flux et une cible distincte permettent de mesurer une réponse conditionnelle et de séparer anticipation de réponse, délai de décision et horloge instrumentale. Toute adoption de détecteur général exige contrôles de faux positifs, puissance et couverture, et d’autres acquisitions indépendantes.
