# S86 — Atlas dimensionnel 1D–10D et réseau des régimes

**Statut : campagne scientifique indépendante, résultats non évalués par les pairs.** Les quatre bancs A–D ont été gelés avant la réserve indépendante : scripts, protocoles et ajustements déposés en sauvegarde privée, quatre ZIP relus à l'octet près avant ouverture. Le monolithe V3.3.0 candidat demeure intact (SHA-256 `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3`). Les versions de référence, les textes de théorie et l'ancien contrôle S45 ne sont pas modifiés.

## Synthèse des volets

| Volet | Réserve | Résultat | Limite |
|---|---:|---|---|
| [A — Géométrie](A_geometry/README_S86_A.md) | 112 groupes, 672 vues | 14/24 critères ; MAE macro Levina–Bickel F3 .749→.283 et .742→.277 après ajustement DEV | Exactitude de classification autour de 4 seulement 50–57,5 % selon cas ; projection +29 non supérieure |
| [B — Régimes dynamiques](B_dynamics/REPORT.md) | 267 groupes, 2 163 batteries | 2/8 critères ; gain local pour bornage, chaos et franchissement de gain | Trois cibles sur huit, pas de généralisation. 81 alias exacts et forte dépendance au plongement. Incohérence de trois labels ralentissement 1D dans chaque partition conservée et sensibilité post-HELD séparée |
| [C — Dimension spatiale et interaction](C_reference/REPORT.md) | 180 groupes, modèles quartique/sextique/octique | 4/6 critères. Quartique r=4 RMSE .00806 vs r=3 1.37825 ; r libre DEV=4.000123 | Pas de transfert : r=3 pour p=6, r=8/3 pour p=8 ; stabilité indépendante du signe (exactitude équilibrée 1/3). Ansätze contrôlés, pas donnée expérimentale réelle |
| [D — Observabilité/acquisition](D_observability/REPORT.md) | 240 mondes, 480 labels appariés | Erreurs redondant 50 % contre complémentaire 6,875 % ; gain absolu 43,125 points, IC groupé [40,0 ; 45,833] | Nulls conservateurs éliminent également tous vrais dépassements. Inversion instrumentale cachée : 93,125 % d'erreurs malgré qualification déclarée |
| [E — Atlas analytique](E_analytic/REPORT.md) | Identités exactes | 420 cellules, 119 705 assertions rationnelles | Couleur du score ≠ preuve de régime ; plusieurs trajectoires locales ont une même intégrale finale |

Les critères des volets mesurent des propriétés différentes ; **ne pas additionner leurs nombres pour produire un taux de validation universelle**. Toutes les réserves sont synthétiques ou analytiques, avec familles/configurations transférées à l'intérieur de modèles déclarés ; aucun résultat ne constitue une réplication physique expérimentale indépendante.

## Lecture scientifique

1. La dimension spatiale, la dimension intrinsèque du support, la dimension de plongement, la dimension effective issue d'un ajustement et le budget d'acquisition sont des grandeurs distinctes. Les cartes 1D–10D doivent garder ces axes séparés. La meilleure calibration F3 Levina–Bickel dans les familles HELD du banc A est un résultat métrologique local, non une nouvelle étiquette physique.
2. L'organisation naturelle des réponses peut changer avec le capteur, même quand la dynamique est intacte. À D=4 fixé, TwoNN varie fortement entre rotation et expansion. Un changement de m à signal fixe a fait franchir 4 à Levina–Bickel dans 30/35 cas et à TwoNN dans 29/34 cas du banc B. C1–C6 sont axes simultanés, non classes exclusives. C7/C8 restent transversaux.
3. Pour l'ansatz radial du banc C, le couplage d'ordre p induit une pente `(p/2−1)(D−2p/(p−2))` ; le zéro canonique r(p)=2p/(p−2) est dépendant de l'interaction. Le logarithme de taille physique fonctionne dans les conditions déclarées. Le nombre de lignes n ne doit pas être substitué au rapport d'échelles physique. La référence originale 4 reste une hypothèse falsifiable hors du cas quartique déclaré.
4. L'information nouvelle peut provenir d'une acquisition complémentaire, non d'une transformation déterministe des mêmes observations. Les alias exacts et le défaut de nulls du volet D interdisent de convertir l'avantage opérationnel de prédiction en validation générale de C7/C8.
5. L'égalité d'une intégrale d'échelle cache parfois des trajectoires distinctes ; la cartographie micro/méso/macro doit préserver sens local, supports, masques, incertitudes, et qualifications de domaine. Les projections et graphiques illustrent les données déjà mesurées et ne sont pas des sources indépendantes.

## Livrables et séparation logiciel/recherche

[Carte des axes](../../docs/s86/CARTE_DIMENSIONNELLE_C1_C8.md) · [Preuves et manifeste](ASSETS.md) · [Diagnostic S45](S45_portability/REPORT.md).
Aucune nouvelle version du monolithe ni nouvelle loi physique adoptée. Les expériences et leurs sources sont séparées de l'outil. Les données synthétiques et scripts complets sont dans les ZIP dédiés. La sélection Git contient des résumés, rapports, protocoles, code et visuels, pas tous les journaux et données intermédiaires.
