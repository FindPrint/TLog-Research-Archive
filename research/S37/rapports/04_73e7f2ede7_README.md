# S37-D — Réanalyse historique de la calibration thermométrique
Source S36/real déjà connue : Torvela, [nested_chamber_calibrate](https://github.com/JTorvela/nested_chamber_calibrate), commit 5d4454c31f01f53b00e375eccb74f92336bc7df6. Référence Vaisala TMP1 mesurée, incertitude non documentée, DS18B20; même chambre. 180/60/120 fenêtres, dispositifs et paliers disjoints entre phases comme S36, mêmes 256 lectures par fenêtre. Réanalyse descriptive, non une confirmation aveugle nouvelle. Les fichiers source sont préservés dans l'archive cumulative et leurs SHA sont enregistrés. Aucune batterie native nouvelle : réutilisation des signatures S36. Récupérer les fichiers aux chemins source dans l'archive puis exécuter depuis la racine python S37/retrospective/run.py > /tmp/rejeu.json et comparer results.json. Les résultats de classification S36 ne constituent pas des features.
 
| Méthode | MAE °C | Couverture | Largeur intervalle °C | MAE hors plage | Couverture hors plage |
|---|---:|---:|---:|---:|---:|
| Consigne | .48696 | 100% | 2.84399 | .72187 |100% |
| Moyenne médianes deux capteurs | .24125 | 83,33% | .78302 | .45062 |50% |
| Affine cible seule | .13200 |77,50%|.42639|.21639|40%|
| Affine cible+pair+consigne | .10383 |83,33%|.39381|.18105|50%|
| Correction basique | .11072 |81,67%|.39924|.19858|45%|
| Correction enrichie TLog | .11456 |87,50%|.49003|.19618|62,50%|
| Correction native seule (variante exploratoire codée avant calcul) | .10767 |90%|.48816|.18380|70%|

Les extrêmes -40/+40 sont hors plage des paliers de train (40/120). En plage (80/120), la couverture est 100% pour affine multi, simple et enrichi, en hors plage elle chute largement; le gain de couverture de l'enrichi s'accompagne d'intervalle plus large et de plus grosse erreur que l'affine multi. L'enrichi ne satisfait aucun gain de 5% ni largeur non augmentée. Tous points sont médianes de fenêtres, non erreurs pointwise de tous les échantillons. Aucun modèle ne certifie la transférabilité inter-laboratoire. Seuil max par palier et dispositif; alpha .1 entraîne un intervalle vacu (q10 null) au nombre de paliers disponible. Les prévisions sont exactement invariantes à l'empoisonnement de la référence held; la qualification/calibration n'utilise ni labels S36 ni valeurs held. Les axes conservés sont descriptifs. Les autres critères sont déclarés dans le protocole. Aucune adoption.
