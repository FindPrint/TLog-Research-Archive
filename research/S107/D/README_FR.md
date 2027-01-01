# S107-D — PPG multi-sites : classification de tâches enregistrées, sans prétention clinique

**Source primaire** : Mehrgardt, P., Khushi, M., Poon, S., & Withana, A. (2022), *Pulse Transit Time PPG Dataset*, v1.1.0, PhysioNet, DOI [10.13026/jpan-6n92](https://doi.org/10.13026/jpan-6n92), [documentation officielle](https://physionet.org/content/pulse-transit-time-ppg/1.1.0/). Licence Open Data Commons Open Database License v1.0 (ODbL ; attribution à l'éditeur). Les auteurs décrivent 22 volontaires sains et trois activités réalisées dans un ordre randomisé : assis, marche stationnaire et course. Les étiquettes sont des tâches assignées, pas des événements détectés dans les signaux. Les enregistrements sont tous issus du même protocole et du même dispositif ; aucune autre cohorte indépendante ni validation clinique, aucune estimation de rupture imminente.

## Qualification avant observation et amendement documentaire

- R0 : protocole `protocol.json` gelé avant les téléchargements. L'hypothèse « 19 signaux waveform format 16 » était erronée. Le premier en-tête officiel indique 18 signaux réellement stockés, format WFDB 212, 500 Hz. Le 19e champ documenté correspond aux pics ECG dans le CSV, avec annotations séparées en WFDB. Aucun résultat de signal n'a été consulté avant R1. Un test de connectivité HTTP Range avait téléchargé 29 184 octets non décodés (ni calcul ni utilisation ultérieure). Cette erreur technique n'est pas un échec clinique ni une exclusion de participants.
- R1, `protocol_R1.json`, gelé avant décodage. Les 18 signaux comprennent ecg, six PPG, deux pressions de fixation, trois températures et six composantes IMU. Fichier binaire 212 : 18 échantillons signés sur 12 bits par trame, 27 octets. Tous les 66 en-têtes satisfont la qualification fixée sous R1 ; les labels de tâche correspondent aux noms et au champ activité, la fréquence déclarée est 500 Hz, les gains finis positifs, et la durée suffit aux fenêtres. Aucune chronologie inventée ni rééchantillonnage. Le canal ECG annoté n'est pas utilisé, ni les valeurs de pression artérielle ou SpO2 de l'en-tête.
- Les PPG sont `pleth_1` et `pleth_4` (deux sites sur le même doigt, indices correspondants). La nomenclature de longueur d'onde diffère entre deux sections de la documentation officielle ; nous n'en choisissons pas une arbitrairement. Les unités `NU` sont des unités instrumentales, pas une géométrie physique calibrée ni des valeurs de débit. Le couple est potentiellement complémentaire mais aucune indépendance des deux capteurs n'est démontrée. La documentation annonce une lecture synchronisée par le microcontrôleur au pas de 2 ms ; cela ne prouve pas une synchronisation sub-échantillon ou l'absence de délais instrumentaux.
- Les canaux de pression de fixation/temperature sont à des fréquences natives différentes, non utilisés. L'IMU, parfois affecté d'artéfacts ponctuels selon les auteurs, est un comparateur séparé : seulement `a_x`, `a_y` avec unités déclarées g, jamais une entrée physiologique du modèle. Le comparateur est une lecture du mouvement attendu, non preuve de physiologie. Le bruit mécanique, le contact, la posture et le mouvement peuvent expliquer la discrimination de tâche par PPG ; aucune causalité séparée.
- Séparation par sujet (10 DEV / 4 CAL / 8 HELD), hash préfixé avant signaux, aucun remplacement. Les mêmes participants occupent les trois tâches, et la découpe respecte ces grappes. Les données de réserve ne sont téléchargées qu'après le gel du fit DEV et des comparateurs évalués sur CAL. Aucun paramètre ajusté sur CAL/HELD. Les valeurs démographiques et médicales présentes dans les commentaires d'en-tête ne servent ni de variables ni de critères de sélection.
- Téléchargement très ciblé par S3 officiel PhysioNet-open, HTTP 206 et Content-Range exacts : trames 10000, 30000, 50000 (20,60,100 secondes depuis début fichier) ; 768 trames par extrait. Aucun téléchargement complet de la base. SHA256 de chaque extrait conservé localement ; seuls les hashes agrégés et les résultats agrégés sont publics. Le checksum du fichier entier n'est pas vérifié par une lecture partielle. Les champs d'en-têtes originaux et fichiers individuels n'ont pas été recopiés dans l'archive.
- Trois longueurs 256/512/768 sont des préfixes emboîtés de chaque fenêtre, donc **pas neuf réplications indépendantes**. Tous les estimateurs sont calculés sur les mêmes supports et coût de mesure. Échec par canal constant/sentinelle ADC -2048/valeur non finie : aucun comblement silencieux ou compactage. Le critère d'analyse est au sujet complet (27 fenêtres, les trois activités × trois débuts × trois préfixes), avec seuils minimaux définis à l'avance. Une fenêtre valide individuellement ne suffit pas si le sujet a une tâche manquante.

## Modèles et comparateurs

RAW_U conserve par flux moyenne, dispersion, étendue, quantiles, covariance, corrélation linéaire et corrélations quadratiques centrées réduites, plus quantiles de distances dans le nuage z-normalisé. RAW_T ajoute lag et variations successives ; U_GEO et T_GEO ajoutent uniquement cinq sorties géométriques (LB/TwoNN natifs, PCA95 native, LB/TwoNN F3 en mode unordered, métrique standardisée par canal déclarée). Aucun ordre temporel des nuages n'est inventé. Le F3 cap420 est distinct du natif. TEMP29 ajoute les 29 champs historiques de V3.4.6 par flux sur le signal temporel ordonné avec pas 0,002 s, et T_29_GEO combine les deux lectures. Les champs non estimables restent indéfinis et sont codés par indicateurs de données manquantes séparés, transformés avec les paramètres DEV. SpectralRegime est catégoriel. Toutes les dimensions/ancres restent séparées ; l'agrégation des probabilités des neuf fenêtres est une règle de décision au niveau tâche, **pas une moyenne de dimensions**.

Régression logistique L2 C=0,1 et ExtraTrees (128 arbres, feuilles min2, graine 107), entraînement sur DEV, CAL descriptif sans ajustement. Brier multiclasse somme des trois carrés, échelle [0,2] ; exactitude secondaire, sujet et chaque tâche pondérés également. Intervalles descriptifs bootstrap apparié de 10 000 rééchantillonnages de sujets HELD (99 %). Portes prédéfinies : gain relatif >=5 % et borne inférieure >0 simultanément pour chaque modèle, pour la géométrie sur RAW_U et sur T_29 (secondaire). Il ne s'agit pas d'une garantie de risque clinique et la taille de réserve est petite. Aucun modèle nul C7 de changement de régime calibré : le test de gain est apparié au sujet, mais les fenêtres corrélées et le plan ne permettent pas un nul générique de stationnarité. C8 qualifie le support numérique et les limites instrumentales déclarées, sans certifier une référence 4 ou une dimension du système physiologique. V3.4.6 est gelée, aucun changement de théorie.

## Résultats HELD

Les 22 sujets passent le contrat (10 DEV, 4 CAL, 8 HELD). 66 acquisitions de tâche, 198 extraits HTTP, 4 105 728 octets réellement utilisés en analyse (plus le probe R0 non utilisé), 594 fenêtres emboîtées (270 DEV +108 CAL +216 HELD). Aucun refus de fenêtre, 1 188 batteries temporelles demandées (29 champs par vue, 34 452 entrées). 33 254 champs disponibles (96,52 %) : DEV 15 112/15 660, CAL 6 048/6 264, HELD 12 094/12 528. Géométrie : quatre descripteurs disponibles pour toutes les fenêtres, TwoNN F3 557/594 (DEV 252/270, CAL 103/108, HELD 202/216). Disponibilité ≠ fidélité à une dimension physique ; les sorties individuelles/masques sont gardés localement.

| Comparateur (2 flux) | Brier LR | Brier ET | Exactitude LR / ET |
|---|---:|---:|---:|
| RAW_U PPG | 0,652390 | 0,659167 | 54,17 / 54,17 % |
| U_GEO PPG | 0,661750 | 0,620969 | 58,33 / 50,00 % |
| RAW_T PPG | 0,636549 | 0,584512 | 50,00 / 54,17 % |
| T_GEO PPG | 0,646717 | 0,576980 | 50,00 / 54,17 % |
| T_29 PPG | 0,619107 | 0,524106 | 50,00 / 62,50 % |
| T_29_GEO PPG | 0,603314 | 0,514704 | 50,00 / 62,50 % |
| MOTION_T IMU (séparé) | 0,056459 | 0,069463 | 95,83 / 95,83 % |

Le comparateur uniforme à trois classes a un Brier de 2/3. L'exactitude et le Brier ne sont pas interchangeables ; l'un mesure les maxima de probabilités, l'autre la qualité probabiliste entière.

| Contraste (Brier baisse positive) | LR gain relatif / IC99 absolu | ET gain relatif / IC99 absolu |
|---|---|---|
| RAW_U → U_GEO | −1,43 % [−0,04995 ; 0,02963] | +5,79 % [0,00342 ; 0,07705] |
| RAW_T → T_GEO | −1,60 % [−0,04600 ; 0,02461] | +1,29 % [−0,02759 ; 0,04030] |
| RAW_T → T_29 | +2,74 % [−0,14029 ; 0,22030] | +10,33 % [−0,05260 ; 0,16719] |
| T_29 → T_29_GEO | +2,55 % [−0,00792 ; 0,04287] | +1,79 % [−0,01438 ; 0,03273] |

**Une seule des huit vérifications numériques passe**, RAW_U→U_GEO pour ExtraTrees ; **0/2 portes conjointes** (les deux modèles devaient obtenir ≥5 % et borne inférieure strictement positive). Cela ne constitue pas une réplication confirmatoire universelle de S106. Le modèle T_29_GEO ET donne la meilleure Brier PPG dans ce pilote (0,514704), mais l'amélioration à partir de T_29 n'est ni robuste ni suffisante à la porte préfixée. Le comparateur de mouvement indépendant de la branche PPG est nettement supérieur à tous les modèles PPG (23/24 tâches exactes), ce qui est attendu pour des tâches physiques et ne permet pas d'attribuer le signal à un mécanisme physiologique plutôt qu'à un effet de mouvement ou de contact.

Le contexte reste un petit jeu de 8 volontaires de réserve issus d'un seul protocole, sans validation sur dispositif distinct ; les bootstrap sont descriptifs et non une correction de multiplicité générale pour toutes les comparaisons. Aucune conclusion clinique, aucun seuil physique 4, aucune mesure de criticité ou de risque future. Le résultat négatif ne rend pas inutile la géométrie directe ; il interdit simplement d'annoncer que ses bénéfices observés sur un modèle synthétique se généralisent à ce système réel.

## Reproduction et conservation des données

La recette nécessite le monolithe unique V3.4.6 exact, [téléchargement public](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py), et l'accès aux fichiers originaux PhysioNet (ODbL). L'archive n'inclut **ni contenu d'en-tête individuel, ni waveform, ni index individuel, ni modèles exécutables sérialisés** ; ne jamais publier le dossier local généré. Le fichier CSV exemple est intégralement fictif. Les paramètres de transformation et données de fit ne sont pas exportés comme vecteurs individuels; leurs empreintes suffisent pour tester le rejeu local. Le code, les contrats et résultats agrégés sont accessibles :

```bash
sha256sum -c SHA256SUMS.txt
sha256sum -c GEL.sha256
sha256sum -c GEL_R1.sha256
export TLOG_V346=/chemin/TLog_V3_4_6_Universel_Candidate.py
export MPLCONFIGDIR=/tmp/s107-d-mpl
python -m pip install -r requirements.txt
python fetch.py meta
python fetch.py preheld
python study.py preheld  # variante ordonnancement: prepare_stream.py preheld
python study.py train
sha256sum -c PREHELD.sha256
python fetch.py held
python study.py held
python study.py final
python audit.py
python test_decoder.py
python plot.py
```

Le convertisseur facultatif utilise un fichier d'enregistrement individuel **déjà obtenu localement** auprès du fournisseur, sans export de commentaire d'en-tête :

```bash
python convert_local_csv.py --header /chemin/local/fichier.hea --input /chemin/local/fichier.dat --start-frame 10000 --frames 768 --output acquisition_locale.csv
```

Si l'entrée locale ne contient que l'extrait exact, utiliser `--input-is-range` avec son véritable indice début. Les valeurs sont décodées dans les unités **déclarées** par l'en-tête, les sentinelles sont représentées par des cellules vides, sans données de démographie ni label reconstruit. Ce script refuse l'écrasement. Ne pas redistribuer le CSV personnel.

## Contrôle indépendant final

Les 198 plages décodées ont été comparées élément par élément à un décodeur scalaire indépendant. L'audit totalise 2 743 146 vérifications (comparaisons numériques individuelles incluses) et 27 fenêtres de caractéristiques reproduites exactement. Le décodeur a de plus réussi 36 946 comparaisons et assertions sur un jeu synthétique. Le réajustement des 14 modèles et le calcul de tous les résultats agrégés ont été rejoués : le fichier JSON est identique à l'octet près (SHA-256 : `9a9267fcac33cb054820860ca66644cdef18fc9136aa58bcaa6f54086e8b2a04`). Cette vérification informatique n'est pas une réplication humaine indépendante. Aucune valeur individuelle, métadonnée personnelle, mesure brute ni prédiction individuelle n'entre dans l'archive.
