# S106-B — Trois lectures d'une même observation : nuage, chronologie et conjointe

**Statut.** Campagne synthétique indépendante ; V3.4.6 gelée et les 29 entrées historiques intactes. Les 5 mesures directes de nuage utilisées ici (Levina–Bickel et TwoNN natifs, PCA95 natif, Levina–Bickel et TwoNN F3-S80) sont des estimands distincts des versions temporelles. La covariance et les quantiles de distances complètent ces instruments. Le nuage est multivarié et ne possède pas de pseudo-chronologie. Aucune moyenne des ancres hétérogènes, aucune preuve de criticité physique, de causalité, ni de référence 4 universelle.

## 1. Contrat gelé

`protocol.json` et `study.py` scellés avant les calculs, puis échelles, nuls et empreintes des 24 modèles gelés après DEV/CAL avant HELD et NOVEL. 136 mondes indépendants (24 DEV, 48 CAL, 48 HELD, 16 NOVEL), chacun trois observations appariées (0,1,nul) sur deux flux et trois fenêtres emboîtées 48/96/144. 2 448 demandes de batteries F3 historiques, 1 812 appels distincts avec cache local de signaux identiques, 70 992 entrées demandées. Chaque observation expose les mêmes 288 scalaires maximum. Pas de budget supplémentaire pour la vue conjointe, seulement l'accès à l'ordre déjà déclaré et au nuage associé. Semences fixées par monde ; labels et critères figés. DEV seulement pour ajuster les deux modèles, les médianes/IQR et les masques; CAL uniquement pour les rangs du nul. Aucune donnée HELD/NOVEL pour le choix des modèles.

Deux mécanismes réservés :

- **GRAPH** : un graphe plié `y=g|x|+ε` est comparé à une permutation aléatoire du compagnon dans chaque bloc de 48 échantillons. Pour chaque fenêtre, les deux marges empiriques séparées sont identiques exactement. La structure conjointe change, donc la géométrie des paires apporte une information absente des statistiques marginales. Le bruit non nul rend le support de distribution généralement bidimensionnel ; une dimension locale estimée plus faible n'est pas la dimension physique exacte du processus. Label 1 = compagnon synchronisé, label 0 = compagnon permuté, pas de prétention causale.
- **LAG** : le compagnon suit un retard circulaire de trois slots, puis les deux flux sont renversés simultanément par blocs de 48 pour construire la seconde orientation. À chaque horizon les paires non ordonnées sont rigoureusement identiques. La flèche de retard est détruite si le véritable ordre n'est pas disponible. Les raccords de blocs sont des caractéristiques du générateur, pas des transitions physiques. La preuve d'alias vaut pour ce couple exact de mécanismes, pas un théorème que tout ordre est inutile ou indispensable.
- **NOVEL** : graphe périodique `y=g sin(2.7x)+ε` opposé à permutation, jamais utilisé pendant DEV/CAL ; transfert exploratoire, nul correspondant non qualifié.

## 2. Trois vues, C1–C8 sans fusion

| Vue | Caractéristiques et périmètre |
|---|---|
| U_LINEAR | Marges (dont range/IQR C1 descriptifs), corrélation instantanée |
| U_NONLINEAR | U_LINEAR plus dépendances non linéaires préspecifiées (|x|, x², sin, etc.) |
| U_GEOMETRY | U_NONLINEAR + métriques directes du nuage, chacune avec sa qualification |
| T_SIMPLE | U_LINEAR + lags 1/3/6 des deux flux, différences orientées et C4 autocorrélations descriptives |
| T_29 | T_SIMPLE + 29 champs historiques temporels, chaque statut/unité et catégorie séparés |
| T_SIGNED | T_29 + deltas signés intra-champ aux horizons successifs et flags d'opposition inter-familles (pas de soustraction entre unités) |
| J_SIMPLE | T_SIMPLE + dépendances non linéaires instantanées |
| J_FULL | J_SIMPLE + géométrie directe + 29 champs historiques |
| J_C2/C3/C5/C6 | J_SIMPLE + géométrie directe + uniquement la famille historique annoncée |

C1 et C4 restent des descriptions numériques, non des preuves de confinement/ralentissement critique. C7 est le contrat de nul, C8 celui de l'observation ; elles ne sont pas forcées à produire un ancrage numérique. `field_atlas.json.gz` contient les disponibilités des 29 et leurs familles, `geometry_atlas.json.gz` séparément les statuts des mesures du nuage, `pairs_atlas.json.gz` 78 288 lignes de contrastes orientés. Les valeurs individuelles restent dans les mondes synthétiques. `descriptive.json` expose les contrastes appariés par estimand et horizon (pas de moyenne entre ancres), et les décomptes d'opposition par familles. Le sous-échantillonnage du F3 direct S80 n'intervient pas pour 144 lignes. Le natif emploie le métrique euclidien brut; F3 S80 standardise les colonnes, donc pas d'identité numérique présumée. Le tri lexicographique du nuage fixe uniquement l'ordre des opérations flottantes, puis les mesures invariant à la permutation sont calculées ; aucune F3 temporelle sur ces lignes triées.

## 3. Résultats sur les 48 mondes HELD

| Vue | LR Brier ↓ | ExtraTrees Brier ↓ |
|---|---:|---:|
| U_LINEAR | .248800 | .232296 |
| U_NONLINEAR | .158086 | .132431 |
| U_GEOMETRY | .141406 | .129672 |
| T_SIMPLE | .137772 | .112041 |
| T_29 | .151875 | .141635 |
| T_SIGNED | .220265 | .212661 |
| J_SIMPLE | .040797 | **.008625** |
| J_FULL | .028628 | .030327 |
| J_C2 | .024245 | .013502 |
| J_C3 | .023852 | .012732 |
| J_C5 | **.021790** | .010776 |
| J_C6 | .025140 | .017454 |

**Géométrie du GRAPH.** Sur 24 mondes, ajout des mesures directes à U_NONLINEAR (qui inclut déjà les moments non linéaires) : LR .061099→.025552 (−58,18 %, IC99 du gain absolu [.02306,.05407]); ET .011154→.005781 (−48,17 %, [.00217,.00939]). Les deux modèles atteignent 100 % sur le lot nominal avec U_GEOMETRY. Inférer une dimension physique n'est pas justifié ; les mesures géométriques évaluent ici des différences de forme, dépendance et résolution à une échelle donnée. Le paquet géométrique inclut des descripteurs de distances et covariance : le gain ne peut pas être isolément attribué à LB ou TwoNN. À 144 points, LB natif 24/24 décroît en passant de permuté à synchronisé (médiane 2,0596→1,6550), LB F3 24/24 (2,0170→1,5821), TwoNN F3 seulement 16/24 décroît et TwoNN natif 12/24; PCA95 ne change dans aucun groupe (2→2). Distance q10 décroît 24/24, q90 augmente 23/24. Ces divergences de sens et d'amplitude restent visibles, ne sont pas moyennées et n'étiquettent aucun régime universel.

**Flèche LAG.** Pour chacun des 24 mondes HELD et chacun des trois horizons, les nuages et les sorties directes sont exactement égaux. Tous les modèles purement U retombent à 50 % en accuracy équilibrée sur les 48 observations. U_GEOMETRY: Brier .257260/.253563 ; T_SIMPLE .017979/.004474 (100 %, gains avec IC99 positifs). Le changement de sens est ici observable par la chronologie. Les variantes purement U ne peuvent pas le récupérer, indépendamment du classificateur, puisqu'une fonction déterministe ne sépare pas les mêmes entrées. Les séries restent dans les archives pour une vérification ligne par ligne.

**Vue conjointe.** J_FULL bat T_29 dans les deux modèles (−81,15 % LR et −78,59 % ET; IC99 positifs). Mais le **comparateur J_SIMPLE est meilleur dans ET**, et J_C5 améliore seulement LR. Le bénéfice de J_FULL par rapport à T_29 combine l'ajout des mesures instantanées non linéaires et des mesures directes ; il ne démontre pas l'apport propre des 29. T_29 aggrave T_SIMPLE en moyenne, et T_SIGNED dégrade encore T_29, pour les deux modèles (IC99 de gain négatif). Les quatre variantes de familles combinent géométrie et famille, donc ne constituent pas des ablations isolées attribuables à une seule classe ; leurs résultats montrent une fragilité au modèle (LR/ET). Aucune adoption de nouvelle agrégation, ni suppression d'estimateur. Résultats NOVEL du J_FULL .06815/.18448, J_SIMPLE .16403/.28175, U_GEOMETRY .13899/.19308 : piste locale exploratoire sans preuve de transfert général (16 mondes, mécanisme différent, pas de nul associé).

## 4. C7 et C8

Le max des écarts numériques conjoints préspecifiés (centrage/dispersion DEV) est comparé au nul CAL **dans chaque mécanisme**, selon un rang fini (24 groupes CAL, p_min=1/25). Nul GRAPH : permutation indépendante du compagnon dans les blocs ; LAG : compagnon indépendant sans couplage au premier flux. La règle ne distingue pas l'orientation par elle-même, mais teste la déviation de ce nul de simulation. FPR 1/48 (.02083, IC95 CP [.00053,.11070]), puissance 48/48 (GRAPH label1 et LAG deux labels, IC95 CP [.9260,1]); GRAPH 0/24 faux, LAG 1/24. La porte exige taux ≤.05 et borne supérieure ≤.12, pas une preuve empirique que le taux inconnu est ≤.05. Seul le mécanisme conditionnel stipulé est testé. Aucun nul généralisable à NOVEL ni preuve de contrôle fort sous hypothèses mixtes.

C8 : 22 185 sur 24 192 slots historiques numériques disponibles dans HELD (91,7039 %), avec statuts explicites. L'alias exact LAG révèle la limite du support. Une permutation cachée des correspondances entre flux du graphe synchronisé reproduit exactement l'observation étiquetée permutée. Si le vrai label reste 1, la perte moyenne de U_GEOMETRY monte à .64492/.82359 et de J_FULL à .65358/.65894. C'est un stress apparié sur les mêmes observations, pas une validation indépendante. La déclaration d'une synchronisation inconnue interdit l'interprétation signée du mécanisme physique ; ni le nul ni une grande exactitude nominale ne certifient la synchronisation.

**6/7 portes passent** (géométrie GRAPH, nécessité de chronologie LAG, J_FULL vs T_29, C7 FPR et puissance, C8 ; échec des signes supplémentaires). La séparation exacte est définitive pour le dispositif simulé seulement. Les gains locaux ne justifient pas une nouvelle version de V3.4.6, ni une preuve de TLog universel.

## 5. Audit et rejeu

Python 3.12, versions dans le résultat. Le ZIP comprend tous les mondes synthétiques, les codes, gels, calibrations, atlas, rapport et image SVG. Aucune donnée personnelle ou modèle pickle distribué. Empreinte du moteur V3.4.6 scellée dans GEL; récupérer le [fichier Python unique](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py), vérifier SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`, le déclarer par variable `TLOG_V346`.

```sh
sha256sum -c SHA256SUMS.txt
export TLOG_V346=/chemin/TLog_V3_4_6_Universel_Candidate.py
python study.py --replay --workers 1
cmp results.json results_replay.json
python audit.py
python descriptive.py
python figure.py  # facultatif, matplotlib
```

Rejeu complet du fit des 24 modèles (empreintes exactes), CAL et HELD, synthèse des atlas et résultat identique (SHA-256 `c5f2dbedbd7fa563bbbdeb4be9b254afaadf491b299a78b1e5a41f712a85c828`). Audit indépendant 162 684 assertions, 180 alias nuages et orientations temporelles aux trois horizons sur DEV/CAL/HELD, 8 mondes intégralement régénérés avec le moteur figé et comparaison exacte des atlas. Les résultats des mondes sont lisibles en JSON compressé. Pour recalculer de zéro, copier script et protocole dans un dossier vide avec moteur externe configuré, `python study.py --workers 2`, comparer aux archives sans écraser les originaux.

**Conclusion :** une géométrie de nuage synchronisé peut contenir un signal local utile, distinct de la chronologie et des marges ; aucune vue ne remplace une information indisponible. Les résultats dépendent de la structure et de la qualification de l'instrument, pas d'une simple dimension commune, et ne certifient pas de régime.
