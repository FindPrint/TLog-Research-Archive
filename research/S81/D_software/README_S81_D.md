# S81-D — Vérification du monolithe unique et ergonomie de V3.2.7

## Périmètre et décision

Vérification logicielle sur de petites données artificielles (pas de réserve scientifique). La version active gelée V3.2.5 reste intacte. La candidate S80 V3.2.6 est préservée telle quelle. La nouvelle **V3.2.7-candidate-s81** est une proposition d'interface uniquement, autonome en un seul `.py`. Elle n'est pas une nouvelle validation de TLog, de la référence 4, de C1–C8 ni d'un mécanisme physique ; aucune promotion automatique n'est effectuée.

- SHA-256 V3.2.6 : `0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636`.
- SHA-256 V3.2.7 : `c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7`.
- 21 sections, registre des 29 champs, deux textes théoriques et scellement intégral vérifiés. Le parent exact est déclaré par `--verify`.

## Ce qui est réellement corrigé

| Contrôle reproduit sur V3.2.6 | Correction candidate |
|---|---|
| `--audit-output` placé au début est assimilé à une route de recherche archivée (code 1). Les variantes longues `--audit-output=...` et `--seed=...` au début souffrent de la même règle de routage. | Reconnaître le nom de l'option avant `=` et permettre `--audit-output`. Les options précédemment valides gardent le comportement. |
| `--f3 missing.csv --json` déclenche une exception FileNotFoundError (traceback/code 1). | Une erreur de lecture qualifiée devient une erreur CLI courte (code 2, stderr), aucun résultat fabriqué. |
| Un CSV avec guillemet non fermé, via `--s80-f3-cloud`, déclenche `_csv.Error` (traceback/code 1). | Erreur CLI courte, stderr et code 2. |
| L'aide de `--loupe`/`--multiaxis` annonce V3.1.0, et le titre du rapport HTML F3 annonce V7.1 au lieu de la distribution. | Version globale exacte dans l'aide et le titre HTML. `--f3 --version` conserve volontairement la version du moteur F3. |
| En-tête chronologique difficile à parcourir, aide dispersée. | Carte des sections et premiers pas dans la docstring du fichier; nouvelles recettes dans `--help-all`. |

Aucune formule, seuil, fenêtre, modèle nul, pondération, famille d'estimateurs, qualificatif physique ou règle de décision n'a été redéfini. Tous les 334 noms de classes/fonctions de niveau supérieur restent présents ; 328 AST sont identiques, les six autres concernent uniquement le manifeste, les dispatchers ou aides CLI et la gestion d'erreurs de lecture. La parité réelle de F1 et F2, sur le même signal, ne diffère que par le champ `version`. L'import sans exécution CLI est silencieux dans les deux versions. Les deux textes retournés par les commandes de théorie sont identiques octet pour octet.

## Portabilité vérifiée — périmètre exact

Deux installations Python sur **le même système Linux x86-64** :

| Configuration | Python / NumPy / SciPy | Bibliothèque numérique |
|---|---|---|
| A | 3.12.16 / 2.3.5 / 1.17.0 | scipy-openblas 0.3.30 |
| B | 3.13.5 / 2.2.4 / 1.15.3 | BLAS/LAPACK Debian 3.12.1 |

Les processus ont été lancés avec `OPENBLAS_NUM_THREADS=1` dans des dossiers ne contenant que le monolithe, sans charger les anciennes sources ni réseau. La candidate V3.2.6 réussit `--selftest-all` dans les deux configurations : 49 tests natifs, 24 rapides, 9 F3 et 11 suites d'extensions (89 sous-tests déclarés). Les champs de diagnostic peuvent différer à de très petits niveaux numériques entre environnements ; ni égalité binaire inter-environnement ni disponibilité Windows/macOS/ARM/AMD/Intel distincte ne sont prétendues. La numérotation candidate est gardée : la réussite logicielle ne dit rien de la performance des détecteurs sur le terrain.

V3.2.5 active : `--verify` et `--selftest-unified` contrôlés positivement dans A. V3.2.7 : `--verify` dans A/B et `--selftest-unified` dans B réussis. Le contrôle complet exact de V3.2.7 dans A a réussi : 49/49 natifs, 24/24 rapides, 9/9 F3 et les 11 suites d'extensions (89 sous-tests déclarés). La phase native a duré 151,931 secondes.

## Contrôles humains réels

27/27 vérifications CLI sur le fichier final, avec sorties machine valides JSON (ou codes d'erreur attendus, sans confusion avec résultat scientifique). Exemples :

- Contrat d'axe ordinal (`index`) et temps déclaré régulier (96 valeurs, pas déclaré 0,1 s). L'horloge physique reste **non vérifiée** ; la qualification du contrat n'est pas une preuve de temps physique.
- Les lacunes sont refusées ; l'entrée et les alias de sortie directs ou par lien physique ne peuvent être écrasés.
- Batterie non ordonnée : registre de 29 champs, SpectralRegime catégoriel et sans assimilation à une dimension; MaxLyapunov et les autres lectures temporelles historiques peuvent demeurer présents à titre descriptif mais portent une qualification temporelle négative. Ne pas interpréter ces valeurs comme mesures du temps ou de chaos.
- Route prospective : coupe explicite à 96 slots, le suffixe non numérique n'est pas converti ; aucune qualification causale.
- Nuage non ordonné : 421 points, sélection canonique sous plafond, inversion des lignes donnant rapport identique ; `--theiler 2` refusé, conversion int64 destructive vers float64 refusée.
- `--f3` et `--blackbox` : JSON identiques pour les mêmes paramètres. Rapport HTML volontairement demandé seulement : mêmes résultats, échappement du texte HTML des données (`<script>`), chemin d'entrée protégé. Rapport HTML statique ~1,99 Mo, il n'est ni une image scientifique ni une méthode de prédiction visuelle.

## Conseils d'utilisation

```sh
python TLog_V3_2_7_Universel_Candidate.py --help-all
python TLog_V3_2_7_Universel_Candidate.py --doctor
python TLog_V3_2_7_Universel_Candidate.py --verify
python TLog_V3_2_7_Universel_Candidate.py --input donnees.csv --column x --axis-kind index --qualify
python TLog_V3_2_7_Universel_Candidate.py --qualified-battery --input donnees.csv --column x --order unordered
python TLog_V3_2_7_Universel_Candidate.py --s80-f3-cloud --input nuage.csv --columns x,y --order unordered
```

Les trois voies ne donnent pas nécessairement le même estimand ; analyser le support et les unités avant comparaison. En mode temporel, déclarer l'axe, les unités, la cadence et la provenance. Dans le cas de points sans chronologie, prendre la route géométrique explicite. `--help` est disponible séparément sur chaque route.

## Limites laissées visibles et prochaines actions

- `--f3 --selftest --report` ignore la rédaction du rapport HTML (audit S81-E, cas à clarifier lors d'un prochain correctif). Ce n'est pas réparé ni maquillé en succès.
- `--loupe` peut produire un JSON très volumineux ; un résumé humain compact et des figures opt-in avec identifiant de support, unités, incertitude et status sont à développer séparément. Le JSON complet doit rester disponible. Une image dérivée des mêmes données ne crée pas une observation physique supplémentaire.
- Aucune réécriture massive des sections numériques ; les anciens choix statistiques et différences entre F1/F2/F3 restent visibles. Les C1–C8 sont une proposition théorique à tester indépendamment ; le moteur ne les renomme pas en vérité de terrain.
- Ne pas utiliser les tests logiciels comme preuve physique. Il faut une validation prospective indépendante et des données de référence nécessaires avant de modifier une loi ou promouvoir un détecteur.

## Reproduction du dossier

`build_candidate.py PARENT.py CANDIDAT.py` vérifie le SHA-256 parent, génère la candidate sans modification du parent, recalcule exactement les empreintes de section et le sceau global. Les scripts `probe.py`, `audit_parity.py` et `visual_probe.py` créent des données artificielles dans des répertoires temporaires. `probe.py` peut être lancé sur la candidate, tandis que `audit_parity.py` requiert le fichier parent exact et la candidate gelée exacte. Le patch textuel `parent_to_candidate.diff` est fourni pour relecture. `MANIFEST.sha256` couvre les fichiers du dossier, hors manifeste lui-même.
