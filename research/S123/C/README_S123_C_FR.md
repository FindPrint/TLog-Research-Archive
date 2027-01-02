# S123-C — Invariance du référentiel, dimension 1D–10D et référence conditionnelle
## Conclusion
La bonne question n'est pas « le 4 résiste-t-il toujours ? » mais **quelle observable, quelle référence et quel référentiel sont définis ?** Une rotation euclidienne exacte ne change pas la géométrie sous le métrique physique de départ, mais peut modifier la mesure F3 si le moteur standardise chaque colonne après rotation. Une projection change la dimension observable, et aucune calibration des valeurs ne restitue automatiquement les dimensions cachées. Une même loi de retour admet des références **2, 4 et 6** suivant le moment de temps effectivement mesuré.

Le moteur V3.6.1 est conservé octet pour octet. Aucune référence universelle, nouvelle loi ou modification du monolithe n'est établie. Il n'y a aucune redistribution de données tierces. Les deux bancs sont synthétiques et séparés : la comparaison nuage→retour associe des cas physiques par dimension connue, et n'est pas l'étude d'un même processus réel.

## C1. Nuages de dimension affine indépendante
1D–10D, espace ambiant de 12 coordonnées, 140 nuages indépendants (60 DEV, 80 HELD), uniformes sur un cube isotrope ou un pavé anisotrope de largeurs décroissantes de 1 à 1/64. Le générateur fixe indépendamment D : rang exact de la variété affine observée. Chaque groupe reçoit 11 vues appariées, soit 1 540 acquisitions calculées, 9 240 sorties pour cinq estimateurs/comptages et le rang numérique direct (la seule extraction de ce dernier vient du même calcul PCA). Utiliser les méthodes de nuage non ordonné de V3.6.1, pas les estimateurs temporels appliqués abusivement à un ordre arbitraire. Les 29 champs temporels sont abordés séparément en volet B.

Les références physiques testées sont :
- DeuxNN et Levina–Bickel natifs : distances euclidiennes sur coordonnées représentées.
- F3 TwoNN/Levina–Bickel qualifiés par `s80_f3_cloud_detail`, métrique **standardisée par colonne** sur les points retenus.
- PCA95 : nombre de composantes couvrant 95% de variance, pas une dimension intrinsèque. Rang numérique direct sur les valeurs reçues : comparateur simple, qualifié ici (nuage plan), pas universel.

Vues : renversement de l'ordre des lignes, translation 3.25, offsets 2³⁰ ou 2⁵⁴, rotation orthogonale mélangeant axes, facteur commun 2¹⁶, projection connue vers `max(1,D//2)` axes, une décimation d'ordre d'acquisition par deux (aucune cadence physique déduite), et budget F3 160 points sans remplacement avec et sans rotation. Les vues de budget ont exactement les mêmes points retenus pour les deux modes comparés. La projection et la réduction du budget ne sont pas des invariances supposées. La règle descriptive préfixée exige au moins 90% de disponibilité appariée, delta médian <= .05 et au moins 90% de deltas <= .15 pour une isométrie/similarité déclarée.

### Résultat sur les 80 groupes réservés
| Méthode | MAE D brute | MAE D brute calibrée DEV | MAE rotation brute | MAE rotation calibrée | delta rotation médian |
|---|---:|---:|---:|---:|---:|
| Native TwoNN | 1.301 | .957 | 1.301 | .957 | 8.88e−16 |
| Native LB | 1.558 | 1.218 | 1.558 | 1.218 | 8.88e−16 |
| F3 TwoNN | .680 | .376 | 1.111 | .707 | .197 |
| F3 LB | .902 | .168 | 1.415 | .744 | .097 |
| PCA95 | 1.650 | 1.656 | 1.650 | 1.656 | 0 |
| Rang numérique direct | 0 | <1e−12 | 0 | <1e−12 | 0 |

Les six sorties passent les portes en cas de renversement de lignes, translation ordinaire et échelle commune. Les deux F3 ne passent pas la porte de rotation ; variation maximale de 3.408 (TwoNN), 2.966 (LB) malgré distances originales conservées. Le signe relatif à 4 bascule pour 2/80 (TwoNN F3), 4/80 (LB F3) après simple rotation. L'écart natif maximal est <=1.12e−14. Le cube isotrope est moins sensible : MAE de LB F3 .881→.906, mais pavé anisotrope .922→1.923. Le pavé natif est plus biaisé dès le départ (LB 2.391) et le reste sous rotation. Ce sont des différences de métrique et de résolution géométrique finie, pas la preuve d'une défaillance numérique F3. En notant x' = xR, la standardisation transforme la métrique par `R diag(1/σ'²) Rᵀ`, qui n'est généralement pas celle de la standardisation initiale de x. Ne pas promettre d'invariance orthogonale quand la métrique a changé.

Le budget change les points : au cap160 la F3-LB passe de .902 à 1.033 de MAE ; rotation+cap160 à 1.598. Le cap canonique est invariant par permutation de lignes, mais la sélection peut changer après une rotation car les coordonnées canoniques ont changé. L'offset 2³⁰ ne modifie que faiblement les estimations dans ce modèle (écart max 0.000113) ; l'offset 2⁵⁴ est une *translation* qui écrase les coordonnées float64, et provoque 80/80 refus de chaque sortie. Aucun estimateur ne peut récupérer une variation devenue exactement constante.

La projection change effectivement le rang observable ; 48/80 franchissements au sens du signe `sign(D_observé−4)`. Les F3 peuvent encore bien estimer ce rang (MAE brute .196 et .218), mais cela ne démontre pas D sous-jacent. La calibration affine figée sur 60 groupes DEV réduit le biais de la F3-LB brute mais ne qualifie pas toute autre vue ; elle dégrade par exemple la native LB projetée (.191→.977). Une calibration ne doit jamais inventer une dimension disparue.

## C2. Observable indépendante de retour, références 2/4/6
Le marcheur paresseux entier a incrément par coordonnée −1,0,+1 avec probabilités 1/4,1/2,1/4. Pour une coordonnée, la probabilité exacte de retour au temps t est
$$
p_1(t)=\binom{2t}{t}4^{-t}.
$$
Par indépendance, `p_D(t)=p_1(t)^D`. En asymptotique `p_1(t) ~ (π t)^(-1/2)`. Définissons la somme dans une couronne temporelle (pas un retour instantané)
$$
Q_q(T)=\sum_{t=T}^{2T-1} t^q p_D(t), \quad h_q(T)=\log_2\frac{Q_q(2T)}{Q_q(T)}.
$$
La somme est asymptotiquement proportionnelle à `T^(q+1−D/2)`, y compris le cas marginal où la somme de t⁻¹ tend vers ln(2). Donc, **dans ce mécanisme**, `h_q → (R_q−D)/2` avec `R_q=2(q+1)`. La référence 4 est correcte si l'observable est le moment q=1. La référence 2 est correcte pour q=0 et la référence 6 pour q=2. Ce n'est pas une loi de tous les phénomènes.

120 mesures exactes rationnelles, D de 1 à 10, q de 0 à 2, T=8,16 en DEV et T=32,64 en HELD. Le choix de R est fixé sur DEV par MAE, comparateurs R=1..10. Aucun réajustement HELD. Les trois références sont retrouvées indépendamment. Prédiction de h sur la réserve :

| Observable | Référence choisie en DEV | MAE HELD adéquate | MAE HELD avec R=4 |
|---|---:|---:|---:|
| q=0 | 2 | .008952 | 1.008952 |
| q=1 | 4 | .004217 | .004217 |
| q=2 | 6 | .004547 | 1.003679 |
| Agrégat des trois, un R commun | 4 | .672282 | .672282 |

Le meilleur R commun masque trois lois. En utilisant le D directement connu sur les trois moments, MAE .005905 sur les cas HELD; en utilisant géométrie native LB .783, F3-LB .454, F3-LB calibrée DEV .083 (0.0152 avec le d_retour issu de la pente instantanée indépendante, qui a aussi un biais fini). Les trois moments ne sont pas des preuves indépendantes de mécanismes différents, puisqu'ils proviennent du même noyau.

En projetant vers moins d'axes, le rang observable prédit correctement la couronne projetée (MAE .00470), mais pas la couronne latente (MAE 1.454). Une lecture partielle produit une autre observable. Enfin, un décompte N=160/320/640 modifie mécaniquement ((D−4) ln N), sans changer h au temps T=64 : la cadence, le rapport physique d'échelle et le nombre d'échantillons sont distincts. Aucun changement de « régime réel » ne peut être attribué automatiquement à ce changement de n.

## Audit et reproduction
Les mesures et refus proviennent de V3.6.1 gelée. Le protocole est scellé avant calcul; deux exécutions des scripts sont comparées octet pour octet. Le contre-audit produit 13 060 assertions, dont 280 comparaisons exactes de toute la sortie F3 sous renversement de l'ordre à cap160, indépendamment du référentiel brut/tourné. Les figures analytiques sont reproductibles; SVG identique dans le rejeu. L'audit indépendant vérifie les rangs représentés, les empreintes de points retenus, les contrôles de perte de résolution, les métriques, la calibration sans réserve et un sous-ensemble de véritables appels au noyau ; la probabilité de retour est recomputée par récurrence rationnelle et chaque couronne exacte est vérifiée. Le banc est entièrement régénérable ; aucun fichier individuel réel n'est requis.
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --output results_replay.json
cmp results.json results_replay.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --result results.json --output audit_replay.json
cmp audit.json audit_replay.json
```
