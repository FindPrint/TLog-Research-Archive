# S96-C — pilote réel EEG : transfert transversal à coût égal
## Bilan
**0/6 portes pilotes franchies.** Les 29 champs ajoutés à la vue complémentaire améliorent localement la régression logistique, mais pas ExtraTrees, et l'intervalle bootstrap par sujet inclut zéro. Aucun bénéfice transféré commun; la vue sans chronologie ne permet ni de reconstruire le temps ni de certifier un mécanisme. V3.4.2 et la théorie restent inchangées.

Source UCI EEG (DOI 10.24432/C5TS3D), protocole expérimental S2 match / S2 nomatch. Données EEG réelles, 64 électrodes à 256 Hz, 20 personnes dans l'archive train. La partition déterministe par personne donne DEV 10/80 essais, CAL 4/32, HELD 6/48 ; 24 positifs sur 48 HELD, aucun essai retenu incomplet ou dupliqué. 480 batteries F3 sur 160 essais, soit 13 920 champs historiques, dont 144 batteries/4 176 champs HELD (3 889 disponibles numériques, 144 catégories, 143 non estimables). Chaque champ est conservé séparément avec masque; la vue TRANS repose sur des relations et distributions simultanées, aucune batterie temporelle n'est calculée sur ordre artificiel. Invariance au renversement conjoint des paires (160 essais) à 7,11e-15 près. La permutation n'est pas une intervention.

Comparaison à coût égal en nombre de valeurs mesurées (256) : TEMP = O1 sur deux segments successifs, COMP = O1 + F3 simultanés sur 128 échantillons, TRANS = les mêmes mesures synchrones sans chronologie. Ni budget matériel, ni durée réelle égalisés. Deux modèles fixés sur DEV; seuils d'abstention choisis sur CAL. Aucune donnée individuelle dans les exports (identifiants, lignes, prédictions ou signaux). L'archive test UCI n'est pas un groupe indépendant puisqu'elle réutilise les 20 mêmes personnes; elle n'a pas été consommée. Cohorte externe prospective documentaire ds006979 (non consommée) décrite séparément.

## Scores HELD (Brier bas préférable; couverture et risque sélectif)
|Vue|Modèle|Brier|Erreurs/48|Couverture|Risque retenu|
|---|---|---:|---:|---:|---:|
|COMP_RAW29|ET|0.234420|20|70.83%|41.18%|
|COMP_RAW29|LR|0.204816|14|75.00%|16.67%|
|COMP_RAW|ET|0.234323|17|100.00%|35.42%|
|COMP_RAW|LR|0.254951|19|100.00%|39.58%|
|TEMP_RAW29|ET|0.229719|16|81.25%|35.90%|
|TEMP_RAW29|LR|0.278105|17|89.58%|34.88%|
|TEMP_RAW|ET|0.227807|16|100.00%|33.33%|
|TEMP_RAW|LR|0.239591|19|89.58%|34.88%|
|TRANS_RAW|ET|0.254053|18|64.58%|38.71%|
|TRANS_RAW|LR|0.242666|17|68.75%|33.33%|

## Contrastes préfixés (gain positif favorable; IC99 % exploratoire par sujets)
|Comparaison|Gain|IC99 %|Porte|
|---|---:|---|---|
|COMP_RAW->COMP_RAW29 / ET|-0.000096|[-0.038817; 0.042592]|FAIL|
|COMP_RAW->COMP_RAW29 / LR|0.050135|[-0.026596; 0.134976]|FAIL|
|TEMP_RAW->COMP_RAW / ET|-0.006516|[-0.037525; 0.036147]|FAIL|
|TEMP_RAW->COMP_RAW / LR|-0.015360|[-0.083851; 0.044022]|FAIL|
|TEMP_RAW->TRANS_RAW / ET|-0.026246|[-0.058563; -0.001521]|FAIL|
|TEMP_RAW->TRANS_RAW / LR|-0.003075|[-0.084833; 0.126319]|FAIL|

Le seul gain notable, COMP simple → COMP+29 avec LR, réduit localement Brier de 0,25495 à 0,20482 (19,66 % relatif), mais n'est pas reproduit avec ET. Le modèle TEMP+29 ET n'améliore pas TEMP simple; il ne constitue pas une preuve d'inutilité générale. La vue TRANS est inférieure ou équivalente à TEMP simple selon le modèle, et la comparaison suppose des paires de mesures identifiées : une collection transversale non appariée ne fournit pas cette information. Le gain LR +29 reste une piste d'apprentissage et de métrologie, non une contribution informationnelle indépendante de la mesure initiale.

Le bootstrap de six sujets est très fragile : il ne certifie pas une couverture de population. Aucune correction de multiplicité ni preuve de généralisation externe. Aucune abstention n'atteint le risque cible 10 % même si la couverture reste supérieure à 60 %. Pour les décisions C8, le résultat impose de conserver indépendance des personnes, axes et qualité de mesure; ne pas promouvoir l'acquisition complémentaire automatiquement. Aucune preuve de seuil 4, de causalité, de diagnostic ni d'universalité. Les corrélations simultanées peuvent refléter un volume conducteur ou une référence d'électrode commune, ce qui constitue une limite d'identifiabilité réelle.

## Reproductibilité
Le gel DEV/CAL (PREHELD.json) contient les empreintes source, script, protocole, monolithe et les seuils choisis avant lecture HELD. Un rejeu séparé recalcule les 480 batteries et les modèles; audit.py compare les résultats à l'octet près et vérifie les agrégats et la disjonction des partitions. Voir audit.json et SHA256SUMS.txt. L'archive officielle est téléchargeable via SOURCE_FR.md et n'est pas incluse. Le script est seulement un banc extérieur au monolithe.
