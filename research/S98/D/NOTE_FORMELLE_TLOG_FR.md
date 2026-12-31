# TLog : résultats conditionnels démontrables et hypothèses physiques
**S98-D, note de travail.** Formule originale protégée : T_log(n,d)=(d−4) ln(n). Les théorèmes ci-dessous ne sont pas une validation de la référence 4, n'altèrent pas le texte original, et ne certifient aucun diagnostic de régime. Ils formalisent des faits mathématiques standard et leurs conséquences pour le programme de recherche TLog. La nouveauté par rapport à la littérature n'est pas établie.

## 1. Théorème de caractérisation (version corrigée)

Soient R et s réels fixés, s≠0. Pour b>0 (rapport d'échelles sans unité), D∈ℝ, supposons :

1. F(b₁b₂,D)=F(b₁,D)+F(b₂,D).
2. Pour chaque D, b↦F(b,D) est continue au moins en b=1.
3. F(b,D₁+D₂−R)=F(b,D₁)+F(b,D₂).
4. D↦F(e,D) est continue en R (ou mesurable, ou bornée sur un intervalle non vide).
5. F(e,R+1)=s.

Alors, et réciproquement, F(b,D)=s(D−R) ln b. En particulier F(b,R)=0 (déjà impliqué par 3).

**Preuve.** Pour D fixé, g_D(t)=F(exp(t),D) est additive et continue en zéro, donc g_D(t)=c(D)t par l'équation de Cauchy. Par 3, h(δ)=c(R+δ) est additive. Par 4, h est linéaire; par 5, h(1)=s, d'où le résultat. La vérification réciproque est immédiate.

**Pourquoi la régularité de D importe.** Une fonction additive h discontinue peut satisfaire h(1)=s sans être h(δ)=sδ (construction par base de Hamel); F(b,D)=h(D−R) ln b remplit les autres axiomes. La continuité en b ne suffit pas. La normalisation et la linéarité de D sont postulées, pas déduites de la nature. Rien ne distingue R=4 de R=3 ou de R=5.

**Signe et domaine.** À s>0, b>1, le signe correspond à D−R. Si le vrai support est [m,M] et R<m ou R>M, le signe est strictement fixé. Si R=m ou R=M, aucun franchissement de signe possible, mais zéro possible. En pratique il faut connaître le support de chaque estimand; la plage empirique ou typique d'un estimateur n'est pas une borne mathématique. Une entropie, une dimension de nuage et une dimension de graphe ne deviennent pas commensurables par soustraction de R.

**Densité logarithmique.** Pour b≠1, F/ln b=s(D−R). C'est une identité à D et R constants, pas une garantie que l'estimation de D reste identique quand la durée ou cadence change. Il faut distinguer nombre d'observations n_obs, largeur w_obs, et rapport d'échelle b=L/L₀. Avec b=1, F=0 pour tous D et le quotient est indéfini (extension continue par limite).

## 2. Théorème du rapport d'observables, version multi-échelle

Soient M(b)>0 et Q(b)>0, deux fonctions dont les logarithmes sont absolument continus en ℓ=ln b sur l'intervalle d'observation. Définissons d(ℓ)=d ln M/dℓ et r(ℓ)=d ln Q/dℓ presque partout. Alors

    T_rel(b₁,b₂) = ln[(M(b₂)/M(b₁))/(Q(b₂)/Q(b₁))]
                 = ∫_{ln b₁}^{ln b₂} [d(ℓ)−r(ℓ)] dℓ.

**Preuve.** Intégrer les deux dérivées logarithmiques et soustraire (théorème fondamental de l'analyse pour fonctions absolument continues). Le résultat est additif sur les sous-intervalles. Si M∝b^D et Q∝b^R, T_rel=(D−R) ln(b₂/b₁). Multiplier par s fixe est une convention. Le logarithme peut donc exprimer un excès de croissance relative, pas nécessairement un état de stabilité ou d'énergie.

Exemple : M=b³, Q=b⁴. Pour b:1→4, T_rel=−ln 4 alors que M a augmenté 64 fois. Autre exemple : d=3 puis 5, R=4, sur deux intervalles de longueur logarithmique 1. T_rel=0 alors que la masse négative vaut 1 et la positive vaut 1. Conserver les contributions signées, pas uniquement le total. Les poids d'intégration wᵢ=ln(bᵢ₊₁/bᵢ) sont imposés par la mesure dℓ, non libres. Lorsque d et r sont constants par intervalle, la quadrature est exacte et invariante par subdivision.

**Test physique non circulaire.** M et Q doivent être observables distinctes (ou Q une référence physique explicitement dérivée). Si D est estimé par un estimateur, contrôler qu'il mesure effectivement l'exposant de M; ne pas définir M simultanément via TLog et annoncer une confirmation. C8 qualifie la résolution, les unités, le support, et la provenance. C7 teste des nuls nommés. Les 29 champs et leurs familles restent séparés. Une relation est testable indépendamment quand M,Q et les échelles sont déclarées/mesurées sans utiliser l'étiquette de sortie.

## 3. Théorème de perte géométrique par projection, non de séparation universelle

Pour un profil v∈ℝᵏ de coordonnées comparables après calibration fixée, M(v)=Σvᵢ/k. Le noyau de M est de dimension k−1. Pour tout vecteur non nul z∈ker M et toute v, v et v+z ont la même moyenne. Si w=v_A−v_B, alors

    ||w||² = k M(w)² + ||w−M(w)1||².

**Preuve.** Décomposition en deux composantes orthogonales, sur span(1) et son orthogonal. Pour w≠0, la fraction d'énergie euclidienne projetée perdue est

    ρ_E = ||w−M(w)1||²/||w||² = 1−k M(w)²/||w||².

Elle vaut 1 si w≠0 et M(w)=0 ; 0 si w est parallèle à 1. Elle est indéfinie pour w=0 (pas de différence à projeter). Une fraction d'amplitude (1−|M(w)|/RMS(w)) est différente de ρ_E. Aucune ne mesure l'information de Shannon. Des vecteurs de signes opposés peuvent caractériser un contraste, une redondance ou une réponse instrumentale. Ils ne garantissent pas de trouver une nouvelle classe ni de prévoir Y.

Si C=f(X,D_cal) est un contraste déterministe des champs X et d'une calibration enregistrée D_cal, alors I(Y;C|X,D_cal)=0, au sens de l'information mutuelle conditionnelle. Une représentation peut néanmoins aider une classe de modèles limitée ou la généralisation. Pour obtenir une information véritablement supplémentaire, une nouvelle mesure indépendante au sens expérimental (pas forcément statistiquement indépendante) doit distinguer des mondes que X confond. Sans information supplémentaire, si deux mondes opposés équiprobables donnent le même X, toute règle fondée sur X a un risque de 1/2, y compris TLog et les contrastes. C7 et C8 sont des mécanismes de qualification, pas des votes supplémentaires de dimension.

## 4. Théorème de flot scalaire : solution et limite exactes

Supposons s>0, a>0, u₀>0, D et R constants, b₀>0 et b≥b₀. Posons ℓ=ln(b/b₀) et k=s(R−D). Supposons l'EDO du couplage déclaré :

    du/dℓ = k u − a u², u(0)=u₀.

Alors u reste positif et

    u(ℓ) = u₀ exp(kℓ)/[1 + a u₀ (exp(kℓ)−1)/k]     si k≠0,
    u(ℓ) = u₀/(1+a u₀ℓ)                            si k=0.

**Preuve.** w=1/u satisfait w'=−kw+a. La résolution linéaire donne w=a/k+(1/u₀−a/k)exp(−kℓ) pour k≠0, w=1/u₀+aℓ sinon. Le dénominateur de u est positif sur ℓ≥0. Si k>0, u→k/a; si k=0, u∼1/(aℓ); si k<0, u∼[u₀|k|/(|k|+a u₀)](b/b₀)^k. La réduction algébrique est exacte; une bifurcation transcritique du prolongement réel est associée à l'échange de stabilité des équilibres 0 et k/a au passage k=0. Sur le domaine positif, distinguer les régimes asymptotiques et le point frontière u=0. La solution ne prouve pas que le système physique suit l'EDO, ni que R=4. Pour un modèle φ⁴, le rapprochement avec un point fixe gaussien/Wilson-Fisher est conditionnel à la validité du flot et de ses approximations; ce ne sont pas des labels génériques de trajectoires observées.

### Pont exact entre tension et couplage

Pour chaque ℓ fini, diviser l'EDO par u et intégrer :

    ln(u(ℓ)/u₀) = − T_log(ℓ) − a ∫₀^ℓ u(t) dt, T_log(ℓ)=s(D−R)ℓ.

D'où T_log=−ln(u/u₀)−a∫u. Même à D=R, le couplage peut décroître. Le terme quadratique distingue le signe de la tension de la croissance réelle. Avec D(ℓ) variable et localement intégrable (et a constant), posons K(ℓ)=∫₀^ℓ s(R−D(t))dt. La solution générale vaut

    u(ℓ) = u₀ exp(K(ℓ)) / [1 + a u₀ ∫₀^ℓ exp(K(t))dt].

La même identité reste vraie avec T_log=−K. Ne pas extrapoler le classement asymptotique constant-D à des dimensions variables sans hypothèses supplémentaires. Les masses signées et la trajectoire réelle sont utiles.

### Identifiabilité et falsification

À D=D₀ fixe, seuls k=s(R−D₀) et a sont accessibles à partir du modèle de flot (pas nécessairement estimables sur un support court). Pour chaque s'>0, R'=D₀+k/s' donne la même trajectoire. Si D est latent et décalé de c, R+c et D+c donnent de même k. Quand D varie de façon connue et indépendante, on peut tester k(D)=sR−sD, sous rang suffisant, mesure de u et d'échelles résolues, blocs indépendants et hypothèses de modèle défendues. Si la relation est rejetée, sortir « modèle inadéquat » sans forcer un R. Un intervalle étroit, calculé sous un mauvais modèle, n'est pas une garantie de vérité. Un test de permutation de D n'est licite que pour des blocs échangeables ou un nul conditionnel justifié ; il mesure une dépendance au label D, pas l'unicité du flot de Bernoulli. Comparer un k libre, d'autres références, des formes non affines ou cubiques et un simple modèle de tendance d'échelle. Les IC sont attachés aux groupes indépendants, non aux lignes.

## 5. Étendre l'observabilité sans prétendre une formule universelle d'alerte

Deux proxies de contexte de précision marginale q₁,q₂, et c=P(les deux corrects), sur contexte binaire. Le choix d'un canal informatif est correct si le contexte indiqué est correct. Canal informatif : erreur r; canal non informatif : 1/2. Tous les comparateurs voient les deux proxies et peuvent acquérir un canal au même coût. Un décideur ne conserve que les accords. Sa couverture A=1−q₁−q₂+2c. Lorsque A>0 :

    risque_accord = [r c + (1/2)(1−q₁−q₂+c)] / A.

Le risque fixe (contexte équilibré) vaut (r+1/2)/2; celui du choix proxy1 vaut q₁r+(1−q₁)/2. Comparaison à couverture identique par abstention aléatoire indépendante des observations. La démonstration est la somme exacte des quatre cellules des indicateurs de correction. Sous q₁=q₂=3/4 et indépendance conditionnelle des erreurs et homogénéité du contexte, c=9/16, r=0 : couverture 5/8 et risque 1/20 au lieu de 1/4 (fixe) ou 1/8 (proxy unique). Lorsqu'elles partagent leurs erreurs, c=3/4, couverture 1 et risque 1/8; aucun bénéfice de l'accord sur un proxy unique. Avec q₁=q₂=1/4, c=1/16, r=0, la même couverture de 5/8 masque un risque 9/20. Si l'instrument informatif inverse le signal (r=1), à q=3/4, c=9/16, risque 19/20. L'accord mesure la cohérence, pas la justesse. On ne peut utiliser ce calcul comme garantie universelle sans estimer indépendamment q,c,r et qualifier leur stabilité.

## 6. Contrôles de S98-D : identités, et non campagnes physiques

- 180 cas du flot constant (D 1–10, références 2,4,8, voisinage de R, 5 échelles), 6 cas D variable. Intégration indépendante en z=ln u et I'=u ; écart maximal solution 3,58×10⁻¹²; identité logarithmique 1,95×10⁻¹⁴; variable 8,99×10⁻¹³.
- R0 (intégration linéaire directe) ne passe pas le critère logarithmique. Dans le régime décroissant le solveur peut retourner une valeur négative ou une valeur positive du niveau de sa tolérance absolue, alors que la vraie u est encore positive mais minuscule. R0 préservé, correction R1 de la représentation seulement. Les seuils inchangés. Ce n'est pas une preuve de robustesse pour les autres solveurs ou échelles.
- Grille rationnelle d'acquisition : 3 765 configurations dont 45 sans couverture; face au fixe 1 232 gains, 1 256 égalités, 1 232 pertes. Ce ne sont pas des fréquences dans la nature. Deux exécutions identiques à l'octet près. Les quatre exemples de contexte précédents sont exactement obtenus.

## 7. Proposition d'architecture après qualification

Un seul monolithe, avec fonctions de fondement partagées, sans seconde implémentation concurrente. Une éventuelle route ne devrait que rendre explicites les hypothèses, les unités, la référence et les contre-exemples. Les familles C1–C6 restent un réseau exploratoire; C7 nulls et C8 observabilité ne doivent pas être réduits à des tests d'un type de bruit. Conserver la distinction de la référence physique démontrée dans un cas modèle, du seuil empirique et de l'hypothèse historique 4. Tester avant changement du moteur. Les trois volets démontrés ici sont mathématiques; aucune certification d'une loi universelle, d'une nouvelle phase ou d'un diagnostic clinique.
