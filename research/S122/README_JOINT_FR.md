# S122 — identifiabilité directionnelle par acquisition conjointe

## Résultat démontrable sous hypothèses déclarées

Soit p une loi strictement positive sur un alphabet fini, et 0 ≤ r ≤ 1. Le modèle (+) produit X_t indépendamment selon p et Y_{t+1}=X_t avec probabilité r, sinon Y_{t+1} est un tirage indépendant selon p. Les tirages de copie sont indépendants, et p est la loi de départ. Le modèle (−) inverse le rôle de X et Y. La chaîne des états (X,Y) a les transitions
```
P+[(x,y),(u,v)] = p(u) [r 1(v=x) + (1-r)p(v)]
P-[(x,y),(u,v)] = p(v) [r 1(u=y) + (1-r)p(u)]
pi(x,y) = p(x)p(y).
```
Le produit pi est stationnaire, car en sommant les transitions sur le premier état on retrouve p(u)p(v). Le renversement temporel sous pi est P- = diag(pi)^(-1) P+^T diag(pi), donc les diagonales de toutes les puissances sont identiques. Chaque flux marginal est IID de loi p dans les deux modèles, et les observations transversales appariées simultanées ont la même loi p×p. Il en découle que toute statistique d'un seul flux, y compris chacun des 29 estimateurs, a exactement la même distribution sous les deux mécanismes. Ceci ne dit pas que deux réalisations indépendantes ont la même valeur numérique.

Pour deux codages déclarés f,g, le couple (f(X_t),g(Y_{t+1})) suit, sous (+), la loi (1-r) P_f⊗P_g + r P_{f,g}, où P_{f,g} est la Loi de (f(Z),g(Z)) pour Z∼p. Sous (−), ce même couple suit P_f⊗P_g. À décalage opposé les rôles s'échangent. À décalage 0 ou |lag|≥2 les deux lois sont le produit. La covariance orientée vaut
```
Cov_+(f(X_t),g(Y_{t+1})) - Cov_-(f(X_t),g(Y_{t+1}))
    = r Cov_p(f(Z),g(Z)).
```
Le signe peut donc être inversé par un simple codage de capteur. Sans qualification d'orientation, une covariance négative n'identifie pas une opposition physique.

Avec priors égaux, le risque optimal de classification de la paire retardée unique est (1−TV)/2, avec TV = r TV(P_{f,g}, P_f⊗P_g). Pour l'identité des étiquettes : TV = r(1−∑p_i²). Par exemple, K=4 uniforme, r=1, risque = 1/8 pour cette paire unique, mais 1/2 avec deux codages indépendants f=(0,0,1,1) et g=(0,1,0,1). Dans ce dernier cas les attributs transmis sont des bits différents et indépendants : même le processus observé conjoint complet reste IID par construction (les latents des deux bits et tous les tirages frais sont indépendants; le sélecteur de copie n'affecte pas la loi du bit caché).

## Banc exact préspécifié

K∈{2,3,4}, p uniforme/triangulaire/géométrique, r∈{0,1/4,1/2,1}; lags 0,±1,±2, 5 puissances de transition. 120 configurations de codage et 38 062 assertions rationnelles exactes, dont 23 520 vérifications de marges de mots de longueur ≤4, 1 740 égalités de retour, 6 840 cases de couples décalés. Deux exécutions indépendantes du même programme déterministe sont byte-identiques. Voir `joint_results.json`, `joint_direction.py`, protocole et empreintes.

## Portée TLog

- C1–C6 : les 29 champs décrivent ce que l'instrument observe; leur distribution peut être identique malgré une orientation différente.
- C7 : le nul temporel doit préserver la structure marginale sans imposer la direction inter-flux; permutation conjointe et séparée ne testent pas la même hypothèse.
- C8 : plusieurs mécanismes restent indistinguables si les projections ne transportent pas d'information de dépendance.
- C9 : convention de signe, appariement et horloge qualifiés sont indispensables.
- C10 : un nouveau flux ou une acquisition retardée peut lever l'alias, mais pas n'importe quel flux. La meilleure paire dépend du support observable.

Ce résultat ne démontre ni une loi de régime universelle, ni une relation entre dimension spectrale et dimension estimée, ni la référence 4. Il ne justifie pas une moyenne inter-ancres. Le code V3.6.1 n'est pas modifié. Les modèles explicites apportent une complémentarité à la phénoménologie et non une certification causale hors modèle.
