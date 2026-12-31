# S23 — validation optique, apparition vs persistance
Cette branche ne concerne pas Ising. Elle évalue la faisabilité d'un transfert de fiabilité inertielle future avec un score déjà gelé. Aucun nouvel apprentissage, aucun seuil ajusté. Données et résultats de recherche séparés du pipeline natif.

## 1. EuRoC : acquisition des données dérivées, refus qualifié
Source ETH [EuRoC MAV](https://doi.org/10.3929/ethz-b-000690084), [documentation officielle](https://projects.asl.ethz.ch/datasets/euroc-mav/), [RIANN_dev au commit 435274141c08ab318c01be904de9754943b4feed](https://github.com/daniel-om-weber/riann_dev/tree/435274141c08ab318c01be904de9754943b4feed). Six fichiers HDF5 réellement téléchargés, chacun conforme SHA256/longueur du pointeur LFS et git blob. Schéma accel/gyr/quaternion/dt, dt constant .005. **Aucun score EuRoC calculé**, même en pilotage nominal : le préparateur auteur, vérifié au blob exact, utilise la référence fusionnée state_groundtruth_estimate0 et corrige le gyro par le biais estimé dans cette même référence. Il réalise une jointure temporelle au plus proche sans tolérance, puis écrit dt nominal sans les timestamps sources. Les entrées du scorer seraient donc informées par la référence et le support temporel indépendant non démontrable. Ne pas interpréter les six fichiers acquis comme validation externe.

Les anciennes URLs individuelles ETH répondent 503. Le miroir HF 6GB répond à HEAD, mais les tentatives Range étaient en expiration. Le dépôt ETH officiel actuel répond HTTP206; nous avons effectivement lu le répertoire central final (65536 octets; taille totale annoncée 6042263426). Les trois ZIP internes sont eux-mêmes compressés DEFLATE : 667976653, 1149535352, 801206634 octets. Une extraction ciblée des CSV par simple offsets n'est pas possible sans décompresser au moins l'archive interne. Le téléchargement du membre le plus petit a été arrêté avant acquisition intégrale, conformément au budget; aucun CSV raw IMU/Vicon calibré ni verdict de synchronisation n'est obtenu. La prochaine étape est une acquisition autorisée des trois ZIP internes et examen de imu0/vicon0, sensor.yaml, timestamps, extrinsèques et référence indépendante (ne pas utiliser GT fusionnée). Licence ETH non commerciale; aucun HDF5/ZIP raw redistribué. Voir euroc_qualification.json, remote_zip.log, raw_range_attempt.log, code de qualification.

## 2. TUM-VI : réanalyse nominale des scores S22
Source [article TUM-VI](https://arxiv.org/abs/1804.06120) et RIANN_dev même commit que S22, pointeurs dans inputs/source.json. Six HDF5 exacts re-téléchargés; rooms2–6 utilisés pour l'évaluation. Room1 a servi à la qualification fixe de S22; pas de recalibration. Référence orientation de la préparation auteur appariée, sans correction gyro par biais GT comme EuRoC, mais horloge absolue non fournie dans HDF5. Unité d'acquisition = room; cinq groupes, pas d'indépendance des personnes/jours établie. La synchronisation stricte est **non qualifiée**. C'est une réanalyse de la source S22, pas une nouvelle acquisition ou réplication indépendante.

100 lignes S22, 97 éligibles (3 fenêtres exclues de l'évaluation pour recouvrement de qualification), 85 avec références passé/futur simultanément disponibles. Past missing9, future missing10, joint missing12. Les 100 hashes des entrées IMU passées S22 sont reproduits depuis fichiers HDF5 exacts. Les erreurs et labels futurs disponibles sont re-dérivés et concordent exactement à 1e−10. Quaternions passés resamplés par SLERP selon la géométrie passée S22: 46 points nominal200Hz vers 64 points à 285.714Hz, sans traverser le centre, support futur séparé. Erreur = angle moyen accel normalisée contre haut monde dans le capteur. Les deux labels seuil strict >10° donnent quatre transitions; le passé optique est une **variable d'évaluation seulement**, jamais une entrée du scorer. Scores et seuils S22 conservés à l'identique; SHA du fit historique S21 vérifiée f8680295812758a3f2a3dff7945c10fc76948c75406761b1814d41b5896484f9, zéro refit. Ne pas interpréter l'état passé oracle comme une variable opérationnellement disponible.

| Transition | Nombre |
|---|---:|
| 00 reste sous10° | 67 |
| 01 apparition d'erreur | 2 |
| 10 retour sous10° | 3 |
| 11 persistance d'erreur | 13 |

Les deux apparitions et les trois retours sont tous dans room5; le nombre de groupes effectivement informatifs est encore inférieur à cinq. Aucun modèle n'accepte les deux apparitions ou les trois retours au seuil de confiance historique. Sans abstention, prédictions d'apparition correctes 0/2 pour physique, 1/2 chacune pour brut, classes, contradictions et combiné. En persistance, physique 4/13 corrects, brut 2/13, classes 7/13, contradictions et combiné 1/13. En opérationnel, physique, brut et classes n'acceptent aucune persistance; contradictions et combiné acceptent chacun 1/13, toutes deux erronées (fausse assurance). Aucun bénéfice opérationnel démontré pour l'apparition ou la persistance.

| Score gelé | NLL passé sous10° (69) | NLL passé >10° (16) |
|---|---:|---:|
| Physique | .231641 | 1.161612 |
| Brut | .297505 | 1.375390 |
| Classes | .413737 | .883094 |
| Contradictions | .226308 | 1.823202 |
| Combiné | .286194 | 1.671846 |

La classe agrégée présente une piste descriptive sur l'erreur déjà élevée, mais pas de détection opérationnelle valide. Les contradictions semblent légèrement meilleures en NLL quand passé faible, mais nettement moins bonnes quand passé élevé; les deux apparitions sont trop peu nombreuses pour une évaluation propre de l'anticipation. Aucune révision des modèles ou des seuils à partir de ce banc. Tableau des erreurs/acceptations séparé pour les références manquantes; voir transition_results.json et transition_rows.json, où chaque ligne conserve les cinq probabilités gelées, éligibilité, labels passés/futurs, hachage IMU passé et quaternion passé. Quatre transitions séparées.

## Rejeu
Dans S23/validation_quantique, inputs et inputs_s21 materalisés depuis parent S22 (fichiers historiques exacts, non dupliqués dans manifeste). TUM: télécharger les URLs inputs/source.json dans tum/room{1..6}.hdf5, lancer transitions.py. EuRoC: les six URLs et pointers de euroc_qualification.json vers euroc/{name}.hdf5 et pointer JSON GitHub, euroc/prep.py exact et riann_tree.json; lancer euroc_audit.py. Préparation auteur lue comme source, jamais exécutée. Python 3/numpy/scipy/libhdf5 (lecteur S22). Comparaison dans replay.log: 4/4 artefacts identiques octet pour octet. Les HDF5 complets non redistribués; extraits optiques interpolés dérivés et provenance seulement. remote_zip.py lit uniquement la fin/central directory du bundle, ne télécharge pas ses 6GB. Toutes les limites restent explicites.
