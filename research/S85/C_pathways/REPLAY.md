# Reproduire S85-C
Environnement observé : Linux x86_64 glibc 2.41, Python 3.12.16, NumPy 2.3.5, scikit-learn 1.8.0, SciPy 1.17.0. L'outil fourni séparément doit être exactement V3.3.0 (SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3). Aucune installation de source externe requise en plus des dépendances Python du moteur et de scikit-learn. Dans le répertoire extrait :
```sh
sha256sum -c MANIFEST.sha256
sha256sum -c PREHELD.sha256
python run.py dev --mono /chemin/TLog_V3_3_0_Universel_Candidate.py --out replay_dev --jobs 1
python run.py held --mono /chemin/TLog_V3_3_0_Universel_Candidate.py --fit-dir replay_dev --out replay_held --jobs 1
diff -qr dev replay_dev
diff -qr held replay_held
python audit.py . 
```
Les fichiers GZIP ont un timestamp nul. Les prédictions, scores et réserves synthétiques y sont explicitement conservés. Les résultats scientifiques du présent banc n'ont pas pour but d'établir une portabilité à l'octet entre toutes architectures ou toutes versions des bibliothèques. L'audit indépendant est une deuxième implémentation de l'évaluation, sans entraînement.
