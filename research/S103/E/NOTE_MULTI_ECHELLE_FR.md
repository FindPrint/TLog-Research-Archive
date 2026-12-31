# S103-E — Qualification exacte de lois d'échelle à quatre, cinq ou davantage de mesures

Cette note prolonge S102-D. Elle ne démontre pas la référence 4 et ne modifie aucun estimateur. Elle distingue une preuve de compatibilité mathématique d'une preuve de validité physique.

## 1. Modèle affine en coordonnées déclarées

Pour une famille donnée, choisir deux transformations **fixées avant la validation** :
x=p(b), y=q(u), où b est l'échelle déclarée et u l'observable positive (ou autre domaine approprié). Supposons p strictement monotone, q monotone continue sur le domaine admissible. Les observations fournissent des intervalles simultanément vrais en unité de u, transformés en [l_i,h_i] en unité de q(u) (échanger les bornes si q décroît). Les x_i sont supposés exacts; une incertitude sur x demande un autre contrat. Réordonner les points par x, jamais inventer une chronologie. La famille testée est

    y_i = α + β x_i, β ∈ [β_min, β_max].

Exemples de familles, avec leurs propres domaines : puissance (x=ln b, y=ln u) ; inverse affine de ln b (x=ln b, y=1/u) ; correction additive Y=A+B√(ln(b/b0)), b0 préfixé, x=√(ln(b/b0)), y=Y ; saturation Y=A+B exp(−κ ln(b/b0)), κ préfixé, y=Y. Ces transformations sont des hypothèses physiques ou descriptives, pas une sélection universelle par TLog. Un b0 ou κ ajusté ajoute un paramètre non couvert par le théorème à deux paramètres.

## 2. Théorème exact de faisabilité

Soient x_1<...<x_n et l_i≤h_i. Pour une pente β fixée, les intercepts compatibles sont

    I(β) = [max_i(l_i−βx_i), min_i(h_i−βx_i)].

Cette intersection est non vide si et seulement si l_i−βx_i≤h_j−βx_j pour tous i,j. En groupant les couples i<j, on obtient exactement

    β_- = max[β_min, max_{i<j}(l_j−h_i)/(x_j−x_i)],
    β_+ = min[β_max, min_{i<j}(h_j−l_i)/(x_j−x_i)].

La famille est compatible **si et seulement si** β_-≤β_+. Une pente quelconque dans cet intervalle et un intercept dans I(β) constituent un témoin constructif. L'égalité est admissible, aucun seuil arbitraire. Le calcul est O(n²) pour la pente et O(n) pour l'intercept. Il ne dépend pas d'un ajustement de domaine. Si la famille est paramétriquement incompatible, la raison est attachée aux paires qui imposent les bornes. La compatibilité est conservée sous changement d'unité affine positif des x et y, à condition de transformer les bornes de la pente.

## 3. Pourquoi les quatrième et cinquième échelles aident, et limite des triplets

Pour une seule famille fixée, chaque observation décrit une bande convexe dans le plan (α,β), et la plage de pente décrit une bande supplémentaire. L'ajout de points ne peut qu'intersecter davantage ces ensembles. Dès que la famille est exclue, ajouter une mesure ne peut pas la rendre admissible si le modèle et les bornes antérieures restent les mêmes.

Sous les hypothèses précédentes, lorsque n≥3, la famille globale est compatible ssi **tous les triplets** de mesures sont compatibles avec la même plage de pente. C'est le théorème de Helly dans le plan. Preuve courte dans ce cas : supposons une famille minimale de bandes convexes d'intersection vide, de cardinalité ≥4. Pour chacune de quatre bandes, choisir un point dans toutes les autres bandes; il existe une telle intersection par minimalité. Quatre points du plan possèdent une dépendance affine non triviale, dont la séparation en coefficients positifs/négatifs donne deux combinaisons convexes égales (preuve de Radon). Leur point commun appartient à toute bande : pour une bande omise par l'un des points, prendre la combinaison convexe de la partie qui ne contient pas ce point; pour les autres bandes, tous les points leur appartiennent. Contradiction. Une obstruction se trouve donc dans au plus trois bandes. La plage de pente est un seul ensemble convexe; les triplets testés avec la même plage couvrent également les éventuelles obstructions à une ou deux mesures plus cette plage. Ainsi aucun verdict supplémentaire ne peut apparaître contre une forme si *tous* ses triplets sont compatibles. Un quatrième ou cinquième point améliore en pratique la couverture des contraintes, pas la dimension algébrique des deux paramètres.

**Important :** si le modèle admet une union de formes ou un κ/b0 inconnu, la preuve ne permet pas de choisir une forme ou une valeur de κ différente à chaque triplet. Il faut une même forme et les mêmes paramètres globaux pour toutes les observations. Une union d'ensembles convexes n'est pas nécessairement convexe. Un témoin par triplet peut donc ne pas être un témoin global, et le calcul sur un ensemble fini de paramètres n'est pas une garantie sur un continuum non exploré.

## 4. Application à C8 et à C7

- C8 : préciser ce que garantissent les bornes déclarées, unité, échelle physique, conditions instrumentales, acquisitions réellement indépendantes. Les IC95 marginaux ne sont pas des bornes certaines simultanées. La compatibilité d'une seule forme parmi celles examinées n'est pas une unicité physique.
- C7 : des modèles nuls statistiques avec erreur contrôlée sont une démarche distincte; une intersection de contraintes ne fournit pas de p-valeur.
- Les 29 estimateurs demeurent des observables hétérogènes; les transformations ne servent pas à rendre toutes les dimensions comparables par magie. Une figure d'intervalles et de pentes peut rendre visible exactement quelle mesure empêche une loi de convenir.
- TLog peut conserver l'écart logarithmique de croissance et les signatures signées, mais ni d_c=4 ni un coefficient libre ne sont dérivés ici. Pas de changement du monolithe; c'est un résultat conditionnel standard de convexité appliqué à la démarche.

Les contrôles rationnels, les témoins/contre-exemples et les oracles indépendants de S103-E se trouvent dans les scripts et résultats du même dossier. Aucun résultat de classification physique n'est établi par ce banc.
