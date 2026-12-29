# Rejouer S88-C
Monolithe V3.3.0 SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3, distribué séparément. L'API du moteur n'est pas invoquée (support insuffisant pour la batterie F3) ; le SHA est vérifié. Python 3.12, NumPy, scikit-learn.
```sh
sha256sum -c MANIFEST.sha256
sha256sum -c PREHELD.sha256
python run.py dev --mono /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_dev
python run.py held --mono /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_held --fit replay_dev/fit.json
diff -qr dev replay_dev
diff -qr held replay_held
python audit.py .
```
Les fichiers de calcul GZIP ont timestamp nul. Le rejeu exact constaté est dans le même environnement, pas une assurance de portabilité binaire inter-plateformes.
