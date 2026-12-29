# Rejouer S92-A
V3.4.0 R2 candidat SHA e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e distribué séparément. Python 3.12, NumPy, scikit-learn, dépendances du moteur.

    sha256sum -c MANIFEST.sha256
    sha256sum -c PREHELD.sha256
    python run.py dev --mono /chemin/TLog_V3_4_0_Universel_Candidate.py --out replay_dev --jobs 1
    python run.py held --mono /chemin/TLog_V3_4_0_Universel_Candidate.py --out replay_held --fit replay_dev/fit.json.gz --jobs 1
    diff -qr dev replay_dev
    diff -qr held replay_held
    python replay_subset.py . /chemin/TLog_V3_4_0_Universel_Candidate.py
    python audit_R2.py .

Le rejeu réellement effectué est celui des six groupes fixés avant réserve (pas tout le fit). Audit initial et R1 gardés avec traces d'échec numérique. R2 garde les divergences du solveur alternatif; il ne remplace aucune sortie scientifique initiale. Les résultats du moteur et les rangs gelés sont reproductibles dans cet environnement pour les vérifications annoncées, pas une certification de portabilité binaire.
