# Reproduction S92-B
Copier ce dossier dans s92/B d'un arbre de projet contenant s91/E/delivery/TLog_V3_4_0_Universel_Candidate.py, SHA e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e. Python numpy/scipy/scikit-learn. Travailler dans une copie; ne pas écraser l'original.
Vérifier `sha256sum -c MANIFEST.sha256`. 
`python run.py DEV 2; python run.py fit; python run.py CAL 2; python run.py calibrate; python run.py score CAL; python audit.py CAL score; python audit.py DEV native; python registry.py`
Vérifier `PREHELD.sha256` et `CAL_DERIVED.sha256`. La réserve est déjà exposée dans cette publication, le rejeu n'est pas une nouvelle preuve indépendante.
`python run.py HELD 2; python run.py score HELD; python audit.py HELD score; python audit.py HELD native; python replay.py; python report.py`.
REPLAY.json documente le rejeu intégral HELD F3 1140 batteries, 1 worker contre 2, recalibration/score/audit depuis coefficients et arbres gelés. DEV/CAL F3 pas recalculés, fit non réentraîné, audit natif ciblé 8+8 pas rejoué.
