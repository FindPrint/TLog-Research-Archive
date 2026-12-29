# Rejeu S89-D
Banc entièrement synthétique; run.py contient l'ensemble des générateurs et des graines. Monolithe V3.3.0 exclusivement, SHA256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3, avec ses dépendances et SciPy. L'archive ne modifie pas et n'inclut pas le moteur.

```sh
sha256sum -c PRE_HELD.sha256
python run.py dev --engine /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_dev
python run.py held --engine /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_held
python audit.py --replay
sha256sum -c MANIFEST.sha256
```

Le rejeu HELD lit les ajustements historiques gelés dans dev/, jamais les nouvelles sorties de replay_dev. Toute différence numérique liée à un autre environnement doit être déclarée. Le graphique est optionnel : `python plot.py`.

Environnement initial : Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.
