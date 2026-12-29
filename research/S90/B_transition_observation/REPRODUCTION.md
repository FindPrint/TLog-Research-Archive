# Reproduction S90-B
Tout est synthétique. Les données, paramètres de simulation, signaux, axes, témoins, statuts des 29 champs et sorties sont inclus. Aucune donnée privée ni entrée tierce.

Environnement observé : Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, Matplotlib 3.10.8, Linux x86_64. Deux processus au maximum, 1 thread BLAS. Le moteur indépendant V3.3.1 candidat doit être placé sous `s89/E/TLog_V3_3_1_Universel_Candidate.py` dans la même racine de reproduction que `s90/B`. Son SHA-256 doit être d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c. L'appel vérifie ce hash. Ne jamais modifier ce fichier pour reproduire les résultats.

Créer un nouveau dossier `s90/B` dans une racine de travail, y copier uniquement run.py, individual.py, audit_visual.py. Ne pas copier les JSON de données avant calcul : le générateur exploite les caches s'ils sont présents. L'ordre ci-dessous réentraine exactement les modèles DEV, recalcule seuils CAL, puis HELD. Dans le premier calcul officiel le fichier PREHELD a été archivé et vérifié à distance avant d'autoriser HELD. La reproduction réutilise les graines publiques et ne constitue plus une validation aveugle.

```sh
cd s90/B
python run.py dev
python individual.py
MPLCONFIGDIR=/tmp/s90b_mpl python audit_visual.py DEV
MPLCONFIGDIR=/tmp/s90b_mpl python audit_visual.py CAL
python run.py held
MPLCONFIGDIR=/tmp/s90b_mpl python audit_visual.py HELD
```

Comparer avec les originaux archivés. Le fichier REPLAY.txt indique le résultat effectif des comparaisons, non une garantie inter-plateformes. Vérifier les hash par `sha256sum -c MANIFEST.sha256`. PREHELD.sha256 porte exclusivement sur les artefacts de gel.

Données gzip JSON triées, compression mtime=0. Les événements/cas/latent_truth ne sont utilisés que pour apprentissage DEV et évaluation CAL/HELD; la construction des descripteurs ne reçoit que les mesures x, u, deuxième canal r. Les familles/horloge/labels documentent la simulation; aucun identifiant de groupe ou date vraie n'est une caractéristique. Les commandes d'audit supplémentaires peuvent prendre plusieurs minutes. Les sorties de figures synthétiques servent uniquement à la communication des résultats.

Analyse descriptive des profils signés, séparée du gel confirmatoire : copier aussi profile_signed.py, puis exécuter `python profile_signed.py` une fois HELD calculé. Elle produit signed_profiles.json, sans refit, sans modifier les portes, sans moyenne entre champs. 
