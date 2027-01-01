# S115-A — Qualification des données expérimentales de levure (Dai et al., 2012)

**Bilan : accès aux mesures brutes bloqué et support temporel publié trop court pour la batterie de 29 estimateurs.** Cette étude externe constitue un témoin biologique réel de perte de résilience et de ralentissement critique, mais S115-A ne constitue ni une nouvelle réplication numérique de cette étude, ni une validation de TLog.

## Source et provenance

- L. Dai, D. Vorselen, K. S. Korolev, J. Gore, *Generic Indicators for Loss of Resilience Before a Tipping Point Leading to Population Collapse*, Science 336 (6085), 1175–1177 (2012), [DOI 10.1126/science.1219805](https://doi.org/10.1126/science.1219805).
- [Texte de l'article hébergé par le laboratoire Gore](https://www.gorelab.org/Science-2012-Dai-1175-7.pdf), figures 1–3 et référence à S5 ; texte indexé accessible. Le téléchargement direct de ce PDF dans l'environnement de calcul a, séparément, renvoyé HTTP 503.
- [Données officielles Dryad, DOI 10.5061/dryad.p2481134](https://datadryad.org/dataset/doi:10.5061/dryad.p2481134), version 1, publiée le 1 juin 2012 ; statut de publication public, licence CC0-1.0.
- [Métadonnées Dryad](https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.p2481134), [liste des 7 fichiers de la version](https://datadryad.org/api/v2/versions/4466/files), [métadonnées DataCite](https://api.datacite.org/dois/10.5061/dryad.p2481134). Le total de 484 538 octets est corroboré par la somme des 7 tailles ; les 7 MD5 sont recensés, non vérifiés sur le contenu absent. Les trois ZIP d'expériences totalisent 51 762 octets. Le téléchargement officiel d'un README (fichier 25336) renvoie HTTP 401, en accord avec l'exigence de connexion sur la page Dryad. Aucun contournement.
- Le [catalogue NLM](https://datasetcatalog.nlm.nih.gov/dataset?q=0002331674) appelle cette notice « Zenodo », mais DataCite désigne Dryad et n'indique pas d'identifiant alternatif. La recherche publique de titre via l'API Zenodo renvoie HTTP 403 et aucune copie indépendante accessible n'a été qualifiée.

## Ce que l'expérience mesure effectivement (résultats des auteurs, non recalculés)

| Aspect | Mesure ou protocole publié | Lecture prudente |
|---|---|---|
| Axe et flux | Jour, densité de levures (cellules/µL) ; dilution quotidienne sans unité | Mesure biologique observée, pas dimension spatiale |
| Contrôle | Huit facteurs de dilution pour le diagramme ; bistabilité rapportée vers 500–1600 | Deux états stables, un seuil instable ; ce n'est pas un prédicteur développé par TLog |
| Perturbation | NaCl 30 g/L durant le cinquième jour ; facteurs 250, 500, 750, 825 | Les auteurs rapportent récupération aux faibles dilutions et extinction aux plus fortes ; forte perturbation de bassin, pas un retour linéaire calibré |
| Fluctuations | Au moins 46 populations répliquées par condition, 5 jours au plateau | 5 observations par population, 4 paires consécutives ; observations d'une même culture dépendantes |
| Coefficient de variation | Augmentation >4 fois à l'approche du seuil | Indicateur statistique classique, pas cible de retour indépendante |
| Écart-type | Plus que doublé | Même source de fluctuations |
| Temps d'autocorrélation | Passage de moins de 2 jours à plus de 7 jours | Estimation d'ensemble, avec incertitude ; pas une chronologie de 46 cultures |
| Temps de retour | La figure S5 est citée pour l'ajustement d'une relaxation exponentielle croissant à l'approche du seuil | Ajustement sur expérience distincte à vérifier ; ni séries ni paramètres accessibles ici |
| Asymétrie | Pas de variation systématique rapportée | Les marqueurs ne réagissent donc pas tous pareil ; aucune supériorité TLog déduite |

Les résultats expérimentaux ci-dessus sont attribués à Dai et collègues. Ce ne sont pas des calculs S115. Le choc salin renseigne la résilience du bassin, alors que la relaxation près d'un équilibre renseigne le taux de restauration local. Une extinction après un choc ne mesure pas un temps de récupération fini. La relation entre les deux ne doit pas être imposée.

## Qualification C1 à C8

Une erreur critique serait d'ordonner arbitrairement les 46 cultures puis de fabriquer une série de 230 points ou plus. Les 230 mesures et 184 paires minimum (si données complètes) sont des totaux d'ensemble ; ce n'est jamais une trajectoire de 230 jours. Le protocole F3 exige au moins 40 observations ordonnées dans un même flux, alors que le support de fluctuations décrit ne compte que 5 jours.

- C1 confinement : les trajectoires de retour et d'extinction sont pertinentes mais les valeurs brutes et critères par culture restent indisponibles.
- C2 (7), C3 (5), C5 (6), C6 (11) : 29 entrées conservées, **aucune batterie temporelle exécutée**. L'estimation sans durée suffisante serait un artefact. La lecture transversale reste une voie complémentaire à examiner sur des données de cultures effectivement disponibles, non un remplacement chronologique.
- C4 : tailles et durées de fluctuations ainsi que retour après perturbation sont pertinents ; les résultats publiés illustrent la distinction entre marqueur et cible physique.
- C7 : aucun modèle nul statistique nouveau qualifié faute d'entrées vérifiées.
- C8 : support et identité des groupes, dépendance plaque/lot, valeurs manquantes, unités et indépendance des expériences à établir. Ce contrôle de qualification évite une fausse validation.
- Aucune dimension physique indépendante ou échelle intrinsèque n'étant établie, la référence 4 n'est pas testable.

## Conditions de reprise et reproductibilité

Une copie autorisée des sept fichiers permettrait une analyse par culture et par condition suivant le protocole joint, avec MD5, traçabilité des axes et réplications, et témoins de relaxation indépendants. Aucun fichier de données brutes n'est inclus dans cet audit. L'ouverture de la source officielle ne garantit pas son accès sans authentification. Pour comparer les 29 estimateurs aux indicateurs classiques, il faudra de vraies trajectoires plus longues, éventuellement multivariées, et des perturbations datées indépendantes.

Le script stdlib `python audit.py --output result.json` reproduit strictement le résultat JSON en utilisant les métadonnées figées. Cette reproductibilité concerne **la qualification documentaire et l'arithmétique de support uniquement**, pas le résultat biologique. Deux exécutions ont produit des octets identiques. Le protocole est prospectif vis-à-vis des données brutes non lues, mais informé des conclusions déjà publiées par les auteurs.

Aucun changement du monolithe. Aucune affirmation de loi universelle, de nouvelle dimension ou de succès biologique du pipeline.
