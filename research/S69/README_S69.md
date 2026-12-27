# S69 — falsification décisive et métrologie
**Rapport consolidé des cinq bancs ; protocole principal et résultats négatifs conservés.**

Le monolithe actif V3.2.5 candidate R3 (SHA-256 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`) et les deux textes théoriques restent intacts. Le protocole principal S67-C-P0, proposé et archivé avant S69, fixe V3.2.4 comme référence expérimentale historique ; le contrôle de parité F3 sur 24 batteries DEV a retrouvé 696 champs/supports/statuts identiques dans V3.2.5. Ce choix conserve le protocole originel sans changer silencieusement la version utilisée.
Aucune donnée individuelle humaine, aucun nouveau système physique mesuré ; tous les nouveaux résultats sont analytiques ou issus de simulations. Les études répétées par vue, par estimateur ou par modèle ne constituent pas autant de réalisations indépendantes.

## C — forme de taille, référence et instrument
- 336 groupes DEV et 560 HELD dans quatre mondes construits par une loi connue. La sélection DEV retrouve la bonne forme et référence dans les quatre cas ; 12/12 sous-critères passent sur les tailles réservées. RMSE log/r4 .08233, D seul .22961, meilleur concurrent faux (saturation/r4) .09153. Les autres lois gagnent lorsqu'elles produisent les données : linéaire/r2, racine/r6, saturation/r3.
- Ce test de capacité à récupérer un mécanisme **imposé**, avec D et L déclarés et indépendants, ne démontre pas ce mécanisme dans la nature.
- 84 trajectoires OU indépendantes au sein de cette banque (36 DEV/48 HELD), 1 680 vues. 0/60 duels exploratoires atteignent 10 % de gain contre D vrai seul (comparateur oracle, donc non équitable en matière d'information disponible). Même acquisition, m6→3 change le signe LB 48/48 et TwoNN 47/48 ; même n, durée ×2/cadence ÷2 : LB 17/48, TwoNN 14/48. À D=4 spatial, 40/40 LB direct négatifs ; m12, 38/40 positifs. La dimension locale du support du plongement stochastique n'est pas nécessairement D latent.
- Référence 4 : T_r=(d-r)ln(n). Si n>1 et d reste fixé, n ne change que l'amplitude. Si la base contient d ln(n) et ln(n), T est une combinaison linéaire exacte (rang inchangé). À n fixe, les scores centrés des différentes références sont collinéaires. Une contrainte prédictive reste possible sans information indépendante.
- 30 240 cellules de transformations et 135 contrôles d'API de pondération (pas des groupes indépendants). Multiplication uniforme des poids normalisés ne doit rien changer. La fenêtre temporelle w et les poids de dimension/taille sont distincts.
- 5/5 fichiers scientifiques rejoués exactement ; contre-audit indépendant des 148 modèles, 12/12 critères des lois, 0/60 duels OU. **Limite révélée par l'audit :** les plages de graines entre la banque de lois et la banque OU se recoupent (36 loi DEV/OU DEV, 18 loi DEV/OU HELD, 24 loi HELD/OU HELD). Les séparations DEV/HELD restent strictes séparément, modèle de chaque banc indépendant de l'autre, mais les banques ne doivent pas être regroupées comme des réalisations conjointement indépendantes. Ce recouvrement est conservé, pas réparé après observation.

## E — horizons prospectifs
48 DEV et 48 HELD, deux familles synthétiques, 864 batteries F3, 126 modèles figés, 6 048 prédictions HELD. Neuf orientations 4,8/9,6/19,2 s entre fenêtres passées et cibles réellement futures, budget commun de deux mesures par slot. Les horizons et supports sont des tâches distinctes, pas des interventions causales.
| Comparaison à coût égal | Ridge MAE | ExtraTrees MAE |
|---|---:|---:|
| Réplication instrumentale même projection AA2 | 1,4988 | 1,2629 |
| Capteurs complémentaires AB | 1,4187 | 1,1376 |
| AB + 29 | 1,7717 | 1,2009 |
| AB moyenne des deux lectures | 1,3335 | 1,2429 |
| AB + C1–C3 | 1,6257 | 1,1890 |
| AB + 29 + contrastes | 1,8150 | 1,1755 |

0/4 portes confirmatoires. AB améliore localement AA2 de 5,35 % et 9,92 % (les intervalles incluent zéro, Holm .5607 et .1528). Ajouter 29 dégrade. La moyenne AB est plus favorable à Ridge, moins à ExtraTrees : il s'agit d'un mélange des mesures, **pas d'une moyenne de dimensions hétérogènes**. C4 et les contrastes ne valident pas une contribution spécifique. Toutes les orientations conservées. 288/288 cibles recalculées identiques ; absence de fuite testée ; 7/7 fichiers scientifiques rejoués exactement. Les bruts synthétiques sont publics ; le checkpoint modèle privé n'est pas nécessaire pour le rejeu.

## B — dimension géométrique et dynamique
100 groupes géométriques distincts (40 DEV, 60 HELD), 1 800 vues, dimensions D=2, 3,5, 4, 4,5, 6 sur cubes et produits Cantor symétriques. D0=D1=D2=0,5 pour le Cantor uniforme de rapport 1/4 par la mesure équimassique. La vérité est asymptotique du modèle, les échantillons sont finis à 20 niveaux. Sept mesures séparées, aucun calcul d'une dimension moyenne inter-ancres.
- Précision |d−D|≤0,5 sur au moins 80 % des profils : 7/10 cellules famille×taille conformes LB, 8/10 TwoNN, 2/10 D1 et D2. À n=512, LB biais +0,012 à D3,5, −0,619 à D6 ; TwoNN −0,057 et −0,772. Le PCA95 entier ne constitue pas un estimateur fractal malgré les bons chiffres dans une bande ±0,5.
- Même nuage, n512, permutation : LB invariant, TwoNN signe inversé 7/60 et valeurs modifiées 100/100 sur tous groupes par le cap/stride. Anisotropie bi-Lipschitz sans changement de D asymptotique : LB signe modifié 24/60, PCA95 48/60. DeuxNN refuse les duplications à n256 mais plus à n512 (stride2 retire les paires) ; LB refuse 200/200 vues dupliquées.
- Références 2, 4, 8 : aux mêmes 60 vues n512, LB positif 58, 24, 0 respectivement. La manipulation ×2 de d équivaut algébriquement à ÷2 de la référence pour le signe. Les seuils nuls locaux DEV, faibles effectifs, ne démontrent pas un contrôle global des faux positifs.
- Complément 16 DEV +24 HELD, distinct, dynamique construite sur tore D=4. Rotation isométrique, exposant 0, et application doublante, exposant ln2 par itération (même mesure invariante). LB positif 12/12 rotation et 0/12 doublante : exactement inverse de l'interprétation naïve « d>4 = chaos ». TwoNN positif 0/12 rotation et 2/12 doublante. ACF1 et énergie des différences distinguent les 24 cas à seuil DEV ; MaxLyapunov sur projection 1D 12/24. Ce n'est ni une règle universelle inverse ni une mesure d'une phase physique ; il s'agit d'un contre-exemple construit à une équivalence géométrie/dynamique.

Effort total B : 140 groupes, 1 960 vues de nuage, 200 batteries temporelles retenues plus 40 diagnostics redondants. Six groupes et scores rejoués exacts. Première erreur syntaxique et correction avant toute donnée conservées.

**Nuance du contre-audit B :** les seuils pour tri/bruit/projection réutilisent la distribution des différences sous permutation DEV. Ils ne sont pas des nuls spécifiques à chacune de ces transformations, et aucune fréquence de rejet ne doit être lue comme une calibration de ces familles. Le contre-audit a recalculé 70 cellules de précision, 1 050 cellules de référence et 84 contrastes, puis reproduit intégralement les deux calibrations et deux fichiers de scores.

## A — métrologie individuelle, C4 et nuls
48 groupes indépendants, 960 batteries F3 et 480 natives, 41 760 objets champ/état/support. Trois nuls paramétriques exacts dans le modèle (IID, AR(1) stationnaire et sinus à phase aléatoire), alternative logistique comparée à AR. B19, score signé/égalité incluse, rang global. Aucune assertion de validité de IAAFT sur dépendance temporelle ou de nul universel.
- 0/12 F3 et 0/6 natifs pour chacune des familles nulles **et** l'alternative. Bornes supérieures Wilson 95 % des zéros .2425 et .3903 : aucune démonstration d'un FPR≤5 %. Rang global saturé, diagnostic post-gel : minimum p=.30 avec 6 à 15 tirages ex aequo au maximum parmi 20. Plusieurs champs isolés distinguent logistique vs AR (notamment TwoNN/LB/SampleEn), mais sans correction globale ils ne constituent pas des alertes validées.
- Les 1 440 batteries donnent exactement Hurst+DFA_Dim=2 et SpectralDimensionBruteInfo=(5−SpectralBeta)/2. Cela ne démontre pas que toute C4 soit redondante. La qualification de disponibilité est observée séparément, sans imputation physique.
- Prototypes Theiler W=0,2,8,16 sur indices originaux. W0 concorde numériquement sur la même géométrie pour 32 TwoNN (écart max 2,66e−15), 32 LB exactes, 48 SampleEn exactes ; 16 sinus non comparables aux voisins. Variation absolue médiane W0→16 : .166, .113, .00759. Aucune largeur universelle n'est qualifiée.
- D2 actual_value_match 960/960 F3 et 480/480 natif, y compris les refus ; support et oracle de slots vérifiés ; 8/8 préfixes invariants quand seul le suffixe change, mais 8/8 D2 intégral changent. SampleEn historique invariant sur les 8 témoins examinés, ce qui n'établit pas l'invariance sur tous les jeux.
- Deux rejeux de groupes exacts. Ne pas transformer les prototypes en nouveaux réglages par défaut, ne pas choisir une statistique après réserve.

## D — test principal proposé en S67-C, exécuté en S69
144 groupes FIT et 72 CAL sur tore/cube ; 216 HELD distincts (sphère et produit de sphères, 108 par famille, 108 par label). Les deux familles de test et λ diffèrent du DEV. Dimension locale D=q connue, L copies non observées, dynamique du premier mode λ spécifiée indépendamment. Les vues appariées, projections, périodes et duplications ne sont pas des observations indépendantes. Le protocole original S67-C-P0 reste archivé ; les détails exécutables et modèles sont gelés avant l'ouverture de la réserve. L'exécution du stress λ=0 sphérique a un premier mode nul, pas une indépendance IID (le pas est tangent à l'état précédent), et le bloc A du produit de sphères conserve λ=.5. Le stress IID annoncé n'a pas été exécuté ; cet écart concerne le stress secondaire et n'est pas requalifié en succès. Pas de preuve de phase physique.

| Porte préétablie | Plus faible gain Brier (comparateur - candidat) | Couverture | Holm | Décision |
|---|---:|---:|---:|---|
| P1 : 29 lectures séparées vs fusion et meilleur champ DEV | −0,016869 | 100 % | 1 | Échec |
| P2 : deux capteurs complémentaires vs redondants et meilleur fixe DEV | −0,093941 | 100 % | 1 | Échec |
| P3 : référence 4 et logarithme vs alternatives/ base | −0,001461 | 100 % | 1 | Échec |

**0/3** critères confirmatoires, y compris la qualification géométrique P3 (échouée). Ces critères d'intersection doivent tous résister aux comparateurs préfixés ; il ne suffit pas de sélectionner une amélioration locale. La limite de gain préfixée de 0,01 n'est pas atteinte par les trois portes; la NLL s'aggrave face à au moins un comparateur dans chaque porte. La règle d'arrêt interdit la réutilisation de cette réserve pour rechoisir la référence, forme, modèle, ou seuil. Le contre-audit a vérifié indépendamment les 251 empreintes du gel final, les 216 groupes équilibrés, les 32 contrastes et leurs statistiques/bootstrap/Holm, et l'échec de la qualification géométrique. Limite : la correction résiduelle DEV utilise des résidus de base issus de plis croisés, sans validation croisée imbriquée de second niveau ; la faisabilité DEV peut donc être optimiste. Aucun accès aux labels HELD par le modèle n'a été démontré.

| P1 (même AB et même base, capacité linéaire contrôlée) | Brier HELD | Erreurs |
|---|---:|---:|
| 29 séparés S29 | .128507 | 34/216 |
| Fusion calibrée M29 | .130297 | 39/216 |
| Katz, choisi DEV | .111637 | 29/216 |
| 3 ancres séparées S3, secondaire | .128339 | 33/216 |
| Fusion des 3 rangs M3, secondaire | .136657 | 38/216 |
| C1–C3, secondaire | .129517 | 34/216 |
| C1–C3 + C4 unique non redondante | .129204 | 34/216 |

S29 gagne .00179 contre M29 mais perd .01687 contre le choix DEV Katz (et NLL moins bonne que les deux). S3 gagne .00832 face à M3 : descriptif, inférieur au gain minimal .01, ne démontre pas une différence de dimension physique. C4 complète gagne .00101 face à C123, dédupliquée .00031, aucune supériorité confirmatoire.

| P2 (256 lectures physiques à coût égal) | Brier | Erreurs |
|---|---:|---:|
| A256 | .153717 | 53/216 |
| AA2 | .192076 | 60/216 |
| AB | .135018 | 35/216 |
| BB2 | .088871 | 15/216 |
| B256, choisi DEV | .041077 | 0/216 |

AB bat AA2 mais non BB2 ni le meilleur capteur fixe B256. Le résultat s'explique par le mécanisme construit, notamment dans la famille produit où la cible est portée par B ; ce n'est pas une preuve de supériorité universelle de B ou du coût de mesure. Les 24 paires alias construites avec mesures A identiques et labels opposés ont 24/24 prédictions identiques, risque .50 et Brier .285501 (oracle minimal .25 dans ce scénario). Les copies numériques n'ont pas été comptées comme acquisition nouvelle. Les tailles et horizons sont distincts ; court→long et long→court restent des généralisations de support, et non des prédictions du futur (contrairement au banc E). Parmi 99 pseudo-regroupements, 33 égalent ou dépassent les quatre classes pour S4, résultat secondaire. La prédiction à partir de la dimension vraie q/L seule a un Brier de .25 et le signe q−4 fait 108 erreurs sur 216 ; q et λ ont été croisés par construction. Le meilleur gain dans les 27 comparaisons P3 individuelles est seulement .000379. DeuxNN change de signe à cadence ÷2 dans 34/216 et 39/216 cas selon le flux. Le rejeu du protocole principal a reproduit 8 groupes et 8 nuages, 2 480 objets/champs et 7 011 contrôles de gains et inférence. L’échec d’un diagnostic secondaire de sérialisation numpy.int64 est conservé : R1 corrige uniquement la sérialisation, pas les calculs ni le gel.

## Conclusion scientifique et décision d'arrêt
La récupération de la bonne loi lorsqu'elle existe dans le générateur est une vérification positive du protocole, pas de l'universalité de l'équation. La formulation testée du régime TLog, la spécificité de 4 et la valeur ajoutée du désaccord déterministe ne sont pas confirmées dans le test principal. Les cas de dimension 4 commune et dynamique opposée, de permutation/cadence/plongement, et de copie identique fournissent des contre-exemples aux interprétations automatiques. La paire de mesures réellement complémentaires peut aider localement, mais ne bat pas systématiquement une meilleure mesure fixe à budget égal, et son bénéfice est un phénomène d'acquisition non propre à TLog.

Décision : ne pas relancer une chasse aux seuils sur ces données, ne pas modifier le monolithe ni les textes théoriques à partir de ces résultats. Si une future recherche est autorisée, partir d'une grandeur dynamique physique indépendante, d'un jeu réellement nouveau et de métriques de résolution et support définies avant la mesure, plutôt que multiplier des variantes de l'équation existante. Les résultats négatifs, limites et refus sont destinés à la diffusion avec leurs archives et le manifeste d’intégrité. Aucun résultat ici ne valide un usage diagnostique, une causalité ni une nouvelle phase.

### Piste théorique distincte : rotation et régime dynamique
Le contre-exemple du tore suggère de ne pas définir la saturation par d<4, ni la divergence par d>4. Une dynamique peut être confinée tout en amplifiant des perturbations (chaos borné), ou tourner sans exposant positif. Une éventuelle recherche ultérieure sur des rotations couplées ou perturbées devrait mesurer séparément l’enveloppe/confinement, la transition critique (paramètre et observable de contrôle déclarés) et l’amplification des perturbations (exposants, échelles temporelles et mesures indépendantes). Il ne s’agit pas d’une révision de la théorie actuelle ni d’un banc supplémentaire réalisé en S69.
