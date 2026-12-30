# TLog V3.4.2 candidate : analyse H8 multiflux

## Exécuter le fichier unique

Python 3.10+, NumPy et SciPy. Pas de scripts de campagne requis pour utiliser le monolithe.

```bash
python TLog_V3_4_2_Universel_Candidate.py --verify
python TLog_V3_4_2_Universel_Candidate.py --h8 --input example_joint_request.json --output result.json
python TLog_V3_4_2_Universel_Candidate.py --analyze --input example_joint_request.json
```

`--output` crée un nouveau fichier et refuse tout écrasement. L'alias `--analyze` est identique à `--h8`. Le format antérieur `tlog-h8-v1` et `scale_contract` de S94 sont conservés. Le nouveau schéma `tlog-h8-multiflux-v1` n'est utilisé que si la requête le demande. Aucun nouveau moteur, aucun résultat de campagne dans le programme.

## Déclaration simultanée

- `axis` : vecteur de coordonnées instrumentales **commun**, strictement croissant, de nature `time` ou `scale`, `axis_unit`, `axis_provenance`, `expected_step` positif, `order: ordered`; `axis_tolerance` (défaut 1e-6) est la tolérance relative de vérification du pas.
- `group` : groupe d'observation commun déclaré. Ce nom et la provenance de l'axe doivent être déclarés pour chaque membre, à l'identique. Le logiciel ne vérifie ni la synchronisation physique ni les identités réelles.
- `cutoff` : indice exclusif de fin du préfixe : seules les observations `0:cutoff` sont examinées. L'indice est une convention de slots et non une date indépendante.
- `windows` : une à trois fenêtres ordonnées `micro`, `meso`, `macro`; `start` inclus, `stop` exclusif, toutes terminent à `cutoff`, longueurs strictement croissantes, max 4 096 slots chacune. Les quantités d'échelle externes `b` restent distinctes des durées et de `n` par le contrat optionnel S94 de chaque membre.
- `roles` : exactement `axis`, `target`, `controls` et `fluxes`; un axe-observable mesuré, une cible, au moins un contrôle et un flux, tous distincts (4 à 8 rôles). L'axe-observable est un signal **différent du vecteur des coordonnées communes** ; il ne définit ni temps ni causalité.
- `members` : un objet par rôle avec `name`, `values`, `axis`, `axis_unit`, `axis_provenance`, `group`, `value_unit`, `source`, `available_at_exclusive`; ce dernier vecteur déclare à quel slot exclusif chaque mesure devient disponible (≥ son indice + 1). Une disponibilité > cutoff provoque un refus avant conversion de la valeur tardive. L'optional `acquisition_id` sert seulement d'indicateur de provenance. Si non déclaré, le coût physique demeure inconnu.
- `backend`: `f3` ou `native`. Options par membre héritées de H8 : `resolution`, `detrend` causal, `nulls`, `proxies`, `direct_measures`, `dimension_reference`, `reference_model`, `scale_contract`. Les mesures diverses externes restent déclaratives : leur provenance réelle, leur simultanéité et leur indépendance ne sont pas vérifiées. Les références externes ne deviennent pas un nul joint. La disponibilité exclusive qualifie les valeurs des flux et les points du contrat d'échelle S94. Les mesures directes, références et hypothèses nulles externes déjà admises par H8 ne disposent pas d'une attestation indépendante de date ; elles sont donc des annexes descriptives, non des preuves prospectives. Elles ne servent pas à fabriquer les signes des 29 champs observés.
- `profile_pairs` (option, 128 orientations au plus) : `{from_role, from_field, to_role, to_field}`. Les deux extrémités peuvent désigner deux estimateurs différents, même dans un rôle. La comparaison garde uniquement les signes séparés. Aucune soustraction d'amplitudes incommensurables, sélection adaptative ou p-valeur de couple.

Le fichier `example_joint_request.json` fournit une fixture synthétique complète de quatre rôles et trois fenêtres sur des coordonnées décimales au-delà de 2^53. Les deux nuls par permutation y ont B=1 uniquement pour tester le contrat logiciel ; ce nombre ne permet pas un test scientifique utile.

## Lire les résultats

| Entrée du résultat | Interprétation |
|---|---|
| `support_axis`, `member_diagnostics`, `joint_support` | vérification numérique des préfixes, masques de slots, alignement exact S57 (coordonnées encodées en clés rationnelles de l'unité déclarée), compteurs et avertissements de copie |
| `role_reports` | chaque rôle utilise **l'analyse H8 existante**, 29 champs historiques et C1–C8, toutes les unités, supports, valeurs estimables ou refusées |
| `signed_profiles` | comparaison d'un même champ, même rôle et représentation, entre deux fenêtres de tailles différentes; delta et signe séparés, pas de dimension moyenne |
| `all_role_sign_vectors` | même champ sur tous les rôles; signes et statuts séparés, aucun classement |
| `orientation_profiles` | paires ordonnées de rôles, même champ, signes concordants/opposés/nuls ou non estimables; orientation du nom, **pas avance temporelle** |
| `explicit_cross_field_profiles` | extrémités préspécifiées et signes distincts, y compris champs différents et même rôle; pas de test d'interaction |
| `alias_indicators` | indicateurs exacts de copies/affinités numériques pour tous les couples de rôles; absence de copie exacte ne prouve pas l'indépendance |
| `C7_multiplicity` | correction Holm descriptive sur toutes les p-valeurs marginales des champs/rôles/fenêtres/représentations/nuls déclarés, refus inclus dans le dénominateur; `p_holm` reste par rôle, `p_holm_joint` ajuste cette famille globale. Aucun nul multivarié ou test de cascade n'est introduit. |
| `C8` | qualification numérique déclarée, pas la certification d'une propriété physique ; la métrologie de chaque champ reste dans son rapport |

Les lignes de `joint_support` de S57 sont indexées par les clés textuelles canoniques (leur tri d'affichage n'est pas un ordre temporel) ; les `slot_indices` conservent les indices de source, et les analyses H8 utilisent exclusivement l'ordre initial de l'axe partagé. Les catégories ne sont jamais converties en nombres. Les fenêtres imbriquées ne sont pas des réplications indépendantes. Si le support interne (plongement, hyperparamètres adaptatifs) change, le signe reste celui de **l'estimateur calculé** et ne démontre pas l'évolution d'un estimand constant. En cas de détrendage avec support tronqué, les valeurs restent visibles dans le rapport H8 mais le profil signé correspondant est refusé. Les différences sont calculées dans l'orientation petite vers grande fenêtre ; inverser algébriquement cette orientation ne crée pas d'information indépendante.

## Refus conservateurs et limites

Le contrat joint exige le préfixe complet de chaque rôle, dans le même ordre et aux mêmes coordonnées exactes. Un trou, valeur manquante, coordonnée différente, groupe/horloge déclarés divergents ou valeur disponible trop tard provoque un `REFUSED_JOINT_SUPPORT`. Il n'y a ni tri, ni interpolation, ni sélection d'une intersection favorable. La liste des slots manquants/tardifs est conservée ; aucune batterie conjointe n'est produite. Pour des acquisitions hétérogènes ou une analyse descriptive de flux partiels, utiliser encore les routes historiques `--s57-multiflux` (audit de support) et `--h8` monoflux avec déclarations appropriées. Ce refus strict est volontaire, pas une preuve d'impossibilité d'analyse partielle. Les erreurs structurelles (schéma, rôles, unités mal formées, budget) sont signalées par le CLI sans JSON de succès.

Les valeurs du suffixe ne sont pas décodées et leurs longueurs peuvent différer. Un fichier JSON doit cependant rester syntaxiquement valide. Le contrat ne peut découvrir une valeur future placée malhonnêtement dans un préfixe, une référence externe mal datée ou une erreur commune à plusieurs capteurs. Les statuts de C7 et C8 ne constituent ni des garanties statistiques universelles ni des diagnostics.

Aucun poids libre `w`, aucune modification de la référence 4. `T_log=(d−4)ln(n)` reste une hypothèse distincte. Les cas d'école et essais logiciels ci-joints ne valident ni les classes physiques ni une cascade universelle.
