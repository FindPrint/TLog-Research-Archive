# V3.3.1 candidate — qualification conjointe multiaxe et diffusion agrégée

Ce fichier Python unique constitue une candidate logicielle autonome ; il n'est pas une nouvelle théorie ni un détecteur physique validé. Les anciennes commandes restent disponibles et les valeurs des 29 champs, F1/F2/F3 et les textes théoriques sont conservés. Aucun résultat de campagne n'est intégré au monolithe.

## Démarrage

```sh
python TLog_V3_3_1_Universel_Candidate.py --verify
python TLog_V3_3_1_Universel_Candidate.py --help-all
python TLog_V3_3_1_Universel_Candidate.py --s57-multiflux --help
```

Utiliser la même route historique pour examiner les supports exacts, par paire et désormais conjointement sur un ensemble de rôles **explicitement déclaré**. Aucun ordre temporel, seuil statistique, décision physique ou contexte optimal n'est inféré.

## Entrée

Entrées : flux, valeurs et clés (timestamps déclarés avec unités d'horloge ou identifiants d'échantillon déclarés) comme auparavant. Les noms de flux doivent être uniques. Les clés d'un flux ne peuvent être dupliquées. Les horloges doivent être identiques et déclarées pour une qualification temporelle d'alignement ; des horloges absentes ne donnent que des coïncidences numériques non qualifiées. Les unités de **valeur** peuvent être hétérogènes : une égalité de clé ne donne pas le droit de soustraire ou d'additionner des grandeurs différentes.

Exemple autonome fourni dans `example_joint.json` :

```json
{
  "fluxes": [
    {"name":"axe", "unit":"m", "sample_ids":["a","b","c"], "values":[1,2,3]},
    {"name":"controle", "unit":"s", "sample_ids":["a","b","c"], "values":[9,8,null]},
    {"name":"flux", "unit":"V", "sample_ids":["a","b","c"], "values":[2,1,7]},
    {"name":"cible", "unit":"Pa", "sample_ids":["a","b","c"], "values":[5,4,8]}
  ],
  "pairs": [],
  "joint_sets": [
    {"name":"analyse", "axis":"axe", "target":"cible", "controls":["controle"],
     "fluxes":["flux"], "min_common_valid":2}
  ],
  "report_scope":"counts_only"
}
```

Le tableau `joint_sets` contient des objets de six champs :
- `name` : identifiant unique du jeu conjoint.
- `axis` : nom de la coordonnée observée, ou `null` si aucune coordonnée n'est désignée. Ce rôle seul ne qualifie ni sa nature physique, ni son unité, ni une chronologie.
- `target` : cible observée, distincte de tout autre rôle.
- `controls` : liste explicite des contrôles/contextes, éventuellement vide.
- `fluxes` : liste explicite d'autres flux observés, éventuellement vide.
- `min_common_valid` : nombre entier minimal d'observations complètes que l'utilisateur veut examiner ; **ce n'est pas un effectif indépendant ni un seuil de puissance statistique**.

Au moins un rôle hors cible est obligatoire. Aucun nom ne peut apparaître plusieurs fois dans un jeu de rôles. On peut demander jusqu'à 64 jeux déclarés, sous réserve de la borne explicite de travail/sortie. Aucune recherche automatique de combinaisons ni inférence d'ordre supérieur. `pairs=[]` demande uniquement les jeux conjoints ; l'omission de `pairs` conserve la route historique de toutes les paires orientées dans chaque groupe.

## Sortie et interprétation

Exécuter :

```sh
python TLog_V3_3_1_Universel_Candidate.py --s57-multiflux --input example_joint.json
python TLog_V3_3_1_Universel_Candidate.py --s57-multiflux --input example_joint_counts.json
```

Le rapport détaillé (mode historique `full`, par défaut) conserve les observations et identifiants bruts ainsi que les paires. **Ne le partagez pas aveuglément**. Pour les jeux conjoints demandés, lire `joints` :

- `common_key_count` : nombre de clés présentes dans chaque rôle.
- `common_valid_count` : intersection complète des rôles, valeurs non manquantes uniquement.
- `common_with_missing_count` : nombre de clés communes avec au moins une valeur manquante.
- `member_counts` : effectifs bruts et observations valides hors support complet, par rôle.
- `joint_rows` : correspondance exacte des clés vers indices originaux et indicateurs de validité, en ordre `target, axis si présent, controls, fluxes`. L'ordre canonique des clés n'est pas une chronologie déduite.

Statuts possibles de support : 
- `AVAILABLE_JOINT_SUPPORT_ONLY` : le minimum déclaré est atteint après qualification des clés ; cela ne valide aucune analyse statistique.
- `REFUSED_NO_COMMON_VALID_OBSERVATIONS` : aucune observation complète commune.
- `REFUSED_INSUFFICIENT_COMMON_VALID_OBSERVATIONS` : support complet plus petit que le minimum déclaré.
- `REFUSED_CLOCK_UNDECLARED` : coïncidences numériques non qualifiées (aucun test de relation cible effectué).
- `REFUSED_NO_QUALIFIED_ALIGNMENT` : groupe incompatible, absence de clé, type de clé différent ou horloges incompatibles ; les effectifs communs restent inconnus, jamais forcés à zéro.

Le contrôle de rôle `target_relations` avertit d'une égalité numérique exacte sur le support commun valide ou d'une relation affine exacte non constante (au moins trois valeurs distinctes du prédicteur) ; les unités restent distinctes. Il ne certifie ni fuite ni indépendance : une relation réelle, une duplication calculée ou une coïncidence peuvent produire le même résultat. Une identité d'acquisition déclarée peut signifier des canaux réellement co-acquis. Le rapport signale cette dépendance possible, mais ne rejette pas la co-acquisition. Une provenance non renseignée ne prouve jamais l'absence de fuite. Toute validation prédictive nécessite un contrat indépendant d'acquisition, d'exclusion de la cible, de séparation apprentissage/réserve et de nulls ; aucun de ces tests n'est automatiquement exécuté ici.

## Diffusion agrégée (option)

`"report_scope":"counts_only"` produit le schéma distinct `S89_MULTIFLUX_COUNTS_V1` : effectifs et états de qualification avec pseudonymes `F1,F2,…`, `G1,G2,…`, `J1,J2,…` définis dans l'ordre d'entrée. Les valeurs brutes, noms, identifiants de clé, indices, unités, horloges, identifiants d'acquisition et différences numériques ne sont pas exportés. Les erreurs de lecture ou validation CLI peuvent cependant contenir des détails du problème. Ce mode ne garantit ni anonymat, ni confidentialité, ni licence : les petits effectifs et les schémas d'absence peuvent divulguer de l'information. Les règles de publication restent à appliquer.

Le mode historique est strictement inchangé lorsque `joint_sets` et `report_scope` sont omis. Les données originales ne sont jamais écrasées par la sortie.

## Limites scientifiques

Ce module ne produit pas de test exact à cinq ou davantage d'observables ; `--joint4` et `--exact4` restent leurs routes historiques (quatre variables catégorielles selon leurs propres contrats). Un support commun complet n'identifie pas une interaction, ni un modèle nul conjoint, ni une cause. La route `--multiaxis` reste descriptive avec contexte déclaré : ses géométries dérivées de colonnes mesurées ne doivent pas servir de prédicteurs indépendants de ces mêmes colonnes. Le nouveau support n'est pas relié automatiquement à un score, une calibration de D, un flux physique ou TLog ; les 29 estimateurs et la théorie demeurent inchangés.
