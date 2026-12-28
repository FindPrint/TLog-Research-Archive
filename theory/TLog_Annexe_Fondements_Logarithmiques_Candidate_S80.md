# Annexe théorique candidate S80-B — Tension relative et composition des échelles

**Statut : proposition mathématique conditionnelle à tester, non adoptée.** Le texte originel TLog, sa formulation V2.4 et le texte candidate C1–C8 restent intacts. Ceci ne modifie ni la référence 4 ni le monolithe V3.2.5. Les identités mathématiques ci-dessous sont démontrées sous leurs hypothèses ; leur application à un phénomène physique nécessite une identification empirique indépendante des observables, des échelles et du mécanisme.

## 1. Formule historique et condition de composition

La formule historique est

\[
T_{\log}(n,d)=(d-4)\ln n .
\]

Considérons maintenant un seul rapport d'échelles positif et sans dimension, \(b=L_2/L_1>0\), avec \(L_1,L_2>0\) exprimées dans les mêmes unités. Fixons les autres paramètres du système. Supposons que l'on dispose d'une fonction réelle \(F\) sur \((0,\infty)\) qui vérifie simultanément :

1. invariance par changement d'unité : elle ne dépend que du rapport \(b\) ;
2. additivité pour deux rapports successifs : \(F(bc)=F(b)+F(c)\) pour tous \(b,c>0\) ;
3. continuité au moins au voisinage de \(b=1\), sans exigence de différentiabilité.

**Proposition 1.** Ces hypothèses imposent \(F(b)=K\ln b\), avec \(K\) indépendant de \(b\).

*Démonstration.* \(F(1)=2F(1)\), donc \(F(1)=0\) ; \(F(1/b)=-F(b)\). Définissons \(G(t)=F(e^t)\) pour tout réel \(t\). Alors \(G(t+s)=G(t)+G(s)\). Pour tout entier \(m\), \(G(m)=mG(1)\) ; pour \(p/q\) rationnel avec \(q>0\), \(qG(p/q)=G(p)=pG(1)\). La continuité en 0 implique la continuité partout par \(G(x+h)-G(x)=G(h)\). En approchant \(t\) par des rationnels, \(G(t)=tG(1)\). Avec \(K=G(1)\), la substitution donne la formule. Réciproquement, toute fonction \(b\mapsto K\ln b\) satisfait ces hypothèses. ■

La continuité (ou une autre condition suffisante de régularité) est importante : l'équation seule ne force pas une solution régulière. L'identité de composition en échelles successives ne doit pas être supposée à propos d'un flux qui dépend de son histoire, du choix de mesure ou du chemin dans l'espace des paramètres. Dans ce cas le coefficient effectif peut varier avec l'échelle et le point de départ. La proposition ne détermine pas \(K=d-4\), ni une valeur particulière de référence. Une autre observable additive pourrait avoir une autre constante ou un signe différent.

## 2. Définition mesurable et différence des pentes

Soient deux observables \(Q,R\) strictement positives, respectivement exprimées dans des unités fixées. On ne prend pas le logarithme d'une grandeur dimensionnée isolée pour une interprétation physique : seuls les rapports sans dimension \(Q(L_2)/Q(L_1)\) et \(R(L_2)/R(L_1)\) sont considérés (ou des observables préalablement normalisées par une même unité de référence dans chaque canal).

Définissons le contraste relatif orienté :

\[
T_{Q,R}(L_1,L_2)=\ln\frac{Q(L_2)}{Q(L_1)}
-\ln\frac{R(L_2)}{R(L_1)} .
\]

Si \(Q(L)=Q_0(L/L_0)^d\) et \(R(L)=R_0(L/L_0)^r\), alors le contraste vaut **exactement**

\[
T_{Q,R}(L_1,L_2)=(d-r)\ln(L_2/L_1).
\]

C'est l'identité qui justifie *conditionnellement* le coefficient \(d-r\) dans le cas de deux lois de puissance. Elle suppose que d est la pente logarithmique de Q (estimand explicitement défini), que r est celle de R, et que les deux répondent à la même échelle L. Un estimateur de dimension sur un nuage ne mesure pas automatiquement cette pente, sauf sous une relation empirique ou analytique supplémentaire. Pour r=4 et n=L₂/L₁, on retrouve exactement la formule historique. Le choix de 4 n'est pas une conséquence de l'identité. De même, substituer le nombre nominal N de lignes d'un fichier au rapport physique b ne se justifie pas sans loi explicite d'échantillonnage. Même si un volume N est proportionnel à \(L^D\) avec D constant, \(\ln(N_2/N_1)=D\ln(L_2/L_1)\), donc remplacer b par ce rapport modifie l'amplitude. Le nombre retenu, le nombre effectif, le budget d'acquisition et la taille physique doivent rester distincts.

**Contre-exemple de signe.** Si Q croît comme L³ et R comme L⁴, entre 1 et 4 (unités arbitraires) Q est multipliée par 64, R par 256. Le contraste vaut −ln 4 alors que Q croît fortement. Un contraste négatif signifie un accroissement relatif inférieur à celui de R sur cet intervalle, non un confinement absolu, ni une absence de chaos. Inversement Q peut décroître et obtenir un contraste positif si R décroît plus vite. Un confinement demande une borne physique contrôlée sur un domaine, une durée et un ensemble de trajectoires spécifiés. Le signe ne certifie pas une phase.

## 3. Dimension variable : champ local et intégrale

Posons \(t=\ln(L/L_0)\), \(Q,R>0\) et \(q(t)=\ln(Q(L)/Q_0)\), \(s(t)=\ln(R(L)/R_0)\) absolument continues sur un intervalle compact (la classe C¹ suffit). Les dérivées presque partout \(d_{\mathrm{eff}}(L)=dq/dt\) et \(r_{\mathrm{eff}}(L)=ds/dt\) sont des pentes logarithmiques, non automatiquement des dimensions géométriques. Le théorème fondamental pour les fonctions absolument continues donne :

\[
T_{Q,R}(L_1,L_2)=\int_{\ln(L_1/L_0)}^{\ln(L_2/L_0)}
[d_{\mathrm{eff}}(L_0e^t)-r_{\mathrm{eff}}(L_0e^t)]\,dt
=\int_{L_1}^{L_2}[d_{\mathrm{eff}}(u)-r_{\mathrm{eff}}(u)]\,d\ln u .
\]

La version proposée avec r constant est un cas particulier. Si L₂=L₁, le contraste vaut 0 ; si L₂<L₁, le signe s'inverse par orientation. Pour des échelles croissantes L₁<L₂<L₃, la somme des intégrales orientées donne exactement T(L₁,L₂)+T(L₂,L₃)=T(L₁,L₃). Ce résultat est une propriété d'intégrale de différences de potentiels, mais il ne réduit pas la dépendance à une fonction du seul rapport si les pentes varient avec L.

Pour une référence constante r, c'est l'intégrale de la différence de pente par rapport à r qui fait sens. Si la pente est variable, une « dimension effective moyenne » mathématique d̄ = (1/ln b)∫d_eff d ln u peut reproduire le cumul, mais détruit le profil local et ne doit pas être confondue avec une moyenne entre estimateurs hétérogènes. Aucune moyenne inter-ancres n'est proposée.

**Compensations.** Sur quatre segments de longueur logarithmique égale, des pentes de contraste (+1,−2,+3,−2) donnent des tensions locales de signes alternés, trois inversions et un cumul exactement nul. Les quatre pentes d_eff=(5,2,7,2) si r=4 ne franchissent pas une unique transition monotone. Leur profil d'échelle reste informatif alors que le cumul est nul. Un exemple lisse est \(q(t)-s(t)=\sin(\pi t)\), t de 0 à 4 : les dérivées \(\pi\cos(\pi t)\) changent de signe quatre fois, et le contraste intégré est nul. Ces exemples sont des constructions mathématiques, non des phases observées.

## 4. Relation avec le monolithe universel

Dans V3.2.5 (SHA-256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc), `scale_tension(r,q,reference)` traite r comme le tableau des positions d'échelle (nom de paramètre historique, **pas** la référence dimensionnelle). Les trois tableaux 1D de même taille doivent contenir des valeurs finies et positives ; les positions sont strictement croissantes. En posant \(t_i=\ln L_i\) et \(z_i=\ln Q_i-\ln R_i\), ses sorties sont :

- `local[i]=(z_{i+1}−z_i)/(t_{i+1}−t_i)` : pente sécante de contraste ;
- `cumulative=z_{dernier}−z_{premier}` : contraste cumulé ;
- `log_ratio` : profil z_i (dont l'offset dépend des unités si les canaux ne sont pas normalisés) ;
- `scale` : échelles fournies.

En arithmétique exacte, la somme pondérée des pentes locales par \(\Delta t_i\) vaut le cumul. Le calcul du cumul n'est pas une quadrature approchée : il télescope des différences d'endpoints. Traiter le profil discret comme une dérivée continue nécessite toutefois hypothèses d'échantillonnage, interpolation ou régularité ; des alternances entre les points peuvent être manquées. L'orientation inverse se calcule par permutation *des bornes mathématiques*, pas en passant un tableau décroissant à cette API qui le refuse.

Ces propriétés logiques et numériques sont vérifiées dans `math_checks.py` avec les puissances, profils lisses et profils construits à inversions multiples, les erreurs de taille et de référence, et plusieurs entrées invalides. Elles ne constituent pas une preuve prédictive : mesurer Q et R aux bornes, calculer leur pente sécante puis « prédire » le cumul sur ces mêmes bornes est une identité circulaire. S80-B sépare les sondes de développement des mesures endpoint de réserve.

## 5. Incertitude, discernement et liberté de référence

Si \(R\) est une loi avec r constant connu et \(b\) fixé exactement, l'incertitude de T due à l'estimation de d vaut \(\sigma_T=|\ln b|\sigma_d\). Pour \(d,r\) aléatoires sur une échelle commune, variance \(\operatorname{Var}(T)=(\ln b)^2[\operatorname{Var}(d)+\operatorname{Var}(r)-2\operatorname{Cov}(d,r)]\). Si \(\ln b\) est lui-même incertain, une propagation de premier ordre doit inclure le terme \((d-r)^2\operatorname{Var}(\ln b)\) et les covariances croisées. Pour la tension intégrale issue de mesures discrètes, les composantes voisines et issues des mêmes trajectoires sont généralement dépendantes ; la variance d'une somme pondérée est \(w^T\Sigma w\), pas une somme de variances indépendantes. Une erreur d'extrapolation ou de support non comparable doit être rapportée séparément. La bande \(|T|\le\epsilon\) à b fixé est équivalente à \(|d-r|\le\epsilon/|\ln b|\) pour b≠1 ; elle change donc de tolérance dimensionnelle selon le budget/rapport. À b=1, le contraste nul n'implique rien sur d.

Pour une base d'estimateurs hétérogènes, les sorties brutes doivent garder leur estimand et unité. Une rugosité, une dimension d'espace, un indice entropique et un temps de retour ne sont pas interchangeables. Leurs désaccords deviennent des hypothèses testables seulement après qualification du support (C8) et définition d'un modèle nul (C7). La cohérence de leurs signes n'établit pas une phase.

**Référence non identifiable sous liberté de compensation.** Pour g=ln b, T_r=(d-r)g et T_s=(d-s)g, on a T_r=T_s+(s-r)g. Un modèle linéaire libre contenant simultanément g et T_r a exactement le même espace de prédiction que celui contenant g et T_s. Une régularisation non invariante peut modifier la solution sélectionnée et les scores, sans identifier physiquement r. Une autre impossibilité : si d'_i=a_i d_i+b_i, a_i>0, sont des calibrations affines libres par ancre, une référence numérique commune peut être construite en fixant b_i de manière appropriée. Il faut donc une calibration externe à échelle fixée et une prédiction indépendante qui ne permet pas de compenser librement r. C'est l'un des objectifs de S80-D, séparé de cette annexe.

## 6. Falsification prédictive

La question falsifiable de ce volet n'est pas « une somme de différences logarithmiques se télescope-t-elle ? », déjà démontrée. Elle est : à budget égal et en observant uniquement des niveaux et des pentes à des échelles de support, une famille fonctionnelle de tension intégrée prédit-elle mieux des rapports mesurés indépendamment à des échelles non utilisées ? Le protocole S80-B fige :

- groupes synthétiques séparés de développement et réserve, trois familles nouvelles, erreur de mesure distincte aux sondes et aux endpoints ;
- même nombre d'acquisitions, trois coefficients de profil plus offset pour cinq familles de lois, comparateur à pente constante de capacité inférieure déclaré ;
- modèles appris sur sondes, hyperparamètres et meilleur concurrent choisis sur les groupes DEV uniquement ;
- quatre rapports de réserve (deux interpolation, deux extrapolation), moyenne des pertes par groupe, pas de prétendue indépendance entre les quatre ;
- marge utile absolue 0,0025 en unités de score quadratique logarithmique, borne inférieure IC apparié strictement supérieure et correction Holm de trois tests, garde de couverture et de perte par famille.

Ces lois synthétiques sont conditionnelles à leurs règles de construction ; les performances d'une famille exacte sont attendues dans les cas qu'elle représente. Elles ne prouvent ni l'universalité de d−4, ni une relation entre phase et signe. Si les meilleures règles dépendent de la famille, la qualification de cette famille et un complément d'observation sont plus utiles qu'une moyenne de dimensions.

**Conclusion candidate.** La formule historique admet une justification mathématique claire comme contraste relatif de deux lois de puissance et une généralisation naturelle sous pentes variables. C'est un langage d'observation cohérent. Il ne décide pas à lui seul de la dynamique. La prochaine amélioration scientifique dépend de prédictions indépendantes et de l'identification physique du rapport d'échelle, de la pente et de la référence, et non de l'adoption automatique d'une nouvelle formule.
