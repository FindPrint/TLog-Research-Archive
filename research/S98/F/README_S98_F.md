# S98-F — Contrôle de la route déjà publiée V3.4.2

La route `--calibrate-flow` existante (et la fonction `scale_tension`) sont le point naturel d'intégration future. Ne pas ajouter un moteur concurrent. Le fichier Python de référence est inchangé; téléchargement public S95 : https://github.com/FindPrint/TLog-Research-Archive/releases/download/s95-joint-h8-observability-evidence/TLog_V3_4_2_Universel_Candidate.py ; SHA256 950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06.

Sept appels CLI réels, répétés deux fois à l'octet près. Génération des trajectoires indépendante par solve_ivp en log-couplage. Tests de contrat, pas des données réelles.

|Témoin|Statut|
|---|---|
|Exact R4|Calibration conditionnelle, R=4.000000000000099, MAE log HELD 1.17248e-13|
|Les mêmes mesures avec D déclaré +1|Calibration conditionnelle, R=5.000000000000099, MAE 1.17255e-13|
|Trajectoire copiée entre groupes avec renommage|Refus CLI code 2 (empreinte acquisition)|
|D unique, six groupes réellement distincts|NON_IDENTIFIABLE_INSUFFICIENT_EXTERNAL_DIMENSION_LEVELS|
|Indépendance géométrie non déclarée|Refus CLI code 2|
|Modèle cubique, seuils stricts fixés|REFUSED_HOLDOUT|
|Même modèle cubique, seuils permissifs fixés|Calibration conditionnelle, MAE 0.046603; R≈4.19624, mais NOT_ESTABLISHED physique.|

Toutes les sorties de modèle restent explicitement sans certificat physique. Le code existant protège contre deux défauts critiques (doublons d'acquisition exacts, rang des D), utilise déjà les log-résidus et refuse les produits kℓ hors du contrat numérique. Les gardes ne prouvent pas la provenance déclarée ni l'indépendance statistique. Les seuils de qualité sont contractuels : le même mauvais modèle passe sous seuils permissifs. Le décalage conjoint D/R est mathématiquement non identifiable sans référence géométrique externe. Il est inutile et dangereux d'intégrer directement une seconde route du flot. Recommander concurrents, IC par groupes contraints et diagnostics de modèle, après validation indépendante.

R0 et R1 ont déclenché la garde anti-doublon avant le témoin de rang à cause d'une initiale commune avec HELD. R1 archivée et sortie conservée, R2 isole le témoin avec six initiales disjointes. Aucun seuil changé et aucun résultat négatif de modèle masqué.

Reproduction (source V3.4.2 obtenue séparément, ne pas utiliser une autre version):
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python check_frozen_flow.py /chemin/TLog_V3_4_2_Universel_Candidate.py
```
