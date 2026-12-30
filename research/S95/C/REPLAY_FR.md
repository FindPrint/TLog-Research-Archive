# Rejouer S95-C

Le monolithe gelé est V3.4.1. SHA-256 : 38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2. Télécharger le fichier Python officiel : https://github.com/FindPrint/TLog-Research-Archive/releases/download/s94-signed-scale-contract-evidence/TLog_V3_4_1_Universel_Candidate.py

Extraire ce ZIP dans un sous-dossier C, mettre le monolithe `TLog_V3_4_1_Universel_Candidate.py` dans son dossier parent. Installer Python 3.12, numpy 2.3.5, scipy 1.17.0, scikit-learn 1.8.0 (versions utilisées). Le logiciel ne dépend d'aucune donnée privée personnelle. Les données expérimentales réelles de tiers sont à télécharger depuis les sources officielles. Ne pas republier les fichiers individuels ni leur signal sans vérifier les conditions du fournisseur.

Dans C, créer `private/` puis télécharger et vérifier l'archive officielle suivante en l'enregistrant `private/twin.zip`.

- https://archive.ics.uci.edu/static/public/361/twin+gas+sensor+arrays.zip
- SHA-256 e8801de3a98d3db2b48fccf0be4d681879a1441f5732ac6fbee1c48a05b49167

Dans une **copie de travail séparée**, sauvegarder le `PREHELD_SHA256.json` original, puis :
 
```bash
python run.py preheld
```

Comparer le manifeste régénéré avec celui du gel avant tout rejeu de la réserve. Un manifeste reconstruit après publication n'est pas un préenregistrement indépendant. Les mêmes modèles sont reconstruits exclusivement à partir de DEV. Le programme n'utilise pas de modèle pickle.

```bash
python run.py held
python run.py replay
```

Comparer le résumé résultats à l'original public. Le rejeu vérifie toute la réserve, ses sorties et les prédictions CAL reconstituées. La totalité des profils réels et prédictions par essai ne figure pas dans le ZIP public ; on les reconstruit localement à partir de l'archive officielle.

L'audit documentaire distinct des 13 acquisitions UCI 487 nécessite l'archive suivante en `private/tempmod.zip` :

- https://archive.ics.uci.edu/static/public/487/gas+sensor+array+temperature+modulation.zip
- SHA-256 cb5ce4a6af1a51b933d1979952d7845f0e9baac54e15a81a1e3599e8b85905d4

```bash
python audit_sources.py
python audit_twin_devcal.py
```

Les scripts d'audit ne changent pas le protocole gelé, ne valident pas les régimes et n'exportent aucun signal individuel. Une divergence environnementale de flottants doit être documentée, jamais dissimulée derrière une tolérance silencieuse.
