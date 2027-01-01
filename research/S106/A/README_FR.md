# S106-A — Géométrie des nuages multivariés non ordonnés, D = 1 à 10

**Statut :** étude numérique exploratoire indépendante des bancs S105. Aucune chronologie n'est reconstruite. Le monolithe V3.4.6, ses 29 champs historiques, les théories originales et la référence 4 restent inchangés. SHA-256 du moteur figé : `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`. Cet atlas ne prétend pas que tout estimateur de série temporelle est applicable à un nuage non ordonné.

## 1. Quatre quantités à ne pas confondre

- **D latente** : nombre de variables libres indépendantes du générateur, connu avant mesure. Pour un plongement lisse injectif de rang local D, c'est la dimension du support idéal sans bruit.
- **m ambiante observée** : nombre de coordonnées restituées par le capteur. Pour les plongements dans cette étude, m=2D+4, sauf la famille pleine dimension où m=D.
- **Dimension de support observé** : D pour les plongements lisses sans bruit ; m pour le bruit gaussien additif continu de variance positive (famille `noisy`). Cette dernière assertion est une propriété asymptotique du modèle, pas un nombre d'axes mesurables avec 768 lignes.
- **Dimension descriptive à résolution finie** : résultat dépendant de la métrique, du voisinage, du budget et de la géométrie. Le rang numérique de la matrice centrée et le nombre de composantes de variance 95 % ne sont pas des estimateurs généraux de dimension intrinsèque.

Le code emploie directement les routines du moteur gelé : `levina_bickel_cloud_detail`, `two_nn_points_detail`, `s46_pca95_cloud_detail`, `s80_f3_cloud_detail(order="unordered",theiler=0)`. Six sorties sont conservées séparément : LB natif, TwoNN natif, PCA95, rang numérique, LB et TwoNN F3 non ordonnés. Les autres champs historiques restent intacts dans l'outil, mais aucune dimension de rugosité d'une série artificielle, entropie temporelle, ralentissement, chaos ou diagnostic de régime n'est imputée au nuage. On ne moyenne pas les ancres. C7 : pas de p-valeur de régime ; échangeabilité des tirages générés explicitement, non inférée des données. C8 : états de disponibilité et contrat de métrique explicites, jamais une certification physique.

**Métriques différentes :** natif = coordonnées brutes avec distance euclidienne ; F3 = standardisation par colonne active sur le sous-échantillon canonique de maximum 420 lignes. Les sorties ne sont donc pas deux implémentations interchangeables d'un même estimand à budget interne identique. S106-A compare leurs comportements sous entrées identiques ; pas leur supériorité universelle.

## 2. Protocole

`protocol.json` et `study.py` scellés dans GEL.sha256 avant tout TRAIN. 60 mondes TRAIN (trois réalisations par D et par famille linéaire/réseau de caractéristiques lisses), 240 mondes HELD (quatre réalisations distinctes par D et par famille, graines séparées), à trois nombres de lignes 96, 256, 768 par préfixes emboîtés du même monde. Ainsi 180 lignes TRAIN, 720 HELD ; les trois tailles d'un monde ne sont **pas** trois réplications indépendantes. Les 350 comparaisons stress sont appariées à des mondes HELD et ne prolongent pas l'échantillon indépendant.
 
Familles HELD :
 
1. `linear` uniforme dans un sous-espace plongé isométriquement.
2. `torus` : D angles, produits de cercles, plongement lisse de dimension intrinsèque D, span linéaire généralement 2D.
3. `density` : densité Beta(0,35; 3) non uniforme dans le même type de sous-espace.
4. `anisotropic` : amplitudes de 1 à 0,001 sur les axes latents avant plongement isométrique. La dimension idéale est inchangée malgré le conditionnement.
5. `full` : coordonnées directement D-dimensionnelles (m=D).
6. `noisy` : additif gaussien 0,03 par coordonnée ambiante, qui change effectivement le support de l'observation. Ce bras n'est pas dans les portes de précision à D latent.

Les ajustements affine (intercept et pente) pour LB/TwoNN et chaque n sont appris exclusivement sur TRAIN, sans plafonnement ni arrondi de la dimension, scellés avec TRAIN avant lancement HELD (TRAIN_seal.json). Aucun réglage sur la réserve. Il s'agit d'un comparateur de calibration élémentaire, pas d'une formule universelle.

Les cinq portes quantitatives : invariance à la permutation ; invariance d'échelle globale des distances natives ; couverture ≥90 % par cellule sans bruit à n=768 ; MAE≤1 pour les quatre règles LB/TwoNN dans toute famille sans bruit à n=768 ; calibration qui n'augmente aucune MAE de cellule et toutes ≤1. La référence 4 est inspectée descriptivement (D autour de 4 avec bande fixe ±0,5), sans nouvelle porte de validation.

## 3. Résultats réservés

Trois portes sur cinq passent : permutation, homothétie native et couverture. Les portes de précision et de transfert de calibration échouent. À n=768, les quatre règles LB/TwoNN fournissent un nombre sur 200/200 mondes sans bruit chacune. Cela prouve la disponibilité numérique, pas la fidélité à D.

MAE à D latent, n=768, brut / ajusté TRAIN pour les quatre estimations locales, 40 mondes par famille :

| Famille | LB natif | TwoNN natif | LB F3 | TwoNN F3 |
|---|---:|---:|---:|---:|
| Linéaire | 0,662 / 0,322 | 0,573 / 0,294 | 0,893 / 0,365 | 0,687 / 0,410 |
| Tore | 1,357 / 2,097 | 0,784 / 1,245 | 1,186 / 2,183 | 0,948 / 1,501 |
| Densité | 1,386 / 1,182 | 1,446 / 1,202 | 1,772 / 1,431 | 1,466 / 1,193 |
| Anisotrope | 2,857 / 2,907 | 2,582 / 2,462 | 2,861 / 2,746 | 2,486 / 2,343 |
| Plein | 0,607 / 0,267 | 0,612 / 0,329 | 0,861 / 0,331 | 0,690 / 0,387 |

Une calibration transférable aux deux familles linéaires ne tolère pas forcément la courbure : les quatre MAE augmentent sur le tore, y compris LB natif de 1,357 à 2,097. La densité non uniforme réduit la précision. La portée très faible des axes minces dans le bras anisotrope domine. Aux tailles 96/256/768, la moyenne **des erreurs par famille**, pas des ancres, diminue descriptivement pour LB natif 1,792/1,565/1,374 et TwoNN 1,606/1,381/1,199 ; ce ne sont pas des lois d'échelle universelles. F3 cap420 ne voit jamais toutes les lignes de n=768.

Comparateurs descriptifs : rang numérique sur support linéaire exact = D dans toutes les familles sans bruit à span linéaire (sauf l'API PCA non estimable à m=1, cf. plein D1), mais sur le tore MAE 5,5, puisque span et dimension intrinsèque sont distincts. PCA95 sur tore MAE 5,2, anisotropie MAE 4,0 ; sur anisotropie le rang numérique est exact, tandis que les petites valeurs propres ne franchissent pas le seuil de variance. Ce n'est pas une défaillance de PCA95 selon sa propre définition. Dans le bras bruité, le rang numérique vaut m exactement, PCA95 garde D latent (MAE 0 sur ces 40 mondes), mais son écart au support continu m est 9,5. Aux échelles finies du banc, les quatre estimations de voisinage présentent un écart latent de 1,218 à 1,452 et un écart à m de 8,776 à 9,602. Aucun de ces nombres n'est automatiquement la dimension physique.

Référence 4 : dans le sous-espace anisotrope, les quatre règles de voisinage ne retrouvent la catégorie de D sous la bande ±0,5 que dans 30 % à 35 % des mondes. Sur linéaire, 87,5 % à 97,5 % ; sur pleine dimension, 90 % à 100 %. À D latent 8, 9 et 10, les médianes LB natives valent 3,497, 3,799 et 4,002. La proximité de 4 apparaît donc pour un support beaucoup plus riche, à cause de l’anisotropie et de la résolution finie de cette mesure. Ce plateau approximatif n’est pas une criticité physique. Une bonne concordance de signe ne démontre pas une frontière de régime. Ces résultats testent la métrologie de la dimension uniquement.

## 4. Transformations de l'observation

50 paires par opération (un monde réservé, j=0, de chaque D et chacune des cinq familles sans bruit). Les paires n=256 sont distinctes des paires permutation cap à n=768 ; chaque comparaison demeure appariée.

- **Permutation** : 50/50 à n=256 et 50/50 à n=768 pour chacun des six champs, statuts et valeurs égaux à la tolérance déclarée ; les empreintes des sous-multiensembles F3 sont identiques. Le multiensemble est canonique, donc le choix d'échantillons F3 ne dépend pas de l'ordre des lignes fourni.
- **Homothétie** positive ×3,7 : 50/50 pour chacun des champs, pas de preuve que toute transformation monotone, ni de capteur inconnu, conserve la métrique.
- **Rotation orthogonale** : natif (euclidien brut) 50/50, F3 4/50 pour chaque méthode ; variations médianes LB 0,037 et TwoNN 0,083. C'est compatible avec la standardisation colonne par colonne, qui ne commute généralement pas avec une rotation ; ce n'est pas un défaut d'invariance à la permutation. À n=256 pas de sous-échantillonnage F3, donc cet écart ne s'explique pas par le cap420 ; des rotations à n>420 changeraient aussi la canonicalisation des lignes.
- **Ajout de coordonnées exactement constantes nulles** : invariance des quatre LB/TwoNN 50/50 ; PCA95/rang 49/50, unique changement car API non estimable en m=1 puis admissible après ajout de colonnes.
- **Duplication exacte de chaque ligne** : n256→512 ; tous les quatre LB/TwoNN refusent 50/50, statuts nommés, PCA95/rang inchangés 50/50. Les copies ne constituent pas une hausse du nombre de mesures indépendantes. Pas de jitter ni de déduplication cachée.
- **Projection sur les premières max(1,⌊D/2⌋) coordonnées** : les quatre estimateurs restent disponibles dans 50/50 mais leur estimation change souvent, variations médianes de 1,53 à 1,79. Une projection non injective perd de l'information ; un estimateur géométrique ne doit pas déclarer la dimension du système avant projection sur ces seules données.

Contre-exemple exact audité : une loi observée (U,V) peut provenir soit de deux variables physiques, soit de quatre (U,V,W,Z) dont deux sont éliminées par le capteur. Même réalisation mesurée, même multiensemble, donc tout calcul déterministe fondé sur ce dernier produit exactement le même résultat. Reconnaître la dimension physique avant projection exigerait une hypothèse ou une acquisition indépendante. Ceci n'est pas une preuve de l'impossibilité de toute identification quand des contraintes physiques sont déclarées.

## 5. Audit, reproduction et portée

`audit.py` réalise 14 569 assertions indépendantes : cardinalités et supports connus, reconstruction de la calibration par covariance/variance, métriques et statuts, 36 oracles denses de distances (matrice complète, sans KDTree) et covariance spectrale, reconstruction du multiensemble canonique avec tri indépendant, témoin d'alias de projection. C'est un audit numérique des mêmes données synthétiques, pas la validation d'une autre source physique. Les deux séries complètes TRAIN et HELD ont été rejouées, cinq sorties exactes; voir replay.json.

```sh
sha256sum -c SHA256SUMS.txt
sha256sum -c GEL.sha256
export TLOG_V346="/chemin/TLog_V3_4_6_Universel_Candidate.py"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python study.py train --out replay_local
cp TRAIN_seal.json replay_local/
python study.py held --out replay_local
cmp train.json replay_local/train.json
cmp calibration.json replay_local/calibration.json
cmp held_rows.json replay_local/held_rows.json
cmp stress_rows.json replay_local/stress_rows.json
cmp results.json replay_local/results.json
python audit.py
python figure.py
```

Le moteur est déjà publié (fichier unique, version figée), à télécharger séparément : [V3.4.6](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py). Les dossiers TRAIN et HELD sont générés localement exclusivement à partir du code et des graines; aucun CSV privé, aucune donnée humaine, aucun modèle sérialisé exécutable. Les résultats sont en JSON. `environment.txt` indique les versions utilisées ; l'identité octet à octet est vérifiée dans l'environnement étudié, pas garantie pour tous les backends numériques.

**Conclusion :** un vrai nuage transversal permet des estimations de géométrie sans inventer un axe temporel. L'estimand doit préciser la géométrie observée, la métrique, le support et la résolution. Le rang linéaire, la variance PCA, la dimension locale de voisinage et la dimension physique ne se remplacent pas. La calibration s'améliore seulement dans certaines familles ; 3/5 portes, aucune adoption de calibration universelle, aucune nouvelle classe, aucun changement du seuil 4 ni du monolithe.
