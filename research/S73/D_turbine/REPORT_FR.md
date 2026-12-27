# S73-D — Prévision de puissance mesurée : pilote expérimental réel, UCI994
## Conclusion
La persistance locale est le meilleur comparateur dans **141/144** cellules modèle/bras/fenêtre/horizon (MAE moyenne des deux essais réservés). Les 29 champs apportent un gain local de Ridge à l'horizon de 128 lignes sur la fenêtre de 256 lignes de puissance seule, mais ne reproduisent pas cette supériorité dans ExtraTrees. Deux essais sur une même turbine ne permettent aucune validation confirmatoire. Pas de changement du monolithe ni de conclusion de causalité, nouvelle phase ou classe physique.

## Source nouvelle et intégrité
Source ouverte non humaine : UCI994, *Micro Gas Turbine Electrical Energy Prediction*, DOI [10.24432/C58S4T](https://doi.org/10.24432/C58S4T), CC BY 4.0, 8 séries expérimentales correspondant à commande de tension et mesure électrique de puissance d'une turbine commerciale de 3 kW. Article des producteurs [10.1145/3632775.3661967](https://doi.org/10.1145/3632775.3661967). La source de distillation visée auparavant (28 essais, Zenodo) n'était pas téléchargeable (HTTP403). UCI447 a été écartée car utilisée précédemment. La recherche textuelle sur 482 fichiers du registre S72 n'a trouvé ni UCI994, ni son DOI ni son auteur/mots-clefs exacts; cela ne certifie pas l'absence de toute étude externe au registre. Voir SOURCE_FR et REGISTRY_AUDIT.
Archive UCI exacte SHA256 9a5b3fa76e24076c914b73378467539a550641e280015f5e2e88510b493f530f incluse avec attribution. Fichier monolithe V3.2.5 gelé, SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. V3.2.5 non modifiée et obtenable dans le dépôt de référence.

## Protocole gelé
Six essais DEV officiels (1,9,20,21,23,24) et deux essais HELD officiels (4,22). Le gel de la procédure précède DEV, puis le fit véritable et sa trace ont été sauvegardés à l'extérieur de l'espace de calcul et relus à l'identique avant l'autorisation interne de commencer HELD (checkpoint SHA 926f6518436e847634f9704dd5e9fdf7ee859f7da55c021000c493e5144ebf37). Aucune sélection après HELD. 
Six cutoffs, trois fenêtres (256/512/768 lignes), trois horizons (16/64/128 lignes), deux bras égalisant les lectures scalaires :
- P256 : 256 lectures de puissance.
- PV128 : 128 lectures de puissance et 128 lectures simultanées de la commande, mêmes extrémités temporelles.
Ces observations correspondent à de vraies lignes de données, sans copies. Une lecture de tension n'est pas supposée indépendante statistiquement ni de coût matériel égal. Les bras partagent des lectures et ne sont pas des interventions prospectives en laboratoire effectuées par nous.

Le modèle n'utilise ni la tension ni la puissance futures. La cible est la moyenne brute de puissance postérieure au cutoff. La référence simple est la moyenne des 16 dernières lectures de puissance du bras (persistance). Les statistiques élémentaires et les 29 champs qualifiés F3 (ablation ajout/retrait C4 et C123) alimentent les modèles Ridge/ET gelés. Les poids scientifiques des classes ne sont pas estimés ici. Les estimateurs restent des caractéristiques d'observation, pas des vérités dimensionnelles.

La cadence n'est pas exactement uniforme : DEV 0,9991–4,26 s; HELD 0,999296–4,16 s entre lignes natives. Les fenêtres HELD 256/512/768 lignes durent 254,82–315,90 / 510,64–628,58 / 766,46–939,60 s. Horizons 16/64/128 lignes : 15,99–21,30 / 63,95–80,04 / 127,91–160,74 s. L'échantillonnage est à support relatif identique pour les deux bras par contexte mais non un horizon en secondes constant entre essais. Les pentes, retards et caractéristiques F3 sont indexés en observations, aucun exposant physique de Lyapunov par seconde déduit. Ces différences sont conservées dans EXTRACTION.

## Résultats principaux (descriptifs)
6 DEV et 2 HELD; 288 vues, 432 batteries F3 (12 528 champs), 144 modèles multivariés, 18 comparateurs de persistance, 1 944 prévisions réservées. Les 6 cutoffs d'un même essai ne constituent pas 6 réplications indépendantes. Aucun p-value pseudo-répété. Deux essais favorables ne suffisent pas à significativité à 5 % (test des signes unilatéral, au mieux p=0,25, sous indépendance des deux groupes, elle-même non assurée par une seule plateforme). 53 batteries de tension refusées par la qualification F3 (38/108 DEV, 15/36 HELD; commandes constantes), sans remplacement ni compactage. Les 288 batteries de puissance sont disponibles au prévol. 
Disponibilité HELD : 2 480 AVAILABLE_POINT, 7 AVAILABLE_ZERO, 93 AVAILABLE_CATEGORY, 117 NON_ESTIMABLE et 435 REFUSED_PREFLIGHT parmi 3 132 champs. Les masques et les statuts restent dans les preuves. C4 n'est pas un détecteur physique indépendant.

### A. Complémentarité à budget constant
Comparaison PV128 simple vs P256 simple dans les neuf cellules fenêtre/horizon, pour chacune des deux méthodes :
- Ridge : trois MAE moyennes améliorées, deux gains dans chacun des deux essais (fenêtre 512 : les trois horizons améliorés en moyenne). Ensemble des neuf cellules, moyenne descriptive 154,02→148,95 W.
- ExtraTrees : 0/9 gains moyens, 0/9 dans les deux essais, moyenne 163,30→174,61 W.
Ce test ne démontre pas de gain d'acquisition complémentaire robuste.

### B. Ajouter les 29 champs au simple
| Modèle | +29 améliore la MAE moyenne | +29 améliore les deux groupes | +C123 améliore moyenne/deux | +C4 améliore moyenne/deux |
|---|---:|---:|---:|---:|
| Ridge | 4/18 | 2/18 | 7/18 ; 2/18 | 7/18 ; 6/18 |
| ExtraTrees | 17/18 | 16/18 | 14/18 ; 11/18 | 14/18 ; 10/18 |

Il faut néanmoins juger contre la meilleure baseline, pas seulement le modèle simple entraîné : **ET enrichi ne bat jamais la persistance.** Les gains sur modèles simples plus faibles sont insuffisants pour adoption.

### C. Exception locale contre la persistance (contexte sélectionné après lecture descriptive, non confirmé)
Fenêtre 256 lignes, puissance seule, horizon 128 lignes, MAE W:
| Modèle | Essai 4 | Essai 22 | Moyenne |
|---|---:|---:|---:|
| Persistance | 78,298 | 131,979 | 105,139 |
| Ridge simple | 115,087 | 139,643 | 127,365 |
| Ridge +29 | 49,986 | 108,070 | 79,028 |
| Ridge +C123 | 60,495 | 121,454 | 90,975 |
| Ridge +C4 | 87,791 | 111,566 | 99,678 |

Gain de 24,83 % de MAE moyenne du +29 face à la persistance et meilleur résultat dans les deux essais; C123 seul améliore les deux aussi. C4 seule améliore l'essai 22 mais dégrade l'essai 4. ExtraTrees +29 obtient 204,45 W dans ce contexte et ne confirme pas. Ces trois variantes Ridge sont les seules sur 144 combinaisons de modèle/bras/fenêtre/horizon qui battent la persistance moyenne. L'information complémentaire des 29 champs à large échelle n'est donc pas démontrée, et une suite nécessiterait des appareils physiquement distincts, des expériences supplémentaires, une vraie réserve, et la comparaison avec persistance forte et modèle dynamique simple de domaine. 
La dépendance au temps mérite étude, mais comparer ici des horizons d'index irréguliers ne doit pas être interprété comme une transition de régime.

## Audit et reproductibilité
Le script d'audit indépendant relit les CSV UCI, vérifie positions, extrémités, ordre, budget, cibles et persistance par calcul différent, puis recalcule MAE/RMSE par groupe. 6 202 assertions, 324 scores-groupe, toutes passées. Le gel du fit représente des coefficients et des arbres en JSON, sans pickle. Le rejeu complet fait varier le nombre de workers sans changer le résultat (voir REPLAY.json). Les valeurs flottantes exactes sont la propriété du rejeu dans le même environnement, non une garantie de portabilité bit-à-bit sur toute plateforme. 
