# Rejeu S91-A
V3.3.2 SHA ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225, fourni séparément. Python 3.12, NumPy et dépendances du moteur. Toutes données synthétiques.

    sha256sum -c MANIFEST.sha256
    sha256sum -c PREHELD.sha256
    python run.py dev --mono /chemin/TLog_V3_3_2_Universel_Candidate.py --out replay_dev --jobs 1
    python run.py held --mono /chemin/TLog_V3_3_2_Universel_Candidate.py --out replay_held --fit replay_dev/fit.json.gz --jobs 1
    diff -qr dev replay_dev
    diff -qr held replay_held
    python audit.py .
    python replay_subset.py . /chemin/TLog_V3_3_2_Universel_Candidate.py
    python supplement.py .

Le rejeu exécuté dans cette campagne est ciblé et fixé pré-HELD (voir SUPPLEMENT et REPLAY.json). Le script complet permet le rejeu intégral ultérieur, sans promettre l'égalité binaire inter-environnements.
