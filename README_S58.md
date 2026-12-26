# F25–S58 — Information observable : qualification, contradictions et mesures complémentaires
26 décembre 2026. **Campagne synthétique de falsification ; aucune modification de V3.2.1 et aucune adoption d'un nouveau détecteur.**

Le monolithe universel technique V3.2.1 candidate S57 reste le fichier de référence autonome. SHA-256 db90cdfc0da8e4d132cb40b00271ddf22e85cd9f530232c7c840bae57f7355f3. Deux textes théoriques, 29 champs, quatre classes, F1/F2/F3 restent inchangés. Les expériences sont séparées. S57 : PR #13, qualifications AMD/Intel réussies et rejeu strict avant/après fusion. Le présent travail n'utilise aucune donnée humaine.

## Résumé des résultats effectivement calculés

| Banc | Groupes indépendants dans le banc | Critères primaires | Résultat |
|---|---:|---:|---|
| A : qualification et anticipation des erreurs | 56 (32 HELD) | 0/4 | Pas de gain robuste ; objectif risque/couverture impossible pour le prédicteur initial |
| B : spécificité des quatre classes et contradictions | 96 (64 HELD) | 0/4 | Aucun avantage spécifique ; redondances et pondérations implicites |
| C : acquisition à coût égal | 384 (192 HELD) | 2/12 | Capteur complémentaire améliore les comparateurs simples ; pas de gain adaptatif confirmé de TLog |
| D : Ising classique et quantique | 112 (64 HELD) | 0/8 | Ni nouvelle phase ni supériorité spécifique de la formule |

Les 2 critères réussis de C concernent uniquement la mesure complémentaire fixe. Ne pas additionner les groupes ou les tests de bancs différents comme si une seule population indépendante avait été échantillonnée. Les familles et unités diffèrent ; certaines plages numériques de graines peuvent se recouper entre bancs. Les vues appariées, les sous-échantillons et les graines des modèles ne constituent pas de nouvelles unités physiques.

## A — La fiabilité métrologique ne suffit pas à prédire les erreurs

280 batteries natives qualifiées, 224 cas (128 HELD), 162 modèles finaux, 20 736 probabilités HELD, 470 contrôles indépendants. 80/160 profils HELD passent le préflight, 40 sont sous-résolus et 40 lacunaires. Tout est conservé. Des 80 profils qualifiés, D2 n'est disponible que 20 fois. Les 29 additions, 29 retraits et 15 combinaisons sont testés avec catégories et statuts distincts.

À 75 % de couverture, la qualification des 29 champs réduit le risque ET de 37/96 à 34/96, IC de gain −4,17 à +8,33 points ; Logistic 40/96 à 38/96, gain non confirmé. Brier erreur ET se dégrade .26980 → .27239 ; Logistic .35021 → .34829, gain inférieur au seuil. Les prédicteurs initiaux font chacun 53 erreurs/128. Même un oracle de classement parfait doit conserver au moins 21 erreurs/96 à couverture 75 % (21,875 %). Pour atteindre risque ≤10 % le maximum entier de couverture est 83/128=64,84 %. La qualification logicielle reste utile pour refuser un calcul non estimable ; elle ne constitue pas un prédicteur universel d'erreur.

**Audit** : 10 profils ciblés rejoués exactement ; prédictions et métriques identiques. L'état initial du cloud n'est pas restauré à l'octet près faute d'empreinte externe, mais les effectifs DEV observés avant l'incident se reproduisent et le modèle reconstruit est scellé avant HELD. L'archive A conserve un fichier joblib produit localement pour audit de gel : comme pour tout fichier pickle/joblib, n'en charger que les octets authentifiés et provenant d'une source de confiance. Préférer régénérer les modèles depuis les scripts/données DEV dans un environnement isolé ; aucune exécution n'est nécessaire pour lire les résultats JSON.

## B — Les contradictions ne créent pas d'information

264 F3 et 60 batteries natives distinctes, 526 modèles principaux, 51 584 probabilités HELD auditées. Le premier flux est identique dans 96/96 paires ; 24/96 paires sont identiques dans les deux flux malgré les labels opposés. L'origine de la perturbation est construite au niveau des observations : pas une preuve de mécanisme physique.

ET Brier simple .19721 → +29 .21006 → +contrastes de classes .21775 ; Logistic .24691 → .27480 → .30439 ; exhaustive .40573 (NLL 5.2728, fausses alertes .6406). 756 orientations pour 28 champs numériques par flux ne disposent que de 27 degrés de liberté de différences (incidence d'un graphe connexe). Une base orthogonale pondérée pour préserver la pénalité Ridge retrouve les prédictions à ~6×10⁻¹³ près. La multiplicité des colonnes ne signifie pas multiplicité de mesures. 70/99 pseudo-C4 égalent ou battent la vraie sélection pour chacun des deux modèles, dans deux familles d'appariement distinctes. Les catégories sont hors médianes. Aucun regroupement adopté. Deux rejeux prévus exacts ; sources, DEV et plan pseudo-C4 rétablis exactement après l'incident avant le rejeu HELD.

## C — Une observation complémentaire peut réellement changer ce que l'on sait

768 mondes synthétiques appariés, 1 680 vues uniques dont 1 536 batteries F3 calculées et 144 refusées (lacunes), 4 608 orientations. Sur 384 mondes HELD : budget de 56 832 tentatives pour P et R ; 55 422 et 56 400 mesures finies respectivement ; échecs facturés. Une copie D ne compte pas comme acquisition distincte. Comparateurs fixes : Logistic Brier .25290 → .18079 (gain .07211, IC [.05025;.09418]), erreurs 193→102 ; ET .27832 → .18205 (gain .09626, IC [.06465;.12613]), erreurs 204→94. Les gains s'expliquent par une mesure construite réellement complémentaire, pas par T_log.

Ajouter 29 champs à P ET .18205→.17616, gain .00590 inférieur au seuil .01 ; Logistic .18079→.18736. C4 locale exploratoire LR +.00839, ET +.00171 incertain. Routeurs enrichis ne battent pas les options simples aux conditions préfixées ; à seuil gelé, couvertures 8,07 % LR et 43,49 % ET, risques 12,90 % et 11,98 %. Les alias communs imposent 48 erreurs sur 96 mondes ; les prédictions appariées sont exactes et le contrôle sans fuite est réussi. Sous qualité inversée, toutes les décisions acceptées par les deux sélecteurs enrichis sont erronées sur cette strate (9/9 ET et 3/3 LR). Ne pas confondre support temporel déclaré et fiabilité physique des capteurs. 24 723 assertions et 48 mondes reproduits ; 8/8 empreintes antérieures au gel retrouvées après redémarrage, score/rejeu exacts. 2/12 gates, non-adoption.

## D — Ising : la référence et le facteur logarithmique restent hypothétiques

112 groupes, 56 classiques +56 quantiques, 672 batteries principales et 160 contrôles/rejeux de perturbation +24 nuls. 480 ajustements, 46 080 probabilités. Les 56 groupes classiques passent les diagnostics fixés (max R̂ E 1.00623, |M| 1.00720), 56 spectres denses vérifiés par secteurs quantiques (écart max 5.15e−14) : ni certificat absolu d'équilibre ni extrapolation universelle. Le gap quantique >.5 est un label opérationnel, la séparation T/Tc classique un point de contrôle de température, pas l'annonce de nouvelles phases finies.

Brier physique → physique+29 : classique Logistic .04026→.05594, ET .04597→.06396 ; quantique Logistic .04155→.03559 (gain .00595, IC [−.00305;.01766]), ET .03855→.04575. Dans les quatre duels d+n → ajout de T4, aucun critère ne passe ; référence 4 logarithmique n'est la meilleure forme dans aucun des quatre duels appariés de même complexité. C4 primitive dégrade quatre comparaisons C123. Les permutations des mêmes tirs quantiques IID préservent les observables physiques visées à 1e−12, mais modifient 341/409 champs comparables, cinq disponibilités et un signe d−4. 106 batteries averties (14 663 RankWarning) conservées, sans filtrage de qualification. Quatre gels primaires reconstruits exactement ; 4816 contrôles de trace, 4/4 vérités/spins, 16/16 modèles et 32/32 batteries secondaires rejoués à l'identique. 0/8 duels, aucune nouvelle phase.

## Conclusion et implications de théorie

Si X est le vecteur mesuré, D la calibration fixée et C=f(X,D), la loi conditionnelle de Y sachant X,D ne change pas en ajoutant C. Le contraste peut changer la représentation, la régularisation implicite et les performances d'un estimateur fini. Les deux niveaux doivent rester distincts. C1–C4 restent les catégories de la théorie originale, pas des classes physiques démontrées par ces expériences. Plus de contrastes n'est pas une source indépendante ; un second capteur est une source potentielle seulement sous des hypothèses qualifiées d'acquisition.

La conclusion proposée est de conserver la qualité logicielle de V3.2.1, sans intégrer les détecteurs expérimentaux. Améliorer la qualité des références physiques et les comparateurs initiaux avant les stratégies d'abstention. Tester une acquisition complémentaire guidée par un modèle causal/physique connu dans des domaines indépendants et en conditions réelles, avant de revendiquer une spécificité de T_log. Tester la valeur de C4 séparément, avec contexte et contrôles de pseudo-groupes. Il n'y a pas de nouvelle découverte de régime, de phase ni de C5 à annoncer.

## Reprise du cloud, conservation et vérifications

Un redémarrage a détruit les fichiers temporaires S58 à environ 18:25 UTC. Le monolithe a été restauré à l'octet près, le ZIP S57 précédent intégralement retrouvé. Les protocoles n'ont pas été modifiés pour améliorer les résultats ; les niveaux de preuve de reconstruction diffèrent et sont documentés dans chaque archive. Voir INCIDENT_REPRISE_S58.md. Trois checkpoints privés autorisés, contenant des données synthétiques seulement, ont été enregistrés et relus au niveau du blob Git. Ces checkpoints ne sont pas nécessaires aux scripts publics. Tous les résultats négatifs et avertissements conservés. Les vérifications d'intégrité portent sur les fichiers archivés ; elles ne prouvent pas l'universalité scientifique.

Les quatre archives de transport contiennent les ZIP originaux intacts et un manifeste externe ; leurs manifestes internes sont vérifiés. La source reste séparément publiée au même nom sans modification. Les scripts précis, environnements et résultats figurent dans chaque archive originale ; le banc B requiert le fichier source gelé accessible depuis la racine du dépôt ou en input/ selon son guide.
