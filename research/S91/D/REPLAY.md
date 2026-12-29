# Rejeu S91-D
Le générateur synthétique intégral est inclus. Utiliser le moteur gelé V3.3.2 candidate SHA256 ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225, NumPy, SciPy, scikit-learn et les dépendances du moteur. Aucune donnée externe n'est requise.

```sh
sha256sum -c PRE_HELD.sha256
python run.py dev --engine /chemin/TLog_V3_3_2_Universel_Candidate.py --out replay_dev
python run.py held --engine /chemin/TLog_V3_3_2_Universel_Candidate.py --out replay_held
python audit.py --replay
sha256sum -c MANIFEST.sha256
```

Le rejeu HELD lit les ajustements DEV historiques, non ceux régénérés. Toute divergence numérique dans un autre environnement doit être indiquée. Le graphique peut être régénéré par `python plot.py`; ses pixels n'ajoutent aucune donnée indépendante.

Environnement : Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0.
