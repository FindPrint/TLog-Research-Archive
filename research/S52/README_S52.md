# TLog / UNIVERSAL_LOG — F25-S52

## Qualification de l'information, géométrie des contradictions et acquisition

**25 décembre 2026 · TagPrint / FindPrint · Rapport de recherche exploratoire non évalué par les pairs.**

La campagne poursuit S51-R1 en séparant la capacité de mesurer, l'utilité statistique d'une représentation et l'acquisition d'une observation indépendante. Les six protocoles ont été figés avant leurs réserves. Tous les résultats défavorables, les refus de calcul et les anomalies d'audit sont documentés. V3.0.1 reste la référence gelée ; la V3.1.0 est la seule candidate courante, sans changement de moteur ni de théorie dans S52.

### 1. Audit externe S51-R1 (rejeu sans utiliser S52)

Les cinq empreintes de l'audit fourni sont valides. Le script indépendant a été relancé avec un travailleur sur le ZIP public exact de S51-R1, révision `c745cd22d1f60b369b73a343be3cfd669ba1428c`. Le JSON est identique à l'octet près (SHA-256 `eea54a5f01d0dc9cc59b428872dd6a122cf983606ee4c4be2455bb47f2009f8e`). Les 101 autotests de la candidate ont été rejoués ; seuls deux champs de durée diffèrent du rapport externe. Ce sont des tests logiciels, pas une validation physique. Le script et le rapport externes d'origine restent séparés de la recherche ouverte.

L'amélioration quantique initiale de 17,09 % ne survit pas à la moyenne sur 100 graines du modèle, qui fournit les mêmes observations en entrée ; ces graines ne sont pas 100 réplications physiques. Les grands scores standardisés d'InformationD1 et la rareté de CorrelationD2 appellent une qualification en amont. Les contrastes correctement pondérés sont équivalents à la représentation orientée pour Ridge à pénalité fixée ; ceci n'est pas une preuve supplémentaire de physique.

### 2. A — Métrologie intégrale avant les dérivés

- 24 groupes DEV et 48 groupes HELD (deux supports, deux observations appariées, deux routes), 576 batteries. 8 960/10 752 des champs numériques HELD sont qualifiés (83,33 %). Les valeurs brutes, refus et catégories restent disponibles. CorrélationD2 à 96 points : 8/24 groupes DEV ont une valeur, contre 13/24 à 192 points ; le seuil expérimental de qualification par groupes refuse le premier cas. Sur la réserve, D2 qualifie 26/192 observations natives et 178/192 en F3 : les deux routes ne mesurent pas automatiquement la même grandeur.
- Les quatre classes simultanément complètes : natif 0/192, F3 12/192 ; C4 complète : natif 56/192, F3 50/192. Qualifier chaque champ n'autorise donc pas une interprétation rigide du bloc entier. Le bloc C4 est inexploitable sous ce contrat dans la famille logistique (0/48 pour chaque route).
- 201 494 orientations valides, symétrie exacte, 44 405 paires masquées et 1 792 champs numériques masqués propagés. Les 13 artefacts DEV et HELD reproduits exactement avec 1/2 travailleurs. Le contrôle indépendant racine a vérifié les 2 304 paires entre classes. Les quatre gates techniques passent, pas une validation scientifique d'un détecteur.

Les seuils de qualification de cette campagne sont expérimentaux. À distinguer du banc B qui autorise des moyennes descriptives à partir d'au moins un champ valide par classe ; sa couverture n'est pas comparable au contrat strict A. La propagation par covariances sur des paires réellement appariées s'inspire des principes métrologiques du [JCGM 100:2008](https://www.bipm.org/en/doi/10.59161/JCGM100-2008E), sans prétendre à une incertitude absolue traçable pour des fonctions incommensurables.

### 3. B — Géométrie et pondération des contradictions

208 batteries natives uniques, 48 groupes HELD (96 vues), 16 groupes alias exacts (32 vues), 140 variantes, 99 pseudo-regroupements et 99 contrôles de duplication. Les 12 orientations de quatre scores ont au plus trois degrés de liberté. Le bloc pondéré de six différences et les trois coordonnées orthogonales mises à échelle produisent les mêmes prédictions Ridge (écart maximal 8×10⁻¹⁵) ; enlever un sens sans pondération change certaines prédictions jusqu'à 0,04354.

Les 756 différences orientées des 28 champs numériques ont un rang 24 avant masquage et 82 après masquage par paire sur HELD. Ce surcroît de rang code au moins en partie la disponibilité/support ; il n'autorise pas une nouvelle classe ni une information indépendante. Pour C dérivé de X (tous parents, masques et calibration A compris), I(Y;C|X,A)=0, sans exclure un avantage de représentation pour un modèle fini. Les six comparateurs font 16 erreurs sur les 32 observations alias indiscernables.

Sur les groupes réservés : Brier Ridge simple 0,33254, +29 champs 0,41005, +orthocontrastes 0,40766 ; ExtraTrees 0,22029, 0,24074, 0,23994. Pour la dose normalisée de changement, Ridge MAE 0,32477, 0,38165, 0,37902, et ExtraTrees 0,25495, 0,26903, 0,27182. Ces petits gains locaux de représentation ne dépassent pas les contrôles et tests préfixés : 0/4 critères d'adoption. Rejeu natif et analytique intégral exact ; 4 597 assertions indépendantes de l'import du moteur. Sur un panel, les seuls masques/catégories ont un léger gain exploratoire : à tester indépendamment, non adopté.

### 4. C — Choisir une mesure additionnelle à coût égal

480 groupes développement, 400 groupes réservés (cinq nouveaux mécanismes), même coût de 16 tentatives additionnelles. Logistic : redondant 116 erreurs, complément fixe 106 ; ExtraTrees : 118 et 107. Réduction 2,50/2,75 points, IC95 respectifs [-3,25;+8,5] et [-3,0;+8,5] points. Le gain de S51 se prolonge dans le sens favorable sans atteindre le seuil primaire ≥3 points ni sa preuve statistique.

La sélection enrichie par contrastes donne 109 erreurs Logistic /108 ExtraTrees contre simple 108/107. Le score C4 seul apporte un bénéfice exploratoire ponctuel (102 erreurs ExtraTrees) sans confirmer la sélection. À 75 % de couverture, complément fixe : risque oracle 2,00 % /2,33 %, risque du tri réel 21,33 % /18,0 %. L'oracle fournit une borne de faisabilité, pas une stratégie. Les seuils préfixés de risque s'abstiennent partout. 0/5 gates Logistic et 1/5 ExtraTrees, pas d'adoption. 7 200 prédictions, 64 lignes natives et 18 seuils reproduits exactement ; 6 400 choix et 800 prédictions primaires invariants aux modifications des acquisitions non choisies et de la vérité. Préserver la comparaison à coût égal et la distinction entre mesure primaire et coût ajouté.

### 5. D — Ising classique et quantique, référence physique indépendante

48 groupes DEV et 108 HELD de tirs simulés ; tailles et Hamiltoniens croisés, budgets emboîtés de 32 à 1 024, réalisations groupées. 1 690 empreintes de modèles vérifiées avant inférence. Les comparaisons validées ne montrent aucun avantage général ; 9/252 règles passent sur les strates nouvelles, hors tâche gap invalide.

| Contraste de Brier, classification du point central (pas de phase) | d+n+physique | Ajout T_log ref.4 |
|---|---:|---:|
| Classique ExtraTrees | 0,02987 | 0,03409 |
| Quantique ExtraTrees | 0,07871 | 0,08103 |
| Quantique Logistique | 0,14504 | 0,13579 |

Sur 100 graines communes, T_log améliore ExtraTrees classique 7/100 et quantique 41/100 sur le panel global. Sur la strate quantique taille+Hamiltonien nouveaux 84/100 favorables (0,24163→0,21587), mais nouvelle taille seule 1/100 (0,02348→0,03818). C'est un effet local, pas un gain universel. Les observables physiques directes d'énergie obtiennent MAE 0,03002 classique et 0,02993 quantique, meilleures que les variantes logarithmiques (meilleur 0,03747/0,06869). Pour les tirs IID, changer arbitrairement leur ordre laisse la physique inchangée à 8,88×10⁻¹⁶ près, mais change 2 379/2 895 comparaisons de champs, 30 disponibilités et 34 signes sur 1 491 dimensions. Ordre des tirs et temps physique doivent rester distincts.

**Défaut de référence physique :** l'audit indépendant a révélé que trois configurations L=10, h=0, avaient un gap faux dû à l'initialisation symétrique de la diagonalisation sparse (état excité impair exclu). Sur 54 références, 51 passent et 3 échouent. L'énergie fondamentale et les étiquettes centrales sont vérifiées indépendamment ; les 12 288 tirs de six groupes affectés sont exactement reproduits à partir des états fondamentaux denses. La tâche de gap originale est invalide pour une conclusion confirmatoire ; la réanalyse dense est explicitement post-hoc, sans modifier ni remplacer les références, modèles ou prédictions historiques. La comparaison rétrospective donne d+n→T_log Ridge MAE 0,02798→0,02851, ET 0,03815→0,03820. Aucun nouveau régime ni phase. Tous les résultats initiaux, y compris l'échec d'audit, restent archivés.

### 6. E — Contexte et ruptures multiples

2 560 groupes réservés relationnels de 16 familles. Le score multi-conditionnel/non linéaire augmente la puissance moyenne de 68,95 % à 93,16 % (+24,22 points, IC bootstrap [22,81;25,70]). Simultanément les fausses associations augmentent de 3,18 points [1,93;4,43]. Dans le confondant ondulé, 160/160 fausses associations conditionnelles ; dans le médiateur courbe 70/160. Le contexte connu ne suffit pas : le modèle de conditionnement doit aussi être adéquat. Un diagnostic rétrospectif purement oracle enlève la fonction de nuisance simulée exacte et descend de 160 à 5 fausses associations sur 160 ; non déployable, pas une nouvelle validation. Le conditionnement sur un collisionneur peut créer une dépendance et ne prouve jamais, seul, la causalité. Les contextes rares sont partiellement non estimables ; conserver les masques. Deux des trois critères relationnels passent, aucune adoption.

2 400 trajectoires réservées temporelles dont 1 120 témoins et 1 280 alternatives (1 920 événements connus). Au seuil global gelé aucune localisation (0/1 920) des ruptures simples/multiples par les trois règles. Le seuil le plus conservateur 7,529 excède le maximum 5,191 des alternatives à deux flux ; pourtant 13/160 témoins sinusoïdaux transférés déclenchent. 0/4 gates. Abaisser le seuil naïvement donne davantage de fausses alertes ; sensibilité post-hoc distincte, pas un nouveau réglage. Les 64 paires d'origine physique/instrumentale observationnellement identiques restent indiscernables. Aucune segmentation ajoutée au monolithe.

Banc complémentaire sur 240 nouveaux groupes temporels : 120 témoins et 120 alternatives, 960 batteries natives (en plus de 480 DEV/CAL). Le comparateur simple obtient F1 macro 0,3667 et 7/120 fausses alertes ; la voie native qualifiée, la fusion simple+native et la fusion avec classes ont toutes F1=0 (0/160 événements), avec 1/120 fausse alerte chacune. Le simple localise 52/160 événements. Cette différence concerne tout le pipeline de score et son seuil global, pas la qualification métrologique isolée. La baisse des erreurs de type I ne suffit pas à reconnaître les ruptures. Deux des trois critères du pilote natif passent, aucun gain de localisation, aucun déploiement. Échantillon trop petit par famille pour établir une borne de risque universelle.

### 7. F — Mesures réelles, réserve par étude et référence instrumentale

Source : [Gait in Parkinson’s Disease](https://doi.org/10.13026/C24H3N), PhysioNet, version 1.0.0, ODC Attribution 1.0 ; attribution et code source documentés. 54 groupes DEV (37/17 apprentissage/calibration) et 47 groupes d'une autre étude réservés (94 fenêtres qualifiées). 197 fenêtres, 591 batteries et 160 variantes. Les identifiants de source et études sont disjoints mais ne permettent pas d'assurer l'indépendance interindividuelle à travers les études. La cible est un indice opérationnel du pied droit; mesures du pied gauche, même système d'acquisition, pas une vérité clinique indépendante. Aucune donnée humaine brute ou prédiction par individu n'est publiée.

| MAE, points de pourcentage | Ridge | ExtraTrees |
|---|---:|---:|
| 512 valeurs, redondant simple | 1,93664 | 1,89114 |
| 512 valeurs, complément simple | 2,13265 | 1,84520 |
| Complément + C4 | 2,22450 | 1,93359 |
| Complément + 29 champs qualifiés | 2,36521 | 1,86034 |
| Avec contrastes | 2,37041 | 1,82300 |

0/8 comparaisons principales et 0/6 gates. Les contrastes gagnent localement 2,01 % pour ExtraTrees par rapport aux 29 champs (Holm 0,744 ; IC inclut zéro), pas pour Ridge. C4 brute ne confirme pas son avantage. L'abstention enrichie conserve 35/47 groupes, 0 erreur >5 points parmi les retenus, borne supérieure de 95 % 8,20 % ; la couverture de 74,47 % manque d'un groupe le seuil 75 % préfixé. La modestie de l'effectif et le transfert d'étude ne permettent pas d'étendre le résultat à des diagnostics.

Audit : 278/278 assertions, 101 empreintes source, 36 batteries natives reproduites exactement ; les 160 MAE macro sont recalculées à 8,88×10⁻¹⁶ près. **Incident à conserver** : l'agrégat initial a été écrasé au premier rejeu alors que son SHA-256 était préservé. Les prédictions d'origine sont exactement intactes. Deux rejeux à PYTHONHASHSEED=0 sont identiques ; le rejeu de seed non fixé est également archivé, distinct. Six moyennes de groupes retenus varient au plus de 4,44×10⁻¹⁶ par l'ordre de sommation, aucun critère ni conclusion ne change. Ne pas prétendre avoir récupéré les octets de l'agrégat initial. La prévention doit être structurelle : sortie nouvelle non écrasable à chaque exécution, validation et copie immuable avant rejeu.

### 8. Conclusion et prochaine question

**Aucune adoption scientifique générale dans S52.** Cette conclusion préserve la théorie et les exceptions locales. Les points positifs sont de méthode, pas de nouvelle physique : les qualifications se propagent de façon testable ; la redondance et l'effet des masques sont désormais quantifiés ; la mesure complémentaire peut augmenter l'information disponible, mais sa sélection et l'abstention restent insuffisantes ; les audits révèlent les erreurs de modèle de nuisance et de vérité physique.

Priorités suivantes : (1) qualification des relations de mesure et d'observation par famille, pas de standardisation ou de nul universel présumé ; (2) qualification du référentiel physique **avant** le gel de l'apprentissage, notamment gap par symétrie et diagonalisation indépendante ; (3) modèles de conditionnement non linéaires flexibles, validés sur contextes entièrement nouveaux et contrôle des collisionneurs ; (4) acquisition réellement complémentaire à coût égal et calibration de risque sur suffisamment de groupes indépendants ; (5) explorer séparément la contribution analytique de d, 4, n et w sans considérer les 100 graines d'un modèle comme des réalisations physiques. Tester en particulier une mesure numérique contrôlée à très petite amplitude et la qualification d'un champ discret dont la MAD est nulle.

Pas de nouvelle classe C5/C6, pas de seuil physique universel et pas de fusion scientifique des nuls temporels ou de la segmentation. Le monolithe demeure autonome, lisible et séparé des expériences. Les sources humaines sont accessibles chez leur dépositaire ; les résultats de personnes ne sont pas republiés.

### 9. Conservation et audit

Les checkpoints DEV A, B, C, D, E et F ont été transférés, relus exactement sur GitHub, puis les réserves ont été ouvertes selon les protocoles gelés. Les checkpoints de recherche publics sont scellés et conservés avec un inventaire détaché exhaustif. La sauvegarde privée autorisée est dans un dépôt distinct et ne contient aucun signal humain brut ; elle conserve notamment l'audit externe non republié et les preuves individuelles dérivées F. Les tests logiciels de la candidate restent 101/101 ; voir le lot `S52_ROOT_AUDIT.zip`. L'archive parent S51-R1 et son corpus privé sont restaurés exactement avant génération de la nouvelle archive cumulative. Aucun essai de retrait ou changement de seuil après consultation de la réserve n'est présenté comme confirmatoire.
