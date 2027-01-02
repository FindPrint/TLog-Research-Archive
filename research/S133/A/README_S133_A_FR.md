# S133-A — Théorème de localisation et de résolution des retours

**Résultat mathématique nouveau et utilisable** : une résolution de mesure indépendante, lorsqu'elle est réellement garantie, permet de construire des intervalles exacts de retour et de rapport de moments. La marginalité asymptotique ne se déduit pas d'une proximité de zéro ni d'un seul rapport fini.

Aucune donnée physique, aucun changement du monolithe. Ce volet complète la théorie de S132, sans utiliser ses réserves. Le banc empirique spatial est séparé.

## 1. Sandwich spatial : deux erreurs de position ne font pas une seule erreur de déplacement

Soit un déplacement X=x₂−x₁ et sa mesure Y=ŷ₂−ŷ₁, avec les erreurs de position e_i=ŷ_i−x_i. Si ||e_i||≤ε_i, alors ||Y−X||≤ε₁+ε₂ par inégalité triangulaire. Pour des erreurs individuelles ≤ε, la résolution de déplacement correcte est δ=2ε. Contre-exemple exact : x₁=x₂=0, e₁=−ε, e₂=+ε, déplacement vrai nul, déplacement observé 2ε.

Notons F_X(r)=Pr(||X||≤r), F_Y(r)=Pr(||Y||≤r), boules fermées, F(r)=0 pour r<0. Sous un couplage tel que Pr(||Y−X||≤δ)≥1−α :

**max(0,F_Y(r−δ)−α) ≤ F_X(r) ≤ min(1,F_Y(r+δ)+α).**

Preuve : sur l'événement valide, {||Y||≤r−δ} ⊂ {||X||≤r} ⊂ {||Y||≤r+δ}. En ajoutant l'événement d'échec on perd au plus sa probabilité α de chaque côté. On peut échanger X et Y. Si chacune des deux positions a probabilité d'échec ≤α_i, alors le déplacement satisfait ce contrat avec α≤α₁+α₂ (borne tronquée à 1), par réunion, sans indépendance des erreurs. Si les erreurs sont corrélées, la borne n'est pas obligée de saturer; un repère commun mesuré peut resserrer la résolution de déplacement.

Ce sandwich porte sur une masse probabiliste. Une fréquence empirique ne devient pas une probabilité garantie sans qualification des groupes indépendants. Les déplacements construits à partir de mêmes trajectoires peuvent être dépendants. Un rayon bas r−δ<0 doit être traité comme boule vide, pas comme rayon nul.

## 2. Sandwich spectral multiplicatif

Posons R,\hat R des taux positifs couplés sous la même distribution d'unités pondérées et normalisées. Supposons Pr(|ln(\hat R/R)|≤ε)≥1−α. Sur cette masse, R e^{-ε}≤\hat R≤R e^ε. Celui-ci implique :

F_R(r e^{-ε})−α ≤ F_\hat R(r) ≤ F_R(r e^ε)+α ;

P_R(t e^ε)−α ≤ P_\hat R(t) ≤ P_R(t e^{-ε})+α ,

avec troncature [0,1], P_R(t)=E[e^{-tR}]. Les taux positifs assurent la définition log; la seconde inégalité vient de la monotonie de l'exponentielle, et sa borne 0≤e^{-tR}≤1 sur l'événement d'échec. Les deux inégalités sont symétriques en inversant les rôles. Les poids de la mesure doivent être les vrais poids normalisés : α n'est pas une fraction de fenêtres arbitraire, mais la masse pondérée mal localisée. Un gros poids peut porter une grande part de cette erreur même si peu de modes sont touchés.

**Calibration du poids.** Supposons m_i positifs, somme1, et m̂_i=m_i u_i / Σ_j m_j u_j avec e^{-η}≤u_i≤e^η. Alors m̂_i/m_i∈[e^{-2η},e^{2η}], et pour tout événement A de masse p la masse observée est entre p e^{-η}/(p e^{-η}+(1−p)e^η) et p e^η/(p e^η+(1−p)e^{-η}). L'écart maximal sur p∈[0,1] vaut (e^η−1)/(e^η+1)=tanh(η/2) (dérivée nulle en p=1/(1+e^η) pour le maximum supérieur, et symétriquement). En intégrant les ensembles {f>u}, la même borne vaut pour E[f], 0≤f≤1. Les erreurs de localisation et de calibration peuvent donc être additionnées en borne additive, sans prétendre à l'indépendance. L'incertitude sur la normalisation n'est pas un nouveau paramètre libre de la théorie.

Soit J_q(T)=∫_T^{2T} t^q P(t)dt, q≥0 et T>0, A_q(T)=((2T)^{q+1}−T^{q+1})/(q+1). En intégrant le sandwich et changeant la variable t→t e^{±ε} :

**e^{−(q+1)ε} J_q(T e^ε)−α A_q(T) ≤ Ĵ_q(T) ≤ e^{(q+1)ε}J_q(T e^{−ε})+α A_q(T)**,

tronqué [0,A_q(T)]. L'erreur pondérée peut ajouter tanh(η/2) A_q(T). Ces bornes sont conditionnelles à l'obtention de ε, α et η par un instrument/ensemble de calibration indépendant. Le simulateur connaît le vrai α seulement pour tester le théorème ; dans l'application il faut une borne validée, ou s'abstenir.

## 3. Théorème des bandes dyadiques à masses communes

Chaque bande i porte une masse positive connue m_i, somme1, et un taux inconnu r_i∈[l_i,u_i], constantes finies, l_i≥0. Les choix des r_i sont indépendants **au sens ensemble d'incertitude cartésien** (pas hypothèse de probabilités indépendantes). Soit K_q(T,r)=∫_T^{2T} t^q e^{-rt}dt. K est strictement positive et décroissante en r, y compris en r=0 par continuité.

J(T)=Σm_iK(T,r_i). Bornes directes J^- =Σm_i K(T,u_i), J^+=Σm_i K(T,l_i). Pour le rapport \mathcal R=J(2T)/J(T), on a [J^-(2T)/J^+(T), J^+(2T)/J^-(T)] si le dénominateur inférieur>0. La masse discrète est supposée représentée par un taux par bande; avec une distribution quelconque à l'intérieur, l'intégration de la fonctionnelle φ ci-dessous donne les mêmes extrêmes lorsque toutes les distributions intérieures, notamment les masses atomiques, sont autorisées. Des contraintes de corrélation supplémentaires exigeraient un ensemble d'incertitude différent.

**Borne intermédiaire** : \mathcal R est moyenne pondérée des rapports K(2T,r_i)/K(T,r_i) avec poids m_i K(T,r_i)/J(T). Ces poids mathématiques positifs ne sont pas une moyenne d'estimateurs. Pour un noyau simple, la dérivée log du rapport est −E_{2T,r}[t]+E_{T,r}[t]<0, car les supports [2T,4T] et [T,2T] sont séparés (les densités intérieures sont positives). L'enveloppe min_i ratio(u_i), max_i ratio(l_i) est donc valide; intersecter avec borne directe.

**Borne optimale exacte (masses fixes).** Pour z∈ℝ positif, poser φ_z(r)=K(2T,r)−z K(T,r). La dérivée est K_{q+1}(T,r)[z−K_{q+1}(2T,r)/K_{q+1}(T,r)]. Le rapport avec q+1 est également strictement décroissant. Par conséquent φ_z est soit monotone, soit d'abord décroissante puis croissante. Son maximum sur une bande se trouve à un endpoint; son minimum à un endpoint ou à l'unique racine de la dérivée dans la bande.

Définissons L(z)=Σ_i m_i min_{r∈[l_i,u_i]}φ_z(r), U(z)=Σ_i m_i max φ_z(r). Les deux fonctions sont continues, strictement décroissantes : pour z₂>z₁, le changement de chaque fonctionnelle est −(z₂−z₁)K(T,r), uniformément strictement négatif puisque support compact et noyau positif. Par compacité, leurs racines uniques z_- et z_+ sont respectivement le minimum et maximum du rapport sur le produit des bandes. En particulier \mathcal R≥z pour toutes réalisations iff L(z)≥0, et \mathcal R≤z iff U(z)≤0. Le maximum du rapport se réalise à un coin du produit, le minimum peut nécessiter un taux intérieur. Aucun posterior ni MC n'est nécessaire pour ce modèle rectangulaire. Les calculs numériques ne sont pas des preuves d'encadrement arrondi au dernier bit; pour une implémentation garantie, intégrer des intervalles numériques dirigés pour K et racines.

Cette règle est complémentaire de C8/C9/C10 : optimiser la résolution des taux/poids avant d'attribuer une référence. Elle exige des masses fixes; si masses incertaines, il faut optimiser aussi leur distribution sous les contraintes déclarées ou garder le sandwich simple. Un taux l_i=0 admet K(T,0)=A_q(T) et ratio 2^{q+1}, mais pas de localisation logarithmique ni certification de gap strictement positif.

## 4. Signes à échelles finies, marge d'indistinguabilité

La pente dyadique s_T=ln(\mathcal R)/ln2 a signe positif garanti si z_->1, négatif si z_+<1; autrement indéterminé. Ce signe décrit la variation du moment shell entre deux échelles **finies**, pas nécessairement la divergence du moment cumulé ni le signe du TLog physique. Dans un spectre discret avec tous taux strictement positifs, tous moments cumulés convergent asymptotiquement (décroissance exponentielle ultime) même si un rapport fini croît. Un vrai spectre sans gap peut satisfaire une loi d'asymptote, mais ce contrat est indépendant du rapport observé.

Pour une loi s près de marginalité, sur ℓ∈(0,L], F_s(ℓ)=∫_0^ℓ e^{su}du. F_0=ℓ. Puisque F_s/F_0 est la moyenne de e^{su} sur [0,ℓ], e^{min(0,sℓ)}≤F_s/F_0≤e^{max(0,sℓ)}. **Si |s|L≤2δ_log, les boîtes log de rayon δ_log autour de F_s et de F_0 ont intersection non vide partout sur la grille.** Un centre géométrique réalise les mesures identiques. Ce n'est qu'une condition suffisante; même des écarts plus grands peuvent rester indiscernables. Avec une amplitude inconnue et libre, la condition nécessaire et suffisante sur grille finie devient max(diff log)−min(diff log)≤4δ_log, en choisissant le décalage d'amplitude centré.

Un gap κ>0 appliqué à P_0 donne Pκ=e^{-κ t}P_0, et log différence=−κt. Avec amplitude fixée, κ t_max≤2δ_log est nécessaire et suffisant pour un recouvrement de boîtes; avec amplitude libre, κ(t_max−t_min)≤4δ_log. Le gap caché peut donc être exactement compatible avec un noyau non massif dans une observation finie, alors que leurs asymptotes diffèrent. Pour les shells, e^{-2κT}≤Jκ(T)/J0(T)≤e^{-κT}; l'ambiguïté finie se propage aux moments. L'intersection des supports observationnels n'est pas l'identité des lois probabilistes d'un bruit particulier; aucun classifieur déterministe ne peut garantir la bonne réponse **uniformément sur les erreurs bornées** lorsqu'ils se recouvrent.

Enfin, dans le modèle continu de S130, s=q+1−(D+β)/a. Avec D,β,a déclarés indépendamment, a>0, les extrêmes proviennent des coins du rectangle (si D+β>0, min s avec numérateur maximal/dénominateur minimal). Exemple D∈[3.9,4.1], β∈[−.1,.1], a∈[1.9,2.1], q=1 : s∈[−.21053,.19048], donc aucune certification. Les couples D=4,β=0 et D=3,β=1 avec a=2 donnent le même exposant; R=(q+1)a−β diffère. La seule pente ne sépare donc pas D/a/β. Aucune preuve de référence4 universelle.

## 5. Empirique : borne de probabilité, non nombre brut de points

Pour n observations iid d'une quantité f∈[0,1], sur M points fixés, Hoeffding-union donne δ=sqrt(log(2M/ζ)/(2n)). Esquisse : le log-mgf d'une Bernoulli centrée a dérivée seconde ≤1/4; par convexité exp(λx)≤1−x+x exp λ sur [0,1], la même majoration λ²/8 vaut pour variable bornée centrée. Indépendance, Chernoff puis symétrie donnent 2 exp(−2nδ²) par point; réunion sur M points donne ζ. Aucune indépendance entre les M évaluations du même échantillon n'est requise; elle est requise entre les n unités. Ce sont des bornes de concentration sur une grille **fixée**, non une garantie simultanée de toutes tailles arbitrairement choisies.

Illustration synthétique n128, M5, ζ=.05, δ=.14386 : 512/512 groupes iid couverts et 0/512 quand la totalité des 128 observations sont des copies d'une seule réalisation. Ce contraste ne donne pas une probabilité de couverture pour des données réelles dépendantes; il illustre l'erreur de pseudo-réplication.

## 6. Résultats du banc gelé

- 12 groupes nominaux de couplage de taux/poids : 3 924 tests de sandwich, aucune violation; 12 groupes à fausses déclarations α=0/η=.1 contiennent notamment 683/984 violations du retour P, 257/984 CDF, 311/480 moments shell, et 334/492 violations de la borne additive des poids sur P. Les mauvais certificats sont liés au contrat faux, non au théorème.
- Spatial : 12 groupes 2D/4D nominaux, positions à ε=.08, déplacement δ=.16, 252/252 rayons couverts. Sous erreurs de localisation cachées : 8/252 violations; avec la masse véritable d'échecs α (oracle simulé), 252/252 couverts. La masse α doit être qualifiée séparément en réel.
- 288 cellules de taux incertains (24 groupes, 4 valeurs de q, 3 T). Toutes les bornes inclusives et optimisations indépendantes passent; 128 tirages de taux par cellule et coins hi vérifiés. Écart maximum de min contre optimisation indépendante 2.42×10⁻¹³ et audit quadrature alternative 2.42×10⁻¹³. Minimum intérieur dans 73/288 cellules, 83 composantes intérieures. 130/288 rapports vrais en dehors de la borne lorsque le premier taux est multiplié par 4 hors bande. Diagnostic, pas garantie d'identification du capteur défectueux.

| Borne de rapport | Largeur moyenne | Signes finis certifiés /288 |
|---|---:|---:|
| Directe | .85288 | 268 |
| Intersection ratio monotone | .70950 | 274 |
| Optimale masses fixes | .24290 | 283 |

L'amélioration vient des **contraintes communes et de l'exactitude de l'ensemble admissible**, pas d'un ajustement des scores. Les mêmes données et budget sont utilisés. Les 5 signes indéterminés ne sont pas des erreurs. Même les 283 certifiés restent des signes finis conditionnels; aucune marginalité asymptotique inférée.

- 120 constructions petite pente positive/négative et 60 gaps : 60 petites pentes garanties par la borne analytique, 60/60 compatibles; 30 gaps garantis, 30/30 compatibles. Plus largement 75/120 petites pentes avec amplitude fixée et 115/120 avec amplitude libre restent compatibles; gap 30/60 et 48/60 respectivement. Les constructions utilisent les mêmes valeurs de grille, pas des observations physiques et pas une probabilité de confusion.
- G1, G2, G3 et sandwich spatial réussis; stress G4 descriptif.

Audit indépendant : 5 715 assertions, quadrature adaptative décalée vs Gauss-Legendre, dérivées de min/max globales et témoins extrêmes, borne d'alias avec intégrale directe, RNG spatial, cas zéro et facteur2. Rejeu à l'octet près. Calcul à deux cœurs maximum. Gel du protocole initial conservé (PREGEL), amendement spatial ajouté avant tout calcul, source primaire gelée sans correction après résultats. Correction purement technique d'une variable locale dans le script d'audit, aucun résultat primaire touché.

    python run.py --output results_rejeu.json
    python audit.py --results results_rejeu.json --output audit_rejeu.json

Le résultat est une **méthode conditionnelle de qualification** des mesures. La prochaine information à acquérir peut être un repère spatial, une mesure indépendante des taux/poids, ou une échelle supplémentaire suffisamment distante pour séparer petite puissance, loi logarithmique et coupure. Aucun signe ne doit être promu en régime physique prouvé sans cette qualification.
