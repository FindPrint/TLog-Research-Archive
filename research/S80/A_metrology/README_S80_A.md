# S80-A — Levina–Bickel : support, métrique, agrégation et calibration

## Décision

**Deux portes sur huit satisfaites : couverture et invariance du support, aucune adoption de supériorité métrologique.** V3.2.5 intacte. Les 40 groupes DEV et les 80 groupes HELD sont distincts; quatre familles réservées nouvelles. Les 720 vues réservées sont neuf budgets imbriqués par groupe et ne sont pas 720 réplications indépendantes.

Le résultat confirme surtout une anomalie structurale de sous-échantillonnage. Quand le nombre nominal passe de 420 à 421, le moteur F3 historique retient 211 points au lieu de 420. Sur exactement le même multiensemble à 768 points, changer l'ordre produit jusqu'à 0,55771 unité d'écart calibré et 14 basculements dans/hors de la bande autour de 4 sur 160 comparaisons; 18 écarts dépassent 0,25. À 421 points, l'écart maximal atteint 0,83839. Une sélection canonique préfixée restitue une invariance exacte dans les 1 440 comparaisons. La variante native complète est déjà invariante dans ce banc. **Ce n'est pas une demonstration de supériorité de la calibration ni de référence physique 4.**

## Dispositif

- Dimension géométrique intrinsèque connue, d∈{2,3,4,5,6}, espace ambiant R⁹. DEV linéaire uniforme et Student; HELD sphère, graphe quadratique lisse, mélange de plans séparés, graphe sinusoïdal anisotrope.
- Quatre groupes indépendants par famille et dimension. 192, 256, 384, 419, 420, 421, 422, 768, 1024 points par vue, provenant d'un nuage maître 1024.
- Deux appels gelés réels (natif et F3 de V3.2.5), plus les 12 combinaisons support complet/stride historique/hash-canonique × métrique euclidienne/standardisée par colonne × médiane locale/inverse des log-rapports agrégés. Les gardes suivent les agrégations correspondantes.
- Quatre calibrations de chaque méthode, exclusivement DEV : affine, affine+log(n nominal/420), affine+log(n retenu/420), affine+420/n retenu. Coefficients enregistrés avant réserve, sans sélection HELD. Le comparateur principal utilise le dernier modèle. La perte est |d-hat−d|, avec coût 2 (non une dimension) pour un refus. Toutes les observations de ce banc étant disponibles, cette perte égale la MAE. Aucune moyenne inter-ancres : la moyenne des pertes de neuf vues définit l'unité statistique groupe.
- Bootstrap apparié de 20 000 groupes rééchantillonnés, randomisation de signes 19 999, Holm pour les quatre gains primaires. Les IC par famille ne sont pas simultanés; la garde G8 est descriptive sur vues imbriquées.
- Aucun changement des textes, des fonctions ni des portes après consultation des réserves.

## Résultat principal

| Méthode | MAE brute | MAE affine | MAE log nominal | MAE log retenu | MAE inverse retenu (primaire) |
|---|---:|---:|---:|---:|---:|
| Native réelle | 0,258043 | 0,272879 | 0,279293 | 0,279293 | 0,278885 |
| F3 historique | 0,356607 | 0,247658 | 0,248929 | 0,249601 | 0,249585 |
| Canonique standardisé, pooled | 0,333519 | 0,241675 | 0,242237 | 0,242304 | 0,242270 |
| Complet standardisé, pooled | 0,318237 | 0,231304 | 0,235232 | 0,235232 | 0,234639 |

Le modèle F3 calibré améliore son propre brut, mais la calibration native dégrade globalement le natif brut. Le gain de la nouvelle variante face à F3 calibré est faible; le meilleur score descriptif des variantes montrées appartient au support complet standardisé et calibré, non à la variante capée. Les résultats pour toutes les variantes factorielles et les quatre calibrations figurent dans les données. Aucune sélection opportuniste d'un gagnant de réserve.

| Porte | Gain moyen et IC95% / critère | Holm | Résultat |
|---|---|---:|---|
| G1 native calibrée -> canonique capée | 0,036616 [0,016262;0,057222], borne >0,05 requise | 0,00105 | échec |
| G2 F3 historique calibré -> canonique | 0,007315 [−0,002348;0,017252], borne >0,05 | 0,15250 | échec |
| G3 native -> complet standardisé pooled | 0,044247 [0,024368;0,064028], borne >0,05 | 0,00020 | échec |
| G4 log nominal -> inverse retenu, canonique | −0,000033 [−0,001791;0,001748], borne >0,02 | 0,51865 | échec |
| G5 no-harm par famille/d2 | graphe quadratique −0,029766 [−0,062452;0,000252], borne >−0,05 | — | échec |
| G6 couverture | 100% partout (≥95%) | — | succès |
| G7 permutations + témoin ordonné | 0/1440 violations, 5/5 contrôles ordonnés | — | succès |
| G8 près de 4 | 90/144 (62,5% <80%); non-d4 2/576 (0,35% ≤5%) | — | échec |

Le gain de la mixture séparée est 0,10863 [0,06364;0,15590], celui de la sphère 0,03830 [0,01463;0,06469]. Le d=2 améliore la variante native calibrée de 0,02375 [0,01331;0,03494], mais la valeur brute native n'est pas systématiquement inférieure. La garde globale échoue sur le graphe quadratique. On ne retrouve donc pas une correction générale indépendante de la famille. La covariable nominale et la covariable retenue ne départagent pas les formes de calibration (G4).

## Pourquoi la métrologie du support est prioritaire

À la frontière 420→421, pour le même préfixe augmenté d'une mesure, la variation absolue médiane prédite par F3 historique est 0,15249 (maximum 0,89292); la variante canonique donne 0,00625 (maximum 0,03364); la native complète 0,00486 (maximum 0,04205). Une frontière de budget n'est pas une transition physique.

Pour le stride s=ceil(n/420), l'ensemble des indices est constitué des multiples de s; son image par renversement de n points est congrue à n−1 modulo s. Les deux supports coïncident si (n−1) mod s=0, et sinon sont disjoints. Exemples : n421 commun211, n422 commun0, n767 commun384, n768 commun0. On doit examiner des permutations générales, pas uniquement le renversement.

Séparer aussi la métrique des voisins de l'agrégation : la standardisation de colonnes ne conserve pas en général les rapports euclidiens sous rotation. Cinq points (0,0),(±3,0),(0,±1) donnent le rapport des grandes/petites longueurs 3 avant et après rotation en métrique brute, alors qu'après z-score colonne il vaut 1 dans l'orientation alignée et 3 après rotation de 45°. C'est une identité géométrique illustrative, pas un essai Levina–Bickel sur un nuage insuffisant. Le hash des coordonnées n'est lui-même pas invariant aux transformations des coordonnées : la permutation d'un même multiensemble, l'invariance métrique et la vérité du support sont des propriétés distinctes.

Le supplément temporel vérifie les exclusions de Theiler sur les indices originaux (5 témoins). Le préfixe explicitement fourni est invariant au suffixe non fourni, et une lacune est refusée sans compaction. Ne jamais appliquer la canonisation non ordonnée à un nuage chronologique. Toute éventuelle implémentation canonique lexicographique avec tirage PCG64 est une autre stratégie que le hash employé ici; elle n'hérite pas directement des performances de ce banc.

## Bruit et limites

À n=768, un bruit indépendant d'amplitude définie dans le protocole modifie les estimations calibrées (médiane absolue 0,67614 canonique, 0,70338 F3 et 0,81527 natif; maxima 3,98881 / 3,87219 / 4,78252). Cette variation ne mesure pas l'erreur dimensionnelle du support bruité : un bruit continu en espace ambiant change le support. Il ne s'agit que de la **sensibilité** comparée à la géométrie latente. Ces cas sont hors des portes principales; aucune donnée expérimentale réelle ou dynamique physique n'est revendiquée.

## Reproductibilité et provenance

Le code et protocole étaient scellés avant DEV, les 56 ajustements et groupes DEV furent scellés et sauvegardés à l'octet près avant ouverture HELD. Le monolithe reste celui de SHA-256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. L'audit indépendant cdist/pseudo-inverse a reproduit les 120 groupes, les calculs et portes par **97 897 assertions**, écart numérique maximal 1,42e−14, portes et prédictions exactement identiques (pas de monolithe importé par cet audit).

Incident de rejeu R0 conservé : six groupes témoins/54 vues exactement reproduits et predictions.json identique; le test byte-to-byte de order.json échoue car sort_keys=True modifie l'ordre des deux clés imbriquées lors du rechargement du JSON. Les 1 440 lignes comparées par clé (groupe,taille,ordre) sont exactement égales. Rejeu documentaire R1 après réserve, script distinct rétablissant l'ordre déclaré reverse puis permute : 54 vues de six familles exactes et quatre fichiers predictions/order/noise/summary identiques à l'octet. Aucun résultat, fit, code gelé ni seuil modifié; le log d'échec original et le rapport R1 sont conservés. Le diagnostic descriptif des frontières, composants et sous-familles avait été spécifié avant réserve.

**Conclusion scientifique:** conserver les instruments d'origine et poursuivre les contrats séparés pour nuages ordonnés/non ordonnés, supports nominaux/retenus et métriques. La propriété structurelle d'invariance peut être qualifiée; ni l'étalonnage général de Levina–Bickel, ni un diagnostic de criticité, ni la référence physique 4 ne sont validés par S80-A.
