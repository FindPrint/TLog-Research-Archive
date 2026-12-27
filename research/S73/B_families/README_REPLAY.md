# Rejeu S73-B
Python 3.12, NumPy, SciPy, scikit-learn. PYTHONHASHSEED=0 et BLAS/OMP/MKL=1, max2 workers. Vérifier sha256sum -c FREEZE.sha256 et référence source exacte.
python run.py exact
# DEV_R0 est fourni ; pour rejouer les valeurs R0, utiliser code run_R0.py dans une copie isolée, puis mettre DEV en DEV_R0.
python repair_R1.py
# Pour rejeu froid intégral R1, run.py DEV avec dossier DEV vide dans copie isolée donne les mêmes données.
python run.py fit
sha256sum -c DEV_FIT.sha256
python digest_models.py
python run.py HELD
python run.py score
python summary.py
python run.py replay
sha256sum -c SCORE.sha256
Le pickle est généré localement par fit, jamais charger un pickle externe inconnu. Archive publique ne contient pas le pickle ; checkpoint privé distinct avec SHA exact. R0/R1/amendement/données et provenance sauvegardes inclus. Rejouer dans copie isolée, ne pas effacer original.
