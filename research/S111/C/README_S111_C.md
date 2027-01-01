# S111-C — Observabilité conjointe exacte sous bornes déclarées

**Statut : preuve mathématique conditionnelle et banc synthétique prospectif.** Le monolithe universel V3.5.0 reste gelé. Ce volet ne démontre pas une loi physique, ne calibre pas les 29 estimateurs, ne modifie pas C1–C8 et n'établit aucune universalité de la référence 4. Le programme autonome est une pièce de recherche, non une nouvelle version de l'outil.

## Pourquoi sortir des seules enveloppes marginales

S110-A établissait une enveloppe exacte à une échelle donnée sur une observable relative (X(t)), avec (t) une coordonnée logarithmique déclarée indépendamment de la longueur d'échantillon. Elle ne fixait **pas** toutes les valeurs simultanément. La variation totale est commune à la trajectoire entière ; les excursions se partagent le même budget.

Considérons (X(0)=X(3)=0) et (TV(X) ≤ 2). Les deux valeurs (X(1)) et (X(2)) appartiennent chacune à ([-1,1]). Pourtant le couple ((+1,-1)) exige une variation d'au moins (1+2+1=4). Il est donc impossible.

La différence orientée (X(2)-X(1)) a pour intervalle **exact** ([-1,1]) (non ([-2,2]), que donnerait la soustraction des marges). En outre, déclarer (X(1)=1) comme contrainte supplémentaire resserre (X(2)) à ([0,1]) et la différence orientée à ([-1,0]). Aucun milieu d'intervalle ou estimateur moyen n'est inventé.

## 1. Théorème de faisabilité finie

Soit (t_0 < … < t_{K-1}) l'union ordonnée des nœuds d'observation et des points de toutes les requêtes et contraintes, à l'intérieur du support observé. Définissons (x_i=X(t_i)). Supposons :

- la variation totale (V ≥ 0) est une borne externe déclarée sur tout le support, pas une estimation fondée uniquement sur les nœuds ;
- éventuellement une borne Lipschitz externe (L ≥ 0) dans la coordonnée (t) ;
- une observation à un nœud (i) appartient à un intervalle fermé de lecture ([l_i,h_i]), elle contraint (x_i + a_i δ ∈ [l_i,h_i]) ;
- le paramètre de nuisance commun (δ ∈ [d_-,d_+]) est un scalaire de calibration borné. Les sensibilités (a_i) et le fait qu'il s'agisse du **même** nuisance sont documentés indépendamment. Sans modèle commun déclaré, les observations contraignent simplement (x_i). Les intervalles peuvent inclure les erreurs résiduelles locales, sans postuler de distribution ou d'indépendance statistique ;
- les contraintes jointes éventuellement ajoutées portent sur des formes linéaires de ces valeurs, avec bornes fermées déclarées.

**Énoncé.** Il existe une fonction réelle (X) compatible avec toutes ces déclarations si et seulement s'il existe un vecteur (x), le paramètre de nuisance (δ) le cas échéant, et des variables réelles (v_i ≥ 0) satisfaisant les inégalités linéaires suivantes :

```
l_i <= x_i + a_i delta <= h_i               (aux nœuds observés)
d_- <= delta <= d_+                          (si déclaré)
-v_i <= x_(i+1) - x_i <= v_i                 (i=0,...,K-2)
sum_i v_i <= V
|x_(i+1) - x_i| <= L (t_(i+1)-t_i)           (si L déclaré)
u_j <= sum_i c_ji x_i <= w_j                 (chaque contrainte jointe)
```

**Nécessité.** Toute fonction compatible fournit ses valeurs aux (K) points et le paramètre de nuisance déclaré. La somme des modules des différences sur la partition est majorée par sa variation totale. En prenant (v_i=|x_{i+1}-x_i|), toutes les inégalités suivent, y compris Lipschitz et les contraintes.

**Suffisance.** Pour toute solution, relions ((t_i,x_i)) par segments affines. Cette fonction réelle satisfait exactement chaque lecture et chaque contrainte jointe. Sa variation totale est la somme des modules des différences, au plus (V). Si (L) est déclaré, la pente absolue de chaque segment est au plus (L), et l'inégalité triangulaire sur les segments donne la propriété Lipschitz globale. Le modèle n'exige donc pas d'identifier une trajectoire sous-jacente unique, ni de supposer la régularité au-delà des bornes déclarées. La construction affine est un témoin de faisabilité, pas une reconstruction de l'instrument.

**Corollaire (extrêmes).** La forme (c^T x) atteint son minimum et son maximum sur l'ensemble commun, si cet ensemble est non vide. En effet, chaque variable (x_i) est bornée grâce à une lecture initiale finie, au paramètre de nuisance borné et à (V) ; les (v_i) sont chacun entre 0 et (V). L'ensemble fermé est compact et les objectifs sont continus. Pour des entrées rationnelles, ces extrêmes sont rationnels, obtenus par une programmation linéaire exacte. Chaque extrême possède un chemin compatible ; **les extrêmes de plusieurs objectifs différents ne sont pas certifiés simultanément**. Pour tester la coexistence de tout vecteur de valeurs, ajouter les contraintes correspondantes au problème commun. Les extrêmes de différence, somme, contraste signé ou combinaison linéaire n'ont pas besoin d'être calculés par une arithmétique naïve sur les intervalles marginaux.

Ces résultats sont indépendants de la dimension physique et du domaine ; leur applicabilité réelle dépend de la validité des bornes et du modèle de mesure déclaré. Il n'est pas nécessaire de supposer (X) monotone ni d'identifier une composante AC, singulière ou atomique à partir d'un nombre fini de nœuds. Une seule trajectoire scalaire, un seul nuisance scalaire et des contraintes linéaires sont traités ici, pas un processus multivarié arbitraire ou une calibration non linéaire.

## 2. Certificats rationnels vérifiables

Le code convertit le problème en forme standard (max c^Tz), (Az ≤ b), (z ≥ 0). Il translate les (x_i) de la borne inférieure commune (ℓ_0 − max(a_0 d_-,a_0 d_+)-V), ainsi que le paramètre de nuisance de sa borne inférieure. Les variables de variation sont non négatives par définition. Cette translation est exacte, n'exclut aucune trajectoire admissible et ne constitue pas un recentrage empirique.

La résolution utilise deux phases du simplexe en nombres rationnels (`fractions.Fraction`) : une variable artificielle commune en phase I et l'objectif réel en phase II. La règle de Bland retient les plus petits indices éligibles et départage les rapports égaux. Le solveur ne fonde **aucun** statut sur une tolérance de flottant.

Tout optimum annoncé est accompagné d'une solution primale (z) et d'un certificat dual (y) tels que

- (z ≥ 0, Az ≤ b) ;
- (y ≥ 0, A^Ty ≥ c) ;
- (c^Tz=b^Ty).

L'égalité suffit à certifier l'optimalité par dualité faible, indépendamment du chemin du simplexe. Pour le minimum, on maximise l'opposé puis restaure la constante de translation. En cas d'infaisabilité conditionnelle, le certificat de Farkas (y ≥ 0, A^Ty ≥ 0, b^Ty<0) prouve la contradiction : une solution primale non négative imposerait simultanément (0 ≤ y^TAz ≤ y^Tb < 0). Toute incohérence de certificat est une erreur interne, jamais une approximation certifiée.

L'argument `--include-problem` exporte la matrice et les objectifs rationnels, permettant la vérification indépendante de toutes les inégalités. La preuve n'est pas l'observation des autotests : elle précède le calcul.

## 3. Pourquoi le modèle d'erreur compte

Deux lectures exactes 0 et 1, à deux échelles, avec le même offset de calibration (δ ∈ [-1,1]) et des chargements égaux à 1, donnent (x_0 + δ = 0), (x_3 + δ = 1). La différence (x_3-x_0=1) est déterminée, alors que les niveaux restent incertains. Si les offsets sont distincts et chacun seulement borné dans ([-1,1]), la différence peut appartenir à ([-1,3]) (ici (V=4)). Avec chargements 1 et 2, même un paramètre de nuisance réellement commun laisse une différence dans ([0,2]). Des erreurs locales supplémentaires ne s'annulent pas avec le paramètre de nuisance : les deux lectures élargies de ±1 redonnent ([-1,3]) pour la différence.

Inversement, deux instruments ayant des offsets réellement distincts +1 et −1 peuvent produire les mêmes lectures 0 et 1 mais une différence vraie de 3. Déclarer à tort un offset commun certifierait une différence de 1 et **exclurait la vraie valeur**. Le contrat ne vérifie pas la réalité d'un offset commun ; une forte corrélation des mesures n'en est pas la preuve. En absence d'information métrologique indépendante, il faut conserver l'incertitude ou s'abstenir.

Ce résultat donne une raison concrète de préserver les observations, leur orientation et leur qualification C8, plutôt que de fusionner des ancres hétérogènes. Il ne dit rien sur les probabilités, la causalité, C7, un régime physique ou une classe de chaos.

## 4. Contrat de recherche (opt-in, JSON)

Le programme autonome ne requiert que la bibliothèque standard. Les sorties portent notamment `physical_qualification: NOT_ESTABLISHED`, `provenance_verified: false`, `independence_verified: false` et `calibration_model_verified: false`. Le contrat vérifie seulement la cohérence des déclarations.

- Schéma : `s111-c-joint-v1`.
- `available_at_exclusive` est un entier exact entre 1 et le cutoff soumis, pour tout le paquet ; les données futures sont refusées avant lecture des valeurs. Les horodatages instrumentaux ne sont pas vérifiés.
- Définition/provenance non vides de (t) et de (X), provenance et indépendance externe déclarée de (V), et de (L) si fourni.
- Deux à douze observations strictement ordonnées `{"t":..., "reading_interval":[l,h]}`, bornes fermées exactes. Si calibration déclarée, chaque observation doit fournir un `loading` exact. Le bloc `calibration` requiert la borne, la provenance, l'indépendance externe déclarée et la déclaration de modèle commun. Le paquet entier est refusé si une déclaration requise manque.
- Jusqu'à douze requêtes linéaires et douze contraintes linéaires ; douze points maximum dans la partition combinée. Une requête fournit son nom et ses termes `{"t":..., "coefficient":...}`; une contrainte ajoute un intervalle. Aucun point hors support ni terme de coordonnées dupliquées.
- Les nombres sont des entiers JSON, des flottants finis décodés en rationnels binaires exacts, ou des chaînes décimales ASCII exactes. Les chaînes préservent la décimale de l'instrument : `"0.2"` vaut exactement 1/5, tandis que le flottant 0.2 vaut son approximation binaire. Les sorties rationnelles sont des paires numérateur/dénominateur sous forme de chaînes.
- Limites de ressources : 4 096 bits par composante rationnelle d'entrée, exposant textuel absolu ≤ 1 000, 12 000 bits par composante intermédiaire, 20 000 pivots. Un dépassement est refusé, pas réparé.
- Statuts séparés : `QUALIFIED_CONDITIONAL_ONLY`, `INFEASIBLE_CONDITIONAL` et `REFUSED`. Le signe d'un contraste est identifié seulement si l'intervalle est entièrement strictement positif, entièrement strictement négatif, ou réduit à zéro. Un contact avec zéro reste ambigu hors singleton.

L'exemple `example_joint_request.json` ajoute (X(1)=1) au témoin S110. L'exemple incompatible ajoute aussi (X(2)=-1). Les résultats JSON contiennent leurs certificats et le témoin de refus avant cutoff est joint. Il n'y a aucune sélection automatique de référence physique, aucun calcul sur les 29 champs, ni de propriété universelle déduite des bornes.

## 5. Protocole prospectif et résultats

Le protocole initial (graines et critères) est conservé dans `protocol_initial.json`. Après les 24 groupes de développement, et avant la réserve, les gardes de ressources et deux tests d'invariance ont été renforcés, et des contraintes signées admissibles ajoutées à la famille BV + Lipschitz. Les nombres de groupes, familles, graines et critères sont inchangés. Le code, les tests et les protocoles ont été scellés dans `GEL.sha256` **avant** le calcul réservé.

L'oracle indépendant emploie une représentation distincte sur les (x_i) et le paramètre de nuisance non translatés, **sans** variables auxiliaires de variation : toutes les (2^{K-1}) inégalités signées (Σ_i σ_i (x_{i+1} − x_i) ≤ V) remplacent la contrainte de variation. Elles sont équivalentes à la somme des modules puisque l'on peut choisir chaque signe. Cet oracle emploie SciPy HiGHS à une tolérance de comparaison déclarée (10⁻⁸) sur les cas ordinaires ; il est un contrôle indépendant, non la preuve mathématique. Les certificats fournis sont évalués à nouveau par une fonction rationnelle indépendante du tableau de simplexe. Le témoin S110 est aussi contrôlé exhaustivement sur la grille de 41 × 41 couples en pas de 1/20 : 1 261 couples sur 1 681 satisfont la variation, et le coin (+1,−1) n'en fait pas partie. Ce comptage discret n'est pas une preuve du théorème continu.

| Famille HELD (32 groupes chacune) | Faisable | Infaisable | Requêtes à signe strict | Requêtes ambiguës |
|---|---:|---:|---:|---:|
| Nœuds exacts + BV | 32 | 0 | 0 | 96 |
| Nœuds incertains + BV + Lipschitz + contrainte signée | 32 | 0 | 59 | 37 |
| Calibration commune et chargements variables | 32 | 0 | 9 | 87 |
| Contrainte incompatible | 0 | 32 | — | — |
| Total | **96** | **32** | **68** | **220** |

Les 128 groupes sont correctement qualifiés par la vérité construite ; les 288 requêtes des groupes réalisables concordent avec l'oracle indépendant. Les 68 signes stricts se décomposent en 39 positifs et 29 négatifs. Aucun de ces chiffres ne mesure une sensibilité ou une couverture empirique sur des systèmes physiques. Les requêtes d'un groupe ne sont pas indépendantes.

Sur réserve et témoins complémentaires : **22 095 assertions** réussies, dont 751 certificats primal/dual exacts et 35 certificats de Farkas, 318 accords d'extrêmes avec l'oracle flottant indépendant, 15 refus nommés, témoins d'invariance de l'orientation et de la coordonnée, et un contraste extrême (±10⁻²⁰⁰) entre valeurs de l'ordre de (10³⁰⁰) conservé exactement. Le refus futur ne divulgue pas les valeurs non disponibles. Le programme produit deux sorties réservées **identiques octet par octet** (SHA-256 `6bda757e677d572a38ac82a87d301f0c95b80145a9f5da4775486ad73a4394b1`). Les familles et valeurs sont synthétiques, aucune donnée personnelle ou physique n'est distribuée.

### Rejeu

Python 3.12.16, NumPy 2.3.5 et SciPy 1.17.0 pour l'oracle indépendant. Le calcul exact principal n'en dépend pas.

```sh
sha256sum -c GEL.sha256
python test_joint_observability.py reserved > replay.json
cmp replay.json results.json
python joint_observability.py example_joint_request.json --cutoff 8 --include-problem > example_replay.json
cmp example_replay.json example_joint_result.json
sha256sum -c SHA256SUMS.txt
```

## 6. Décision

Cette extension est rigoureusement agnostique au **type de système sous hypothèses déclarées** et avance par rapport à l'enveloppe marginale de S110. Elle ne rend pas les hypothèses elles-mêmes universelles. Une calibration instrumentale commune, la variation et Lipschitz doivent être justifiées indépendamment sur le support effectif ; leur validité ne peut être déduite de la seule cohérence des données. Le modèle linéaire, les intervalles durs et la taille finie du problème sont des limitations explicites. Ce prototype devra être audité avec des bornes instrumentales réellement mesurées et une provenance qualifiée avant une éventuelle intégration. Aucune nouvelle version du monolithe n'est proposée dans ce volet.
