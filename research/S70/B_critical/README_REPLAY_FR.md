# S70-B reproductibilité
Source V3.2.5 R3 exacte incluse ; corpus exclusivement synthétique.
Pré-requis Python 3.12, NumPy, SciPy et dépendances normales du monolithe. Exécuter BLAS1 pour reproducibilité.
```bash
sha256sum -c MANIFEST.sha256
sha256sum -c PRE_HELD.sha256
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
```
Pour rejouer HELD, utiliser une copie jetable du dossier, déplacer les dossiers HELD/CRIT hors copie et fichier résultats avant lancement (ne jamais écraser l'archive de référence). Le lanceur vérifie toutes empreintes PRE_HELD, source et état DEV. 
```bash
python run.py held
python supplement.py
python replay.py
```
Le rejeu DEV indépendant nécessite également déplacer FIT hors copie et fichiers DEV avant exécuter python run.py dev; comparer à l'archive de référence et garder le gel original, aucun nouveau réglage. Le script score réévalue seulement le dossier HELD/CRIT complet existant, dans la copie. Les 12 témoins déterministes de vérification analytique ODE ne sont pas des groupes d’apprentissage. Rejeu subset utilise quatre groupes HELD identiques aux originaux, pas une réplication statistiquement indépendante.
Les catégories et valeurs non estimables restent JSON null distinct des zéros réels. Flux mesurés en ticks (pas de quantification par vue), cadence exprimée en slots×.0625. Les deux projections, les différentes fenêtres et les transformations instrumentales sont liées au groupe (pas pseudo-réplication).
Les volumes séparés comportent leur VOLUME.sha256; un manifeste global suit Core et ZIP complet. Vérifier chaque ZIP avant extraction, extraire tous dans un dossier neuf en conservant chaque VOLUME.sha256 sous un nom distinct. Aucun fichier humain individuel, aucune clé, aucun accès privé ni compte.
