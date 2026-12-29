# S86-C — Référence 4, logarithme et dimension spatiale : test contrôlé
**4/6 portes franchies. La référence 4 et la forme logarithmique sont retrouvées dans l'ansatz quartique déclaré ; la généralisation de la référence et la correspondance signe/stabilité sont réfutées dans ce banc.** Monolithe V3.3.0 inchangé. Tout est synthétique ; aucune observation physique réelle ni validation expérimentale d'une loi renormalisée n'est présentée.

## 1. Ce que nous avons réellement mesuré
240 groupes indépendants (60 DEV quartiques, 180 HELD : 60 par interaction p=4,6,8), D=1 à 10, six paramètres/profils par D et interaction. Le groupe est l'unité statistique ; les échelles et les quadratures d'un même groupe ne sont pas des réplicats indépendants. 8 160 enregistrements de quadrature, n=48,96,192,384 à chaque taille physique. Le modèle de profil radial prescrit est
```
phi_L(r) = L^(-(D-2)/2) h(r/L)
K(L) = 1/2 integral_0^(4L) r^(D-1) [phi'_L(r)]² dr
V_p(L) = 1/p integral_0^(4L) r^(D-1) |phi_L(r)|^p dr
T_obs(L) = -ln[(V_p(L)/K(L))/(V_p(1)/K(1))]
```
K et V sont calculés numériquement sur une grille radiale propre à chaque L,n, avec poids géométrique D, jitter de grille et bruit multiplicatif indépendant sur les énergies. Le changement de profil (mélange gaussien DEV; compact et rationnel HELD) explore la robustesse, non une famille de matière réelle. Les neuf tailles 1,1.4,2,3,4,6,9,13,18 sont examinées, les deux dernières sont exclues du fit. Même budget quadrature pour chaque comparateur. Le calcul ne réutilise pas TLog pour obtenir les énergies, mais **la covariance d'échelle est imposée par l'ansatz** : ce n'est pas une découverte physique inductive.

Par changement de variable r=L u, on obtient exactement K(L)=K(1), tandis que V_p(L) = V_p(1)L^[D−p(D−2)/2]. Le rapport donne donc
```
T_obs(L) = [ (p/2−1) D − p ] ln(L/L0)
         = (p/2−1) (D − r_p) ln(L/L0), r_p = 2p/(p−2).
```
Le p de l'interaction, déclaré dans le comparateur physique mais non fourni aux modèles entraînés uniquement sur p=4, détermine le coefficient et la référence. p4 : r=4, c=1 ; p6 : r=3, c=2 ; p8 : r=8/3, c=3. Cette dérivation par l'énergie est une justification **conditionnelle** du couple logarithme/référence. La réduction au TLog original exige précisément p=4, dimension spatiale D connue et n interprété comme ratio de taille physique L/L0. Cela ne s'applique pas automatiquement à un CSV, un flux arbitraire, une mesure de rugosité ou un nombre de points.

## 2. Comparateurs et résultats gelés
17 modèles. Seuil libre DEV r=4,000123196146609, c=0,9999506954176274 ; seuil fixé à 4 c=0,9999330968358464. Tous coefficients gelés dans fit.json. Aucune estimation refite en HELD, même quand p change. Les alternatives puissance et saturation sélectionnent leur exposant en DEV parmi grilles précises (le cas limite alpha→0 converge vers un log, mais ne fait pas partie de la grille distincte du protocole).
| Modèle | RMSE p4 HELD | RMSE p6 HELD | RMSE p8 HELD |
|---|---:|---:|---:|
| Référence 4, log | .008057 | 8.270744 | 16.541170 |
| Référence 3, log | 1.378255 | 8.155284 | 16.368214 |
| Référence libre DEV | .008048 | 8.270822 | 16.541248 |
| Modèle de nombre n (acquisition) | 5.613681 | 13.514496 | 21.692526 |
| Physique déclarée (p connu) | .008069 | .008789 | .009124 |

En nouvelles tailles 13,18 p4 : log r4 .007983 ; meilleure autre forme gelée (saturation) .983800 ; puissance 1.239487 ; linéaire 6.855557. Le tableau complet des références entières 1..10, seuil libre, formes et modèle flexible par D est archivé dans scores.csv. Les comparaisons impliquant interactions nouvelles mélangent le transfert du coefficient c et de la référence ; il ne s'agit pas d'un ajustement de r sur HELD. Le comparateur p-spécifique est déterminé **sans fit**, par l'identité d'énergie indépendante. La forme linéaire, au coefficient quartique gelé, donne des erreurs moindres que les autres modèles quartiques transférés sur les grandes interactions, mais son erreur est encore très supérieure à celle du comparateur physique déclaré.

| Porte | Résultat | Justification |
|---|---|---|
| G1 r4 quartique vs meilleures autres refs | PASS | gain MSE relatif 99,9966 %, IC95 de gain MSE [1,4034; 2,4177] |
| G2 r4 universelle p6 et p8 | FAIL | gains −2,85 % et −2,12 % contre r3; IC95 [−4,1465; 0,4628], [−9,9628; −1,1515] |
| G3 log aux nouvelles tailles p4 | PASS | gain 99,9934 % vs saturation (IC95 [0,7199;1,2385]) |
| G4 L physique vs n acquisition | PASS | gain 99,9998 % (IC95 [23,2655;40,3083]) |
| G5 signe de TLog vs stabilité | FAIL | balanced accuracy 1/3, seuil fixé ≥.90 |
| G6 comparateur physique déclaré | PASS | RMSE ≤ .1 dans les trois interactions |
Les intervalles sont calculés par bootstrap de 60 groupes, marges dictées avant HELD. G1 et G3 comparent conservativement contre la meilleure alternative observée dans la famille figée ; leur résultat ne constitue pas une correction familiale globale. Ne pas interpréter le gain spectaculaire de G1/G3/G4 comme une généralisation empirique : la loi de covariance était construite et sa résistance au changement de profil est attendue.
 
## 3. Signes, stabilité et non-identifiabilité
Une autre observable indépendante est la courbure numérique W''(0) d'un potentiel d'amplitude W(a)=m²a²/2+g|a|^p/p. La masse m² est équilibrée entre −.2, 0, +.2 par D/p ; le calcul par différence centrée classe correctement la courbure dans 180/180 groupes HELD. Le terme dimensionnel quartique (D−4)ln 9, interprété conventionnellement négatif→stable, positif→instable, zéro→marginal, classifie seulement 20/60 groupes de chaque interaction. La précision équilibrée vaut 1/3. La mesure n'est pas celle de la stabilité du profil radial lui-même ; c'est un contre-exemple explicite à l'identification automatique de la tension d'échelle et d'une stabilité d'amplitude. Le facteur de tension renseigne ici une **croissance relative**, pas nécessairement une fuite ou un confinement, ni une criticité thermique.

Indiscernabilité exacte : pour D=6, c=1 et r=4 donnent le même 2ln L que c=2 et r=5 à toutes tailles. Si D ne varie pas, seule leur combinaison est identifiable, pas la référence et le facteur séparément. Quand L=L0, toutes références valent zéro. Même n d'acquisition à L différents produit même TLog(n,D) alors que K/V varie. Remplacer n par L n'est donc permis qu'avec le contrat d'axe physique, une unité et un ratio déclarés. Nous n'avons pas estimé D en inversant une mesure de TObs sur ses propres données.
 
## 4. Dimensions estimées sur la trace radiale
Les 29 champs F3 ont été évalués séparément sur chaque profil à L=2, n=192, avec ordre temporel **non déclaré**, sur axe radial connu solitairement par la simulation. Un profil scalaire ne représente pas l'espace entier. Ainsi 180/180 champs Higuchi, LevinaBickel, TwoNN et CorrelationD2 sont disponibles, mais les médianes HELD valent respectivement 1,000 ; 2,523 ; 7,960 ; 1,001. D déclaré varie pourtant 1..10 : la médiane de Higuchi entre chaque D n'évolue qu'entre 1,000 et 1,006 ; LevinaBickel reste environ 2,50–2,54. TwoNN varie autour de 7–8 sans retrouver D. Ces nombres ne sont pas des estimateurs équivalents, ni des ancres de saturation/crit/div universelles. Ils sont conservés par champ et avec statut de qualification. MaxLyapunov ne doit pas être interprété comme exposant temporel sur ce profil spatial ; SpectralDimension manque sur 174/180 groupes. On ne fabrique pas une moyenne de dimension effective et on ne confond pas l'axe radial avec le nombre de dimensions spatiales.
La carte PNG/SVG joint les pentes mesurées, les erreurs par référence et les trois champs sélectionnés pour visualisation, sans que les images apportent des observations indépendantes.

## 5. Provenance et décision
Deux incidents DEV pré-gel conservés dans les dossiers superseded_R0/R1 : ordre spatial non supporté par l'API puis fonction puissance négative d'une valeur entière. R1→R2 a conservé chaque octet des données DEV. Les critères, paramètres, échelles et graines n'ont pas changé. Le préheld R2 a été archivé et vérifié indépendamment avant l'ouverture HELD. Aucune réserve réelle n'a été utilisée : le banc reste un modèle mathématique simulé parce qu'aucune source indépendante adéquate n'a été introduite. Pas de donnée individuelle, ni redistribution tierce.
L'audit indépendant reconstitue les T_obs des quadratures enregistrées (écart max 1,42×10⁻¹⁴), 119 scores DEV/HELD (écart max MSE 2,28×10⁻¹³), les cinq duels bootstrap, 6 960 enregistrements de champ et toutes les classifications de courbure.
 
**Recommandation :** maintenir la formule initiale comme identité conditionnelle particulière lorsque D, interaction quartique et ratio de taille physique sont déclarés. Hors de ces conditions, calibrer le coefficient et la référence avec mesures indépendantes et vérifier identité/transport sur familles nouvelles. La calibration n'est pas en soi une loi universelle. Ne pas remplacer en douce 4, ni D par d_eff. Aucun changement du monolithe ni du seuil théorique n'est adopté par cette campagne.

**Contrôles finaux :** les quatre fichiers scientifiques sont reproduits exactement à l'octet (DEV/CAL et HELD, 2 workers puis 1 worker). Les 174 témoins arithmétiques exacts (exposants rationnels, aliases, références et masses) passent. Les manifestes de la réserve et du paquet public sont conformes.
