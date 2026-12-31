# S31-D — Peut-on qualifier la mesure suivante au même coût ?
## Verdict
Modèle exact hypothétique; ne met pas en œuvre TLog. Une distribution explicite sur la qualité des instruments réduit certaines pertes quand la qualité annoncée est fausse, mais autoriser une mesure d'étalonnage, payée sur le même budget, **ne satisfait pas les critères préétablis**. Aucune adoption. Toutes les probabilités sont calculées exactement (Fractions) avant évaluation logarithmique en flottants. Le budget total est quatre observations binaires (deux initiales et deux nouvelles, contrôle compris). Le cas baseline utilise seulement deux observations et n'est pas un comparateur à coût égal. Modes de qualité communs aux lectures, bruits indépendants conditionnellement à ce mode. Le mode systématiquement inversé produit notamment des erreurs communes de sens sur p et i; le mode « poor_shared » dégrade conjointement les taux d'erreur, pas un bruit commun instantané en plus.

### Résultat principal, distribution annoncée
| Politique | Perte log (bits) | Couverture au seuil 0,90 | Risque réel parmi décisions |
|---|---:|---:|---:|
| Fixe nominale | 0,9695 | 75,06 % | 13,57 % |
| Adaptative nominale | 0,7834 | 82,61 % | 8,13 % |
| Fixe robuste | 0,7785 | 58,97 % | 9,02 % |
| Adaptative robuste sans étalon | 0,4576 | 75,32 % | 5,32 % |
| Adaptative robuste avec étalon facultatif | 0,4517 | 75,17 % | 5,14 % |
| Étalon obligatoire première action | 0,6330 | 64,49 % | 7,19 % |
| Oracle connaissant mode réalisé (non déployable) | 0,2916 | 81,44 % | 1,82 % |

Gain facultatif 0,005924 bit < 0,02 bit exigé; variation de couverture −0,1462 point. L'oracle n'est pas une politique accessible. L'optimisation de l'entropie finale ne maximise pas directement la couverture. L'égalité logloss/entropie vraie sous mixture robuste est un contrôle de cohérence et non une preuve empirique.

### Robustesse conditionnelle par mode
| Réalité | Nominal adaptif perte / risque | Robuste sans étalon perte / risque | Robuste avec étalon perte / risque / couverture |
|---|---|---|---|
| Nominal | 0,2343 / 1,81 % | 0,3138 / 1,72 % | 0,3252 / 2,37 % / 78,95 % |
| Qualités échangées | 0,8901 / 9,43 % | 0,4884 / 4,20 % | 0,5762 / 8,71 % / 72,67 % |
| Deux capteurs faibles | 1,4408 / 18,55 % | 0,6744 / 9,41 % | 0,7482 / 13,31 % / 66,68 % |
| Renversement systématique | 6,2864 / 81,43 % | 1,7589 / 47,85 % | 1,0844 / 22,41 % / 52,71 % |
| Dégradation hors modèle | 2,9578 / 44,78 % | 1,9187 / 28,58 % | 1,9359 / 30,04 % / 45,93 % |

Le risque nominal affiché n'est pas le risque réel si le modèle est mal spécifié. Le critère de sûreté échoue dans trois des cinq modes; au cas inversé un étalon obligatoire réduit le risque à 7,37 % et couvre 41,55 %, mais fait pire dans les autres modes (lecture utilisée au détriment d'une mesure utile). Au stress hors modèle, l'oracle lui-même n'accepte que 9,69 % des cas au seuil fixé. Un diagnostic de qualité ne garantit donc pas une information suffisante. La robustesse est conditionnelle à la distribution de qualité postulée et le coût exact abstrait n'est pas un coût matériel.

### Audit et reproduction
51 contrôles automatiques, 2 232 feuilles de l'arbre probabiliste. Gel avant résultats. Correction explicite de l'agrégation oracle du mélange, voir AMENDEMENT.md: les 47/47 autres cellules et les critères sont exactement identiques avant/après. Les deux fichiers de résultat corrigés ont été rejoués à l'octet. Le gel initial, son code et ses résultats sont inclus. Les lignes de l'oracle mixture de leaves.csv concatènent 4 modes dans l'ordre du protocole, chacun pondéré par sa probabilité. Aucune donnée brute externe.

```sh
sha256sum -c GEL.sha256
python quality.py --out /tmp/s31-quality-replay
cmp out/results.json /tmp/s31-quality-replay/results.json
cmp out/leaves.csv /tmp/s31-quality-replay/leaves.csv
sha256sum -c MANIFEST.sha256
```

Contexte théorique: S30-D, Lindley (1956), DOI 10.1214/aoms/1177728069; Golovin & Krause (2011), arXiv:1003.3967. Il s'agit d'un contrôle de décision et de calibration, pas d'une invention de l'acquisition adaptative ni d'une validation des ancres C1–C4.
