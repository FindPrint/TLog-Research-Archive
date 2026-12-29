# S89-A — Tâches motrices, observations thoraciques et ordre latent

**Qualification méthodologique non clinique, pas une démonstration de régime physique.**

## Sources et contrat de comparaison

DSADS, Barshan et Altun (2010), UCI 256 DOI [10.24432/C5C59F](https://doi.org/10.24432/C5C59F), [ZIP officiel](https://archive.ics.uci.edu/static/public/256/daily+and+sports+activities.zip); PAMAP2, Reiss (2012), UCI 231 DOI [10.24432/C5NW2H](https://doi.org/10.24432/C5NW2H), [ZIP officiel](https://archive.ics.uci.edu/static/public/231/pamap2+physical+activity+monitoring.zip). Licence source CC BY 4.0 indiquée par UCI pour les deux. Aucun élément individuel original ni identifiant dans le kit public ou dans l'archive privée de recherche. Les ZIP et fichiers individuels restent accessibles auprès des auteurs; SOURCE.md donne chemins, empreintes, unités et provenance.

Quatre tâches communes (assis, debout, marche, course), étiquettes de tâche prescrite indépendantes des IMU. Les tâches ne sont pas identiques dans leur contexte (marche parking vs protocole PAMAP, course tapis vs protocole PAMAP). DSADS contient des segments de 125 points à 25 Hz; aucun rapprochement de segments en trajectoire. PAMAP2 fusion nominale 100 Hz, vérification des pas de 0,01 s et décimation phase 0 de segments homogènes de 500 lignes pour 125 valeurs. La décimation sans antirepliement peut introduire aliasing; les filtres matériels et coûts d'acquisition originaux ne sont pas égaux, seul le budget présenté au modèle est égalisé. Les étiquettes servent à définir le sous-ensemble de tâches homogènes et plafonner six fenêtres par tâche/personne, non à prédire un événement futur. Le préfixe de 100 points précède les 25 points retenus hors prédicteurs; la tâche évaluée 1 s après le dernier point du préfixe est constante dans le segment par définition. Ne pas interpréter comme anticipation d'une transition.

Deux flux thoraciques: normes de l'accélération avec gravité (divisées par g) et de la vitesse angulaire (rad/s). Les directions physiques des systèmes de coordonnées des deux instruments ne sont pas présumées alignées. Le contrôle observationnel est une troisième mesure, le champ magnétique, dont seules les variations relatives sont utilisées, car les unités absolues DSADS normalisées/PAMAP μT diffèrent. Contrôle du contexte, pas intervention. Les résolutions, calibrations et sites précis diffèrent. Aucune mesure périphérique non comparable (genou/cheville) ou HR absent dans DSADS.

Les supports micro/méso/macro sont les 40/64/100 derniers points du préfixe (1,6/2,56/4 s nominaux). À budget de points identique, comparer transversal (multiset des valeurs sans chronologie, relation simultanée), simple ordinal, simple polynomial préfixé, et +29 F3 par flux. L'ordre latent est obtenu par tri des projections PCA des deux flux du multiset canonique, sans lecture d'horodatage ou de cible. Il ne constitue pas une reconstruction physique du temps. Le contrôle par permutation conserve les tuples multivariés et tous les points; les descripteurs d'ordre calculés sur ce support n'ont pas d'unité temporelle physique. L'axe mesuré est la cadence déclarée du segment, jamais dimension spatiale du système. H4/H8/familles typed et 29 champs individuels sont comparés en ajouts/retraits; aucune moyenne inter-ancres. C7 n'est qu'un témoin de représentation/permutation, C8 disponibilité/qualification. Pas de refit sur HELD ni de sélection postérieure. Le retrait explicite d'axe retire les résumés ordinaux mais pas toutes les dépendances à l'ordre des 29 champs; le vrai contraste sans ordre est transversal.

## Réserves et couvertures

DEV : 4 participants DSADS, 96 fenêtres, 1179 modèles figés. Preheld constitué des scripts/protocole, agrégats et coefficients, et sauvegardé en privé avant les deux HELD.

| Réserve | Participants source | Fenêtres grille | Fenêtres tâches communes stables | Sélection |
|---|---:|---:|---:|---:|
| held_a | 4 | 96 | 96 | 96 |
| held_b | 9 | 5741 | 1396 | 180 |

HELD-A DSADS participants distincts DEV; HELD-B PAMAP2 source indépendante. Les participants qui ne fournissent aucune fenêtre admissible ne sont pas artificiellement ajoutés à l'évaluation. Les groupes sont des personnes selon les identifiants de chaque source, sans preuve de représentativité clinique. Les métriques sont pondérées de façon égale par participant, pas par fenêtre.

## Performances à coût présenté égal

Brier multiclasses = somme des 4 erreurs quadratiques. Brier inférieur préférable; exactitude rapportée sur tâche prescrite. Les seuils de confiance sont illustratifs, non calibrés à un risque opérationnel.

| Réserve / support | n qualifié / participants | Couverture support | Brier transversal | Brier joint simple | Brier joint poly | Brier +29 chron | Brier +29 latent | Brier +29 perm | Acc +29 chron |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| held_a / micro | 96 / 4 | 100.00% | 0.2959 | 0.4059 | 0.4131 | 0.4702 | 0.5348 | 0.5194 | 69.79% |
| held_a / meso | 96 / 4 | 100.00% | 0.2902 | 0.3172 | 0.3391 | 0.3615 | 0.4899 | 0.5104 | 78.12% |
| held_a / macro | 96 / 4 | 100.00% | 0.3128 | 0.3733 | 0.3827 | 0.3951 | 0.4847 | 0.4766 | 72.92% |
| held_b / micro | 168 / 8 | 93.33% | 0.5642 | 0.5418 | 0.5951 | 0.5914 | 0.7536 | 0.7374 | 61.14% |
| held_b / meso | 162 / 8 | 90.00% | 0.5880 | 0.4905 | 0.6086 | 0.6019 | 0.6452 | 0.7127 | 63.08% |
| held_b / macro | 155 / 8 | 86.11% | 0.6212 | 0.5518 | 0.6499 | 0.6527 | 0.6547 | 0.7551 | 57.68% |

## Ordre et portes principales (méso)

| Réserve | Comparaison | Gain Brier | IC95 de différence absolue Brier | Critère |
|---|---|---:|---|---|
| held_a | 29_vs_poly | -6.60% | [-0.0595; 0.0119] | FAIL |
| held_a | chron_vs_perm | 29.16% | [-0.0586; 0.3231] | FAIL |
| held_a | chron_vs_latent | 26.20% | [-0.0569; 0.3771] | FAIL |
| held_a | joint_vs_transversal | -24.56% | [-0.2027; 0.0891] | FAIL |
| held_a | support_coverage | 100.00% | NE | PASS |
| held_a | accuracy | 78.12% | NE | FAIL |
| **held_a** | **1/6 portes** | | | |
| held_b | 29_vs_poly | 1.11% | [-0.0376; 0.0446] | FAIL |
| held_b | chron_vs_perm | 15.55% | [0.0381; 0.1803] | PASS |
| held_b | chron_vs_latent | 6.72% | [-0.0601; 0.1422] | FAIL |
| held_b | joint_vs_transversal | -2.36% | [-0.0865; 0.0556] | FAIL |
| held_b | support_coverage | 90.00% | NE | PASS |
| held_b | accuracy | 63.08% | NE | FAIL |
| **held_b** | **2/6 portes** | | | |

## Pseudo-ordre, abstention et incertitude

| Réserve / support | Corr. rang absolue Q25/Q50/Q75 | Couverture décisionnelle +29 chron | Risque conditionnel |
|---|---|---:|---:|
| held_a / micro | 0.035/0.106/0.208 | 69.79% | 25.37% |
| held_a / meso | 0.036/0.102/0.177 | 76.04% | 19.18% |
| held_a / macro | 0.030/0.069/0.119 | 66.67% | 15.62% |
| held_b / micro | 0.064/0.164/0.287 | 60.39% | 31.34% |
| held_b / meso | 0.050/0.124/0.232 | 66.61% | 33.02% |
| held_b / macro | 0.043/0.108/0.223 | 62.53% | 38.31% |

Les corrélations de rang absolues sont des diagnostics descriptifs de l'ambiguïté du pseudo-ordre (orientation arbitraire), pas une mesure de causalité ou une garantie de reconstruction temporelle. L'abstention à pmax<0,8 est préfixée, non recalibrée; le risque/couverture s'ajoute au taux de refus technique. Les IC bootstrap sont appariés par participant, seulement quatre groupes DSADS en réserve et petit nombre de groupes PAMAP2; incertitude importante. Aucune combinaison d'estimateurs n'est une dimension commune démontrée.

## Ablations (méso chron, exploratoire)

| Réserve | Famille | Ajouts améliorant joint-poly | Retraits améliorant joint29 |
|---|---|---:|---:|
| held_a | H4 | 3/4 | 1/4 |
| held_a | H8 | 2/5 | 2/5 |
| held_a | typed | 14/23 | 9/23 |
| held_a | individual | 17/29 | 14/29 |
| held_a | Retrait flux0 / flux1 / ctrl / axe explicite (Brier) | 0.3822/0.3689 | 0.3654/0.3485 |
| held_b | H4 | 2/4 | 1/4 |
| held_b | H8 | 2/5 | 2/5 |
| held_b | typed | 11/23 | 5/23 |
| held_b | individual | 12/29 | 8/29 |
| held_b | Retrait flux0 / flux1 / ctrl / axe explicite (Brier) | 0.7189/0.6174 | 0.4054/0.5410 |

## Limites et relecture

Les niveaux de performance ne prouvent ni l'universalité du seuil 4, ni un régime physique, ni un diagnostic. Une classification par flux ou un ordre statistique peut simplement refléter des différences de tâche, posture, capteur, activité ou milieu. Les faibles effectifs, le sous-ensemble stable et l'aliasedecimation limitent l'interprétation. Les comparateurs simples et les résultats négatifs sont conservés; aucune révision sur les réserves.

Monolithe V3.3.0 SHA 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3 inchangé. Rejeu exact des probabilités et 4740 assertions d'audit (fixture synthétique et reconstructeur indépendant des scores). Rejouer localement à partir des ZIP officiels placés dans ce dossier et du membre PAMAP2_Dataset.zip extrait en pamap_inner.zip, monolithe exact au chemin relatif déclaré : python run.py freeze, puis après gel python run.py held, python run.py replay, python analyze.py, python audit.py, python report.py. Archive publique agrégats/scripts uniquement; coefs et normalisations globales gelés séparément dans sauvegarde privée, aucune fenêtre ou prédiction individuelle transférée.

**Relecture complémentaire des sources originales :** 4 fenêtres de HELD-A et 4 fenêtres de HELD-B régénérées exactement depuis les membres officiels des ZIP, via audit_source_replay.py. Résultat agrégé sans données ni identifiants individuels. CRC des deux ZIP externes et du membre PAMAP2_Dataset.zip imbriqué conformes. Ce contrôle est postérieur à l'évaluation, sans changement des fits ni critères.
