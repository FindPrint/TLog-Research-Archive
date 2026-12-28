# S79-C : référence commune, calibration et identifiabilité

## 1. La réunion des échelles ne suffit pas

Soit une famille de mesures y_j avec référence propre r_j, dans son unité mesurée. Une reparamétrisation affine à pente positive a_j envoie y_j à y'_j=a_j y_j+b_j, et la référence à r'_j=a_j r_j+b_j. Alors sign(y'_j-r'_j)=sign(y_j-r_j). Pour n'importe quel nombre c, le choix b_j=c-a_j r_j force toutes les références r'_j à c, sans modifier un seul verdict ni créer d'information.

Cette égalité n'est pas une critique de la valeur 4 en elle-même. Elle montre ce qu'il faut **ajouter** : une calibration externe qui fixe l'origine et l'unité de chaque mesure et rend le nombre 4 comparable. Une référence commune obtenue seulement en renommant ou normalisant les seuils n'est pas une découverte. Les ancres mesurant une rugosité, une corrélation, un taux de relaxation, un exposant local ou un témoin nul n'ont pas une unité commune par défaut.

S79-C fixe un estimand géométrique de dimension intrinsèque par construction extérieure : la population est une image d'un domaine ouvert de R^d par une immersion régulière de rang d. Les quatre estimations locales directes sont seules calibrées vers cette vérité identifiable. Les 29 champs F3 de la réponse temporelle sont conservés chacun sous sa qualification propre; ils ne sont pas alignés artificiellement sur d. Aucun âge, mesure de chaos ni saturation énergétique n'est inféré de leur signe.

## 2. La dimension et le seuil dynamique sont deux choses

Dans l'exemple dynamique contrôlé, une coordonnée satisfait

    dx_1/dt = μ x_1 - b x_1^(p+1), dx_j/dt=-x_j pour j≥2.

La matrice jacobienne à l'origine a les valeurs propres μ,-1,...,-1. Pour μ<0 l'origine est localement asymptotiquement stable; pour μ>0 elle est instable. Le cas μ=0 n'est pas utilisé comme étiquette de classification. Selon b, p et l'amplitude, la réponse à temps fini peut se saturer et un système dont l'origine est instable peut avoir des trajectoires bornées. Il ne s'agit pas d'une définition du chaos.

La géométrie des conditions initiales peut être identique pour les deux signes de μ; elle a exactement la dimension d indépendamment du spectre local. Si chaque groupe contient deux systèmes opposés et que toutes les variables visibles d,n et L sont égales, tout classificateur déterministe fondé exclusivement sur ces variables produit la même probabilité p pour les deux étiquettes, et la meilleure erreur de classification (hors randomisation) est 1/2. La perte de Brier moyenne est (p²+(1-p)²)/2=(p-1/2)²+1/4 ≥1/4. Aucune référence numérique ne lève cette non-identifiabilité.

Ce n'est pas un argument contre toute relation dimension-dynamique dans un domaine physique précis; c'est un contre-exemple à une équivalence universelle sans hypothèses supplémentaires. Obtenir un meilleur score avec des séries réellement dépendantes de μ reste une question de mesure distincte.

## 3. n, L et la fonction de taille

Le nombre n de points observés, la taille physique L/L0 du support spatial et la dimension d sont distincts. Dans cette campagne L est une échelle de longueur du nuage exprimée dans les unités L0=1, non une longueur de corrélation ni une taille de réseau thermodynamique. Multiplier L sans changer d n'est pas une transition physique.

Pour une fonction g(n)>0, T_r=(d-r)g(n) garde le signe de d-r à d constant. On a exactement T_r=T_s+(s-r)g(n). Donc si un modèle possède déjà g(n), remplacer la référence s par r ne change pas l'espace vectoriel engendré par g(n) et T. Des différences pour Ridge/logistique régularisée peuvent provenir du changement d'échelle, de la pénalité et de la représentation; elles ne démontrent pas une valeur physique unique. Un apprentissage libre de r sur DEV n'est qu'un choix exploratoire et ne vaut pas validation indépendante.

Le protocole compare plusieurs formes de g sur quatre tailles DEV et quatre tailles HELD distinctes, rapporte les gains mesurés et ne déplace pas 4 après réserve. Il conserve deux contrôles transversaux : C7 désigne ici le nul statistique d'une absence de pulse sous un bruit gaussien déclaré; C8 sépare les qualifications de calibration instrumentale et d'extrapolation du support géométrique. Un « passage du nul » n'est pas une preuve de régime ni de causalité.

Le monolithe et les textes théoriques de référence ne sont jamais modifiés par cette campagne.
