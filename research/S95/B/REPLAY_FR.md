# Rejeu S95-B

Monolithe utilisé : **TLog_V3_4_1_Universel_Candidate.py** SHA256 38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2. Téléchargement officiel : https://github.com/FindPrint/TLog-Research-Archive/releases/download/s94-signed-scale-contract-evidence/TLog_V3_4_1_Universel_Candidate.py

Le fichier n'est pas dupliqué dans ce ZIP. Décompressez l'archive et placez le monolithe dans son dossier parent ou renseignez TLOG_MONOLITH avec son chemin. Les versions Python/NumPy/SciPy/scikit-learn sont dans ENVIRONMENT.json. Les simulations ne nécessitent ni réseau, ni personne, ni données privées. Les données sont déterministes pour cet environnement. Limitations de portabilité numérique signalées dans les rapports antérieurs TLog.

Commandes :
```bash
sha256sum -c SHA256SUMS
sha256sum -c PREHELD_SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python recover_r1.py replay
python audit_held.py
```

Pour reconstruire tout le banc depuis zéro (dans **une copie séparée** du dossier, ne pas écraser les archives publiées) :
```bash
# Copiez run.py, recover_r1.py, PROTOCOL_FR.md, ENVIRONMENT.json dans un dossier neuf.
# Exportez TLOG_MONOLITH si le monolithe n'est pas dans le parent.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py preheld
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py held   # writes held.json, then exits with the preserved shadowing error
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python recover_r1.py recover
```

Le code a gelé les tables DEV/CAL et le seuil avant HELD. L'exécution de replay vérifie les prérequis puis recalcule quatre mondes HELD et intégralement les statistiques à partir des acquisitions conservées. L'audit indépendant recalcule les réponses avec statistics.median et les sélections à seuil fixe sans importer le programme principal. Les octets ZIP peuvent différer selon les horodatages; les manifestes des contenus sont la référence.

L’incident de résumé et l’adaptateur R1 sont conservés (HELD_LOG_PUBLIC.txt, RECOVERY_R1.diff, RECOVERY_R1.json, recover_r1.py). Aucune modification de protocole : seul le nom local m dans summarize est remplacé pour ne pas masquer le module du registre. Le fichier gelé run.py ne change pas. Le rejeu optionnel complet python full_replay.py compare les 96 mondes réservés à l’octet près, sans écraser HELD.
