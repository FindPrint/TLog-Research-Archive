# TLog F25–S56 — réponse multiscalaire, métrologie et falsification
26 décembre 2026. Recherche exploratoire, non évaluée par les pairs.

## Décision scientifique

**Aucune nouvelle classe physique, phase ou loi universelle n'est démontrée. Aucun détecteur n'est promu dans le monolithe.**

La question de S56 était de vérifier si la croissance locale de voisins (MaxLyapunov F3), encourageante à court horizon lors de S55, se comporte comme une information physique transférable ou une représentation dépendante de l'observation. Les résultats distinguent trois niveaux :

1. **Qualité du logiciel :** les 107 tests de la candidate universelle V3.2.0 sont rejoués intégralement avec succès. L'outil avance sur les contrats de mesure, non par accumulation de nouvelles versions ou d'interprétations de régime. Les deux textes et les 29 champs sont préservés.
2. **Utilité de représentation :** les descripteurs, particulièrement la croissance locale, peuvent améliorer certains modèles à certains horizons. Une bonne discrimination de deux étiquettes, un signe stable ou un gain de Brier ne prouvent ni un exposant physique, ni une nouvelle information conditionnelle, ni le seuil universel 4.
3. **Information complémentaire :** ajouter un flux qui mesure réellement une propriété différente du système peut apporter davantage d'information que réencoder le même flux. Le résultat dépend des coûts, du modèle, de la synchronisation, des hypothèses sur les erreurs de capteurs et du support. Les tâches B, D et E ne sont pas des répliques interchangeables : B est un test d'activité sur données observées, D est un banc simulé à budget égal, E inclut un oracle énergétique post-hoc à coût différent.

Nous conserverons une seule candidate universelle autonome à côté de la référence gelée. Les modèles, recherches, protocoles et résultats de S56 sont séparés du fichier Python. Le dépôt public contient une sélection de preuves auditables; la copie privée distincte contient les dérivés individuels autorisés, pas de rediffusion de données brutes. Les sources et les licences propres sont référencées.

## Résultats et reproductibilité
Les six volets A–F disposent de protocoles, graines, sources, sorties, rapports et contrôles. Les vues appariées, fenêtres, tailles et duplications ne doivent pas être comptées comme groupes indépendants. Les rejeux complets ou ciblés, amendements et contrôles non exécutés sont identifiés dans chaque dossier. Les résultats négatifs sont conservés; un test absent n'est jamais un succès. Les métriques de tâches distinctes ne sont pas regroupées en un score d'adoption global.

- Candidate V3.2.0-S55A : [monolithe](TLog_V3_2_0_Universel_Candidate_S55A.py) · [guide](GUIDE_V3_2_0_FR.md).
- Référence V3.1.0 : [monolithe historique gelé](TLog_V3_1_0_Universel_Candidate.py).
- Théorie originale inchangée : [TLog](TLog_Theorie_Originale.txt) et [V2.4](TLog_Theorie_V24.txt).
- [Rapport S55-R1](README_S55.md), [audit public de V4.4.2](README_AUDIT_V442_FR.md).

## A — Métrologie et état de l'outil

- V3.2.0 candidate : SHA-256 eb8ed3c75e3b2fece07d8496664777f43e527691641a96f63d765aed28b97bbf. V3.1.0 gelée : d147db35c3ae44609d1c4682f2b4e6dade9c9ac4eb30ce4386dd6f1b9473369f. Les deux sources sont inchangées; 17 sections et deux textes théoriques qualifiés sur la candidate.
- **Nouvelle exécution intégrale 107/107, code retour 0**. Cette preuve est nouvelle: le R1 précédent avait restauré les résultats historiques 65/65 mais n'avait pas achevé le nouveau rejeu de toute la suite.
- 72 groupes ×39 vues = 2 808; 14 976 assertions indépendantes; 73/73 sorties JSON du deuxième rejeu identiques. Parité native et F3 séparément 24/24 entre versions; permutation des nuages non ordonnés S55 72/72 exacte.
- Faux raccourci réfuté: sur l'OU à contraction vraie −2/s, les médianes de croissance locale appariées à support physique comparable valent +2,055, +1,939 et +2,051/s à trois cadences. Sur IID aucun taux physique n'est défini; les pentes sont positives 12/12 sur chacun des deux moteurs. L'AR(.85) contracte à innovation partagée mais produit aussi des pentes positives (12/12 natif et 11/12 F3). Sur la logistique, l'horizon et le plongement peuvent même changer radicalement le résultat.
- Le nombre de paires effectivement suivies diffère du nombre brut: sur harmonique le natif retient 50 paires sur 350 sélectionnées (300 sous seuil), F3 en retient 160 sur 240. Les suivis retenus restent constants ici et aucune preuve de biais de composition variable n'est établie; le code permet toutefois que le support varie à chaque pas.
- Contrat API: max_lyapunov direct produit une pente sur certaines séries quasi constantes que la batterie et le CLI refusent. Ce n'est pas une défaillance de la garde du pipeline. Prototype externe testé sur 15 cas: 4 valeurs ordinaires exactement préservées et 11 refus explicites. Nous recommandons une future API qualifiée et un libellé de pente locale, provenance du pas et supports explicites; aucune correction intégrée ici.
- n brut, N physique, fenêtre, cadence et temps de plongement distincts. n modifie mécaniquement l'amplitude de T_log à d fixé. Ces témoins ne confirment pas le seuil 4 ou la forme logarithmique.

## B — Réserve réelle HAR70+ : 0/8 critères primaires

Source officielle [HAR70+ (UCI 780)](https://archive.ics.uci.edu/dataset/780/har70), [DOI 10.24432/C5CW3D](https://doi.org/10.24432/C5CW3D), CC BY 4.0, Logacjov et Ustad (2023), archive source SHA 5db89b85c1a4f494f51fcc6661eb2ad41dd7efbc4799c776e794c56fb439e5c3. 18 personnes, 6 DEV/12 HELD; 48 fenêtres DEV, 94/96 réservées qualifiées. Le registre et la recherche lexicale sur 166 ZIP publics (19 075 noms, 16 820 textes, 4 grandes pièces numériques exclues) n'ont pas trouvé le nom ou DOI de cette source. Cela n'établit pas l'absence d'usage dans les archives privées ou l'absence de recouvrement individuel. Cible marche vs station debout (annotations vidéo), différente de S55 marche/escaliers : test de transfert, non réplication à tâche identique ni diagnostic clinique.

Protocole gelé après faisabilité label-only, avant caractéristiques/évaluation; refus strict initial sur timestamps arrondis à la milliseconde, amendement explicite ±1 ms avant les calculs utiles/HELD. Premier lancement HELD interrompu au démarrage sans résultat; le CRC source et labels avaient été consultés, pas une preuve de source entièrement aveugle. Conservation des refus et des deux scripts. Extraction principale et étape accélérée produisent exactement les champs partagés des 144 tentatives. 568 batteries, 386 modèles (graine principale), 36 284 probabilités réservées; 386/386 Brier recalculés exactement, 52/52 agrégats primaires exacts, 8 236 comparaisons de champs entre versions exactes. Les données individuelles sous-jacentes ne sont pas republiées.

MaxLyapunov F3 à horizon .24 s : LR base .016872→.011987 (2→0 erreurs, gain .004885, IC95 [−.000461,.010971], Holm .552); malgré 20/20 graines favorables, le gain n'atteint pas le seuil absolu préétabli. ET .011076→.010890, amélioration insuffisante; BG+LY ET se dégrade .010028→.013053. Horizon .60 s et transfert de cadence non confirmés. Le comparateur simple est déjà proche du plafond de classification sur cette tâche binaire.

Résultats exploratoires 29 champs : F3 LR .016872→.005829 (IC gain [.000342,.021715]), **retirer MaxLyapunov conserve le score .005828**. ET .011076→.008481, intervalle croise zéro. Native LR .007885 mais C4 et Lyapunov seuls peuvent détériorer le score. Pseudo-groupes concurrents égalent/dépassent la C4 F3 : LR 33/49 contenant LY et19/50 sans LY; ET 44/49 et41/50. Pas de spécificité confirmée des classes ni nouvelle information indépendante.

Comparaison secondaire à même nombre nominal de mesures scalaires (dos seul 256 vs dos + cuisse 128+128 après antialias) : Brier LR .016872→.000248 et ET .011076→.002773, 0 erreur pour les deux, IC de gain positifs. Il s'agit d'un masquage/rééchantillonnage rétrospectif d'une acquisition existante, pas d'un essai de coût analogique. L'amélioration est locale mais plus cohérente que l'ajout du seul estimateur.

Calibration/abstention évaluées aux seuils fixes et par scores; la calibration Platt facultative n'a pas été effectuée (six groupes DEV). Pas de seconde extraction intégrale des 568 batteries dans un autre environnement: seules la parité inter-versions, les étapes primaire/full communes et le recomptage indépendant des scores sont validés. Limites explicites, aucun effet de portabilité universel revendiqué.

## C — Crossover dynamique/instrument sur familles synthétiques indépendantes

48 groupes DEV (4 familles), 80 groupes HELD (5 nouvelles familles, 16 chacun), cinq vues par groupe (préfixe commun, même loi, instrument, dynamique, les deux) : 640 vues et 1 280 batteries native/F3. Quatre voies modèle/cible séparant changement de dynamique et changement instrumental; 144 modèles principaux +396 pseudo-classes Ridge, soit 540 ajustements. 46 080 probabilités principales conservées (172 800 calculées en incluant les pseudo-classes, dont les scores agrégés sont conservés). Protocole, graines et sources pré-gelés, transformations et modèles appris DEV uniquement, allégements exploratoires explicités. Une erreur de clé pseudo_seed au premier lancement avant ajustement/prédiction a été corrigée vers la graine 560777 déjà gelée; script original et traceback conservés, aucun critère changé.

Pour le **changement de dynamique** sur les familles HELD :

| Modèle F3 | Brier simple ↓ | Simple + MaxLyapunov | Gain absolu IC95 |
|---|---:|---:|---|
| RidgeLogit | .26685 | .19067 | .07619 [.05279,.09894] |
| ExtraTrees | .22409 | .19635 | .02774 [.02052,.03443] |

Gains locaux intéressants à confirmer (84 vs 113 erreurs Ridge; 111 vs114 ET). Mais le natif ne transfère pas avec Ridge (.26685→.26819). Ajouter LY à 28 autres champs F3 améliore Ridge (.28759→.26065) et détériore ET (.22686→.23290) ; C4 primitive n'améliore pas significativement les deux. 35/99 pseudo-classes F3 et 53/99 natives égalent ou dépassent la classe C4. Les quatre ensembles de critères primaires globaux échouent. F3 Ridge C123+C4 à confiance .9 : couverture 76,88%, risque 29,68%; ET environ 0,63% couvert seulement. Les faux positifs selon les familles instrumentales sont conservés.

**Contrôle mathématique du signe.** Dans le monde dynamique propre, accord de signe F3 32/32 valeurs estimables, mais les 32 exposants vrais disponibles sont tous positifs; les 16 non positifs (pitchfork) sont non estimables dans les quatre méthodes. Un prédicteur trivial toujours positif aurait obtenu le même accord sur le sous-ensemble retenu. MAE F3 .2462, Spearman −.719; proxy à horizon physique court Spearman −.805, long −.900. Aucun exposant maximal vrai imputé aux processus AR ou aux ondes. L'accord de signe sur des cas sélectionnés ne valide donc pas une estimation quantitative ou une discrimination des régimes.

Les contrastes améliorent certains duels secondaires (natif ET et F3 changement dynamique) mais ne garantissent pas la spécificité C4. L'ajout isolé de T4 historique détériore les quatre duels de changement dynamique par rapport au modèle des 29 champs et des paramètres de support; certaines variantes de taille/référence sont utiles pour reconnaître le changement instrumental et la grille complétée peut parfois améliorer ET. Ne pas confondre ce gain de représentation avec confirmation de 4 ou du logarithme.

Les 18/18 appels exploratoires F1/F2 sur sous-ensemble ont finalement terminé; 9 nuls prévus, résolution minimale p=0,1, donc insuffisance pour une décision à .05. Aucun verdict de régime validé par ces sorties. Audit secondaire des avertissements de conditionnement D2 : 180/180 valeurs de pente/état reproduites exactement, 6 vues avec 6 457 RankWarning locaux; aucun plateau retenu ne recouvre un m averti dans cet échantillon stratifié. La quantité d'avertissements ne correspond pas au nombre d'estimateurs défectueux. Les métadonnées actuelles ne publient pas toujours la composition/résolution réelle du plateau; ne pas transformer la présence d'un avertissement en preuve qu'une pente finale est biaisée. Les logs et limites sont préservés; aucun nouveau monolithe.

Audit final : 49 696 contrôles indépendants, 9/9 groupes recalculés exactement, 20/20 modèles rejoués (6 400 probabilités exactes), 18/18 F1/F2 terminés dans le budget supplémentaire. 64 alias observationnels exacts indiscernables avec le premier capteur, 64 séparés dans le cas idéal par une mesure indépendante calibrée. Les variantes alternatives de T_log isolées détériorent également les quatre comparaisons de dynamique; la grille 29+T améliore les quatre comparaisons instrumentales au Brier, révélant un potentiel de représentation de l'instrument plutôt que validation d'un seuil physique.

## D — Acquisition complémentaire, risque et support propre de chaque flux

384 groupes synthétiques indépendants, 192 groupes HELD (384 mondes de décision), 2 345 batteries uniques; 3 072 vues, 331 776 points dont duplications. 56 modèles gelés; 17 448 vérifications indépendantes, 72/72 parités, régénération ciblée de 72 mondes, scores principaux/addendum rejoués exactement. 3/10 portes, aucune adoption générale.

| Variante | LR, Brier ↓ | ExtraTrees, Brier ↓ |
|---|---:|---:|
| Redondant simple | .17745 | .16466 |
| Complémentaire simple | .18345 | .11736 |
| Complémentaire + 29 champs | .23035 | .11786 |

L'acquisition complémentaire ET réduit 77→62 erreurs, gain Brier absolu .04729 (IC95 [.03186,.06371]); nouveau budget .05627 [.03253,.08127]. LR ne transfère pas. C4 et MaxLyapunov seuls restent sans gain confirmé. Une interaction élémentaire signée entre mesures améliore LR complémentaire (.18345→.13367). Le gain n'a donc pas besoin d'un formalisme TLog spécifique dans ce banc.

ET +29 au seuil CAL gelé obtient 298/384 acceptations, risque 27/298=9,06% et couverture 77,60%; IC risque [6,15%,12,29%] et IC couverture [72,92%,82,55%]. Le critère ponctuel passe, sans garantie de risque ≤10% ; défaillance réelle du capteur 6/37 erreurs parmi les acceptées. Sur 64 mondes alias, 32 erreurs inévitables malgré toutes les mesures disponibles. Avec support propre hors horizon commun, le comparateur ET interactif passe de 4 à 15 erreurs/64 et de .05860 à .17607 Brier sous troncature; le coût payé est identique mais les points retenus diminuent, donc ce n'est pas un duel à nombre de points retenus égal. Ne pas supprimer l'information hors intersection sans justification.

## E — Ising : temps de calcul physique vs échantillonnage

80 groupes physiques indépendants simulés (16 DEV/24 HELD par domaine), 720 vues appariées; 960 batteries F3 +80 sur les contrôles d'ordre IID. 3 128 contrôles, 17/17 fichiers reproduits (16 groupes stratifiés et refit complet, pas nouveau rejeu des 80 groupes). Classique Gibbs exact et contrôles de balance détaillée 40/40; ESS pré médian 45/512, chaînes dépendantes, sweeps ≠ secondes. Quantique évolution unitaire sous Hamiltoniens nouveaux et spectre dense complet; aucun secteur privilégié, audit indépendant gap max écart 1,05e−13 et susceptibilité 1,33e−15. Ces labels distinguent le changement du paramètre T/H de l'artefact, pas des phases nouvelles.

| Modèle | Brier base P | P+MaxLyapunov | Gain relatif |
|---|---:|---:|---:|
| Classique LR | .11418 | .11038 | 3,33% |
| Classique ET | .11345 | .11343 | 0,02% |
| Quantique LR | .22523 | .20380 | 9,51% |
| Quantique ET | .16051 | .15351 | 4,36% |

Un seul duel sur quatre satisfait tous les critères joints (quantique LR). Le quantique ordonné donne une piste secondaire de représentation: base P +29 champs ET .09676, puis +contrastes .08808 (2/72 erreurs vs 15 pour P). Le gain absolu propre aux contrastes ET .008678 [.004534,.012898]; LR intervalle croise zéro. C4 sans Lyapunov ET .09028 fait mieux que C4 complet .09806. Le gain de T_log ajouté à d n'est confirmé dans aucun des quatre duels et ne prouve ni 4 ni ln(n).

Comparaison post-hoc explicite, à coût différent : énergie exacte mesurée dans H0 fixe sur les mêmes états (sans fournir H1 ou le label) obtient Brier ET .01632 et **0/72 erreurs** dans le quantique; c'est un oracle de flux complémentaire favorable, pas un gain de TLog ni une performance instrumentale réaliste. Les comparateurs de Binder/variance empirique même flux sont distincts.

Sur les 24 vues réservées de tirs IID réordonnés, 557/657 valeurs F3 comparables changent et les 24 MaxLyapunov changent malgré des états/observables physiques préservés. Les tirs IID ne sont pas une trajectoire physique; ne pas leur attribuer de taux temporel ni de rupture. Aucune nouvelle classe ou phase.

## F — Croissance locale et contraction : témoin analytique

Dans un processus OU stable de taux κ, variance unité et corrélation r entre innovations, deux observations initialement séparées par δ satisfont

E[D(t)^2] = exp(-2κt)δ² + 2(1-r)(1-exp(-2κt)).

L'exposant tangent conditionnel à même innovation vaut −κ; pourtant la distance quadratique moyenne croît si δ² < 2(1-r). Sur 2 160 000 trajectoires (108 cellules de paramètres/cadence, trois horizons appariés), 108/108 témoins bruit partagé et 216/216 bruit partiellement indépendant satisfont les identités; écart MC max 2,862 erreurs-types. 180/216 pentes RMS sont exactement positives et 36 neutres; la simulation donne 201 positives dont 21 neutres théoriques (erreur de signe MC, pas une découverte). Rejeu complet exact et 1 629 assertions indépendantes au moins. Les quatre décompositions OU en composantes latente et instrumentale sont indiscernables sur la première observation; un second capteur convenablement calibré estime la fraction partagée dans ce modèle fermé. Il ne suffit pas de compter les capteurs si leurs erreurs restent dépendantes.

Ce témoin concerne une statistique RMS et non l'implémentation F3 complète; il clarifie pourquoi une pente de voisinage positive ne suffit pas pour conclure au chaos. La littérature antérieure (Rosenstein, Kantz, Theiler, Aurell et al., mesures de marche à durée finie) est documentée dans une note primaire distincte, sans prétention de nouveauté du phénomène.

## Bilan pour la suite

I. Ne pas déclarer de cinquième classe, de détecteur de chaos ou de transition universelle. La séparation saturation/criticité/divergence/nul reste l'hypothèse théorique enseignée par le projet, non une vérité d'assignation automatique. Éviter d'utiliser l'équation ou les signatures seules pour interpréter un régime sans vérité indépendante.

II. Priorité technique possible: qualificateur de croissance locale (résolution, ordre, provenance du pas, support individuel des paires et pente, intervalle de suivi, stratégie de nul); distinguer fonction primitive et API publique. Préserver la parité des 29 champs et donner un statut explicite plutôt que borner artificiellement les résultats. Étudier indépendamment la qualification des plateaux D2 et les avertissements numériques. Une nouvelle version ne serait justifiée que par des correctifs effectivement validés; aucun changement de version dans S56.

III. Priorité scientifique: choisir une mesure complémentaire sur un mécanisme dont la vérité et le coût d'observation sont explicitement définis. Contrôler redondance exacte, erreur commune, durée propre, interaction élémentaire, risques/abstentions par sous-domaine. Examiner les descripteurs F3 et les contradictions comme représentations d'un support, non créations d'information. Tester T_log, d, n physique, référence et pondérations séparément sur des réserves suffisamment puissantes.

IV. Répliquer le phénomène local positif avec une source qui ne présente pas un comparateur simple presque parfait; harmoniser à la fois les horizons physiques et les quantités observées, ou utiliser des échelles fonctionnelles du domaine préfixées indépendamment (en marche, la foulée). Les articles primaires antérieurs montrent déjà l'intérêt des pentes à durée/taille finie; la contribution originale potentielle de TLog doit être définie et testée contre ces méthodes existantes. Aucun engagement de découverte avant cette comparaison.

La théorie demeure intacte; l'information de S56 est également celle des échecs, des cas refusés et des mécanismes indiscernables.
