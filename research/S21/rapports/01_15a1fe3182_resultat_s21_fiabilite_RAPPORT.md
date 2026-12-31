# S21 — Erreur future d'inclinaison sur référence optique BROAD

Référence : D. Laidig et al., BROAD, Data 2021, DOI https://doi.org/10.3390/data6070072, https://github.com/dlaidig/broad/tree/7e2f8189bb4a3ac91eae32c69b6bc87f08a6e2ad/data_hdf5 (CC BY 4.0). Les 39 HDF5 ont été téléchargés et vérifiés par leurs empreintes Git blob. Ce corpus a déjà servi à un travail optique antérieur ; S21 est une nouvelle tâche de prédiction d'erreur future, pas un nouveau corpus. L'archive intégrale n'est pas dupliquée ; les fenêtres sélectionnées, empreintes et métadonnées sont conservées.

Acquisition IMU 285,714 Hz, accélération m/s², gyro rad/s, quaternion optique scalaire en premier repère ENU. Le document auteur synchronise et aligne les mesures IMU/OMC, avec interpolation optique et optimisation sur mesures IMU, alignement séparé par jour (§4.2). Pas de table jour-trial, pas de preuve que les trials soient des sujets/jours indépendants, ni masque explicite de validité optique. Le contrôle initial de développement confirme la convention capteur→monde, inverse pour vecteur vertical : angle moyen de 0,31–0,48° dans 12/13 trials sur 64 premières valeurs optiques valides dans 20s, trial37 sans référence valide initiale, N/A. Cette convention a été spécifiée par le document et non choisie sur les résultats réservés.

Six centres préfixés par trial (fractions du nombre de mesures), 64 échantillons observés passés et 64 échantillons futurs distincts. Cible : erreur angulaire moyenne future de l'accéléromètre normalisé vis-à-vis de la verticale optique >10°. Aucun quaternion optique, aucune mesure future, aucun indicateur mouvement n'entre dans les variables de décision. Référence indépendante utilisée pour la vérité seulement ; fenêtres évaluables conditionnellement à référence valide. Deux fenêtres invalides (17:3,28:1) exclues selon garde préétablie, toutes deux train/cal ; aucune exclusion dans les 78 réservées. Support complet 234 positions, 232 évaluables. 13 trials chacun train, cal et test ; 77/77/78 fenêtres, 25/28/29 erreurs futures positives. Bootstrap par trial, jamais par fenêtre ; indépendance entre jours non démontrée. Un pilote sur une tâche précise, pas un garanti universel.

Le comparateur physique est une combinaison normalisée apprise au train des écarts de norme à g, vitesse angulaire, innovation directionnelle de la verticale mesurée vs rotation gyro d'un pas et propagation sur préfixe complet. Les méthodes enrichies observent exactement le même préfixe six axes. 464 batteries natives sur les deux flux norme acc/norme gyro. Classes médianes standardisées train, profils bruts, contradictions déterministes leave-one-field-out, C4 indirecte par résidus appris, 15 sous-ensembles, 29 ajouts/retraits reconstruits, d/T longueur fixe et deux axes lag-OLS descriptifs, pas causalité.

| Méthode | NLL réservée | Erreurs /78 | Erreurs /39 | Sélection opérationnelle |
|---|---:|---:|---:|---:|
| Physique | .402699 | 11 | 4 | 4/44 |
| Médianes de classes | .390245 | 12 | 1 | 3/47 |
| Profils bruts | .247626 | 11 | 0 | 0/43 |
| Contradictions seules + physique | .214538 | 10 | 0 | 0/42 |
| Combiné | .199357 | 9 | 0 | 0/43 |
| C4 indirecte | .296513 | 12 | 0 | 0/46 |
| Physique+d/T_log | .397533 | 13 | 4 | 5/48 |
| Combiné+d/T_log | .201551 | 8 | 0 | 0/42 |
| Physique+axes | .435900 | 13 | 5 | 5/45 |

Contrastes primaires gelés du combiné : versus physique Δ NLL moyenne trial −.203342, IC97,5 % [−.559397;+.058326] ; versus bruts −.048269 IC [−.199748;+.074738]. Les deux échouent à la condition de supériorité simultanée, même si le point estimé est favorable. Le plancher à 50 % de couverture limite la discrimination des méthodes enrichies. C1 seul (profil combiné) NLL .312301 et 10/78 erreurs, descriptif non confirmatoire ; aucun remplacement retenu. Les additions et suppressions sont archivées sans sélection post-hoc. T_log à n fixé est déterministe en d ; décisions égales et NLL presque identique. Disponibilité des 464 profils : D2 53, dimension spectrale physique67, MFA/MaxLyapunov252, SampleEn457, autres464. N/A non assimilé à un verdict.

F1/F2 prévus en petit pilote de compatibilité sur deux fenêtres développement, non exécutés dans ce budget (script conservé pour un futur test). Les données sont lues via la bibliothèque système libhdf5_serial, h5py absent ; lecture vérifiée par dimensions et attribut cadence. Rejeu cache exact : 696 empreintes de slices (past, future acc, future q), 232 labels futures régénérés, variables passées et axes exacts, modèles/seuils/scores/métriques identiques. Pas de seconde batterie native. Pas de nouveau régime, remède, causalité, ni validation générale de fiabilité. Le noyau reste inchangé.
