# Reproduction
V3.2.5 gelée, SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc, publiée sur le dépôt de recherche : https://github.com/FindPrint/TLog-Research-Archive/releases/download/v3.2.5-candidate/TLog_V3_2_5_Universel_Candidate.py . Ce kit ne duplique pas le monolithe ni les sources théoriques privées. Dépendances NumPy et SciPy, versions ENVIRONMENT.json. 
```sh
sha256sum -c MANIFEST.sha256
sha256sum -c FREEZE.sha256
sha256sum -c DEV.sha256
MONO=/path/to/TLog_V3_2_5_Universel_Candidate.py
python run.py DEV --mono "$MONO" --out replay_dev --workers 1
cmp DEV/RAW.json replay_dev/RAW.json
cmp DEV/FIT.json replay_dev/FIT.json
python run.py HELD --mono "$MONO" --out replay_held --fit replay_dev/FIT.json --workers 1
cmp HELD/RAW.json replay_held/RAW.json
cmp HELD/RESULTS.json replay_held/RESULTS.json
python audit.py
```
Le protocole ne permet pas un nouveau réglage sur la réserve pour reproduire ce rapport. Rejeux exacts dans la même plateforme; portabilité binaire ailleurs non garantie.
