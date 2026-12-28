# S80-E — Contrat logiciel du nuage F3 non ordonné (candidate autonome V3.2.6)

**Candidature technique distincte, non active et non adoptée.** Le fichier de référence V3.2.5 et les formulations théoriques restent inchangés. Ce travail ne déduit aucun régime physique, ne calibre aucune dimension ni la référence 4 et n'intègre aucune campagne au moteur. La candidate est un seul fichier Python statique, sans module externe au-delà des dépendances historiques NumPy/SciPy. Aucun modèle, résultat de S80-A/B/C/D ni nouveau texte théorique ne figure dans cette source.

## Périmètre et défauts reproduits

- Parent complet V3.2.5 : SHA-256 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`. Le code `f3_subsample_cloud` retient `cloud[::ceil(n/420)]` au-delà du cap. Pour un nuage **déclaré non ordonné**, il ne conserve pas nécessairement le même multiensemble de points sous permutation de lignes. À 768 points, l'inversion échange les deux parités; à 421 points, l'inversion seule ne suffit pas à montrer ce défaut, mais le support baisse à 211 points. Cette décimation est cohérente pour un signal temporel et son exclusion de voisinage en slots bruts; elle n'est pas automatiquement fautive dans ce contexte. Le comportement historique est préservé.
- `f3_compute_holographic_state(x, cloud=None)` appelait uniquement `f3_compute_29_estimators(x)`; le nuage externe était silencieusement ignoré. La recherche des sites d'appel du monolithe et des sources archivées du dépôt épinglé S79 n'a trouvé que l'appel interne avec x seul. Cette recherche ne certifie pas tous les appels d'utilisateurs externes. La candidate conserve la signature mais **refuse explicitement tout `cloud` non nul** par `ValueError` au lieu de fabriquer des ancres qui mélangent série et nuage. L'appel historique `f3_compute_holographic_state(x)` reste inchangé.

## Contrat opt-in

`s80_f3_cloud_detail(cloud, order="unordered", max_points=420, seed=0, k=10, theiler=0)`

1. Déclaration explicite `unordered` et exclusion temporelle obligatoirement nulle. Une déclaration n'est ni une preuve d'échangeabilité IID, ni une qualification physique. Le contrat ne réordonne jamais une série temporelle choisie pour une analyse chronologique.
2. Coordonnées reçues réelles et finies, converties en float64. Les tableaux entiers et les flottants de précision supérieure dont la conversion serait effectivement destructive sont refusés, y compris pour les NPY. Les entiers d'une séquence mixte sont vérifiés avant perte par coercition. Une source CSV est déjà lue en binaire64, sans reconstruction de précision décimale source. Les lacunes ne sont jamais supprimées.
3. Tri lexicographique de lignes du multiensemble, avec normalisation des zéros signés. Si le nombre excède le cap, choix pseudo-aléatoire PCG64 de rangs canoniques sans remise, graine explicite et rangs sélectionnés triés. Taille de support exactement min(n, cap). Aucune déduplication. Cela assure le **même multiensemble et le même calcul** pour deux permutations des mêmes coordonnées reçues, à budget/graine/versions numériques fixés. Aucune invariance aux transformations de coordonnées ou de métrique n'est revendiquée.
4. Empreinte SHA-256 des octets binaire64 little-endian du support retenu, dimensions de cette matrice déclarées séparément, n nominal et retenu, nombre de lignes dupliquées, colonnes actives et statut de chaque colonne, `stride_raw_slots=null`. Les colonnes exactement constantes sont déclarées et exclues; une variation non résolue ou perdue par la sélection entraîne une abstention. Les duplications sont conservées et les gardes de voisinage historiques peuvent refuser l'estimation. Les coordonnées retenues et actives sont standardisées, puis employées séparément par TwoNN et Levina–Bickel F3. Impossible de confondre `n_effective=null` ou `physical_size=null` avec le nombre de points.
5. Cap technique explicite entre 6 et 2048 pour borner la mémoire quadratique des distances; prendre max_points≥n dans cette plage utilise tous les points. Graine comprise entre 0 et 2^63−1. Les méthodes historiques ont conservé leur valeur par défaut 420; seul un paramètre mot-clé `max_points` est ajouté aux deux méthodes directes pour éviter une deuxième sous-sélection du support choisi. Aucun changement du filtre Theiler en slots chronologiques. Aucun choix de cap, de graine ou de métrique ne constitue une calibration scientifiquement adoptée.

L'ordre canonique + PCG64 est **une méthode différente** de la sélection par empreinte testée dans le volet scientifique S80-A. Les tests logiciels de la présente candidate n'attestent ni l'exactitude géométrique ni l'intérêt prédictif de cette méthode; les conclusions de A ne la valident pas automatiquement. L'ancien moteur natif et le F3 temporel restent distincts.

## Entrée CLI indépendante

```bash
python TLog_V3_2_6_Universel_Candidate.py --s80-f3-cloud \
  --input nuage.npy --columns x1,x2,x3,x4 --order unordered --max-points 420 --seed 0
```

CSV avec en-tête ou NPY numérique; colonnes distinctes explicites (NPY : x1,x2,…). `--output rapport.json` facultatif et distinct de l'entrée et du monolithe. Écriture JSON stricte sans NaN/Infinity, sorties non disponibles à null. Une incohérence des paramètres ou des chemins produit un refus CLI à code non nul; elle n'est pas une conclusion scientifique. Les sorties courantes et le format de l'ancienne analyse restent préservés hors route optionnelle.

## Rejouer

Le fichier source doit rester nommé tel quel dans un répertoire isolé, avec ses dépendances historiques. Le script de génération `build_candidate.py` requiert strictement le parent V3.2.5 haché ci-dessus et le fragment `s80_extension.py`. Le diff est fourni pour lecture, pas pour remplacer le modèle actif.

```bash
python build_candidate.py /chemin/TLog_V3_2_5_Universel_Candidate.py TLog_V3_2_6_Universel_Candidate.py
python TLog_V3_2_6_Universel_Candidate.py --verify
python TLog_V3_2_6_Universel_Candidate.py --selftest-unified
python TLog_V3_2_6_Universel_Candidate.py --selftest-all
python audit_s80e.py /chemin/TLog_V3_2_5_Universel_Candidate.py TLog_V3_2_6_Universel_Candidate.py
```

Le script d'audit ne fait appel à aucun ajustement appris ni à aucune réserve scientifique. Il reconstruit les supports canoniques par tri de tuples Python indépendant du tri NumPy de la candidate; contrôles de compatibilité bitwise contre le parent (les mêmes observations, graines et exclusions temporelles), deux textes théoriques exacts, refus explicites, tests CLI avec JSON strict et chemins même/hardlink/symlink protégés. La source et les tests d'entrée sont distincts du moteur.

## Décision

Aucune activation de la V3.2.6 sur main en remplacement du parent, aucune admission automatique du signal TLog ou de la référence 4. Toute future promotion exigerait un protocole prospectif démontrant l'intérêt de la **méthode précise** utilisée, notamment sensibilité aux graines et couverture, équivalence ou amélioration métrologique par familles et budgets; les tests logiciels manifestent seulement l'invariance à l'ordre du support choisi.

## Résultats techniques vérifiés

Candidate SHA-256 `0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636`, parent intact. La première révision interne a passé les tests intégrés mais l'audit de conception indépendant a signalé le risque de conversion int64/longdouble. Ce risque a été traité avant gel de la candidate finale et les tests ont été rejoués. Aucun résultat scientifique n'est sélectionné par ce changement.

- `--verify` : théorie originale et V2.4 exactes, 21 sections scellées, registre 29 champs exact, sceau intégral conforme et parent complet vérifié.
- `--selftest-unified` et `--selftest-all` : réussis. Natif complet 49/49, tests rapides 24/24, F3 9/9, les 11 extensions toutes réussies, dont les 13 tests S80.
- Audit externe : **626 contrôles nommés**, tous réussis. Les sorties historiques par défaut sont bit-identiques dans les cas testés, y compris distances avec exclusions temporelles, TwoNN, LB scalaire/détail, les 29 champs et ancres x seul; les 29 ne sont pas moyennés. Tests de refus de conversion, nuage constant, lacunes, non-résolution, doublons, ties, paramètres invalides, chemins CLI et réponse JSON stricte inclus. Cas à support insuffisant restent non estimables.
- Rejeu dans un second répertoire : construction depuis le parent exact et fragment, puis audit externe. Source candidate et JSON d'audit identiques bit à bit. Le temps d'exécution des auto-tests complets n'est pas un invariant interplateforme.

| n d'entrée | historique : n retenu / stride | même support en inversion ? | S80 : n retenu / égalité en inversion |
|---:|---:|---|---|
| 419 | 419 / 1 | oui | 419 / exacte |
| 420 | 420 / 1 | oui | 420 / exacte |
| 421 | 211 / 2 | oui (mais permutation quelconque non garantie) | 420 / exacte |
| 422 | 211 / 2 | non | 420 / exacte |
| 768 | 384 / 2 | non | 420 / exacte |

Sur le nuage synthétique de test (graine publiée dans l'audit, non réserve S80-A), l'ancien LB F3 à 768 points passe de **4,072903934** à **4,093584181** après inversion; la route S80 donne exactement **3,936774202** dans les deux ordres. Cette différence avec le parent n'est pas une amélioration de précision démontrée : le nombre de points, la sélection et la standardisation associée sont différents. La route historique n'est pas modifiée. Les permutations arbitraires sont également contrôlées, pas uniquement l'inversion. Les chiffres illustrent uniquement un problème de dépendance du support et une correction du contrat opt-in, pas un seuil physique.

Les rapports JSON, stderr de tests, patch, source et script de génération sont inclus. Le contrôle est effectué dans l'environnement enregistré dans `summary.json`; il ne prétend pas couvrir toutes les versions de NumPy/SciPy, architectures ou appels d'utilisateurs externes.
