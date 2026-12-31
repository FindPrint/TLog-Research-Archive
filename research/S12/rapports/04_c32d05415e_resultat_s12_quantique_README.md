# S12-QGUARD-REVIEW — Réaudit des effets conditionnels sur mesures quantiques réelles

## Périmètre et résultat

Les comptages sont déjà analysés dans les campagnes S7 à S11, sans nouvelle acquisition ni nouvelle confirmation. S8 = recuit Rydberg sur Aquila pour matériau (9 acquisitions, 78 indices). S10 = données Rydberg de phases flottantes (11 acquisitions L21/33/45). Sources exactes reprises des payloads du monolithe S11 gelé SHA ff056bd6323151cfefcf79e510269952200ca5e3f3e7269ac9ca55b45fb1481e, et vérifiées par SHA. Les 2×2 originaux de chaque paire contrôle/target sont remis en calcul **séparément pour train, held**, et fusionnés seulement comme descriptif. Le contrôle est binaire, sans ordre temporel; la cible est une lecture d'un bit et non un état quantique exact. Native historique = fonction réellement exécutée `_signed_d_block` extraite textuellement du gel, en mode non pondéré/exhaustif/tie-safe binaire, sans interpolation. Ce n'est pas une comparaison avec toutes les variantes du scanner continu. Le nombre minimal par strate est max(6,floor(.08n)); n≥12. La garde est strictement celle de S11. Pas de résolution instrumentale déclarée, donc pas d'invention de seuil de résolution.

| Banque | Lot | Paires non-self | OK garde | Contrôle constant | Cible constante* | Seuil inadmissible | Native zéro mais garde indisponible |
|---|---|---:|---:|---:|---:|---:|---:|
| S8 | train | 54 054 | 18 847 | 11 011 | 2 649 | 21 547 | 172 |
| S8 | held | 54 054 | 15 072 | 16 863 | 5 303 | 16 816 | 174 |
| S8 | pooled | 54 054 | 23 746 | 9 779 | 2 547 | 17 982 | 124 |
| S10 | train | 50 908 | 44 515 | 0 | 0 | 6 393 | 0 |
| S10 | held | 50 908 | 44 178 | 249 | 249 | 6 232 | 222 |
| S10 | pooled | 50 908 | 44 946 | 0 | 0 | 5 962 | 0 |

*Précédence garde: contrôle constant, puis cible constante, puis groupes admissibles. Les effectifs « cible constante » englobent aussi contrôle non constant mais trop déséquilibré pour que le natif ait un seuil; la dernière colonne ne compte donc que les zéros native sur seuil mathématiquement admissible.

S8/S10 **104 962 orientations** par lot, **314 886 évaluations** sur les trois lots (pas 314 886 observations indépendantes). Zéro paire réelle admissible flat_different ou near_degenerate et zéro effet historique nul avec effet borné non nul. L'amélioration de détection synthétique observée dans S11 exact/near n'est donc pas répliquée dans ces données, qui ne contiennent pas ces cas parmi les strates admissibles. La garde améliore l'honnêteté des statuts (distinguer cible constante et relation nulle), notamment 396 zéros historiques sur les deux lots held (174+222). **Aucune nouvelle performance prédictive** n'est mesurée ici.

Pour des bits à valeurs 0/1, Cliff signé = p(post=1)−p(pre=1) exactement (égalités comptent moitié), bounded = cette différence / SD échantillonnale totale, historique = différence / racine moyenne des variances échantillonnales des deux groupes avec plancher historique. Les rangs magnitude ne sont pas intercambiables : borné dépend des masses de groupes et de la variance totale, Cliff mesure différence de proportions, d historique standardise intra-groupes. Les effets changent avec orientation, non une direction causale. « Borné » n'implique pas universellement [-1,1]; pour des groupes équilibrés, séparation parfaite donne environ 2 en unités de SD totale.

## Contrôles supplémentaires

S7 GHZ IBM Brisbane 9 bits (1000 train/1000 held, un seul job, base Z) : 72 orientations par lot, 216 évaluations, toutes OK; pas de dégénéré flat_different, pas d'indisponible. Les poids Bell photoniques corrigés S7 ne sont pas des tirs entiers indépendants, donc pas de pseudo 2×2 créé à partir de ces données. S11 19 acquisitions des fichiers précédemment réservés, 16 indices centraux : 240 par fichier, 4560 orientations sur tirs admissibles **pooled par fichier**, toutes OK sans dégénéré. Ceci est une description supplémentaire des observations S11, pas un changement de réserves ni une validation.

Audit indépendant total 319 662 évaluations vérifiées (formules déterminant de 2×2 et variances Bernoulli indépendantes), max écart 7.994e−15. Historique égal bit-à-bit à vrai noyau sur toutes paires où garde OK. 15 506 profils S11 réellement exécutés sur échantillon fixe par fichier/lot (plus premier de chaque statut/dégénérés uniques); 842 profils supplémentaires S7/S11, max écart global ≤1.293e−12. Pas d'inférence de causalité, de criticité, d'intrication, ni d'une classe nouvelle.

## Rejeu

Sources antérieures exactes dans input; peuvent être dédupliquées si conteneur cumulatif les possède déjà. Depuis S12/quantique, avec ../frozen.py SHA précisé:
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -u run.py > execution.log
python supplemental.py > supplemental.log
python audit.py > audit.log
```
`results.json` métadonnées/agrégats par job, `guard_arrays.npz` matrices statut, scores et flags par paire originale; diagonales structurelles non comptées. `supplemental_arrays.npz` contient en plus les tableaux de comptage. `audit.json` indépendant PASS. `protocol.json` et `supplemental_protocol.json` distincts, gelés avant leurs analyses respectives.
