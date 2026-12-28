# Rejeu S82-D
Source scientifique : simulation déclarée dans PROTOCOL.md. Les mesures simulées sont générées par sous-flux PCG64 distincts, à partir des graines explicites ; les fichiers numériques sont les résultats dérivés complets par groupe, pas un dataset physique.

Le monolithe universel V3.2.7 candidate reste une dépendance de lecture et n'est pas dupliqué dans ce ZIP de recherche. Télécharger le fichier exact :
https://github.com/FindPrint/TLog-Research-Archive/releases/download/s81-conditional-contract-visual-human-audit/TLog_V3_2_7_Universel_Candidate.py
SHA-256 c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7. Le placer à côté de run_s82d.py, ou utiliser --core avec un autre chemin. Aucun autre fichier du monolithe requis. Le fichier models.pkl est une sérialisation Python produite par notre code (DEV seulement), ne pas charger un fichier remplacé ou de provenance inconnue ; vérifier les empreintes PRE_HELD.sha256 et MANIFEST.sha256 avant tout rejeu.

Requiert NumPy, SciPy, scikit-learn, matplotlib. Environnement exact dans environment.json.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLCONFIGDIR=/tmp/s82d_mpl
    sha256sum -c MANIFEST.sha256
    sha256sum -c PRE_DEV.sha256
    sha256sum -c PRE_HELD.sha256
    python run_s82d.py selftest
    python run_s82d.py dev --out dev_replay
    cmp dev/fit.json dev_replay/fit.json
    cmp dev/models.pkl dev_replay/models.pkl
    # Le verrou de publication ayant été ouvert et sauvegardé avant le calcul HELD,
    # le rejeu public peut lancer ces données désormais non aveugles.
    python run_s82d.py held --fit dev --out held_replay --permit REMOTE_PREHELD_EXACT_READBACK_GO
    for f in features.json.gz predictions.json.gz groups.json stress.json summary.json; do cmp held/$f held_replay/$f || exit 1; done
    python audit_outputs.py --out audit_replay.json
    python plot.py --out visuals_replay

Les résultats exacts sont vérifiés sur la même configuration. Sur un environnement matériel ou logiciel différent, la stabilité numérique n'est pas certifiée au-delà des vérifications de contrat.

Le test de signes R0 avait une erreur de normalisation ; les fichiers historiques sont préservés. Exécuter :

    python signp_diagnostic_R1.py

Ce diagnostic R1 recalcule uniquement les p-valeurs et leurs corrections : aucune porte d’adoption modifiée.
