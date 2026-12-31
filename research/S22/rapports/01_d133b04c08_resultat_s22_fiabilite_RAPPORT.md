# S22 — Transfert externe gelé BROAD → RepoIMU

Source : Szczęsna et al. 2016, Reference Data Set for Accuracy Evaluation of Orientation Estimation Algorithms for Inertial Motion Capture Systems, https://github.com/agnieszkaszczesna/RepoIMU/tree/24145fc4778705177f3b6333dc2c967909240f9e, archive SHA b1de2e75f0fc6b6d645320f049e2d7a3142e197a413b25a4962668f2c81face2. 95 CSV inventorés, accélération m/s², gyro rad/s, référence optique quaternion wxyz, synchronisation/crop documentés par auteurs. Les en-têtes CSV disent Time(s) ; le texte de la publication dit millisecondes, les intervalles numériques TStick ~0,01 et cadence 100 Hz documentée justifient le traitement en secondes. Pas de date/identifiant sujet indépendant. Pendulum exclu de la validation principale : trois modules ne constituent pas trois acquisitions indépendantes et sont regroupés dans l'inventaire, répétitions de mesures et alignement non qualifié (cf. évaluation BROAD). 29 enregistrements TStick, 7 réservés à calibration/validation, 22 groupes évalués.

## Qualification indépendante des repères

La publication originale §3.5 avertit que les repères capteur et optique ne sont pas alignés. Pas d'assimilation directe à BROAD. Trois enregistrements de rotations Test02/03/04 Trial1 servent uniquement à estimer une rotation propre marker→sensor et vérifier convention quaternion : erreur relative rotation/gyro .233 contre .973 pour inverse ; quaternion xyzw calibré dans le JSON. Test01_Static devait fournir la verticale mondiale, mais aucune orientation optique valide compatible n'existait : qualification initiale échouée et archive conservée (NaN historique dans qualification_initial_failed.json ; champ static_cal_count de cette première sortie correspond par erreur au dernier contrôle, non au vrai nombre de q statiques valides qui est zéro ; amendé correctement). Aucun score réservé calculé à ce stade.

Amendement préalable au calcul de score, documenté : utiliser les parties quasi-statiques (gyro <.05 rad/s, norme accel proche de g) de ces trois seules acquisitions de calibration déjà exclues de l'évaluation (645,452,269 lignes) pour fixer la verticale. Validation indépendante Test02/03/04 Trial2 : NRMSE angular .157/.307/.132 (seuil .5), angles statiques moyens .611/.409/.416°, p90 1.273/.714/1.027° (seuils 5°/10° préfixés). Gate qualification passé. Aucun ajustement sur enregistrements évalués. La stabilité du montage entre tous les essais n'est pas démontrée matériellement ; ce contrôle indépendant permet un transfert pilote, non un étalon absolu de précision sur chaque essai.

## Transfert exact du modèle S21

Les ajustements, transformations, catégories et seuils de S21/BROAD sont conservés byte-for-byte sous source results SHA f8680295812758a3f2a3dff7945c10fc76948c75406761b1814d41b5896484f9, matérialisés par le monolithe parent. Aucun fit sur RepoIMU. Protocole gelé avant scoring. 6 centres fixes par enregistrement. Fenêtre passée 64 mesures à pas 7/2000s, interpolation linéaire utilisant seulement les lignes sources jusqu'au dernier échantillon observé ; futur disjoint de 64 points, acc interp et q Slerp utilisés uniquement pour le label. L'interpolation de 100 à 285,714 Hz ne crée pas de nouvelles observations ni la bande passante de BROAD ; le transfert est donc sur durée physique et représentation d'entrée identiques, mais pas mesure native équivalente. La verticale optique calibrée fournit la cible moyenne d'angle future >10° (pas de heading, pas de stabilité). Aucun quaternion/futur comme entrée. 132 préfixes scorés, 132 références valides, 43 positifs, aucun manque sur positions sélectionnées. Les 22 groupes d'enregistrement, et non 132 fenêtres, sont unités de bootstrap. Pas de preuve d'indépendance des journées ou des sujets.

264 batteries natives sur deux flux normes ; exactes variantes S21 (15 sous-ensembles + vide, 29 ajouts/retraits, C4 directe/indirecte, d/T, axes orientés descriptifs). Aucun nouveau réglage ; même budget des capteurs.

| Variante gelée | NLL | Erreurs /132 | Erreurs à 50 % /66 | Seuil gelé : erreurs/retenus |
|---|---:|---:|---:|---:|
| Physique | .646773 | 36 | 15 | 4/23 |
| Agrégation classes | .715592 | 40 | 20 | 3/19 |
| Bruts | .728722 | 38 | 13 | 5/26 |
| Contradictions seules | .776516 | 42 | 16 | 5/25 |
| Bruts+contradictions | .781689 | 41 | 16 | 4/23 |
| C4 indirecte | .968770 | 47 | 21 | 9/30 |
| d ou T_log | .727742 | 38 | 16 | 7/38 |
| Combiné+d/T | .786609 | 42 | 17 | 4/24 |
| Axes ensemble | .746260 | 31 | 15 | 11/49 |

Contrastes principaux : combiné vs physique Δ NLL moyenne groupe +.134916, IC97,5% [−.044449,+.361019] ; vs brut +.052968 [−.106257,+.237346]. Aucun gain/supériorité démontrée et couverture opérationnelle combiné 17,42%, inférieure au seuil préétabli 40%. Le gain apparent sur BROAD ne transfère pas. Les intervalles traversant zéro ne démontrent pas l'équivalence. NLL et Brier, moyenne probabilité vs fréquence (physique .309 vs .326, combiné .384 vs .326), risques par couverture, abstentions/références manquantes, NLL par groupe et ablations sont conservés. Disponibilité 264 profils : D2 46, dimension spectrale physique28, MFA et MaxLyapunov111, autres264 ; N/A conservés. Phase F1/F2 non rejouée (non présente comme variable du modèle S21, pas d'ajout au transfert). Pas de causalité des axes, pas de clinique ni nouvelle classe.

Rejeu cache exact : 132 préfixes, 264 hashes références futures, labels et features passés régénérés, scores/seuils/métriques exacts, mutation des labels sans effet score. Aucun refit ni nouvelle exécution native lors du rejeu. Archive complète RepoIMU et copies redondantes du modèle S21 exclues ; fenêtres sélectionnées, qualification, source README et inventaire SHA inclus. Le parent monolithique reste intact.
