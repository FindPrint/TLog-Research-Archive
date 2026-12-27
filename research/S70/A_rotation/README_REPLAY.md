# Rejeu S70-A
Python 3.12, NumPy, SciPy, scikit-learn. Lancer dans ce dossier avec PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 ; le script impose thread BLAS1 et 2 processus max.
sha256sum -c FREEZE.sha256
python run.py exact
python run.py DEV
python run.py fit
sha256sum -c DEV_FIT.sha256
python run.py HELD
python run.py score
python summary.py
python run.py replay
sha256sum -c SCORE.sha256
Le pickle DEV_MODELS.pkl est **généré localement par fit avant score** ; pour sécurité ne jamais charger un pickle externe inconnu. Le checkpoint distinct contient l'original généré, vérifié par SHA. Le ZIP de recherche principal ne nécessite pas de distribution de pickle. Pour rejeu froid intégral utiliser une copie isolée, non l'original; DEV/HELD sont écrits atomiquement. Ne jamais effacer les données d'archive. 
