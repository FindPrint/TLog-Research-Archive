# S94-D — La famille H8 C3 apporte-t-elle davantage qu'InformationD1 seul ?

## Question et protocole

Le banc S92-B avait suggéré une spécificité de C3 parmi douze familles concurrentes. Une réanalyse exploratoire de S92-B indiquait toutefois que InformationD1 seul devançait les cinq champs C3 (LR Brier 0,24876 contre 0,27741 ; ExtraTrees 0,24845 contre 0,25367). Les masques de disponibilité pouvaient également être prédictifs. S94-D est un nouveau banc synthétique indépendant portant sur ces explications concurrentes, non une validation de la criticité physique.

- Monolithe gelé V3.4.0, SHA e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e ; API effective s57_qualified_battery backend F3, axe temporel simulé déclaré, 64/96/128 échantillons par fenêtre.
- 64 mondes DEV, 64 mondes CAL et 96 mondes HELD, graines distinctes. Familles DEV/CAL AR et variance de diffusion ; familles HELD non-linéarité saturante et oscillateur amorti. Dans chaque monde, deux trajectoires appariées : même état pré, innovations et bruit instrumentaux, avec ou sans changement latent au début de la fenêtre post. Quatre contextes de mesure (sans changement, gain/décalage, compression tanh, bruit ajouté) appariés entre les branches. La classe positive représente la présence d'une intervention latente, éventuellement accompagnée d'un changement instrument ; la négative représente l'absence d'intervention latente. Le modèle ne reçoit ni mécanisme, ni contexte, ni vérité, ni identifiant de monde. Les deux branches sont exclusivement dans la même partition.
- Comparateurs sur les mêmes observations brutes : SIMPLE (six descripteurs avant/après), MASK des 29 champs seule, SIMPLE+MASK, SIMPLE+InformationD1 (D1), SIMPLE+C3, SIMPLE+C3 sans masques explicites, SIMPLE+29. C3 correspond à la famille historique C2 : CorrelationD2, InformationD1, TwoNN, VisibilityGraph, FisherInfo. Aucune moyenne entre estimands. Valeurs numériques pré/post, différences signées, statuts et catégories préservées ; les valeurs indisponibles ne deviennent pas estimables. Les masques sont entrés explicitement dans les modèles prévus.
- Douze groupes de cinq champs numériques concurrents, hors C3, sélectionnés uniquement sur DEV par proximité de rang effectif (entropie des valeurs propres de la matrice corrélative des différences signées) et disponibilité/jointure des observations. Sur DEV, C3 et les douze concurrents ont 100 % de support mesurable pour les différences ; les signatures de disponibilité sont identiques. Le rang effectif normalisé cible vaut 0,832603, et l'écart maximal des douze groupes est 0,001993. Le classement de ces concurrents n'est pas un p-value ni un échantillonnage indépendant de familles.
- Échelles, masque de résolution, imputation contrôlée et groupes figés sur DEV ; modèles LR et ExtraTrees entraînés DEV seulement, seuils C7 fondés sur les négatifs CAL (rang strict), aucune modification HELD. 10 000 bootstrap par monde (les deux branches ensemble) pour les contrastes. La classification est rétrospective/post-intervention, et ne prétend pas prédire un événement futur.
- Portes : (G1) LR C3 réduit le Brier de D1 d'au moins 0,01 avec borne IC95 strictement positive ; (G2) D1 réduit le Brier de SIMPLE selon la même règle ; (G3) C3 devance la médiane des groupes appariés d'au moins 0,01 et 10/12 concurrents ; (G4) C3 FPR<=5 %, borne Wilson95<=10 %, TPR>=50 % sur HELD. ET et analyses de sous-groupes descriptives, sans interprétation de réplication indépendante puisque mêmes mondes.

Le gel PREHELD contient code, protocole, données DEV/CAL, poids de mise à l'échelle, signatures/groupes, empreintes des modèles et seuils/calibrations. 

La sauvegarde privée groupée B/C/D a été relue, vérifiée à l'octet près avant ouverture HELD (confirmation parent 10:46:27 UTC ; empreinte archive groupée 25197cbf769e631b01d68adb05a503d3867d2f7ba3c972b82d716ce56b8ceb71). L'empreinte du gel D individuel est 4139bdbddcd64f5318eb9d75dd4115f01e693d6c0fd1223af454914b8cb145e7. Les cinq fichiers internes pré-HELD sont restés identiques.

## Résultats

672 batteries réelles sur 224 mondes (une pré partagée et deux post), 19 488 résultats des 29 champs : 17 917 points disponibles, 899 non estimables et 672 catégories disponibles. L'amplitude absolue maximale de tous les flux est 10,647 ; aucune trajectoire explosive. Les 96 mondes HELD donnent 192 décisions appariées (96 interventions et 96 négatifs).

| Variante | LR Brier | ExtraTrees Brier |
|---|---:|---:|
| SIMPLE | 0,175520 | 0,191782 |
| MASK seul | 0,239908 | 0,246581 |
| SIMPLE+MASK | 0,176696 | 0,218901 |
| SIMPLE+D1 | 0,193652 | 0,199797 |
| SIMPLE+C3 | 0,200107 | 0,205426 |
| SIMPLE+C3 sans masques explicites | 0,200130 | 0,200685 |
| SIMPLE+29 | 0,215643 | 0,187855 |

Le gain C3 vs D1 est négatif : LR −0,006455, IC95 [−0,016006 ; +0,003088] ; ET −0,005629, IC95 [−0,008980 ; −0,002214]. D1 vs SIMPLE LR −0,018133, IC95 [−0,030994 ; −0,006272]. Ainsi, l'avantage de D1 sur C3 réapparaît descriptivement mais D1 n'est pas une amélioration par rapport à SIMPLE. Les 29 champs donnent un gain ET modeste (+0,003927, IC95 [−0,003892 ; +0,011801]) non transféré à LR. Aucun gain prédictif général.

C3 perd contre les 12/12 groupes concurrents chez LR et ET : médiane LR des concurrents 0,165530, étendue [0,160272 ; 0,177888]. Aucun de ces groupes n'a été optimisé sur HELD. Leur sélection repose sur les propriétés DEV de la géométrie et de la disponibilité, et non les performances prédictives. Support conjoint HELD C3/D1 100 %, neuf groupes concurrents 100 %, trois 98,96–99,48 %. Le masque global seul ne donne pas ici d'avantage sur SIMPLE. Cela ne démonte pas toutes les familles possibles : le périmètre est deux familles HELD synthétiques, une localisation connue et une observation unique.

Analyse descriptive par mécanisme (LR) : non-linéaire borné SIMPLE 0,141864, D1 0,167249, C3 0,172676, 29 champs 0,187618 ; oscillateur stable 0,209175, 0,220055, 0,227538, 0,243667. L'ordre observé se retrouve dans les deux familles, sans confirmation physique.

## Portes et interprétation

- G1, G2, G3, G4 : **0/4**. C3 n'améliore pas D1 ; D1 n'améliore pas SIMPLE ; C3 ne présente pas la spécificité de famille recherchée.
- C7 : C3 LR 1/96 faux déclenchements, borne supérieure Wilson95 5,67 %, mais seulement 21/96 vrais déclenchements (21,88 %, exigence >=50 % non satisfaite). D1 LR 0/96 faux, 24/96 vrais. C3 ET 3/96 faux, 24/96 vrais. Baisser arbitrairement les seuils après consultation HELD serait invalide.
- C8 : NaN, constante, série courte 3/3 refusés sur stress explicites. Ce ne sont pas des tests de détection de dépendances cachées ou de tous défauts instrumentaux. Aucune détection de causalité ou criticalité n'est affirmée.

**Recommandation** : préserver les 29 estimateurs, y compris la famille C3 au complet en tant que présupposé théorique, mais ne pas la promouvoir comme règle de décision ni remplacer cette famille par InformationD1. Tester plus tard une vraie observable indépendante de transition/criticité, des phénomènes où les cinq grandeurs peuvent être distinctement pertinentes et des cohortes réellement indépendantes. Les résultats ne justifient ni regroupement forcé ni moyenne.

## Incident de sérialisation et rejeu

Le programme gelé R0 a généré HELD puis s'est arrêté à l'assertion de comparaison du gel : il comparait directement les douze tuples Python du classement des contrôles aux douze listes JSON (identiques une fois sérialisées). Un diagnostic séparé DEV/CAL seulement a confirmé que c'étaient les seules différences d'objet ; rang, choix des contrôles, prédictions CAL, seuils et empreintes des modèles étaient identiques. Les données HELD de ce premier calcul sont conservées sans régénération ; l'échec R0 et son empreinte sont conservés. Le correctif R1 est limité à la comparaison JSON canonique stricte et à un mode d'exécution sur la réserve déjà produite. Aucune valeur ni tolérance numérique, méthode, modèle, critère ou seuil n'a été modifié. Le programme original et son gel restent archivés. Voir serialization_fix.diff.

Reproduction : avec le monolithe gelé au dossier parent, fixer OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1. Vérifier PREHELD.sha256 et HELD_FIRST.sha256, puis exécuter python run_r1.py replay --workers 1. Le rejeu ciblé recalcule six mondes (2 par partition), refait l'apprentissage, compare exactitude des empreintes des modèles, calibres, poids, prédictions HELD, scores, portes et stress. Tous ces éléments sont identiques ; le rejeu ne régénère pas les 224 mondes entiers. Pour un calcul intégral indépendant, python run.py preheld dans un dossier de reproduction isolé puis python run_r1.py held. Les fichiers gelés n'ont pas été écrasés pendant le travail.
