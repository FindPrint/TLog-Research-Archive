# F25-S2-QDRIFT-01
Rejeu : depuis S2/quantique, avec NumPy/SciPy identiques (versions résultats) :
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    python -u run.py > execution.log 2>&1
    python audit.py

Entrées run.py et protocol.json (SHA fixé avant calcul), amendement numérique avant score. Le fichier frère ../frozen.py sert à tracer la version historique, pas au calcul : ce banc teste des détecteurs causaux spécialisés, non l'implémentation TLog native. Sorties results.json, trajectories.npz, calibrated_before_held.json et audit.json. Le NPZ contient t, physical_ID (129×12 espérances) et counts_ID (129×12 comptes entiers; y=2 counts/shots−1). IDS et doses dans results.json. Checkpoint JSON redondant en fin. Conserver le journal initial d'échec de précision, puis redémarrage complet.

H disordonné sur anneau à taille impaire nouvelle, L7/9 calibration, L11/13 réservés, graines toutes disjointes. Champ transverse lisse continu et pulse local de champ longitudinal. Etat initial fondamental g=1,2; solver DOP853 par segments sans sauts d'état, travail de commutation et de drift estimé par quadrature trapèze (approximation numérique documentée), norme et conservation énergie stationnaire explicites. Entropie de demi-chaîne et corrélation ZZ opposée décrivent la physique; ne servent pas au score.

Le compagnon est une **mesure distante du même état**, non une trajectoire contrefactuelle accessible au détecteur. β ajusté sur les premières 2 unités disponibles, puis gelé; les 12 capteurs observés et leur nombre sont fixes toutes tailles. Le contrôle caché (temps, amplitude, site) n'intervient que dans l'évaluation de succès. Les différences locales/temporalité sont des analogues opérationnels de scores de contraste, non la Voie2 TLog. Chaque méthode maximise un score sur préfixes, alerte première seulement, seuil par dose sur 64 nuls, après une cohorte d'échelle distincte. CIs bootstrap descriptifs par six systèmes, non par vues. Les intervalles [0,0] dégénérés ne garantissent pas taux population nul. Pas de revendication de phase quantique ou chaos; pulse contrôlé et dérive lisse sont des familles physiques de référence, pas validation prospective sur appareil.

## Résultats finaux (simple / temporal / compagnon)
64 trajectoires physiques, 1024 vues, 126,65s. Chaque dose et méthode: 2/64 alertes calibration. Heldout 96 vues par amplitude et dose.
| shots | A | alertes/succès dans délai |
|---:|---:|---|
|512|0 (nul)|2/1/3|
|512|0,1|3/1/3|
|512|0,25|38/25/32|
|512|0,6|96/96/96|
|2048|0 (nul)|0/2/2|
|2048|0,1|4/6/5|
|2048|0,25|76/83/78|
|2048|0,6|96/96/96|

A=0,25 dose2048 : temporal +7/96, bootstrap cluster [6,25;9,375] points, mais FPR +2/96 et effet inverse en 512 (−13/96, intervalle −21,875 à −4,167 points). Ne pas adopter sans réplication sur nouvelles familles et taux effectivement appariés; compagnon observé sans gain robuste. L'augmentation indépendante du budget de shots et sa recalibration améliore nettement le détecteur simple (38→76/96). Le faible pulse reste peu détecté. Tous FP en dérive, aucun équilibre.

Norme max 5,49e−10, énergie stationnaire étendue 9,16e−9, erreur bilan travail quadrature 1,011e−4. Comparaison solveur plus précis sur cas tenu à part 1,125e−10 et décision rejouée exacte; invariance causale préfixe 0. Physique appariée pulse−nul, max médian variation entropie nats .00936/.02569/.06732 et ZZ opposé .01519/.03642/.08418 pour A=.1/.25/.6. Ces références contrefactuelles sont établies hors scorer, pas données au détecteur. Pas de découverte de phase.
