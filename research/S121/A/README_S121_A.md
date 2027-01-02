# S121-A — Gasket de Sierpinski : dimension spectrale, produits fractals et limites de taille finie

## Verdict

Les références spectrales 2 (rencontres synchrones) et 4 (intersections asynchrones) se retrouvent conditionnellement sur une **géométrie fractale différente** du banc de diffusion fractionnaire S120. Le premier essai échoue pourtant entièrement à la garde de taille finie. L'extension indépendante m7/m8, gelée après cet échec et sans changer le seuil, passe 8/8 contrôles et départage les références concurrentes. Les noyaux exacts prédisent mieux que les formes asymptotiques ajustées.

Cela constitue une reproduction numérique contrôlée sur graphes fractals, pas une validation en conditions réelles ni une preuve de référence 4 universelle. La forme des noyaux, la loi de départ, les degrés, le support observé et la taille finie doivent être qualifiés. En particulier, **la dimension spectrale d'un processus de retour ne se confond pas avec un des 29 champs du monolithe**.

## 1. Construction indépendante et fondements

Gasket triangulaire obtenu en collant récursivement trois copies, arêtes unitaires, m niveaux, V=(3^(m+1)+3)/2 sommets. Les graphes sont stockés sous forme de sommets, arêtes et distances de graphe. Les niveaux m3/4/6 et m7/8 ont respectivement 42,123,1095,3282,9843 sommets. Les produits cartésiens de k facteurs sont observés par k coordonnées de graphe (aucune matrice dense du produit gigantesque n'est nécessaire).

Les marches principales utilisent la matrice de transition en temps discret P=I−L/8, où L est le laplacien combinatoire non normalisé. La probabilité de rester est ≥1/2, et les probabilités de passer à un voisin sont 1/8. P est symétrique, donc la mesure stationnaire est uniforme. À chaque tick, tous les facteurs du produit évoluent indépendamment. La matrice du produit est P tensor k ; ce tick de simulation n'est pas un horodatage expérimental.

La dimension fractale théorique du gasket est d_f=ln3/ln2≈1,585, l'exposant de marche d_w=ln5/ln2≈2,322 et la dimension spectrale d_s=2ln3/ln5≈1,365. Ces résultats de référence sont exposés par [Barlow et Perkins, Brownian motion on the Sierpinski gasket](https://doi.org/10.1007/BF00318785), et les oscillations logarithmiques de marche sont étudiées par [Weber, Klafter et Blumen, Random walks on Sierpinski gaskets of different dimensions](https://doi.org/10.1103/PhysRevE.82.051129). Des fluctuations log-périodiques et des effets de bord sont compatibles avec une enveloppe asymptotique ; ne pas remplacer cette enveloppe par une puissance exacte à toute échelle.

Pour un point de départ commun x et deux marches indépendantes sur le graphe, la symétrie donne :

Pr[X(s)=Y(t)] = somme_y P^s(x,y)P^t(x,y) = P^(s+t)(x,x).

On compte directement S(N), collisions synchrones sur 0…N, et O(N), produit scalaire de leurs histogrammes d'occupation (tous couples de temps). Leurs espérances sont des sommes du noyau de retour avec poids 1 puis triangulaires. Sur le produit à k facteurs le noyau diagonal factorise : p_product(t)=p_factor(t)^k. Sous l'enveloppe asymptotique p(t) comparable à t^(−d_s/2), les seuils des deux sommes sont d_s=2 et d_s=4. La même géométrie peut donc avoir deux références, selon l'observable. Les produits k1,2,3,4 ont les dimensions spectrales théoriques 1,365 ; 2,730 ; 4,096 ; 5,461 (le produit k3 franchit4). Cette dérivation est conditionnelle, pas une nouvelle loi probabiliste universelle.

La dimension de l'espace ambiant 2k (convention d'immersion des triangles, ou des cycles dans le plan), la dimension de volume fractal k d_f et la dimension de retour k d_s ne sont pas interchangeables. Une pente d'un estimateur quelconque n'est pas automatiquement la pente de retour.

## 2. Protocole initial, finitude et extension indépendante

Protocole initial fixé avant calcul : `b413acfbaefdc1eaf5afa3a09773154bd9b5b2542ea96cdf5b3625943fb5b129`. Cinq durées d'observation N=16,64,256,1024,4096. 128 paires DEV et 256 HELD par condition (16 blocs indépendants de 8/16 paires), 13 conditions physiques, soit 4 992 paires simulées. La vue pondérée non uniforme utilise les mêmes paires, non 384 observations supplémentaires. Les préfixes sont emboîtés et ne représentent pas des échantillons indépendants.

Famille principale m4 et m6, k1…4, deux marches départ commun au coin. Contrôles : plus petit gasket m3,k3, cycle128 produit4 (tore), départ commun uniforme m6,k3, départs indépendants stationnaires m4,k2, et marche à degrés normalisés m4,k1 (voir §5). Les noyaux diagonaux sont calculés indépendamment des rencontres simulées, par décomposition spectrale de la matrice P (facteur, pas produit). La mesure du d_s sur DEV utilise la pente du noyau16→256. Une seconde cohorte de 2 048 marches par condition tente d'estimer le retour empirique ; la géométrie est le comptage de boules par distance de graphe. La taille finie est qualifiée **avant toute conclusion d'asymptotique** : retour d'un facteur à 8192 ≥5 fois son plateau stationnaire, et écart des pentes locales DEV16→64 et64→256 ≤0,35 par facteur. Cette garde est un choix opérationnel prudent, pas une démonstration de limite infinie.

| Facteur | p(8192)/(1/V) départ coin | Garde |
|---|---:|---|
| m3 | 1,000 | refus |
| m4 | 1,000 | refus |
| m6 | 2,074 | refus |
| m7 | 6,212 | réussite |
| m8 | 18,631 | réussite |

**Sur les huit conditions principales initiales, 0/8 qualifient la garde.** Même si leur classement descriptif semblait favoriser 2 et 4, il ne constitue pas une validation asymptotique. Nous n'avons ni raccourci les réserves ni diminué le seuil 5.

Pour déterminer si le défaut vient de la taille, un nouveau volet m7/m8 a été gelé après le constat de cette garde indépendante (SHA `ccbc3760a60261234615f8ba214cee73d190943f15b0557546fbb331e3d3e507`). Toutes les durées, les autres règles et seuils, les produits k1–4, les budgets et les références sont inchangés. Nouvelles graines indépendantes, 8 conditions supplémentaires, 3 072 paires, aucune donnée initiale réutilisée comme réserve. La matrice est désormais propagée par multiplication creuse de vecteurs pour calculer le retour au coin sans le coût d'une décomposition dense sur m8. La méthode creuse reproduce le noyau dense m4 à très faible erreur. Cette extension choisie par la garde de support, non par les scores réservés, réussit 8/8. L'échec initial est conservé intégralement.

Total : 8 064 paires indépendantes (deux phases d'étude distinctes), sans compter la seconde vue pondérée comme nouvelles paires.

## 3. Géométrie, transport et mesure indépendante de la dimension spectrale

Au coin du gasket m7/m8, les pentes de retour DEV donnent par facteur un d_s fini de 1,44994 (contre valeur théorique 1,36521), donc sur les quatre produits 1,44994 ; 2,89987 ; 4,34981 ; 5,79974. Le d_s fini du produit k3 est au-dessus de 4, comme la théorie, mais ne lui est pas égal exactement. Les effets log-périodiques/du départ et les échelles finies existent.

Les volumes de boules en distance de graphe sont calculés par convolution exacte des histogrammes de distance depuis le coin. Sur m7/m8, entre rayons4→16, d_f fini≈1,518 pour k1 et≈3,987 pour k3 (théoriques1,585 et4,755). Le produit utilise la métrique somme des distances de facteurs. La marche est estimée indépendamment dans la cohorte de 2 048 marcheurs par la pente du rayon médian entre DEV16→256 : k1 m7/m8 donne d_w estimé≈2,213 ; k3 m7/m8≈2,134, contre 2,322 théorique. Ces écarts ne sont pas une calibration ajustée sur les rencontres.

La mesure empirique de d_s par retour effectivement observé à la position de départ est rare pour les produits. Condition préfixée : au moins 20 retours à chaque extrémité DEV, sinon refus. Seules m4,k1 et m6,k1 se qualifient dans l'initial, et m7,k1/m8,k1 dans l'extension. Par exemple m7,k1 donne 319 retours sur 2048 à16 et26 à256, d_s empirique=1,8085 ; m8,k1 318 et41, d_s empirique=1,4777. **Aucun k3 ou k4 ne qualifie l'estimation empirique indépendante de d_s.** Les noyaux exacts issus du graphe sont indépendants des données simulées de rencontres, mais partagent l'hypothèse de ce graphe. La qualification ne saurait être annoncée comme mesure spectrale expérimentale dans ce régime.

## 4. Duel de références, réserves indépendantes

Deux coefficients non négatifs a,b sont ajustés aux moyennes DEV16,64,256 avec la forme cumulative a+b g(ln(N/16)), où g(u)=expm1(αu)/α ou u si α=0 et α=(r−d)/2. Les références fixes r=2,3,4,5,6 sont toutes évaluées ; d est tour à tour spectral DEV fini, spectral théorique, dimension fractale de volume, dimension ambiante ou pente finie de volume. Des comparateurs constante, exposant libre DEV et noyau exact sont inclus. Réserves HELD1024/4096 sur des paires indépendantes, mêmes échelles et même protocole. Aucun seuil ni meilleur estimateur sélectionné pour adoption après lecture de HELD.

Sur les 8 conditions **qualifiées de l'extension**, moyenne équilibrée des MAE log :

| Référence fixe en coordonnée spectrale DEV | S synchrone | O asynchrone |
|---|---:|---:|
| 2 | **0,042494** | 0,872194 |
| 3 | 0,179346 | 0,536856 |
| 4 | 0,432273 | **0,108524** |
| 5 | 0,757246 | 0,468148 |
| 6 | 1,154616 | 1,082694 |

En dimension spectrale théorique, les mêmes seuils 2 et4 obtiennent respectivement 0,034183 et 0,063987. Le noyau exact demeure meilleur (0,027864 et0,032465). En prenant naïvement la dimension fractale géométrique, le seuil4 asynchrone obtient 0,203407 ; l'ambiante favorise même r=5 (0,194001), au lieu d'identifier le seuil spectral. L'exposant libre DEV obtient respectivement0,292924 et0,158895. La forme théorique dépasse donc ici l'ajustement libre, à l'échelle de l'agrégat ; pas de garantie uniforme sur chaque condition. Toutes les alternatives et leurs écarts sont conservés.

Le premier volet m4/m6 donne seulement un résultat descriptif : coordonnée spectrale DEV r=2 synchrone MAE0,10558, r=4 asynchrone0,32579, avec noyau exact0,02418/0,02921. Le finite-size plateau explique pourquoi ce volet ne peut pas servir de validation des seuils. Dans l'extension, le noyau et les comptes expérimentaux relationnels simulés concordent descriptivement : 80 cellules DEV et80 HELD, maximum écart standardisé selon l'erreur de bloc1,795 et2,137. Dans l'initial, les maxima sont 5,090 et3,804 ; 2 DEV et4 HELD dépassent3 erreurs standard, avec préfixes emboîtés et quelques erreurs standard nulles non évaluables. Pas de tests simultanés ni d'effacement de cas difficiles.

## 5. Contre-exemples : départ, domaine fini et degrés

- Même gasket m6,k3 : d_s DEV du coin4,350, départ commun uniforme4,008 ; O moyen HELD à4096 passe de8,016 à2,246. C'est l'effet du choix d'observation/départ, pas une nouvelle géométrie. Le cycle128,k4 a d_s DEV4,027 mais p(8192)/(1/V)=1,17 : finitude manifeste.
- Si les deux marches sont initialisées **indépendamment** à la stationnarité uniforme, leur rencontre à n'importe quel couple de temps vaut 1/V^k, sans loi transitoire de retour de départ commun. En m4,k2, S moyen HELD est nul à16, de sorte que le duel logarithmique est refusé ; O moyen HELD à4096 vaut1143,59. Un artefact de stationnarité ne doit pas recevoir une référence « fractale ».
- Marche normalisée lazy sur m4,k1 : P=(I+D_deg^-1 A)/2, mesure stationnaire π proportionnelle aux degrés. Le retour diagonal n'est **pas** égal à la rencontre ordinaire. Par réversibilité, c'est la rencontre pondérée par π(x)/π(y) qui se ramène au retour au même départ x. Nous avons conservé les deux comptages sur les mêmes trajectoires. O HELD à4096 : ordinaire141983,96, pondéré71554,41. Le calcul par historique des lignes de transition donne des moyennes théoriques139445,97 et70275,65. La relation pondérée-retour vérifiée numériquement a erreur absolue max8,73e−11 ; la confusion raw/retour produirait une différence de 69170,32. La probabilité de rencontre stationnaire ordinaire vaut somme π²=0,008179647, différente de la fausse hypothèse uniforme1/V=0,008130081. Le retour stationnaire au coin vaut π_coin=0,004115226.

Ces exemples imposent de déclarer l'observable, la symétrie/réversibilité, le départ, les poids et l'échelle. Ils renforcent C8–C10 au niveau de la qualification sans inventer une nouvelle classe physique.

## 6. Les 29 champs, valeurs réelles du calcul

V3.6.1 gelée SHA `b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732`. Sur les conditions coins symétriques (10 initiales et8 extension), quatre chemins indépendants supplémentaires par condition, plus quatre vues couplées projetant le produit m6,k3 sur un seul facteur. Flux scalaires séparés : coordonnée de premier facteur dans l'immersion ou l'indice de cycle périodique déclaré, et distance totale au départ sur le graphe produit. Préfixes256/512, résolution entière1, pas de simulation1 déclaré. Aucun champ n'est converti automatiquement en dimension de support.

304 batteries, 8 816 entrées typées : 8 228 numériques disponibles, 304 catégories, 284 non-estimables. Toutes les valeurs individuelles et supports sont archivés. Par exemple, à512 points, la médiane Levina–Bickel sur la première coordonnée vaut5,017 pour m6,k1 et5,398 pour m6,k3 ; les spectrales théoriques respectives sont1,365 et4,096. Cette ancre de plongement de série ne mesure pas ici la dimension spectrale du graphe. La projection au premier facteur conserve exactement le flux de première coordonnée : 8 batteries et 232/232 champs sont identiques. Aucun traitement du même flux seul ne peut reconstituer l'espace caché ; une acquisition complémentaire et un contrat d'observabilité sont indispensables.

## 7. Décision, reproduction et archives

Conserver la référence 4 comme seuil **spectral et observable-spécifique** pour les intersections asynchrones sous une loi de retour adéquate. Conserver 2 pour les rencontres synchrones. La théorie doit distinguer dimension géométrique, exposant de marche, dimension de retour, modèle d'observation, départ et mesure stationnaire. Sur un graphe fini, un plateau remplace l'asymptotique infinie ; sur un graphe de degrés non uniformes, le poids correct dépend de l'observable. Il faut d'abord mesurer/qualifier le retour ou son équivalent physique, et ne pas déclarer tous les champs spectraux par convenance. Aucun résultat ici n'autorise une nouvelle classe physique, une cascade causale, ou un seuil universel.

Tout le code, les graphes synthétiques, les comptes, les valeurs des 29 champs, les réserves et les graines sont archivés. Rejeux exacts à l'octet près des deux générations (workers3/2), des mesures et des deux analyses. Audit indépendant par voisinages reconstruits, parcours BFS de géométrie, Propagation creuse (au lieu du noyau spectral), spectre trace et compteurs de tuples sur premier et dernier blocs de chaque partition : 1 395 assertions, 880 comptes directs, erreur relative de noyau max1,39e−12 (initial) et5,49e−15 (extension). Les figures SVG sont déterministes.

```sh
python generate.py --protocol protocol.json --pairs pairs.npz --graphs graphs.npz --transport transport.npz --receipt receipt.replay.json --workers 2
cmp generation_receipt.json receipt.replay.json
python generate_extension.py --protocol protocol_extension.json --pairs pairs_extension.npz --graphs graphs_extension.npz --transport transport_extension.npz --receipt receipt_ext.replay.json --workers 2
cmp generation_extension_receipt.json receipt_ext.replay.json
python analyze.py graphs.npz pairs.npz transport.npz --out results.replay.json --private blocks.replay.json
cmp results.json results.replay.json
python analyze_extension.py graphs_extension.npz pairs_extension.npz transport_extension.npz --initial-graphs graphs.npz --out results_ext.replay.json --private blocks_ext.replay.json
cmp results_extension.json results_ext.replay.json
python measure.py graphs.npz transport.npz /path/TLog_V3_6_1_Universel_Candidate.py --out measurements.replay.json --summary measures.replay.json --workers 2
cmp measurement_summary.json measures.replay.json
python measure.py graphs_extension.npz transport_extension.npz /path/TLog_V3_6_1_Universel_Candidate.py --out measurements_ext.replay.json --summary measures_ext.replay.json --workers 2
cmp measurement_summary_extension.json measures_ext.replay.json
python plots.py results.json results_extension.json figures.replay
sha256sum -c SHA256SUMS
```

Les commandes illustrées supposent des fichiers régénérés dans le dossier courant (ou pointer explicitement vers ../private/ depuis public/). Pour l'audit, le script reçoit un dossier racine avec les noms public/results.json, public/results_extension.json, private/graphs.npz, private/pairs.npz, private/transport.npz, private/measurements.json et les homologues extension. Dans la disposition de l'archive, les fichiers synthétiques sont sous private/ et les autres sous public/ ; exécuter `python public/audit.py . --out audit.replay.json`. Aucun fichier privé humain, aucune source de données extérieure redistribuée.
