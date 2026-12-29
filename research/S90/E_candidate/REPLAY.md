# Rejouer S90-E — correction logicielle relative des axes

Aucun jeu humain, aucune donnée externe, aucune réserve scientifique n'est requis. Cette archive de preuve ne remplace pas le fichier Python autonome, livré séparément. Elle contient les scripts, les témoins artificiels et les résultats des tests. Vérifier les sommes SHA-256 du manifeste après extraction.

## Entrées gelées

- `TLog_V3_3_1_Universel_Candidate.py`, SHA-256 `d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c` (parent immédiat, archive S89).
- `TLog_V3_3_0_Universel_Candidate.py`, SHA-256 `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3` (série S83, seulement pour la régression S89).
- Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Linux x86-64 (environnement effectivement essayé). Les commandes supposent le shell POSIX ; sous Windows utiliser Python et l'équivalent de sha256sum. Pour les contrôles parallèles, limiter BLAS/OMP à un fil.

Depuis le répertoire extrait, avec les deux parents dans le même répertoire (ou fournir leur chemin réel) :

```sh
sha256sum -c MANIFEST.sha256
sha256sum -c PRE_REPAIR_TESTS.sha256
(cd root_independent && sha256sum -c FROZEN.sha256)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python build_candidate.py --parent TLog_V3_3_1_Universel_Candidate.py --out TLog_V3_3_2_Universel_Candidate.py --audit rebuilt_audit.json
sha256sum TLog_V3_3_2_Universel_Candidate.py
cmp build_audit.json rebuilt_audit.json
python test_axis_s90.py --parent TLog_V3_3_1_Universel_Candidate.py --candidate TLog_V3_3_2_Universel_Candidate.py --out rebuilt_tests.json
cmp test_axis_s90.json rebuilt_tests.json
python root_independent/test_axis.py TLog_V3_3_1_Universel_Candidate.py
python root_independent/test_axis.py TLog_V3_3_2_Universel_Candidate.py
python historical_cli_probe.py TLog_V3_3_2_Universel_Candidate.py > rebuilt_historical_cli.json
python audit_v331.py --parent TLog_V3_3_0_Universel_Candidate.py --candidate TLog_V3_3_2_Universel_Candidate.py --out rebuilt_s89.json
python TLog_V3_3_2_Universel_Candidate.py --verify > rebuilt_verify.json
python TLog_V3_3_2_Universel_Candidate.py --selftest-all > rebuilt_selftest_all.json
```

Le premier audit indépendant est censé signaler des échecs sur le parent ; c'est le témoin historique, non un nouveau problème de la candidate. Les résultats de durée, chemins temporaires et détails dépendants de la plateforme ne sont pas tenus d'être bit-à-bit identiques ; comparer les statuts et les valeurs pertinentes. Le build déterministe doit donner l'empreinte `ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225`.

`DIAGNOSTIC_PUBLIC.json` est une projection du diagnostic d'origine qui omet uniquement les chemins hôte et les lignes du traceback. Pour reproduire le diagnostic original, voir `reproduce_parent.py` : ses chemins de travail supposent une arborescence locale `s89/E/` et `s90/E/`. Les témoins S19 artificiels originaux sont également inclus dans `fixtures/`. Le résultat brut non projeté est conservé dans la sauvegarde scientifique privée ; il ne contient pas une nouvelle expérience.

Aucun contrôle ci-dessus ne constitue une validation de la causalité, de la dimension physique ou de l'universalité de TLog.
