# S135-D — température de fluide mesurée indépendamment : gain local des familles, pas de référence physique universelle

**Décision : utilité prédictive locale des familles C2/C6 pour certains modèles et horizons, mais couverture C2 fragile, aucune supériorité généralisée des 29, aucune validation physique de D ou R=4.**

## Source et qualification

Thermal Fluid Predictor (TFP), dépôt des auteurs [ibarram/thermal-fluid-predictor](https://github.com/ibarram/thermal-fluid-predictor/tree/0b65f41c7b9c9fc490c6c1899b310af2a7d691ff), commit 0b65f41c7b9c9fc490c6c1899b310af2a7d691ff. Laboratoire électrique, Université de Guanajuato, Mexique. Le README auteur indique données CC BY 4.0, code MIT, article scientifique en évaluation (aucune validation par les pairs affirmée). Source ZIP autorisée téléchargée directement, 1 259 431 octets, MD5 auteur, Git blob SHA-1, CRC conformes, SHA256 6b4e72dc06f630f41a52218320304efe3ca0842309de4cd1c810c239884d2cd8. Aucune ligne brute redistribuée; crédit aux auteurs du dépôt TFP.

Le système de mesures comprend deux thermistances NTC externes sur tuyaux (TempIn/TempOut), un débitmètre Hall (WaterFlow, L/min), et un capteur de référence **distinct** par thermocouple K immergé à la sortie (TempReal, °C) relié à NI USB-TC01. Les thermistances et le Hall sont acquis via microcontrôleur différent. La référence n'est donc pas une transformation calculée de TempOut; 4/144 000 lignes seulement ont une égalité numérique exacte TempOut=TempReal. Les positions spatiales individuelles, sections, propriétés thermiques ou incertitudes complètes, flux de chaleur indépendant, calibration horloges entre appareils ne sont pas vérifiés. Le réglage gaz est une commande, pas un débit gaz physiquement mesuré. L'essai n'est pas un test d'une géométrie D ni d'une bifurcation. Aucun conseil opérationnel ou diagnostic de sûreté.

120 enregistrements officiels, 12 conditions × 10 répétitions, 1200 lignes à 5 Hz. Contrôle externe au score : 120 IDs combinaison-répétition distincts, aucun fichier identique, aucun préfixe capteurs identique, aucune des 540 paires même condition avec capteurs complets identiques; les répétitions ne sont donc pas copies exactes. Cela ne certifie pas leur indépendance stochastique, la chronologie entre acquisitions, la multiplicité des appareils, des sites ou des spécimens. Un fichier HELD présente 499 accroissements temporels non positifs (écart maximal à la cadence 2,97 s), refusé sans interpolation. 119/120 qualifiés : 72 DEV, 24 CAL, 23 HELD, 142 800 lignes au total. **Le contrôle de finitude/continuité du fichier entier est rétrospectif**, distinct de l'absence de fuite de données dans les entrées prédictives.

## Protocole figé avant téléchargement

Split répétitions 1–6 DEV, 7–8 CAL, 9–10 HELD, condition entière partagée entre ensembles mais répétitions distinctes. Pas de partition par lignes, pas de cible/label de régime utilisé comme entrée. La cible au temps de coupe 511, puis +25/+100 indices (0/5/20 s) est la température réelle du fluide. Les entrées sont exclusivement les 512 premières lignes des **trois capteurs externes**, copie sans colonne cible. Fenêtres 64/128/256 dernières positions avant coupe. Ni y présent ni y passé ni valeur future de ces capteurs au modèle. L'audit substitue toutes les valeurs futures des capteurs et toutes les cibles, prouve égalité exacte du tableau transmis à la fonction de caractéristiques : ce contrôle porte sur la frontière d'API, pas un nouvel apprentissage contrefactuel.

- RAW_SURFACE = valeur TempOut courante aux trois horizons, comparator direct de persistance sans accès à la température immergée.
- DIRECT modèle = 3 valeurs courantes plus delta température et produit débit×delta (proxy, pas chaleur mesurée).
- CLASSIC ajoute lags, niveaux moyens et pentes.
- PHYS_BASE ajoute SD, autocorrélation lag1, RMS incréments à chaque fenêtre; des descripteurs associés aux analyses CSD, non une preuve de ralentissement critique.
- BASE+C2/C3/C5/C6 ajoute une famille historique (définition explicitée dans code), BASE+29 tous les estimateurs, même signaux/cadence. Aucune moyenne entre ancres ou classes, pas de d uniforme. Actual monolithe V3.6.7 SHA256 37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75. 1071 batteries réelles/31 059 champs : 26 537 numériques, 1011 catégoriels, 3511 indisponibles. Médiane, dispersion, vocabulaire et disponibilité appris DEV uniquement; retrait de colonnes constantes/irrésolues, masques séparés.
- Ridge alpha10, ExtraTrees 200 arbres feuilles≥3, KNN 5 voisins pondérés, paramètres fixes. 75 configurations au total (8 représentations ×3 modèles ×3 horizons, plus 3 RAW); pas de sélection sur HELD. CAL : quantile ordre conservateur 90 % des résidus absolus des 24 fichiers, couverture descriptive sur 23 HELD; ne pas promettre couverture inter-banc/condition.

## Résultats au niveau des fichiers HELD

| Horizon | Surface brute | Meilleure base classique (Ridge PHYS_BASE) | +C2 Ridge | +C6 Ridge | +29 Ridge |
|---|---:|---:|---:|---:|---:|
|0 s|2.5957|0.8403|0.8140|0.7270|0.8222|
|5 s|2.5459|0.8318|0.7558|0.7404|0.7924|
|20 s|2.4442|0.8258|0.6847|0.7245|0.8334|

MAE en °C. Minimum descriptif des modèles évalués (pas un modèle sélectionné à déployer) : amélioration de 13,5 %/11,0 %/17,1 % vs meilleur classique selon horizon (respectivement C6/C6/C2 avec Ridge).

| Ajout à la même base PHYS_BASE | MAE amélioration | MAE et RMSE conjointes |
|---|---:|---:|
| C2 |6/9|6/9|
| C3 |0/9|0/9|
| C5 |3/9|2/9|
| C6 |3/9|3/9|
| 29 |2/9|2/9|

Ces 9 contrastes par famille sont 3 modèles ×3 horizons sur les mêmes 23 fichiers, non 9 expériences indépendantes; pas de test de supériorité multiplicité-corrigé. C2 améliore Ridge et ExtraTrees aux trois horizons, non KNN. C6 améliore Ridge uniquement; empilement complet souvent dégrade les scores. Les représentations riches peuvent affaiblir un voisinage KNN dans un espace corrélé et de dimension élevée (hypothèse explicative, pas causalité prouvée). Les familles contribuent différemment selon modèle et condition.

Le refroidissement/état stationnaire expliquent une partie des gains Ridge+C6 sur ce petit échantillon : à 20s, MAE refroidissement .5033 vs .9548, stable .5899 vs .9005, mais chauffage .9028 vs .7245 (dégradation). Effectifs HELD 4 refroidissement, 8 stable, 11 chauffage. Ridge+C2 à 20s améliore ces trois sous-groupes (.8955/.6570/.6282) mais la calibration de son risque est fragile.

| Horizon | Couverture CAL90% de base Ridge | C2 Ridge | C6 Ridge | +29 Ridge |
|---|---:|---:|---:|---:|
|0|21/23|15/23|22/23|19/23|
|5|20/23|14/23|22/23|20/23|
|20|22/23|15/23|22/23|20/23|

À 20s, C2 réduit MAE de 17,1 % tout en réduisant la couverture nominale; rayon appris sur CAL .9925°C contre 1.8156°C base. Ne pas adopter ce modèle pour une décision à risque comparable. C6 a couverture locale 22/23 aux trois horizons, mais ce petit lot n'est pas une validation externe, et le contexte chauffage en souffre. C7 à C10 doivent donc garder la qualification de modèle, la calibration locale et la transférabilité. Une largeur réduite n'est pas utile si la couverture se dégrade. Les résultats soutiennent l'idée des familles séparées, pas l'universalité d'une pondération ou de la formule.

## Rejouabilité
`python fetch.py /chemin/source.zip`, `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analyse.py /chemin/source.zip /chemin/TLog_V3_6_7_Universel_Candidate.py resultats.json`, `python source_audit.py /chemin/source.zip audit_source.json`, `python compare.py resultats.json contrastes.json`. Python NumPy/SciPy/scikit-learn ; le fichier de monolithe est la version figée du dépôt TLog, pas une copie jointe. Source originale non redistribuée. Aucune modification du monolithe.

### Ce qui manque pour un résultat physique
Le système a des variables réelles distinctes, un endpoint d'immersion indépendant et des essais disjoints, mais pas de dimension spatiale mesurée, pas de flux thermique ou de coefficient transport indépendant ni de point critique. Les données ne permettent pas de tester un R_q, une transition physique ou causalité. Étendre à un autre appareil, des répétitions datées, capteurs calibrés avec incertitudes et mesure directe du flux/temps de récupération serait nécessaire. Pas d'extrapolation sécurité, médicale ou autre.
