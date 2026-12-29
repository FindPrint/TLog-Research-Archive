# Rejeu S90-D
Toutes les données synthétiques sont régénérables par run.py; l'archive retient également les caractéristiques calculées par les 29 champs et toutes leurs qualifications pertinentes. Monolithe gelé V3.3.1 candidate, SHA256 d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c. Dépendances NumPy, SciPy, scikit-learn et celles du monolithe. Aucun moteur n'est modifié.

```sh
sha256sum -c PRE_HELD.sha256
python run.py dev --engine /chemin/TLog_V3_3_1_Universel_Candidate.py --out replay_dev
python run.py held --engine /chemin/TLog_V3_3_1_Universel_Candidate.py --out replay_held
python audit.py --replay
sha256sum -c MANIFEST.sha256
```

Le rejeu HELD lit les ajustements DEV gelés, pas les sorties du rejeu. Les deux phases peuvent prendre plusieurs minutes. Toute différence de flottants sur un autre environnement doit être explicitement rapportée.

Environnement: Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0.

Rejeu mesuré partiel des batteries, mais complet des modèles dérivés :

```sh
python replay_cached.py dev --engine /chemin/TLog_V3_3_1_Universel_Candidate.py
python replay_cached.py held --engine /chemin/TLog_V3_3_1_Universel_Candidate.py
python audit.py --replay-cached
```

Ce mode régénère les flots et nuages, réajuste les modèles DEV avec les matrices de batteries gelées, reproduit toutes les prédictions HELD, et recalcule indépendamment les batteries (deux moteurs) et descripteurs simples des six mécanismes sur les trois horizons, pour le premier D et rep0 de chaque phase. Il ne régénère pas toutes les matrices de batteries (ce qui nécessite le rejeu complet indiqué ci-dessus). Les deux audits sont conservés distinctement ; ne pas revendiquer une égalité des matrices complètes si seul le mode cached a été exécuté.
