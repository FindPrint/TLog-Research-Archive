# S87-C : identifiabilité du temps sur des coupes transversales

Protocole indépendant des cohortes ECG et de leurs annotations. Pas de changement du monolithe. Le nombre D=1..10 est le nombre de coordonnées déclarées, non une dimension spatiale biologique.

## Témoins exacts
Pour chaque D, X uniformément distribué sur les 2^D sommets binaires, comparer deux mécanismes qui modifient le premier bit avec probabilités 1/20 et 19/20. Les autres bits restent indépendants au temps initial et inchangés. À n'importe quel instant, la loi marginale de X est rigoureusement uniforme sous les deux mécanismes. Une collection de sujets indépendants mesurés une seule fois à chacun des temps est donc non informative sur le mécanisme (risque de Bayes 1/2 avec a priori équilibré). Deux mesures appariées sur un sujet donnent un risque 1/20. Calcul exact et énumération des matrices marginales. Les mêmes états et leur ordre inversé ont exactement le même nuage; toute batterie déterministe agnostique de l'ordre a la même réponse. Deux chronologies arbitraires monotones peuvent ordonner les mêmes états; leur durée n'est pas identifiable à partir du nuage seul.

## Épreuve de pseudotemps
96 instantanés par groupe, D=1..10 coordonnées, ordre systématiquement brassé, deux orientations par nuage. Aucun champ de temps fourni aux méthodes. DEVELOPPEMENT : affine et courbe quadratique; 4 répétitions par D/famille (80 groupes). RESERVE : nouvelles réalisations et familles linear_shift, cubic_monotone, arc, wave, fold, loop; 8 groupes par D/famille (480 groupes, 960 orientations). Bruits de coordonnées 0,005 et 0,05 alternés, orientation/rotation physique aléatoires, mêmes nuages pour les deux labels de sens. L'ancre est une information complémentaire externe indiquant le point de départ, non propagée artificiellement à tous les points. Son absence interdit de choisir le signe avec le vrai temps. Compare PCA non orientée (signe lexical fixé), distance brute à l'ancre, chemin kNN pondéré depuis l'ancre (k sélectionné sur DEV ∈ {4,8,12,16}) et une fausse ancre aléatoire. Connexité requise; abstention si graphe déconnecté. Aucun ajustement sur HELD. La vérité est l'ordre latent, pas l'heure physique.

## Critères avant réserve
- G1 : pour chaque groupe, égalité à l'octet des entrées non ordonnées entre orientations, et moyenne des deux corrélations signées PCA égale à zéro à 1e-12.
- G2 : sur familles ouvertes linéaire et cubique 160 groupes, couverture du graphe ≥95 % et médiane Spearman signée ≥0,80 sur les orientations qualifiées.
- G3 : sur les mêmes familles, la médiane de l'amélioration appariée du graphe sur distance brute doit être ≥0,02 (abstentions comptées comme 0). 2000 rééchantillonnages de groupes, intervalle à 95 % strictement positif.
- G4 : fausse ancre ne doit pas atteindre la médiane du vrai ancrage sur familles ouvertes, écart ≥0,2.
- G5 : transfert difficile (arc, wave, fold, loop) : graphe ≥0,80 et couverture ≥95 % dans chaque famille, pas seulement en moyenne. Les échecs sont attendus si géométrie non injective.
- G6 : toutes les marges du modèle discret exact et son risque 1/20 contre 1/2 sont vérifiés; le changement d'échelle de temps sans changer le nuage n'est pas une mesure de durée physique.

Résultats synthétiques, pas une preuve clinique ni de référence universelle 4. Les indicateurs temporels n'ont pas de définition sur des sujets simplement classés artificiellement. Les deux orientations sont groupées pour l'incertitude; pas deux observations indépendantes.
