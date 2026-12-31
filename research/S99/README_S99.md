# S99 — Couplage physique-modèle, dimensions et observabilité

**Statut :** simulation contrôlée Ising et contrôles mathématiques/logiciels, pas une expérience en laboratoire. Aucune confirmation universelle de TLog ou de R=4, aucun diagnostic physique ou clinique. V3.4.2 candidate, théorie originale `T_log=(d−4)ln(n)`, H4/H8 et 29 champs préservés. Les données de Monte Carlo ont une chronologie algorithmique, pas une horloge de la matière.

S98 a démontré la caractérisation axiomatique conditionnelle, l'identité intégrale relative et la solution du flot Bernoulli sous hypothèses. S99 confronte le modèle conditionnel à un couplage mesuré indépendamment sur des ensembles d'Ising (D=2,3,4,5), sans utiliser TLog comme cible. Attention : la définition renormalisée de g4 comporte explicitement D dans la puissance (L/ξ)^D; la mesure de ses facteurs est indépendante de TLog, mais g4 n'est pas algébriquement indépendant de D. La mesure g4 utilise les moments magnétiques et la longueur de corrélation issue du facteur de structure; D dans la formule de renormalisation est la dimension spatiale déclarée, pas une dimension estimée des séries.

## A — Simulation nouvelle

192 chaînes (4 D × 4 tailles × 3 contrôles autour de βc × 4 chaînes), 196 608 observations, Wolff; contrat de burn-in, froid/chaud, ESS, cohérence des groupes et nuls. 184/192 chaînes admissibles et 45/48 cellules qualifiées (DEV 24/24, CAL 11/12, HELD 10/12; critique 16/16). 3 cellules chaudes refusées sans substitution. Aucune taille HELD dans apprentissage. g4 critique HELD : D2=2,209 [2,132;2,262], D3=5,068 [4,774;5,384], D4=5,913 [4,952;6,988], D5=4,283 [3,716;5,369]. Les IC sont conditionnels aux chaînes; pas de preuve d’un comportement asymptotique. [Rapport A](A/README_S99_A.md).

## B — Comparaison des formes de flot

La marginale D4 sur critique est compatible avec la décroissance du couplage mesuré (8,8263; 6,6595; 6,1363; 5,913 aux L=4,6,8,10). MAE log réservée 0,08629 contre 0,40061 constante, 0,11972 puissance libre ; une correction logarithmique libre est légèrement meilleure (0,08352). Aucun des trois duels D4 n’est confirmé par incertitude : gain vs constante IC [−.007917;.527604], vs puissance [−.03351;.04984], vs log libre [−.007363;.007065]. Elle ne franchit donc pas la porte de choix unique. La référence libre multi-D ≈2,41948 provient d'un modèle commun mal adapté ; ne pas la substituer à 4. Le paramètre a est en frontière ≈7,94e−23 : la référence libre n’est pas qualifiée et ses quantiles bootstrap ne sont pas un IC physique. MAE critique HELD R4 .18711, R2 .15305, libre .15890, puissance spécifique D .10289, marginale spécifique D .06120 et k quadratique .02891. À froid, la puissance D4 bat la marginale. Les deux analyses chaudes sont refusées; 0/4 admissibles franchit toutes les portes. 1 667 contrôles indépendants, rejeu exact. [Rapport B](B/README_S99_B_FR.md). Le fait d'estimer plusieurs dimensions physiques ne rend pas les couplages automatiquement commensurables entre universality classes.

### Décomposition algébrique postérieure (pas une nouvelle validation)

Pour g4>0 : ln g4 = ln(3U) − D ln(ξ/L). Entre première et dernière tailles à critique, D4 : Δln g4 −0,400606 = −0,079839 (Binder) −0,320767 (ξ/L, avec facteur D); D5 : −0,768862 = −0,118662 −0,650200. Environ 80,1 % et 84,6 % du changement logarithmique découlent du terme de longueur, respectivement, non d'une mesure indépendante de D. Ces parts descriptives sont algébriques (pas causalité ni preuve d’un modèle). [Script et résultat](G4_DECOMPOSITION.json), rejeu exact sur les agrégats déjà consultés. Comparer U et ξ/L distinctement avant tout test de référence.

## C — Les 29 estimateurs

La cible est une mesure sur une chaîne indépendante, les échelles et la cadence sont déclarées. Les 29 champs conservent leur statut, les catégories restent distinctes, les contradictions ne sont pas réduites en une dimension moyenne. Les tailles HELD sont hors support d'apprentissage. 540 batteries F3 (15 660 champs), 12 natives, 76 IAAFT qualifiées numériquement, 19 706 assertions et sept rejeux exacts. Ridge BASE→BASE+29 réduit MAE .9601→.4257, 1.1303→.2133 sur HELD0/HELD1 mais ExtraTrees 1.1274→1.1229 et 1.0800→1.1622; CAL Ridge .5599→.6977. Aucune des six portes conjointes ne passe. 16 214 paires de champs à signes opposés sur 32 621 comparables; le signe de g4 n’est retrouvé que sur 1 126/2 256 deltas (49,9%). Décimation : 101/108 champs modifiés parmi les comparables; permuter 99/108; quantifier 99/108. Des signatures sont donc dépendantes de l’observation. Pas de causalité ou de dynamique physique déduite du temps Monte Carlo. [Rapport C](C/README_S99_C.md).

## D — Métrologie par énumération

Cinq topologies minuscules, 30 états thermodynamiques de calcul (six β, pas six phases), 7 680 ensembles IID exacts. À β=0, ξ=0 et u non estimable. Malgré cela, 151/320 ensembles de 2 048 points produisent une valeur de g4 apparemment disponible, et 17/320 survivent une garde descriptive de cohérence des moitiés. Un accord de chiffres ne garantit pas qu'un rapport de grandeurs proches est résolu. 305 assertions et rejeu exact. [Rapport D](D/README_S99_D.md).

## E — Audit indépendant du noyau

72 nouvelles chaînes de 8192 observations, contrôlées face aux moments de l'énumération exacte, 36/36 gates numériques fixées; 35/36 intervalles t nominaux incluent vérité. La variante finale A (cast signé explicite avant gel) donne les 72 mêmes empreintes brutes et mêmes résultats que la variante initiale auditée. Le benchmark ne prouve pas convergence des tailles principales. [Rapport E](E/README_S99_E.md).

## Audit d'archivage distinct

[Historique S01–S69](../../HISTORIQUE.md). La migration S67 a retiré les ZIP de la branche active, pas de l'historique Git. 69/69 campagnes publiques documentées; 35/35 ZIP historiques et 20/20 assets de release relus; 2258/2258 empreintes des sélections S01–37; 306 références de rapport relues. Les 180 autres anciens ZIP sont vérifiés dans l’arbre, pas redéchargés. Les sélections publiques anciennes ne sont pas synonymes d'archives privées complètes. 69 pages de navigation dédiées et 195 documents textuels publics recopiés exactement depuis 16 ZIP revérifiés, 105 références reliées aux copies déjà suivies. Les autres sources restent épinglées ou qualifiées non recopiées. [Parcours S01–S69](../../docs/histoire/PARCOURS_S01_S69.md). Aucun original supprimé, aucune donnée privée publiée. L'inventaire privé et les sources de restauration sont qualifiés séparément et restent dans la sauvegarde privée; tout objet non relu reste nommé comme tel.

## Suite scientifique

Une loi commune de flot n'est pas démontrée. Maintenir V3.4.2 gelée. La priorité : états thermodynamiques alignés et tailles supplémentaires indépendantes, analyse de l'incertitude du couplage, contrôle contre les corrections usuelles et meilleure identification de la résolution de ξ_L. Le point critique supérieur de certaines classes physiques ne se déduit pas des classes d'estimateurs. Les champs C1–C8 sont des lectures exploratoires distinctes, C7/C8 des qualifications; préserver les réponses individuelles, la géométrie signée et les informations indépendantes.
