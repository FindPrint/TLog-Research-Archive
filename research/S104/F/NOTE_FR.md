# Calibration conditionnelle de la référence par des mesures indépendantes

Supposons que la pente du flot mesurée indépendamment y vérifie y=s(d-R) avec un même s>0 et un même R, dans la famille et sur le support étudiés. Les intervalles de d et y sont **des bornes simultanément valides**. Les erreurs peuvent être dépendantes; l'utilisation de rectangles englobants reste conservatrice mais peut élargir l'ensemble compatible.

Posons x=1/s. Pour chaque observation i, il existe (d_i,y_i) dans son rectangle compatible avec R si et seulement si

    d_i^- - x y_i^+ <= R <= d_i^+ - x y_i^-.

En effet, pour x>0, l'image du rectangle par la forme affine d-x y est exactement l'intervalle ci-dessus. Ainsi, les paramètres communs (x,R) appartiennent à l'intersection des demi-plans et de la déclaration x_min <= x <= x_max. La projection de ce polytope convexe sur R est un intervalle fermé si non vide. Pour chaque paire i,j, sa condition d'existence est

    (y_j^- - y_i^+) x <= d_j^+ - d_i^-.

L'intersection de ces demi-droites donne l'intervalle admissible [x_-,x_+]. L'extrémité inférieure de R se trouve au minimum de max_i(d_i^- - x y_i^+), la supérieure au maximum de min_i(d_i^+ - x y_i^-), sur cet intervalle. Ces extrema sont atteints à une extrémité ou une intersection de droites du même type; c'est le calcul exact du script. L'oracle indépendant énumère les intersections de toutes les frontières de demi-plans et projette les sommets admissibles. Une observation de plus ne peut pas agrandir le polytope. Multiplier y et s par le même facteur positif change x mais pas la projection R, à bornes de x converties.

## Limite d'identifiabilité exacte

Une translation c commune, d' = d+c, R' = R+c conserve y=s(d'-R'). L'intégralité des observations de flot reste identique. Sans une référence métrologique indépendante de la dimension, aucune méthode basée sur ce flot ne peut détecter cette translation. Des mesures plus nombreuses peuvent resserrer l'intervalle autour de la mauvaise référence. Exemple : R=3 et biais géométrique +1 peut produire exactement la référence apparente 4. La méthode ne permet donc pas de « retrouver 4 » par principe.

## Banc exact préfixé

2 400 mondes, 9 600 décisions, 86 400 assertions exactes; aucune exclusion de la vraie référence sous bornes nominales (4 800 décisions). Une translation cachée +1 exclut la référence vraie dans 1 886/2 400 analyses à quatre mesures, puis 2 102/2 400 à huit mesures. À rayon 1/10 et huit mesures, la largeur médiane passe de 0,409 pour le support unilatéral à 0,208 pour le support à deux signes (comparaisons de strates, pas une intervention appariée). À rayon 1/100 : 0,0420 et 0,0210 respectivement. Ces chiffres synthétiques dépendent du générateur et de la déclaration commune s.

Les cinq références discrètes 2,3,4,5,8 servent uniquement à illustrer la projection continue; la vérité 7/2 est volontairement hors de cet ensemble. Même dans le cas nominal, une seule référence discrète compatible mais fausse peut apparaître si la vérité est hors ensemble (44/2 400 à huit mesures). Aucun choix automatique de référence ne doit donc se fonder sur le fait qu'une grille finie contient un seul survivant.

Ce résultat est une caractérisation élémentaire de faisabilité affine, conditionnelle à une loi et à des bornes. Il ne démontre ni la loi du flot, ni la dimension critique universelle 4, ni l'existence de bornes physiques absolues. Des IC95 marginaux ne sont pas de telles bornes. Conserver cette annexe comme instrument expérimental de C8, sans intégration automatique.
