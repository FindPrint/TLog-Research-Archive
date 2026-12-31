# TLog V2.5.1 — audit architectural S24
Auteur du cadre théorique : TagPrint / Zackary Drasse-Ménard.
Date : 2026-12-23. Statut : révision logicielle expérimentale, pas validation physique.

## Deux distributions distinctes
- **TLog_V2_5_1_Pipeline_Universel.py** : fichier source unique, directement exécutable. Aucun ZIP, archive de données, code base85/zlib ou script externe requis.
- **TLog_Recherche_Cumulative_S24.zip** : dossier de recherche, historique S23 conservé à l'identique et nouvelle vérification S24 sous forme de scripts/rapports, non nécessaire au fonctionnement de l'outil.

## Audit des remarques
| Point | Constat | Action |
|---|---|---|
| Sources encodées | 5 scripts exécutables compressés en S23 | Source statique lisible. Branche v6.2 isolée par sélection explicite, sans exécution de chaînes de code. |
| Redéfinitions tardives | 9 symboles du noyau | 7 bases explicitement nommées, 2 anciennes définitions non utilisées retirées; aucune redéfinition silencieuse. |
| Théorie | Empreinte historique de référence incompatible avec le texte effectivement embarqué | Deux textes embarqués préservés à l'octet près; deux empreintes vérifiées. L'ancienne référence externe n'est pas authentifiée. |
| Validation du groupe | Condition de longueur redondante | Suppression de la condition devenue caduque. |
| Nuls séquentiels | Effectivement séquentiels | `--jobs` transmis à l'axe externe; une graine par nul, réassemblage dans l'ordre. Aucun gain de vitesse garanti. |
| Résultante | Poids C2 et C3 d'origine hétérogène; seuil commun .95 heuristique | Aucun changement scientifique silencieux. Comparer les preuves calibrées par ancre, les discordances et leur couverture sur données indépendantes. |
| Plancher 0.07 | Commun à mean/topk | Maintenu pour parité. Tester séparément seuil d'effet minimal physique, calibration conditionnelle au mode et dispersion nulle; ne pas choisir après le test. |
| T_log et d=4 | Pour n>1, T_log/log(n)=d-4; à n fixe, même ordre. | Théorie conservée. Distinguer dimension estimée, dynamique, régime et qualité de mesure. Faux positif sous nul et gain incrémental à vérifier séparément. |

## Dépendances
Noyau : Python >= 3.10, NumPy, SciPy. Branche de compatibilité v6.2 (activée uniquement par `--pipeline`) : dépendances scientifiques/graphique supplémentaires, inspectables via `--doctor`, sans installation automatique. Pas d'API externe ou payante nécessaire. Ne pas confondre autonomie du fichier source et absence de bibliothèques tierces. La branche native fonctionne sans charger la v6.2. Le chargeur standard de Python peut importer ce même fichier en mode de compatibilité pour l'API programmatique; il n'exécute aucun blob ni source téléchargée. Le mode CLI de compatibilité sélectionne directement ses définitions dans le fichier.

## Usage de l'outil
```sh
python TLog_V2_5_1_Pipeline_Universel.py --verify
python TLog_V2_5_1_Pipeline_Universel.py --doctor
python TLog_V2_5_1_Pipeline_Universel.py --selftest-all
python TLog_V2_5_1_Pipeline_Universel.py --mode axe --input flux.csv --control controle --rotations --jobs 1
python TLog_V2_5_1_Pipeline_Universel.py --pipeline --help
```
Ablations flux S10, profils discrets S8, contrôles de résolution S11, tests joint4/exact4 et contrats d'observation conservés comme fonctions d'analyse applicables à des données nouvelles. Les bancs historiques et les données empiriques ne figurent pas dans l'outil.
Le parallélisme est facultatif; sur le petit banc de parité, deux threads sont plus lents; une tâche reste la valeur par défaut.

## Rejeu
Depuis la racine extraite du ZIP :
```sh
python S24/build.py
python S24/audit_parity.py
python S24/TLog_V2_5_1_Pipeline_Universel.py --selftest-all --output S24/audit/selftest_replay.json
python S24/TLog_V2_5_1_Pipeline_Universel.py --s8-discrete --test --output S24/audit/s8_replay.json
python S24/TLog_V2_5_1_Pipeline_Universel.py --s10-ablation S23/outil/fixtures/flux.csv S23/outil/fixtures/flux_held.csv --output S24/audit/s10_replay.json
python S24/TLog_V2_5_1_Pipeline_Universel.py --s11-guard --test --output S24/audit/s11_replay.json
python historique/TLog_F25_Archive_Recherche_S23.py --s23-verify
```
Le fichier S23/outil/... est une fixture gelée de comparaison, pas la distribution actuelle. L'archive historique S23 contient 3 738 payloads vérifiés et conserve l'ancienne chaîne; certaines données sources externes volumineuses ne sont pas dupliquées (provenance dans le dossier S23). Les scripts et résultats de recherche restent distincts de l'outil.

## Résultats exécutés
- `--verify` : les deux textes théoriques et source statique v6.2 vérifiés, succès également dans un répertoire isolé avec uniquement l'outil et son CSV utilisateur.
- `--selftest-all` : 49/49 natifs et 11/11 rapides, code retour 0.
- 13/13 parités des sorties avec S23 (seuls version et champs de chronométrage exclus).
- 5/5 parités jobs=1/2 : permutation, blocs, décalage circulaire, nul lisse bloc et nul lisse phase. Rotations, topk, mode harmonique, scan local activés.
- Code AST de la branche historique v6.2 identique à la source extraite de S23. Aucun symbole de fonction/classe natif ou historique redéfini au niveau de sa branche et aucun appel direct à exec/eval/compile dans le nouveau fichier.
- S8 : 12/12 tests logiciels; S10 : 6 axes orientés, 18 configurations de groupes; S11 : 9/9 contrôles. Codes de retour 0.
- v6.2 : exécution réelle mode fast sur CSV 128 points, code retour 0, `master_results.json` présent. L7b, validation harmonique et options lourdes désactivées pour ce smoke; ce n'est pas une validation des modes full/robust. Voir le log et les fichiers dans `S24/audit/pipeline_smoke/`.
- Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 (voir doctor.json). Numba et Plotly absents; chemins concernés non testés.

Commande CLI v6.2 utilisée :
```sh
MPLCONFIGDIR=/tmp/tlog24-mpl OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python S24/TLog_V2_5_1_Pipeline_Universel.py --pipeline --input S23/outil/fixtures/flux.csv --target signal --control controle --control-mode single --target-mode fixed --domain generic --mode fast --horizon 3 --seed 42 --no-harmonic-validation --no-l7b --no-dashboard --no-telemetry --max-workers 1 --output S24/audit/pipeline_smoke
```
- Les 3 sorties S8/S10/S11 ont également été recalculées avec S23 : égalité des objets JSON et vérification des octets dans optional_parity.json.
