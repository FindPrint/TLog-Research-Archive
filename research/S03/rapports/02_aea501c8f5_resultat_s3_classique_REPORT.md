# F25-S3 — confirmation spatiale à budget égal
**Critère primaire intégralement franchi.** Modèles S2 appris sur 80 configurations, poids ridge λ=1 reproduits exactement et gelés avant toute collecte; aucune réoptimisation ni clipping. 240 nouvelles chaînes indépendantes, 12 par L/T/sampler: L80/112, T2.05/2.20/Tc/2.38/2.65, Wolff et Metropolis. Vérité = fraction du plus grand domaine géométrique sur le réseau périodique complet; observations limitées à 25% des spins. Gamme réalisée 0.3186–0.9580, quantiles 25/50/75% 0.4848/0.7868/0.9011. Aucune sélection par valeur de vérité.
| Masque | RMSE simple | RMSE riche | Réduction (IC bootstrap95%) | Strates améliorées |
|---|---:|---:|---:|---:|
| Fixe stride2 (primaire) | .10613 | .06850 | 35.45% [33.44%,37.66%] | 20/20 |
| Déphasé stride2 | .10851 | .07215 | 33.51% [31.77%,35.39%] | 20/20 |
| Contigu demi-côté | .12770 | .10690 | 16.29% [14.51%,18.13%] | 19/20 |
Baseline moyenne S2 .21705 RMSE. ΔMSE primaire −.006571 [−.007073,−.006095]. Les 240 cas complets, gain≥10% et borne haute ΔMSE<0 satisfont le critère fixé; bootstrap apparié stratifié 10 000 resamples. Les prédictions restent toutes dans [0,1] sans correction. Les 20 strates sont détaillées dans le JSON.
Audit: énergie indépendante 240/240 et Hamiltonien/invariance du sampler 240/240; topologie flip/rotation/translation 20/20; quatre replays bit-identiques des brutes, métadonnées, géométrie et flux. Toutes les brutes 240 + ledger archivées avec CRC.
Exploration des résidus riches: rho énergie vraie .803, anisotropie observée .295, anisotropie vraie .315 (masque fixe). Associations confondues par T et type de système, pas mécanisme ni correction à adopter sans prochain gel.
Portée: gain confirmatoire pour estimation géométrique continue à budget spatial égal dans ce modèle simulé et ces grilles, pas un avantage de TLog démontré, pas nouvelle phase, pas validation physique universelle. Incertitudes conditionnelles aux strates et aux modèles gelés. Équilibre des snapshots après burn fixe non garanti; aucune prétention sur le temps physique.
Replay: fonction v25s3_classique_run(output_dir, frozen_mono), inclut train S2 compact, paramètres gelés, C++ et analyse. Requiert g++ C++17, numpy/scipy. Paramètres et sources SHA vérifiés et archivés.
