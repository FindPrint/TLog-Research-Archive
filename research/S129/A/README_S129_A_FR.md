# S129-A — Ising en taille physique : signal logarithmique prometteur, non confirmé
## Verdict
Une nouvelle simulation Ising à dimensions topologiques connues privilégie descriptivement, en D=4, une correction logarithmique de la susceptibilité et une décroissance marginale du couplage g4. **Aucune des trois portes pré-spécifiées ne passe** : la plus grande taille réservée n'a pas atteint la qualification de mélange, et la supériorité face à la puissance libre reste incertaine. Un second banc à état assorti et graines indépendantes retrouve une décroissance de g4 en D=4. Il faut conserver cette piste sans la présenter comme preuve de la référence universelle 4, ni attribuer au temps Wolff une dynamique physique.

## 1. Nouveau plan physique
Hamiltonien ferromagnétique périodique nearest-neighbor, champ nul, J=k_B=1. D est connu de la topologie de simulation; L est la longueur en pas réseau, N=L^D. L'échelle physique est L/L0, jamais le nombre d'observations ou une dimension reconstruite de M. Simulateur historique ising.cpp autorisé S99-A, repris à l'octet près et vérifié par manifeste (archive SHA a5f66765fb595170b9f2c233917981ec16767a9fbfeda39ffcf36b0ee8f8d195), **aucune ancienne trajectoire réutilisée**. Toutes nouvelles graines S129-A. Conditions au βc thermodynamique déclaré dans S99-A, non ajusté : D2 exact Onsager ; D3 .221654626, D4 .149693785, D5 .11391498 (estimations MC citées dans le protocole). D6 exclu explicitement (βc indépendant non qualifié pour ce banc et ancien simulateur limité D≤5). Les tailles et paramètres sont gelés avant simulation.
Première campagne : 22 cellules βc, 88 chaînes distinctes, quatre initialisations indépendantes aléatoire/+/aléatoire/−, burn-in 1800 clusters, 4 flips Wolff par observation, 2048 observations/chaîne. D2,3,5: trois tailles DEV, une CAL, une HELD ; D4 : L4,6,8,10 DEV, L12 CAL, L14,16 HELD. Même si certaines tailles sont historiques, toutes réserves de cette campagne sont nouvelles et non utilisées dans l'ajustement. 
Deuxième campagne : 32 cellules pilotes pour état assorti, 64 chaînes, 512 observations/chaîne, puis 8 cellules de confirmation indépendantes à 4 chaînes chacune, 2048 observations/chaîne. Pilotage par ξ/L seul au voisinage .65, grille β/βc .97,.985,1,1.005; choix fixé avant génération des chaînes MATCH. Aucun rerun pour satisfaire la qualification. Total **184 chaînes, 62 cellules, 278 528 observations**. Deux cœurs maximum. 
Le temps Monte Carlo est un ordre d'échantillonnage artificiel : un flip de cluster ne représente pas un pas d'une vraie dynamique stochastique physique. Une longueur de corrélation est obtenue via sommes spatiales de Fourier axiales, pas une estimation sur une série m(t) ni sur la dimension de Takens. Les observables E, M, S_kmin et taille cluster sont mesurées et archivées. χ0=N<m²>, χ=βχ0, U=1−<m⁴>/(3<m²>²), ξ/L = sqrt(χ0/<S>−1)/(2 L sin π/L), g4=3U/(ξ/L)^D. Les observables ont des dépendances algébriques; elles ne sont pas quatre preuves indépendantes. g4 est un couplage renormalisé de taille finie suivant ce schéma périodique, non le paramètre nu de Hamiltonien. Au-dessus de D=4 les effets dangereux de variables non pertinentes compliquent les corrections de taille; aucune extrapolation naïve.
Qualification : chaque chaîne ESS≥40 pour E,m²,S, split-Rhat≤1,10, observables positives, bootstrap 4^4=256 chaînes entières valides ≥95%, IC descriptif g4 positif. Seules 20/22 cellules βc passent. D4 L16 ESS min14,62 et D5 L8 ESS min39,07 échouent. Toutes leurs données restent conservées et visibles; **aucune suppression ou prolongation pour sauver la porte**. Les tests de mélange ne constituent pas une garantie de convergence thermodynamique.

## 2. D4 : observations et compétition de formes
À βc fixe :

| L | χ0 | ξ/L | g4 | min ESS | Qualification |
|---:|---:|---:|---:|---:|---|
|4|33,824|.5980|9,320|653,4|oui DEV|
|6|83,513|.6188|7,692|352,9|oui DEV|
|8|170,358|.6647|5,911|218,6|oui DEV|
|10|268,761|.6640|5,725|138,7|oui DEV|
|12|354,276|.6336|5,842|106,6|oui CAL|
|14|542,209|.6759|4,961|54,8|oui HELD|
|16|711,310|.6741|4,907|14,6|NON HELD|

Ajustements uniquement sur L4/6/8/10. Les formes de χ0 évaluées en log : a+2lnL, a+2lnL+.5ln ln L (L0=1 fixé), a+p lnL (p libre), et saturation a+ln(1−exp(−L/b0)), b0 grille DEV 2..32. Une forme saturante est un comparateur alternatif descriptif, pas une prédiction théorique critique. Deux tailles HELD, MAE log non pondérée :

| χ0 | HELD MAE |
|---|---:|
| L² | .13030 |
| L²√ln L | .05775 |
| Puissance libre (p=2,28450 DEV) | .10179 |
| Saturation exponentielle | 1,06412 |

La forme logarithmique à coefficient fixé réduit l'erreur de 55,68% face à L², de 43,26% face à la puissance libre. Mais les IC95 descriptifs bootstrap par chaînes du gain absolu sont [−.05823;.16129] et [−.01216;.09046] respectivement. Tous deux incluent zéro. La garde de qualification échoue indépendamment à L16; G1 et G2 refusés. On ne doit pas prendre la courbe de L14 seul après avoir vu l'échec comme un nouveau test confirmatoire.
Pour g4, quatre formes DEV (constante, puissance libre, A/ln L, saturation positive c∞+A/L), cette dernière ajustée sur une grille de planchers prédéclarée. Comparaison HELD : constante .35227, puissance .11424, A/lnL .02385, saturation .06059. Le gain marginal sur puissance .09040 a IC [−.04547;.16739], et vs saturation .03675 IC [−.03652;.07012]. L'avantage sur constante est plus net [0,02243;0,37611] mais ne distingue pas les formes concurrentes. G3 refusée par ESS et comparaison non concluante.
Les 256 répétitions de bootstrap de comparaison reflètent seulement le sous-échantillonnage des quatre chaînes à chaque taille, avec ajustement DEV refait dans chaque tirage; couverture réelle des IC non démontrée et seulement deux tailles HELD. Ce résultat ne certifie pas le coefficient logarithmique, ni un flot exact de renormalisation.

## 3. Contrôle D2/3/5
D2 toutes tailles qualifiées : χ0 puissance libre (p=1,75312) MAE HELD .00336, contre forme D4 log .34250; g4 constante .01187 contre log décroissant .27915. D3 toutes qualifiées : χ0 puissance libre .00341 contre log .10974, avec p=2,02381 aux petites tailles; la saturation g4 .03169 fait légèrement mieux que constante .04192. Ce n'est pas une mesure précise universelle d'exposants : trois tailles DEV, une HELD. D5 descriptif seulement, ESS L8 refusé : χ0 puissance libre .09338 vs log .15959 ; g4 puissance .15102 vs log .42288. Appliquer mécaniquement la correction logarithmique D4 aux autres dimensions n'est donc pas justifié. Les observations indépendantes des cellules fixent le D topologique; aucune sélection de référence r en fonctions du score.

## 4. État assorti ξ/L et confirmation indépendante
Cible .65 ±.08, pilotes choix au plus proche, seulement si écart≤.12. Tous huit pilotes de sélection ont permis choix d'un β, puis les 8 nouvelles cellules sont qualifiées par ESS/Rhat. En revanche, appariement des états doit être validé sur la confirmation, première condition :

| D | Tailles | ξ/L (petite→grande) | β/βc | g4 | Δg4 IC95 descriptif | Verdict |
|---:|---|---|---|---|---|---|
|2|16→36|.66024→.63941|.97→.985|3,8946→4,0885|[.0264;.3468]|qualifié|
|3|8→14|.64389→.64503|1→1|5,4834→5,3642|[−.4311;.2388]|qualifié|
|4|8→14|.63857→.65685|1→1|6,7745→5,4317|[−2.0705;−.7399]|qualifié|
|5|5→8|.69268→.79018|1→1|5,7887→3,1280|—|NO_GO ξ/L|

D4 donne une deuxième observation indépendante de décroissance de g4 alors que les états sont proches en ξ/L. Il n'y a toutefois que deux tailles pour cette comparaison ; nulle séparation indépendante entre logarithme, puissance ou saturation. D2 a été piloté à des températures relatives distinctes pour atteindre la même cible de ξ/L, et son g4 augmente dans cette branche ; ne pas assimiler cela au flux à βc fixe. D5 est clairement hors cible, même si ses cellules sont numériquement qualifiées; pas d'inférence sur son comportement à état assorti.
L'appariement utilise χ0/S via ξ, donc l'évaluation subséquente de χ0 n'est pas une preuve statistiquement indépendante de la sélection d'état. La déclinaison géométrie/observables indépendante de la dimension plongée demeure l'amélioration principale. Pour D=4, TLog=(D−4)ln b vaut identiquement zéro, alors que g4 mesuré varie ; on ne peut identifier directement le scalaire original au couplage. Cela ne falsifie pas une future extension marginale conditionnelle, mais exclut d'en déclarer la validation universelle sur ce banc.

## 5. Reproduction et suite
Protocole, plan et source gelés. 109 990 assertions indépendantes : 184 chaînes/278 528 observations vérifiées via bornes/congruences M,E, ESS par autocorrélation directe, moments/calculs/IC bootstrap et scores réservés. Trois chaînes sentinelles prédéclarées (D2 L12 C0, D4 L14 C1, D5 L8 C2) rejouées octet pour octet, analyse intégrale (résultats, chaînes, bootstrap) identique. Audit analytique répété identique. Pas de rejeu indépendant de toutes les autres 181 trajectoires (elles sont intégralement archivées et scellées). Données synthétiques générées, aucune donnée humaine ou tierce. FFT et libm peuvent varier selon matériel; les signatures sont celles de cet environnement.
Commandes depuis le dossier public : g++ -O3 -std=c++17 -Wall -Wextra ising.cpp -o ising ; python run.py --bin ising --out simulation_neuve ; python analyze.py simulation_neuve simulation_neuve ; python audit.py simulation_neuve audit.json ; python replay.py ising simulation_neuve replay. Pour rejouer uniquement l'analyse des traces jointes, python analyze.py first replay_analysis (avec chemin du dossier first fourni dans le ZIP). Ne jamais écraser les traces existantes.
Suite proposée : un protocole prospectif séparé avec budgets de clusters augmentés selon un plan fonction de L préfixé (et pas selon l'ESS HELD observé), davantage de tailles indépendamment réservées, corrections d'échelle concurrentes et qualification indépendante des observables physiques. Pas de substitution du monolithe. Aucune modification ou publication effectuée dans cette tâche.
