# S69-B — dimensions géométriques, dynamiques et instruments distincts

## Conclusion
La dimension de la mesure n'est pas un exposant de stabilité. Les résultats montrent que des estimateurs peuvent être proches d'une dimension entière ou fractionnaire connue, tout en franchissant le seuil 4 lorsque la dynamique ou la représentation change. Ces tests ne démontrent ni une nouvelle classe physique ni l'universalité de T_log. Le monolithe V3.2.5 reste intact.

## 1. Vérité géométrique indépendante
Cubes uniformes et produits Cantor × cubes indépendants, D=2,3.5,4,4.5,6. Le Cantor symétrique à deux contractions de rapport 1/4 et probabilités égales a D0=D1=D2=ln(2)/ln(4)=0.5. À l'échelle 4^−j, les 2^j intervalles ont chacun masse 2^−j ; le produit avec k uniformes donne 4^(kj)2^j cellules équimassiques. Les trois dimensions de Rényi se déduisent directement de cette identité, 40/40 vérifications exactes de niveau j1–8 à erreur <1e−12. Il s'agit d'une vérité asymptotique de mesure, pas de la dimension d'un ensemble fini (qui, comme ensemble de points isolés, a dimension 0). La construction flottante à 20 niveaux est une approximation contrôlée, non une preuve à résolution infinie.

40 groupes DEV et 60 HELD disjoints, 100 nuages indépendants, 1 800 vues de nuage de 256/512 points (7 vues ×2 budgets, plus deux vues Theiler2 ×2), 120 batteries temporelles natives distinctes. L'ensemble du banc est synthétique, sans données personnelles. Les vues appariées ne sont pas des groupes indépendants. 7 mesures séparées, aucune moyenne inter-ancres : LB natif, F3 TwoNN, D1, D2, comptage PCA95 brut (non estimand D), kNN global indépendant et pente corrélation indépendante. Le kNN indépendant est un comparateur à correction k−2 et peut être biaisé; ses résultats ne valent pas vérité. F3 standardise par colonne et applique ses propres cap/stride; les mesures n'ont donc pas toutes la même métrique ni le même support.

## 2. Exactitude et seuil 4
Sur 120 vues iid réservées par estimateur (n256/512 × 5 familles ×12), toutes valeurs disponibles. Critères préfixés : disponibilité≥95% ; 80% des profils à |d−D|≤0.5 ; signe d−4 correct à ≥90% pour D différent de 4, à D4 bande ±0.5 à 80%.

| Mesure | Groupes famille×budget conformes précision /10 | Conformes signe/tolérance /10 |
|---|---:|---:|
| LB natif | 7 | 9 |
| F3 TwoNN | 8 | 9 |
| F3 D1 | 2 | 6 |
| F3 D2 | 2 | 6 |
| PCA95 brut | 10 | 8 |
| kNN indépendant | 2 | 6 |
| corrélation indépendante | 4 | 6 |

La précision PCA95 est un effet du seuil ±0.5 : le comptage est entier et retrouve les facteurs ambiants, y compris D=3.5→4 et D=4.5→5. Il ne mesure pas une dimension fractale. À n512, biais LB D3.5 +.012, D4 −.235, D4.5 −.198, D6 −.619 ; TwoNN −.057, −.170, −.047, −.772. Même dans ce banc favorable, les biais dépendent de l'estimateur et de la dimension. D1/D2 F3 sont notamment des pentes à échelle finie : D4.5 donne des biais −.867 et −.925 à n512.
À n512 sur LB, référence 2 donne 58/60 signes positifs, référence 4 en donne 24/60, référence 8 zéro. Doubler d à référence 4 donne 58/60 et diviser le d par deux donne zéro ; diviser la référence par deux et la doubler respectivement produit les mêmes signes. Algébriquement sign(a d−r)=sign(d−r/a) pour a>0. Ce test illustre une dépendance de la convention, pas un régime physique, même lorsque la géométrie est connue. Les 1 050 cellules ref2/4/8 ×5 transformations ×7 mesures ×2 budgets ×5 familles sont archivées. Pour n>1 le logarithme positif ne change pas le signe ; seuls les signes ont été comparés ici, pas la validation de la forme logarithmique.

## 3. Contrôles appariés, nulls et support
N512 HELD, même géométrie et mêmes points, permutation : LB exactement invariant, TwoNN bascule le signe 7/60. Le contrôle indépendant kNN est invariant jusqu'à erreur 1.33e−15 et la corrélation indépendante exactement. N256 TwoNN max écart 3.11e−15 sur les 100 groupes; n512 100/100 différences >1e−12 et max 1.346. Le stride F3 sélectionne des sous-ensembles différents lors de l'ordre d'entrée; la permutation ne modifie pas l'information totale. Formalisation du cap, pas preuve de changement intrinsèque. Tri : 9/60 signes TwoNN basculent à n512, LB 0.
Anisotropie diagonale facteur100 (bi-Lipschitz, D asymptotique inchangée) : LB 24/60 signes changés à n512, PCA95 48/60, TwoNN zéro ici, car sa métrique standardisée par colonne élimine l'anisotropie. La duplication remplace la deuxième moitié par les répétitions de la première : l'effectif indépendant diminue, mais aucune nouvelle structure n'est ajoutée. LB et kNN indépendant refusent les 200/200 vues doublées. TwoNN refuse toutes les 100 vues n256 doublées, mais aucune des 100 n512 doublées : stride2 retient un exemplaire de chaque paire de doublons. Le résultat n'est donc pas comparable sans contrat de support. Les 500 refusals géométriques sont tous associés à cette manipulation ; zéro warning capturé pour le principal. Pour l'ajout d'une dimension gaussienne de faible amplitude et la projection qui supprime une coordonnée, la vérité géométrique peut réellement changer, et la dimension asymptotique n'est pas confondue avec une invariance à bruit.
Les seuils 95% des différences absolues DEV sont séparés par estimateur, budget et type de nuisance. Des résistances locales ne prouvent pas une invariance universelle : par exemple LB anisotropie dépasse son propre seuil dans 6/60 (n512), TwoNN permutation dans 1/60, F3 D2 permutation 7/60. Pour LB duplication nulle non calculable (refus), aucun succès imputé. Le diagnostic de référence d−D par famille utilise les extrêmes empiriques (quantiles 0 et 1, n≤8) dans le script gelé, non une borne 95% robuste. Tous les seuils et effectifs observés sont dans CALIBRATION.json. Les seuils faibles échantillons descriptifs ne garantissent pas 5% de fausses alertes global ni p-valeurs physiques.
Tri de la même projection, mêmes scalaires, sans temps physique : les simulations iid, permutées et triées sont distinctes des dynamiques réelles contrôlées ci-dessous. ACF1 et énergie différence détectent 20/20 groupes triés au seuil de différence DEV; de nombreux champs natifs aussi, p.ex. MaxLyapunov, TwoNN, Higuchi, Hurst, D1 20/20, mais FisherInfo 1/20, visibilité 3/20. Les statuts non estimables, catégories et seuils non calibrables sont conservés (CorrelationD2 et SpectralDimension en particulier). Aucun gain unique des contradictions par rapport aux comparateurs directs n'est établi.

## 4. Complément indépendant : deux dynamiques sur un tore uniforme D=4
Autre protocole gelé prospectivement avant consultation des scores principaux, 16 DEV +24 HELD, groupes neufs. Rotation irrationnelle coordonnée (isométrie sur tore, exposant de Lyapunov 0) contre application doublante x→2x mod1, dérivée 2 presque partout, exposant ln2 par itération. Les deux applications préservent la mesure de Haar du tore 4D. La construction symbolique à fenêtres glissantes de 45 bits simule les projections finies des expansions binaires d'états initiaux; elle évite le collapse flottant d'une itération répétée. Pas d'unité de temps physique. On observe des trajectoires finies dépendantes, et les estimateurs utilisent les coordonnées euclidiennes du tore (avec couture); ils ne sont pas des estimations directes de l'exposant exact. Une rotation à incréments fixes est une isométrie même si l'on ne prouve pas ici l'indépendance rationnelle de tous les incréments. 160 vues de nuage et 80 batteries qualifiées retenues (plus 40 diagnostics redondants sans horloge, utilisés seulement pour simples comparateurs). Pas de fusion avec les 100 groupes géométriques.
Résultats réservés n256, géométrie sans Theiler, mêmes vérités D=4 :

| Mesure | Rotation λ=0 (positifs/n, MAE_D) | Doublante λ=ln2 (positifs/n, MAE_D) |
|---|---:|---:|
| LB | 12/12, .1443 | 0/12, .3354 |
| TwoNN F3 | 0/12, 1.3375 | 2/12, .4179 |
| D1 F3 | 0/12, .9061 | 0/12, .8734 |
| D2 F3 | 0/12, 1.3718 | 0/12, .8702 |

La direction du signe LB est ici exactement opposée à l'interprétation « d>4 = chaos ». Ne pas tirer une règle inverse universelle de ce petit banc. MaxLyapunov natif sur la projection 1D, déclaré par itération, ne retrouve pas l'exposant : 24 valeurs disponibles, 12/24 bonnes classifications au seuil indépendant ln2/2, MAE .34315. Les comparateurs ACF1 et énergie des différences (seuils appris DEV) ont 24/24 bonnes classifications. Cela ne signifie pas que l'autocorrélation mesure universellement le chaos; elle distingue ces deux applications. Pente locale, dimension, stabilité de trajectoire et diversité de mesure restent séparées.
Protocole au départ proposait les trois natures de tests, mais n'avait pas fixé une adoption physique pour ce complément de faible effectif; aucune recommandation de changement.

## Intégrité
Source SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Premier gel syntaxique rejeté avant toute génération (n dupliqué corrigé en n_pairs); preuves originales intactes, R1 gelé, CALIBRATION et DYN_CAL gelés avant réserves correspondantes. Aucun score réservé n'a servi à construire les seuils. Le script initial, protocole et erreur sont conservés. Le complément dynamique s'appuie sur le même monolithe gelé, aucun changement de code de l'outil.

Reproductibilité : 4/4 groupes géométriques et 2/2 groupes de dynamiques rejoués intégralement octet pour octet, scores principaux et dynamiques restaurés exactement par SHA. Les contrôles de portabilité matérielle distincts ne sont pas réalisés ici.
