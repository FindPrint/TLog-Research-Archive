# Reproduction
Installez NumPy, SciPy, pandas et scikit-learn (versions dans ENVIRONMENT.json). Le ZIP contient la source expérimentale CC BY 4.0 (input/turbine.zip), pas un simulateur. Il ne contient pas le monolithe ; utiliser l'exact V3.2.5 SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc.
```sh
sha256sum -c MANIFEST.sha256
sha256sum -c FREEZE.sha256
sha256sum -c DEV.sha256
MONO=/path/to/TLog_V3_2_5_Universel_Candidate.py
python run.py DEV --mono "$MONO" --out replay_dev --workers 1
cmp DEV/EXTRACTION.json replay_dev/EXTRACTION.json
cmp DEV/FIT.json replay_dev/FIT.json
python run.py HELD --mono "$MONO" --fit replay_dev/FIT.json --out replay_held --workers 1
for f in EXTRACTION.json PREDICTIONS.json SCORES.json; do cmp HELD/$f replay_held/$f; done
python audit.py
```
Les états de qualification et les valeurs numériques sont reproduits dans la même plateforme; pour une nouvelle plateforme, examiner séparément les éventuels écarts flottants et ne pas assouplir silencieusement la comparaison exacte.
