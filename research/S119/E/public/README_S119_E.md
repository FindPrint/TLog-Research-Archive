# S119-E — Une référence dimensionnelle dépend de l'observable : deux diffusions indépendantes

## Verdict

**La référence 4 est réellement retrouvée dans un modèle précis et pour une définition précise de l'interaction entre deux marches aléatoires. Elle n'est pas universelle : les mêmes marches, observées simultanément plutôt qu'à des instants différents, sélectionnent la référence 2.**

C'est un résultat numérique confirmant une propriété mathématique connue des diffusions, obtenu en comptant directement des rencontres et intersections, sans fabriquer la cible à partir de TLog. Il éclaire la théorie mais ne constitue ni une découverte de la dimension critique quatre, ni une validation de référence 4 dans le monolithe, ni une expérimentation sur un dispositif réel.

## 1. Modèle et protocole gelé

Une marche à temps continu sur le réseau infini Z^D se déplace indépendamment sur chaque coordonnée suivant des comptages de Poisson symétriques, à taux total 1 (unités de simulation). On observe la position à des instants entiers. Chaque couple comporte deux marches **indépendantes**, commencées à la même origine. Conditions D=1,2,3,4,5,6 isotropes, plus D5 anisotrope (quatre taux 0,2495, un taux faible 0,002). Deux modifications instrumentales sont appliquées aux mêmes paires D5 : projection sur trois coordonnées et sous-échantillonnage tous les quatre instants. La géométrie physique reste D5.

Protocole avant calcul : `4716ca8e42d129efe94421bd779cf8eeb110919efb6e97c69f280e8646bc09ac`. Échelles de fin N=32,128,512,2048,8192. 256 paires DEV et 512 HELD par condition physique (7 conditions = 5 376 vraies paires simulées ; les deux vues instrumentales ne sont pas de nouvelles paires indépendantes). Seize blocs indépendants par condition et partition, 16/32 paires par bloc. Les préfixes sont emboîtés : cinq échelles d'une même paire ne sont pas cinq paires. La géométrie indépendante est mesurée numériquement par le comptage exact des points dans les boules du réseau (rayons 2,4,8,16) ; la dispersion est mesurée sur une autre cohorte de 4 096 marcheurs par condition. Le noyau analytique de retour est calculé à partir des taux du modèle, indépendamment des recouvrements simulés ; il partage les hypothèses physiques du générateur, ce qui ne doit pas être confondu avec une mesure expérimentale externe.

Chaînes et états d'observation ne sont jamais confondus : pas de réseau périodique, pas de renormalisation au suffixe, coordonnées entières encodées sans collision dans une borne déclarée et refus de dépassement. Aucun dépassement constaté. Le test par comparaison directe des coordonnées et l'audit indépendant par compteurs de tuples contrôlent cette représentation.

## 2. Deux observables au lieu d'une formule imposée

Pour deux chemins X,Y, nous comptons directement :

- S(N), rencontres synchrones : nombre d'instants j entre 0 et N où X(j)=Y(j).
- O(N), intersections asynchrones : nombre de couples d'instants (j,k) entre 0 et N où X(j)=Y(k), soit le produit scalaire de leurs histogrammes d'occupation.

L'origine incluse garantit que les comptes restent positifs et cumulativement croissants ; cette constante de départ est explicite. On ne calcule ni S ni O à partir de (D−4)ln N.

Pour cette diffusion symétrique à incréments indépendants, le retour exact de la marche est P(t)=produit_i exp(−λ_i t) I₀(λ_i t), où I₀ est la fonction de Bessel modifiée. Par indépendance et symétrie, Pr[X(s)=Y(t)]=P(s+t). Donc E[S(N)]=somme_j P(2j), et E[O(N)]=somme_{j,k} P(j+k). Les deux moyennes analytiques sont des comparateurs calculés séparément, pas les cibles du générateur.

Pour des taux strictement positifs, le noyau de retour a pour asymptotique P(t)~C t^(−D/2). La somme synchrone pèse chaque temps une fois : seuil D=2. La somme asynchrone pèse les petits temps t par t+1 : seuil D=4. Au-dessous du seuil r, la croissance est de l'ordre de N^((r−D)/2), au seuil de ln N et au-dessus de l'ordre d'une limite finie. Cette distinction est bien connue (voir [source mathématique primaire, asymptotique des intersections sur Z⁴](https://www.numdam.org/item/AIHPB_1997__33_1_37_0/) et [notes de Sousi, calcul des collisions et intersections](https://www.statslab.cam.ac.uk/~ps422/montreal-notes.pdf)). Elle est démontrable ici directement à partir des deux sommes.

Cela donne un lien précis avec TLog : pour le terme de puissance sous ces hypothèses, son logarithme d'échelle est proportionnel à −(D−r)ln N/2. Mais au seuil r ce terme est nul alors que la croissance marginale en ln N subsiste. TLog n'est donc pas le compte de rencontres lui-même, pas une grandeur physique intensive, et son signe ne signifie pas directement confinement/chaos. L'observable, le régime de transport et la référence doivent être déclarés.

## 3. Duel de références sur réserves

Les candidats r=2,3,4,5,6 utilisent une forme de croissance cumulative :
a+b[g(ln(N/32);α)], avec α=(r−d)/2 et g(u;α)=expm1(αu)/α (g=u si α=0). Deux coefficients non négatifs sont ajustés aux **trois** moyennes DEV aux échelles32,128,512. Réserve indépendante de paires HELD aux grandes échelles2048 et8192. Comparateurs : constante, exposant libre préfixé sur grille −2 à 2 par pas de 0,1, noyau analytique. Aucun choix de référence à partir de HELD avant le calcul. Ci-dessous MAE logarithmique équilibrée entre les six géométries isotropes, dimension spatiale déclarée.

| Référence/candidat | S synchrone (↓) | O asynchrone (↓) |
|---|---:|---:|
| r=2 | **0,025483** | 0,821388 |
| r=3 | 0,186674 | 0,474469 |
| r=4 | 0,429661 | **0,053744** |
| r=5 | 0,727501 | 0,546474 |
| r=6 | 1,077477 | 1,118334 |
| Constante | 0,313174 | 1,487824 |
| Puissance libre (DEV) | 0,028159 | 0,099206 |
| Noyau de retour exact | 0,013362 | 0,028876 |

La référence 4 gagne nettement le duel **pour O**, la référence 2 pour S, face aux autres références et, sur l'agrégat, à la puissance libre. Le modèle de retour analytique prédit mieux les données que ces formes asymptotiques ajustées. Pour certains systèmes individuels déjà saturés, différentes formes peuvent être quasi indiscernables, et des références alternatives gagnent faiblement (par exemple r=6 pour O en D5) : **ne pas inférer le seuil de chaque système depuis le seul meilleur score individuel.** Les résultats complets (toutes conditions, références, choix spatial/observé/spectral) sont conservés.

Sur les 90 cellules de chacune des partitions, écarts entre moyenne directe et espérance analytique, rapportés à l'erreur standard entre blocs, tous dans 3 unités (maxima DEV 2,768, HELD 1,686). C'est une vérification descriptive du simulateur, pas un intervalle de confiance simultané ou un test de supériorité statistique généralisable.

Exemple clef : pour D4, O moyen HELD augmente de 4,029 à N=32 jusqu'à 6,555 à N=8192 alors que (D−4)ln N=0 à toutes les échelles. S n'augmente presque pas (1,275→1,279). Le caractère marginal ne signifie donc pas une absence d'évolution de l'observable.

## 4. Spatial, spectral, transport et instrument : ne pas confondre les dimensions

Le comptage indépendant des boules, entre rayons 8→16, donne des pentes 0,957 / 2,016 / 3,017 / 4,003 / 4,977 / 5,969 pour D1→6. Le spectral d_s calculé sur retour 32→512 approche D mais varie à ces échelles finies. L'exposant de diffusion issu de la cohorte séparée, défini par MSD proportionnel à t^(2/z), donne z~2 pour toutes les conditions. Le support géométrique, la pente de retour et l'exposant de transport ne sont pas synonymes.

| Condition | D physique | D observé | d_s indépendant 32→512 | z transport | O HELD N=8192 |
|---|---:|---:|---:|---:|---:|
| D5 isotrope | 5 | 5 | 5,073 | 2,001 | 3,7051 |
| D5 anisotrope | 5 | 5 | 4,561 | 1,996 | 5,2363 |
| D5 projeté sur 3 axes | 5 | 3 | 3,044 | 2,006 | 167,5039 |
| D5 cadence 4 | 5 | 5 | 5,073 | 2,001 | 1,1582 |

L'anisotropie modifie la dimension de retour finie malgré un exposant de transport inchangé. Pour O en D5 anisotrope, r=4 avec d=5 a MAE 0,03117, mais en utilisant d_s préfixé indépendamment à 4,561 elle vaut 0,00377. Il s'agit d'un exemple conditionnel très favorable à la mesure métrologique de d, non d'un gain uniforme garanti.

La perte de deux axes provoque une augmentation radicale du nombre d'intersections apparentes : 486/512 paires HELD augmentent strictement O à grande échelle, les autres n'augmentent pas. Cette augmentation est mathématiquement nécessaire au sens large (l'égalité des coordonnées complètes implique celle de la projection). Pour r=4, utiliser le D physique5 malgré cette perte donne MAE 1,01994 ; utiliser le D observé3 donne 0,04798. Si l'on force la mauvaise dimension physique, le duel favorise même r=6. C'est une manière très concrète de fabriquer une référence apparente par choix de l'observation.

La cadence quatre fois moindre, toujours sur les mêmes trajectoires et même durée, réduit O dans 363/512 paires HELD, les autres inchangées. Les nombres de points diffèrent : 8193 versus 2049 à la même durée physique. Le rapport N/N₀ demeure identique si les deux comptages sont uniformément regradués ; il ne peut pas identifier la cadence à lui seul. Nous ne qualifions pas cette comparaison d'acquisition à coût égal.

## 5. Les 29 estimateurs ne reconstruisent pas magiquement l'espace caché

Les trajectoires d'estimateurs sont distinctes des paires de collisions : huit autres chemins physiques par condition (56 chemins), plus les huit projections couplées. Deux flux scalaires X1 et rayon², préfixes temporels128/256/512, axe de temps simulé déclaré (dt=1), quantification entière de la coordonnée ou du rayon², résolution1. R2 public V3.6.0 gelé (SHA `4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a`).

384 batteries descriptives, 11 136 champs : 10 482 numériques disponibles, 384 catégories et 270 non estimables. Les statuts, classes, unités et distributions par champ sont préservés séparément. Pas de moyenne inter-ancre. Aucun estimateur de rugosité, d'entropie, de récurrence, de dimension de plongement d'un scalaire ou autre n'est transformé en dimension spatiale par décret.

Exemple médian Levina–Bickel à 512 points : X1 donne 4,397 pour D physique1, et 4,879 pour D5 ; rayon² donne 3,764 pour D5. Ces valeurs constituent des grandeurs de représentation de la série observée, pas une mesure de la dimension physique D. Les signes comparés à 4 seraient déjà trompeurs si l'on assimilait les supports. Plus fort encore : dans le même D5 projeté ou non, le flux X1 est exactement identique ; 24 batteries et **696/696 champs** égalent à l'octet près leurs homologues. Aucun traitement déterministe de ce flux seul ne peut déterminer que deux coordonnées ont disparu. La complémentarité des vues et le contrat d'observabilité C8 sont donc indispensables ; C9 conditionne la métrologie de d et C10 la déclaration des flux/cadences. Aucun effet prédictif des 29 champs n'est revendiqué ici (pas d'apprentissage).

## 6. Conclusion et limites

Le résultat principal n'est pas que quatre est arbitraire. Quatre est une référence **exactement motivée pour une interaction particulière** de deux diffusions symétriques, de variance finie, en espace de dimension D et à suffisamment grande échelle. La même physique et le même support choisissent deux pour une question différente. Si la physique du transport change, si les axes sont omis, ou si la cadence change, les observables et leurs lois de croissance doivent être requalifiées. Le moteur doit donc conserver la référence de l'estimand, la géométrie déclarée et celle effectivement observée, les résolutions et la preuve de support. Ne pas déplacer 4 pour sauver un cas.

S119-E est une expérience **numérique contrôlée**, pas un enregistrement expérimental indépendant dans la nature. Les deux seuils sont des résultats probabilistes connus ; cette reproduction les relie à la distinction TLog D/r/échelle. Les limites sont explicites : horizon fini, marche à taux fixes, réseau homogène sauf anisotropie, rencontre à l'origine incluse, observations à temps discret et erreur de Monte Carlo. Aucun autre domaine, aucune loi universelle, aucune nouvelle classe ni causalité physique ne sont validés. Une suite indépendante exigerait des données de diffusion géométriques réelles, positions mesurées séparément des temps de réponse, plusieurs cadences et acquisition avec géométrie certifiée.

## 7. Reproductibilité

Le générateur a réussi 216 assertions élémentaires de l'encodage et du comptage, plus les inégalités projection/cadence sur les paires. Rejeu exact des deux NPZ avec workers=3 puis 2 ; analyse et 384 batteries R2 rejouées exactement. L'audit indépendant (sans encodage de la routine principale) vérifie les premières paires de chaque bloc par dictionnaires de tuples : 288 vues × 10 comptes, 2 880 comparaisons. Le noyau indépendant avec la PMF Skellam donne une différence relative maximale de 8,83e−15. **3 693 assertions indépendantes réussies.**

Les données numériques d'entrée sont générées, aucun fichier source humain ou protégé n'est inclus. Les archives contiennent les tableaux synthétiques, les mesures dérivées et tous les scripts. Les mesures sont en unités du modèle et non calibrées physiquement.

```sh
python generate.py --protocol protocol.json --out pairs.npz --transport transport.npz --receipt generation_replay.json --workers 2
cmp generation_receipt.json generation_replay.json
python analyze.py pairs.npz transport.npz --out results.replay.json --private block_means.replay.json
cmp results.json results.replay.json
python measure.py transport.npz /path/TLog_V3_6_0_Universel_Candidate.py --out measurements.json --summary measurement_summary.replay.json --workers 2
cmp measurement_summary.json measurement_summary.replay.json
python audit.py pairs.npz transport.npz results.json measurements.json --out audit.replay.json
cmp audit.json audit.replay.json
sha256sum -c SHA256SUMS
```
