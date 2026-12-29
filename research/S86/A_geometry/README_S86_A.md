# S86-A — Atlas des dimensions intrinsèques et métrologie

## Méthode

112 DEV et 112 HELD indépendants, 14 valeurs de D, 8 répétitions par valeur, 2 familles DEV contre 2 familles HELD nouvelles. Les deux ambiances et les trois budgets sont appariés au sein de chaque groupe; 672 vues par partition. Les points proviennent de supports continus et de produits avec un Cantor binaire de profondeur 32, sans chronologie ni régime dynamique imposé. Les dimensions 3.5/3.75/4.25/4.5 sont des dimensions théoriques asymptotiques du support, pas des dimensions exactes du nuage fini. Le cas D=4 est commun à l'atlas entier et à la zone ciblée. Les transformations orthonormales et le graphe injectif lisse préservent la dimension intrinsèque, mais pas nécessairement le rang linéaire. Les estimands géométriques directs sont distincts des descripteurs de projection (29 champs F3 s57 avec order=unordered). Il n'existe pas ici de propriété de criticité, saturation ou chaos à inférer de 4.

## Estimation directe, calibration DEV et transfert HELD

| Vue | Estimand | Couverture brute | MAE brute | MAE calibrée | Gain apparié | IC95 delta MAE | Exactitude autour de 4 brute |
|---|---|---:|---:|---:|---:|---:|---:|
| high/macro | native_TwoNN | 100.00% | 0.6554 | 0.4072 | 37.87% | [0.1926; 0.3091] | 45.00% |
| high/macro | native_LB | 100.00% | 0.5526 | 0.2467 | 55.37% | [0.2333; 0.3817] | 60.00% |
| high/macro | F3_TwoNN | 100.00% | 0.6722 | 0.4078 | 39.32% | [0.2064; 0.3244] | 50.00% |
| high/macro | F3_LB | 100.00% | 0.7424 | 0.2770 | 62.68% | [0.3719; 0.5610] | 52.50% |
| high/macro | F3_D1_slope | 100.00% | 1.5584 | 0.3340 | 78.57% | [1.0504; 1.4062] | 40.00% |
| high/macro | F3_D2_slope | 100.00% | 1.6316 | 0.5263 | 67.74% | [0.9407; 1.2848] | 40.00% |
| high/meso | native_TwoNN | 100.00% | 0.7012 | 0.4300 | 38.67% | [0.1971; 0.3495] | 47.50% |
| high/meso | native_LB | 100.00% | 0.7284 | 0.2799 | 61.57% | [0.3563; 0.5435] | 42.50% |
| high/meso | F3_TwoNN | 100.00% | 0.6847 | 0.4297 | 37.24% | [0.1814; 0.3316] | 52.50% |
| high/meso | F3_LB | 100.00% | 0.8871 | 0.2774 | 68.72% | [0.5016; 0.7204] | 42.50% |
| high/meso | F3_D1_slope | 100.00% | 1.5889 | 0.4306 | 72.90% | [0.9874; 1.3368] | 40.00% |
| high/meso | F3_D2_slope | 100.00% | 1.6556 | 0.5287 | 68.07% | [0.9577; 1.3057] | 40.00% |
| high/micro | native_TwoNN | 100.00% | 0.9947 | 0.7099 | 28.63% | [0.1694; 0.4080] | 42.50% |
| high/micro | native_LB | 100.00% | 1.0676 | 0.4148 | 61.15% | [0.5292; 0.7817] | 40.00% |
| high/micro | F3_TwoNN | 100.00% | 0.9432 | 0.6506 | 31.03% | [0.1939; 0.3918] | 40.00% |
| high/micro | F3_LB | 100.00% | 1.1710 | 0.3728 | 68.16% | [0.6683; 0.9346] | 40.00% |
| high/micro | F3_D1_slope | 100.00% | 1.6991 | 0.6836 | 59.77% | [0.8629; 1.1812] | 40.00% |
| high/micro | F3_D2_slope | 100.00% | 1.6105 | 0.5269 | 67.28% | [0.9249; 1.2549] | 40.00% |
| low/macro | native_TwoNN | 100.00% | 0.6554 | 0.4072 | 37.87% | [0.1926; 0.3091] | 45.00% |
| low/macro | native_LB | 100.00% | 0.5526 | 0.2467 | 55.37% | [0.2333; 0.3817] | 60.00% |
| low/macro | F3_TwoNN | 100.00% | 0.6530 | 0.3924 | 39.91% | [0.1986; 0.3262] | 57.50% |
| low/macro | F3_LB | 100.00% | 0.7487 | 0.2832 | 62.17% | [0.3755; 0.5608] | 52.50% |
| low/macro | F3_D1_slope | 100.00% | 1.5421 | 0.3361 | 78.21% | [1.0372; 1.3865] | 40.00% |
| low/macro | F3_D2_slope | 100.00% | 1.6214 | 0.5272 | 67.48% | [0.9276; 1.2727] | 40.00% |
| low/meso | native_TwoNN | 100.00% | 0.7012 | 0.4300 | 38.67% | [0.1971; 0.3495] | 47.50% |
| low/meso | native_LB | 100.00% | 0.7284 | 0.2799 | 61.57% | [0.3563; 0.5435] | 42.50% |
| low/meso | F3_TwoNN | 100.00% | 0.6679 | 0.4262 | 36.19% | [0.1623; 0.3184] | 55.00% |
| low/meso | F3_LB | 100.00% | 0.8860 | 0.2736 | 69.12% | [0.5048; 0.7247] | 42.50% |
| low/meso | F3_D1_slope | 100.00% | 1.5682 | 0.4297 | 72.60% | [0.9708; 1.3133] | 40.00% |
| low/meso | F3_D2_slope | 100.00% | 1.6429 | 0.5403 | 67.11% | [0.9333; 1.2808] | 40.00% |
| low/micro | native_TwoNN | 100.00% | 0.9947 | 0.7099 | 28.63% | [0.1694; 0.4080] | 42.50% |
| low/micro | native_LB | 100.00% | 1.0676 | 0.4148 | 61.15% | [0.5292; 0.7817] | 40.00% |
| low/micro | F3_TwoNN | 100.00% | 0.9348 | 0.7067 | 24.40% | [0.1160; 0.3427] | 42.50% |
| low/micro | F3_LB | 100.00% | 1.1673 | 0.3971 | 65.98% | [0.6474; 0.9004] | 40.00% |
| low/micro | F3_D1_slope | 100.00% | 1.6901 | 0.7083 | 58.09% | [0.8297; 1.1394] | 40.00% |
| low/micro | F3_D2_slope | 100.00% | 1.5982 | 0.5487 | 65.67% | [0.8923; 1.2190] | 40.00% |

## Comparateurs supervisés

| Vue | Simple rang/PCA | Simple+géométrie | Simple+projection29 | Tous | Gain géométrie | Gain projection29 |
|---|---:|---:|---:|---:|---:|---:|
| high/macro | 0.4430 | 0.1817 | 0.5217 | 0.2253 | 59.00% | -17.76% |
| high/meso | 0.4411 | 0.1920 | 0.4832 | 0.2010 | 56.48% | -9.54% |
| high/micro | 0.4743 | 0.2773 | 0.5044 | 0.2890 | 41.55% | -6.34% |
| low/macro | 0.3404 | 0.1582 | 0.3939 | 0.1931 | 53.51% | -15.72% |
| low/meso | 0.3387 | 0.1661 | 0.4060 | 0.2001 | 50.96% | -19.86% |
| low/micro | 0.3510 | 0.2301 | 0.3582 | 0.2175 | 34.43% | -2.08% |

**14/24 portes primaires**, définies avant HELD; toutes les gates sont détaillées dans summary.json. Ne pas confondre une régression empirique sur labels de support avec une mesure autonome ou une loi générale.

## Atlas numérique autour de 4 et jusqu'à 10

Médiane [Q25;Q75], valeurs F3 géométriques brutes macro. Les nombres ne constituent pas des intervalles de confiance de dimension physique.

| D vrai | Low TwoNN | Low LB | High TwoNN | High LB |
|---:|---:|---:|---:|---:|
| 1 | 0.992 [0.956;1.006] | 1.006 [0.997;1.018] | 0.986 [0.940;0.997] | 0.999 [0.993;1.002] |
| 2 | 1.971 [1.885;2.081] | 1.886 [1.866;1.929] | 1.900 [1.880;1.967] | 1.912 [1.896;1.944] |
| 3 | 2.900 [2.721;2.969] | 2.764 [2.684;2.862] | 2.815 [2.712;2.946] | 2.797 [2.760;2.846] |
| 3.5 | 3.097 [2.970;3.214] | 3.273 [3.202;3.328] | 3.231 [3.093;3.349] | 3.254 [3.197;3.399] |
| 3.75 | 3.496 [3.271;3.656] | 3.421 [3.372;3.534] | 3.518 [3.401;3.647] | 3.466 [3.371;3.545] |
| 4 | 3.743 [3.690;3.846] | 3.480 [3.469;3.545] | 3.593 [3.546;3.720] | 3.529 [3.492;3.582] |
| 4.25 | 3.831 [3.788;4.033] | 3.592 [3.530;3.688] | 3.958 [3.785;4.065] | 3.578 [3.539;3.643] |
| 4.5 | 4.186 [3.899;4.232] | 4.149 [4.051;4.226] | 4.059 [4.000;4.151] | 4.178 [4.009;4.233] |
| 5 | 4.388 [4.243;4.492] | 4.352 [4.289;4.504] | 4.357 [4.260;4.597] | 4.311 [4.246;4.417] |
| 6 | 5.176 [4.959;5.300] | 5.092 [4.964;5.297] | 5.325 [5.164;5.461] | 5.177 [5.051;5.376] |
| 7 | 5.965 [5.852;6.340] | 5.840 [5.595;6.084] | 5.889 [5.751;6.053] | 5.825 [5.683;5.999] |
| 8 | 6.764 [6.347;7.117] | 6.634 [6.284;6.835] | 6.533 [6.384;7.245] | 6.590 [6.260;6.871] |
| 9 | 7.258 [7.083;7.921] | 7.176 [6.934;7.401] | 7.295 [7.108;7.599] | 7.232 [6.884;7.460] |
| 10 | 7.972 [7.713;8.469] | 7.802 [7.492;8.133] | 7.914 [7.601;8.350] | 7.795 [7.450;8.131] |

## Classes, familles et ablations exploratoires

Nombre d'ajouts meilleurs que la base et de retraits améliorant le modèle complet, sans optimisation sur HELD.

| Vue | Famille | Ajouts | Retraits |
|---|---|---:|---:|
| high/macro | H4 | 1/4 | 4/4 |
| high/macro | H8 | 2/8 | 5/8 |
| high/macro | typed | 9/23 | 12/23 |
| high/macro | individual | 11/29 | 15/29 |
| high/meso | H4 | 1/4 | 4/4 |
| high/meso | H8 | 1/8 | 5/8 |
| high/meso | typed | 9/23 | 16/23 |
| high/meso | individual | 10/29 | 20/29 |
| high/micro | H4 | 0/4 | 3/4 |
| high/micro | H8 | 0/8 | 3/8 |
| high/micro | typed | 9/23 | 11/23 |
| high/micro | individual | 10/29 | 12/29 |
| low/macro | H4 | 0/4 | 3/4 |
| low/macro | H8 | 1/8 | 4/8 |
| low/macro | typed | 6/23 | 15/23 |
| low/macro | individual | 7/29 | 18/29 |
| low/meso | H4 | 0/4 | 4/4 |
| low/meso | H8 | 2/8 | 5/8 |
| low/meso | typed | 9/23 | 14/23 |
| low/meso | individual | 13/29 | 17/29 |
| low/micro | H4 | 1/4 | 1/4 |
| low/micro | H8 | 1/8 | 1/8 |
| low/micro | typed | 8/23 | 11/23 |
| low/micro | individual | 10/29 | 11/29 |

## Qualification et limites

Les 29 champs projetés, leurs masques/statuts, dispersions interquartiles et sources partagées sont conservés dans les données et dans summary.json. Ils ne sont pas 29 dimensions fractales comparables, et une grandeur temporelle (Lyapunov, ralentissement) ne reçoit pas de signification dynamique en l'absence d'ordre. La qualification de C7 ici se limite à une permutation inverse de l'ordre du même nuage et ne prétend pas fournir un modèle nul universel. La dimension physique D, la dimension ambiante, le rang, PCA95 et les estimations locales ne sont jamais assimilés. Le cap canonique S80 pour TwoNN/LB est testé; F3-D2 utilise son cap historique et une pente unique, pas un plateau, et n'est pas garanti invariant à l'ordre. F3-D1 est également une pente de portée finie sur sous-échantillon canonique; les comparaisons natives/F3 ont des métriques distinctes (Euclidienne vs standardisation par colonne). Les seuils d'acceptation autour de 4 ne sont pas des classes physiques. Les répliques imbriquées de tailles et ambiances ne sont pas indépendantes; l'IC apparié 2000 bootstrap utilise un seul couple de scores par groupe et par vue. Les six comparaisons de vue restent distinctes.

## Figures

- atlas_1_10D.png : médianes et IQR de 1 à 10, six vues, diagonale idéale.
- reference_4.png : résidus bruts et calibrés autour de 4.
- ambient_rank.png : D, dimensions ambiantes, rang et témoins de covariance, sans dessin trompeur en 10 dimensions.

## Rejouabilité

V3.3.0 gel exact SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3. Le kit préheld est inclus. Monolithe exact à placer au chemin attendu par run.py, s85/shared depuis la racine projet. Python, NumPy, scikit-learn, matplotlib. python run.py held vérifie le pré-gel avant calcul. python run.py replay reproduit exactement les prédictions. python analyze.py produit summary.json et les figures. python audit.py : 5527 assertions, 14 groupes régénérés exactement. Les données publiques sont toutes synthétiques.
