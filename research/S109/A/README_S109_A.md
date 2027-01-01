# S109-A — Annexe mathématique candidate : tension, variation, observabilité à échelles finies

**Objet.** Proposer un complément démontré à TLog (sans remplacer le texte de théorie original ni modifier le monolithe V3.4.6). Le résultat nouveau est un contrat d'identification partielle, avec bornes optimales sur l'évolution entre des échelles mesurées lorsque la variation ou la pente sont bornées indépendamment. Il s'agit de théorèmes mathématiques conditionnels, et non d'une loi physique universelle, d'un seuil empirique certifié, ou d'une prédiction validée pour les 29 estimateurs.

## 1. Identité canonique, orientation et dimension

Soient une échelle strictement positive b, son unité de référence b₀, t = ln(b/b₀), deux observables strictement positives M et R de même ou de différentes unités. Déclarer le protocole d'observation des deux mesures séparément. Écrivons

$$
m(t)=\ln\frac{M(b_0 e^t)}{M(b_0)},\qquad
q(t)=\ln\frac{R(b_0 e^t)}{R(b_0)},\qquad X(t)=m(t)-q(t).
$$

Les logarithmes sont ceux de quantités sans dimension. Définition : pour a,c dans l'intervalle d'observation,

$$
T(a,c)=X(c)-X(a)
=\ln\left(\frac{M(b_0 e^c)/M(b_0 e^a)}{R(b_0 e^c)/R(b_0 e^a)}\right).
$$

Par différence des extrémités, T(a,c) = T(a,v)+T(v,c) et T(c,a) = −T(a,c) pour toute subdivision et orientation. Les changements multiplicatifs constants d'unités des mesures s'annulent ; une nouvelle unité de b ne modifie pas le rapport b/b₀ si les deux sont convertis ensemble.

**Théorème 1 (forme intégrale).** Si m et q sont absolument continues sur [a,c], leurs dérivées existent presque partout et sont intégrables ; le théorème fondamental de l'analyse pour fonctions absolument continues implique

$$
T(a,c)=\int_a^c [m'(t)-q'(t)]\,dt.
$$

Lorsque les pentes constantes sont respectivement D et r, T=(D−r)ln(b_c/b_a). La formule historique T_log(n,d)=(d−4)ln n en résulte en posant D=d, r=4 et n=b_c/b_a. **Cette dernière identification est une hypothèse**, et non une égalité entre taille d'échantillon et échelle physique. Il faut aussi établir que la dimension mesurée est bien la pente de l'observable définie. Un estimateur de rugosité, une entropie, un temps de relaxation ou un exposant de Lyapunov n'est pas nécessairement cette dimension.

Le taux intensif T/(c−a) est indépendant d'une réplication exacte des mêmes faits sur le même intervalle, pas d'un nouvel intervalle si les pentes changent. T>0 signifie une croissance relative de M supérieure à celle de R pour c>a ; T<0 peut accompagner une très forte croissance de M. Les deux pentes ne sont pas identifiables à partir de leur seule différence : remplacer simultanément m(t) et q(t) par m(t)+h(t) et q(t)+h(t) laisse X intact. Un modèle ou une ancre mesurée indépendamment est indispensable pour identifier séparément D et r. Le signe n'est donc pas une preuve de confinement, chaos, transition ni divergence.

### Unicité conditionnelle (correction axiomatique)

Pour une fonction F(b,D), b>0 sans dimension, fixons une référence r et une normalisation s∈ℝ. Supposons F continue en b pour D fixé, additive pour la composition des rapports b1b2 et additive en D−r ; supposons aussi que D↦F(e,D) est continue en un point (la mesurabilité ou la monotonie conviendrait), et F(e,r+1)=s. À D fixé, g_D(v)=F(e^v,D) est additive continue sur ℝ, donc g_D(v)=g_D(1)v. Puis h(z)=g_{r+z}(1) est additive par hypothèse, d'où h(q)=sq pour les rationnels q et h(z)=sz par densité et régularité. Donc l'unique fonction satisfaisant ces axiomes est F(b,D)=s(D−r)ln b. Réciproquement elle satisfait tous les axiomes. L'annulation en r découle déjà de l'additivité en D−r.

La continuité en b seule est insuffisante : composer une fonction additive non linéaire de D−r (construite avec une base de Hamel) avec ln b fournit un contre-exemple même si h(1)=s. Ni la régularité, ni cette normalisation ne désignent une référence physique préférée parmi 2, 3, 4, 5, 6, etc. Elles caractérisent une forme, pas la valeur d'un seuil.

## 2. Sauts et variations singulières (au-delà de l'intégrale ordinaire)

**Théorème 2 (décomposition de la variation).** Pour X à variation bornée (BV) continu à droite, on définit sa mesure de Lebesgue–Stieltjes signée par

$$
\mu((a,c]) = X(c)-X(a),\qquad
\mu=\mu_{ac}+\mu_{atom}+\mu_{sc}.
$$

La partie absolument continue relativement à la mesure de Lebesgue est X' dt, la partie atomique est la somme des sauts, et la partie singulière continue est sans atomes et concentrée sur un ensemble de longueur nulle. Ces composantes sont uniques. La convention (a,c] prévient le double comptage d'un saut à une échelle intermédiaire ; une orientation opposée multiplie la mesure par −1.

La décomposition de Jordan en mesures positives mutuellement singulières μ=μ⁺−μ⁻ donne sur chaque intervalle I, pour P=μ⁺(I), N=μ⁻(I), V_I=|μ|(I)=P+N,

$$
T=P-N,\qquad P=\frac{V_I+T}{2},\qquad N=\frac{V_I-T}{2}.
$$

T peut être nul avec P=N arbitrairement grands si aucune borne sur V_I n'est connue. Une somme terminale efface donc les fluctuations compensées. La variation totale n'est pas calculable exactement à partir d'un jeu fini de points sans hypothèses supplémentaires.

Trois exemples exacts : sur [0,1], X(t)=t donne T=1 entièrement absolument continu ; X(t)=1_{t≥1/2} donne T=1 par un atome ; X égal à la fonction de Cantor donne T=1 singulier continu, malgré X'=0 presque partout. On peut prendre M=exp X et R=1. La fonction de Cantor est continue, non décroissante, constante sur les intervalles complémentaires de son support de mesure nulle, et sa mesure n'a pas d'atomes puisque la masse de chaque intervalle élémentaire à l'étape k est 2^{-k}. Ce raisonnement ne prétend pas que toute mesure provenant d'un fractal possède une partie singulière continue.

**Corollaire d'indiscernabilité à échelles finies.** Pour des points t₀<⋯<t_k et des valeurs x₀,…,x_k, on construit dans chaque cellule [t_i,t_{i+1}] une fonction interpolant monotone vers x_{i+1}, à l'aide de la fonction linéaire, d'un saut au milieu, ou d'une fonction de Cantor rééchelonnée et multipliée par x_{i+1}−x_i. Les trois interpolants agrégés satisfont les mêmes valeurs et ont la même variation totale minimale

$$
V_{\min}=\sum_i |x_{i+1}-x_i|,
$$

mais toute variation non nulle est respectivement absolument continue, atomique ou singulière continue. Si toutes les valeurs sont égales et la variation nulle, les trois se réduisent à une constante. Le caractère atomique, continu ou singulier n'est donc en général pas identifiable sur une grille finie, même si l'on sait que la variation totale vaut V_min. Une borne de Lipschitz valide exclut les sauts et les composantes singulières continues, mais elle doit être apportée de l'extérieur et ne peut être inférée des seules valeurs sur cette grille.

## 3. Théorème nouveau : enveloppes optimales sous contraintes C8

Soit un ensemble de mesures ponctuelles exactes X(t_i)=x_i aux points strictement croissants. Notons V_min comme ci-dessus. Fixons un budget **externe** V≥V_min de variation totale de X sur [t₀,t_k]. Choisissons une échelle intermédiaire s∈(t_i,t_{i+1}), et notons A=x_i, B=x_{i+1}, S=V−V_min.

**Théorème 3a (identification partielle, variation seule).** L'ensemble de toutes les valeurs X(s) possibles est exactement

$$
I_V(s)=
\left[\min(A,B)-\frac S2,\;\max(A,B)+\frac S2\right].
$$

*Preuve.* Si X(s)=z, raffiner la partition par s donne une variation totale au moins égale à V_min−|B−A|+|z−A|+|B−z|. La variation additionnelle est exactement 2 dist(z,[min(A,B),max(A,B)]). Elle est donc au plus S si z∈I_V. Réciproquement le chemin polygonal joignant les points connus et (s,z) a précisément cette variation. Il réalise tout z dans l'intervalle, y compris les deux bornes. ∎

Lorsque V n'est pas bornée, les mêmes données autorisent n'importe quel z∈ℝ au point s, même dans la classe des chemins polygonaux. Lorsque V=V_min, aucun dépassement n'est possible : dans chaque cellule, tout chemin admissible est monotone ou constant (l'égalité de la variation avec la distance aux extrémités impose l'absence de retracement).

**Théorème 3b (ajout d'une borne de vitesse d'échelle).** Supposons de plus que X est L-Lipschitz dans t, avec L≥0 et des données cohérentes |x_{j+1}−x_j|≤L(t_{j+1}−t_j) pour chaque j. La zone admissible exacte se réduit à

$$
I(s)=I_V(s) \cap
[A-L(s-t_i),\ A+L(s-t_i)]\cap
[B-L(t_{i+1}-s),\ B+L(t_{i+1}-s)].
$$

*Preuve.* Lipschitz impose les deux cônes et le résultat précédent impose I_V. Réciproquement pour tout z dans l'intersection, les pentes absolues des morceaux du chemin polygonal raffiné sont au plus L et sa variation est au plus V ; il satisfait donc globalement la propriété L-Lipschitz sur cet intervalle. ∎

Les hypothèses de cohérence V≥V_min et de Lipschitz aux nœuds sont essentielles ; une violation signale un contrat invalide et non un régime physique. Si le système est régi par d'autres contraintes, ou s'il existe une incertitude sur les points, l'intervalle proposé ne doit pas être présenté comme l'identification exacte correspondante sans analyser ces contraintes.

Le diamètre de l'enveloppe de Lipschitz ne dépasse pas 2L min(s−t_i,t_{i+1}−s), et donc L(t_{i+1}−t_i). Cette borne fournit un critère simple et indépendant des étiquettes pour réduire le pire risque de lacune : subdiviser les grandes cellules en échelle logarithmique. Elle ne garantit ni l'événement recherché ni une stratégie d'acquisition optimale universelle.

**Décision C8.** Pour un seuil déclaré h, la comparaison X(s)>h est garantie seulement si inf I(s)>h, et X(s)<h seulement si sup I(s)<h. Sinon le signe strict reste indéterminé ou peut être exactement nul. Pour le signe de la tension T(a,s), prendre h=X(a) lorsque cette valeur est connue. Un signe garanti de cette différence **ne garantit pas** le signe de la dérivée locale, ni une classe dynamique. Les intervalles obtenus par requête s sont marginalement optimaux, mais leurs extrêmes ne sont pas nécessairement réalisables simultanément : tout chemin doit partager le même budget global V.

### Mesures imparfaites ou multi-axes

Si les valeurs x_i ne sont connues que par des intervalles fermés [l_i,u_i], chercher les variables y_i dans ces intervalles, la valeur z au point s, et des variables auxiliaires v_j≥±(y_{j+1}−y_j) sur la partition raffinée (où z est inséré). Imposer Σv_j≤V et les inégalités de Lipschitz de chaque paire adjacente. Minimiser puis maximiser z donne les bornes exactes pour cette boîte et ces deux contrats, par la même construction polygonale. Des corrélations d'erreur connues imposent un ensemble admissible plus restrictif ; le problème reste linéaire pour des contraintes affines. Si le domaine n'est pas compact ou si les bornes sont absentes, les extrêmes peuvent être infinis. Aucune couverture statistique n'est impliquée sans garantie correspondante sur les bornes d'entrée. C'est une extension mathématique, non testée ici comme solveur numérique.

Sans borne de Lipschitz, la variation positive et négative totales compatible avec tous les nœuds se trouve également dans des intervalles exacts :
P∈[(V_min+T)/2,(V+T)/2], N∈[(V_min−T)/2,(V−T)/2], avec P−N=T=x_k−x₀. Toute variation v∈[V_min,V] est constructible par une excursion dans une cellule de hauteur (v−V_min)/2 au-delà de l'une de ses extrémités, et retour à cette extrémité ou à l'autre. La construction ne garantit pas un budget de Lipschitz additionnel ; ce corollaire concerne uniquement le contrat de variation.

### Contre-exemple indispensable : mesure instrumentale

Si M_obs(b)=g(b)M_true(b), avec g>0, la tension observée diffère de la vraie de ln g(b_c)−ln g(b_a) quand R est inchangée. Par exemple M_true=exp(3t), R=exp(4t), g=exp(t) donne X_obs constant : les contraintes de variation ou Lipschitz satisfaites par *X_obs* ne sont pas transférables à la vérité physique. Le contrat doit être associé à la mesure corrigée ou à une borne documentée sur le gain, et pas appris des points observés puis supposé exact. Pas de diagnostic en l'absence d'un contrat valide.

## 4. Du scalaire aux 29 estimateurs et au terme w

Conserver, pour chaque observable/ancre j, ses unités, son estimand, son support, sa propre référence et ses incertitudes. Lorsque les hypothèses logarithmiques conviennent, X_j=ln(M_j/M_j,0)−ln(R_j/R_j,0). Pour les autres, définir une différence pertinente dans leur échelle native (sans logarithme d'une valeur non positive ou d'une catégorie). Les vecteurs de différences signées X(c)−X(a) restent additifs composante par composante. Les composantes peuvent être opposées, réagir à des échelles différentes et se compenser dans une moyenne arbitraire. Pour des profils normalisés dans un espace euclidien déclaré, la projection sur le vecteur constant ne conserve que la moyenne ; le carré de la distance vectorielle vaut k fois le carré de l'écart moyen plus le carré de la composante orthogonale. Cette identité géométrique n'établit ni une quantité d'information de Shannon perdue, ni que chaque profil soit physiquement spécifique, ni une séparation de classes sur de nouvelles données.

Les classes historiques et leurs évolutions demeurent documentées. Dans le cadre C1–C8 actuel, distinguer confinement, saturation/rugosité, criticité géométrique, ralentissement, complexité, chaos ; C7 sert à qualifier les modèles nuls et C8 l'observabilité. Une comparaison entre profils n'autorise pas une causalité ou une chronologie reconstruite. Pour toute ancre non estimable, conserver le statut plutôt que créer zéro artificiel. Un modèle nul doit partager le support pertinent, les traitements, la résolution et l'acquisition de l'observé.

Il est utile de **séparer** n (budget d'échantillons), w_obs (fenêtre d'observation déclarée) et b_c/b_a (rapport d'échelles). Ils ne sont interchangeables que sous un contrat démontré reliant les étapes. De même, si w est une fonction de poids non constante et absolument continue, alors pour X BV continu à droite et w continu :

$$
\int_{(a,c]} w\,dX=w(c)X(c)-w(a)X(a)-\int_a^c X(t)w'(t)dt.
$$

Le terme pondéré n'est donc généralement plus l'identité logarithmique des seules extrémités. C'est un nouvel estimand dépendant du chemin et du choix de w ; une pondération libre ne doit pas être injectée pour retrouver 4. Un w positif constant ne change pas le signe du scalaire. Toute pondération mesurée indépendamment doit être explicitée, qualifiée et évaluée hors échantillon.

## 5. Banc reproductible exact (ni preuve ni données empiriques)

Le protocole et l'exécutable ont été gelés dans GEL.sha256 avant les résultats. 96 chemins DEV et 384 HELD (graines distinctes), 4 nœuds à t=0,2,4,6, budgets V et L entiers cohérents par construction. L'enveloppe optimale et ses extrémités sont comparées à une énumération indépendante des valeurs entières admissibles ; les bornes sont entières avec ce plan de test et les résultats sont vérifiés en arithmétique exacte par le script principal. Les assertions illustrent le théorème 3 ; elles ne remplacent pas ses preuves.

| Contrôle | DEV | HELD |
|---|---:|---:|
| Enveloppes variation seule et combinées conformes à l'énumération | 96/96 | 384/384 |
| Intervalles combinés strictement plus étroits que variation seule | 65/96 | 250/384 |
| Intervalles combinés réduits à un seul point | 3/96 | 14/384 |
| Comparaisons de seuil certifiées au-dessus | 44/288 | 204/1 152 |
| Comparaisons certifiées au-dessous | 55/288 | 206/1 152 |
| Comparaisons strictes indéterminées (ou égalité) | 189/288 | 742/1 152 |

Les trois seuils −2,0,2 sont fixés avant calcul et ne sont pas des seuils physiques. Les comptes ne donnent pas une estimation de fréquence réelle ou un taux de faux positifs probabiliste. Les extrémiseurs polygonaux, la décomposition de Jordan, et les certificats par seuil sont vérifiés par une reconstruction indépendante des graines et une énumération élargie. Les témoins hors contrat sont retenus ; ils ne sont pas présentés comme des erreurs tirées d'une distribution de capteurs. Audit : 7 688 assertions indépendantes, succès. Deux exécutions de study.py donnent des résultats JSON exactement identiques. Rejeu standard library uniquement :

```sh
sha256sum -c GEL.sha256
python3 study.py
python3 audit.py
sha256sum -c SHA256SUMS.txt
```

L'audit est déterministe ; les temps de calcul ne figurent pas dans les fichiers. Archive publique autonome, sans données privées et sans code tiers. Le monolithe de référence n'a pas été modifié.

## 6. Portée scientifique et décision

S109-A précise ce qui est démontrable avec des observations à échelles finies : **l'évolution entre les échelles n'est pas une valeur à deviner, mais un ensemble de possibilités à qualifier**. Il est possible de produire un signe garanti lorsque le budget d'incertitude permet de séparer les hypothèses, sous conditions explicitement vérifiables.

Application future : pour chaque acquisition déclarée, comparer sur des échelles et dispositifs réservés (1) la prédiction locale d'un modèle physique concurrent et (2) une borne d'évolution obtenue d'une calibration indépendante ; exprimer le résultat par les vecteurs des 29 estimateurs et la qualification C7/C8. Ne pas transformer une borne de variation plausible en une borne certaine sans preuve. Les données mesurées imparfaites et la validation indépendante demeurent nécessaires avant toute adoption opérationnelle. Un résultat analytique conditionnel ne démontre aucune des réfs 2 à 6 comme universelle ; la référence originale 4 demeure falsifiable. Cette annexe ne remplace pas la théorie originale.
