# Rejouer S94-A

Placer le parent V3.4.0 exact à côté du dossier A (chemin parent). Le fichier candidat V3.4.1 du dossier A fonctionne seul, sans les fichiers de campagne.

Pour reproduire la dérivation et les contrôles, utiliser un environnement Python 3.10+ avec NumPy/SciPy ; résultats originaux sous les versions consignées dans `ENVIRONMENT.json`. Le script d'audit source reconstruit dans un répertoire temporaire, conserve le candidat livré, vérifie les sections et l'AST.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
python audit_source.py
python TLog_V3_4_1_Universel_Candidate.py --verify
python TLog_V3_4_1_Universel_Candidate.py --selftest-unified
python TLog_V3_4_1_Universel_Candidate.py --selftest-all
python test_s94.py
```

Pour le rejeu strict des rapports, avec des noms de fichiers nouveaux :
```bash
PYTHONHASHSEED=0 python TLog_V3_4_1_Universel_Candidate.py --h8 --input example_request.json > replay_h8.json
PYTHONHASHSEED=123 python TLog_V3_4_1_Universel_Candidate.py --analyze --input example_request.json > replay_alias.json
cmp replay_h8.json replay_alias.json
cmp replay_h8.json example_full_result.json
```

Le résultat des tests complets comporte des durées locales : les logs ne sont pas censés être identiques à l'octet sur un autre système. Les contrôles numériques et statuts des tests doivent réussir. Le rejeu strict indiqué porte sur le témoin H8, pas les logs avec durées. Les sources historiques sont inchangées, aucun résultat scientifique n'est nécessaire pour lancer le code monolithique.
