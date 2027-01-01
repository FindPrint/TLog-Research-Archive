# S107-A — Réplication indépendante et ablations géométriques

**Statut :** étude synthétique, prospective locale, hors du monolithe. V3.4.6 reste inchangée (SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`). Les 29 estimateurs, C1–C8 et la référence 4 sont préservés. Il ne s'agit ni d'une validation physique réelle ni d'une démonstration universelle de TLog.

## 1. Question et protocole

S106-B observait un gain de la géométrie directe dans un mécanisme GRAPH face à un comparateur non linéaire. S107-A cherche à départager **ce qui crée le gain** : un estimand de dimension locale, les distances, la covariance, une statistique non linéaire de dépendance déjà robuste, le temps, les 29 champs historiques ou leurs signes.

Le fichier `protocol.json` et le script `study.py` ont été scellés avant tout calcul (GEL.sha256). 36 mondes DEV (12 par mécanisme), 72 CAL (24 par mécanisme), 60 HELD (20 par mécanisme), 12 NOVEL hors mécanismes d'apprentissage (180 graines distinctes). Les paramètres et tirages sont nouveaux. Trois tailles emboîtées 48/96/144, **mêmes deux canaux et mêmes observations** dans toutes les vues ; elles ne sont pas trois répétitions indépendantes. Le code n'attribue pas de temps au nuage : le tri lexicographique est seulement une canonicalisation numérique. La chronologie de la série est celle déclarée par le simulateur (dt=1).

- **CUBIC** : relation `y=a(x³−3x)+ε`, AR(1) pour x, bruit additif, contre permutation du compagnon par blocs de 48. Les deux marginales sont exactement égales.
- **RING** : angles latents uniformes, deux mesures sinus/cosinus bruitées formant une structure non linéaire, contre compagnon permuté par blocs. Marginales exactement égales.
- **LAG** : y suit x avec retard de cinq positions en blocs circulaires de 48 ; l'autre étiquette est le renversement temporel de chaque bloc. Le nuage simultané de paires est exactement égal à chaque horizon. Aucun classificateur invariant à la permutation ne peut distinguer ces deux observations. La direction du retard n'est pas une causalité déduite du signal : elle est stipulée.
- **NOVEL** : cosinus non vu à l'apprentissage contre compagnon permuté. Transfert exploratoire, nul non calibré.

Les nuls CUBIC/RING sont des permutations indépendantes du compagnon et le nul LAG un compagnon décalé tiré d'un autre AR. Ils sont explicitement stipulés : aucune permutation automatique d'une série réelle ni nul physique général n'est justifié.

## 2. Représentations et ablations

| bloc | contenu |
|---|---|
| U_LIN | lecture transversale linéaire : stats marginales, C1 étendue/IQR (proxies seulement), corrélation |
| U_STRONG | U_LIN + Spearman, corrélations de transformations polynomiales/trigonométriques, distance correlation, HSIC normalisé à noyau gaussien |
| U_ALL | U_STRONG + quatre estimations de voisinage (LB/TwoNN natifs métrique euclidienne, LB/TwoNN F3 standardisation colonne), PCA95, quotient spectral de covariance, distances paires q10/q50/q90 |
| T_SIMPLE | U_LIN + retards 1/3/5/6/9, orientations signées, différences temporelles, C4 autocorrélation (proxy) |
| T_29 / T_SIGNED | T_SIMPLE + 29 champs historiques F3 chronologiques, puis signes et changements de statut |
| J_BASE | U_STRONG + lecture temporelle simple |
| J_GEO | J_BASE + bloc géométrique direct |
| J_FULL / J_SIGNED | J_GEO + 29 historiques, puis signes/contrastes |

Les neuf descripteurs directs numériques (5 estimands historiques adaptés au nuage, ratio covariance, trois quantiles de distance) et le bloc des trois distances sont ajoutés isolément à U_STRONG et chacun est retiré d'U_ALL. Les **29** entrées temporelles sont ajoutées une à une à J_GEO puis retirées une à une de J_FULL ; on teste aussi C2/C3/C5/C6 en bloc séparément et C1/C4 proxies par retrait. C7/C8 restent des qualifications, pas un score de régime. Aucun regroupement ne moyenne des grandeurs hétérogènes ; chaque champ, disponibilité et statut catégoriel restent séparés. Les signes sont pris entre horizons pour le même champ, puis les couples opposés sont explicitement orientés. PCA95, quotient spectral, dCor, HSIC et les dimensions de voisinage ne sont pas des mesures interchangeables de dimension physique.

LR (logistique régularisée L2, C=.1) et ExtraTrees (64 arbres, réglages fixes) ; ajustement DEV seulement, median/IQR appris uniquement DEV, valeurs indisponibles imputées à médiane DEV pour le modèle avec statut séparé ; ceci ne remplace ni les observations ni les ancres. 196 modèles gelés avant toute génération HELD/NOVEL, empreintes de modèles, calibrations, scores nuls dans `preheld_seal.json` et `calibration.json`. Les modèles sont recalculables, pas redistribués sous forme pickle.

98 contrastes préspécifiés × 2 apprenants = **196 tests**. Chaque contraste consiste en gains Brier appariés au niveau monde, direction unilatérale, signe exact binomial avec égalités exclues et correction Holm sur l'ensemble, sans présélection par résultat. Sous l'hypothèse de probabilité de gain conditionnelle au signe non nul ≤ 1/2 dans chacune des strates, les mondes indépendants donnent un test conservateur du signe. Ce test vise une probabilité d'amélioration, pas la moyenne du Brier. La porte demande en plus ≥5 % d'amélioration moyenne relative dans les deux modèles. IC99 bootstrap de moyennes par mondes stratifiés (10 000 répétitions) **descriptifs non simultanés**. Aucun choix de sous-groupe après résultats. Les ablations géométriques sont sur 40 mondes non linéaires ; le contraste chronologie sur 20 LAG ; les autres sur tous les 60.

## 3. Résultats réservés, toutes les comparaisons principales

| contraste | LR Brier avant → après | ET Brier avant → après | porte deux modèles |
|---|---:|---:|---|
| U_LIN → U_STRONG (40 non linéaires) | .245559 → .096612 | .230568 → .059705 | oui, Holm < .000002 |
| U_STRONG → U_ALL (40 non linéaires) | .096612 → .083704 | .059705 → .059430 | non, Holm 1 chacun |
| U_ALL → T_SIMPLE (20 LAG) | .281555 → .007834 | .262484 → .014431 | oui |
| T_SIMPLE → J_BASE (60) | .174165 → .077670 | .170966 → .052509 | oui |
| J_BASE → J_GEO (60) | .077670 → .061752 | .052509 → .048493 | non |
| J_GEO → J_FULL (60) | .061752 → .069647 | .048493 → .071835 | non |
| J_FULL → J_SIGNED (60) | .069647 → .089318 | .071835 → .165842 | non |
| T_29 → J_FULL (60) | .170596 → .069647 | .187262 → .071835 | oui |

La forte base non linéaire produit une amélioration de 60,66 % (LR) et 74,11 % (ET) sur les 40 mondes CUBIC/RING. **Le gain additionnel de géométrie S106 ne se confirme pas** : LR +13,36 % et ET +0,46 %, tous deux Holm = 1. Changements de représentation, aucun nouvel accès à des mesures. Le meilleur modèle descriptivement global du trio conjoint de base / géométrie / complet est J_GEO, mais le gain vs J_BASE ne franchit pas la correction (LR p=.09592 et ET p=1). Pas de promotion.

### Ablations directes et historiques

Dans la figure `S107_A_ablations.svg`, « + » compare ajout vs U_STRONG et « − » mesure le bénéfice de conserver le bloc dans U_ALL par rapport à son retrait (gain positif dans les deux cas = bénéfice du bloc). Ces IC99 de moyenne restent descriptifs, les p Holm figurent dans les résultats.

Parmi dix ajouts géométriques individuels (distances en bloc comprises) et dix retraits, **aucun** ne franchit les deux modèles. Le ratio de covariance ajouté seul donne LR .096612→.090884 (5,93 %, 34/40 mondes gagnants, p Holm .000786), mais ET se dégrade à .074778 (−25,24 % en gain relatif). Le résultat est dépendant de l'apprenant. L'ajout des trois quantiles ensemble donne +4,12 % LR et +11,60 % ET, sans porte commune ; LB natif seul +8,80 % LR/+1,06 % ET, non confirmé ; PCA95 +1,32 % LR/+6,31 % ET, non confirmé ; F3 LB +6,50 % LR/−7,01 % ET, non confirmé. Aucun avantage général de dimension ou d'une métrique.

Parmi les 29 ajouts historiques isolés, 17 ont un gain Brier moyen brut LR et 28 ET, mais aucun couple ajout/retrait individuel ou famille entière ne franchit les deux modèles sous Holm. Le gain brut n'est pas une preuve de valeur indépendante. Le modèle conjoint avec les 29 ajouté à J_GEO dégrade les deux (−12,78 % LR, −48,13 % ET), puis les signes supplémentaires aggravent encore le Brier. Les comparaisons élémentaires sont toutes dans `summary.json` et `results.json`; pas de score moyen des 29 ancres.

### Ordre et transfert

Sur les 20 mondes LAG, chaque paire de nuages est exactement identique. Les prédictions U sont égales conditionnellement au monde (accuracy 50 %), tandis que T_SIMPLE différencie les deux orientations (100 %, 20/20 gains dans chaque apprenant, p Holm=.000182). Un renversement temporel caché de l'instrument remappe les étiquettes à observations inversées et porte le Brier T_SIMPLE à .907624 LR et .793298 ET. Aucune méthode ne peut établir une orientation physique si le sens de l'horloge est caché. C8 qualifie l'observabilité, et ne peut corriger un mensonge instrumental.

Sur les 12 mondes NOVEL, U_STRONG vs U_ALL atteint .155712→.116806 LR et .140277→.073715 ET ; ce **gain exploratoire** s'observe sur un mécanisme non appris, sans null CAL, sans test confirmatoire préfixé, et n'annule pas le résultat primaire. Une nouvelle réplication devrait cibler l'effet sans sélection post hoc.

## 4. C7 et C8

C7 : rang du maximum de déviations, médiane/IQR DEV par mécanisme, rang CAL (24 calibrateurs), pas de p-valeur de loi universelle. Seuil .05 ; FPR 4/60 (6,67 %, CP95 [.01846,.16199]) et puissance 20/60 (33,33 %, CP95 [.21687,.46687]). Toutes les fausses alertes sont CUBIC (4/20) et les 20 vraies positives également ; LAG et RING 0/20 puissances selon cette règle, alors que le classificateur par temps peut isoler l'orientation LAG. La porte de FPR et celle de puissance échouent distinctement. Ces proportions empiriques ne constituent pas une preuve contre le niveau marginal du rang sous hypothèses, mais justifient de **ne pas adopter ce nul ou score**.

C8 : 27 724/30 240 slots historiques numériques qualifiés, 91,68 %. 20 aliases de nuages LAG réservés, 40 aliases de marges non linéaires réservés ; les 168 comparaisons de fenêtres LAG sur toutes les partitions sont exactes. 3 240 batteries demandées, 2 328 distinctes (cache exact par monde), 93 960 entrées des 29 champs. Atlas champs, géométrie et oppositions orientées : 5 245 / 810 / 111 840 entrées d'agrégats. Aucun ordre linéaire des classes n'est déduit.

**Deux portes sur sept passent : chronologie, C8.** Les autres échouent : géométrie additionnelle, 29 historiques, signes, FPR et puissance C7. Les comparaisons auxiliaires U_STRONG et J_BASE sont favorables, ce n'est pas la validation d'une ancre universelle. La fonction Tlog n'est pas modifiée ; un gain prédictif local ne justifie pas R=4 ni une interprétation physique.

## 5. Rejeu intégral et portée

Core publié à part, [V3.4.6 autonome](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py). L'archive contient tous les mondes synthétiques et atlas, aucune donnée individuelle humaine, pas de pickle. Les matrices de modèles ne sont pas monolithe ni dépendance additionnelle. Les cibles sont générées par le protocole, pas des observations biologiques ou physiques.

`audit.py` : 220 852 assertions, recalcul indépendant de Brier, p-values binomiales rationnelles, Holm, dCor via matrice de centrage, covariance et distances, nuls, atlas, 168 aliases, 168 orientations de score concordantes et huit mondes régénérés complètement. Les résultats et refits reproduits à l'octet près, à versions numériques constantes (cf. fichier environnement dans résultat JSON). Les 196 tests ont été contrôlés, pas sélectionnés.

```sh
sha256sum -c SHA256SUMS.txt
export TLOG_V346="/chemin/TLog_V3_4_6_Universel_Candidate.py"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python study.py --workers 1 --replay
cmp results.json results_replay.json
python audit.py
python summary.py
python descriptive.py
MPLCONFIGDIR=/tmp/s107a-mpl python figure.py
```

Pour régénérer les données (plutôt que lire les mondes conservés), copier uniquement `protocol.json`, `study.py` dans un dossier propre et exécuter sans `--replay`; la comparaison des empreintes est possible avec les originaux. Aucun remodelage du moteur gelé, aucune conclusion clinique. Les figures et les sorties sont transparentes sur les hypothèses, et les tests multiples restent dans les résultats complets.

**Conclusion.** Une lecture conjointe des dépendances non linéaires et de la chronologie est utile relativement aux comparateurs linéaires de ce banc ; les estimations de dimension supplémentaires ne démontrent pas un gain général face à une base robuste. Le transversal sans chronologie identifie une structure de dépendance, mais pas une direction temporelle lorsqu'il existe un alias exact. C7/C8 et la référence 4 restent des hypothèses conditionnelles, et V3.4.6 reste gelée.
