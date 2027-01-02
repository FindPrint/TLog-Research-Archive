# S128-I — Dimension du plongement et dimension critique physique
Un contrôle théorique directement lié à l'audit externe signalé par TagPrint : un estimateur local de dimension d'un nuage de Takens observe une distribution dans un espace de plongement choisi, pas automatiquement la dimension spatiale du système. 

Soit x un AR(1) gaussien stationnaire, |φ|<1 et innovation de variance q>0. À retard τ entier, le sous-échantillon a un coefficient z=φ^τ et variance S=q/(1−φ²). Pour un vecteur de m coordonnées retardées,

\[
\Sigma_{ij}=S z^{|i-j|},\quad \det(\Sigma)=S^m(1-z^2)^{m-1}>0.
\]

En effet, le premier terme a variance S et chaque terme suivant conditionné au précédent a variance S(1−z²) indépendante de l'histoire ; la transformation triangulaire des innovations a déterminant 1. La densité gaussienne est donc non dégénérée et absolument continue sur R^m. Sa dimension de support et sa dimension d'information sont m. Cela reste vrai pour φ=0 (bruit blanc), et même pour φ très voisin de 1 tant que |φ|<1 et q>0, quoique la géométrie finie devienne très anisotrope. Si le processus est déterministe x_t=±x_(t−1) avec amplitude/état initial aléatoire, la covariance retardée est au contraire de rang un. Un signal constant exact est non estimable par de nombreux instruments ; ne pas le convertir en dimension choisie. 

**Point critique :** pour cette famille bruitée, prendre d=dimension de support du plongement et n>1 fait changer le signe de (d−4)ln n exactement quand m franchit 4, même sans modifier le processus. Un tel franchissement ne teste donc pas une dimension critique physique indépendante. En échantillon fini, Levina–Bickel/TwoNN peuvent sous-estimer ou surestimer cette dimension ; le résultat exact n'est pas un chiffre prédit de LB à m=8.

Banc exact : 840 configurations (m1–10, τ1–4, sept φ et trois variances q), 72 cas déterministes et 9 444 assertions ; déterminants rationnels et mineurs principaux calculés indépendamment de la formule, deuxième rejeu exact. 252 configurations ont m<4, 84 m=4 et 504 m>4, par construction. Il ne s'agit pas d'une fréquence observée de régimes.

Pour Ising, distinguer D spatial, m de Takens, dimension géométrique/statistique estimée, dynamique physique et horloge algorithmique du Wolff. La présence d'une dimension critique supérieure D=4 peut être testée dans des familles théoriques ou observables physiques indépendantes en fonction des tailles (correlations spatiales, susceptibilité, couplage sans dimension, etc.), pas en interprétant automatiquement le niveau d'un estimateur de plongement sur une seule trace scalaire m(t). Comparer bruit blanc et substituts avec même m, τ, n, cadence et normalisation ; l'étude H évalue empiriquement ce contrôle. Aucune modification de TLog ou référence 4, aucune conclusion sur le chiffre externe 6,7 sans données et paramètres identiques.

Contre-audit indépendant : 43 548 contrôles par élimination Bareiss, rang pivot et congruence innovations, y compris le rejeu. La covariance de rang un est celle d'un **ensemble** d'états initiaux aléatoires ; une trajectoire déterministe unique peut n'avoir qu'un ou deux points distincts, et une amplitude initiale discrète n'implique pas une dimension d'information unitaire. Pour φ=−1, la stationnarité de la loi suppose une amplitude symétrique. Ce n'est donc pas une prédiction de dimension fractale d'une série déterministe finie. Voir `review_I`.
