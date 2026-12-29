# Reproduction S91-B
Utiliser un arbre de projet avec ce dossier s91/B et le fichier s90/E/TLog_V3_3_2_Universel_Candidate.py, SHA-256 ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225. Dépendances scientifiques Python : numpy, scipy, scikit-learn. Ne pas écraser les originaux; travailler dans une copie.
Vérifier `sha256sum -c MANIFEST.sha256`.
`python run.py DEV 4; python run.py fit; python run.py CAL 4; python run.py calibrate; python run.py score CAL; python audit.py CAL score; python audit.py DEV native; python registry.py`.
Vérifier le gel PREHELD.sha256; les résultats HELeD publiés sont déjà exposés, donc le rejeu n'est pas une nouvelle preuve indépendante.
`python run.py HELD 4; python run.py score HELD; python audit.py HELD score; python audit.py HELD native; python replay.py; python report.py`.
REPLAY.json documente le rejeu intégral HELD 360 F3 batteries 2 contre 4 workers, ainsi que les modèles, seuils, scores et audits. DEV/CAL F3 n'ont pas été recalculés nativement, et l'audit natif ciblé 8+8 n'a pas été rejoué. Le registre inclut toutes 29 sorties, même dérivées et non-estimables.
