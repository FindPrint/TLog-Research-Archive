# Contre-audit indépendant S128-D

**59 658 assertions réussies**. Aucun défaut bloquant des cinq portes rapportées, de la géométrie d'incertitude ou des résultats primaires. V3.6.4 et les sources D n'ont pas été modifiées.

- Protocole, source, calibration, noyau gelé, R0/R1 et six fichiers de résultats/rejeux contrôlés. Le diff R0→R1 est exactement le renommage des variables locales a,b en va,vb lors du résumé des champs, qui évite l'écrasement de l'objet argparse. La calibration issue de R0 est identique à l'octet. L'absence de fichier HELD R0 est cohérente avec l'erreur de sérialisation ; l'absence de consultation humaine intermédiaire n'est pas vérifiable par les fichiers seuls.
- Regénération indépendante des 236 groupes DEV/CAL à partir des graines et 32 cellules d'apprentissage/calibration : centres, écarts-types, scores, quantiles rang 36/39 et bornes arrondies vers l'extérieur concordent. Aucune calibration refaite sur HELD ni sur les stress.
- Les 8 640 lignes des six contextes, leurs mesures et pré-instrumentation ont été recalculées à partir des graines. Chaque borne instrumentale contient la lecture pré-instrumentation simulée. Les intersections, contenances, supports inconnus et 54 agrégats sont retrouvés.
- 216 appels réels au contrat V3.6.4 (quatre groupes, six contextes, neuf méthodes/calibrations) reproduisent ensembles possibles/contances/unknown, séparation statistique vs robuste, et MC sans attribution physique. L'exemple CLI est identique au résultat importé (217e appel).
- 80 batteries F3, 2 320 champs recalculés sur quatre groupes, deux rôles, deux échelles et cinq présentations : valeurs, statuts, types et unités concordent exactement.
- ZIP public 530 377 octets, SHA-256 38b980ad8de449771a57c8992fac00e4898ffcd4517cd93cc9cb3f5e9342f95c (17 entrées de manifeste), privé 1 078 324 octets, SHA-256 758e2eddf7737f31cc82a8140e82b07729a6bb25e44489304dd9e2a93a17ca1b (28 entrées). CRC et octets des manifestes conformes.

## Portes et interprétation

G1 manque le seuil de 85% (134/160 contre 136 requis) malgré l'amélioration de couverture ponctuelle de 106 à 134 via calibration simultanée. Le maximum des scores par groupe est par construction au moins le score marginal de chaque coordonnée : les enveloppes de joint restent donc au moins aussi larges, avec un compromis de sélectivité. Ce gain de couverture en soi ne prouve ni spécificité ni universalité. Les groupes HELD appariés ne sont pas des groupes indépendants supplémentaires.

G2 passe : la correction ciblée est invariante au déplacement commun sous le modèle de repère déclaré (résidu maximum 5,55e−16; 480 décisions appariées identiques). Les 149/160 hypothèses vraies restent possibles après déplacement, contre 18/160 sur RAW_ALL groupe. Cela ne prouve pas la validité indépendante du repère. Conserver les marqueurs bruts après correction de la cible réintroduit une dépendance au référentiel.

G3 passe : 1 440 paires de résultats strictement identiques et labels opposés; 1 261/2 528 bonnes décisions forcées parmi 1 264 paires de singletons (49,88%). Il s'agit d'un alias constructif par relabellisation compensée dans le générateur, pas d'une observation indépendante d'un latent caché réel. Un biais opposé peut en principe compenser le changement latent ; aucune méthode des mêmes observations ne l'identifie. La contenance robuste du modèle fixe correcte 158/160 nominalement devient fausse 158/160 dans l'alias opposé : contenance géométrique et vérité physique ne sont pas synonymes.

G4 passe : le support de la permutation explicitement incompatible conduit à conserver tous les candidats comme inconnus dans la projection d'incertitude. Le catalogue inverse historique/MC est une couche séparée ; déclarations erronées peuvent lui laisser des résultats discriminants. Ne pas les utiliser comme attribution physique. L'ancienne absence de qualification d'une classe H3 est inconnue, pas membership vide.

G5 passe : zéro contenance robuste instrument/modèle pour les enveloppes statistiques. Couverture ponctuelle, intersection possible, contenance statistique et contenance modèle/instrument doivent rester des objets distincts. Ces résultats simulés démontrent des limites conditionnelles d'observabilité, pas une causalité physique ni une référence 4 universelle.

## Rejeu

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python s128/root/review_D/review.py --d s128/D --core s127/E/public/TLog_V3_6_4_Universel_Candidate.py --output review_d_rejeu.json
    cmp s128/root/review_D/results.json review_d_rejeu.json

Le script lit seulement les données synthétiques, les sources et les deux archives D préexistantes. Aucun fichier source modifié ni donnée réelle/individuelle diffusée.
