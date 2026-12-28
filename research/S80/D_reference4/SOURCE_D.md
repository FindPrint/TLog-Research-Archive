# Sources primaires et périmètre

- David Tong, *Statistical Field Theory*, chapitre 3, **The Renormalisation Group**: https://www.damtp.cam.ac.uk/user/tong/sft/sfthtml/S3.html ; page de cours https://www.damtp.cam.ac.uk/user/tong/sft/. Le résultat de recherche indexé expose la séparation entre la contribution canonique du changement d'échelle et les corrections du couplage, ainsi que la convention de signe longueur contre énergie. Le PDF a renvoyé HTTP 503; aucune consultation exhaustive du document n'est revendiquée.
- K. G. Wilson et M. E. Fisher, *Critical Exponents in 3.99 Dimensions*, Phys. Rev. Lett. **28**, 240 (1972), https://doi.org/10.1103/PhysRevLett.28.240 ; la page originale APS confirme l'expansion en petite distance à quatre dimensions. Elle ne justifie pas extrapoler quantitativement une boucle à D=2 ou D=6.
- Z. Li, T. Xiao, Z. Zhou, S. Fang, Y. Deng, *Logarithmic Finite-Size Scaling of the Four-Dimensional Ising Model*, Phys. Rev. E **110**, 064139 (2024), https://doi.org/10.1103/PhysRevE.110.064139 ; https://arxiv.org/abs/2408.15230v2. Le résumé original décrit une modification multiplicativement logarithmique de la taille finie à D=4 avec des exposants spécifiques. Ces données ne sont ni récupérées ni évaluées dans S80-D.

## Dérivation indépendante du coefficient canonique

Soit un champ scalaire avec action gaussienne contenant le terme cinétique ∫d^D x (∂φ)^2/2. Sous changement de longueur L→bL, préserver ce terme fixe la dimension canonique du champ Δφ=(D−2)/2 : le jacobien b^D, la dérivée b^-1 et deux champs b^-2Δφ se compensent. L'opérateur φ^p possède alors la dimension canonique p(D−2)/2. Son coefficient u_p se transforme au niveau gaussien par u_p(b)=u_p(1)b^[D−p(D−2)/2]. Pour p=4, c'est 4−D; pour p=6, 6−2D. Il s'agit de la direction linéaire d'un opérateur donné, non de la dimension d'un nuage de points.

Le signe de T_log appliqué à D spatial et n=b est l'opposé de la variation logarithmique **canonique** du couplage quartique:
−ln[u_4(b)/u_4(1)]=(D−4)ln b.
Cette égalité ne contient aucune mesure de confinement, chaos ni stabilité d'un système quelconque. À D=4 la partie canonique s'annule; un petit couplage positif peut encore décroître par corrections non linéaires. Dans notre modèle du/dln b=(4−D)u−u², ceci donne u(b)=u0/(1+u0 ln b) et T_obs=ln(1+u0 ln b)>0 pour b>1; T_log canonique vaut zéro. Le coefficient de correction est normalisé à 1 dans le modèle contrôlé; il dépend de la convention dans une théorie physique. La direction canonique sextique est marginale à D=3, mais l'expérience sextique illustrative ne calcule pas les autres opérateurs générés ni le réglage d'une tricriticité.

Le modèle numérique de S80-D ajoute des lois de couplage explicitement spécifiées et des mesures synthétiques indépendantes. La densité locale unidimensionnelle p(x) ∝ exp(−x²/2−u x^p/p) est un modèle-proxy de fluctuation de Gibbs, **pas** une simulation Monte-Carlo d'un champ en D dimensions ni une dérivation de sa susceptibilité. L'échantillonnage indépendant et l'ajustement séparé sur DEV permettent de tester la prédiction conditionnelle d'un observable; pas de revendication de validation de la théorie universelle de TagPrint.

Source complémentaire de contexte sextique, sans modifier le protocole gelé : X. Dong, B. Horn, E. Silverstein, G. Torroba, *Perturbative Critical Behavior from Spacetime Dependent Couplings*, Phys. Rev. D **86**, 105028 (2012), https://doi.org/10.1103/PhysRevD.86.105028 ; https://arxiv.org/abs/1207.6663, section 4 : étude d'une théorie φ^6 tridimensionnelle et de son flot perturbatif. Notre analogue scalaire isolé ne reproduit pas cette théorie et n'établit pas, à lui seul, une transition tricritique.

Lorsque le coefficient beta contient une partie a u² et une partie c u³, l'intégration de dln u/dt = (4−D) − a u − c u² donne exactement, dans ce modèle,

T_obs(0,t) = (D−4)t + ∫₀ᵗ [a u(s)+c u(s)²] ds.

Le second terme peut changer l'amplitude, le signe ou le seuil apparent du premier. Ce n'est pas une nouvelle formule universelle : il découle de l'équation choisie. Une relation mesurée entre le d_eff d'un observable et la dimension D de l'espace nécessiterait une hypothèse distincte. Inversement, reconstruire un d_eff(s) a posteriori depuis la pente du couplage ne constitue pas une prédiction.
