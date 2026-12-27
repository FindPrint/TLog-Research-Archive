# Interprétation physique et métrologique
Les lois du banc sont connues avant de calculer les signatures. Elles ne sont pas inférées des classes TLog.

## Transition continue dans une forme normale
Pour p entier positif, b>0, V(x)=−ax²/2 + b x^(2p+2)/(2p+2), le flot de gradient est x'=−V'(x)=ax−b x^(2p+1).
- a<0 : x=0 stable (V''(0)=−a>0).
- a>0 : x=0 instable, x*=±(a/b)^(1/(2p)) stables (V''(x*)=2pa>0).
- a=0 : retour algébrique x(t)=[x0^(−2p)+2pbt]^(−1/(2p)); le taux linéarisé disparaît, mais x reste confiné. Le signe du taux de croissance près de zéro n'est pas un test de divergence.
- À a fixé positif, exponent de relaxation locale −2pa au point non nul. Le paramètre a n'est pas une dimension. Le changement de p donne exponent d'ordre 1/(2p), sans changer le seuil exact a=0. Pour p1, quartique ; p2, sextique ; p3, octique. P ne désigne pas un espace de dimension p.
- Par substitution y=x^(−2p), y'=−2pa y+2pb, solution exacte, pas d'erreur d'intégration du latent hors arithmétique flottante.

## Transition du premier ordre : autre potentiel
V=x^6/6−b x^4/4−a x^2/2, b>0. En notant q=x²>=0, points stationnaires non nuls q satisfaisant a+bq−q²=0.
- Spinodale non nulle a=−b²/4 : deux racines q se rencontrent.
- Coexistence a=−3b²/16, q=3b/4 : V(0)=V(x*)=0, V'' aux deux minima strictement positif. Paramètre d'ordre saute de 0 à sqrt(3b/4) au minimum global.
- a=0 : disparition de courbure au point zéro, distinct de la coexistence. Ce n'est pas le même seuil que dans la forme normale continue.
Ce potentiel est un contre-exemple analytique uniquement, pas une campagne de séries temporelles de coexistence ou d'hystérésis.

## Observation
Le couple (x_a,g_a) avec g_a=x_0crit(t)/x_a(t) donne exactement la même mesure y=x_0crit(t) pour les trois régimes physiques. La valeur g_a varie avec l'hypothèse physique: c'est une construction d'équivalence observationnelle, non une estimation empirique de la distribution d'instruments. Deux copies bruitées mais indépendamment bruitées de y ont la même loi conditionnelle quel que soit a. Avec priors égaux, aucune règle binaire fondée exclusivement sur ces mesures ne peut faire mieux que 50% de risque (sans abstention) pour ±a. Une mesure calibrée du gain casse cette équivalence précise: x=y/g, sur données positives. Un capteur supplémentaire doit donc changer l'observable, non uniquement la précision d'une copie.

## Référence quatre
D spatial est non défini (aucune géométrie spatiale), le nombre de coordonnées de l'état vaut un, l'image d'une trajectoire déterministe positive dans un plongement lisse est une courbe au plus unidimensionnelle, et la mesure échantillonnée avec bruit additif logarithmique en coordonnées retardées a une distribution distincte. Une dimension locale estimée n'est ni p, ni a ni un exposant physique. La comparaison TwoNN/LB est effectuée par méthodes et voies séparées; pas de moyenne entre familles ni de substitution d'un estimateur à un autre. Le banc n'est pas une falsification de l'existence de logarithmes physiques en D=4 ; il teste seulement la prétention d'une règle empirique de décision à r=4 dans ces modèles sans longueur spatiale. La variation n à durée fixe change la cadence, la variation durée à n fixe la cadence et le support physique; quelques contrastes gardent cadence approximative mais pas strictement égale (n−1 intervalles). Il n'y a pas de prétention de factorisation complète. Les calculs d, r, n multipliés/divisés par deux après estimation sont identité arithmétique, pas nouvelles mesures.
