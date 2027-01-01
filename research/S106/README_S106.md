# S106 — Géométrie transversale et dynamique

1er janvier 2027 · Campagne exploratoire séparée du monolithe · TagPrint / FindPrint.

**V3.4.6 gelée**, SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb` ([télécharger le .py autonome](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py)). L'intégralité des 29 estimateurs, la correspondance historique et les hypothèses C1–C8 restent intactes. Ref. 4 demeure une hypothèse physique, et non un résultat général. Protocoles scellés localement avant calcul réservé; pas de préenregistrement tiers revendiqué. Les volets A–C sont synthétiques et D qualifie la provenance avant toute mesure physiologique. Aucune donnée individuelle redistribuée.

| Volet | Périmètre | Résultat |
|---|---|---|
| A | 300 mondes, 900 évaluations et 350 comparaisons appariées | 3/5 portes : invariance à la permutation, mais calibration et précision non universelles |
| B | 136 mondes, 2 448 batteries demandées, trois lectures | 6/7 portes : gain géométrique local, complémentarité avec le temps; pas de gain général des ancres/contrastes |
| C | 2 920 mondes, deux protocoles séparés | 5/7 et 3/4 portes : étalons + mesure complémentaire résolvent le modèle déclaré, pas les biais cachés |
| D | Index 31 acquisitions actives et 8 en-têtes préfixés | Arrêt avant les signaux : horloge, calibration de plateforme et ancrage temporel non qualifiés |

## A — Géométrie 1D à 10D : le problème de mesurer une dimension

Six sorties distinctes du banc direct : Levina–Bickel et TwoNN natifs euclidiens, PCA95, rang numérique, et LB/TwoNN F3 à métrique standardisée par colonne avec cap 420. Les méthodes chronologiques ne sont pas transposées à des lignes triées. D est la dimension latente connue, m la dimension ambiante, et la dimension du support observé change sous bruit continu. PCA95 et rang ne sont pas des estimateurs généraux de dimension intrinsèque; aucune moyenne inter-ancres.

60 TRAIN (supports linéaires et graphes lisses), 240 HELD (linéaire, tore, densité Beta, anisotropie 1:1000, pleine dimension, bruit), tailles de préfixe 96/256/768. À 768, les quatre mesures de voisinage sont disponibles sur 200/200 mondes sans bruit chacune, mais la précision ne se transfère pas. Sur tore, la calibration affine TRAIN augmente les quatre MAE; LB natif de 1,357 à 2,097. Sous forte anisotropie, les MAE brutes LB/TwoNN sont 2,486–2,861. À D latent 8,9,10, les médianes LB natives sont 3,497, 3,799, 4,002. L’accord de catégorie autour de 4 avec bande ±0,5 tombe à 30–35 %, alors que le rang numérique du support linéaire peut encore lire D. Ce n'est pas une preuve de criticité.

100 permutations appariées passent à la tolérance fixée (50 à n256, 50 à n768); les empreintes du sous-multiensemble F3 restent identiques. Homothétie globale positive : 50/50. Rotation orthogonale : 50/50 natives, seulement 4/50 F3, explicable par métrique standardisée non équivalente. Duplications exactes : les quatre règles de voisinage refusent toutes les 50 paires, tandis que PCA95/rang restent invariants. Sous projection non injective, D physique initial peut être non identifiable. Le bruit continu change effectivement le support d'observation. 14 569 assertions, 36 oracles denses, cinq sorties JSON rejouées identiques. 3/5 portes; aucune calibration universelle.

[Rapport A](A/README_FR.md) · [Atlas 1D–10D](A/S106_A_atlas.svg).

## B — Trois vues d'un même mécanisme, sans inventer le temps

24 DEV, 48 CAL, 48 HELD et 16 NOVEL; 2 448 batteries demandées, 1 812 distinctes, 70 992 entrées du registre temporel, 78 288 contrastes orientés. Lecture directe de nuage, lecture sérielle des 29, puis conjointe, fenêtres micro/méso/macro et conditions d'acquisition comparables. Les familles/signatures et les disponibilités restent séparées. La géométrie directe inclut descripteurs de distance/covariance : son gain ne se réduit pas à un seul estimateur de dimension.

Dans GRAPH (couplage non linéaire), ajouter la géométrie directe au comparateur non linéaire abaisse le Brier LR/ET de 0,061099/0,011154 à 0,025552/0,005781 : gains de 58,18 %/48,17 % avec IC99 appariés positifs. Sur les 24 mondes LAG réservés, les nuages non ordonnés de deux orientations sont identiques; exactitude 50 % sans temps, mais temporal simple 100 %, Brier 0,017979/0,004474. Le modèle conjoint complet bat T_29 (0,151875/0,141635 → 0,028628/0,030327), mais face au simple conjoint (0,040797/0,008625), le gain ET ne se confirme pas. Les contrastes signés ajoutés dégradent les modèles. Une différence locale de LB native décroît 24/24 dans GRAPH, F3 24/24, TwoNN natif 12/24, F3 16/24, PCA95 égal 24/24 : les mesures n'ont donc ni un rôle ni une sensibilité uniforme. Ce ne sont pas des dimensions physiques certifiées du générateur bruité.

C7 stipulé : 1/48 faux groupes, borne supérieure CP95 11,07 %; 48/48 groupes vrais détectés, porte de contrôle faux positifs non franchie. C8 : 91,70 % de créneaux historiques qualifiés. L'inversion cachée d'un flux complémentaire GRAPH dégrade les modèles directs (Brier 0,645/0,824) et conjoints (0,654/0,659), sans changement du système; NOVEL non confirmatoire et sans nul qualifié. 6/7 portes. 162 684 assertions, huit mondes régénérés exactement, 180 alias contrôlés, 24 modèles refaits et résultat exact. Aucune généralisation à tous les systèmes, causalité ni diagnostic physique.

[Rapport B](B/README_FR.md) · [Atlas des trois vues](B/S106_B_trois_vues.svg).

## C — Une calibration indépendante qui ne déplace pas 4 en secret

Un modèle de volume d'hypercube stipulé donne le rapport en loi de puissance avec T(D,R,b)=(D−R) ln(b). La pente observée peut toutefois valoir p(D−R)+g (polarité p et pente de transfert g), tandis qu'une projection masque une partie des dimensions. Des paires physiques distinctes (D4,R2) et (D6,R4) partagent exactement la même projection et la même pente; un transfert caché peut faire apparaître R4 à D6 même si R2 est la vraie référence stipulée. Toute fonction des mêmes observations a la même loi dans ces aliases. Deux standards physiques de pente connue 0 et 1 mesurent g et p, et une autre vue géométrique donne D sous un contrat connu.

R0 : 1 840 mondes. À budget égal de 652 scalaires par monde, JOINT résout exactement 240/240 paires nominales; CALIBRATION_ONLY 80/240, GEOMETRY_ONLY 4/240, REPEAT 1/240. Les sept axes complémentaires et les deux étalons révèlent l'information par construction, sans que la conclusion soit une preuve générale de dimension. Un cisaillement polynomial inversible change le rang affine brut dans 216/240 cas; son inverse déclaré rétablit tous les rangs et décisions. Sous transfert d'étalon caché, 161/240 fausses exclusives; perte de support 24/240; dilatation cachée 16/240. 5/7 portes.

R1 séparé et scellé avant 1 080 nouveaux mondes : union sur les deux polarités admissibles, plutôt que refus prématuré. À résolution grossière déclarée, la vraie paire reste couverte 360/360 contre 329/360 avec la règle R0, résolutions uniques correctes 295 contre 276, aucune fausse exclusive. Mais le biais d'étalon caché donne 237/360 fausses exclusives. 3/4 portes. 97 475 assertions rationnelles indépendantes, 2 920 graines disjointes, deux rejeux exacts. La garantie est conditionnelle au support, à l'échelle physique et aux étalons valides; ne pas intégrer au moteur sans validation de leurs hypothèses hors simulation.

[Rapport C](C/README_FR.md) · [Atlas de l'identifiabilité](C/S106_C_identifiabilite.svg).

## D — Cohorte biologique : la vérité événementielle reste à qualifier

Source [PhysioNet Cerebral Vasoregulation in Diabetes v1.0.0](https://physionet.org/content/cerebral-vasoreg-diabetes/1.0.0/), DOI 10.13026/m40k-4758, CC BY 4.0. 86 participants annoncés, 31 chemins distincts actifs assis-debout; aucune assimilation des effectifs. Les huit en-têtes préfixés ont les 15 canaux à 1000 Hz avec ECG, ABP et cinq canaux plateforme Kistler. Les métadonnées indiquent une grille 1000 Hz, le protocole papier 500 Hz pour les voies analogiques; certains canaux plateforme de force sont étiquetés en mm, sans conversion indépendante, px/py décrits sur le même axe. Le marqueur actif n'a pas de table numérique dédiée (les deux tables de marqueurs concernent le tilt); autre divergence 3 contre 5 minutes de station. Sans source indépendante de l'événement et métrologie résolue, la plateforme ne peut pas servir de référence temporelle qualifiée.

**NOT_QUALIFIED_STOP_BEFORE_WAVEFORMS.** Aucun signal humain, aucune batterie, aucun fit; effectif éligible inconnu. Ne pas déduire la vérité événementielle de la réponse ECG/ABP. Une qualification négative des métadonnées n'est pas une mesure d'échec de prédiction. 49 assertions d'audit et 64 tests de conversion CSV synthétique, rejeux exacts. La recette locale conserve les unités déclarées et ne fabrique pas d'événements. Aucun CSV humain n'est redistribué.

[Rapport D et conversion CSV](D/README_S106_D.md).

## Conclusion et gouvernance

- Une mesure géométrique en transversal peut améliorer une discrimination non linéaire dans un cas où l'ordre n'est pas nécessaire. Cette propriété est utile et distincte des mesures sérielles. Elle n'autorise pas une reconstruction causale du temps. Inversement, l'orientation temporelle peut être la seule information qui discrimine des nuages identiques.
- D physique, dimension intrinsèque observée, rang linéaire, nombre d'axes PCA et dimension effective à résolution limitée ne sont pas interchangeables. Une valeur proche de 4, même très précise, peut être instrumentale. La forme logarithmique demeure exacte sous les hypothèses du rapport de volumes stipulé; elle ne démontre pas une loi universelle.
- L'information nécessaire peut être la calibration d'une chaîne de mesure ou un axe complémentaire, non une autre transformation des 29 sorties. C7/C8 doivent rester explicites quant aux contrats et limites, notamment les cas où ceux-ci sont faux.

**Décision : aucune nouvelle version du monolithe**, aucune modification des 29, C1–C8 ou des textes théoriques, pas de calibration automatique universelle. Pistes à valider sur de nouveaux groupes et d'autres familles : gain incrémental par nuage direct et métrologie calibrée, source observationnelle avec véritable ancrage indépendant. Tous les résultats négatifs sont conservés. [Archives et empreintes](ASSETS.md).
