# S71-V — Peut-on distinguer saturation, criticité, complexité, chaos, divergence et nul ?

## Verdict indépendant

**Oui, il faut séparer ces notions pour les mesurer ; non, elles ne forment pas une partition naturelle de quatre ou cinq états exclusifs.** La variante proposée C1 saturation, C2 criticité, C3 complexité, C4 chaos, C5 nul est une hypothèse de réorganisation instrumentale féconde, pas une nouvelle loi physique validée. Elle perd une distinction essentielle si la divergence n'est plus explicitement mesurée. Un système peut être à la fois confiné et chaotique, complexe dans un sens et de faible complexité dans un autre, divergent sans chaos, ou neutre sans criticité.

Conserver le texte théorique original, ses quatre rôles C1 saturation, C2 criticité, C3 divergence, C4 référence/nul, et le monolithe V3.2.5. Ajouter **dans le laboratoire séparé** une hypothèse de carte multi-axes : S, K, D, H, C et Q (S confinement, K criticité, D divergence, H chaos déterministe, C complexité typée, Q qualification du nul). Ce sont des coordonnées de travail ; Q est une couche de preuve et ne constitue pas une phase. Les anciennes classes restent identifiées par leur numéro et leur provenance, les nouvelles par un espace de noms distinct (VARIANT-C1…C5, pas de réétiquetage silencieux).

Source vérifiée SHA-256 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`. Les deux textes théoriques embarqués restent inchangés ; leurs empreintes extraites sont dans CHECKS.json. Le registre opérationnel est 7/5/6/11 = 29 champs, dont 28 numériques et un catégoriel. L'audit S70 fournit les estimands exacts ; il n'y a pas 29 mesures indépendantes de chaos ni 29 dimensions commensurables.

## 1. Définitions non circulaires et vérité indépendante

| Axe | Définition de travail, à fixer par domaine | Vérité de référence possible | Ne prouve pas |
|---|---|---|---|
| S, saturation/confinement | bornage d'une trajectoire ou existence d'un domaine positivement invariant/absorbant, éventuellement borne de masse/énergie déclarée | théorème sur le flot, enveloppe d'énergie, excursion connue ; distinguer tout état et état initial | absence de chaos |
| D, divergence | croissance d'une amplitude d'état, échappement non borné ou expansion tangentielle : trois phénomènes distincts | distance à origine/invariant, taux de croissance radial, évasion ; exposant tangent séparé | chaos ou complexité |
| K, criticité | proximité d'un changement qualitatif identifié dans une famille paramétrée ; mode mou, taux de retour ou loi d'échelle selon mécanisme | paramètre et bifurcation connus, réponse/susceptibilité indépendante, loi dynamique | universalité du nombre 4 ; nul d'un estimateur |
| H, chaos déterministe | dynamique déterministe sensible sur un ensemble invariant via une définition déclarée (p. ex. shift de Bernoulli ou entropie métrique positive) | système connu, partition génératrice, exposant tangent et mesure invariante qualifiés | croissance d'amplitude ; seul λ>0 sur une trajectoire ne suffit pas |
| C, complexité | vecteur d'estimands : information produite par temps, information stockée/prédictive, géométrie, organisation, ressources descriptives | entropie symbolique exacte, mémoire prédictive, dimension de mesure, structure du modèle | une quantité scalaire universelle |
| Q, référence/nul | hypothèse statistique explicite et comparable sous acquisition, support et calibration | distribution analytique, essais appariés, substituts sous hypothèse connue, contrôles de résolution | état physique « nul », preuve de chaos par rejet |

Les résultats doivent permettre NON_ESTIMABLE, NOT_APPLICABLE, ambiguïté par alias observationnel et « compatible avec le nul » (jamais accepté comme vérité). Pour S et D, distinguer valeurs finies à horizon fixé de l'asymptotique ; une fenêtre courte n'est pas une preuve de bornage global. Pour K, conserver la direction du paramètre physique et sa distance au point critique indépendamment du score calculé.

## 2. Contre-exemples mathématiques exacts

### 2.1 Chaos borné sans divergence d'amplitude

Sur le cercle unité, `B(x)=2x mod 1`. La mesure uniforme est invariante. Pour x hors ensemble dyadique de mesure nulle, la dérivée sur n itérations a module 2^n, donc λ=ln2 par itération. Les symboles `b_t=floor(2 B^t(x))` sont les chiffres binaires de x. Pour tout mot de m bits, l'ensemble des points qui le réalisent est un intervalle dyadique de longueur exactement 2^-m. Le taux d'entropie symbolique est donc 1 bit/itération. Cette partition est génératrice hors ambiguïtés dyadiques : elle identifie presque tout x par la suite des bits. Le système est déterministe, borné, à dynamique symbolique chaotique. La croissance tangentielle locale ne donne pas une croissance d'amplitude globale.

### 2.2 Divergence sans attracteur chaotique borné

Sur R, `L(x)=2x`. Pour x0≠0, |x_n|=2^n|x0|→∞ et λ=ln2, exactement comme la carte B en 2.1. Cependant aucune probabilité invariante non triviale n'existe sur R : si X a loi invariante, X et 2^n X ont même loi, donc
P(|X|>R)=P(|X|>R/2^n)→P(|X|>0).
Faire R→∞ implique P(|X|>0)=0. La seule probabilité invariante est δ0, dont le processus stationnaire est constant, à entropie nulle. Il ne s'agit pas d'un chaos récurrent sur un attracteur borné. Cela n'exclut pas que certaines définitions plus larges désignent une dynamique expansive non compacte ; précisément, le critère du chaos doit être déclaré. Le seul exposant tangent positif ne résout pas cette distinction.

### 2.3 Entropie stochastique et chaos déterministe : indistinguabilité observationnelle forte

Considérons le processus IID de bits équitables, et la sortie symbolique b_t de B avec initiale uniforme. Pour toute longueur m, chacune des 2^m chaînes a **exactement** la même probabilité 2^-m. Tous les observables mesurables de ces sorties ont donc la même distribution, y compris les 29 estimateurs, T_log, leurs seuils, les ablations et les relations entre fenêtres. Aucune classification de ces deux générateurs à partir des seuls bits ne peut battre le hasard équiprobable : pour toute règle δ, P(B classé IID)+P(IID classé B)=1. Une classe vaut bien une autre au niveau de l'observation, sans que les mécanismes soient identiques. Ajouter une mesure de l'état continu ou une intervention qui fixe/rejoue l'état initial modifie l'expérience et peut lever cette ambiguïté. Ce n'est pas un défaut d'un estimateur particulier.

### 2.4 Grande richesse de motifs, entropie asymptotique nulle

Une suite cyclique binaire de de Bruijn d'ordre m possède une période 2^m où chaque mot de m bits apparaît une fois. Avec une phase initiale uniforme, le processus est stationnaire. Pour toute longueur k≤m, les mots sont équiprobables et H_k=k bits, comme pour IID équitable. Pourtant H_k=m bits pour k≥m : le mot de m bits identifie la phase, et l'avenir est alors déterminé. Taux d'entropie asymptotique 0, information prédictive passée→future m bits. La période primitive est 2^m car le nombre de mots distincts exige au moins cette longueur. Le processus fini de période 2^m n'a pas de chaos symbolique métrique dans cette mesure invariante. A longueur fixée, augmenter m produit des témoins de « complexité apparente élevée » sans chaos. Ce mécanisme est un test plus discriminant qu'un simple signal périodique sinus.

### 2.5 Dimension géométrique et criticité ne sont pas équivalentes

Sur le tore T^d, le flot ou la carte de rotation `x→x+α modulo 1`, avec composantes de α rationnellement indépendantes de 1 pour la carte, conserve Lebesgue ; la rotation est une isométrie, tous exposants de Lyapunov nuls, pas d'expansion exponentielle ni croissance d'amplitude sur le tore. Sa dimension géométrique est d, arbitrairement grande. A l'inverse, le produit des cartes B sur T^d conserve Lebesgue et possède d exposants ln2 dans les coordonnées de la carte ; l'observation symbolique des d bits fournit d bits/itération. Le support a la même dimension géométrique d pour les deux mécanismes, les dynamiques sont radicalement différentes.

En particulier à d=4, T_log=(d−4)ln(n)=0 pour **tout n**, pour une rotation neutre comme pour ce système chaotique. A d=8, T_log>0 pour une rotation toujours confinée et non chaotique. A d=1, T_log<0 pour une carte déterministe chaotique bornée. Cela réfute l'identification universelle « dimension de mesure = régime dynamique ». Ne réfute pas une calibration spécifique de d_eff dans un domaine différent, mais oblige à distinguer la dimension physique mesurée et une signature instrumentale. 

La rotation relevée sur R, `u_t=u_0+tα`, diverge en position pour α≠0, mais sa projection modulo 1 est la **même** trajectoire sur T^d que la dynamique bornée. Une mesure repliée ne permet donc pas de trancher l'échappement dans l'espace de revêtement. La mesure du nombre de tours est complémentaire.

### 2.6 Criticité réelle sans chaos et sans saut de dimension géométrique

Famille pitchfork `x'=μx−x³`. Pour μ<0, x=0 est stable (linéarisation μ) ; pour μ>0, x=0 instable et les deux équilibres ±√μ stables (taux −2μ). A μ=0, x'=−x³ et
x(t)=x0/√(1+2x0²t).
Le retour est algébrique, non exponentiel ; aucun nouvel attracteur chaotique. Le confinement global suit du terme cubique négatif à grande amplitude pour chaque μ fixé. Le seuil qualitatif est μ=0, pas un changement forcé de dimension 1 à 4. Le taux de retour à l'équilibre tend vers 0 de part et d'autre. Une dynamique scalaire autonome régulière n'a pas le mécanisme de croisement nécessaire à un chaos récurrent non trivial. En contrepoint, x'=0 ou une rotation neutre sans paramètre bifurquant ont exposant nul sans qu'un point critique ait été spécifié. La condition λ≈0, ainsi que d≈4, ne suffit pas à prouver une bifurcation.

### 2.7 Le « nul » peut être complexe, chaotique en observation, ou dynamique simple

La suite IID précédente fournit une hypothèse nulle légitime pour un test de dépendance temporelle ; elle a un taux d'information maximal pour un alphabet binaire, pourtant aucune dépendance stockée. La sortie de B passe exactement ce même nul, y compris en population, malgré son mécanisme déterministe chaotique. Un signal Gaussien autocorrélé peut être nul pour un test de dynamique nonlinéaire contrôlant le spectre, mais non nul pour un test de bruit blanc. Un processus périodique peut être témoin nul d'une hypothèse de changement, mais non d'une hypothèse d'indépendance. **Le nul dépend de la question.** Les substituts IAAFT conservent certaines propriétés marginales/spectrales approximativement ; leur rejet n'identifie ni une forme précise de non-linéarité ni le chaos. La validité exige une hypothèse de génération ou d'échangeabilité et des contrôles identiques de support.

## 3. Complexité : trois sens au moins, non interchangeables

- **Information / entropie rate** H(X_t|passé) en bits/temps ou nats/pas, dépend de représentation et de cadence. L'IID équitable et la sortie symbolique de B ont h=1 bit/pas. Une période aléatoirement phasée a h=0; H(X_t) d'une sortie peut rester 1 bit malgré h=0.
- **Structure / information prédictive** E=I(passé;futur) dans un processus stationnaire (limites appropriées). IID équilibré E=0 ; de Bruijn d'ordre m E=m. Pour une chaîne de Markov binaire symétrique, probabilité de bascule p ∈(0,1), stationnaire uniforme, h=H_b(p) et E=1−H_b(p). La mémoire prédictive mesurée par entropie des états causaux vaut 1 bit pour p≠1/2, 0 à p=1/2, dans cette famille exacte. h, E et mémoire de modèle ne sont pas la même grandeur.
- **Complexité algorithmique** longueur du plus court programme produisant un objet (non calculable en général). LZ76 normalisée à longueur finie, entropie de permutation et SampleEn sont proxys de propriétés de symbolisation/motifs, pas des calculs exacts de Kolmogorov. Un générateur très simple peut produire des trajectoires à description longue à résolution imposée si conditions initiales inconnues. Une description du générateur courte n'implique pas que les mots observés ont tous description courte.
- **Géométrie/organisation** dimensions D0/D1/D2, voisinages, nombre effectif de composantes de variance, multifractalité et connectivité : familles d'estimands distinctes. Une organisation de basse dimension peut être chaotique ; une structure de haute dimension peut évoluer par rotation. Il n'est pas licite de sommer dimension, taux d'entropie, nats et pente tangentielle brute.

Pour le modèle hypothétique C3 complexité, je conserverais ces coordonnées séparées. On peut comparer leur information pour une cible définie après transformation calibrée (résidu signé, intervalle d'incertitude, rang nul ou performance prédictive); pas fabriquer une « dimension de complexité » par moyenne. C4-chaos proposé exige un oracle de dynamique déterministe et une continuité temporelle qualifiée. Hurst, spectral, entropies seules ne suffisent pas; MaxLyapunov par pas est un candidat local, pas un exposant asymptotique certifié.

## 4. Matrice qualitative des contre-exemples

| Système et espace déclaré | Confiné | Divergence d'amplitude | λ maximal | Chaos déterministe (critère déclaré) | Criticité paramétrique | Entropie rate / mémoire |
|---|---|---|---|---|---|---|
| Doublement cercle, mesure uniforme | oui | non | ln2 | oui, symbolique Bernoulli | non spécifiée | 1 bit / E=0 pour bits |
| x→2x sur R, x≠0 | non | oui | ln2 | pas de mesure invariante chaotique non triviale | non spécifiée | non-stationnaire, h métrique non attribuable sur l'orbite divergente |
| IID bit | oui (amplitude) | non | N/A, aucun flot tangent déterministe déclaré | non (mécanisme stochastique) | non spécifiée | 1 bit / E=0 |
| De Bruijn périodique, phase uniforme | oui | non | N/A pour automate | non | non spécifiée | 0 bit / E=m |
| Rotation T^d | oui | non | 0 | non (isométrie) | non spécifiée | h métrique 0 |
| Rotation sur R^d relevée | non | oui (linéaire) | 0 | non | non spécifiée | stationnarité de la position absente |
| Pitchfork μ=0, x'=−x³ | oui | non | 0 asymptotique | non | oui (famille μ) | état stationnaire δ0, taux 0 |

Les lignes ne sont pas des labels mutuellement exclusifs. Les exemples montrent que l'expansion tangentielle, l'amplitude, la dimension, la mémoire et les taux d'information sont dissociables. Ils ne démontrent pas que toutes combinaisons de coordonnées arbitraires sont physiquement réalisables dans toute famille. L'absence de stationnarité ou de flot tangent rend certains estimands non applicables, non nuls.

## 5. Relecture pratique des 29 champs et plan de calibration

| Groupe d'estimands (inventaire complet, classes historiques inchangées) | Champs | Oracles et conditions |
|---|---|---|
| Courbe / occupation | Higuchi, BoxCounting, Katz, Sevcik | courbes/lattice à support connu, échelles de temps/amplitude et résolution contrôlées ; pas de mélange automatique |
| Transitions de signes | Petrosian | ordre et répétitions contrôlés, pas de chaos certifié |
| Ordinal, motifs et dictionnaire | PermutationEntropy, SampleEn, LZ76_Witness | IID, Markov, de Bruijn à plusieurs ordres, taux et mémoire séparés ; normalisations et supports propres |
| Auto-affinité conditionnelle | DFA_Dim, Hurst, HurstRS_Raw | fGn/fBm à paramètres déclarés, plusieurs durées/cadences; Hurst=2−DFA_Dim si DFA valide (F3 toujours convention; natif repli RS) |
| Mesure de masse | CorrelationD2, InformationD1 | monofractales/multifractales avec D1,D2 distincts, même nuage correctement qualifié ; D2 natif plateau vs F3 pente finie, D1 boîte vs masse locale |
| Voisinages intrinsèques | TwoNN, LevinaBickel | nuages de dimensions et métriques connues, voisinage/tau/m/Theiler communs, projection et densité ; ne pas forcer les deux à 4 |
| Variance | PCAIntrinsic95, LocalPCA, MFA_Dim | rang/composantes et anisotropie connus ; PCA global F3 fractionnaire standardisée, native compte entier, sous-populations définies séparément |
| Graphe | VisibilityGraph, GraphDimension | graphe explicite et métrique, croissance BFS vs loi des degrés, distinguer topologie et dimension |
| Forme histogramme | FisherInfo | distribution et résolution/quantification contrôlées, non dimension |
| Fit spectral | SpectralBeta, SpectralR2, SpectralDimension, SpectralDimensionBruteInfo, SpectralRegime | processus à spectres connus et témoins non-powerlaw. β détermine d_brute=(5−β)/2, d_qualifiée conditionnelle égale à d_brute; R² qualité, catégorie non numérique. Un fit ≠ cinq preuves. |
| Croissance locale | MaxLyapunov | système tangent connu, séparation locale et horizon/horloge qualifiés, carte B vs L, retour critique, cap et Theiler ; étalon par temps physique distinct de pente par pas |
| Multifractale | MultifractalDeltaAlpha, SingularityFmax | cascade/mesures analytiques, q/plages d'échelle déclarés, même fit ≠ deux expériences |

Ces regroupements couvrent les 29 champs exactement. Les classer dans les nouveaux axes seulement comme **candidats instrumentaux**, non étiquettes de régime. C1 et C2 historiques ne changent pas d'identité : une géométrie basse ne constitue pas directement une preuve de saturation, ni une dimension apparente proche de 4 une preuve de transition. Pour évaluer C3-complexité et C4-chaos, **construire d'abord la vérité indépendante**, puis mesurer la valeur ajoutée des 29 champs, des groupes homogènes, des masques et des ajouts/retraits. C5-nul expérimental garde une hypothèse, des substituts qualifiés et la possibilité d'abstention; il ne prend pas une place dans un classificateur physique exclusif.

## 6. Falsification et identifiabilité : procédure recommandée

1. Pré-enregistrer un tableau multi-étiquette par groupe latent, avec états non applicables; séparer bornage, croissance radiale, expansion tangentielle, phase, mémoire et entropie. Les cas critiques exigent paramètres et lois de retour connues. Étiquettes définies avant extraction des 29 champs. Maintenir C3 historique et C4 historique en parallèle pour éviter toute confusion de nomenclature.
2. Faire varier dimensions physiques, dimension d'embedding, nombre de points et durée/cadence indépendamment lorsque possible. Une projection non injective peut fusionner états et mécanismes, même si l'estimateur est parfait. Une transformation bi-Lipschitz préserve certaines dimensions fractales, mais ne préserve pas tous les estimateurs finis, PCA variance ou signaux quantifiés. Le changement d'horloge modifie les taux par unité ; appliquer une conversion seulement si le temps a été déclaré. Un exposant positif de coordonnées transformées peut demander conditions de régularité sur la dérivée et son inverse.
3. Établir oracles dimensionnels, tangents et informationnels indépendants par construction. Les paires analytiquement indiscernables ne doivent pas servir à entraîner un détecteur miraculeux : score optimal sous observations identiques imposé comme borne. Fournir le coût/mesure supplémentaire qui lève effectivement l'alias, p. ex. observation continue plutôt que partition binaire ou compteur de tours plutôt que angle replié.
4. Bancs équilibrés par groupe, modèles simples puis +29, groupes source-alias, ajouts/retraits individuels, interactions 2/3/4 comparées aussi aux modèles d'ordres inférieurs, horizon 3×3 et directions de flux appariées. Une interaction symétrique permutée ne crée pas plusieurs preuves; un chemin d'ajout n'est pas médiation. Rangs nuls et multiplicité au niveau groupe, pas au niveau des fenêtres corrélées. Comparateurs de capacité équivalente et réserve indépendante; aucune sélection après résultats. Pour un critère d'adoption, exiger performance incrémentale calibrée au-delà des contrôles simples et des pseudo-groupes, spécificité, stabilité inter-famille, et abstention des cas insolubles.
5. C4-nul historique : tester branche à part, provenance des estimands et dépendances exactes. Un rejet du nul autorise « incompatible avec ce modèle de référence » et rien de plus. Les masques de qualification et les catégories sont des métadonnées d'évidence, pas de nouvelles estimations indépendantes.
6. T_log conservé sans correction silencieuse. Pour n>1, son signe n'apporte aucune information distincte de d−4; son amplitude augmente avec ln(n) pour d fixé. `T(2n,d)−T(n,d)=(d−4)ln2` exactement. Comparer n, longueur physique, dimension du support, référence 2/4/8, poids et échelles sans les confondre. Ni les entropies ni λ ni un code catégoriel ne sont d.

## 7. Contrôles exécutés, traçabilité

`counterexamples.py` reproduit sans calcul stochastique ni nouvelle graine réservée :
- 8 190 cylindres binaires de longueur 1 à 12, par fractions exactes ; équiprobabilité de tous les mots dans la projection déterministe ;
- 12 suites de de Bruijn : égalité des distributions jusqu'à m, et divergence des lois au pas m+1 ; les échantillons dyadiques servent uniquement de témoins arithmétiques pour une longueur finie (pas de simulation de chaos à long terme sur nombres dyadiques) ;
- 54 valeurs exactes de T_log/ln2 pour n puissance de deux, d et référence variés, identité du doublement ;
- 7 valeurs exactes du carré de la solution critique cubique, 6 multiplications tangentes exactes, 5 cas analytiques Markov (h/E en bits).
Les calculs sont des vérifications d'identités et de contre-exemples, pas une mesure d'efficacité des estimateurs ni une nouvelle campagne de données. L'archive inclut le code, les résultats et le présent rapport. Les textes théoriques source et le monolithe ne sont ni modifiés ni dupliqués. Le test se rejoue avec `python counterexamples.py /chemin/vers/TLog_V3_2_5_Universel_Candidate.py`.

**Conclusion :** l'intuition d'une séparation complexité/chaos est scientifiquement saine. L'erreur serait de simplement renommer C3 et C4 pour en faire de nouveaux détecteurs universels. Je recommande une carte d'observables et de preuves où divergence d'amplitude reste une coordonnée autonome, chaos exige un mécanisme indépendant, complexité devient un vecteur typé, et la référence nulle reste une hypothèse de test. Les contre-exemples exacts indiquent ce qu'aucun instrument fondé sur les mêmes observations ne peut départager; là se trouve la cible de la recherche.
