# S102-D — Résolution minimax de deux lois d'échelle et conséquences pour TLog

## Résultat local, et non théorème d'universalité

Cette note prolonge la [note S98-D](../../S98/D/NOTE_FORMELLE_TLOG_FR.md) (caractérisation axiomatique, rapport d'observables, perte par projection, flot scalaire) et le banc S101-E. La formule d'origine, les 29 estimateurs, leurs familles et la référence 4 ne sont pas modifiés. La démonstration ne suppose pas de correspondance entre dimension fractale, dimension spatiale, exposant de croissance et dimension du plongement. Le rôle de C8 est de qualifier le support et la résolution; C7 demeure un ensemble d'hypothèses nulles explicites.

Soit une observable positive u sur un axe physique déclaré, trois tailles 0<L0<L1<L2, et t=ln(L1/L0)/ln(L2/L0). Soient a=ln u(L0), c=ln u(L2), et b=ln u(L1). Deux hypothèses uniquement :

- P : u(L) = A L^p (A>0, p réel).
- H : 1/u(L) = A'+B' ln L (positive sur l'intervalle observé). Si B'>0, c'est la loi marginale scalaire décroissante de la note S98-D; ici on teste les deux orientations, avec B' libre.

Pour des extrémités données,
```
P(a,c) = (1−t)a+tc
H(a,c) = −ln[(1−t)exp(−a)+t exp(−c)].
J = P−H = ln[1+t(r−1)]−t ln r, r=exp(a−c).
```
J≥0, égalité si a=c, par convexité. Les deux cartes sont continues, croissantes en chaque extrémité et équivariantes sous translation commune des logarithmes. Chaque paire d'extrémités positives définit une loi P et une loi H sur l'intervalle : l'inverse affine reste positive entre ses extrémités. Pour r>1, le maximum en t est unique en t*=1/ln r−1/(r−1). Pour r<1, permuter les extrémités et remplacer t par 1−t; r=1 donne aucune séparation. Lorsque Δ=ln r est petit, J(t)=t(1−t)Δ²/2+O(Δ³), ce qui rend toute séparation intrinsèquement difficile. L'échelle optimale ne nécessite pas d'ajustement au domaine, mais le rapport r doit être déclaré ou mesuré sur une réserve indépendante avant de sélectionner une échelle de confirmation.

## Théorème minimax avec erreurs inégales

Fixons le vrai triplet X=(a,b,c) d'une des deux familles. Chaque mesure y_i peut différer de X_i jusqu'à e_i≥0 dans les coordonnées logarithmiques. Les trois bornes sont simultanées, déterministes; aucun modèle de distribution n'est requis. La famille concurrente peut choisir librement ses deux paramètres. Il existe **une même observation admise par les deux familles** si et seulement si

```
[F_alt(a−2e0,c−2e2), F_alt(a+2e0,c+2e2)]
                  ∩ [b−2e1,b+2e1] ≠ ∅ .
```

Preuve : deux boîtes fermées de même demi-largeurs e_i centrées sur X et X' se recouvrent si et seulement si |X_i−X'_i|≤2e_i pour chaque i. Les extrémités de X' varient donc dans un rectangle de demi-largeurs 2e0 et 2e2. La projection centrale par F_alt est un intervalle fermé : continuité, connexité et monotonie déterminent exactement ses extrêmes aux coins. Si les intervalles centraux se recouvrent, choisir les extrémités réalisant un point commun et prendre y=(X+X')/2, un témoin explicite d'alias; sinon aucune observation commune n'existe. C.Q.F.D.

Corollaire : quand P est vraie, exclusion garantie de H ssi P(a,c)−H(a+2e0,c+2e2)>2e1. Quand H est vraie, exclusion garantie de P ssi P(a−2e0,c−2e2)−H(a,c)>2e1. Les conditions peuvent être asymétriques. Les inégalités strictes sont importantes : l'égalité donne un recouvrement de bord.

## Cas uniforme : la borne S101 devient nécessaire et suffisante au pire cas

Si e0=e1=e2=e, l'équivariance donne F_alt(a±2e,c±2e)=F_alt(a,c)±2e. Donc une observation commune existe ssi J≤4e pour l'une ou l'autre famille vraie. Le critère J>4e garantit la distinction au pire cas et est **optimal dans le sens minimax** : lorsque J≤4e, aucun décideur fondé sur les seules trois mesures et les hypothèses déclarées ne peut garantir la réponse correcte pour les deux mondes. Une décision d'abstention est possible. Ce résultat n'est pas une borne d'erreur probabiliste, ni une assertion que tout tirage est ambigu sous le seuil. Si un des deux modèles est déjà connu exactement aux extrémités ou si des mesures sont corrélées par un contrat plus strict, la borne peut changer.

Cette géométrie explique pourquoi une acquisition complémentaire au bon point d'échelle peut aider là où 29 transformations déterministes des mêmes mesures ne créent pas une information supplémentaire. Pour une incertitude inégale, le choix t* de S101 ne maximise pas nécessairement la marge robuste; l'acquisition doit être préfixée avec les incertitudes/couts déclarés, jamais un poids de domaine ajusté après coup.

## Évidence physique et contre-exemples

Dans Li et al. (2024), étude du modèle Ising 4D périodique à champ nul au couplage critique, la susceptibilité normalisée Y=χ/L² est cohérente avec Y²≈ A+B ln L. La transformation déclarée u=Y^−2 convertit cette famille en H, et convertit toute puissance positive Y en puissance u. Si les erreurs sont log-uniformes sur Y, elles doublent sur u : la condition suffisante et nécessaire de séparation au pire cas, **dans ces deux familles exactes**, est e_Y<J_u/8. La relation asymptotique expérimentale n'est cependant pas une identité à taille finie. Les corrections additives, les effets de température, les corrélations entre tailles ou les incertitudes non déclarées doivent être traités comme des modèles concurrents ou des budgets supplémentaires. Référence primaire : https://doi.org/10.1103/PhysRevE.110.064139 ; texte ouvert https://arxiv.org/html/2408.15230v2.

C8 ne peut pas transformer une barre d'erreur graphique, un écart type ou un IC marginal en borne physique certaine. Une variable non déclarée peut créer un alias; une troisième loi peut rester proche de P ou H. Les modes de Fourier non nuls, dont la susceptibilité normalisée tend vers une constante dans le modèle 4D, constituent un témoin de non-identifiabilité des deux formes sur un support de variations trop petit (voir Lv et al., https://doi.org/10.1093/nsr/nwaa212). Ne pas baptiser un tel témoin « chaos », « confinement » ou « criticité » sur la seule base du signe TLog.

S102-D ne dérive ni la référence 4, ni une loi universelle, ni une nouvelle classe. Les résultats sont des conséquences mathématiques de deux familles, sous des hypothèses de mesure explicites; leur nouveauté scientifique externe n'est pas revendiquée.
