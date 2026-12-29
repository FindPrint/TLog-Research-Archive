# Rejouer
Moteur V3.3.0 SHA 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3, distribué séparément. Python 3.12, NumPy, scikit-learn, dépendances habituelles du moteur.
```sh
sha256sum -c MANIFEST.sha256
sha256sum -c PREHELD.sha256
python run.py dev --mono /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_dev --jobs 1
python run.py held --mono /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_held --fit replay_dev/fit.json.gz --jobs 1
diff -qr dev replay_dev
diff -qr held replay_held
python audit.py .
```
GZIP sans horodatage variable ; égalité constatée dans le même environnement, pas promesse de portabilité à l'octet. Toute interprétation de la réserve est conservée, aucun nouveau choix post-HELD.
