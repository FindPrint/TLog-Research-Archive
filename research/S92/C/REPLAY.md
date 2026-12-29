# Rejeu local S92-C
Récupérer le monolithe exact `../../s91/E/delivery/TLog_V3_4_0_Universel_Candidate.py` (SHA dans run.py) et l’archive source `InTaSet.zip` depuis SOURCE.md. Les logiciels et versions sont dans ENVIRONMENT.txt. Pour reconstruire localement, sans écraser le réel gel historique :
```bash
python run.py freeze
python h8_c7_audit.py dev
python -c 'import run; run.archive("S92_C_PREHELD.zip", ["run.py","PROTOCOL.md","SOURCE.md","analyze.py","audit.py","convert_local.py","h8_c7_audit.py","h8_c7_dev_public.json","fit_aggregate.json.gz","dev_aggregate.json","ENVIRONMENT.txt","REPLAY.md"])'
python run.py held
python run.py replay
python analyze.py
python h8_c7_audit.py held
python audit.py
```
Le gel original a été conservé privé et vérifié à distance avant HELD. Le nouveau gel ne garantit pas une identité binaire sur autre matériel. Les scripts ne redistribuent aucune mesure, trace ou prédiction par landmark. Les fichiers `*_LOCAL` et InTaSet.zip ne doivent pas être inclus dans les archives projet. Les fichiers CAL/DEV agrégés ne contiennent que paramètres ou résultats agrégés. Pour CSV local (uniquement), `python convert_local.py 3T dev /chemin/local.csv` (config 3T/4T-M1/4T-M2, split dev/cal/held). Les sources originales restent la référence.
