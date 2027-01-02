# S131-B — Les signes dépendent du mécanisme, du retour et de la mesure
## Résultat
Sur de nouvelles dynamiques simulées non AR2, l'ajout des 29 champs au comparateur fort améliore localement la détection HELD à nombre observé de fausses alertes inchangé. Toutefois les quatre portes conjointes échouent après incertitude par groupes et contrôle de multiplicité. Les signatures ne doivent pas devenir un ordre universel. Une preuve indépendante sur le retour cubique précise pourquoi deux mesures d'un même ralentissement peuvent être opposées, même sans artefact instrumental.

## Protocole et qualification
V3.6.5 candidate gelée SHA a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4, aucun changement de source. 72 groupes indépendants de simulation (18 DEV, CAL, HELD, TRANSFER chacun), 144 mondes appariés perturbé/nul (innovations et état initial communs dans chaque paire). Générateurs associés par construction à six aspects C1–C6 : double-puits incliné, volatilité conditionnelle intermittente, verrouillage de phase, retour cubique, couplage retardé, carte de Hénon-type avec garde explicite. Ces associations ne constituent ni une classification physique ni le diagnostic de chaos ou de transition réellement atteinte. Le label est une perturbation future **programmée**, précédée d'une rampe. Fenêtres micro48/méso80/macro96, décisions aux indices 95,159,223 avant la perturbation à 224, aucune donnée future utilisée. Les différences de temps sont en slots observés ; le pas double TRANSFER a ces mêmes indices, mais une durée physique simulée différente, donc aucun test d'invariance temporelle ne lui est attribué.

1 296 batteries demandées, 1 044 F3 effectivement exécutées (déduplication exacte sur valeurs, résolution et cadence au sein de la paire), 37 584 slots : 32 416 AVAILABLE_POINT, 1 272 AVAILABLE_CATEGORY, 3 200 NON_ESTIMABLE, 696 REFUSED_PREFLIGHT. La série à trou explicite n'est ni interpolée ni comprimée. Chaque valeur, unité, catégorie et statut est conservé séparément; une fenêtre refusée ne fournit pas de comparateur numérique à un modèle. C1/C4 mesures directes, C2/C3/C5/C6 familles historiques, C7 nul apparié et seuils, C8 support; C9/C10 candidats. Aucun moyennage inter-ancres. Dans les variantes prédictives, les masques d'indisponibilité sont explicitement adjoints aux colonnes numériques, sans faire d'une valeur imputée une mesure disponible.

## Prédiction avant l'événement programmé
CSD lag1/variance ; BASE ajoute statistiques de niveau, dispersion, quantiles, spectre, tendance, durées relatives, autocorrélations, incréments, moments d'ordre supérieur et dérive locale polynomiale. L'exemple de conditions variance / lag1_carré aide particulièrement à montrer la différence entre volatilité et autocorrélation signée. Budget passif identique. 49 variantes et 98 ajustements (LR et ExtraTrees) : CSD, BASE, +29, +signes entre temps et échelles, +cascade, 29 ajouts individuels, 15 sous-ensembles non vides des quatre familles historiques. Le choix famille/individu s'effectue uniquement sur CAL, normalisation sur DEV. Les C1/C4 sont déjà représentées dans BASE par des observables directes, non revendiquées comme ancrages physiques historiques. Les 15 sous-ensembles sont ceux de C2,C3,C5,C6, pas les 63 sous-ensembles des six axes. Le protocole ne sélectionne aucune règle en HELD.

Seuil par variante et apprenant choisi sur CAL à au plus 3 alarmes sur 54 slots nuls, au plus 3 groupes. Le test strict score>seuil ne réégalise jamais le risque en HELD ni TRANSFER. 54 slots nuls planifiés par split (18 groupes x 3 décisions), même nombre d'événements. Les décisions à fenêtre chevauchante ne sont pas indépendantes ; bootstrap apparié stratifié six mécanismes, 2 000 rééchantillonnages, alpha=.05/16 pour les quatre contrastes x deux modèles x deux critères. Porte : borne inférieure de gain de détection >0, borne supérieure de différence de taux de fausses alarmes ≤.02 dans les deux modèles. IC bootstrap indicatifs, seulement trois groupes par mécanisme : faible puissance et couverture non assurée.

| HELD | LR détection/18 | LR FA/54 | ET détection/18 | ET FA/54 |
|---|---:|---:|---:|---:|
| CSD | 2 |2|8|3|
| BASE |7|2|10|1|
| BASE+29 |11|2|11|1|
| BASE29+signes |7|1|11|3|
| CASCADE |4|1|13|6|

108/108 décisions HELD qualifiées. Sur BASE→BASE29, gain LR +.2222 avec IC [−.05556,.49314], ET +.05556 [0,.16667] ; les FA sont inchangées mais IC ΔFA LR [−.05556,.05556], ET [0,0]. Aucune porte conjointe. Brier binaire (somme des deux classes, 2(p−y)²) LR .45566→.43898, ET .37570→.37029. Pour ET, les détectés en plus ne donnent pratiquement aucun gain de délai moyen avec ratés imputés zéro (25.444→25.500 slots). Les signatures signées et CASCADE n'ont pas de gain conjoint. ET CASCADE détecte 13/18 mais six FA, plus que le budget nominal CAL. Les autres 44 variantes sont conservées dans aggregate.json (individuelles et familles), sans recherche de modèle vainqueur en HELD. Choix CAL : LR C2+C3+C5 (HELD 9/18, 2 FA), ET C2+C5+C6 (11/18, 3 FA). La combinaison préférée dépend donc aussi de l'apprenant.

| TRANSFER | LR détection/18 | LR FA/54 | ET détection/18 | ET FA/54 |
|---|---:|---:|---:|---:|
| CSD |2|1|8|6|
| BASE |9|6|12|10|
| BASE+29 |9|9|13|9|
| BASE29+signes |4|3|10|9|
| CASCADE |2|2|11|9|

Six alias cachés (une paire par mécanisme) reproduisent exactement l'observation événement dans le nul, quel que soit le mécanisme déclaré. Les probabilités et les alarmes de toutes variantes coïncident exactement dans ces paires : aucune transformation déterministe du même flux ne peut distinguer ces deux labels. L'acquisition complémentaire reste alors une question à part entière. Les cas de décimation et trou, avec paramètres/innovations différents, ne constituent pas un plan factoriel permettant d'isoler causalement l'effet de la cadence.

## Quand et pourquoi : diagnostic descriptif, pas une nouvelle porte
Les gains LR de BASE+29 apparaissent principalement dans le retour cubique (0→2/3) et Hénon-type (1→3/3), ainsi que le couplage retardé (1→2/3), tandis que phase verrouillée recule 3→2/3. ET gagne un groupe retour cubique ; ses autres mécanismes restent égaux. En volatilité, aucun des modèles primaires bruts ne détecte un groupe HELD au seuil calibré. Pourtant à l'échelle macro96 et à t223, la dispersion et lag1 des carrés augmentent dans les 3/3 groupes appariés ; c'est compatible avec le mécanisme conditionnel de variance, alors que la corrélation lag1 du signal signé reste proche de zéro. Ce n'est pas une preuve qu'aucun détecteur ne peut fonctionner : les seuils et le modèle global mélangent mécanismes. Ce diagnostic n'est pas réinjecté dans les scores.

Quelques **orientations appariées événement−nul à t223, macro96, HELD**, 3 groupes par mécanisme :

| Générateur | Higuchi UP/DOWN | Entropie permutée UP/DOWN | Levina–Bickel UP/DOWN | SpectralBeta UP/DOWN |
|---|---:|---:|---:|---:|
| Double-puits |3/0|2/1|2/1|1/2|
| Volatilité |0/3|1/2|3/0|1/2|
| Phase |3/0|3/0|3/0|3/0|
| Retour cubique |0/3|1/2|1/2|3/0|
| Couplage retardé |1/2|3/0|1/2|0/3|
| Hénon-type |0/0 (3 non résolus)|3/0|0/2 (1 indisponible)|0/3|

Ce tableau n'est pas un classement de performances : les champs ne mesurent pas tous la même grandeur, et le motif reflète aussi bruit/échantillonnage. La garde numérique de la carte de Hénon n'est pas activée sur les six trajectoires HELD, mais aucun exposant physique indépendant ne qualifie ici son régime : l'étiquette C6 ne doit donc pas être lue comme « chaos démontré ». Des oppositions géométriques peuvent être redondantes : les identités Hurst/DFA et SpectralDimensionBruteInfo/Beta sont contrôlées. Les paires opposées de signes temporels (t95→159 et t159→223) sont nombreuses sur les événements **14 552** et les nuls **13 845** HELD (comptages combinatoires, pas des groupes indépendants ni des confirmations). Les motifs de cascade de deux excursions successives d'un même champ au-delà des maxima absolus DEV des nuls, sans vraie famille, existent sur 11/18 événements et 5/18 nuls HELD, 8/18 et 5/18 TRANSFER. Les oppositions et cascades existent donc sans événement. L'atlas complet garde chaque champ, classe, contexte, fenêtre et direction et ne moyenne pas les ancres. Le seuil 32 ULP de description des signes numériques ne constitue pas une incertitude statistique.

## Intervention indépendante : retour cubique
Soit x' = −λx−βx³, x(0)=A>0, λ>0, β>0. Pour y=1/x², y'=2λy+2β. La solution donne un temps de demi-amplitude exact

    t_1/2 = log(1+3/(1+β A²/λ))/(2λ).

Le temps de retour **local** est 1/λ, mais le demi-retour d'une impulsion finie dépend aussi de β et A. Exemple mathématique exploratoire (choix des paramètres illustratif, pas une réserve ni une porte) : λ passe de .6 à .3 et β de .08 à 8. Le retour infinitésimal ralentit (1.667→3.333), mais le demi-retour à A=.01 augmente 1.15524→2.30716 tandis qu'à A=.75 il diminue 1.11046→.28642. L'effet se renverse en amplitude. 36 configurations de réponse, 182 vérifications, formule exacte comparée à solve_ivp ; pas d'intervention incorporée à la prédiction passive, aucun avantage gratuit de budget. Cette construction confirme une distinction mathématique dans un modèle déclaré, pas l'universalité de TLog. Il est impossible de réduire le ralentissement à une seule propriété indépendante de l'amplitude si la réponse est non linéaire.

Toutes les variantes primaires atteignent 3/54 alarmes CAL, conformément à la règle. TRANSFER 108/108 décisions qualifiées grâce au moins à une fenêtre valide, mais 24 fenêtres sont refusées (les 12 mondes avec trou explicite à t165, deux fenêtres longues lors de la dernière décision) ; le support partiel est conservé et aucune mesure de cette fenêtre n'est fournie aux modèles.

## Reproductibilité et décision
Audit indépendant : 99 265 assertions sur données régénérées, séparation des 72 groupes, 1 296 fenêtres/déduplication, statuts, identités algébriques, scores Brier, seuils CAL et bootstrap exacts, probabilités et alertes identiques pour les alias cachés. Les comparaisons individuelles et par sous-ensembles sont disponibles sans prétendre à une inférence multiplicité globale. Le test des 29 reste utile pour comprendre des signatures et construire des questions supplémentaires, mais ne justifie pas une nouvelle règle de régime, une pondération universelle, ni une modification du monolithe. Le prochain test devrait conditionner explicitement l'objectif sur le mécanisme de retour ou de transition, mesurer indépendamment une intervention quand c'est pertinent et comparer son coût de mesure au gain, à risque identique. 
Rejouer : `bash replay.sh /chemin/TLog_V3_6_5_Universel_Candidate.py /chemin/resultats`. Protocole, scripts gelés, agrégats publics, preuves synthétiques détaillées (trajectoires, batteries et probabilités) dans le ZIP privé. Aucun fichier de données externe ou individuel. 
Les sept fichiers de preuve ont été reproduits octet par octet dans le même environnement et à deux cœurs : trajectoires, batteries, apprentissages/probabilités, résumé de mesure, audit, atlas agrégé et contrôle de réponse. Ce contrôle informatique ne dépend d'aucun jeu réel.
