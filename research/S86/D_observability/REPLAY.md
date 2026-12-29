# Rejeu S86-D
Tous les signaux sont synthétiques et régénérés par run.py. Placer le moteur V3.3.0 candidate d'empreinte SHA256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3 sur le chemin spécifié. Python, NumPy et dépendances du monolithe, Matplotlib pour le graphique. Le code ne remplace pas le moteur.

```sh
sha256sum -c PRE_HELD.sha256
python run.py dev --engine /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_dev
python run.py held --engine /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_held
python audit.py --replay
python plot.py
sha256sum -c MANIFEST.sha256
```
Le rejeu HELD lit volontairement le seuil gelé dev/frozen.json, pas le nouveau seuil du rejeu. Les fichiers historiques sont immuables; une différence flottante dans un autre environnement doit être signalée.

Environnement initial : Python 3.12.16, NumPy 2.3.5, Matplotlib 3.10.8.
