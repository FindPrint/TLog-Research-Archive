# F25-S4-QANCHOR-01 — transfert R1 vers références physiques quantiques

## Reproduction
Dossier S4/quantique : protocol.json, projection_contract.txt, run.py, evaluate.py, audit.py.
Entrées (empreintes verrouillées dans run.py) : ../frozen.py, ../cx_locked.json, ../inputs/quantique/{results.json,trajectories.npz}, ../inputs/quantique_s2/{results.json,trajectories.npz}. Ce sont les campagnes S3 et S2 antérieures, uniquement utilisées comme développement pour ce nouveau problème. Aucun recours externe.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    python -u run.py > execution.log 2>&1
    python evaluate.py
    python audit.py

Outputs collected.json (caractéristiques 224 vues et références held), observed.npz (signaux mesurés à IDs), results.json (scores et fits), audit.json. checkpoint.json redondant à fin. La durée dépend du calcul natif des batteries; vues coarse n65 dérivées par stride 2 de full n129. Ne pas relancer sur monolithe différent.

## Sens physique
La cible d'entropie est max |S(t)-S(0)| à cinq checkpoints t0,2,4,6,8 normalisée par floor(L/2) ln2, une borne physique de la demi-chaîne; ZZ opposé est max |<Z0 Zfloor(L/2)>(t)-valeur initiale| sur 129 instants. Les deux valeurs viennent des états vectoriels calculés indépendamment des caractéristiques de signal. La seule série observée est X0 (2048 shots idéaux par instant sur n129). L'état intriqué n'est pas observable directement via une seule mesure; aucune revendication d'identifiabilité ou estimation instrumentale au budget déclaré.

Développement = anciens held S2+S3, nouveau problème, rep0 fixé et aucune relance pour sélection. Held = 8 systèmes L5/8 de graines nouvelles, disjoints de toutes tailles de dev, rampes, amplitudes et horaires nouveaux. Les 64 traces ont 128 vues d'observation (full et coarse); coarse réutilise un sous-ensemble de valeurs réellement enregistrées, pas une interpolation ni une acquisition de coût identique à n full : budget d'acquisition identique, moitié des points exploités. Tous les modèles utilisent le même jeu de vues, train full n129 seul. Le R1 de CX a une calibration historique à n différent; aucun réapprentissage de sa projection ni de ses ancres. Le simple baseline est physique-statistique sur la série mesurée seulement; amplitude, temps de pulse, taille, énergie et entropie ne sont pas donnés au modèle.

Les modèles emploient la même régression ridge verrouillée avec imputation/échelle/mask déterminés sur dev uniquement, et cibles normalisées sur train. La projection 26 colonnes CX fixe utilise médianes historiques et clip [-10,10], 4 scores PC, soustraction de [1,Q]·W historique et R1 premier résidu projeté. Les 28 colonnes brutes numériques sont comparateurs; le champ SpectralRegime catégoriel n'est pas dimension numérique. Les deux colonnes historiques exclues de CX restent dans comparateur all raw. Les valeurs manquantes restent tracées. Clipping historique et éligibilité ne doivent pas être confondus avec classe ontologique.

Estimation rétrospective de la trace complète, pas une prédiction causale à l'instant du pulse. Bootstrap descriptif par système (8 unités held), aucune revendication de généralisation ni nouvel état de matière. R1 est une coordonnée statistique de résidu, non une cinquième classe physique validée.

## Résultats finaux
224 évaluations natives de batterie, 182,53 s de collecte. 96 dev à 129 points; 64 nouveaux états held ×2 vues. Tableau MAE (unité de cible; 64 par vue).

| Modèle ajouté à simple | Entropie full | Entropie coarse | ZZ full | ZZ coarse |
|---|---:|---:|---:|---:|
| aucun | .0073935 | .0154639 | .0218269 | .0188123 |
| quatre scores | .0067341 | .0167761 | .0214476 | .0216920 |
| C4score | .0073949 | .0154780 | .0207423 | .0194402 |
| C4raw | .0071975 | .0151573 | .0209887 | .0226226 |
| C4raw+R1 | .0070892 | .0152593 | .0207916 | .0228343 |
| quatre+R1 | .0067185 | .0167941 | .0209486 | .0198675 |
| allraw | .0077364 | .0158063 | .0230343 | .0259904 |
| quatre+R1+allraw | .0076631 | .0158137 | .0230825 | .0260714 |

Sur entropie full, quatre scores améliorent simple de −.0006594 MAE (IC bootstrap cluster −.0011317;−.0001973), mais R1 incrémental −.0000156 (−.00003724;+ .00000294) touche zéro et reste quantitativement négligeable. C4raw+R1 : −.0001083 (−.000361;+ .000102). ZZ full quatre+R1 : −.0004990 vs quatre (−.0015075;+ .0006684). R1 seul corrèle descriptivement aux références (rho entropy/ZZ .719/.682 full, .541/.572 coarse), mais ne démontre pas de gain incrémental robuste. Sur coarse la régression entropie a R2 négatif pour tous les modèles; ZZ simple meilleur MAE .0188123. Pas d'adoption R1. Un changement du nombre de points/cadence et de définition de signal modifie les valeurs de coordonnées; une projection statistique corrélée n'est pas une cinquième classe physique.

Audit : projection indépendante max écart 1,33e−15; 64 paires stride2 exactes; labels recalculés exactement; dev/test systèmes disjoints; modification des labels et caractéristiques held n'affecte pas le fit. Garde norme max 1,72e−10 et énergie stationnaire 1,87e−9. CX missing moyen 0/0/.109375 colonies et clipping moyen .03125/.0625/.140625 par profil dev/full/coarse. Les résultats complets contiennent fits, prédictions, IC, diagnostics. Cette validation rétrospective synthétique ne démontre pas que X0 identifie l'entanglement du système.
