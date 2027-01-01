# S108-A — Dimension observable, résolution et loi de masse
## Question et statut
Campagne indépendante sur des nuages non ordonnés, sans données individuelles humaines. Moteur V3.4.6 gelé, aucun remaniement du monolithe. Objectif: distinguer dimension du support, dimension de masse à échelle finie et rang observé. Pas de validation physique de la référence 4, ni de diagnostic dynamique. Les estimations temporelles historiques ne sont pas exécutées sur ces nuages sans chronologie. Les sorties LB, TwoNN, PCA95 et rang proviennent du noyau gelé; la masse est calculée indépendamment.

## Protocole et témoin exact
Dimensions ambiantes 1–10; produits uniformes binaires, Cantor ternaires (dimension asymptotique D ln2/ln3), uniformes anisotropes. Les axes d'une image anisotrope ont des étendues 2^(-s), s variant de 0 à 3; à échelle suffisamment fine chaque axe continue d'augmenter son nombre de cases. Des tirages en chiffres indépendants jusqu'à profondeur 9 approchent le support continu; **ce proxy numérique est lui-même fini**, et les exposants de population du support infini sont analytiques, non attribués extrapolativement à la réalisation finie. Les réalisations du réseau et du support latent partagent exactement leurs premières cellules mesurées. Observation par plancher de pas q=base^-3, sans bruit ajouté ni epsilon.

Soit k le niveau de grille (taille des cases h=base^-k), et p_j la masse d'une case. La probabilité de collision de deux tirages indépendants est P(k)=Σp_j². C'est une masse moyenne sur l'ancre tirée selon la mesure, et non le nombre de boîtes, ni la masse d'une boule autour d'un centre arbitraire. Pour ces produits de chiffres équiprobables, P(k)=2^-A(k), avec A(k)=Σ_i max(0,k-s_i) (s_i=0 sauf anisotropie), et pour le réseau fini A_q(k)=A(min(k,3)). On obtient la pente locale Δlog P/Δlog h=[A(k)-A(k-1)]ln2/ln(base). Le nombre *de boîtes de population* équiprobables vaut 2^A(k), donc sa pente par rapport à log h a le signe opposé. La pente usuelle de dimension de boîte est −Δlog N_cases/Δlog h. Les boîtes empiriquement occupées peuvent saturer par manque d'échantillons alors que le support n'a pas saturé.

**Preuve de non-identifiabilité:** sous les deux mécanismes, les premières cellules ont exactement la même loi; on peut même coupler leur tirage pour obtenir les mêmes valeurs mesurées. Le réseau fini a une dimension asymptotique zéro; la mesure continue ou de Cantor a une dimension strictement positive. Toute fonction des observations, y compris TLog et les 29 estimateurs si applicables, est identique sur les données couplées; un test binaire équilibré sous ces lois observées ne peut faire mieux que 1/2 d'erreurs sans autre information. Ce n'est pas une limite de LB seulement. Le nombre de points n'est pas une résolution physique.

## Résultats
60 groupes DEV, 120 HELD, deux budgets 128 et 512 imbriqués (360 vues, pas 360 groupes indépendants). Les 360 alias sont exacts, y compris tous les comptes de paires k≤3. Les moyennes ci-dessous décrivent les groupes, sans moyenner les ancres pour construire une dimension. Une collision utilise deux indices distincts; P_hat=Σ_j c_j(c_j−1)/[n(n−1)] est sans biais en tirages i.i.d. La pente logarithmique est non linéaire, donc sans garantie de biais nul (Jensen pour chaque log); une condition sur P_hat>0 introduit en outre une sélection. Les MAE qui suivent ne portent que sur les pentes résolues. Zéro paire ne signifie pas masse de population nulle; le log est refusé.

| Support HELD n=512 | Pentes k=2→3 résolues | MAE conditionnelle | Latent k=6→7 résolu |
|---|---:|---:|---:|
| Uniforme |21/40|0,353|9/40|
| Cantor |21/40|0,107|8/40|
| Anisotrope |40/40|0,104|11/40|

Sur le réseau, k≥4 donne exactement une pente de masse nulle pour les groupes où la masse est non nulle. Cette saturation est instrumentale et ne permet pas de conclure à un confinement physique.

Sur les 240 vues HELD, LB natif émet 192 valeurs après quantification (240 sur le proxy), TwoNN 168 (240 sur le proxy), PCA95/rang 216 (216 sur le proxy). Les valeurs refusées sont conservées. Les rangs de l'anisotrope quantifié présentent une MAE brute de 1,11 relativement à D déclaré. Les MAE brutes relatives à D dans audit.json sont des diagnostics descriptifs: le rang/PCA sont des estimands distincts de la dimension de Cantor, et les dimensions locales peuvent varier avec l'échelle. Pas de classement universel.

Sur 30 groupes HELD à n=128, l'inversion d'ordre donne les mêmes quatre valeurs et disponibilités. Copier chaque ligne rend LB indisponible dans 26 nouvelles vues et TwoNN dans 22; PCA et rang ne changent pas. Les répétitions restent dans les sorties, jamais corrigées par bruit. Pour une duplication exacte 2×, le nombre de paires ordonnées devient 4 Σc_j(c_j−1)+2n: les paires de copies ajoutent artificiellement un terme. Les 2n enregistrements ne sont pas 2n tirages indépendants. Si des poids w_i décrivent la mesure, la collision avec remise est Σ_j(Σ_{i∈j} w_i/Σ_i w_i)²; elle est invariante à une duplication avec partage des poids, mais il faut connaître la structure de dépendance pour une estimation sans biais. L'unité indépendante doit être déclarée; aucun poids de convenance n'est ajusté ici.

Analyse descriptive complémentaire postérieure (extra_summary.json, aucun nouveau seuil): OLS fixé sur [0,3], [3,7], [0,7], sans interpolation des zéros. Uniforme n512, [0,3] : seulement 21/40 estimables, biais moyen conditionnel +0,0513; [3,7] latent 9/40, biais −0,0626. Le réseau [3,7] donne 21/40 et pente numérique 0. L'OLS mélangeant les deux zones n'est pas un exposant universel; l'occupation empirique donne aussi des pentes distinctes. Voir metrologie.svg.

## Borne de résolution C8 (boules ouvertes)
Si ||x_i−y_i||≤ε et si le centre est connu exactement, une boule vraie ouverte de rayon r contient au moins les points observés à distance <r−ε et au plus ceux à distance <r+ε (inclusion d'ensembles via inégalité triangulaire; r−ε≤0 donne masse inférieure nulle). Si centre et points sont mesurés, prendre δ=ε_point+ε_centre; pour paires, δ=2ε est conservateur. Pour une quantification par plancher uniforme de pas q en norme sup, la différence entre deux erreurs par coordonnée est <q, donc δ=q suffit pour les paires. Ainsi M_obs(r−δ)≤M_true(r)≤M_obs(r+δ), avec masse empirique comptée aux indices d'observations distincts. À une frontière, employer strict < pour les trois ensembles; la borne reste vraie pour égalité de l'erreur maximale, sans interpolation.

Pour r2>r1>0, notons L1,U1,L2,U2 ces bornes. Si L1>0 et U2>0, la pente log-ratio de masse est dans [max(0,log(L2/U1)/log(r2/r1)), log(U2/L1)/log(r2/r1)] (borne basse 0 si L2=0). Si L1=0 mais U1>0, la pente est conditionnelle à une masse interne vraie non nulle; pas de borne haute finie issue de ce contrat. Si U1=0, le log-ratio est non défini. Une borne de résolution déterministe ne couvre pas l'incertitude de tirage ni un biais instrumental non déclaré.

Banc additionnel gelé avant exécution: 120 nouveaux groupes à n128, 720 mesures de masse, 600 log-ratios. 291 certifient une masse interne positive, 225 potentiellement nulle, 84 certifient zéro. 1 305 assertions, aucune violation; distances et frontières exactes en entiers, vérifiées indépendamment du moteur. La preuve distingue masse de boule et collision de boîte. Elle conseille une sortie C8 avec support mesuré, métrique, pas, borne, et statut explicite; aucun correctif automatique de dimension.

## Rejeu
Python 3 avec NumPy et le monolithe V3.4.6 gelé identifié dans protocol.json; Matplotlib seulement pour les figures. Commandes:
- sha256sum -c GEL.sha256
- TLOG_V346=/chemin/TLog_V3_4_6_Universel_Candidate.py OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py
- python audit.py
- sha256sum -c BALL_GEL.sha256
- python ball_bound.py
- python extra_summary.py
- python plot.py

Le gel principal et le gel du complément sont séparés; les résultats principaux et le complément ont chacun été recalculés à l'identique. Audit indépendant 57 724 assertions; les intervalles de masse ne sont pas des IC statistiques de population. Pas de conclusion universelle sur référence 4.
