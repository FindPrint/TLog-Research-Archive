# V3.4.1 : guide rapide du contrat W optionnel

Le monolithe V3.4.1 est un fichier Python autonome, requiert Python 3.10+, NumPy et SciPy. La candidature est **technique**. Les 29 estimateurs, C1–C8, les deux textes théoriques, la référence 4 et les routes antérieures demeurent intacts. Le contrat est optionnel et ne se déclenche que si `scale_contract` est déclaré dans la requête H8.

```bash
python TLog_V3_4_1_Universel_Candidate.py --verify
python TLog_V3_4_1_Universel_Candidate.py --help-all
python TLog_V3_4_1_Universel_Candidate.py --h8 --input example_request.json --output result.json
```

La requête exemple contient 128 valeurs synthétiques et un axe à partir de 2^53 en secondes ; trois fenêtres d'observation imbriquées : n = 64, 96, 128, spans w_obs = 63, 95, 127 secondes, cadence = 1 seconde. L'échelle externe b=1,2,4 mètres est **indépendante et explicitement déclarée**, pas déduite de ces durées. Dans cet exemple Q/R=1,2,1 ; le net est nul, mais les contributions signées valent +ln2 et −ln2, avec variation absolue 2ln2. Le signe final n'est pas le signe historique de TLog et ne valide aucun régime physique.

Le schéma d’option `tlog-h8-scale-v1` comprend :
```json
{
  "schema": "tlog-h8-scale-v1",
  "scale_definition": "external fixture length",
  "scale_unit": "m",
  "scale_relation": "independent_declared",
  "quantity": "external fixture Q",
  "quantity_unit": "V",
  "reference_unit": "V",
  "provenance": "fixture Q; not a field",
  "reference_provenance": "fixture reference",
  "points": [
    {"window": "micro", "b": 1, "observed": 4, "reference": 4, "available_at_exclusive": 128},
    {"window": "meso", "b": 2, "observed": 8, "reference": 4, "available_at_exclusive": 128},
    {"window": "macro", "b": 4, "observed": 4, "reference": 4, "available_at_exclusive": 128}
  ]
}
```

Voir `example_request.json` pour la requête complète à passer à --h8. L'option `observed_axis_span` est une alternative déclarative si b désigne réellement la longueur numérique dernier−premier de chaque fenêtre avec unité identique. Surtout ne confondez pas le nombre de lignes et la longueur de l'axe. Q et R restent deux valeurs déclarées ; si elles dérivent des mêmes données, l'outil ne leur confère aucune indépendance supplémentaire.

Résultat : dans `scale_contract`, les supports, les n, les b et les ratios b/b0, la référence et l'observable déclarées, les segments, les masses signées et leurs statuts. En cas de refus, le net et les masses sont nuls JSON (`null`), pas zéro numérique ; consulter `reasons`. Les 29 champs restent présents dans le rapport H8, leurs statuts individuels et valeurs non agrégées. Aucun p-value de ce chemin externe n'est déduit des nuls C7 historiques. Le C8 numérique n'est pas une qualification physique.

Pour une analyse causale prospective, le cutoff exclusif est requis et l'axe doit être un temps/une échelle ordonnés, avec cadence et, pour le temps, provenance déclarées ; **ce sont des déclarations**, pas une preuve que le système physique suit ces coordonnées. Les valeurs externes après le cutoff ne sont pas interprétées. Les trous/cadences non compatibles, les fenêtres rognées/insuffisantes, les unités incompatibles ou les échelles non résolues déclenchent l'abstention.

## Ce qui n'est pas inclus

Une comparaison de plusieurs acquisitions à cadence différenciée (même n mais différentes durées, par exemple), un modèle empirique de Q, des conversions d'unités, la découverte de la référence physique 4, la calibration d'une trajectoire externe, une preuve causale, prédictive ou de changement de régime. Ces questions restent des expériences séparées.
