# Rejeu S84-B
Données exclusivement synthétiques. Moteur gelé fourni séparément :
https://github.com/FindPrint/TLog-Research-Archive/releases/download/s83-controlled-detrending-v33-evidence/TLog_V3_3_0_Universel_Candidate.py

SHA256 = 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3.
Python, NumPy et SciPy (versions dans environment.json). Le script fixe 1 thread pour les calculs. Préférer un dossier de travail distinct pour ne pas écraser les références. Vérifier sha256sum -c MANIFEST.sha256 puis PRE_HELD.sha256. Décompresser le ZIP pré-HELD, garder les JSON de référence et exécuter:

    python run_b.py preheld --monolith /chemin/vers/TLog_V3_3_0_Universel_Candidate.py
    python run_b.py held --monolith /chemin/vers/TLog_V3_3_0_Universel_Candidate.py
    python audit_b.py

Les deux commandes reconstruisent successivement données de calibration et réserve, dorénavant ouvertes. Comparer les JSON régénérés aux références. Contrôle indépendant du moteur sur témoins préfixés, pas chacune des 2 880 trajectoires. Le test strict compare valeurs et empreintes dans l'environnement de qualification et ne promet pas l'identité flottante sur tout matériel.
