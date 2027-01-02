# S125-E — V3.6.3 candidate : Monte Carlo C1–C6 multi-échelles et multi-questions

**Contrat logiciel facultatif**, non une validation physique. Le parent V3.6.2, les 29 estimateurs, les textes théoriques, leurs calculs, les nuls historiques C7, le contrat de référentiel C8 et le catalogue inverse exact sont conservés. Le nouveau calcul est intégré dans 03A, à côté du catalogue inverse fini déjà disponible, sans nouvelle route ni moteur parallèle.

## Questions et hypothèses

Les classes C1 confinement, C2 saturation-rugosité, C3 criticité-transition géométrique, C4 ralentissement-réponse, C5 complexité et C6 chaos restent des rôles descriptifs de la théorie. Le contrat accepte des combinaisons non exclusives, sans ordre linéaire imposé. Il n'attribue **aucune** classe depuis un estimateur isolé ou une moyenne des ancres. L'utilisateur ou un simulateur externe doit fournir ses hypothèses de classes, leurs labels par question, et les prédictions qualifiées du catalogue. Les estimateurs individuels sont toujours disponibles dans les coordonnées typées du catalogue, et C7 reste séparé pour les nuls. C8 qualifie le support ; C9 et C10 demeurent des rôles candidats en métrologie et acquisition.

Exemple : 64 lignes portant chacune une combinaison différente parmi les six classes donnent pour chaque classe une fréquence de 32/64 et la présence conjointe des six classes de 1/64. Les mêmes six marges 32/64 peuvent aussi venir d'un modèle dans lequel les six classes sont toutes présentes ou toutes absentes : la conjonction vaut alors 32/64. Les marges ne déterminent donc pas la structure des interactions, et les combinaisons sont conservées. Ce calcul est exact sur les deux petits catalogues déclarés, sans prétendre à une distribution empirique réelle.

## Utilisation

```sh
python TLog_V3_6_3_Universel_Candidate.py --verify
python TLog_V3_6_3_Universel_Candidate.py --selftest-unified
python TLog_V3_6_3_Universel_Candidate.py --inverse-catalog --input example_class_mc.json
```

Le fichier d'exemple entièrement synthétique utilise le schéma existant `tlog-finite-inverse-v1`. Le même catalogue, avec sa composante facultative, peut être fourni dans `--h8 observability.inverse_catalog` en respectant la disponibilité exclusive identique à celle de H8.

### Extension facultative `class_mc`

| Champ | Contrat |
|---|---|
| schema | `tlog-class-mc-v1` |
| available_at_exclusive | Instant de disponibilité sur l'axe de slots déclaré. Une déclaration future reste indisponible et ses données ne sont pas décodées. |
| draws | 1 à 16 384 entiers stricts |
| seed | Entier 0 à 2⁶⁴−1 |
| sampling | `uniform_catalog_rows_with_replacement` obligatoire, sans poids libres |
| catalog_scope_complete_declared | Booléen strict, déclaration de complétude qui n'est pas vérifiée physiquement |
| provenance | Provenance des classes et résultats déclarés |
| queries | 1 à 16 requêtes : voir ci-dessous |

Chaque requête comporte `id` unique, `view`, `level`, `scale`, `role` et `question` déjà déclarés dans le catalogue. Le triplet niveau/échelle/rôle doit correspondre à au moins une coordonnée de la vue. La compatibilité reste définie par **toutes les coordonnées de la vue**, non par un sous-ensemble improvisé à partir de la classe. Le dictionnaire `classes_by_hypothesis` fournit pour chaque identité exacte du catalogue la liste des classes C1–C6 présentes (distinctes, ordre sans effet) ; `[]` signifie aucune classe déclarée dans l'hypothèse et `null` signifie inconnue. Cette distinction empêche de transformer l'absence d'information en absence de mécanisme.

Deux modes explicites sont disponibles :

- `noncausal_resampling` : rééchantillonnage de lignes du catalogue, sans action ni hypothèse causale déduite.
- `intervention_conditional` : rééchantillonnage de labels et combinaisons fournis par un modèle externe sous l'action déclarée. Exige le bloc `intervention` : `model_id`, `action`, `estimand`, `assumptions`, `provenance`, tous textuels. Le code **ne simule pas un mécanisme physique à partir de ces textes**, ne compare pas automatiquement deux actions, ne construit pas de SCM et n'estime pas d'effet causal. Les mêmes identités de tirage sont utilisées dans les requêtes pour permettre une analyse ultérieure des correspondances exclusivement sous le modèle fourni.

Aucune transformation de classes C7–C10 en classes physiques nouvelles, aucune calibration automatique, inférence de mécanisme ou prédiction de flux. Les limites de travail sont 65 536 lignes×requêtes, 262 144 tirages×requêtes, en plus des limites existantes du catalogue exact.

## Calcul et sorties

Le moteur dénombre d'abord exactement les possibilités du catalogue et conserve toutes les hypothèses compatibles ou non exclues (y compris les cas de support incomplet). Le MC tire avec remise sur les identités triées du **catalogue complet**, par un flux SHA-256 seed/index/tentative ; la rejection du reste modulo évite le biais arithmétique du tirage. Ces tirages pseudorandom sont déterministes pour une seed donnée. Ce n'est ni un échantillon de sujets/mesures ni un prior physique : le découpage d'un même scénario en plusieurs lignes ou alias modifie les fréquences uniformes. La complétude du catalogue et la validité du modèle d'observation ne sont pas établies par cette méthode.

Pour chaque requête, le moteur rapporte :

- comptages exacts et MC de lignes non exclues, entièrement testées compatibles, de support non résolu et de classes inconnues ;
- comptages séparés C1–C6, classe connue et possibilité de classe parmi les inconnues ;
- combinaisons exactes et labels de question distincts, rangés sans ordre de régime ; une combinaison manquée par le MC est **toujours** conservée dans les résultats ;
- écart absolu exact (fraction rationnelle) entre le rapport de comptage MC et le rapport de comptage exact, tous deux normalisés par le nombre total de tirages et le nombre total de lignes du catalogue. Jamais de normalisation parmi un nombre aléatoire de survivants, aucune probabilité postérieure, aucun IC physique, aucune sélection automatique.

Le statut se réfère au périmètre déclaré : catalogue incomplet/non gelé, impossibilité de qualification L/U, support ou appartenance inconnue donnent abstention ; absence de ligne compatible reste explicite. Une combinaison unique dans le catalogue reste **non certifiée**. Les projections logiques L/U du moteur précédent ne dépendent jamais du MC. Ni causalité, ni référence 4 universelle, ni modèle nul C7 ne sont établis par ce calcul.

## Validation

`audit.py` recalcule les comptes exacts, le flux pseudorandom et les écarts rationnels via un oracle séparé, sur 25 couples graine/nombre de tirages. Il vérifie les marges identiques et les mélanges différents, la préservation des combinaisons, les absences de survivants, les entrées futures, les refus stricts, les classes inconnues, le respect des 29 valeurs H8 et la CLI.
`audit_certificate.py` exerce simultanément le contrat L/U, les déclarations bloquantes, une taille de catalogue non puissance de deux, le cas d'un seul label non certifié et la dépendance aux doublons de représentation.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit.py --parent /chemin/TLog_V3_6_2_Universel_Candidate.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_certificate.py
```

Aucun résultat de campagne n'est incorporé dans le monolithe ; le nouveau contrat expose une méthode de calcul et de contrôle falsifiable sur des hypothèses externes.

### Résultats logiciels finals

- Parent V3.6.2 SHA-256 `c30565f7d5cb82f1a817515dc27622dd445f26491299b9ece0d95ccf084ac259`.
- Candidat V3.6.3 SHA-256 `cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4`, 27 561 lignes. 25 sections scellées, seulement 5 modifiées (version/lignée, composant 03A, manifeste, capacités/aide, déclaration d'autotest).
- **359/359** tests intégrés complets ; suite unifiée **310/310** et rejeu exact. 11 nouveaux tests intégrés S125.
- **22 034** assertions externes (22 020 + 14), deux rejeux JSON exacts. Manifeste et exemple CLI reproduits à l'octet près. Export SVG additif et en lecture seule, XML valide. Les deux textes et les 29 noms du registre sont conformes.
- Aucun élément de ces contrôles logiciels ne confirme ou ne falsifie à lui seul une loi physique universelle.
