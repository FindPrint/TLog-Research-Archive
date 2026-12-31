# F25-S8 classique — interactions directes contre dépendances statistiques
## Expérience principale préenregistrée
Hamiltoniens exacts discrets, β=1, spins ±1. Champs locaux, arêtes pairwise, interaction de nuisance et candidate d'ordre 3 ou 4, toutes spécifiées avant l'observation. L'échantillonnage se fait par énumération des (2^N) états et tirages IID de Gibbs exacts. Aucun burn, aucune approximation MCMC, et aucune assimilation de répétitions de spins à des unités expérimentales indépendantes. L'unité de comparaison est un Hamiltonien et ses données. Développement 128 nulls indépendants (N6/8 anneau/cordes, 64 par ordre), test réservé 256 (N10/12 échelle/graphe sparse aléatoire, 128 nulls et 128 non-nuls). 1024 mesures par cas, sensibilité sur le préfixe 256. Paramètres et graines indépendants. La séquence des amplitudes/signaux K non nuls est déterministe par réplication (amplitudes .15/.30/.50, alternance de signe par blocs), et non tirée aléatoirement à chaque cas comme le raccourci « balanced random sign » du protocole pourrait le laisser entendre; le générateur est gelé avant le test, l'étiquetage n'est pas ajusté. Tous les modèles possèdent les mêmes échantillons; les méthodes paramétriques reçoivent aussi la topologie et les termes candidats connus, ce qui limite l'inférence à ce cadre.

Scores: moment brut du produit, cumulant connecté (ordre3 central, ordre4 central corrigé des trois produits de covariances), résidu du moment par rapport au modèle maxent nul (target K=0), coefficient du modèle maxent complet exact, coefficient de pseudo-vraisemblance conditionnelle logistique (mêmes termes, ridge1e−4), contraste vraisemblance imbriquée diagnostique. Seuils par ordre et budget issus exclusivement des nulls de développement (strictement au-dessus du 4e plus grand score, 3/64 alarmes max), puis scellés SHA 0c5c241de9c0019968d7531546c465970e6bda78e91006ac316bf31824ca64e8. Le LR est un contraste empirique des modèles pénalisés, son seuil est calibré, pas un test asymptotique chi² annoncé. Aucune adaptation test.

## Résultat principal
| Score | Nulls alertés /128 | Borne FPR95 unilatérale | Non-nuls détectés /128 | AUROC |
|---|---:|---:|---:|---:|
| Moment |23|24.486%|75|.82199|
| Cumulant connecté |6|9.042%|50|.84741|
| Maxent exact |8|10.994%|127|.99536|
| Pseudo-vraisemblance |10|12.891%|126|.99304|
| Résidu maxent nul |7|10.026%|123|.99152|
| LR imbriquée |7|10.026%|126|.99683|

Critère principal maxent vs cumulant: 77 détections maxent seulement, zéro cumulant seulement, +60.15625 points, McNemar exact unilatéral p=6.6174e−24. Cependant la borne FPR maxent de 10.994% excède le plafond 10% gelé. **Non-adoption opérationnelle malgré un gain de discrimination massif**; ne pas rectifier le seuil après test. Les résidus et LR à 10.026% ne sont pas arrondis pour prétendre passer. Le coefficient maxent a RMSE .04193 contre .04698 PL, les deux signes corrects sur 128/128 non-nuls. Au budget 256, maxent 105 détections contre 40 cumulants; 8 nulls sur128 et même échec du plafond. RMSE coeff .07910 maxent et .08538 PL. L'AUROC ne garantit pas un seuil opérationnel. Les comparaisons autres que le contraste principal sont descriptives.

## Contrôles exacts d'identifiabilité
Les coefficients de Walsh du log-pmf exact récupèrent les paramètres directs si tous les spins sont observés. Deux spins K=.7 récupéré; trois spins direct K=.3 mais cumulant connecté −.00735; quatre spins anneau pairwise, K4=0 mais cumulant connecté −.42781. Ajouter un direct K4=−.3 donne un connecté −.39111, donc ordre de grandeur similaire. Un centre caché couplé à quatre spins par des interactions exclusivement binaires (J=.65) produit un coefficient quartique **effectif** −.100204 dans le log-pmf visible après marginalisation, alors que le coefficient microscopique exact est zéro. Vérification de la marginalisation à 2.78e−17. Impossible de déduire des interactions microscopiques directes d'un cumulant non nul ni même d'un terme effectif sous observation partielle.

## Audit
384 Hamiltoniens, 393216 tirages exacts IID stockés sous identifiants d'état, seeds disjoints, termes/coefs, scores signés, vecteurs estimés et diagnostics d'optimisation. Tous 384 par méthode et budget disponibles, max erreur Walsh population 1.84e−14, quatre replays exacts des données/paramètres/scores. Aucun MCMC nécessaire. Modèles et contrôles de données à petites tailles, graphes et termes candidats connus; aucune prétention de découverte de structure inconnue, pas de validation TLog historique ni de résultat quantique. Le stress S8B séparé traite le support de graphe inconnu et le centre caché, sans modifier ces résultats.

# F25-S8B — stress prospectif séparé: support pairwise non fourni et centre caché
Après gel du protocole distinct, 192 nouveaux Hamiltoniens de développement (96 nulls par ordre) et 640 réservés (320 nulls, 320 non-nuls) exacts IID sont comparés à budget identique 1024. Le modèle oracle connaît le support pairwise. Le modèle « toutes paires » reçoit toutes les N(N−1)/2 arêtes possibles, et doit estimer leurs coefficients; tandis que le candidat cible et le candidat de nuisance restent fournis (ce n'est pas une recherche de tous les hypergraphes). Seuils séparés par ordre/modèle/méthode calibrés sur les seuls nulls dev, strictement au-dessus du cinquième plus grand score (4/96 alertes maximum) et scellés. Aucune modification du résultat S8, aucun réglage post-test.

| Modèle | Nulls alertés /320 | Borne FPR95 | Non-nuls détectés /320 | AUROC | RMSE K |
|---|---:|---:|---:|---:|---:|
| Oracle maxent |21|9.313%|315|.99608|.04275|
| Toutes paires maxent |23|10.0293%|311|.98774|.05384|
| Oracle PL |24|10.386%|313|.99384|.04567|
| Toutes paires PL |23|10.0293%|304|.98568|.05719|

La performance de discrimination demeure élevée sans support pairwise fourni, mais avec coût d'estimation et perte de puissance. Tous identifient le bon signe sur les 320 coefficients non nuls. Il s'agit d'une campagne de robustesse descriptive avec nouvelles calibrations sur nouveaux nulls, pas un remplacement du seuil S8. L'oracle maxent satisfait ici le plafond indicatif 10%, mais ce résultat ne permet pas d'annuler l'échec du protocole primaire et les autres résultats au-dessus de 10%. Toutes paires ne signifie toujours pas « causalité »: le terme cible et le nuisance sont connus, le modèle complètement observé est bien spécifié.

## Centre caché
96 nouveaux systèmes à 9 spins (8 visibles et un centre), uniquement champs et interactions pairwise, cible microscopique K4=0 toujours. Le centre est lié aux quatre spins cibles, avec J positif variable .40–.90, sans champ central. Pour chaque système, les mêmes 1024 états exacts sont observés en entier puis projetés sur les 8 visibles. Le log-pmf de la projection possède un coefficient quartique effectif exact dans [-.201724,-.027315]. Le modèle sous observation complète et celui sous observation partielle incluent toutes les paires + cible quartique.
 
| Méthode | Observation | Moyenne k estimé | RMSE vs K microscopique 0 | RMSE vs K visible effectif | Alertes seuil S8 transféré /96 |
|---|---|---:|---:|---:|---:|
| Maxent | complète | .001389 |.04949|.12461|14|
| Maxent | visible |−.102640|.12414|.04151|59|
| PL | complète |.001293|.05161|.12583|7|
| PL | visible |−.102635|.12423|.04169|54|

Ces « alertes » sont un transfert descriptif du seuil S8, pas un seuil requalifié ni une FPR comparable (dimension et support ont changé). Sous projection, elles peuvent correspondre à une interaction effective réelle du modèle visible, pas à un terme microscopique direct. Ce contre-exemple numérique complète la preuve exacte de marginalisation. La distinction ne peut être levée par davantage de données visibles seules si deux lois visibles coïncident; il faut une information indépendante sur l'observabilité ou les variables cachées.

## Traçabilité finale
S8B 928 unités indépendantes (192 dev,640 réservées,96 stress latent), 950272 tirages exacts IID et trois rejeux bit-identiques des dictionnaires (données, coefs et scores). Ensemble S8+S8B 1312 Hamiltoniens et 1343488 tirages, 7 rejeux. Tous les identifiants d'états tirés, paramètres des Hamiltoniens, seuils, scores/diagnostics et scripts sont incorporés aux JSON compressés. Le replay recalcule les deux campagnes et les contrôles; aucune dépendance aux données antérieures sauf SHA du monolithe gelé. Le texte théorique TLog reste inchangé, aucune nouvelle phase ni universalité n'est revendiquée.
