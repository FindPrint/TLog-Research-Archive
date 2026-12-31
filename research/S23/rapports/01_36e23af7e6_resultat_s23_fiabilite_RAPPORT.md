# S23 — BROAD : distinguer apparition d'erreur et persistance

Réanalyse des mêmes données BROAD que S21 (Laidig et al., Data 2021, DOI https://doi.org/10.3390/data6070072), réacquisition des 39 HDF5 du dépôt auteur, révision 7e2f8189bb4a3ac91eae32c69b6bc87f08a6e2ad, vérifiés par SHA-1 Git blob et SHA-256 S21. Ce n'est pas une nouvelle cohorte. Les 232 fenêtres S21 (154 développement, 78 réservées) et les scores/seuils originaux des 87 variantes sont conservés sans fit, aucun quaternion optique dans le score. Le passé optique reconstruit sert uniquement à stratifier l'évaluation, selon même convention, échantillonnage 285,714 Hz, 64 mesures passées et 64 futures. Le passé est séparé du futur, mais la connaissance optique du passé n'est pas disponible au détecteur en déploiement. Les unités de bootstrap sont les essais, pas les fenêtres, et l'indépendance des jours/personnes n'est pas démontrée. Deux exclusions historiques S21 (17:3,28:1) sont conservées ; trois références passées invalides dans les 232, dont deux réservées, restent N/A sans modifier les scores.

## Adéquation pour un nouveau détecteur

Gate préfixé avant lecture des étiquettes réservées : au moins 10 apparitions dans 5 essais train et 3 apparitions dans 3 essais calibration. Train seulement 3 apparitions/3 essais (76/77 références passées valides), calibration 5/4 (77/77). Gate échoué. Aucun apprentissage de détecteur d'apparition, pas de VQF en ligne ni de batterie supplémentaire : un nouveau modèle sur si peu d'événements serait sous-puissant.

| Transition seuil 10° | Train fenêtres (essais) | Calibration | Réservé |
|---|---:|---:|---:|
| Faible→faible | 45 (12) |45 (12)|45 (13)|
| Apparition faible→forte |3 (3)|5 (4)|4 (4)|
| Persistance forte→forte |22 (8)|23 (9)|24 (10)|
| Retour forte→faible |6 (4)|4 (3)|3 (2)|
| Référence passée manquante |1|0|2|

Parmi les 28 futures fortes dont passé connu au test, 24 (85,7 %) étaient déjà fortes au passé. Les bonnes performances globales peuvent bénéficier de persistance, sans véritable alerte d'apparition.

## Diagnostic des modèles gelés

| Modèle | NLL globale78 | NLL apparition vs absence,49 | TP apparition à .5/4 | Apparitions retenues au seuil de confiance gelé /4 | NLL persistance vs retour,27 |
|---|---:|---:|---:|---:|---:|
| Physique | .402699 | .214970 | 2 | 1 | .771469 |
| Agrégé classes | .390245 | .189643 | 1 | 1 | .782632 |
| Bruts | .247626 | .181296 | 4 | 1 | .386169 |
| Contradictions seules | .214538 | .145097 | 3 | 0 | .356320 |
| Combiné | .199357 | .145011 | 3 | 0 | .312626 |
| C4 indirecte | .296513 | .191847 | 2 | 1 | .508189 |
| d/T_log | .397533 | .227990 | 2 | 1 | .733520 |

L'apparition n'est pas confirmée. Bien que les quatre événements soient classés positifs par les bruts au seuil .5, seulement un passe son seuil opérationnel de confiance ; le combiné s'abstient sur tous les quatre. Les erreurs et risques sélectifs à couverture égale sont calculés avec tous événements du sous-groupe ; les faibles risques parmi événements retenus n'impliquent pas sensibilité. Les 49 fenêtres à risque d'apparition incluent 45 négatives stables, quatre positives dans quatre essais. Sur les 27 fenêtres à risque de persistance, 24 positives et trois retours. Combiné vs physique : différence NLL moyenne par essai −.074322 (IC descriptif97,5 [−.157002;+.023672]) dans apparition, −.338279 [−1.212148;+.236490] dans persistance. Combiné vs bruts apparition −.037705 [−.121190;+.045423], persistance −.031282 [−.351063;+.203118]. Aucune supériorité confirmée ; IC descriptifs d'une réanalyse, non nouveaux contrastes confirmatoires.

## Sensibilité des frontières

À seuil alternatif 8° ou12°, seulement trois apparitions réservées dans trois essais pour chacun. L'exclusion des deux côtés de la frontière [8,12]° (passé OU futur) retire 14 fenêtres réservées (7 essais), plus deux passés déjà manquants. Il reste 40 stables faibles, 22 persistantes fortes, **zéro apparition et zéro retour**. Cette sensibilité ne démontre pas absence réelle d'apparition ; elle montre que les quatre cas détectables au seuil10 sont tous proches de la frontière. La robustesse de l'apparition est non estimable sur la sous-banque éloignée de la frontière.

Le registre complet contient les 87 variantes originales, chaque ligne réservée avec groupe, références, transition, scores et décisions de confiance, NLL, Brier, calibration moyenne, risques, couverture et erreurs par essai/strates/seuils. Le rejeu cache vérifie 928 empreintes (232 préfixes, q passé nouvellement récupéré, acc future et q future), labels passés/futurs exacts et tous tableaux/metrics/score outputs byte-identiques. Aucun nouveau fit ni batterie. Archive source intégrale et copies historiques des données et modèles S21 exclues ; nouvel optical passé et preuves conservés. Ce banc de réanalyse ne prouve pas une alerte prospective d'apparition ni une causalité ; une nouvelle acquisition avec suffisamment de transitions indépendantes doit précéder tout apprentissage ciblé.
