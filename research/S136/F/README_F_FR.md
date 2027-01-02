# S136-F — Résolution, voisinage et question d’acquisition

La donnée manquante n’est pas nécessairement un point supplémentaire. Elle peut être la précision permettant de distinguer les distances entre les points déjà présents.

**Résultat conditionnel.** Si chaque point bonifié `x_i` se trouve à une distance au plus `e_i` de sa position vraie, l’inégalité triangulaire encadre chaque distance paire. Les minima ordonnés (premier et deuxième voisins) sont monotones composante par composante, donc on peut ordonner les bornes inférieures et supérieures. Si `L2 > U1`, la séparation des deux premiers rayons est établie ; si, de plus, le plus petit majorant est celui d’un candidat et que toutes les autres bornes inférieures le dépassent, son identité est établie. Dans le banc d’erreur commune, la même identité suit directement de `L2 > U1`. Lorsque `L1>0`, le rapport appartient à `[max(1,L2/U1), U2/L1]`. Aucune division par epsilon. Une non-séparation signifie **inconnu**, pas égalité physique. Ces résultats ne sont pas des intervalles de confiance de dimension.

32 nuages synthétiques indépendants, 1,2,4,8 coordonnées, 48 et 96 points appariés, cinq résolutions dyadiques. Coordonnées vraies dyadiques avec grille 2^-16 ; acquisition arrondie au pas demandé, erreur commune au plus sqrt(Dambient)*h/2. Oracles des distances carrées entières, 3 840 contrôles Decimal à précision 80 (sous-ensemble de distances), 1 664 autres assertions. Rejeu JSON exact. Les 320 batteries natives TwoNN gardent raw regression, disponibilité et ties ; aucun estimateur remplacé. Les bornes calculées utilisent une marge numérique prudente et les contrôles Decimal sur cas finis ; pas de preuve générale d’arithmétique d’intervalle en float64.

| Pas | Identité du voisin certifiée, n=48 (1 536 lignes) | n=96 (3 072 lignes) | TwoNN disponible (32 mondes, n=96) |
|---|---:|---:|---:|
| 2^-3 |0|0|16|
| 2^-6 |494|777|24|
| 2^-9 |1294|2378|32|
| 2^-12 |1503|2951|32|
| 2^-16 |1536|3060|32|

La fraction certifiée peut diminuer quand n augmente : des voisins plus proches peuvent devenir indiscernables. Par exemple à 2^-9 elle passe de 84,2 % à 77,4 %. Répéter une acquisition exactement identique au pas 2^-3 n’apporte aucune information nouvelle ; la mesure à 2^-9, sur les mêmes positions, permet plus de séparations. Comparaison de supports, pas égalité de coûts. Deux ties exactes subsistent sur le nuage reçu et vrai à n=96 au pas le plus fin ; aucune résolution supplémentaire ne peut départager une égalité vraie sans changer la question ou la mesure.

**Falsification.** Lorsque des déplacements cachés sont ajoutés aux vraies coordonnées, le rayon déclaré n’est plus valide. À n=96, pas 2^-6, 92 identités de voisins certifiées deviennent fausses; la couverture des rayons chute à 1646/3072. À pas 2^-16 la couverture des rayons est 815/3072 bien que l’identification des premiers voisins soit stable dans ce stress. Donc un nombre d’identités certifiées élevé ne garantit ni une précision des distances ni une calibration vraie. Le manque d’information peut exiger une mesure indépendante de la résolution, du référentiel, ou du mécanisme ; aucun automate ne peut toujours choisir le flux optimal face à une perturbation inconnue.

Rejouer `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python witness.py <V3.6.7 .py> sortie.json`. Uniquement données synthétiques. Aucune preuve physique de D, R4, ni avantage prédictif, aucune application médicale.
