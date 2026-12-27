# Rejeu S74-B
Python 3.12 NumPy SciPy scikit-learn. PYTHONHASHSEED=0 BLAS/OMP/MKL=1, max2 workers. Vérifier FREEZE.sha256 et source.
python audit_R1.py
python run.py exact
python run.py DEV
python run.py fit
sha256sum -c DEV_FIT.sha256
python audit_feature_order.py
python run.py HELD
python run.py score
python summary.py
python run.py replay
sha256sum -c SCORE.sha256
Le pickle est généré localement (jamais charger un pickle externe inconnu). Archive publique sans pickle. Refit R0 : utiliser run_R0.py dans une copie isolée avec DEV_R0 renommé DEV; sauvegarder ce fit sous FIT_R0/ pour script digest_models.py (ne pas écraser R1). R0/R1 digests et hashes de modèles archivés. Rejeu froid dans une copie indépendante, ne pas effacer archive originale.
