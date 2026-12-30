# Rejeu
Extraire l'archive dans un sous-dossier A. Placer à côté de A le fichier immuable TLog_V3_4_1_Universel_Candidate.py (SHA-256 38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2), disponible via la release S94 :
https://github.com/FindPrint/TLog-Research-Archive/releases/download/s94-signed-scale-contract-evidence/TLog_V3_4_1_Universel_Candidate.py

Dans A, vérifier `sha256sum -c MANIFEST.sha256` sur Linux, ou comparer les empreintes sur PowerShell. Le code n'utilise pas d'entrée externe au jeu simulé ni un accès réseau.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python run.py replay --workers 2
python native_audit.py dev
python native_audit.py held
python c8_audit.py
python atlas_descriptive.py
```

Le replay reconstruit les modèles depuis DEV, reproduit les probabilités CAL, recalcule les 4 premiers mondes réservés (toutes leurs batteries) et tous les scores HELD. Pour recalculer complètement les simulations, faire une copie de travail, conserver les données et manifestes originaux, puis lancer `python run.py freeze --workers 3` et `python run.py held --workers 3`. Le flux initial a fait l'objet d'un stockage privé du gel avant HELD. Un rejeu public ultérieur n'est pas une nouvelle validation indépendante; les graines et cibles sont désormais connues.

Les contrôles de comparaison exacts sont spécifiques à l'environnement documenté. Les opérations flottantes peuvent différer selon les versions et BLAS. Les prédictions ne sont pas stockées sous forme pickle; modèles régénérables depuis données publiées. 
