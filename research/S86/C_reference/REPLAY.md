# Rejeu
Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Linux x86_64. Monolithe autonome V3.3.0 distinct du ZIP, SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3. Aucune source de données externe requise. Matplotlib nécessaire seulement aux graphiques.
```sh
sha256sum -c MANIFEST.sha256
sha256sum -c PREHELD.sha256
python run.py dev --mono /path/TLog_V3_3_0_Universel_Candidate.py --out replay_dev --jobs 1
python run.py held --mono /path/TLog_V3_3_0_Universel_Candidate.py --out replay_held --fit replay_dev/fit.json --jobs 1
diff -qr dev replay_dev
diff -qr held replay_held
python audit.py .
MPLCONFIGDIR=/tmp/tlog-mpl python figures.py .
```
Les fichiers de calcul sont déterministes dans cet environnement. Les systèmes, versions et bibliothèques peuvent varier en flottants et en rendu de figures ; aucune prétention de portabilité binaire universelle. Les figures SVG/PNG ne sont pas utilisées pour calibrer ou scorer.
