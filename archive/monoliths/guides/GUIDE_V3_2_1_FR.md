# TLog V3.2.1 — guide de qualification technique
Version interne 3.2.1-candidate-s57, gel final R2 : 1 311 010 octets, SHA-256 db90cdfc0da8e4d132cb40b00271ddf22e85cd9f530232c7c840bae57f7355f3. Un seul fichier Python, lisible et autonome avec les dépendances existantes (NumPy/SciPy pour le cœur; éventuelles dépendances du moteur historique uniquement à la demande). Les archives de recherche ne sont jamais nécessaires pour exécuter l'outil. Aucun téléchargement, entraînement automatique de modèle ou nouveau détecteur physique n'est ajouté.

La V3.2.1 dérive de V3.2.0-S55A; les anciens textes et résultats sont préservés. Comparer l'empreinte brute de la candidate au manifeste public avant d'exécuter la vérification. Le sceau interne protège l'intégrité structurelle, pas l'identité cryptographique de l'auteur. Les sorties F1/F2/F3 historiques restent accessibles pour la reproduction. Les nouveaux modes sont opt-in et descriptifs.

## 1. Vérifier et découvrir l'outil

```sh
python TLog_V3_2_1_Universel_Candidate.py --verify
python TLog_V3_2_1_Universel_Candidate.py --capabilities
python TLog_V3_2_1_Universel_Candidate.py --selftest-all
python TLog_V3_2_1_Universel_Candidate.py --help-all
```

Les tests logiciels ne démontrent pas de validité universelle de T_log, une phase ni une causalité.

## 2. Qualifier la croissance locale des voisins

À partir d'un CSV avec une colonne x, dont le pas de temps de 20 ms est connu et dont l'ordre est déclaré :

```sh
python TLog_V3_2_1_Universel_Candidate.py --qualified-growth --input serie.csv --column x --backend f3 --order ordered_time --dt 0.02 --clock-provenance "horloge calibrée déclarée" --resolution 0.001 --output croissance.json
```

La pente par pas peut être exprimée par unité de temps seulement si le pas positif et sa provenance sont déclarés. Le logiciel ne certifie pas l'horloge. Pour du IID/nuage non ordonné, déclarer `--order unordered` et ne jamais inventer dt; le mode croissance refuse une interprétation ordonnée. Sans provenance temporelle, une pente par indice reste un descripteur et non un taux physique.

Options : backend native ou f3, paramètres de plongement m/tau, exclusion Theiler et horizon de suivi facultatifs. Les choix explicites sont contrôlés. La géométrie expose le support initial, les voisins suivis, les paires positives et refusées à chaque pas et l'intersection fixe possible. Les comptes de voisins chevauchants ne sont pas des échantillons indépendants. La primitive historique MaxLyapunov reste disponible pour compatibilité mais ne doit pas être utilisée seule pour déclarer le chaos.

## 3. Qualifier les 29 champs

```sh
python TLog_V3_2_1_Universel_Candidate.py --qualified-battery --input serie.csv --column x --backend native --order ordered_time --dt 0.02 --clock-provenance "horloge calibrée déclarée" --resolution 0.001 --output qualifie.json
```

Choisir `--backend f3` pour la batterie F3. Les valeurs historiques sont accompagnées de leur type (numérique/catégoriel), quantité, unité, support connu, statut, résolution et qualification temporelle. AVAILABLE_ZERO désigne une valeur calculée égale à zéro, pas une propriété physique nulle démontrée. Une valeur absente ou une dispersion non résolue ne devient jamais zéro. Si une métadonnée de support n'est pas exportée par l'estimateur historique, l'outil le dit sans inventer de taille effective.

CorrelationD2 native documente le plateau et les dimensions parcourues; F3 estime une pente sur une grille, pas un plateau multi-m. Un avertissement numérique est distingué du plateau retenu et d'une éventuelle absence d'estimation. Les champs C4 restent des témoins, et une catégorie de régime spectral n'est pas un score numérique à moyenner avec les dimensions.

## 4. Comparer plusieurs flux avec leurs supports

Exemple de fichier fluxes.json entièrement synthétique :

```json
{
  "fluxes": [
    {"name":"A","group":"g","values":[1,null,3],"timestamps":["1700000000000000000","1700000000000000001","1700000000000000002"],"timestamp_unit":"ns","ordered":true,"clock_id":"clock1","unit":"V","acquisition_id":"source_A","acquired_count":3},
    {"name":"B","group":"g","values":[5,7,null],"timestamps":["1700000000000000001","1700000000000000002","1700000000000000003"],"timestamp_unit":"ns","ordered":true,"clock_id":"clock1","unit":"V","acquisition_id":"source_B","acquired_count":3}
  ]
}
```

```sh
python TLog_V3_2_1_Universel_Candidate.py --s57-multiflux --input fluxes.json --output supports.json
```

Le rapport conserve les trois slots de chaque flux : deux horodatages communs, un seul point commun valide, un point propre valide de chaque côté. Les timestamps ns représentés en chaînes décimales sont convertis exactement sans arrondi binaire de l'époque. Le sens des différences est cible moins contrôle; la différence commune vaut +4 pour A→B et −4 pour B→A. Les données ne sont pas interpolées, compactées ou transformées en corrélation causale. Les horloges incompatibles ou incomplètes empêchent l'alignement qualifié. Deux horloges non déclarées ne produisent au mieux qu'une coïncidence numérique non qualifiée. Les unités déclarées doivent être identiques pour soustraire des valeurs; aucune conversion implicite. Les identifiants d'acquisition servent à dédupliquer un coût déclaré, non à prouver l'indépendance des mesures.

## 5. Quand s'abstenir

Ne pas interpréter automatiquement une pente positive comme chaos, une dimension supérieure à 4 comme instabilité ou un désaccord entre flux comme mécanisme causal. Les signatures sont conditionnelles au support, à l'instrument, aux modèles nuls et aux comparateurs physiques du domaine. Une mesure réellement complémentaire peut lever certaines ambiguïtés, mais les défaillances communes et les configurations observationnellement identiques restent indiscernables. La qualification logicielle améliore la fiabilité de l'outil; la validation scientifique exige encore des réserves indépendantes.

**Précision JSON S57-R1 :** dans le mode multi-flux, les littéraux décimaux d'horodatage sont lus exactement avant conversion en clés rationnelles. Le contre-exemple de deux époques séparées d'une nanoseconde a motivé cette correction. Si un logiciel en amont a déjà arrondi/converti en float et fusionné les instants, aucune API ne peut reconstruire l'information perdue; préférer les timestamps entiers ou chaînes décimales exactes. La conversion ordinaire des valeurs mesurées est distincte de celle des horodatages.
