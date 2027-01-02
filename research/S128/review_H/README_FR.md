# Contre-audit indépendant S128-H

23 801 assertions, résultats identiques au rejeu. Aucun moteur modifié, aucune fonction de la campagne H importée. Les contrôles recalculent :

- 192 sources primaires ; 96 séries de base régénérées exactement à partir des graines, toutes les marginales et erreurs spectrales des permutations/IAAFT. 3 264 lignes de mesures, 544 cellules de six groupes, dimensions m et tau effectivement utilisées, nombres de vecteurs, stride et exclusions Theiler dans les slots d'origine ; les fenêtres non chevauchantes ne constituent pas nécessairement des échantillons indépendants.
- 36 nuages gaussiens spatiaux de rang connu par SVD, 144 vues et 24 cellules agrégées ; rang du nuage, espace ambiant R8 et dimension physique distincts.
- 54 batteries réelles, 108 champs de voisinage : m effectif, tau, nombre de vecteurs et dépassement éventuel de l'ambiance ; TwoNN historique plafonné à 6, LB à 8 selon la demande, aucun changement des valeurs ni inférence de dimension physique.
- 64 cas de contrôle indépendant des distances et ratios F3 (SciPy cdist, calcul séparé des voisinages) ; LB et TwoNN sur les blancs, AR et sinus bruités et nuages de rang connu, LB sur chaînes historiques et TwoNN blanc historique. Ces recalculs numériques sont des contrôles métrologiques, pas une validation du modèle local.
- S99-A : empreinte intégrale de l'archive historique vérifiée, CRC et 64 fichiers CSV synthétiques critiques comparés à leurs empreintes d'origine. 1 024 indices d'algorithme par chaîne, permutation et blanc régénérés indépendamment, 768 lignes de résultats et 240 cellules agrégées ; aucune nouvelle mesure de dimension spatiale à partir de magnétisation et aucune chronologie physique de Wolff. Les sources historiques ne sont pas republiées par ce contre-audit.

Le blanc gaussien à m=8, n=512, tau=1 et exclusion Theiler de base donne LB 7,626 / 7,140 / 7,240 / 7,022 / 7,302 / 7,487 (six valeurs >4 ; deux dans [6,2;7,2]). Le blanc ne certifie ni une dimension physique autour de 6,7 ni un régime critique. À m=2 les mêmes séquences donnent une médiane 2,036. Sur S99, m8 explicite LB F3 donne médianes 3,665 / 5,489 / 5,909 / 5,569 pour D réseau 2 à 5 ; aucun d_c universel n'est établi. Le test historique est exploratoire, différent d'une mesure physique de Wolff ou d'une reproduction d'un chiffre externe non spécifié.

Reproduction : python s128/root/review_H/audit_H.py --run s128/H/private/first --archive s128/H/private/S99_A_Ising_2D_5D_Public.zip.

Archives H finales : liste exacte de 14 membres publics (13 empreintes), 29 membres privés (28 empreintes) ; CRC, chemins, manifestes et tous les octets comparés à leurs sources locales. Source S99 originale exclue des deux archives, aucun CSV brut redistribué. Contrôle scope.json et rejeu exact scope_replay.json.
