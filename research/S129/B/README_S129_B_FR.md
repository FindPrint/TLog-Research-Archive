# S129-B — Masse géométrique, dimension spectrale et transport : quand la frontière 4 apparaît
**Verdict :** une frontière exactement à 4 apparaît pour la dimension **spectrale locale** du premier moment du retour, sous les hypothèses du modèle. Elle peut être obtenue avec une géométrie de masse 1, 4 ou 5, et une géométrie de masse 4 peut aussi donner une divergence non marginale. Ce résultat renforce une interprétation conditionnelle de TLog et réfute l'assimilation automatique de la dimension de structure, du plongement temporel et du seuil de transport. Ce n'est pas une validation physique universelle de 4.

## Périmètre et dérivation exacte
Ce banc synthétique déterministe n'utilise aucune donnée physique ou dimension calculée par les 29 estimateurs. Les graphes et les lois de transport sont déclarés, les retours mesurés numériquement directement à partir de générateurs de Markov sur graphes finis. Les tailles et échelles sont gelées (voir protocole). 
On note D_H ici l'exposant de **croissance de masse d'une boule dans la métrique de départ** (convention de dimension effective de graphe). Un graphe discret fini ou dénombrable n'a pas une dimension de Hausdorff euclidienne continue égale à cet exposant par définition ; l'usage de D_H est un raccourci de volume-growth dimension et ne doit pas être confondu avec une dimension fractale de limite continue. La dimension spectrale locale d_s est définie par p(t)∼C t^(−d_s/2) dans la limite infinie, si cette asymptotique existe. m de Takens/Géométrie de mesure n'est utilisé dans aucune de ces deux quantités.

### Même croissance géométrique, transport différent
La grille carrée et le graphe peigne bidimensionnel ont même nombre de sommets B(r)=1+2r(r+1) dans une boule géodésique de rayon entier r autour de l'origine. Dans le peigne, on ne peut se déplacer horizontalement que sur la ligne y=0. Ce goulot change le retour local d'une marche continue symétrique à taux un par arête. Le degré n'est pas artificiellement normalisé. Le retour de la ligne infinie suit t^(−1/2), celui de la grille t^(−1). Pour le retour au pied d'une dent du peigne, on calcule exactement le transformé de Laplace grâce à Fourier dans la direction de la ligne :
- ligne verticale : résolvante diagonale 1/√[s(s+4)] ;
- bloc de Fourier horizontal k : terme diagonal supplémentaire 2(1−cos k) au pied de dent ;
- intégrale de ces résolvantes par k donne G(s)=1/√[a(a+4)], avec a=√[s(s+4)].
Quand s→0, G(s)∼s^(−1/4)/√8. La fonction de retour, spectrale positive et monotone, a alors p(t)∼t^(−3/4)/(√8 Γ(1/4)) par théorème taubérien (densité monotone). Donc d_s=1.5, alors que D_H=2. Ce d_s est **local** et attaché à l'opérateur de transport déclaré ; une autre origine, un autre graphe ou un générateur normalisé peuvent demander une autre analyse.

La marche indépendante sur un produit cartésien a générateur somme des générateurs de coordonnées ; sa semi-matrice est un produit, son retour produit de retours, d_s somme des d_s et croissance de masse somme des exposants géométriques. Les volumes de boules produits ont été calculés exactement par convolution des couches entières jusqu'au rayon64 et vérifiés indépendamment. Il n'a pas fallu simuler un graphe produit géant.

### Même géométrie de départ, transport d'ordre différent
Pour le générateur fractionnaire L^α sur la ligne, α∈(0,1] (subordination du semigroupe markovien, sauts non locaux lorsque α<1), p(t)=1/π ∫_0^π exp[−t(2 sin(k/2))^(2α)] dk. Avec changement d'échelle k=t^(−1/(2α))u, p(t)∼Γ(1/(2α))/(2πα)·t^(−1/(2α)), soit d_s=1/α. D_H=1 pour la **métrique de la ligne de départ**, et non pour une métrique où tout saut non local serait une arête de longueur un. En particulier α=.25 donne d_s=4 et α=.2 d_s=5. Aucun de ces nombres n'est une dimension de plongement de signal scalaire.

### Relation mathématique avec TLog, et sa limite
Si p(t)∼C t^(−d_s/2), le moment de retour ∫ t^k p(t) dt à long temps diverge en puissance pour d_s<2(k+1), logarithmiquement si d_s=2(k+1), et converge si d_s>2(k+1) (pour le problème infini). Pour k=1, la frontière vaut 4. Pour k=0 elle vaut 2 et pour k=2 elle vaut 6. Le nombre vient de l'ordre de moment choisi, pas d'une propriété métaphysique de 4.

On mesure la bande A_k(T)=∫_T^{2T} t^k p(t)dt. Sa pente de ratio logarithmique tend vers k+1−d_s/2 ; en particulier, pour k=1 :
\[
-2\ln\frac{A_1(2T)}{A_1(T)}\longrightarrow (d_s-4)\ln(2).
\]
Cette identité asymptotique est conditionnelle au retour spectral et à la composition d'échelles. Ici n=b=2 est un rapport d'échelles, pas le nombre de points d'une série; le signe d'une tension de dimension de structure ne donne pas cette identité. Tout graphe fini considéré a p(t)→1/volume, donc ses moments non centrés divergent éventuellement pour tout k≥0. « Fini » ou « marginal » dans ce rapport se réfère à la limite infinie ou à une bande intermédiaire qualifiée, pas à la limite t→∞ d'un graphe fini.

## Calcul fini sur tailles réservées
Pour G, cycles 65/129/257 en DEV/CAL/HELD, retour par spectre de blocs verticaux Fourier et réduction au sous-espace cosinus pair ; poids du retour non négatifs, somme1, poids du mode constant 1/volume. Les produits sont évalués par factorisation du noyau de chaleur et non simulation de graphes géants. Pour F, anneaux épinglés (tailles différentes selon α pour limiter la saturation, voir protocole), somme spectrale tronquée lorsque exp(−λT)≤exp(−70) ; contribution omise au retour ≤exp(−70), aux moments borne déclarée. Les moments sont évalués analytiquement terme à terme (Taylor stable à petit λT), vérifiés par quadrature 32/64 sur termes représentatifs. Pour G, quadrature de Gauss-Legendre 32/64 sur les bandes entières; F retour indépendant de ligne infinie par intégrale de Fourier.

La qualification est stricte : CAL vs HELD ≤5% aux temps T,2T,4T et deux bandes ; p(4T)×volume HELD≥20 ; F retour comparé à l'infini ≤5%. Toute violation conserve le résultat numérique mais reçoit NON_QUALIFIED_FINITE_SIZE. Les tailles réservées ne servent pas au fit de puissance libre (DEV T=1..16 uniquement). Cette expérience est numérique et déterministe, la « réserve » ne constitue pas une cohorte statistique indépendante. Le garde est un test de stabilité à deux tailles, pas une preuve mathématique de convergence uniforme.

## Résultat principal
33 cellules réservées (11 lois/graphes × trois temps T=128,256,512). **12 qualifiées, 21 refusées.** Les 12 qualifiées respectent le signe pré-déclaré du premier moment, la tolérance .25 de dimension spectrale et .125 de pente de bande. Sur les 8 cellules qualifiées où D_H≠d_s (six graphes/lois distincts), le modèle spectral bat le modèle masse dans 8/8. Sur toutes les 12 qualifiées, erreurs absolues moyennes de pente de bande :

| Prédiction | Erreur moyenne |
|---|---:|
| d_s spectrale connue | .003918 |
| D_H masse connue | .412989 |
| Puissance libre estimée DEV | .046496 |
| Constante (marginal pour tout) | .792725 |

Ce classement découle d'un générateur théorique connu : il n'établit pas qu'un estimateur de dimension quelconque bat une méthode directe sur données réelles.

| Graphe/loi, T=128 | D_H | d_s connu | d_s estimé directement | log2 A1(2T)/A1(T) | Statut |
|---|---:|---:|---:|---:|---|
| COMB |2|1.5|1.5133|1.2445|qualifié |
| COMB2 |4|3|3.0266|.4888|qualifié |
| COMB2_LINE |5|4|4.0273|−.0116|qualifié |
| COMB3 |6|4.5|4.5399|−.2671|qualifié |
| GRID4 |4|4|4.0028|−.0010|qualifié |
| F α=1 |1|1|1.0007|1.4998|qualifié |
| F α=.5 |1|2|2.0000|1.0000|qualifié |
| F α=.25 |1|4|3.9999|.0002|qualifié |
| F α=.2 |1|5|4.9996|−.4992|**refus** |

Les quatre autres cellules qualifiées sont F α=1 et .5 à T256/512. Les graphes G LINE/GRID2 de taille choisie sont refusés par le garde de plateau même lorsque leur pente semble proche de la théorie (F permet de mesurer la ligne sur des tailles plus grandes). F α=.2 n'est **jamais qualifié** : écart CAL/HELD .0654 déjà à T128, supérieur à .05. Le rapport conserve ce contre-exemple à la résolution disponible, sans modifier la taille ni le seuil après coup. COMB2_LINE montre que la marginalité spectrale 4 ne correspond pas à une géométrie de masse 4 ; COMB2 montre qu'une géométrie de masse 4 n'impose pas une marginalité. L'ordre fractionnaire permet même une marginalité spectrale 4 avec masse de départ 1.

Les moments supplémentaires sont vérifiés sur les mêmes retours : pour F α=.5, d_s=2, k=0 donne une pente ≈0 tandis que k=1 ≈1 et k=2 ≈2 ; COMB2_LINE d_s≈4 donne k=0 ≈−1.012, k=1≈−.012 et k=2≈.989. Cette variation explicite la dépendance au moment choisi. La frontière théorique à 6 pour k=2 n'est pas franchie/encadrée dans ce banc numérique (aucun d_s qualifié ≥6), ce qui est une limite du test et non une validation de 6.

## Audit et reproduction
Le banc exécute 1 436 assertions de spectre, normalisation, monotonie, garde et quadrature. L'audit.py indépendant (sans import de study.py) reproduit 562 conditions : huit retours de graphes au moyen du Laplacien creux réel appliqué à une masse initiale par expm_multiply, sans Fourier du programme principal (erreur relative maximale 1.87e−14), douze retours fractionnaires par somme de Fourier indépendante, intégrale infinie avec variable différente, convolution exacte des masses, factorisation, ratios, garde et agrégats réservés. Les fichiers résultats et audit sont rejoués et comparés à l'octet près. Les graphes et poids ne contiennent aucune mesure humaine, tierce ou donnée propriétaire.

Lancer :
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --out votre_resultat.json`
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit.py --input votre_resultat.json --output votre_audit.json`
Les sources, protocole, sceau, résultats et replays sont inclus dans les ZIP.
   
## Suite scientifique
Tester une observable de retour réellement mesurée dans un système à géométrie et mécanisme indépendamment caractérisés, calibrer unités/échelles et dissocier D_H, d_s, grandeur physique D et m de reconstruction. Une référence critique peut être conditionnellement démontrée pour le moment/transport spécifié ; rien dans ce banc ne permet de remplacer cette spécification par une référence 4 universelle ou d'adopter un nouveau verdict TLog. Aucune modification du monolithe.
