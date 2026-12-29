# Reproduction
Copier ce dossier comme s90/G dans un arbre de projet local ayant s89/E/TLog_V3_3_1_Universel_Candidate.py (SHA-256 d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c). Utiliser un environnement Python avec NumPy, SciPy et scikit-learn. Les scripts forcent un seul thread BLAS. Le code ne télécharge rien. Les JSON gzip sont déterministes (mtime 0).
Vérifier le SHA du monolithe, puis `sha256sum -c MANIFEST.sha256`. Ne pas écraser les fichiers originaux : utiliser une copie de ce dossier.
`python run.py DEV 4; python run.py fit; python run.py CAL 4; python run.py score CAL; python g2.py fit; python g2.py CAL; python audit.py CAL`
Vérifier `PREHELD.sha256`. La réserve est déjà exposée dans cette publication ; aucun rejeu n'est une nouvelle validation indépendante.
`python run.py HELD 4; python run.py score HELD; python g2.py HELD; python audit.py HELD; python replay.py; python report.py`.
Le rejeu d'analyse couvre 8 fichiers intégralement ; le rejeu natif est limité à 4/16 groupes HELD, soit 60/240 batteries de réserve. DEV et CAL natifs n'ont pas fait l'objet d'un deuxième calcul intégral.
