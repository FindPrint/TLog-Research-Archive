# S81-C — Images dérivées et acquisition complémentaire : banc prospectif

## Question et limites

Une carte spatiale ou temporelle dérivée d'un flux déjà observé peut rendre une structure plus facile à apprendre par un modèle. Elle ne constitue pas une mesure supplémentaire : si Z=g(X), alors I(Y;Z|X)=0 pour tout échantillonnage fixé (sous les conditions usuelles de définition de l'information mutuelle). Une deuxième acquisition observant une autre composante du système peut en revanche apporter de l'information conditionnelle réelle.

Ce banc utilise exclusivement des données synthétiques, incluant une caméra **simulée**. La cible est une activation transverse construite dans le simulateur ; elle ne constitue ni diagnostic physique, ni vérité de phase, ni prediction de rupture future. Les familles DEV/CAL 0–2 et HELD 3–5 emploient des enveloppes longitudinales distinctes, avec angle et phase spatiale variables. La caméra mesure la composante transverse indépendamment avec son propre bruit et son propre éclairage; le second capteur temporel mesure la même composante longitudinale avec bruit indépendant. Le protocole prévoit exactement 256 scalaires mesurés par décision : capteur longitudinal 256, ou préfixe 128 + caméra 8×16 (128), ou préfixe 128 + autre capteur du même préfixe 128. Le coût physique, financier et temporel des instruments n'est pas modélisé. Le second capteur ne prolonge pas la fenêtre, c'est l'option redondante; le capteur 256 demeure le comparateur d'extension temporelle.

Les groupes sont des tirages indépendants, 192 DEV, 192 CAL et 192 HELD, trois familles par rôle, 32 positifs et 32 nuls par famille. Les familles sont réservées entières pour HELD, mais cela ne représente que trois familles synthétiques et ne permet pas d'inférer sur une population de dispositifs physiques.

## Représentations et comparateurs

- **numeric** : 256 observations, statistiques temporelles, ACF, spectre, différences, moments par bloc et quantiles ; baseline forte au sens des caractéristiques conventionnelles, non exhaustive (pas de réseau profond).
- **derived** : trois cartes 8×8 dérivées des mêmes 256 observations uniquement (micro — distances de blocs de la fin du signal; méso — transformées spectrales sur huit blocs; macro — huit fenêtres de 32 à 256 avec huit résumés). Ces cartes sont traitées comme tableaux numériques vectorisés, sans texte, annotations ni colorisation de l'image.
- **numeric_derived** : baseline + cartes, aucune acquisition en plus.
- **numeric_tlog** : baseline + sorties F3 qualifiées du monolithe V3.2.6 sur 64/128/256 points. Seuls les champs disponibles sont utilisés, les valeurs catégorielles de SpectralRegime ont deux colonnes dédiées; pas de moyenne des quatre classes. Cette branche conserve la distinction de types mais ne prétend pas valider H8.
- **numeric_camera** : 128 valeurs temporelles plus 128 pixels simulés; caractéristiques numériques des pixels, gradients et spectre 2D, avec même famille de modèles que les autres bras.
- **numeric_redundant** : 128 valeurs temporelles plus 128 valeurs d'un capteur redondant synthétique.

Deux familles de modèles préfixées : régression logistique L2 et régression logistique à 128 caractéristiques aléatoires de Fourier (RFF). La première varie en dimension effective selon le bras; RFF a exactement 128 caractéristiques projetées pour chaque bras. Les différences d'efficacité prédictive peuvent donc refléter l'encodage, la régularisation, la géométrie ou le nombre de paramètres ; aucune égalité stricte de capacité effective n'est revendiquée. Ce n'est pas un test CNN/vision-language. Les images PNG sont exclusivement des illustrations post hoc d'exemples fixes (indices 0 et 1), jamais utilisées pour ajuster les modèles ni dans l'évaluation.

## Calibrage et qualification

- **C7** : le score maximum sur les 12 modèles est calibré sur les 96 nuls CAL (absence d'activation transverse), avec rang conservateur fixé avant HELD ; en réserve sont rapportées les fausses alertes sur ces nuls et leur intervalle de Wilson 95 %. Il ne s'agit PAS d'un ensemble universel de modèles nuls (pas de test causal, IAAFT ou de dérive ici).
- **C8** : colonnes finies sur au moins 80 % de DEV, garde de dispersion numérique, imputation médiane DEV, standardisation DEV et écrêtage explicite. L'écart hors support est la fraction de colonnes non finies ou hors de l'intervalle élargi (10 %) DEV ; seuil 99,5 % réglé sur CAL. L'absence de qualification est rapportée, non confondue avec un nul ou une preuve de changement. Le seuil CAL peut atteindre le maximum ; l'abstention ne constitue donc pas ici un détecteur robuste hors distribution. Les risques conditionnels sont descriptifs.
- Critères : gain de Brier apparié >=0,01 pour chacun des deux modèles; borne inférieure 95 % bootstrap stratifié >0; permutation de signes à 9 999 répétitions, correction Holm sur les dix duels; gains de chacune des trois familles HELD strictement positifs. Les tests sont au niveau des groupes ; la permutation de signes repose sur l'échangeabilité du contraste sous l'hypothèse nulle, le bootstrap ne remplace pas une vraie réserve de familles ou appareils supplémentaires. Un succès est limité à ce simulateur. Aucun réentraînement HELD ni choix d'architecture à partir de HELD.

## Intégrité et rejeu

Le code et le protocole ont été hachés avant fit ; le fichier JSON des coefficients réels, transformations, C7/C8 et hashes DEV/CAL a été scellé avant la génération HELD, dans un ZIP de 210 765 octets (SHA-256 7970ece155f5c2719910b989ad2755d8340ebbb0b9d4845af27778da383f808e). Relecture indépendante confirmée avant autorisation HELD. Le moteur V3.2.6 reste intégralement inchangé ; SHA-256 0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636.

Rejeu dans un répertoire extrait, avec le monolithe exact provenant du dépôt et dépendances de environment.json :
```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiment.py fit --monolith /path/TLog_V3_2_6_Universel_Candidate.py --out replay_dev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiment.py held --monolith /path/TLog_V3_2_6_Universel_Candidate.py --out replay_held --frozen result/frozen.json
python audit.py
python replay_fit.py
python gallery.py
```
Le rejeu complet dépend des versions de Python/NumPy/SciPy/scikit-learn et des BLAS. L'archive conserve les matrices et prédictions pour contrôler directement les scores si une autre plateforme diffère numériquement. Aucune donnée individuelle ni tierce n'est incluse : source physique éventuelle et limites documentées dans source_feasibility.md.

## Résultats HELD (réserve intacte au gel)

| Bras | Brier LR | Brier RFF | Erreurs LR / RFF | Couverture C8 LR / RFF |
|---|---:|---:|---:|---:|
| numeric | 0.19459 | 0.21464 | 56 / 64 | 100.000% / 100.000% |
| derived | 0.22713 | 0.18697 | 54 / 58 | 100.000% / 100.000% |
| numeric_derived | 0.19541 | 0.19702 | 46 / 55 | 99.479% / 99.479% |
| numeric_tlog | 0.16620 | 0.20919 | 48 / 63 | 100.000% / 100.000% |
| numeric_redundant | 0.21081 | 0.21483 | 57 / 66 | 100.000% / 100.000% |
| numeric_camera | 0.05215 | 0.11708 | 15 / 30 | 96.875% / 96.875% |

| Comparateur → candidat | Modèle | Gain Brier | IC95% | p Holm | Réussite individuelle |
|---|---|---:|---|---:|---|
| numeric → derived | logistic | -0.03253 | [-0.07059; +0.00463] | 1.00000 | non |
| numeric → derived | rff128_logistic | +0.02766 | [-0.00490; +0.06055] | 0.27350 | non |
| numeric → numeric_derived | logistic | -0.00082 | [-0.02519; +0.02546] | 1.00000 | non |
| numeric → numeric_derived | rff128_logistic | +0.01761 | [-0.01016; +0.04478] | 0.42520 | non |
| numeric → numeric_tlog | logistic | +0.02840 | [-0.00153; +0.05801] | 0.21900 | non |
| numeric → numeric_tlog | rff128_logistic | +0.00545 | [-0.02256; +0.03389] | 1.00000 | non |
| numeric_redundant → numeric_camera | logistic | +0.15866 | [+0.11900; +0.20029] | 0.00100 | oui |
| numeric_redundant → numeric_camera | rff128_logistic | +0.09775 | [+0.06222; +0.13359] | 0.00100 | oui |
| numeric → numeric_camera | logistic | +0.14244 | [+0.10319; +0.18312] | 0.00100 | oui |
| numeric → numeric_camera | rff128_logistic | +0.09756 | [+0.06098; +0.13437] | 0.00100 | oui |

**Bilan : 4/10 portes élémentaires, soit 2/5 des duels complets.** Seule la caméra simulée passe avec les deux modèles, à nombre scalaire fixé, contre l’acquisition redondante et contre l’extension du capteur temporel. Le gain contre la redondance est de 0,15866 LR et 0,09775 RFF. Les cartes déterministes seules ou en ajout au signal, et les 29 champs aux trois fenêtres, ne satisfont pas les critères préfixés. Le gain local LR des champs TLog (0,02840, IC traversant zéro) ne valide pas une contribution générale. Les cartes peuvent demeurer utiles à l’audit humain sans être adoptées comme moteur de prédiction.

C7 : seuil global 0.97795494, 1/96 fausse(s) alerte(s) sur les nuls et 70/96 positifs au-dessus du seuil ; Wilson 95 % [0.00184; 0.05667]. La borne supérieure excède 5 %, donc ne démontre pas un taux général <=5 %. C8 : 186/192 observations qualifiées pour la branche caméra ; la couverture reste de 100 % sur de nombreuses branches, ce qui limite sa résolution pour l’abstention.

Les PNG descriptifs illustrent la différence entre rendu mathématique dérivé et observation indépendante simulée. Le fichier typed_field_order.json donne l’ordre des colonnes du panneau F3. Les moyennes par blocs du panneau micro sont un choix de représentation, non une moyenne des dimensions ou classes ; le signal brut est préservé.

La prochaine expérience indépendante devrait utiliser un instrument physique avec une deuxième mesure (RGB/géométrie ou caméra/flux) co-enregistrée et une vérité externe; comparer des budgets justifiés par la durée, la résolution et le coût, calibrer sur des nulls réalistes et réserver des appareils complets. Aucun de ces critères physiques n’est satisfait par le présent simulateur.

## Contrôles finaux

- Rejeu sur les matrices DEV/CAL archivées : ajustement exact des 12 modèles, du seuil C7 et des seuils C8.
- Rejeu HELD intégral (génération, extraction des champs, prédictions et scores, sans réentraînement) : quatre fichiers exactement identiques à l'octet près ; voir replay_held.json.
- Audit arithmétique séparé : 929 assertions (budgets, groupes, indépendance des familles réservées au sens de séparation d'identifiants, identité des cartes micro dérivées, scores, décisions, seuil nul, critères et hashes). Ce contrôle ne certifie pas la vérité d'un modèle physique ni l'équivalence de capacité des modèles.
