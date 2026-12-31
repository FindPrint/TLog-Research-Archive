# F25-S3-QBUDGET-01 — budget total de shots identique

Rejouer depuis S3/quantique : OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -u run.py > execution.log 2>&1, puis mêmes variables python audit.py. Entrées protocol.json (SHA verrouillé avant observations) et run.py; ../frozen.py vérifié en provenance. Aucun moteur TLog modifié; test de détecteurs causaux S2, pas Voie2 native. Sorties results.json, trajectories.npz, calibrated_before_held.json, audit.json. NPZ clés physical_ID : 129×12 espérances, blocks_ID : deux blocs 1024 shots de taille 2×129×12. Les trois politiques reconstruisent leurs comptes depuis ces blocs (cf. counts_policy). Le runner garde un checkpoint JSON redondant à fin.

Chaque politique consomme exactement 12 288 shots par instant, 1 585 152 par trajectoire : 6 capteurs proches à 2048, 6 distribués à 2048, 12 distribués à 1024. Compter le budget de chaque politique contrefactuelle séparément; relever les deux blocs partout sert seulement à appariement simulation (aucune revendication d'acquisition physique simultanée de trois politiques au même budget). Les politiques 2048 partageant un capteur partagent exactement ses comptes; la politique 1024 reçoit le premier bloc des deux. Le bruit idéal binomial modélise les comptes marginaux d'ensembles séparés; ni matériel ni coût d'entanglement revendiqué.

Calibrage séparé des politiques et des méthodes, même ensemble de spectateurs nuls. Les seuils sont fixés avant les systèmes réservés. Spectateurs proches et distribués mesurés sur le même état; aucun flux de référence absolue/pulse n'est donné au score. Site excité impair 1/3; pas de mesure directe Z du site excité, mais les bonds adjacents peuvent répondre. L11/13 n'ont pas été recyclés : nouveaux systèmes L10/12/14 (L14 extension), calib L6/9, graines disjointes et profils de pulse/drift nouveaux. Toute taille reste petite, aucun claim thermodynamique. Entropie de demi-chaîne et ZZ opposées calculées exactement par simulation, ne sont pas des observables relevées au budget.

Le bootstrap par système comporte six unités indépendantes de design, vues répliquées conditionnellement aux mêmes états; intervalles descriptifs, dégénérés en absence d'événement. Les décisions peuvent manquer la cause malgré une structure physique réelle. Les objectifs sont le pulse causal à deadline 2 et le coût d'alarme, non une découverte de phase. Étapes ultérieures: réplication sur familles nouvelles avant toute adoption, notamment pour choix capteurs et coût physique de commutation.

## Bilan final

64 physiques, 512 vues, 89,80s. Chaque case : simple/temporal (96 vues réservées par amplitude).

| Pulse A | Proche précis | Distribué précis | Distribué large |
|---:|---:|---:|---:|
|0 (faux positifs)|0/0|0/1|0/0|
|0,08|0/0|2/0|0/0|
|0,22|24/37|31/35|19/16|
|0,5|94/96|72/73|93/93|

À A=.22 temporal proche +13 (bootstrap cluster +6,25 à +19,79 pts); distribué précis simple +7 vs proche simple (+2,08 à +12,5 pts), mais perd 22 au pulse fort. Temporal large −21 vs proche (−33,33 à −10,42 pts). Pas de choix universel : concentration de shots sur les sites sensibles améliore ce banc en pulses forts, répartition précise peut aider le détecteur simple en pulses moyens. La couverture géométrique doit demeurer une variable scientifique, et les gains descriptifs de six systèmes ne suffisent pas à adoption générale. Calibration 2/64 pour chaque politique/méthode sauf large simple 1/64 (égalité discrète au seuil strict). Ne pas dire FPR strictement égales : même objectif et mêmes jeux nuls, temps de confirmation séparés.

Norme max 4,99e−10, étendue énergie stationnaire 1,30e−8, bilan travail quadrature 1,137e−4. Audit : solveur plus strict 1,32e−10 max écart observable; décisions reproduites exactement, comptes et budget concordants, formule directe 7,02e−14, causalité préfixe 0. Nonlocal descriptif hors budget: variation maximale médiane entre pulse et nul appariés, entropie nats 0,004605/0,014564/0,043609, ZZ opposé 0,013023/0,034901/0,067048 pour amplitudes .08/.22/.5. Aucune découverte de phase ni estimation directe d'entanglement au budget annoncé.
