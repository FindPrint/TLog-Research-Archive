# S89-B — Ordre latent et temps : atlas transversal / longitudinal

**Bilan préspécifié : 5/9 portes.** Les cinq réussites correspondent à des contrôles d'identifiabilité, à une reconstruction géométrique locale et à un témoin de permutation. Aucun gain prédictif général ni promotion logicielle. La V3.3.0 candidate demeure inchangée. Aucun résultat n'est empirique sur un système physique réel.

## 1. Objet et protocole
Quatre types de trajectoires synthétiques (ouverte, cyclique, branchée, boucle de type hystérésis) représentent des mécanismes cinématiques distincts; les géométries paramétriques, transferts capteur, vitesses et graines sont différents entre DEV et HELD. Ce ne sont pas quatre populations physiques indépendantes. Les boucles testent une projection de commande non injective, pas la présence d'une mémoire thermodynamique. Chaque scénario a été observé sur 1 à 10 axes synthétiques et trois supports, avec quatre réalisations par configuration. Les orientations opposées sont la même réalisation inversée, non deux expériences indépendantes. Le bootstrap (3000 tirages, IC99%) conserve ces paires; l'inférence est conditionnelle à ce banc synthétique et au prédicteur gelé.

Les cibles sont indépendantes de la reconstruction : direction de la réponse latente déroulée q et route pour les deux familles non injectives/branchées. L'axe de projection x0 et le repère de commande r sont déclarés; aucun n'est automatiquement une dimension physique. Le repère r est une mesure bruitée de la commande, distincte de q; la réponse q est construite par une fonction non linéaire de la commande. Chaque ligne contient les flux, le repère et le contrôle coût-égal. Le repère supplémentaire remplace une seconde mesure bruitée du premier flux, et non une observation gratuite. Le délai réel est déclaré par une horloge d'acquisition. Ce banc ne simule pas le coût énergétique du capteur ni les incertitudes de synchronisation.

Le graphe kNN symétrisé k=6 est construit sur les observations sans temps ni cible; ses distances de Dijkstra dépendent de la convention de racine (minimum de x0, ou minimum de r dans la variante hybride). Un graphe disjoint ne donne aucun rang estimable. Le macrotest compare les modèles logistiques entraînés seulement sur DEV, utilisant des descripteurs communs de position/distribution, puis différences signées, corrélations, variations orientées, représentation graphée et repère. Les vérités supervisent uniquement le classifieur DEV et l'évaluation du rang, jamais le choix de l'ordre. Les directions de q et t sont distinctes, et la phase déroulée d'un cycle comporte une origine conventionnelle. À budget fixé, aucune observation n'est ajoutée sans être comptée. Des moyennes d'un même canal servent de comparaison simple, pas à inventer une dimension moyenne ni à fusionner des ancres.

### Acquisition et support effectif

| Support | Budget maximal de scalaires | Horizon déclaré | n réel | Coût réel | Lignes avec batterie F3 | Batteries | Rangs graphes manquants |
|---|---:|---:|---|---|---:|---:|---:|
| Micro |128|1|11–64|120–128|64/320|244|6|
| Méso |256|2|23–128|250–256|160/320|616|12|
| Macro |512|4|46–256|504–512|320/320|1236|22|

À chaque support n=floor(B/(D_obs+1)); la fraction de budget restante demeure inutilisée. D_obs est un nombre d'axes observés, distinct de la dimension du support, de l'espace d'état et de la dimension d'un plongement. Les rangs PCA95 des représentations de retard 1–10 sont conservés uniquement comme descriptions algébriques de ces représentations, sans interprétation intrinsèque/physique. Horizon et budget varient ensemble : ne pas attribuer un écart à l'un seul. Le test fait varier deux sens et des chemins non linéaires, sans imposer une chaîne de régimes. Il ne comporte pas de vérités de transitions physiques C1–C6, de test d'une dimension critique 4, ni de prédiction interhorizon causale.

2 096 batteries F3 (29 champs par batterie), 60 784 entrées qualifiées HELD, valeurs/statuts/contrats conservés. L'absence de support minimal n≥40 (544/960 lignes admissibles) n'est pas imputée en faux n; même lorsqu'une batterie est disponible certains estimateurs demeurent non estimables.

| Support | Valeurs numériques disponibles | Zéros disponibles | Catégories disponibles | Non estimables |
|---|---:|---:|---:|---:|
| Micro |5798|26|244|1008|
| Méso |15228|22|616|1998|
| Macro |31466|12|1236|3130|

Sur un graphe, les descripteurs de pseudo-ordre ne sont pas des mesures cinétiques physiques; MaxLyapunov spécialement exclu de ce type de prédiction. Le registre typé, H4 d'origine, H8 projeté C2–C6 et pondérations par source commune sont évalués sous le même support. Ces projections ne satisfont pas à elles seules le contenu physique de C1–C6. C7 est ici le contrôle par permutation, C8 le contrat d'identifiabilité/qualification. Les classes sont utilisées comme familles de descripteurs, non comme noms de régimes démontrés; aucune moyenne dimensionnelle inter-ancres. Les 29 champs individuels sont archivés avec provenance et statut; le protocole teste leur ajout conjoint et pondérations par familles, non 29 hypothèses confirmatoires individuelles.

## 2. Résultats HELD : direction et route
Brier inférieur préférable; les deux classes cibles sont équilibrées dans chaque scénario admissible. Brier .25 correspond à une probabilité constante 0,5.

| Horizon/cible | Sans ordre | Graphe | Temps déclaré | Repère seul | Temps+repère | Hybride |
|---|---:|---:|---:|---:|---:|---:|
| Micro direction |.25000|.25000|.24850|.25000|.24118|.24117|
| Méso direction |.25000|.25000|.23989|.25000|.23100|.23105|
| Macro direction |.25000|.25000|.21255|.25000|.20837|.20851|
| Micro route |.40273|.42867|.39747|.40338|.41168|.42200|
| Méso route |.27896|.38537|.31970|.35280|.31347|.38213|
| Macro route |.32300|.26923|.30237|.35352|.33128|.28568|

En macro direction, chronologie seule gagne .03745 par rapport au support non ordonné; IC99% [−.00597,.07748], améliore chemin ouvert (+.14366) et branche (+.15052), dégrade cycle (−.04815) et boucle (−.09622). Le critère préfixé ≥.05, IC positif et quatre familles positives n'est pas atteint. 98/320 erreurs longitudinales contre 94/320 erreurs hybrides. Le modèle hybride, coût identique au longitudinal avec répétition, gagne .00404, IC [−.01085,.01873], insuffisant face au seuil .02. Temps+repère simple .20837 est légèrement meilleur que l'hybride .20851; la combinaison graphée ne garantit aucun avantage.

Pour la route macro, hybride vs unordered : gain .03732, IC [−.10106,.16576]. Le gain est .09378 sur branche mais −.01914 sur boucle. Le graphe seul fait mieux globalement (.26923) que l'hybride (.28568) sur cette cible; il reste au-dessus de la référence de probabilité constante .25. Le gain préfixé n'est pas confirmé. Des changements de vitesse, géométrie ou support peuvent ruiner le transfert d'un ordre appris.

## 3. Ordre latent n'est pas chronologie
Une racine définie par la mesure x0 retrouve l'ordre latent q sur les scénarios ouverts/branchés lorsque la projection choisie est informative. Rang de Spearman macro :

| Famille | Rang graphe~q signé médian | Absolu médian | Effectif estimable | Rang graphe~t signé médian |
|---|---:|---:|---:|---:|
| ouverte |.98038|.98038|72/80|0|
| cyclique |−.59558|.93064|74/80|0|
| branchée |.98834|.98834|76/80|0|
| boucle |−.05470|.79869|76/80|0|

Un rang absolu élevé sur le cycle masque une inversion de signe ou une origine ambiguë. Un repère non injectif ne suffit pas non plus : rang signé repère~q macro .96639 (ouverte), .96703 (branchée), −.18557 (cycle), −.08014 (boucle). Racinage par le repère ne résout pas la non-injectivité. Chaque inversion estimable conserve le rang absolu mais annule la somme des rangs signés vs t (460/480 paires, 95,83%). Les 20 autres paires ne donnent pas de rang graphé estimable. Le score de t contre t (=1) est tautologique et n'est pas un succès de reconstruction.

Témoin d'identifiabilité exact : pour toute paire de trajectoires inversées le support mesuré, l'ensemble des valeurs du repère et les descripteurs sans temps sont identiques. Sur HELD, les 1 440 égalités sont exactes pour les 480 paires × trois représentations (unordered, graph, reference). Si une méthode fournit une probabilité p commune aux deux orientations, la moyenne de ses pertes est (p²+(1−p)²)/2 = .25+(p−.5)² ≥ .25. Même un classifieur parfait par ailleurs ne peut choisir une orientation mieux que le hasard sans information supplémentaire. Les trois représentations obtiennent Brier exactement .25 à chacun des trois horizons et 50% erreurs. Une observation de plus doit briser cette symétrie, pas reproduire le même support. Le témoin de boucle q=.25 ou .75 donne le même contrôle |2q−1|=.5 et deux branches opposées; l'indétermination exige mémoire ou capteur distinct, pas un arbitraire réordonnancement.

## 4. Valeur ajoutée des 29 champs et familles
En macro longitudinal (couverture 320 direction, 160 route) :
- Direction : simple .21255 → +29 .22152, gain **−.00897**, IC99% [−.01578,−.00224]. L'erreur augmente 98→108/320.
- Route : simple .30237 → +29 .29674, gain +.00563, IC [−.06124,.06822], mais erreurs 58→64/160. Pas de gain fiable.
- H4 / H8 projeté / familles de source typée : gains direction −.00828 / −.01067 / −.00766 ; route +.00574 / +.00717 / +.00813, tous non concluants pour adoption générale.
- Sur la variante avec repère chronologique, la projection H8 améliore localement le Brier direction de .01059, IC [+.00136,+.02045]. Comparaison secondaire, non porte de confirmation, et ne se transfère pas à route. Les comparaisons multiples secondaires ne sont pas corrigées; aucune sélection a posteriori pour promotion.

Tous les résultats des 32 duels secondaires de pondération sont conservés dans result.json. Les poids par famille affectent la régularisation du modèle, non des observations nouvelles. Aucune preuve que les classes organisent universellement le temps latent; aucune donnée nouvelle issue d'une transformation des mêmes flux.

## 5. C7/C8 et portes gelées
Les chronologies permutées ne sont pas de véritables temps. Le modèle LONG macro sur l'ordre permuté donne Brier direction .29241 et 2,5% prédictions extrêmes (<.1/>.9), satisfaisant G9; ceci reste un contrôle, pas une validation de taux de fausse alerte. Sur les supports micro/méso, les mêmes confiances extrêmes atteignent 9,38/8,13%. Sur la cible route macro, elles atteignent 95,63% (Brier .48276) sous permutation : grave limite du modèle, qui interdit de généraliser le contrôle macro direction à toute prédiction. C8 doit qualifier/refuser la direction sans ordre et marquer les graphes non connexes; les modèles comparatifs restent affichés comme tests, non décisions certifiées.

| Porte | Critère (protocole préheld) | Verdict |
|---|---|---|
| G1 | Égalité des trois représentations et vérité d'orientation opposée | PASS, 1440 égalités |
| G2 | LONG macro direction > unordered, gain≥.05, IC>0, quatre familles | FAIL |
| G3 | Brier no-time≥.25 aux trois horizons | PASS, tous .25 |
| G4 | Hybride vs LONG macro gain≥.02, IC>0 et ≥3 familles | FAIL |
| G5 | Graphe macro rang q abs≥.8, signé≥.6 sur ouverte/branchée | PASS |
| G6 | ≥80% inversions avec rang graphe~t estimable et annulation | PASS, 460/480 |
| G7 | Hybride macro route gain≥.02, IC>0 et deux familles | FAIL |
| G8 | LONG+29 vs simple apparié gain≥.01 et IC>0 aux deux cibles | FAIL |
| G9 | LONG direction permuté macro Brier≥.24, confiance extrême≤5% | PASS |

**Conclusion** : il existe une reconstruction géométrique locale sans chronologie, lorsque l'axe déclaré ordonne effectivement la trajectoire. Ce résultat est compatible avec un ordre latent non linéaire et des dépendances directionnelles, mais ne confond jamais le temps physique avec cet ordre. Les boucles, branches et projections non injectives doivent conserver leurs ambiguïtés et plusieurs axes, avec un coût d'observation explicite. Sur nouveaux paramètres synthétiques, ni l'hybride ni les 29 champs ne franchissent les portes prédictives générales. Pour l'instrument universel, garder deux modes distincts (pseudotemps géométrique vs temps déclaré), provenance du repère, avertissements de symétries/absence de connectivité et acquisition complémentaire si l'orientation n'est pas identifiable. Aucun changement du monolithe, de la référence 4 ni du statut expérimental H8.

## 6. Vérification
DEV et HELD comptent chacun 960 lignes, 480 paires, 2 096 batteries natives F3. Audit par partition: 70 864 assertions, dont 60 784 vérifications de présence des champs dans les batteries, 1 920 inversions exactes de signaux, 1 440 égalités de représentations sans temps, 4 800 vérifications des longueurs, 960 contrats de budget et 960 contrats de support F3. Ces contrôles attestent la cohérence de calcul et les invariants annoncés, pas la validité physique. Le gel PREHELD a été sauvegardé avant réserve; aucun seuil ni script gelé n'a été retouché. Voir REPLAY.txt pour les comparaisons exactes.
