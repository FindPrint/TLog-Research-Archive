# Rejouer S84-C

L'archive représente les résultats dérivés et les huit modèles JSON gelés, pas la recherche originale ni le monolithe lui-même. Les données UCI/NASA et le monolithe sont récupérés séparément. Le protocole date d'avant les 45 configurations réservées.

```sh
mkdir -p source
curl --fail --location 'https://archive.ics.uci.edu/static/public/291/airfoil%2Bself%2Bnoise.zip' -o source/airfoil.zip
sha256sum source/airfoil.zip  # 5c7767ba53ad827d3f48ba1eb9434117f4892df8f10bc4c99e118a9e8a7ae07c
curl --fail --location 'https://github.com/FindPrint/TLog-Research-Archive/releases/download/s83-controlled-detrending-v33-evidence/TLog_V3_3_0_Universel_Candidate.py' -o TLog_V3_3_0_Universel_Candidate.py
sha256sum TLog_V3_3_0_Universel_Candidate.py # 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3
python -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0
sha256sum -c MANIFEST.sha256
sha256sum -c PRE_HELD.sha256
python run_s84c.py dev --engine TLog_V3_3_0_Universel_Candidate.py --out replay-dev
cmp dev/frozen.json replay-dev/frozen.json
cmp dev/dev_summary.json replay-dev/dev_summary.json
python run_s84c.py held --engine TLog_V3_3_0_Universel_Candidate.py --out replay-held
cmp held/results.json replay-held/results.json
python audit_s84c.py --out replay-audit.json
cmp audit.json replay-audit.json
```

Versions effectivement utilisées : Python 3.12 (version exacte enregistrée dans dev/frozen.json), NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, Linux x86-64. Rejeux exacts obtenus dans le même environnement. La concordance à l'octet près n'est pas promise sur toute architecture : les différences doivent être signalées, jamais masquées par arrondi. Le script audit n'importe pas les fonctions de prédiction du banc ; il compare les valeurs à une tolérance numérique fixée, puis recalcule les huit portes à partir des résultats retenus.

Le mode HELD valide le manifeste PRE_HELD et ne réentraîne aucun des modèles. Les huit objets JSON sont des structures de paramètres et d'arbres, pas du code exécutable sérialisé. La reproductibilité de la méthode n'est pas une certification de causalité ou de théorie physique.
