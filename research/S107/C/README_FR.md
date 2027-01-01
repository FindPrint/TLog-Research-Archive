# S107-C — Géométrie transversale sur images statiques OptDigits

**Statut :** étude descriptive/prédictive sur un benchmark réel de reconnaissance de chiffres. Une étiquette d'écriture n'est ni une classe physique, ni une transition, ni une variable clinique. Aucun temps n'est reconstitué. V3.4.6 reste gelée, les 29 estimateurs sériels et la théorie originale C1–C8 sont conservés.

## Provenance et hypothèses

[Optical Recognition of Handwritten Digits, UCI](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits), E. Alpaydin et C. Kaynak (1998), DOI [10.24432/C50P49](https://doi.org/10.24432/C50P49), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). La notice officielle donne 43 auteurs : 30 contribuants au fichier d'entraînement et 13 autres au fichier de test. Chaque ligne décrit une image de chiffre normalisée initialement à 32×32, résumée par 64 blocs non superposés 4×4. Un nombre entier de 0 à 16 indique le nombre de pixels allumés dans le bloc. Code de classe de 0 à 9.

Les fichiers officiels sont des CSV sans en-tête : 3 823 lignes TRAIN, 1 797 TEST, 65 colonnes. Le contrat de forme, valeurs entières et domaine, et les effectifs par classe ont été vérifiés. Le protocole et le code ont été scellés avant téléchargement des données. Les 32 modèles et transformations ont été entraînés exclusivement sur TRAIN; leurs empreintes incluant les prédictions TRAIN et paramètres de normalisation ont été scellées avant téléchargement du TEST. La synthèse est générée en refaisant exactement ces modèles, puis vérifie leurs empreintes avant la lecture du fichier test. Ce benchmark public ancien est un lot réservé dans notre procédure, non une expérience prospective privée ni une réplication externe biomédicale.

Les identifiants individuels d'auteurs ne sont pas fournis dans les lignes. Ainsi la séparation TRAIN/TEST par auteurs est attestée par la documentation, mais nous ne pouvons pas vérifier une séparation ou rééchantillonnage au niveau individuel. Aucune p-valeur i.i.d., aucun intervalle bootstrap par images prétendant à l'indépendance des auteurs. Les comparaisons appariées par image dans results.json sont descriptives, les critères ci-dessous sont des seuils opérationnels prédéfinis, pas des tests d'hypothèse universels. Le protocole est gelé localement, pas chez un tiers.

Fichiers et empreintes disponibles dans sources.json. Les fichiers sources, lignes d'images, sorties individuelles et étiquettes individuelles ne figurent pas dans l'archive ni la sauvegarde privée; ils restent chez le fournisseur.

## Géométrie déclarée et C7/C8

- Un bloc non nul donne **une coordonnée unique** (ligne, colonne) de la grille 8×8. Aucun poids entier ne devient des copies d'un même point. La géométrie de l'occupation ne doit pas être confondue avec la distribution d'intensité : le modèle SHAPE conserve séparément la masse, les moments non pondérés et pondérés, et les quantiles de distance entre points.
- Les cinq groupes géométriques du monolithe sont LB natif, TwoNN natif, PCA95 et rang (deux valeurs séparées dans le même groupe), LB F3 non ordonné et TwoNN F3 non ordonné. Ces deux derniers standardisent la métrique par coordonnées, qui ne commute généralement pas avec les rotations. L'occupation est un ensemble de points discrets à résolution 8×8; il ne faut pas assimiler une valeur descriptive de voisinage à la dimension physique d'un système. Les blocs sont des agrégats spatiaux, pas des échantillons temporels ni indépendants.
- Toutes les valeurs non estimables restent des indisponibilités. Pour permettre les comparaisons prédictives, l'imputation utilise **uniquement la médiane TRAIN** (zéro technique si colonne totalement absente), avec indicateur de manque séparé. Une constante normalisée ne mesure rien. Aucune astuce pour briser les égalités de distances de grille, aucun jitter.
- C8 : qualification explicite du type de support et états de calcul. C7 : pas de permutation arbitraire de pixels ni de test de régime sur ce benchmark. Un réarrangement des pixels détruit l'image et ne définit pas un nul d'échangeabilité valable. Les 29 estimateurs de séries temporelles historiques ne sont pas calculés sur des pixels triés. Les classes dynamiques C1–C6 ne sont pas certifiables par ces seules observations. Aucune référence 4 interprétée physiquement.

## Modèles et résultats au lot TEST

Les modèles LR (logistique L2), ExtraTrees 128 arbres et deux comparateurs non linéaires SVC RBF (C10, gamma scale) utilisent les mêmes 64 pixels et/ou descripteurs préfixés. Train-only scaler et imputation. Aucun hyperparamètre ni ordre d'ablations déterminé par le TEST. Le Brier multiclasse est la moyenne sur images de la somme des 10 erreurs quadratiques de probabilités (plus bas meilleur); SVC ne fournit ici qu'une exactitude, pas de pseudo-probabilités. Toutes les matrices de confusion 10×10 sont des agrégats.

| Représentation | LR, exactitude | LR, Brier | ET, exactitude | ET, Brier |
|---|---:|---:|---:|---:|
| RAW | 94.99 % | 0.072424 | 97.44 % | 0.112019 |
| RAW_SHAPE | 95.88 % | 0.065586 | 97.33 % | 0.113442 |
| RAW_SHAPE_LB_native | 95.66 % | 0.066865 | 97.11 % | 0.114302 |
| RAW_SHAPE_TwoNN_native | 95.88 % | 0.065586 | 97.50 % | 0.114303 |
| RAW_SHAPE_PCA95 | 95.83 % | 0.065619 | 97.72 % | 0.113650 |
| RAW_SHAPE_LB_F3 | 95.83 % | 0.064990 | 97.05 % | 0.113556 |
| RAW_SHAPE_TwoNN_F3 | 95.66 % | 0.066803 | 97.05 % | 0.116088 |
| RAW_SHAPE_ALL | 95.60 % | 0.066575 | 97.22 % | 0.116547 |
| RAW_SHAPE_ALL_MINUS_LB_native | 95.60 % | 0.065813 | 97.11 % | 0.118107 |
| RAW_SHAPE_ALL_MINUS_TwoNN_native | 95.60 % | 0.066575 | 97.05 % | 0.119037 |
| RAW_SHAPE_ALL_MINUS_PCA95 | 95.55 % | 0.066684 | 97.11 % | 0.116501 |
| RAW_SHAPE_ALL_MINUS_LB_F3 | 95.77 % | 0.067772 | 97.27 % | 0.117470 |
| RAW_SHAPE_ALL_MINUS_TwoNN_F3 | 95.66 % | 0.066199 | 97.44 % | 0.117766 |
| SHAPE | 85.98 % | 0.209161 | 83.75 % | 0.270042 |
| SHAPE_ALL | 86.87 % | 0.201943 | 84.53 % | 0.273858 |

**Conclusions quantitatives** :

- La forme simple ajoutée aux pixels, RAW_SHAPE, améliore LR (Brier 0,072424→0,065586 ; exactitude 94,99→95,88 %) mais dégrade légèrement ExtraTrees (0,112019→0,113442 ; 97,44→97,33 %). Pas de gain uniforme entre modèles.
- Les cinq groupes de géométrie supplémentaires, RAW_SHAPE_ALL, ne passent pas la porte préfixée : Brier LR/ET 0,066575/0,116547 contre 0,065586/0,113442; exactitude 95,60/97,22 % contre 95,88/97,33 %. SVC pixels seuls 97,11 %, enrichi 97,00 %, donc pas de gain face à ce comparateur non linéaire fort.
- Quelques ablations favorables ne sont pas de nouvelles confirmations. Par exemple PCA95 ajouté seul donne 97,72 % chez ET, mais son Brier 0,113650 ne bat ni RAW_SHAPE (0,113442) ni RAW (0,112019). LB F3 seul améliore marginalement le Brier LR (0,065586→0,064990) sans avantage commun. Les 15 bras ne justifient pas le choix post hoc d'un gagnant. SHAPE_ALL vs SHAPE seul montre aussi une différence instrument/modèle (LR Brier 0,209161→0,201943, ET 0,270042→0,273858). Les pixels gardent une forte valeur prédictive.
- TwoNN natif est disponible sur **0/1797** images (1 796 insuffisances de rapports, une entrée trop courte). Dans TRAIN aussi, 0/3823. Le changement ET en ajoutant ses deux colonnes constantes (imputation + masque) provient notamment de la sélection aléatoire des sous-ensembles de caractères d'entrée liée à leur dimension, pas d'une contribution informative de TwoNN. Les sorties LR de RAW_SHAPE et RAW_SHAPE_TwoNN_native sont exactement identiques en agrégats. Ces résultats constituent une limite de l'ablation telle que définie; aucun gain ne lui est attribué.
- Disponibilité TEST : LB natif 1796/1797, PCA95/rang 1797/1797, LB F3 1797/1797, TwoNN F3 1137/1797 (63,27 %). Le F3 standardisé rompt certaines égalités de distances entre directions sans conférer de propriété de dimension physique ni de continuité au support. Disponibilité ≥90 % pour tous les champs : non.

Une recette d'imputation et l'exactitude d'un classificateur ne peuvent pas rendre une dimension estimée valide sur un support non conforme. Une géométrie peut être bénéfique sur un mécanisme précis et inutile sur un autre, sans être une contradiction à la mathématique descriptive. En information, tous les descripteurs sont des transformations des pixels : ils n'apportent pas une nouvelle acquisition. Leur utilité potentielle est un biais inductif favorable selon le modèle. Ce jeu statique n'est pas une mesure de la dynamique, du chaos, de la criticité ou de la référence 4.

### Tests synthétiques d'invariance

Un nuage continu synthétique de 80 points, même coordonnées transportées sans nouveaux points. Les six sorties directes restent identiques (statut et valeur à tolérance 1e−10) à permutation, translation et homothétie. Rotation orthogonale : 4/4 scalaires natifs stables, deux valeurs F3 changent comme attendu d'une métrique colonne standardisée. Les chiffres réels n'ont pas été tournés, déplacés ou réétiquetés : une rotation de 6/9 pourrait changer la classe; l'invariance d'image globale n'est pas un objectif pertinent.

**Portes réservées : 1/5 (invariance synthétique).** La forme simple, l'ajout géométrique, le comparateur SVC et la disponibilité échouent les critères préfixés. Il n'y a donc aucune raison d'adopter ces descripteurs prédictifs automatiquement dans le monolithe. Le résultat négatif n'invalide pas l'utilité de la géométrie transversale sur d'autres géométries ou pour décrire un support.

## Reproduction locale

Le moteur unique gelé est [V3.4.6](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py), SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`. Télécharger séparément, à chemin local. Le protocole ne nécessite pas de réseau au-delà du fournisseur. Le fichier officiel est déjà un CSV sans en-tête; une conversion locale facultative nomme les coordonnées explicites sans modifier les valeurs et refuse l'écrasement. Ne pas republier les CSV individuels.

```bash
sha256sum -c SHA256SUMS.txt
sha256sum -c GEL.sha256
sha256sum -c TRAIN_SEAL.sha256
sha256sum -c AUDIT_GEL.sha256
export TLOG_V346=/chemin/TLog_V3_4_6_Universel_Candidate.py
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python fetch.py names local_data
python fetch.py train local_data
python study.py --train local_data/optdigits.tra --out train_replay.json --train-only
cmp train_seal.json train_replay.json
python fetch.py test local_data
python study.py --train local_data/optdigits.tra --test local_data/optdigits.tes --out results_replay.json
cmp results.json results_replay.json
python audit.py local_data
python convert_local_csv.py local_data/optdigits.tes optdigits_test_local.csv
python test_csv.py
```

Les 877 assertions d'audit portent sur les agrégats, matrices de confusion, décisions par contraste, cardinalités et empreintes sources, calculs géométriques synthétiques contrôlés indépendamment et refus d'observations trop courtes. Le test CSV (8 vérifications) utilise uniquement une ligne fictive. Le rejeu du calcul complet compare les sorties au niveau octet; pas de prétention de parité absolue sur toutes architectures. Aucun modèle sérialisé ni donnée individuelle dans l'archive. Voir replay.json.
