# Preuves synthétiques complémentaires — S45

## Périmètre et provenance

Cette sélection complète les archives publiques existantes à partir de l’archive cumulative privée S45, SHA-256 `3e1dd51f7fce2372775fecd75250263e7c9bd5a0b9ac2d44ec43643f29437d8c`. La base de comparaison est le commit public `662cdcced6a635bccededb4d3aa6573d87df2c5d`. Les chemins et les octets contenus dans les ZIP sont ceux d’origine. Ce ne sont pas de nouvelles expériences ni une validation scientifique supplémentaire.

**3 977 artefacts supplémentaires** dont les empreintes n’étaient pas présentes dans la base publique : 3 849 dans huit branches prioritaires, puis 128 dans des branches synthétiques supplémentaires. Ils incluent les 2 880 fragments de résultats S45/relations. Dans les 27 branches contrôlées, 1 973 autres entrées des mêmes formats avaient déjà une empreinte identique dans le dépôt ou dans une de ses archives. Une empreinte identique ne signifie pas forcément chemin identique.

Le caractère synthétique a été examiné à partir des protocoles et rapports de campagne (générateurs, interventions construites, graines et vérités connues); la sélection ne repose pas uniquement sur le nom d’un dossier. Nous publions les résultats de simulation, les paramètres et résultats de comparaison de ces branches, pas des observations de participants. Les catégories retenues sont JSON, CSV/TSV, NPY/NPZ et fichiers gzip. Les fichiers numériques NumPy ont été ouverts sans possibilité de charger un objet pickle; les chaînes et textes ont été contrôlés pour les chemins machine, formes de jetons/secrets, adresses de courriel et identifiants humains explicites. Cette vérification de prudence ne constitue pas une certification de confidentialité ni un contrôle exhaustif de tous les contenus historiques.

Les données humaines/biomédicales individuelles et brutes de tiers, les données dont les conditions de redistribution ne sont pas établies, les objets sérialisés exécutables et les autres branches/formats non qualifiés restent hors de cette sélection. Aucun fichier privé individuel n’est nommé ici. Les rapports, scripts et données publiques déjà disponibles continuent d’être accessibles dans leurs archives antérieures. Aucune affirmation de publication intégrale de toutes les données privées.

Les contenus originaux sont soumis à la [licence MIT](../LICENSE) dans les limites de sa [portée](../LICENSE_SCOPE.md). Les licences et droits tiers restent inchangés. Conserver la notice de licence avec les copies.

## Accès et reconstruction

Chaque ZIP peut être téléchargé séparément (moins de 22 Mo décimaux). Pour réunir les preuves, extraire chaque ZIP dans un même dossier de travail en conservant les chemins Sxx/... . Le fichier `MANIFEST_PUBLIC.sha256` de chaque ZIP doit être validé **avant extraction du ZIP suivant**, car son nom est commun aux six paquets. Sur Linux, par exemple :

```bash
python -m zipfile -t Evidence_synthetique_core_01.zip
mkdir -p preuve_core_01
python -m zipfile -e Evidence_synthetique_core_01.zip preuve_core_01
(cd preuve_core_01 && sha256sum -c MANIFEST_PUBLIC.sha256)
```

Les SHA-256 de chaque membre ont été relues après empaquetage et comparées au manifeste de l’archive source. Les six ZIP ont passé le test CRC, l’unicité des chemins et le contrôle des chemins relatifs sans remontée de répertoire. Les [sélections principales](selection_core.json) et [supplémentaires](selection_extra.json) donnent les effectifs, la taille, le hash de chaque ZIP et les branches incluses, sans révéler les fichiers exclus.

| Archive | Entrées originales | Octets ZIP |
|---|---:|---:|
| [Evidence_synthetique_core_01.zip](Evidence_synthetique_core_01.zip) | 820 | 19104864 |
| [Evidence_synthetique_core_02.zip](Evidence_synthetique_core_02.zip) | 42 | 17767169 |
| [Evidence_synthetique_core_03.zip](Evidence_synthetique_core_03.zip) | 2987 | 9637288 |
| [Evidence_synthetique_extra_01.zip](Evidence_synthetique_extra_01.zip) | 76 | 15457168 |
| [Evidence_synthetique_extra_02.zip](Evidence_synthetique_extra_02.zip) | 22 | 18985159 |
| [Evidence_synthetique_extra_03.zip](Evidence_synthetique_extra_03.zip) | 30 | 8735146 |

## Couverture par branche

| Branche synthétique contrôlée | Nouveaux membres | Déjà disponibles (hash) |
|---|---:|---:|
| S25/contradictions | 15 | 3 |
| S26/loupe | 19 | 1 |
| S27/contradictions | 21 | 1 |
| S28/replication | 12 | 1 |
| S29/relations | 5 | 2 |
| S30/relational_choice | 9 | 2 |
| S31/relational | 105 | 2 |
| S32/bounded | 398 | 3 |
| S32/guard | 406 | 1 |
| S33/native | 15 | 4 |
| S33/stress | 6 | 3 |
| S34/native | 14 | 5 |
| S34/stress | 4 | 5 |
| S35/native | 25 | 5 |
| S35/stress | 3 | 3 |
| S36/native | 21 | 5 |
| S37/native | 19 | 6 |
| S38/native | 0 | 16 |
| S39/native | 0 | 12 |
| S40/native | 0 | 47 |
| S41/calibration | 0 | 12 |
| S41/causal | 0 | 11 |
| S42/atlas | 0 | 28 |
| S43/c4 | 0 | 794 |
| S44/responses | 0 | 727 |
| S45/conditional | 0 | 259 |
| S45/relations | 2880 | 15 |

## English summary

Six supplemental ZIPs preserve 3,977 original synthetic artifacts from the S45 private cumulative archive, including all 2,880 S45/relations shards absent from the public base commit. This is a targeted supplementary selection, not a full publication of all private data. No raw human or clinical records or executable serialized models were included. Check each ZIP against its own manifest; all member hashes were verified against the source archive, and each ZIP passed CRC and path safety checks. See the original scientific reports for provenance and limitations, the machine-readable selections above for branch-level counts, and the repository license notices for permitted reuse.
