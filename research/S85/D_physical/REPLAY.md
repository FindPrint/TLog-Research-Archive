# Rejouer S85-D

Dans le dossier extrait, télécharger la source officielle UCI sans altérer ses octets :
`curl -fL 'https://archive.ics.uci.edu/static/public/243/yacht%2Bhydrodynamics.zip' -o source.zip`

Placer à proximité le moteur original V3.3.0 candidate, SHA256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3. Python 3, NumPy, scikit-learn et dépendances du moteur. Le script invalide toute source et tout moteur d'empreinte différente.

```sh
sha256sum -c PRE_HELD.sha256
python run.py dev --engine /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_dev
python run.py held --engine /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_held
python audit.py --replay
sha256sum -c MANIFEST.sha256
```

Le rejeu HELD lit `dev/models.json` volontairement gelé, pas le nouveau modèle DEV. Quatre fichiers de résultats ont été comparés exactement sur l'environnement initial. Pour un autre environnement, toute différence de flottants doit être rapportée; ne pas déclarer une égalité exacte non observée.

Environnement initial : Python 3.12.16, NumPy 2.3.5, scikit-learn 1.8.0.
