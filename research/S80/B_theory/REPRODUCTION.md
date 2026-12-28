# Rejeu de S80-B (dans une copie nouvelle de l'archive)

L'expérience et ses contrôles n'ont pas besoin du monolithe ; le témoin mathématique `math_checks.py` seul importe la V3.2.5 pour tester `scale_tension`. Source publique épinglée :

https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/fc3264dfd029b4b683eb4861a62d6399eb009563/TLog_V3_2_5_Universel_Candidate.py

SHA-256 : e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc.

Python 3.10+, NumPy/SciPy. Vérifier MANIFEST.sha256 et FROZEN.sha256 dans le dossier extrait avant tout calcul. Le mode `held` refuse un fit dont les SHA de protocole/script diffèrent ; vérifier aussi le SHA du fichier fit par FROZEN avant cette opération. Ne pas écraser la réserve archivisée.

```bash
sha256sum -c MANIFEST.sha256
sha256sum -c FROZEN.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s80b.py dev --out dev_replay
cmp dev/fit.json dev_replay/fit.json
cmp dev/groups.json dev_replay/groups.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s80b.py held --out held_replay --fit dev/fit.json
cmp held/groups.json held_replay/groups.json
cmp held/predictions.json held_replay/predictions.json
cmp held/summary.json held_replay/summary.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_s80b.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python math_checks.py --monolith TLog_V3_2_5_Universel_Candidate.py
```

Le rejeu bit à bit a été contrôlé sur l'environnement indiqué ; la comparaison numérique entre stacks BLAS/versions différentes doit être traitée comme une question séparée. L'audit réimplémente les formules (stationnarité, prédictions, pertes, étapes statistiques) sans importer le runner. Les groupes sont synthétiques ; aucun fichier de source brute tiers n'est inclus.
