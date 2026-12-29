# Rejeu S90-H
V3.3.1 SHA d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c, fourni séparément. Python 3.12, NumPy, scikit-learn et dépendances du monolithe. Les calculs natifs peuvent être nettement plus coûteux que F3. Toutes données synthétiques.

    sha256sum -c MANIFEST.sha256
    sha256sum -c PREHELD.sha256
    python run.py dev --mono /chemin/TLog_V3_3_1_Universel_Candidate.py --out replay_dev --jobs 1
    python run.py held --mono /chemin/TLog_V3_3_1_Universel_Candidate.py --out replay_held --fit replay_dev/fit.json.gz --jobs 1
    diff -qr dev replay_dev
    diff -qr held replay_held
    python audit.py .
    python supplement.py .

Le déterminisme à l'octet est un résultat pour un environnement donné, non une garantie de portabilité. Les méthodes reverse et perm sont des contrôles diagnostiques de dépendance temporelle avec futur, ne sont jamais des prédictions causales prospectives.
