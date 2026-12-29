# V3.3.2 candidate — correction des coordonnées relatives S19

La candidate est un outil autonome unique, non promu. Elle conserve les deux textes théoriques, les 29 champs, les voies F1/F2/F3 et les fonctionnalités V3.3.1. Elle corrige seulement des erreurs numériques démontrées dans la qualification historique des axes relatifs et le traitement JSON de cette route.

## Vérifier

```sh
python TLog_V3_3_2_Universel_Candidate.py --verify
python TLog_V3_3_2_Universel_Candidate.py --help-all
python TLog_V3_3_2_Universel_Candidate.py --s19-axis --help
```

## Choisir la bonne route

- **--s19-axis** : comparer des **coordonnées numériques relatives dans un système commun déclaré par l'utilisateur** (temps, contrôle externe, espace, joint_shot), conserver les indices d'origine et les masques. Cela peut être la comparaison de deux phases pré/post ramenées à la même origine relative, pas nécessairement des mesures simultanées. Les unités, horloges et groupes déclarés restent des métadonnées distinctes ; aucune conversion implicite, vérification indépendante d'horloge ou identification causale.
- **--s57-multiflux** avec `joint_sets` : vérifier les clés d'acquisition communes à toutes les variables déclarées (axe, cible, contrôle(s), flux), en refusant les groupes/horloges incompatibles. Ce support qualifié n'est ni un test d'interaction ni une qualification prédictive. `report_scope=counts_only` est une projection agrégée facultative, pas une garantie d'anonymat.
- **--prospective** : appliquer un cutoff exclusif en nombre de slots supposés dans un ordre temporel déclaré ; le suffixe numérique ne participe à aucun prétraitement du préfixe. Ce contrat ne sait pas déceler une caractéristique déjà reconstruite depuis le futur avant d'être remise au moteur ni certifier l'ordre d'origine.
- **--detrend**, **--calibrate-flow** : gardent leurs contrats distincts, sans chaînage implicite et sans reconnaissance d'une dimension physique à partir du seul ordre ou d'une pente.

Ne pas convertir un axe classé, latent, externe, ou un proxy en temps en lui donnant seulement un identifiant d'horloge. On doit déclarer l'acquisition, les unités, la provenance et l'instant de disponibilité des prédicteurs. Une séquence post-traitée, construite à partir de la cible ou du futur, ne devient pas admissible par un tri ou un changement de nom. La vraie preuve C7/C8 de ce qu'on observe et de ce qu'on peut prédire reste distincte.

## Exemple d'axe exact

```json
{
  "axis_kind": "time",
  "alignment_tolerance": 0,
  "streams": [
    {"axis": [1000000000000000000,1000000000000000128],
     "values": [1,2], "units":"ns","clock_provenance":"declared","group_provenance":"phase_a"},
    {"axis": [1000000000000000001,1000000000000000129],
     "values": [3,4], "units":"ns","clock_provenance":"declared","group_provenance":"phase_b"}
  ]
}
```

Ces entiers se trouvent près d'une grande origine et leurs différences valent une unité exacte. V3.3.2 signale un décalage maximal de 1 (et donc `AXIS_MISMATCH` à tolérance 0), même si leur représentation float64 absolue aurait arrondi les deux axes à la même valeur. Avec cette mini-fixture, `SHORT_SUPPORT` apparaît également : le seuil historique de 64 slots n'est pas modifié.

Pour les axes entiers et décimaux, recommander des entiers ou chaînes décimales explicites (ou tokens JSON décimaux lus exactement). Un float Python/API est traité comme la valeur binaire déjà décodée, sans prétendre récupérer sa précision source perdue. Les différences, l'ordre, la tolérance et les limites de lacune sont comparés exactement ; les métadonnées numériques publiées restent des flottants. Si leur magnitude ou résolution ne permet pas une représentation finie non nulle correcte, elles sont signalées `null` avec refus numérique explicite : 
- `AXIS_SUPPORT_NONREPRESENTABLE`
- `AXIS_GAP_NONREPRESENTABLE`
- `AXIS_MEDIAN_SPACING_NONREPRESENTABLE`
- `AXIS_SKEW_NONREPRESENTABLE`.

La tolérance et la limite de lacune sont exprimées dans les mêmes coordonnées que l'axe. Pour comparer ms et s, normaliser explicitement les deux vers une unité commune avant de déclarer la requête. Le label `units` ne déclenche jamais dans cette route de conversion ou d'harmonisation implicite.

L'état `numerical_support=QUALIFIED` signifie seulement que les contrôles numériques historiques ont été respectés dans le système de coordonnées comparé ; l'indépendance et la causalité ne sont pas établies. `n_joint_finite` compte les positions finies communes, pas nécessairement des relevés simultanés. Une qualification conjointe basée sur des clés exactes requiert la route multiflux.

## Vraie CLI

```sh
python TLog_V3_3_2_Universel_Candidate.py --s19-axis --input axes.json
python TLog_V3_3_2_Universel_Candidate.py --s19-axis --input axes.json --output resultat.json
```

Les deux modes produisent le même contenu JSON strict (l'ordre textuel des clés peut différer). Le mode fichier est atomique et protège l'original. Les clés JSON répétées, les constantes non-standard NaN/Infinity et la géométrie invalide déclenchent une erreur explicite ; utiliser `null` pour une valeur manquante, dont la position sera conservée. L'ancienne route `--s19-contract` (contrat exact4) n'est pas modifiée.

Le code V3.3.2 ne change pas la référence 4, n'ajoute pas de détection ni de prédiction et n'est pas validé physiquement par ces tests logiciels.
