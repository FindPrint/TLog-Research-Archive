# S117-B — Réplication indépendante des sous-ensembles et questions inverses

**Résultat : le groupe de huit estimateurs S116 se reproduit localement sur une réserve synthétique entièrement nouvelle, mais pas sous dérive de calibration ni sur le transport. Aucune combinaison universelle.**

## Préfixage et données
Le protocole PROTOCOL_S117_B_FR.md est gelé avant nouveau calcul. 32 groupes d'entraînement S116 DEV réutilisés; 24 nouveaux CAL, 32 nouveaux HELD nominaux et 32 nouveaux HELD de transfert. 88 nouveaux groupes, 5280 demandes, 3168 batteries uniques V3.5.1 (91872 champs uniques, 153120 demandés), 10872 contrôles; deux exécutions exactes à 5 et 3 workers. Aucun groupe HELD S116 réutilisé pour apprendre. Toutes les données sont générées; les réserves ne sont pas des systèmes physiques réels.

Les quatre mécanismes sont PHYS (diminution réelle du taux de retour), FILTER (dérive commune aux canaux A/B), TRANSPORT (κ modifié) et SHAM. Les observations A/B de PHYS et FILTER sont strictement égales à bruit apparié, et celles de TRANSPORT/SHAM le sont aussi sur A/B/C. Seuls C (retour indépendant) et W (largeur) apportent les mesures complémentaires pertinentes pour cette famille. Calibration cachée dans C et W, changement de bruit et de transport dans le banc de transfert. Les scores ne suffisent pas à retrouver la vérité si les hypothèses instrumentales sont fausses.

## Validation du choix Monte-Carlo S116
Les sous-ensembles gelés sont K4 = Higuchi, Katz, LZ76_Witness, SingularityFmax ; K8 = CorrelationD2, DFA_Dim, InformationD1, Katz, LevinaBickel, PCAIntrinsic95, SampleEn, SpectralRegime. **Les valeurs restent distinctes**, et les différences sont résolues ou gardées comme masques selon R1. Les modèles logistique (LR) et ExtraTrees (ET) sont ajustés exclusivement sur DEV, comparaison même acquisition.

| Tâche / contexte n512 | BASE LR | K4 LR | K8 LR | BASE+29 LR | BASE ET | K4 ET | K8 ET | BASE+29 ET |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PHYS/FILTER nominal |.000325|.000132|.000111|.000073|.000977|.000760|.000451|.001812|
| PHYS/FILTER transfert |.035667|.023040|.038428|.031315|.061770|.069867|.054324|.058184|
| TRANSPORT/SHAM nominal |.030014|.034808|.036585|.034988|.037490|.058283|.065172|.093498|
| TRANSPORT/SHAM transfert |.131602|.136875|.145752|.134505|.099051|.112274|.114727|.128615|

K8 reproduit le gain nominal conjoint (−65,8 % LR, −53,8 % ET, IC95 de la différence Brier favorable [0.000114,0.000333] et [0.000255,0.000826]); les comparaisons sont préfixées mais les IC ne corrigent pas toutes les multiplicités des fenêtres/tâches. C'est une réplication locale synthétique, non une validation d'un choix universel. K4 améliore ponctuellement les deux modèles mais l'IC ET inclut zéro; au transfert aucun sous-ensemble ne passe conjointement. Aucun K ne passe conjointement sur TRANSPORT/SHAM ni sur les deux fenêtres inférieures. Les deux modèles réagissent distinctement aux familles. Les 24 témoins aléatoires uniformes appariés incluent le sous-ensemble retenu S116 : à 512 nominal PHYS/FILTER, 3/24 témoins K8 battent son LR, 1 l'égale exactement; 15/24 le battent au transfert. Pour K4, 1/24 battent, 1 égale au nominal. Les contrôles ne sont pas des nuls physiques. Le choix par DEV a amélioré une tâche définie, mais ne singularise pas la théorie.

## Inverse multiclasse et multi-questions
Un seul ensemble de labels (PHYS,FILTER,TRANSPORT,SHAM) par observation, projeté sur 4 questions : mécanisme, ralentissement physique, dérive instrumentale et modification de transport. Ne pas confondre score de classifieur, probabilité d'un mécanisme et réponse causale. Les vues 128/256/512 sont dépendantes (préfixes), donc la calibration nominale utilise **le maximum du score d'erreur sur les quatre bras et trois niveaux** de chaque groupe CAL. Seuil de rang 23 sur 24. L'intersection entre niveaux n'est pas multipliée comme si indépendants.

- A/B seules, BASE+29 LR : les 32/32 groupes nominaux contiennent toutes leurs vraies étiquettes dans les intersections. Mais 0/128 mécanismes sont exclusifs; les paires restent indiscernables. Pour la question ralentissement réel, 64 réponses négatives correctes et 64 ambiguës; idem dérive instrumentale. Les alias sont conservés, pas résolus arbitrairement.
- ABCW, BASE+29 LR : 32/32 groupes nominaux couverts et 128/128 exclusivités correctes, ce qui montre l'information d'acquisition complémentaire sous modèle simulé. Transfert caché : couverture chute à 12/32 groupes et 97/128 exclusivités correctes, 5 exclusivités erronées, 26 ensembles vides. K8 LR : nominal 32/32 et 128/128, transfert 10/32, 94 correctes, 5 erronées, 29 vides. Une calibration conditionnelle n'est pas garantie sous changement de l'instrument. 
- C7 : aliases exacts et témoins d'incomplétude; C8 : compatibilité et refus; C9 candidat : correction instrumentale réellement déclarée, sinon transfert invalide; C10 candidat : ajouter une observation indépendante par question. Les 29 champs ne sont jamais une preuve directe de causalité.

Limite : les modèles du banc forment un catalogue fini de quatre mécanismes connus ; un mécanisme absent du catalogue peut être indétectable. Les sorties d'un modèle probabiliste calibré ne sont pas les mêmes que l'intersection mathématique exacte des intervalles du catalogue S117-A/C/E. Aucun gain physique ni clinique n'est affirmé. Le code V3.5.1 et la théorie de référence restent inchangés dans ce volet.
