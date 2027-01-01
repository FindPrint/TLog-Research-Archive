# S108-B — Tension logarithmique locale et conditions de validité

**Statut : résultat mathématique conditionnel ; vérifications synthétiques exactes.** Monolithe inchangé. La formule historique (T_{\log}(n,d)=(d-4)\ln n) est conservée, mais aucune référence universelle ni aucun régime physique n'est démontré.

## 1. Identité relative et preuve

Déclarons une échelle positive physique ou géométrique b, son unité b0, une mesure positive M et une mesure de référence positive R (mesurée/calibrée séparément et non fabriquée à partir de M). Soient (t=\ln(b/b_0)), et (m(t)=\ln(M(b)/M(b_0))), (q(t)=\ln(R(b)/R(b_0))). Les quotients sont sans dimension, même si les deux mesures n'ont pas la même unité. Supposons m et q absolument continues sur le segment considéré.

Le théorème fondamental de l'analyse pour fonctions absolument continues donne, avec (d_{eff}=m'), (r=q') définies presque partout :

`T(a,c) = integral_{a}^{c} (d_eff(t)-r(t)) dt = [m(c)-m(a)]-[q(c)-q(a)]`.

Autrement dit (T=\ln[(M(b_c)/M(b_a))/(R(b_c)/R(b_a))]). L'orientation s'inverse : T(c,a)=-T(a,c), et l'additivité T(a,c)=T(a,b)+T(b,c) découle du télescopage pour toute subdivision. Les changements constants d'unités dans M, R, b, b0 s'annulent. Le signe pour a<c mesure exclusivement si la croissance relative dépasse celle de la référence ; une mesure peut croître fortement avec T négatif, et inversement. Un signe local n'est pas un signe net.

Si d et r sont constants, on retrouve ((d-r)\ln(b_c/b_a)), puis la formule historique pour r=4 et n=b_c/b_a. Si n est seulement un nombre de tirs, le remplacement n↔rapport physique b_c/b_a n'est pas établi. La valeur intensive `T/(c-a)` pour c≠a est un taux relatif moyen sur CET intervalle et non la moyenne de 29 ancres. Elle ne change pas si on réplique une même mesure de manière exacte sans modifier l'intervalle, mais peut changer sous prolongement de l'intervalle si les pentes changent, ou par erreur d'estimation.

L'égalité est une identité dès lors que les dérivées sont définies par les logarithmes eux-mêmes. L'hypothèse falsifiable est qu'un estimateur indépendant, avec support et incertitude déclarés, reproduit cette pente ou prédit une nouvelle réponse sur des échelles et dispositifs réservés. Mesurer la même courbe puis l'appeler « confirmation » ne l'est pas.

### Unicité axiomatique : correction du 31 décembre

L'additivité par composition d'échelles, avec continuité en b>0, impose (F(b,D)=h(D-R)\ln b) si on impose aussi l'additivité en D-R. Attention : la continuité en b seule n'impose pas (h(x)=sx). Il existe des fonctions additives de Cauchy non linéaires (construction sur une base de Hamel), même en imposant h(1)=s. Ajouter une régularité en D, par exemple continuité en un point, mesurabilité ou monotonie, donne la linéarité : on établit h(q)=sq pour q rationnel via additivité, puis densité et continuité. Normaliser h(1)=s conclut. R=4 reste un choix supplémentaire. Une vérification numérique ne démontre pas cette unicité.

## 2. Discontinuités et dimension singulière

Pour X=m-q à variation bornée, choisissons un représentant continu à droite. Sa mesure de Lebesgue–Stieltjes signée vérifie (dX((a,c])=X(c)-X(a)), décomposable en partie absolument continue (X' dt), composante atomique et composante singulière continue. L'orientation inverse est la négation de l'intervalle orienté, non une seconde convention d'inclusion. Les sauts sont comptés une seule fois par la convention (a,c]. Si m et q sont monotones finies, leur différence est à variation bornée. Sans variation bornée la formule par extrémités reste définie, mais cette mesure finie n'est pas garantie.

- Saut : X=0 pour t<1/2, X=1 ensuite. Sur [0,1], la dérivée classique est nulle p.p., mais T=1 ; toute la masse est un atome de taille 1. M=exp(X) est positive, R=1.
- Fonction de Cantor C : la mesure de probabilité répartit uniformément la masse 2^{-k} sur les 2^k intervalles ternaires de longueur 3^{-k}. Le support de la mesure limite a longueur nulle, la mesure n'a pas d'atomes car tout point a masse ≤2^{-k} pour chaque k. Sur chaque intervalle complémentaire C est constante ; ces intervalles couvrent presque tout [0,1]. Ainsi C'=0 p.p., mais C(1)-C(0)=1, entièrement singulier continu. M=exp(C), R=1. Les approximants polygonaux de niveau k sont AC, pente (3/2)^k sur une longueur (2/3)^k et intégrale exactement 1. Le code vérifie les 12 approximants, non la preuve limite.

## 3. Observabilité et contre-exemples

Même T terminal ne suffit pas à localiser une transition : prendre X_A(t)=t ; X_B polygonal passant par (0,0), (1/4,3), (1/2,1/2), (3/4,-2), (1,1). Leurs trois observations 0,1/2,1 sont identiques ; les pentes, changements de signe et variations totales diffèrent. Des gains instrumentaux non constants peuvent même produire exactement la même observation à *toutes* les échelles. Exemple : M_true=exp(3t), R=exp(4t), gain=exp(t) ; M_obs=exp(4t). Indiscernable de M_true=exp(4t), R=exp(4t), gain=1. Un gain constant s'annule, pas un gain différentiel dépendant de b. Une même pente relative -1 est compatible avec (d,r)=(3,4) ou (5,6). Sans ancre externe R et qualification C8 du transfert du capteur, seules des différences sont identifiables.

Avec des intervalles positifs M_j∈[L_j,U_j] et R_j∈[A_j,B_j] aux deux extrémités (0 et 1), les bornes sharp sur cette boîte sont
`T_min=ln L1-ln U0-ln B1+ln A0`, `T_max=ln U1-ln L0-ln A1+ln B0`.
Les unités s'annulent dans les différences. Plus généralement, des log-mesures mesurées ont des intervalles d'erreur signée, dont on propage les extrêmes par addition/soustraction. Si corrélations connues, une boîte peut être trop large ; pas de couverture probabiliste sans garanties correspondantes sur les bornes. On certifie un signe seulement si l'intervalle exclut strictement 0.

## 4. Banc neuf, gel local et résultats

Le protocole et le script ont été scellés avant exécution, avec 128 groupes DEV et 512 HELD (graines disjointes). Chaque groupe forme des courbes positives sur 4 intervalles, pentes rationalisées, référence variable indépendante par construction. Tous les calculs sont en fractions exactes. La rivalité porte sur des courbes non observables entre trois mesures : alternance fixée +3 puis -3 aux deux points absents. Elles ont les mêmes extrémités et leur point milieu, avec des pentes locales distinctes. Le leurre de gain caché est adversarial, dépend du signe vrai ; il illustre une limite de garantie, pas une fréquence empirique de panne. Intervalle de log-erreur ±1/8 par lecture, sans indépendance stochastique nécessaire pour la couverture si toutes les bornes sont correctes.

| Contrôle | DEV | HELD |
|---|---:|---:|
| Intégrale AC = endpoint | 128/128 | 512/512 |
| Orientation / additivité (chacun) | 128/128 | 512/512 |
| Alias exact sur 3 échelles | 128/128 | 512/512 |
| Alternative modifie au moins un signe local positif/non-positif | 123/128 | 481/512 |
| Couverture conditionnelle des intervalles | 128/128 | 512/512 |
| Signe certifié nominal | 19/128 | 87/512 |
| Faux signe certifié nominal | 0/128 | 0/512 |
| Erreur signe naïf | 22/128 | 80/512 |
| Couverture sous gain caché adversarial | 0/128 | 0/512 |
| Signe certifié sous gain caché | 128/128 | 511/512 |
| Faux signe certifié sous gain caché | 128/128 | 511/512 |

Les alias sont construits, pas une performance de classification. Aucun faux signe sur boîte valide est conséquence mathématique ; seulement 87/512 décisions réservées atteignent un signe strict, donc abstention 425/512. Deux exécutions indépendantes à seed fixé ont donné des JSON byte-identiques. L'audit indépendant reconstruit directement les pentes, les 16 coins de chaque boîte et les compteurs. Toutes les lignes sont livrées.

## 5. Conséquence pour TLog et C1–C8

Conserver séparément les pentes de chaque ancre comparable, les directions, les intervalles et les contributions par échelle. C7 qualifie les comparateurs et C8 les supports, la résolution et la possibilité d'observer le phénomène. Prochaine expérience : déclarer avant toute analyse un rapport d'échelles, une paire de mesures externes, une loi concurrente (courbure, puissance variable, réponse discontinue), et une réserve d'appareils/échelles ; mesurer l'erreur de pente prédite, pas seulement l'accord d'une identité. Les 29 estimateurs ne sont pas tous des dimensions ni interchangeables. Ni un saut de signe, ni la divergence d'un couplage ne découle d'un simple T positif. Pas de décision de modification du monolithe.
