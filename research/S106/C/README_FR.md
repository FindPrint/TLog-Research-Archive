# S106-C — Dimension latente, géométrie instrumentale et référence apparente

**Statut :** banc synthétique et preuve conditionnelle. Deux protocoles prospectifs locaux, R0 et R1, séparés; 2 920 mondes déterministes par graine, D=1–10, aucune donnée individuelle. V3.4.6, les 29 estimateurs, C1–C8 et la formule historique restent intacts. Le modèle est une expérience de pensée numérique, non un mécanisme empirique ni une loi de transition universelle. Les 29 dimensions et autres estimands historiques ne sont pas réinterprétés; ce volet isole l'identifiabilité.

## 1. Loi stipulée et deux non-identifiabilités exactes

Prenons une distribution uniforme dans un hypercube D-dimensionnel. La fraction de masse contenue dans le cube centré de rayon r, par rapport au cube de rayon r0, vaut (r/r0)^D pour 0<r≤r0. En divisant cette fraction par celle d'une surface de référence d'exposant R, le rapport est (r/r0)^(D−R). Entre deux rayons internes r1,r2, b=r2/r1 et t=ln(b), la variation logarithmique est

$$
T(D,R,b)=(D-R)\ln b.
$$

Cette identité découle d'un rapport de volumes normalisés dans ce modèle précis. Elle ne choisit pas R=4, ne prouve pas une loi de régime et ne fait pas du nombre de points une longueur physique.

La chaîne de mesure observe un logarithme de réponse avec polarité p∈{−1,+1}, gain dépendant de l'échelle g et intercept a :

$$
Y(t)=a+[p(D-R)+g]t+\epsilon(t).
$$

Le gain g est une pente de transfert logarithmique, non un coefficient libre ajouté à TLog. Il doit être mesuré indépendamment. Un estimateur sur Y seul ne peut séparer D,R,p,g. Dans le banc, les D coordonnées actives du nuage ont chacune le même support marginal [-1,1], les autres valent zéro; seules les trois premières coordonnées sont visibles par le capteur primaire. On obtient deux aliases exactes :

- (D,R,p,g)=(4,2,+1,0) et (6,4,+1,0) : projection et réponse identiques. Même connaissance de p et g ne résout pas D−R=2.
- (6,2,+1,−2) et (6,4,+1,0) : même D, même projection et même réponse. Si D est connu mais le gain ignoré, R apparent=4 dans les deux situations. Cette référence peut donc être parfaitement estimée et néanmoins fausse.

Les projections ont même loi, exactitude couplée vérifiée aux coordonnées communes; les pentes et intercepts égaux engendrent la même observation avec les mêmes bruits en loi. Avec des priors égaux, aucune méthode exclusivement fondée sur ces observations ne peut départager les deux états mieux que 50 % d'erreur moyenne. C'est une propriété de l'expérience d'observation, non une limite particulière des estimateurs.

## 2. Acquisitions complémentaires et budget identique

Deux standards physiques indépendamment définis, d'exposants connus 0 et 1, sont mesurés par le **même** transfert instrumental :

$$
S_0(t)=a_0+gt+\epsilon_0(t),\qquad 
S_1(t)=a_1+(g+p)t+\epsilon_1(t).
$$

On mesure g par la pente de S0, p par la différence des pentes S1−S0. Si p et g sont qualifiés, D−R=(penteY−g)/p. À D fixé par un autre instrument géométrique, R est alors identifiable dans la famille déclarée. À l'inverse, la seule calibration du transfert peut laisser plusieurs couples D,R possibles.

Le nuage géométrique est un plan stratifié de 64 points : chaque axe latent actif est une permutation indépendante (nouvelle pour chaque monde) d'une grille de −1 à 1; les axes inactifs sont nuls. Les trois premiers axes constituent la mesure initiale, quatre nouvelles valeurs t=(0,2;0,6;1,4;2,3) sont celles du banc, et les sept axes restants ne sont accessibles que via complément. Cela **n'est pas** un nuage IID arbitraire et le support d'un axe actif est connu par conception, avec étendue exactement 2. La capacité de reconnaître D repose ici sur ce contrat explicite, pas sur une garantie générale de rank ou de dimension fractale. Un simple comptage des axes qualifiés est le comparateur dimensionnel approprié à cette construction.

Les quatre stratégies reçoivent 196 mesures primaires puis 456 complémentaires, soit 652 scalaires chacune :

| Stratégie | 7 canaux × 64 points additionnels | 2 × 4 lectures additionnelles |
|---|---|---|
| REPEAT | Copies des 3 axes primaires | 2 répétitions de Y |
| GEOMETRY_ONLY | 7 axes complémentaires | 2 répétitions de Y |
| CALIBRATION_ONLY | Copies des 3 axes primaires | S0,S1 |
| JOINT | 7 axes complémentaires | S0,S1 |

Les répétitions n'augmentent pas le support; la comparaison de répétitions utilise les trois observations Y moyennées point par point uniquement pour réduire le bruit de mesure (aucune moyenne d'ancres). Les copies géométriques sont volontairement conservatrices, la première mesure suffit au contrat, et elles n'ajoutent aucune coordonnée latente. Les bras sans étalonnage supposent p=+1,g=0 : leurs ensembles ne sont **pas** des certificats valides si ces hypothèses sont fausses. Les coûts sont des nombres de lectures, pas des coûts économiques ni une équivalence entre instruments réels.

### Contrat numérique

Chaque étendue observée r_j vérifie |r_j−r_j^vraie|≤2e pour un bruit additif par lecture borné par e, arrondi inclus. On énumère les D∈{1,…,10} compatibles avec les étendues 2 sur les axes j≤D et 0 sinon, sur les axes effectivement observés. Pour une régression affine sur des t connus exactement, l'erreur de pente est bornée par

$$
B(t,e)=e\frac{\sum_i|t_i-\bar t|}{\sum_i(t_i-\bar t)^2}.
$$

Les standards permettent de retenir les polarités compatibles avec la différence de pentes dans un intervalle ±2B. À p fixe ±1, le coefficient D−R est compatible avec la pente corrigée à ±2B. La sortie est l'ensemble des couples D,R compatibles, jamais une moyenne. Les références sont limitées à 2,4,6 dans ce banc; cette grille est une hypothèse testée. R0 refusait toute polarité non unique. R1 conserve l'union des couples compatibles avec l'une ou l'autre polarité :

$$
\mathcal C(Y,S_0,S_1)=\bigcup_{p\in P_{\rm compatible}}
\{(D,R):D\in \mathcal D,\ |p(D-R)-(\widehat Y-\widehat S_0)|\le 2B\}.
$$

Une sortie vide signifie incohérence sous le contrat; une sortie multiple signifie ambiguïté, pas absence de régime. Dans R0 le refus de polarité est aussi codé vide, mais distinctement nommé. La règle R1 ne rejette pas la véritable paire si toutes les bornes, le support géométrique et la famille d'étalonnage sont vrais, car la vraie polarité et le vrai couple satisfont simultanément toutes les inégalités. La qualification ne vaut pas quand le contrat lui-même est faux.

## 3. Premier protocole (R0), avant observation

1 840 mondes, dont 240 dans chacun des sept bras à R=2,4,6 et 160 hors grille (R=3,5). Dans chaque bras nominal/stress, 10 dimensions × 3 références × 8 graines distinctes. Aucun apprentissage ni ajustement à DEV : le support et les tolérances viennent du modèle. La grille prospective de DEV est déclarée mais non simulée; on ne l'assimile pas à des données d'entraînement. Chaque monde comporte des paramètres p et g aléatoires, des permutations de grilles indépendantes, un bruit uniforme borné et une quantification. L'incertitude est déterministe sous le contrat, non estimée sur les réserves.

### Résultat nominal

| Stratégie | Vraie paire retenue | Unique correcte | Unique fausse | Ambiguë | Vide |
|---|---:|---:|---:|---:|---:|
| REPEAT | 4 | 1 | 1 | 6 | 232 |
| GEOMETRY_ONLY | 4 | 4 | 4 | 0 | 232 |
| CALIBRATION_ONLY | 240 | 80 | 0 | 160 | 0 |
| JOINT | 240 | 240 | 0 | 0 | 0 |

Le gain du conjoint est massif parce que la seconde acquisition fournit **par construction** les axes manquants et les étalons nécessaires; il ne résulte pas d'un meilleur estimateur. La règle naïve qui assimile la dimension projetée à D et arrondit vers la référence la plus proche produit 28 références 4 fausses sur 240. L'usage d'une référence 4 ajustée sur cette représentation n'est pas légitime.

### Invariance, résolution et faux contrats

Pour un cisaillement polynomial inversible x_j'=x_j+0,4 x_1² (j≥2), x1'=x1. Même sur une courbe unidimensionnelle, le rang affine passe de 1 à 2, alors que la dimension intrinsèque est conservée par cette application et son inverse lisse. Dans 216/240 mondes KNOWN_SHEAR le rang affine numérique brut, seuil fixé 0,05√n, diffère de D; la correction instrumentale connue rétablit 240/240 rangs et 240/240 paires uniques correctes. L'inversion propage la borne e en e+0,4e(2+e). Il ne s'agit pas d'estimer le cisaillement caché depuis les mêmes données.

| Stress, stratégie JOINT | n | Unique correcte | Unique fausse | Ambiguë | Vide |
|---|---:|---:|---:|---:|---:|
| Cisaillement déclaré / inversé | 240 | 240 | 0 | 0 | 0 |
| Cisaillement caché | 240 | 0 | 0 | 0 | 240 |
| Perte cachée des axes complémentaires | 240 | 72 | 24 | 0 | 144 |
| Biais d'étalon caché (+2 de pente) | 240 | 0 | 161 | 0 | 79 |
| Dilatation de l'échelle physique cachée (×1,5) | 240 | 24 | 16 | 0 | 200 |
| Résolution grossière correctement déclarée | 240 | 179 | 0 | 41 | 20 |
| R hors grille {2,4,6} | 160 | 0 | 0 | 0 | 160 |

Une falsification cachée peut faire accepter une fausse paire exclusive même avec un contrôle de cohérence apparemment parfait. La géométrie complémentaire et les standards doivent donc être qualifiés indépendamment de la cible. Le cisaillement caché est refusé dans ce générateur parce que le support connu [-1,1] par axe est violé, ce n'est pas un détecteur universel de transformations cachées. La résolution grossière R0 refuse 20 mondes pour polarité ambiguë, bien que la vérité reste compatible avec au moins une polarité.

**Bilan R0 : 5/7 portes réussies.** G5 (inclusion vraie de tous les mondes grossiers) et G7 (absence de faux exclusifs sous contrats cachés erronés) échouent. Aucun résultat n'a été réétiqueté. La grille et les seuils restent gelés.

## 4. R1 indépendant, union des polarités

La question de R0 « refus systématique si polarité ambiguë » est méthodologiquement distincte de « aucune paire compatible ». Après avoir conservé R0, un nouveau protocole R1 a été gelé avant génération de 1 080 mondes à graines disjointes : 360 grossiers, 360 nominaux, 360 sous biais d'étalon caché. L'union des polarités conserve l'information sans choisir artificiellement p.

| Bras / règle | Vraie paire retenue | Unique correcte | Unique fausse | Ambiguë | Vide |
|---|---:|---:|---:|---:|---:|
| Grossier, R0 | 329 | 276 | 0 | 53 | 31 |
| Grossier, R1 | 360 | 295 | 0 | 65 | 0 |
| Nominal, R0/R1 identiques | 360 | 360 | 0 | 0 | 0 |
| Biais d'étalon caché, R0/R1 identiques | 0 | 0 | 237 | 0 | 123 |

R1 améliore la couverture sous le contrat vrai (31 refus de polarité deviennent des ensembles non vides); la règle ne corrige pas le biais caché. Si p reste ambiguë, une paire D,R peut quand même être unique après union, mais cela ne certifie pas la polarité elle-même. **R1 : 3/4 portes**, la porte de robustesse au biais caché échoue.

## 5. Reproductibilité et décisions

- 2 920 graines distinctes; 97 475 assertions indépendantes à arithmétique rationnelle sur les observations archivées, dont recalcul des candidats, vérification des bornes nominales et identités analytiques. Pas une nouvelle donnée physique.
- Rejeu R0 et R1 à l'octet près, SHA-256 R0 `c1082908fa68157cf5d91a97a639545a4ac900432de06ff47ea20326b9ea544a`, R1 `09948604490d5b85b992e9000676dd8063ecd33d4fc0981041b86aabe9596915`.
- Vérifier et rejouer depuis l'archive :

```sh
sha256sum -c SHA256SUMS.txt
sha256sum -c GEL.sha256
sha256sum -c GEL_R1.sha256
sha256sum -c AUDIT_GEL.sha256
OPENBLAS_NUM_THREADS=1 python study.py --output replay_R0.json
OPENBLAS_NUM_THREADS=1 python study_R1.py --output replay_R1.json
cmp results.json replay_R0.json
cmp results_R1.json replay_R1.json
python audit.py
MPLCONFIGDIR=/tmp/s106c-mpl python plot.py
```

Les fichiers JSON complets contiennent uniquement les observations synthétiques (étendues, lectures logarithmiques, graines, scores et candidats). Les figures montrent les résultats archivés. Le dépôt actif peut référencer le ZIP pour les gros résultats JSON; `summary.json` regroupe les chiffres immédiatement lisibles.

**Recommandation :** préserver la distinction D physique / d de l'instrument / R de la loi choisie / rapport d'échelles / nombre de mesures, sans correction implicite. Pour C8, conserver les ensembles compatibles et leur provenance, mais ne pas intégrer l'union R1 sans bornes physiques indépendamment qualifiées, ni certifier 4 quand un gain d'échelle inconnu peut reproduire exactement ce résultat. Un étalon de transfert commun et une géométrie complémentaire sont des hypothèses à tester sur le vrai montage. Aucun mécanisme de criticité, confinement ou chaos n'est attesté par cette étude, et aucune version du monolithe n'est modifiée.
