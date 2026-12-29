# Rejeu S92-D
Banc entièrement synthétique, code et données fournis. V3.4.0 R2 candidate gelé SHA256 e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e, dépendances NumPy, SciPy et scikit-learn. Aucun changement du moteur.

```sh
sha256sum -c PRE_HELD.sha256
python run.py dev --engine /chemin/TLog_V3_4_0_Universel_Candidate.py --out replay_dev
python run.py held --engine /chemin/TLog_V3_4_0_Universel_Candidate.py --out replay_held
python audit.py --replay
sha256sum -c MANIFEST.sha256
```

Les deux rejeux régénèrent les amplitudes, les mesures bruitées, les estimateurs géométriques, les 29 champs ciblés, les seuils/ajustements DEV et les décisions. HELD charge volontairement les ajustements historiques gelés. Une différence numérique sur un environnement différent doit être déclarée.

Environnement : Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0.
