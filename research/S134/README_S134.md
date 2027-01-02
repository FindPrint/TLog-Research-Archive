# S134 — Vecteur multiréférence et alignement métrologique

**Statut** : résultats mathématiques conditionnels, expériences synthétiques et données physiques exploratoires. Aucune référence universelle, causalité observationnelle, prédiction physique ou nouveau régime certifié. Le monolithe V3.6.7 est une **candidate logicielle** opt-in, et non une promotion théorique ; les 29 estimateurs, la théorie originale et V3.6.6 restent intacts.

[Guide V3.6.7](E/README_S134_E_FR.md) · [Rapport de métrologie F](F/README_F_FR.md).

## 1. Quel sens donner à plusieurs références simultanées ?

Pour des références r_j et le même estimand D, même rapport d'échelles b>1 et poids w>0, T_j=w ln(b)(D−r_j). Poser t=w ln b. Alors T_i−T_j=t(r_j−r_i). À t fixé le profil ne varie que selon une direction (rang1) ; à t variable, rang≤2. Dix valeurs ne sont pas dix nouvelles mesures. Leurs signes doivent suivre l'ordre croissant des références, et une proximité choisie après observation ne prouve pas la criticité. À b=1 toutes les tensions valent zéro, indépendamment de D.

Il est néanmoins possible de mesurer plusieurs phénomènes distincts, par exemple :

- dimension géométrique, avec support et métrique déclarés ;
- dimension de retour conditionnelle R_q=(q+1)a−β (observable q, transport a, poids β) ;
- référence RG conditionnelle R_RG pour l'opérateur déclaré et ses couplages ;
- dimension du plongement comme paramètre de mesure, distincte de D physique.

Ces entrées ne sont pas interchangeables. Les références peuvent coexister avec des incertitudes et dépendances communes. Conserver le vecteur signé, les échelles, les valeurs, les refus et la provenance ; ne jamais moyenner pour fabriquer D ni sélectionner une référence favorable.

## A — Régions d'incertitude conjointes, multiplicité

[Rapport A](A/README_FR.md).

400 rectangles rationnels ; 409 600 motifs de signes binaires, et 400/400 profils formés de maxima/minima marginaux incompatibles conjointement. Avec x=tD, la région d'incertitude conjointe est {t_l≤t≤t_u, d_l t≤x≤d_u t}; le profil est l'image linéaire (x−t r_j)_j. Même les marges exactes ne déterminent pas toutes les combinaisons. Sur 120 polytopes θ=(D,a,β), 1560 projections et 264 resserrées, largeur moyenne .70718→.62551, douze signes supplémentaires sous contraintes déclarées. Les contrastes des dix références fixes ont rang1, deux références physiques supplémentaires donnent rang3 lorsque même D et a sont explicitement déclarés (hypothèse de cohérence, pas une équivalence prouvée).

CAL199 standards, 4096 groupes HELD ; 2048 groupes nominaux.

| Procédure | Couverture conjointe | Familles avec signe faux |
|---|---:|---:|
| Pointwise |1774/2048|62|
| Bonferroni |2024/2048|4|
| Holm directionnel |sans région|10|
| Ellipsoïde |2014/2048|6|
| MaxT de scores CAL échangeables |1935/2048|24|

L'objectif maxT est une couverture **marginale** de 95 %, pas une garantie conditionnelle à chaque calibration. Pour R fixes appliquées au même D seul, un intervalle commun sur D suffit à la couverture simultanée, pas dix tests indépendants. Pour les observables distinctes, utiliser des régions communes ou une correction adaptée (Holm/Bonferroni demandent des p-valeurs marginales valides ; maxT par rang demande échangeabilité des groupes). Sous biais D caché, maxT couvre 100/512 et 304 familles ont un signe faux, Bonferroni 177 familles fausses. Le choix a posteriori du capteur parmi huit capteurs indépendants à vrai nul donne 383/2000 faux positifs directionnels, probabilité théorique 18.335 %, contre 44/2000 sous dépendance parfaite. 145454 assertions auteur, 385726 contre-audit indépendant (recalcul des décisions et 4000 extrema rationnels), trois rejeux exacts.

## B — Nuages conjoints et 29 estimateurs

[Rapport B](B/README_S134_B_FR.md).

40 groupes indépendants, 160 mondes synthétiques. Matrices de 128×10, marges identiques à chaque longueur, deux ordres avec nuage vrai exactement identique par permutation commune. L'objet vrai varie en rang de construction 1–10. Trois échelles, 4800 demandes/2628 batteries F3, 139200 slots, 392 ajustements, 29 ajouts individuels et 63 combinaisons de familles évalués selon protocole. Ne pas confondre un plongement scalaire m=6 avec le nuage conjoint à dix coordonnées. Deux panneaux H8 sont utilisés parce que le contrat H8 limite à huit rôles explicitement déclarés ; aucune prétention de H8 à dix rôles.

La borne de Weyl sur la perturbation déclarée permet de retrouver **la borne inférieure de rang égale au rang construit** sur les 40/40 mondes HELD à échelle macro et 20/20 mondes de transfert à bruit déclaré (120/120 et 60/60 sur trois échelles). Ce n'est pas une preuve autonome que le rang complet égale cette borne. Rang numérique naïf seulement 2/20 en bruit déclaré. Avec bruit/désalignement cachés, exclusion incorrecte du vrai rang dans 18/20 mondes macro et 54/60 monde-échelle. L'indépendance et la calibration de la mesure restent essentielles.

Tâche rang faible/fort, Brier HELD (moins est mieux) :

| Préparation | LR | ET |
|---|---:|---:|
| MARG exact alias |.25000|.25000|
| SERIES29 |.20382|.23329|
| SIGN |.20095|.21955|
| JOINT direct |.06110|.06731|
| JOINT+29 |.07371|.07330|

JOINT direct distingue 39/40 et 40/40 ; avantage vs SIGN avec IC groupés LR [.09913,.17844], ET [.12392,.18280]. La géométrie conjointe donne l'information structurelle absente des marges ; ce n'est pas la complexité d'une méthode qui crée une nouvelle observable. Tâche ordre A/B : SERIES .00793/.01368, +29 .00251/.00382, amélioration de Brier aux deux modèles (classification déjà 40/40 pour SERIES). 3/6 portes principales, pas de supériorité universelle. 540/540 signes inférieurs de R HELD et 270/270 en bruit déclaré sont cohérents avec la construction, contre 270/540 signes faux lorsque le défaut est caché. Les 29 ont une utilité locale réelle pour les probabilités de l'ordre dans ce banc ; l'ordre est imposé par générateur, pas un nouveau mécanisme physique.

Dépassement ambiant m=6 dans les demandes F3 : TwoNN 1745/4800, LB 578/4800, valeurs non écrêtées. Counts de slots corrélés, pas fréquences indépendantes. Permutation commune HELD avec même géométrie brute : 8307 montées/5847 baisses C7 des champs descriptifs, illustrant que le désaccord peut détecter la manière d'observer. H8 16 panneaux sur huit mondes, 9048 profils signés, 3016 champs macro conformes, 6291 assertions. Audit principal 329319 + contre-audit racine 12902 (SVD autre pilote, bornes et références, alias bruts).

## C — Références dépendantes, acquisition et Monte-Carlo

[Rapport C](C/README_FR.md).

48 états d'un catalogue synthétique déclaré, six vecteurs de trois références q. Les projections marginales donnent 108 triplets cartésiens possibles en apparence, dont seulement 6 sont dans ce catalogue, donc 102 incompatibles. La mesure de retour Q seule ne départage ni R-vector ni mécanisme ; X+Q identifie les vecteurs R dans le catalogue mais D seulement24/48 et M0. L'intervention H déclarée combinée avec X+A+G permet d'identifier 48/48. Un même vecteur de références peut coexister avec plusieurs mécanismes. Ne pas transformer le produit des marges en solution admissible.

1536 états HELD, budgets acquisition + planification, arrêts. MC8 joint 1152/1536 vs FIX_CAUSAL864 (+18.75pp, IC simultané), GREEDY768/1536. MC8_REF 1506/1536 références conjointes vs1152 MC8 (+23.05pp, IC [20.31;25.00]), mais zéro certificat conjoint complet ; priorité causale M1152 vs noncausal0 car seule la route avec H reçoit l'information déclarée, joint190 vs0. 3/4 portes, zéro faux certificat HELD sous contrat. Greedy débit initial 432 contre72 MC8, planning moyen479 vs222; économie de planification **dans la convention de coût déclarée**, pas avantage probabiliste universel. Coûts moyens MC8 768.1, fixe740, greedy945; conditions larges H/D bloquent la certification malgré nécessité. Les cas à gain/cadence biaisés cachés altèrent les garanties.

Banc nul séparé 24 comparaisons corrélées/groupe : pointwise sélection 19/32 familles fausses, Bonferroni 0/32, maxT CAL2/32. Biais caché +1.5 : les deux corrections 6/12 familles fausses. La correction ne répare pas une calibration inexacte. Audit 1307271, 32 appels réels V3.6.6, quatre rejeux identiques ; contre-audit 472516 assertions des coûts, K⊆L⊆U, groupes HELD, tables/nulls/contrastes.

## D — Multivariate physique : pendules articulés

[Rapport D](D/README_D.md), données primaires [Kaheman et al., HardwareX](https://doi.org/10.1016/j.ohx.2023.e00465).

Dix fichiers réels, 8/10 qualifiés, 3 214 064 points à cadence d'origine, 234 nuages, 102 batteries F3, 2958 champs dont 2143 numériques, 81 catégories, 734 indisponibles. Deux refus cadence sans correction. Encodeurs articulaires séparés ; vitesses dérivées ne sont pas une deuxième mesure indépendante. Le mécanisme est dans un plan D spatial=2, nombre de bras et coordonnées généralisées K (chariot éventuel), espace de phase 2K, et dimension de plongement m constituent des objets différents ; un mouvement particulier n'explore pas nécessairement tout l'espace. Les deux fichiers annoncés avec contrôle n'ont pas Distance/Velocity de chariot, un seul passe le temps, donc sous-espace angulaire seulement. Une métrique de phase qui combine sin/cos et vitesse (échelle 1s déclarée) dépend des unités, descriptive, non dimension physique.

Dans ce protocole D, T_R utilise ln(N) comme score de compte descriptif, et non un rapport intrinsèque de longueurs. Double libre HELD, 512 début : PCA PR joint angle 2.086, TwoNN2.139, LB1.915; fin PR1.000, TwoNN1.058, LB1.136. D spatial2 et structure mécanique inchangés. Triple HELD (un seul run), nuage angulaire à six coordonnées : TwoNN14.274, PCA PR1.798, LB1.982, Takens m6 TwoNN2.422. Valeur au-dessus de m conservée et non interprétée physiquement. Diagnostic post-réserve des voisins : 84.6% premiers voisins adjacents, médiane log ratio .05721; exclusion temporelle W2 donne TwoNN6.621, W6 8.625, W24 9.274 ; W ne suffit pas à résoudre ce conflit. Les analyses de départ/fin et de fenêtres sont descriptives, pas confirmation inter-cohortes ni label chaos. 169 assertions principales +239 diagnostic, trois rejeux exacts ; contre-audit racine28 assertions (sources, cadence et PR représentatif). Aucun brut tiers distribué.

## E — V3.6.7 candidate logicielle

[Guide de la candidate](E/README_S134_E_FR.md).

Source autonome unique, 28 691 lignes, 1 226 635 octets, SHA-256 `37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75`. 401/401 tests complets, 352/352 unifiés, 264 assertions ciblées et cinq rejeux exacts, 3678 régressions S130, 6057 S132. Contre-audit racine478 assertions et rejeu exact. Théorie/registre intacts, 19/25 sections bit-exact; aucune modification des primitives numériques, aucun test physique certifié.

- Contrat H8 opt-in `observability.metrology_alignment` : attendu m,tau,Theiler vs effectif ; **attendu n'est pas une commande d'imposer** le triplet. Motifs de cap, limites de support, métriques et identités fonctionnelles déclarées. Pas d'agrégation des objets différents.
- Sonde F3 supplémentaire m 2–8, tau explicite, all29 conservés, une seule déclaration sur brut et trois fenêtres maximum, pas de recalibration silencieuse des nuls ; distinction plafond (6/8), réduction effective et dépassement numérique.
- Grille facultative R1–10 : offsets d−R numériques seulement sur champs locaux TwoNN/LB admissibles, R hors support refusée, aucun classement ou test significatif automatique. Criticité physique non certifiée. Les classes et le seuil 4 historique ne sont pas redéfinis.
- Vrai nuage conjoint brut opt-in, rôles effectivement déclarés, unités égales textuelles, support temporel commun préfixe, refus résolution insuffisante avant standardisation ; sélection canonique non ordonnée S80, Theiler=0 (pas une analyse temporelle). Pas de substitution aux 29 historiques, pas de conversion arbitraire des paramètres en cause.

Les tests rejouent l'API réelle, la CLI stricte, les sorties précédentes, la disponibilité future et les gardes. Correctif livré comme candidat logiciel et non loi physique. L'ancien moteur reste disponible.

## F — Audit indépendant des identités natives/F3

[Rapport F](F/README_F_FR.md).

![Audit des conventions de mesure](visuals/S134_metrology.png)

18 nuages anisotropes, 108 vues de rang inchangé, 978 assertions et quatre sorties rejouées. Les méthodes natives testées restent invariantes sous rotation/permutation ; standardisation F3 par colonne : 67/72 écarts >.05 sous rotation et 20 changements descriptifs autour de 4. Échelles relatives : natives 49/54 écarts, F3 0/72. Permutation seule F3 14/72 écarts sur échantillonnage plafonné, quatre changements de signe ; c'est une sélection de lignes, pas un changement de géométrie. LB même métrique, mêmes points, W0, 95/108 différences >.05, maximum .42505 : l'inverse de la moyenne et la médiane des inverses ne sont pas équivalentes. 24/24 différences spectral beta >.05 (primitives et bandes différentes). 48/48 décomptes de paires Theiler exacts sur slots, mais Theiler n'est pas applicable à une chronologie inconnue. Aucune hiérarchie universelle des méthodes.

## Décision scientifique

Les références multiples **sont une représentation structurée**, pas un amplificateur automatique de preuve. Elles doivent être attachées à une question et à une réalité d'observation distincte, avec leurs dépendances. Un nuage conjoint peut apporter une information absente des séries marginales, ou être trompeur si les données sont désalignées, les unités mélangées ou l'erreur de mesure cachée. La candidate améliore la qualification logicielle et rend cette distinction testable ; elle ne démontre pas encore l'universalité de TLog.
