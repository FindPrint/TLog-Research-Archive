# S102-A — qualification de la dispersion de référence S46
**Candidate logicielle, pas une validation des classes physiques.** Le monolithe parent V3.4.3 est conservé. Le nouveau fichier V3.4.4 candidate corrige une faille prévue par S101-D, sans nouvelle route ni moteur, sans changement des 29 estimateurs ou de H8.

## Défaut reproduit
Pour quatre valeurs de référence alternant 1 et nextafter(1,2), et une observation 1.01, la version précédente produit z=7.800463371553883e13 alors que l'étendue vaut un ULP et la résolution numérique effective 32 ULP. Le p empirique antérieur est .2 pour quatre témoins. Le z n'est pas une résolution statistique supplémentaire.

## Correction
Si une dispersion de référence est positive mais sous la résolution de représentation définie par le contrat préexistant, ne pas diviser par l'écart-type. Retourner un statut explicite, z=null et aucun z témoin. En cas d'inférence déclarée et de support complet, conserver un rang individuel conditionnel en classant les distances non normalisées à la moyenne exacte des valeurs représentées. Inclure les égalités de façon conservatrice dans le seuil de représentation. La référence exacte constante garde le refus historique. Les valeurs ordinaires restent identiques. Le rang ne certifie pas l'échangeabilité ni une précision physique.

Tous les contrastes utilisant z indisponible deviennent non estimables; tous les champs et valeurs brutes restent visibles. Les poids/ablations historiques ne gagnent pas d'effet artificiel. Les classes C1–C8, les 29 champs historiques, les nuls et la référence 4 ne changent pas. Trois fonctions seulement sont modifiées (calibration, autotest, provenance).

## Reproduction
Depuis ce répertoire et avec V3.4.3 disponible à son emplacement d'archive:
```sh
sha256sum -c PRE_EXECUTION.sha256
python build_candidate.py --parent /chemin/TLog_V3_4_3_Universel_Candidate.py
python TLog_V3_4_4_Universel_Candidate.py --verify
python TLog_V3_4_4_Universel_Candidate.py --selftest-unified
python TLog_V3_4_4_Universel_Candidate.py --selftest
python test_regression.py
python TLog_V3_4_4_Universel_Candidate.py --loupe --input fixture.csv --output CLI_RESULT.json --split 72 --widths 48 --null-family permutation --n-null 8 --exchangeable
python /chemin/TLog_V3_4_3_Universel_Candidate.py --loupe --input fixture.csv --output CLI_PARENT_RESULT.json --split 72 --widths 48 --null-family permutation --n-null 8 --exchangeable
python audit_cli.py
```
La source candidate a pour SHA-256 332ae48463ea33b8f9a7f036d41de658d777b610e2205741fb7743209c29568c.
Le banc numérique contient 7 238 assertions, dont les 28 champs numériques chacun via un consommateur simulé, et le témoin catégoriel. Deux relectures exactes et 229 autotests unifiés réussis. Le fixture CLI est synthétique (aucune donnée individuelle). Les limites et les variantes historiques sont documentées dans AUDIT_FR.md.

## Résultat CLI et rejeu
49/49 autotests natifs et 229/229 unifiés, soit 278 contrôles intégrés. Le test CLI réel conserve les mêmes 29 champs et mêmes tirages nuls, 16 438 assertions de comparaison avec V3.4.3. Cinq cas FisherInfo ont une dispersion non résolue dans les permutations réellement calculées. Deux rangs initialement .2 et .4 deviennent 1 (égalité de représentation conservatrice); les trois autres restent 1. Tous les cinq z sont refusés. Le nombre de tests Holm réalisables passe de 2 110 à 1 983, avec famille planifiée constante 3 996 et zéro rejet dans les deux versions. L'essai n'a pas la puissance nécessaire à une validation de faux positifs de la théorie.
