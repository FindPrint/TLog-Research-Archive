# TLog / UNIVERSAL_LOG — S54 : spécificité de C4 et géométrie des réponses

**26 décembre 2026 — TagPrint / FindPrint.** Rapport de recherche exploratoire non évalué par les pairs. Source figée S53 : commit `82615c6d7d1165506d5f6ad35ae3c7d84caaeba8`. Le monolithe universel V3.1.0 candidate est inchangé, de même que V3.0.1 et les deux textes théoriques.

## Verdict méthodologique

S53 avait montré un gain local de C4 dans F3 ExtraTrees, mais la question spécifique était de savoir si ce gain est lié à la structure théorique des classes ou à la représentation. S54 consomme de nouveaux groupes distincts et préqualifiés. Les modèles et seuils sont gelés avant les réserves ; les contrôles de stabilité par graines sur les mêmes groupes ne constituent pas de nouvelles réplications. Les expérimentations ne sont pas incorporées dans l'outil.

### 1. S54-A — falsifier la spécificité de C4

Quatre familles de développement (40 groupes), quatre nouvelles familles de validation (96 groupes). Chaque groupe est croisé entre manipulation latente/absente et instrumentale/absente, sous deux grilles de 128 observations aux mêmes extrémités physiques. Les quatre mondes et deux grilles ne sont pas des groupes indépendants. 1 360 observations uniques, 1 560 batteries (F3 et sous-panel natif), 1 348 modèles gelés, 921 024 probabilités évaluées. Sur F3 ExtraTrees :

|Configuration|Brier ↓|Erreurs/768|Faux positifs sans changement|Faux positifs instrument seuls|
|---|---:|---:|---:|---:|
|Statistiques simples|0,23918|316|5|116|
|C1–C3|0,23410|306|1|83|
|C1–C4|0,23618|311|3|122|
|C1–C4 + contrastes|0,24768|334|3|114|

Dans cette comparaison, les 28 champs numériques et leurs masques sont traités séparément de la catégorie SpectralRegime. Ajouter cette catégorie augmente Brier 0,23618→0,23680 et erreurs 311→317 ; aucune moyenne numérique de catégorie.

Gain de C4 = −0,002084 (IC95 % apparié [−0,004526 ; +0,000463], 41/96 groupes, Holm 1). Gain des contrastes = −0,01150 (IC95 % [−0,01577 ; −0,00761], 27/96 groupes). LR se dégrade également. Le rappel latent augmente après C4 (faux négatifs 222→186), mais le taux de faux positifs augmente, 84→125. À confiance 0,8, la C4 ne décide que 4/768 ; risque nul dans ce minuscule sous-ensemble, non une qualification. L'oracle optimiste de couverture à risque 10 % reste 66,02 %.

- 81/99 pseudo-classes de 7 champs distincts égalent ou dépassent C4 seule ; 78/99 égalent ou dépassent son gain marginal. Pour dix champs, 69/99 et 80/99. Les pseudo-classes sont appariées sur corrélation/disponibilité en DEV ; ce rang est descriptif et n'est pas une p-valeur de permutation.
- Sur 20 graines communes (même réserve), C4 favorable 2/20 ; contrastes 4/20. Aucun ne franchit le gain minimal préétabli.
- Sous-panel apparié 24 groupes : natif ET 0,23909→0,23766, 42→41 erreurs/96, bien en dessous du seuil d'adoption ; F3 ET 0,24091→0,24197, 40→45. Les deux voies ne sont pas des cibles métrologiques interchangeables.
- Atlas : 3 855 cellules champ/statut et 21 600 contrastes orientés agrégés. Sur régulier F3, SpectralBeta change médianement de +0,0751 (latent) contre +2,2336 (instrument). MaxLyapunov +0,00218 contre +0,03343. Ces signatures répondent fortement à une manipulation instrumentale construite, pas exclusivement à la physique.
- Hurst/DFA et dérivés spectraux : dépendances exactes sur les comparaisons disponibles. Le modèle à redondances supprimées n'est pas meilleur que l'ensemble brut. Référence 4 non convertie en vérité.
- Portes principales : **1/12 C4, 1/8 contrastes, aucune adoption.**

Rejeu complet 20/20 fichiers identiques ; 120 684 assertions indépendantes, 14 658 scores stratifiés. L'audit arithmétique racine et l'audit indépendant du volet ont relu les prédictions et concordent avec les scores (max 5,55e−17 pour le Brier racine). S54 réfute la généralisation de l'effet local observé dans S53-A, sans établir l'inutilité de tout témoin C4 pour tout problème.

### 2. S54-B — mesure complémentaire, contexte, seuils et observabilité

Banc d'acquisition 384 groupes DEV et 768 HELD (3 072 décisions). Les paires observationnellement identiques obligent une erreur pour une cible binaire différente à information identique. À budget égal :

|Politique|Ridge/logistique, erreurs|ExtraTrees, erreurs|
|---|---:|---:|
|Relecture redondante R|1536|1536|
|Complément P|1313|1287|
|Fixe gelée I|1318|1292|
|Sélection adaptative|1329|1280|

L'ET complémentaire réduit le Brier de 0,25 à 0,2430, gain absolu 0,00699 (IC95 % [0,00257 ; 0,01116]), inférieur à l'effet minimal 0,02. Les performances ne se transfèrent pas uniformément. La sélection adaptative ne passe aucun critère opérationnel. Avec un oracle rétrospectif de sélection par paire, la couverture maximale à risque 10 % reste 72,27 % (LR) et 74,25 % (ET) : inférieure à 75 % même en tri idéal de ces prédictions. Cette borne empirique ne réfute pas une future acquisition réellement informative.

Sous-panel F3 réservé 96 groupes, 384 décisions : ET complément P simple 0,24354, 154 erreurs ; +C4/statut 0,24340, 159 ; +29 0,24776, 164 ; +contrastes 0,24662, 165. Le gain C4/status 0,00014 a un IC95 % [−0,00343 ; +0,00355]. Aucun gain propre validé. 3 840 batteries F3 au total. Loupe PRE/AROUND/POST : 270 144 orientations et 203 136 résumés supportés, 3 164 768 cellules groupe-contraste corrélées, pas autant d'observations indépendantes.

Banc relationnel binaire indépendant : 1 536 groupes réservés, 192 par structure. Dans 192 tableaux construits observationnellement identiques (confondeur/médiateur), 191/192 rejets bruts deviennent 6/192 avec contexte vrai, 177/192 si contexte bruité. Conditionner sur un collider crée 192/192 associations malgré un effet causal nul ; les interventions simulées distinguent mieux les mécanismes mais les bornes de fausses alertes restent insuffisantes (confondeur 11/192, collider 10/192). En contexte rare, seulement 24/192 groupes supportés. Le contrôle de qualité du contexte doit précéder son interprétation. Aucun nouveau régime physique ni causalité universelle.

Rejeu complet 147/147 fichiers exacts entre deux processus et série ; restauration des onze shards et réaudit sous Python -O conformes. L'audit indépendant reclasse 11 008 identités d'alias, 61 440 prédictions simples et 12 288 prédictions F3, 6 922 tests exacts par combinatoire et 1 910 refus qualifiés (écart p maximal 7,97e−16).

### 3. S54-C — validation réelle indépendante WISDM

Source primaire Weiss (2019), UCI 507, [DOI 10.24432/C5HK59](https://doi.org/10.24432/C5HK59), CC BY 4.0. 51 participants, 26 DEV et 25 HELD par identifiant de groupe. La cible est l'activité assignée par le protocole (marche/escaliers), non un diagnostic, une biométrie, une vérité de phase physique ou une référence instrumentale indépendante. Montre et téléphone proviennent des mêmes personnes : test de transport entre instruments, pas deux réplications humaines. La qualification de continuité et cadence conserve 92/100 fenêtres montre et 46/100 téléphone. 23/25 personnes montre ont les deux activités et 92 fenêtres scorable ; téléphone 11/25 et 44 fenêtres scorable. Les absences font partie du bilan.

Principal F3 montre, ExtraTrees à cinq graines communes :

|Configuration|Brier ↓|Erreurs|
|---|---:|---:|
|Statistiques simples|0,091059|8|
|Simple + C4 distincte (7 champs)|0,061081|5|
|Simple + MaxLyapunov F3 seul (secondaire)|0,059459|5|
|Simple + C1–C3|0,086173|7|
|Précédent + C4 numérique|0,065001|5|
|Simple + 29 champs|0,064353|5|
|Précédent + contrastes|0,060891|6|

- Gain de C4 distincte 0,029978, soit 32,92 %, IC95 % [0,017573 ; 0,042900], 19/23 personnes améliorées ; faux positifs 3→2. Couverture à confiance ≥0,9 : 16→40/100 tentatives. Zéro erreur parmi 40 décisions n'est pas une garantie de risque nul.
- Ajout de C4 numérique à C1–C3 + simple : 0,021172, IC95 % [0,010680 ; 0,032428].
- Masques seuls 0,092159 : l'effet local n'est pas expliqué par les seules absences. Cependant 7/99 pseudo-classes DEV appariées égalent/battent C4 distinctive. Le protocole exige moins de cinq. **5/6 critères, spécificité échouée, aucune adoption.**
- Ajout des contrastes à 29 : meilleur Brier mais erreurs 5→6 et fausses alertes 1→2. Le compromis S53-A existe ici aussi, sans faveur confirmée.
- L'effet directionnel C4 est retrouvé sur les huit combinaison voie/instrument/modèle, mais montre native ET 0,091059→0,089361 (IC inclut zéro, 68/99 pseudo-classe). Le modèle LR F3 téléphone passe de 0,063017 à 0,017172, sur seulement 11 groupes complets et une couverture brute de 46 %. L'outil ne peut pas rendre valides les observations que le capteur ne livre pas.

Lecture post-HELD descriptive des scores déjà gelés, sans refit : les 7/7 pseudo-classes égalant ou dépassant C4 rep contiennent MaxLyapunov alors que seulement 26/99 des pseudo-classes DEV appariées le contiennent. Cela suggère que l’effet tient davantage à un témoin individuel qu’à la classe entière ; ce n’est pas un nouveau test indépendant. Une ablation secondaire prévue, non corrigée pour multiplicité, localise l’effet dans un témoin : MaxLyapunov F3 seul ajouté au baseline, gain Brier 0,031600 (IC95 % [0,019612 ; 0,043738], 20/23 améliorées), supérieur à C4 distincte entière. Son retrait coûte 0,026412 (IC [0,013645 ; 0,040584]). Les autres ajouts/retraits C4 ont IC incluant zéro sur ce banc. Avec LR montre F3, gain de l’ajout 0,024182 (IC [0,011462 ; 0,038236]), perte au retrait 0,028635 (IC [0,014414 ; 0,045352]). Le témoin isolé n’est toutefois pas confirmé sur téléphone F3 ni sur montre native. Ce proxy sur accélération peut capter la structure du mouvement ou le support ; il ne prouve ni un exposant dynamique intrinsèque ni le chaos. Le code F3 utilise ici m=5, tau=2, horizon de 12 échantillons et une recherche exhaustive de voisins ; le natif utilise un plongement adaptatif, un horizon 15 et une sélection différente de voisins. Il faut isoler ces paramètres à durée physique égale sur une source nouvelle, avec contrôles cadence, spectre, récurrence et prédicteurs de croissance locale des distances.

La source WISDM est nouvelle dans le registre consulté et les groupes sont réservés au sein de cette source ; il est impossible de démontrer l'absence absolue de recouvrement avec des études tierces. 590 batteries originales et 590 au rejeu exact (295 fenêtres éligibles × deux voies), 408 tentatives originales avec refus. Le refit indépendant des 3 024 ajustements retrouve les 68 544 probabilités HELD à l’octet près. Les six fichiers de comparaison scientifique et l’audit de 12 026 assertions sont identiques. En revanche, seuls 1/4 des flux pickle décomprimés retrouvent leurs empreintes historiques ; les trois autres objets binaires ne sont pas identiques, cause exacte non confirmée. Un simple rechargement/réencodage des quatre objets de modèles, sans réentraînement, change 4/4 empreintes ; la sérialisation n’est pas canonique dans cet environnement. Cela n’invalide pas l’identité des prédictions, mais limite la reproductibilité binaire des modèles. Les cinq conteneurs historiques (quatre gels finaux et conteneur de transport initial) sont restaurés à l’octet près depuis neuf fragments privés, sans charger pickle ; le transfert externe de cette sauvegarde attend autorisation ; ils ne seront pas publiés. Tous les résultats publics sont agrégés par personne ; aucun identifiant, signal individuel ou modèle sérialisé n'est proposé en publication. Les preuves dérivées et empreintes nécessaires au rejeu sont séparées dans la sauvegarde privée. Les archives de modèles sérialisés ne doivent être chargées qu’après vérification de provenance, intégrité et confiance dans le code. La référence à la source originale permet aux lecteurs autorisés de régénérer les données. Cette réussite locale sur une tâche d'activité standard est une utilité de représentation potentielle, pas une propriété universelle de la théorie.

### 4. S54-D — Ising fini, taille et forme de l'équation

96 conditions physiques distinctes (48 classiques, 48 quantiques), deux oracles indépendants pour chaque domaine, 1 440 vues F3 chronologiques, 672 modèles gelés, 362 880 prédictions et 1 024 tableaux de score. Le banc classique utilise un anneau de spins 1D et une initialisation d'équilibre exacte ; le quantique utilise l'évolution unitaire exacte numérique après quench, avec bruit de lecture analogue simulé. Une série de valeurs d'attente temporelles n'est pas une série de tirs quantiques indépendants. Erreurs max oracle : susceptibilité 1,91e−14, écart spectral complet 1,42e−14.

Transfert simultané vers n et w nouveaux, groupes physiques réservés :

|Domaine et modèle|MAE P+d|+T_log(4) ↓|Gain relatif|
|---|---:|---:|---:|
|Classique Ridge|1,542914|1,519334|1,53 %|
|Classique ExtraTrees|0,530507|0,525793|0,89 %|
|Quantique Ridge|0,585233|0,585152|0,014 %|
|Quantique ExtraTrees|0,254387|0,253175|0,48 %|

Tous les IC du gain incluent zéro. Critère minimal 10 % + borne positive + absence de dégradation vs physique seule, pour chaque strate. **0/12 portes.** Les autres références et formes de taille ne démontrent pas une spécificité du logarithme ni de 4. Puisque T_r=(d-r)ln(n)=d ln(n)-r ln(n), à disponibilité égale et si ln(n) est déjà un prédicteur, les colonnes de référence 2 et 4 apportent le même espace linéaire. La différence de performance d'un modèle régularisé ou à arbres peut résulter de sa représentation et de sa pénalisation. Rang 2 de [ln n,T4,T2,d ln n] dans les deux domaines, résidu max 3,55e−15. Ce n'est pas une preuve en faveur d'une référence physique.

- Aux mêmes Hamiltoniens et w constant, n64→1024 change le signe de T_log dans 37/108 comparaisons classiques et 16/108 quantiques ; w4→16, n constant, 72/180 et 32/180. Le nombre de mesures et leur durée ne sont pas la taille physique N. Le n_eff heuristique à w=8 varie beaucoup moins (médiane classique 12,46→13,01 ; quantique 18,71→19,14).
- Tirs IID permutés : moments physiques invariants au bruit numérique ≤4,44e−16 ; 2 signes changent sur 15 paires classiques qualifiées. Aucune des 18 paires quantiques n'a d qualifié sur les deux permutations ; **ce n'est pas une preuve d'invariance**. 353/398 champs numériques classiques et 295/347 quantiques changent dans ce panneau. Ces observations n'ont pas de chronologie physique intrinsèque.
- C4 seule, secondaire : quantique Ridge P 0,586169→0,562308 (+4,07 % ; IC gain [0,00902 ; 0,03781]); ExtraTrees 0,254974→0,254151 (+0,32 %, IC incluant zéro). Classique Ridge C4 seule se dégrade. Ne pas adopter à partir d'un seul effet local secondaire.
- Audit racine des 1 080 vues réservées, identité T4 et cible physique constante exactes ; lecture de 362 880 prédictions, 1 024 scores, écart moyen max 8,88e−16. L'audit indépendant du volet vérifie également les oracles, supports et identités de C4.

Rejeu intégral un processus contre deux : 121/121 fichiers identiques ; audit indépendant reproduit. Aucune nouvelle phase ni loi universelle démontrée.

### 5. S54-E — portabilité

Le workflow historique strict S45 demeure inchangé. Deux répétitions de chacun des profils historique et portable sur Intel Xeon 8573C : quatre rejeux complets, 24/24 empreintes exactes, 22/22 gardes logicielles et 7/7 contrôles structurels du YAML candidat. Entre profils : 686 valeurs helpers diffèrent à l'arrondi (max 1,1413e−13), rangs exacts, 656 flottants de la trajectoire diffèrent au plus de 1,4211e−14. Le profil portable n'est pas une nouvelle mesure physique. Les archives historique S52, 219 fichiers et 17 065 entrées vérifiées. Les trois preuves AMD historiques n'ont pas la trajectoire. Un test local d'AMD refuse correctement Intel avant exécution du moteur. La qualification sur un hôte AMD attesté demeure **bloquée** ; aucun nouveau test AMD réalisé. Le workflow candidat manuel est livré comme code non installé et ne remplace pas le workflow historique. Toute installation/exécution doit être qualifiée et autorisée séparément.

## Vérification logicielle, intégrité et interprétation

101/101 autotests V3.1.0 réussis (49 natifs, 26 rapides, 9 F3 et 17 extensions). Empreintes inchangées : V3.1.0 `d147db35c3ae44609d1c4682f2b4e6dade9c9ac4eb30ce4386dd6f1b9473369f` ; V3.0.1 `b7b772cbad8f68dec6f6cea23a675117759b92fedacded211bfd1636ae209e2c`. Les deux textes d'origine conservent leurs empreintes documentées. Un avertissement de cache Matplotlib sans impact sur les tests a été expurgé des chemins locaux dans le log public (original privé). Les scores de S53-A ont été relus sans réentraînement (223 744 probabilités, 3 496 scores, 2 000 modèles posthoc, max erreur Brier 5,55e−17). Cela n'est pas un examen externe. La sauvegarde historique S53 a été restaurée à l'octet près, 22 389 empreintes et CRC, avant ajout des nouvelles pièces.

La séparation conceptuelle est essentielle : les contrastes déterministes de champs X, sous calibration gelée D, ne peuvent ajouter d'information conditionnelle à X,D ; ils peuvent toutefois modifier l'apprentissage, la robustesse ou l'interprétabilité. Une mesure indépendante, qualifiée et appariée peut lever une ambiguïté que les transformations seules ne lèvent pas. Les résultats négatifs ne sont pas supprimés et n'autorisent aucune modification de seuil après coup.

## Suite recommandée (non exécutée)

Ne pas changer le seuil théorique ou créer C5/C6 pour compenser les échecs. Le prochain test devrait partir d'une propriété falsifiable plus étroite : **une mesure de qualification peut-elle déterminer qu'une observation a changé alors que le système n'a pas changé, puis choisir une mesure indépendante qui résout une ambiguïté ?** Les témoins C4 réactifs à l'instrument sont des candidats témoins, pas des détecteurs physiques. Utiliser une intervention ou seconde mesure calibrée, mesurer la qualité avant le choix (éventuellement sous fraction du même budget), comparer aux règles simples et aux regroupements sans classe, vérifier les limites de risque et couverture avant de tenter l'abstention. Sur le banc B, la qualité gouvernant les capteurs est indépendante de A et n'est pas connue au choix ; son échec ne généralise pas à un dispositif où cette qualité est mesurable. Une seconde piste étroite est la réplication de MaxLyapunov F3 seul sur une nouvelle source, avec comparateurs de cadence, spectre et prédictibilité, ablations et variation de m/tau. Le rapprochement du contexte et de la qualité métrologique est donc une proposition, non un résultat démontré. Aucune V3.2 opérationnelle n'est justifiée à ce stade. Conserver l'équation originale et l'outil V3.1.0 candidat, distinctement de la recherche.
