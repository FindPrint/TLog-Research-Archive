# S18 — Témoins stochastiques à effectif fini et interaction d'ordre supérieur

Campagne synthétique indépendante pré-gelée, graine OS 996647736. 1 792 banques indépendantes, quatre familles de nuisances, deux entièrement réservées. Cible connue par construction : injection d'un terme de parité log-linéaire d'ordre 3 ou 4, non une causalité physique. Les témoins contiennent des moments inférieurs aléatoires, des mélanges de régimes inférieurs, des gains communs, du bruit et des lacunes. L'absence de terme injecté n'implique pas nécessairement l'absence d'interaction statistique apparente après mélange et mesure. Ce banc teste ce risque de confusion. Les conditions sont plus exigeantes que le nul exactement équilibré de S17.

La référence conditionnelle exacte utilise les tables de contingence de signes de taille 2^k. Toutes les tables entières du déplacement de parité alterné conservent chaque marge d'ordre k−1 ; leur loi conditionnelle log-linéaire sans terme d'ordre k, sous indépendance des observations, a des poids proportionnels à l'inverse du produit des factorielles. La p-valeur bilatérale somme les poids inférieurs ou égaux à celui de la table observée. Une seconde référence estime par IPF la loi de maximum d'entropie sous marges inférieures, avec pseudocomptage 0,5. La calibration empirique reste nécessaire sous bruit/mélanges, car les hypothèses idéales ne sont pas garanties. Le moment absolu brut et le score simple appris avec ces informations servent de comparateurs.

Le seuil de chaque méthode est le maximum des scores des témoins de calibration ; alerte strictement supérieure. Le critère de type-I exige une borne Clopper–Pearson unilatérale 95 % ≤5 % sur toutes les banques négatives tenues à l'écart et une borne simultanée 97,5 % ≤5 % dans chacune des deux familles. Les unités sont les banques, non les mesures ou fenêtres. Les deux contrastes principaux exigent en plus que les deux méthodes passent le gate et une augmentation de puissance ≥2 points avec IC97,5 % inférieur strictement positif. Pas de changement des seuils.

## Banque complète (sans batterie native systématique)

512 témoins négatifs et 256 positifs tenus à l'écart, 256 témoins par famille.

| Méthode | FP/512 | TP/256 | Borne FPR 95 % | Gate type-I (incluant familles) |
|---|---:|---:|---:|---|
| Moment brut | 4 | 5 | 1,779 % | Oui |
| Exact conditionnel | 0 | 15 | 0,583 % | Oui |
| IPF maxent | 0 | 6 | 0,583 % | Oui |
| Simple appris | 1 | 17 | 0,923 % | Oui |

Exact moins moment brut : ΔTPR +3,906 points, IC97,5 % [0 ; +7,8125]. Supériorité non démontrée au critère strict (borne touche zéro). Les quatre gates de type-I passent sur ce banc, mais la puissance est faible (exact 5,86 %, IPF 2,34 %, simple 6,64 %). L'exact conditionnel détecte 15 positifs d'ordre 3 et aucun d'ordre 4 ; IPF 6 et 0. Sur les 1 792 banques, 913 ensembles conditionnels contiennent une seule table admissible, ce qui peut imposer une p-valeur égale à 1 et supprimer la puissance. Quatre IPF ne convergent pas : N/A conservé, score d'alerte nul. Les bornes CP, p-valeurs binomiales descriptives, seuils et résultats par degré/famille sont archivés.

## Sous-banque native appariée en budget

Sous-banque prédéfinie 432 cas ; 96 train, 128 calibration, 208 test (160 négatifs, 48 positifs). Batterie native de 29 emplacements sur le produit analogique synchronisé cible, seul segment complet contigu original de longueur ≥64, sans interpolation ni compaction. Le modèle simple reçoit aussi les statistiques et la métadonnée de ce segment. Une batterie non applicable reste N/A. Ce n'est pas un test des quatre profils marginaux de S17. 178 batteries applicables (53 train, 74 cal, 51 test) ; 157/208 cas test indisponibles pour la batterie, néanmoins inclus dans tous les dénominateurs.

| Méthode | FP/160 | TP/48 | Borne FPR 95 % | Gate type-I (incluant familles) |
|---|---:|---:|---:|---|
| Moment brut | 44 | 19 | 33,904 % | Non |
| Exact conditionnel | 0 | 7 | 1,855 % | Oui |
| IPF maxent | 0 | 4 | 1,855 % | Oui |
| Simple appris | 3 | 5 | 4,774 % | Non |
| Simple + toutes C1–C4 | 3 | 5 | 4,774 % | Non |
| C4 indirecte | 2 | 4 | 3,882 % | Non |
| Profil natif + métadonnées seulement | 9 | 0 | 9,610 % | Non |

Le nul brut échoue sur la calibration réduite : seuil 0,619 contre 0,980 dans la banque complète (pas de retuning ni pool des deux). Les méthodes simple et toutes classes ont les mêmes résultats : les deux passent la borne globale mais échouent au gate par famille (8,741 % et 6,769 %). L'exact et IPF ont zéro alerte dans chaque famille de 80 témoins, borne 97,5 % 4,506 %, seuls 2/79 modèles à franchir les gates. Aucune détection d'ordre 4 pour exact/IPF/simple/enrichi. Δ puissance toutes classes moins simple 0, IC97,5 % [0;0], aucun gain ni adoption. Les 15 sous-ensembles et 29 ajouts/retraits individuels restent secondaires (aucune autre variante ne passe le gate). La dimension spectrale physique est absente de tous les profils réservés ; D2 seulement 3/208. Le nombre de cas non calculables ne peut être masqué ni assimilé à un verdict négatif.

## Conclusion et audit

La calibration stochastique et les références conditionnelles réduisent les fausses alertes dans ce banc difficile. Leur puissance est cependant limitée, spécialement ordre 4, et aucune supériorité incrémentale de la batterie native n'est établie. Ne pas déclarer une cinquième classe, une causalité ou une loi universelle. Deux contrastes primaires, aucun adopté ; les gates de type-I sont des propriétés empiriques des méthodes/échantillons définis, non une garantie universelle.

Rejeu cache réussi sur les 1 792 banques : signaux, masques, tables conditionnelles, IPF, segments intacts, vérités, ajustements et seuils, scores et métriques exactement régénérés. Modification des labels test laisse les scores inchangés. Les 178 batteries calculées restent archivées, non recalculées lors de ce rejeu. Voir replay_verification.json et les 1 792 checkpoints, registre des empreintes dans results.json. Aucun code historique ni noyau modifié.
