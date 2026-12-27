# Retrouver exactement l'archive A
Télécharger les deux ZIP S64_A_Part01_Transport_Public.zip et S64_A_Part02_Transport_Public.zip dans le même dossier. Les deux parties sont des morceaux de l'archive scellée originale, pas deux expériences.
Extraire le ZIP de transport de chaque partie, puis vérifier S64_A_RESTORE.json. Le script restore_s64_a.py fourni dans S64_ROOT_Transport_Public.zip / S64_ROOT_Provenance.zip vérifie les SHA-256 et CRC, assemble dans l’ordre et refuse d’écraser un fichier existant. Exécuter depuis le dossier contenant les deux ZIP :
```
python restore_s64_a.py
```
Le fichier régénéré S64_A_Tomography_Public.zip doit faire 31 046 040 octets et avoir SHA-256 2eaed636c0ed6f93aa4be64aebb4eda4adda39eb46252a3c4baa27d00a6dc4bf. Les 314 empreintes internes sont alors vérifiées par le script. Les autres archives de transport contiennent chacune un ZIP original.
