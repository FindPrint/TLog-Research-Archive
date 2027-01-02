# S134-A — Une carte de références n'est pas une nouvelle batterie d'information

**Résultat central :** une lecture multiréférence est utile pour visualiser et qualifier des conditions, mais les dix signes R1…R10 d'une même dimension ne sont pas dix preuves indépendantes. Un intervalle ou une région **conjointe**, construit à partir des mesures primitives, permet de fournir des conclusions simultanées sans multiplier artificiellement les preuves. La référence 4 de la théorie originale reste intacte.

## 1. Théorème de structure du profil

Pour un estimand D commun, un rapport d'échelles b>1 et un poids w>0 communs, écrivons t=w ln b>0. Le vecteur ordonné T_j=t(D−r_j) satisfait :

- T_i−T_j=t(r_j−r_i), indépendamment de D.
- Pour t fixé, les variations du profil sont dans span(1), rang1; avec t variable également, le profil est dans span(1,r), rang≤2.
- Deux références fixes distinctes permettent de retrouver t=(T_i−T_j)/(r_j−r_i) et D=T_i/t+r_i si t≠0; dix références n'ajoutent aucune quantité primitive. Plus précisément, toute transformation déterministe du même D,t ne crée aucune information indépendante conditionnellement à ces deux valeurs.
- Les signes forment des +, au plus un 0 pour r distincts, puis des −, dans l'ordre des références croissantes. Une suite monotone de signes ne suffit pas à certifier les valeurs numériques : déformer T_1 de +.1 en conservant les signes d'un profil t=1,D=4 peut casser toutes ses différences. Et à b=1, T_j=0 pour toutes dimensions : ce zéro est **non informatif**, pas une criticité. Si b<1 l'orientation s'inverse, et si t est incertain avec 0 dans son support aucun signe strict ne peut être garanti à partir de ce profil seul.

Si des mesures déclarent des intervalles autonomes D∈[d_l,d_u], t∈[t_l,t_u]⊂(0,∞), posons x=tD. La région commune est exactement
{ (x,t): t_l≤t≤t_u, d_l t≤x≤d_u t },
et T=A(x,t)=(x−t r_j)_j. En particulier les contraintes sur x,t sont linéaires et les extrema de chaque contraste sont aux coins. L'image conjointe est beaucoup plus petite qu'une boîte reconstruite à partir de ces extrema. Si D et t ne sont pas indépendants au sens de l'ensemble d'incertitude, il faut intégrer leurs contraintes communes plutôt que prendre le rectangle. Les signes certifiés positifs sont précisément les r<d_l sur rectangle et négatifs les r>d_u; un r leur égal doit rester indéterminé à cause du zéro possible. La structure ne suppose pas que R1…10 soient physiquement appropriées.

**Contrôle rationnel** : 400 rectangles, 409 600 motifs de signe binaire explorés, 12 800 échantillons rationnels à l'intérieur; les motifs réalisables incluant les zéros coïncident avec les franchissements ordonnés. Dans les 400 cas, prendre alternativement maxima et minima marginaux construit un profil impossible conjointement. Aucune estimation de D n'est ajoutée.

## 2. Références physiques distinctes : région vs boîte

Pour un modèle de retour spectral déclaré, R_q=(q+1)a−β, tandis que pour un opérateur local gaussien quartique R_RG=2a (p=4), avec a exposant approprié à chaque mécanisme. Même si ces nombres coïncident, ils ne certifient ni le même phénomène ni la même cause. Dans le banc ci-dessous seulement, on déclare **même D et même a** pour les deux questions et q=1; cela reste une hypothèse falsifiable de statique/dynamique. Pour θ=(D,a,β), les 12 contrastes dimension–référence s'écrivent Δ=Aθ+c, avec dix lignes A_j=(1,0,0), puis (1,−2,1) et (1,−2,0). Les deux dernières références peuvent être fractionnaires. A de rang3 (covariance des contrastes rang3 si θ covariance pleine); le sous-vecteur R1…10 de rang1. Le contraste physique Δ_q−Δ_RG=β, relation qui interdit de traiter leurs deux erreurs comme indépendantes.

Pour tout ensemble admissible C de θ, le signe de la j-ième question est certifié seulement si min_{θ∈C}Δ_j>0 ou max_{θ∈C}Δ_j<0. Une région commune couverte implique tous ses signes certifiés vrais **simultanément**. Ce n'est pas une obligation de rendre tous les signes certifiables. Si C est polytope compact, ces extrema sont des programmes linéaires, atteints aux sommets. Le vecteur entier de signes admet seulement des combinaisons faisables sur C; les boîtes de projections seules perdent cette structure. Une relation connue entre deux références ou mesures doit être déclarée par contrainte commune, non par une moyenne.

120 polytopes rationnels testés, boîte θ plus six contraintes de direction commune; 1 500 sommets qualifiés et 1 560 projections (12 contrastes + β). 264 projections rétrécies, largeur moyenne .70718→.62551, 12 signes supplémentaires parmi les 12 questions par cas, sans changer les marges de capteur. Cette amélioration suppose réellement les contraintes supplémentaires; les fabriquer à partir de la réponse attendue serait circulaire.

La structure n'autorise pas de remplacer D géométrique par m de Takens (dimension de plongement), ni un nombre de composantes PCA, un exposant spectral, une entropie ou une catégorie. Un exemple défini de dimension de graphe de courbe dans [1,2] donne T_R4<0 par support, non preuve de confinement. Une entropie normalisée [0,1] est un estimand différent, pas une dimension spatiale, et un estimateur mal résolu peut dépasser son support attendu. Les huit cas typés du banc sont des exemples de refus contractuels (pas des tests du monolithe). Pour des dimensions/échelles distinctes, conserver les estimands et leur covariance, leurs unités, nulls et incidences; pas de profil commun forcé.

## 3. Contrôler erreurs simultanées et sélection

Pour le vecteur de 12 contrastes, tenir compte des trois quantités mesurées est plus informatif qu'une correction aveugle sur 12 répétitions. Si l'on observe θ̂−θ~N(0,Σ) et Σ est qualifiée, un ellipsoïde de rayon sqrt(χ²_{3,.95}) en métrique Σ^{-1} donne une région commune 95%; par Cauchy-Schwarz ses projections ont demi-largeur sqrt(χ²) sqrt(A_j Σ A_jᵀ). Bonferroni sur les contrastes reste une solution conservative. Pour la grille fixe seule, leur erreur étant exactement la même erreur D̂−D, un seul intervalle de D à 95% suffit à la couverture simultanée de tous les r (pas 10 corrections de tests). Les deux questions physiques ajoutent des directions d'incertitude.

Holm est utilisé ici **directionnellement**, avec 24 hypothèses composites H_{j,+}:Δ_j≤0 et H_{j,−}:Δ_j≥0. Les p-valeurs unilatérales basées sur la normale qualifiée sont super-uniformes sous leurs nuls. Ainsi tout signe déclaré à tort correspond au rejet d'un vrai nul directionnel. Preuve courte de Holm : si m₀ nuls vrais, au premier rejet erroné la position ne peut dépasser m−m₀+1 ; le seuil est donc ≤α/m₀, et la réunion des m₀ événements p≤α/m₀ est bornée par α. Ne présumer aucune indépendance entre p-valeurs. Bonferroni et Holm exigent la **validité marginale** des tests, pas l'échangeabilité en soi. Un test d'égalité bilatéral simplement rejeté n'est pas en général une procédure de tous signes valides. Les centres des intervalles Holm ne sont pas un ensemble joint; notre rapport indique les erreurs de décision séparément, sans inventer une couverture.

Pour maxT calibré indépendamment sur standards, score Z=max_j|A_j(θ̂−θ)|/sqrt(A_jΣA_jᵀ). Sur CAL de m=199 groupes, prenons le rang k=ceil((m+1)*.95)=190. Si les scores du nouveau groupe et des standards sont échangeables, la couverture **marginale** de la région {θ : Z≤Z_(190)} est ≥190/200 (exact avec rang continu sans égalité). Ce résultat découle de l'uniformité du rang; les égalités conservatrices augmentent éventuellement la couverture. Il ne garantit pas 95% conditionnellement au lot CAL fixé, ni la couverture jointe de mille groupes futurs à 95%. La calibration est celle d'un maximum vectoriel dépendant au niveau du **groupe**, pas une permutation des références ni un maxT de tests indépendants. Les procédures de permutation maxT usuelles réclament d'autres conditions (échangeabilité valide sous les nuls, contrôle fort généralement sous pivotalité appropriée); elles ne sont pas implémentées ici.

Références méthodologiques primaires, indépendantes du projet : [Holm 1979, A Simple Sequentially Rejective Multiple Test Procedure, DOI 10.2307/4615733](https://doi.org/10.2307/4615733) et [Lei, G'Sell, Rinaldo, Tibshirani, Wasserman, Distribution-Free Predictive Inference for Regression, arXiv:1604.04173](https://arxiv.org/abs/1604.04173). Notre score est une adaptation élémentaire de l'argument de rang, pas une implémentation intégrale de leur méthode de régression.

### Favoriser une référence après les données

Une proximité de la référence choisie a posteriori ne constitue pas une preuve de criticité. Dans 512 groupes avec D entier 1..10, choisir le r le plus proche de D mesuré donne proximité <.5 dans 512/512 cas; choisir r=1 produit signe positif 492/512 fois, sans isoler aucun mécanisme particulier. À D fixé, un seul r distinct peut être un véritable nul égalité (ne jamais traiter 10 r distincts comme 10 nuls tous vrais). Mais choisir un parmi huit capteurs indépendants du même D sous vrai Δ=0 donne Pr(au moins une fausse déclaration positive)=1−.975^8≈18.335%, contre 2.5% pour un capteur, avec le seuil bilatéral 95% et sélection directionnelle. 383/2000 groupes montrent au moins un tel faux positif, 36/2000 avec Bonferroni unilatéral corrigé à .025/8, 44/2000 sous dépendance parfaite (répéter un capteur identique n'augmente pas le risque). Ces nombres illustrent la sélection, pas une fréquence réelle de criticité.

## 4. Banc prospectif sous covariance connue

CAL199 standards indépendants; huit contextes de 512 groupes réservés (4096 groupes). Quatre contextes avec loi d'erreur gaussienne déclarée (D entier, D près d'un r, une référence physique marginale, D large), quatre stress (biais β ou D, erreur t3 variance identique, gain caché et répétition par triplets). Sous hypothèse commune de mesure, covariances des θ connues et positives définies, bruit calibré; tous les contrastes dérivent de la même observation primitive. Aucune mesure physique ni estimation de covariance dans ce banc; les θ latents d'étalons sont connus par construction exclusivement pour CAL/évaluation.

Seuils normalisés : pointwise 1.95996, Bonferroni 2.86526, ellipsoïde 2.79548, maxT calibré 2.30737. En aggregate des quatre contextes nominaux (2048 groupes, 24 576 signes possibles):

| Méthode | Groupes couverture conjointe | Groupes avec au moins un signe faux | Signes déclarés justes / total déclaré |
|---|---:|---:|---:|
| Pointwise | 1774/2048 | 62 | 22326/22389 |
| Bonferroni | 2024/2048 | 4 | 21948/21953 |
| Holm directionnel | non défini | 10 | 22019/22030 |
| Ellipsoïde | 2014/2048 | 6 | 21976/21983 |
| MaxT échangeable | 1935/2048 | 24 | 22188/22213 |

La couverture nominale jointe du maxT réalisée (~94.48%) est compatible avec son objectif 95% marginal, non une preuve de couverture ≥95% sur ce lot. Bonferroni et ellipsoïde sont plus prudents. Une région qui ne couvre pas toujours la vérité peut encore n'avoir aucun signe faux loin des frontières; les deux métriques ne sont pas interchangeables. Tous signes de grille déclarés respectent l'ordre. Les comptes sont descriptifs; aucune victoire n'est un nouveau théorème statistique de calibration universelle.

Stress : les couvertures maxT deviennent 321/512 avec β biaisé, 100/512 pour D biaisé, 485/512 en t3, 380/512 pour gain corrélé. Le nombre de familles de signes faux est respectivement 12,304,12,70. Bonferroni ne protège pas automatiquement sous mauvais contrat (177 familles fausses pour D biaisé, 42 gain corrélé); Holm 216 et 51. Aucun de ces tests ne répare un capteur cachément biaisé. Ce résultat démontre le rôle C8/C9/C10 : déterminer la disponibilité, l'estimand et la calibration de l'instrument indépendant avant de promettre une conclusion simultanée.

## 5. Vérification

145 454 assertions indépendantes; 4 000 bornes rationnelles, motifs ordonnés et profils conjoints, sommets/1560 projections LP, CAL, 20 480 décisions méthodes et couverture, ordre, p-values directionnelles recalculées, synthèses; trois sorties rejouées byte-exactes. Le protocole et le script primaire sont scellés avant génération. Aucune donnée physique/humaine et aucun monolithe modifié.

    python run.py --output results_rejeu.json
    python audit.py --results results_rejeu.json --output audit_rejeu.json
    python summarize.py --results results_rejeu.json --output summary_rejeu.json

La carte R1–10 est un **diagnostic descriptif**, complémentaire aux références physiques conditionnelles qui demandent mécanisme, support, mesure indépendante et domaine de validité. Elle n'est ni une nouvelle définition de la référence 4 originale ni une preuve d'universalité.
