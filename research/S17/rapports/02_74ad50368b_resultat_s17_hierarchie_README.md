# S17 hiérarchie maxent
Référence probabiliste indépendante du noyau TLog. Calcul exact des lois discrètes, projection maximum d'entropie par IPF, ajustements lissés sur train et log-loss sur tirages test. Critère primaire fixé avant le banc, secondaire bruit/variance et permutation. Le complément target est exploratoire post-premier résultat, gelé avant son exécution. Ne pas assimiler les canaux aux ancres.
```sh
export OPENBLAS_NUM_THREADS=1
python hierarchie.py --output nouveau
python target.py --results nouveau
```
Rejeu complet avec données compressées et SHA. Voir protocoles, résultats et rapport global. Les modèles sont des lois jointes, pas des détecteurs opérationnels ni des estimateurs de phase. Les comparaisons sur quatre familles réservées sont conditionnelles à ces familles; pas un échantillon de toutes les dynamiques réelles.
