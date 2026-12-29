# Reproduction intégrale S89-B
Le contenu est intégralement simulé. Aucun accès à des données externes ni modification du moteur requise. Utiliser Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, Matplotlib 3.10.8 ; environnement Linux x86_64. Le monolithe V3.3.0 candidat est une dépendance scientifique gelée (SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3). Récupérer le fichier de référence du dépôt et le placer sous `s85/shared/TLog_V3_3_0_Universel_Candidate.py`. Le script refuse un hash différent. Tous les scripts et résultats de S89-B sont indépendants du moteur.

Depuis une nouvelle racine locale, créer `s89/B`, y copier uniquement `run.py` et `audit.py`. Garder la structure ci-dessus. Ne pas copier les JSON (le générateur exploite le cache si existant). Exécuter :

```sh
cd s89/B
python run.py dev
MPLCONFIGDIR=/tmp/s89b_mpl python audit.py DEV
python run.py held
MPLCONFIGDIR=/tmp/s89b_mpl python audit.py HELD
```

Comparer les dix fichiers produits aux originaux archivés. Les tests vérifient acquisition réelle, supports, inversion exacte des séries, égalité des descripteurs non chronologiques et présence de 29 champs typés par batterie. Les sorties de prédiction et leurs intervalles sont reproductibles avec graines fixes. Deux processus, un fil BLAS par processus. L'archive PREHELD a été vérifiée et sauvegardée à distance avant exposition de la réserve; les modèles, seuils et critères n'ont pas été modifiés. Le fichier REPLAY.txt indique les comparaisons exactes de l'environnement effectivement utilisé, pas une garantie universelle sur toute architecture.

`DEV.json.gz`, `HELD.json.gz` contiennent données synthétiques, vérités, signaux, repères, caractéristiques et statuts; la vérité est utilisée uniquement pour évaluation et apprentissage du classifieur supervisé DEV, jamais pour construire les graphes/ordres. `fit.json` contient les coefficients et la transformation DEV. `result.json` conserve les scores, les paires, les trois supports, les cartes de rangs, les contrôles nuls et les comparaisons de familles. `gates.json` conserve les verdicts préfixés. `PREHELD.sha256` scelle les fichiers de la phase préparatoire. `MANIFEST.sha256` scelle les livrables finaux. Vérifier par `sha256sum -c MANIFEST.sha256`.
