# S105-D — Seuil dimensionnel d’intégrabilité d’un champ gaussien spectral

**Statut.** Étude numérique d’un modèle physique stipulé, indépendante des marches aléatoires de S104-C. Aucun échantillon expérimental réel, aucune validation clinique ou loi universelle. Toutes les données archivées sont synthétiques. V3.4.6, le registre des 29 estimateurs et les théories originales n'ont pas été modifiés. L'objet ici est une observable physique définie et un axe d'échelle explicite, pas une estimation de D à partir de ces 29 champs.

## 1. Preuve conditionnelle

On définit des amplitudes indépendantes de modes réels par un Hamiltonien gaussien:
$$
H_p=\tfrac12\sum_k \Omega(k)^p X_k^2,\quad p\in\{1,2,3\},\qquad \Omega(k)=|k|^2.
$$
À température réduite égale à 1, l'équilibre d'une amplitude est $X_k\sim N(0, |k|^{-2p})$. Il s'agit d'un champ gaussien avec énergie de gradient (p=1), de courbure spectrale (p=2), ou de dérivée d'ordre supérieur (p=3), dans cette idéalisation. Aucun processus d'Ising interactif n'est simulé.

La fluctuation quadratique intégrée dans l'anneau $1/b\le |k|\le 2/b$, normalisée **par l'aire connue** de la sphère unité en dimension D (constante d'unités indépendante de b), est
$$
Q_p(b)=\int_{1/b}^{2/b}r^{D-1-2p}\,dr
=\begin{cases}
\dfrac{2^{D-2p}-1}{D-2p} b^{2p-D},& D\ne2p,\\
\ln 2,& D=2p .
\end{cases}
$$
Pour des échelles b positives, $R=2p$, et pour deux échelles distinctes:
$$
\ln\frac{Q_p(b_2)}{Q_p(b_1)}=(R-D)\ln\frac{b_2}{b_1}.
$$
Le signe est **opposé** à celui de TLog canonique $(D-R)\ln(b_2/b_1)$. Le seuil est fixé par la raideur de l'opérateur et l'observable, non par une réinterprétation de D. En particulier, la forme originale avec 4 et $n=b_2/b_1$ correspond ici au seul cas p=2.

L'intégrale cumulative des fluctuations entre $1/b$ et 1, pour $b>1$, vaut
$$
V_p(b)=\int_{1/b}^{1}r^{D-1-2p}dr=
\begin{cases}
(1-b^{2p-D})/(D-2p),&D\ne2p,\\
\ln b,&D=2p.
\end{cases}
$$
Elle diverge en puissance pour D<R, logarithmiquement à D=R, et converge pour D>R. À D=R la tension relative du *shell* est nulle, tandis que la fluctuation cumulée croît. Cette distinction rigoureuse interdit d'appeler la tension nulle « absence de dynamique ». Il s'agit d'un **seuil d'intégrabilité infrarouge de fluctuations gaussiennes**, pas la dimension critique supérieure d'une théorie interactive φ⁴ ou d'un point de Lifshitz. Ces notions ne sont pas interchangeables.

## 2. Protocole et indépendance

- Gel local de `protocol.json` et `study.py` avant toute simulation; gel TRAIN avant exécution HELD. Dimensions D connues par construction, jamais imputées par volume ou par n.
- 90 groupes TRAIN (D impaires 1–9), 360 HELD (D=1–10; 60 par p et famille, 6 répétitions indépendantes par D), 80 mondes de filtre caché, 40 mondes de mélange d'opérateurs, plus 48 groupes pour la variance cumulative (24 TRAIN et 24 HELD). Indépendance par tirages PRNG successifs distincts; les groupes par p sont des instanciations séparées de la même construction mathématique, pas trois preuves indépendantes de physique.
- Quatre échelles TRAIN 2,3,5,7 et quatre échelles HELD inédites 4,8,16,32; 4096 amplitudes par anneau et 8192 par intégrale cumulative. Au total 10 911 744 amplitudes simulées. b est un rapport d'échelles, jamais le nombre de points. Pas de reconstruction d'une chronologie.
- Simulation: rayon uniforme en log, jacobien $r^D\ln 2$ dans l'anneau, direction uniforme sur la sphère; amplitude gaussienne tirée indépendamment. L'intégration de ce volume continu simule une densité de modes, **pas** les modes discrets d'un réseau de taille finie. Pour p différent, aucun réemploi de tirages.
- Famille HELD supplémentaire: symbole de réseau $\Omega(k)=\sum_i 4 a_i\sin^2(k_i/2)$ à poids géométriques fixés $a_i=\mathrm{linspace}(0.7,1.3,D)$, simulé comme dispersion sur annulus continu. Anisotropie fixée et non ajustée, dépendance finie en b. Référence 2p est asymptotique, pas identité exacte pour cette dispersion.
- Comparatifs gelés: R fixes 2/4/6, R libre par p TRAIN seulement, affine libre TRAIN, R commun TRAIN, quadrature oracle indépendante pour la dispersion. Pas de recalage d'échelle. Incertitude 99 % par bootstrap apparié de groupes stratifiés par D, 2000 réplicats; elle concerne ce générateur, pas l'incertitude de réalités physiques.
- La variance cumulative est une lecture supplémentaire échantillonnée avec graines distinctes, autre intervalle [1/b,1], mêmes hypothèses de champ. Ses trois modèles sont appris uniquement sur son lot TRAIN distinct et évalués sur les observations HELD; script figé avant les deux lots. Ce n'est pas une réplication physique externe.

## 3. Résultats principaux

Toutes les six portes préfixées passent, **conditionnellement au générateur stipulé**.

| p | R libre TRAIN | MAE R correct HELD continuum | MAE R correct HELD anisotrope | MAE R4 continuum | MAE R4 anisotrope |
|---:|---:|---:|---:|---:|---:|
| 1 | 1.99629 | 0.01527 | 0.01741 | 1.99478 | 2.00627 |
| 2 | 3.99923 | 0.01081 | 0.01688 | 0.01081 | 0.01688 |
| 3 | 5.99631 | 0.01272 | 0.01506 | 2.00188 | 1.99547 |

R commun TRAIN = 3.99728, c'est-à-dire proche de 4, **par équilibre de la grille p**. Il est toutefois inadapté aux opérateurs p=1 et p=3. Un ajustement unique global à 4 serait ici mathématiquement trompeur. Gains des références correctes contre chacune des deux mauvaises références: IC99 inférieurs strictement positifs pour les 12 comparaisons préspécifiées. La pente absolue maximale aux cas D=2p ne dépasse jamais 0.02689 sur HELD.

Exactement à la marginalité, le modèle logarithmique prédit les quatre nouvelles échelles de variance cumulative bien mieux que la puissance pure ou l'affine en b (erreur absolue sur ln de Q):

| D=2p | Logarithme | Puissance libre | Affine en b |
|---:|---:|---:|---:|
| 2 | .01520 | .31946 | .36590 |
| 4 | .01117 | .30916 | .36222 |
| 6 | .01962 | .29633 | .35089 |

Ici les vraies valeurs moyennes sont exactement ln(b) par construction; le résultat prouve que le banc détecte cette forme imposée et la distingue des comparateurs sur sa grille, non que le logarithme est universel. Une puissance avec décalage ajustable serait un comparateur plus souple non testé; notamment $(b^a-1)/a\to\ln b$ quand $a\to0$, donc la distinction ne vaut pas contre toutes les formes puissances.

## 4. Contre-exemples : C8, et fragilité d'une référence apparente

**Filtre instrumental caché.** Si l'instrument mesure $Y_k=X_k/|k|$, alors conditionnellement à chaque k,
$$
Y_k\sim N(0, |k|^{-2(p+1)}).
$$
C'est exactement la loi du champ physique d'ordre p+1 observé sans filtre. Même accès à tout l'ensemble des modes ne lève pas cette ambiguïté distributionnelle. La référence apparente se déplace de 2 à 4 ou de 4 à 6 sans modification de la raideur physique.

| p | MAE R physique avant correction | MAE R apparent | MAE R physique après correction connue |
|---:|---:|---:|---:|
| 1 | 2.00450 | .01389 | .01544 |
| 2 | 2.00219 | .01273 | .01225 |

La correction $Y_k|k|$ est possible **seulement si le transfert instrumental est déclaré indépendamment**. Elle n'est pas une méthode pour estimer un filtre inconnu à partir des mêmes données. Les vues brute/filtrée/corrigée sont appariées dans les 80 mondes; elles ne sont pas trois groupes indépendants.

**Mélange d'opérateurs.** Une raideur (Omega^p+0.04\Omega) introduit une échelle de crossover et devient dominée par le terme d'ordre inférieur à grand b. Sans retoucher aucune référence, MAE de R=2p = 1.27061 (p=2) et 3.76146 (p=3), bien au-delà de 0.25; R=2 donne .72939 et .23854. Cette famille de challenge est en dehors de l'hypothèse d'échelle pure. Préserver les profils locaux, ne pas sauver le diagnostic en réajustant secrètement une référence.

**Conséquence.** La mesure relative et son équation peuvent être définies universellement comme construction mathématique. La référence physique et l'identifiabilité ne le sont pas. Pour un futur test empirique indépendant, exiger des spectres expérimentaux calibrés sur plusieurs systèmes et longueurs, une dispersion/observable ou perturbation mesurée par une chaîne indépendante, un protocole de mesure déclaré, des dimensions physiques établies a priori, des vraies répétitions par réalisation et des comparateurs physiques concurrents. Ni image déterministe, ni estimateur supplémentaire ne résout l'alias exact sans observation indépendante.

## 5. Reproductibilité

```bash
sha256sum -c GEL.sha256
OPENBLAS_NUM_THREADS=1 python study.py --phase train --output train.json
sha256sum -c TRAIN.sha256
OPENBLAS_NUM_THREADS=1 python study.py --phase held --output results.json
OPENBLAS_NUM_THREADS=1 python audit.py
python plot.py
sha256sum -c SHA256SUMS.txt
```

L'audit indépendant ne charge pas le code de simulation : 3346 assertions (pentes par différences de paires, contrôles d'intégrales par quadrature, ajustements, métriques, bootstrap, correction et portes). La quadrature QMC anisotrope, avec deux ensembles Sobol indépendants des tirages du banc, donne une différence maximale de pente 1.114×10⁻⁵ entre les deux graines et MAE .00528 face aux pentes moyennes observées. C'est une approximation numérique diagnostique, pas une vérité mesurée. Rejeu intégral TRAIN et HELD byte à byte exact dans le même environnement. Le manifeste distingue code, protocole, agrégats par monde, résultats, audit et figures; il ne promet pas l'identité binaire entre architectures.

## 6. Sources et portée

- G. E. Uhlenbeck et L. S. Ornstein, [On the Theory of the Brownian Motion](https://doi.org/10.1103/PhysRev.36.823), *Physical Review* 36, 823 (1930), référence primaire historique pour le modèle gaussien de relaxation. Le présent calcul d'équilibre est dérivé ci-dessus, et ne reproduit pas une série expérimentale de cet article.
- R. M. Hornreich, M. Luban et S. Shtrikman, [Critical Behavior at the Onset of k-Space Instability on the λ Line](https://doi.org/10.1103/PhysRevLett.35.1678), *Physical Review Letters* 35, 1678 (1975), contexte primaire de multicriticité et d'anisotropie. Mentionné pour distinguer les problèmes, non comme preuve que nos seuils gaussiens sont des dimensions critiques supérieures de systèmes interactifs.

**Conclusion S105-D :** 6/6 contrôles du modèle gaussien stipulé; réfutation constructive d'une référence 4 unique pour tous les opérateurs/observables. Aucune preuve de l'équation comme loi physique agnostique, aucune promotion de la référence 4, aucune mise à jour du monolithe.
