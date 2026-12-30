# S94-C : w comme résolution instrumentale ou réponse relative

## Objet scientifique
Voici deux nouveaux w, qui ne sont ni des constantes libres ni des poids arbitraires :
- w_res = q/IQR(Y), rapport entre résolution de l'instrument déclarée (pas de quantification q) et étendue interquartile mesurée. w_rep = dispersion de répétitions indépendantes à niveaux connus / IQR(Y). Les répétitions comprennent la quantification : ne pas additionner de nouveau q²/12. Ces deux rapports qualifient l'observation (C8) mais ne certifient pas les propriétés physiques de l'estimateur; leur dénominateur peut changer avec le régime du système même à instrument identique.
- w_resp(h) = [med(Y(+h))−med(Y(−h))]/[2h*r_y], h=déplacement relatif déclaré de l'entrée, r_y grandeur de référence de la sortie déterminée indépendamment. Les trois valeurs sur h=.25,.5,1 sont distinctes, signées, aucune moyenne entre les ancres et les flux. Ce sont des observables de réponse, disponibles lorsque l'intervention et les unités sont déclarées. La comparaison de l'évolution de ces pentes peut distinguer non-linéarité de capteur et de système sous un dispositif d'identification adapté.

Un rapport de résolution n'est pas un coefficient physique dans TLog. La réponse relative n'est pas non plus une dimension. Nous testons seulement l'utilité de leurs représentations dans des classificateurs identiques :
T=(d−4)ln(n), T_RES=T/(1+w_res), T_REP=T/(1+w_rep), T_RESP(h)=T*abs(w_resp(h)).
Les facteurs étant positifs, ils ne déplacent pas le point critique 4 et ne changent jamais le signe de T sauf annulation si réponse exactement nulle. Le signe de la réponse elle-même reste séparé. Aucun poids réglé par étiquette ou par domaine. Un changement de coordonnée de référence peut toutefois changer la magnitude de w_resp : la procédure est générale, l'estimand exige des références indépendantes.

## Protocole
Monolithe unique V3.4.0 gelé SHA256 e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e, sans modification. 24 mondes DEV, 24 CAL, 48 HELD ×4 mécanismes LIN, PHYS, SENSOR, MIX ×3 flux. 112 mesures par flux sur 7 niveaux d'intervention dans ordre d'acquisition randomisé. 1 152 batteries F3, 33 408 entrées. Les 29 champs réels, les catégories et les valeurs non estimables sont conservés en clair. Le registre H8 et ses rôles sont joints, sans assimiler les ancres à une moyenne ou les dimensions scalaires de plongement à une dimension physique. C1/C4 n'ont pas de nouveaux estimateurs inventés; réponse à l'intervention est observable distincte. C7 mesure ici les contrôles appariés d'identifiabilité, et C8 les ratios de calibration déclarée. 
Les 60 modèles logistiques sont ajustés sur DEV uniquement. Imputation/standardisation DEV; seuil de rétention C8 CAL. Les résolutions, niveaux de référence et séries de répétitions à niveaux connus sont déclarés (simulés indépendamment), les deux canaux redondant et complémentaire ont le même budget. HELD utilise deux nouvelles familles fonctionnelles (puissance absolue et atan au lieu de cubique/tanh) et de nouvelles graines, des supports de bruit/quantisation étendus. Aucune donnée réelle et aucune revendication de validation physique universelle.
Le protocole, le code, les simulations DEV/CAL et les paramètres ajustés sont gelés dans S94_C_PREHELD.zip, SHA 70ca353f26f1627888a879138e86844d040b76748f5e336da9f75ca7e3576f59. La sauvegarde distante groupée privée B/C/D a été relue bit à bit par le responsable avant ouverture HELD, à 10:46:27 UTC, SHA 25197cbf769e631b01d68adb05a503d3867d2f7ba3c972b82d716ce56b8ceb71. Aucune retouche des critères/modeles après HELD.

## Contrôles structurels exacts
Avec les mêmes u, x=F(u), y=x et x=u, y=F(x) donnent exactement y=F(u), alors que la non-linéarité physique est opposée. Les bruits de mesure, résolution et répétitions indépendantes sont appariés; Y et R redondant sont strictement identiques sur les deux mondes observationnels. Aucun traitement du seul Y+RED ne peut les distinguer en vérité physique. Une observation indépendante de x peut le permettre. Le budget supplémentaire est égal dans COMP et RED, non un calcul déterministe de Y.
- Un changement d'unité affine positif et une transformation simultanée de q, dispersion et référence laissent les trois ratios invariants (contrôle exact à 1e−12).
- Avec le même instrument, quadrupler l'amplitude abaisse w_res de .0625 à .015625. Il ne s'agit pas d'une amélioration de l'ADC; l'instrument reste le même.
- Doubler le r_y attribué aux mêmes données divise les trois réponses relatives par deux (exemple [1.25,1,.96875] → [.625,.5,.484375]). Sans référence indépendante, grandeur relative non identifiable.
- Si d=4, T et tous les T_w testés sont exactement nuls. Le w multiplicatif n'identifie pas la dynamique à d=4.

## Résultats réservés

**Verdict : 0/56 contrastes Brier préétablis franchissent le seuil de gain ≥ .01 avec IC95 strictement positif.** Aucune pondération nouvelle ne mérite d'être introduite dans la formule. Les ratios peuvent néanmoins devenir diagnostics C8 à tester, notamment la résolution relative (résultat métrologique ci-dessous).

48 mondes, 192 états, 576 batteries F3 HELD et 16 704 champs. Les 48 paires observationnelles PHYS/SENSOR sont exactement identiques sur Y+RED; les 40 configurations de prédictions concernées donnent des probabilités identiques à la précision machine (écart maximal 0). Le complément indépendant peut lever un alias en principe; le succès prédictif ne suit pas automatiquement.

Brier plus petit = meilleur. Les valeurs ci-dessous sont calculées sur les 192 états réservés, sans refit.

| Cible / budget | RAW | SIMPLE | SIMPLE+w | SIMPLE+29 | +T | +T_RES | +T_REP | +T_RESP | +T_DUP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| physical / Y | 0.22700 | 0.23306 | 0.23629 | 0.30107 | 0.30182 | 0.30142 | 0.30198 | 0.30674 | 0.30220 |
| physical / RED | 0.22849 | 0.22778 | 0.22992 | 0.32224 | 0.32280 | 0.32247 | 0.32241 | 0.32364 | 0.32335 |
| physical / COMP | 0.18558 | 0.23661 | 0.25571 | 0.28838 | 0.28956 | 0.28911 | 0.28950 | 0.29002 | 0.29041 |
| sensor / Y | 0.22700 | 0.23306 | 0.23629 | 0.30107 | 0.30182 | 0.30142 | 0.30198 | 0.30674 | 0.30220 |
| sensor / RED | 0.22849 | 0.22778 | 0.22992 | 0.32224 | 0.32280 | 0.32247 | 0.32241 | 0.32364 | 0.32335 |
| sensor / COMP | 0.22558 | 0.23054 | 0.23778 | 0.34984 | 0.35085 | 0.35073 | 0.35074 | 0.35520 | 0.35220 |

SIMPLE exprime les pentes relativement aux unités de référence, et contient donc déjà les 3 w_resp. RAW contient les mêmes pentes en unités brutes. Aucun gain de représentation ne peut être interprété comme une acquisition indépendante. COMP RAW .18560 est descriptivement meilleur que RED RAW .2285, mais le contraste primaire fixé sur SIMPLE ne confirme pas ce gain : RED .2278 → COMP .2366, gain −.00883 IC95 [−.06431 ; +.04647]. Ne pas changer le comparateur après HELD.

Pour COMP physique, ajouter les deux w de qualité au SIMPLE détériore le Brier : .2366 → .2557 (gain −.01910, IC95 [−.03200 ; −.00653]). Ajouter les 29 champs détériore également : .2366 → .2884, gain −.05177 [−.08748 ; −.01795]. Ajouter T à ces 29 donne .2896. Les trois modifications pondérées ont des écarts inférieurs à .001 au T initial. T_RESP ne surpasse pas le contrôle de T répété trois fois (0.00038, IC95 [−.00306 ; +.00374]).

Les 6 refus Levina–Bickel HELD sont conservés : T et ses dérivés non estimables. Aucun changement de signe sur le support calculable (3 versions de T). 735 champs sur 16 704 non estimables au total; tableaux détaillés dans results.json. Le statut est spécifique à chaque estimateur.

## Résultat métrologique C8 : résolution relative

L'erreur absolue sur les 3 réponses relatives du capteur indépendant est mesurée contre sa vérité simulée. Pour le témoin fixé à >.15, 36/192 états présentent une erreur. Deux rapports de calibration d'instrument, disponibles sans étiquette, obtiennent :

| Rapport | Corrélation Spearman à l'erreur de réponse | AUC erreur >.15 |
|---|---:|---:|
| w_res | 0.76229 | 0.90563 |
| w_rep | 0.46105 | 0.71581 |

Cet AUC décrit un classement d'erreur d'estimation de réponse sur la simulation, non une classification de régime. La dépendance commune à l'amplitude n'est pas neutralisée par cette comparaison : les rapports sont des diagnostics instrument/signal, pas des propriétés du seul instrument.

Le seuil conjoint de rétention C8, choisi sur CAL à .142857 pour viser 70% de couverture, n'en retient que **28.125% sur HELD** (54/192). Erreur de classification physique sur ces états .12963, contre .31481 à nombre égal par confiance |p−.5|; gain IC95 [.01664 ; .35205]. Malgré la baisse observée du risque, le seuil n'atteint pas la couverture préétablie de 60% : **0/1 critère d'abstention**. Ne pas imposer un seuil universel. Une réserve entièrement nouvelle ou un protocole de calibration adaptative et non labellisée devra vérifier si le rapport permet de contrôler l'erreur tout en garantissant la couverture, au lieu de seulement refuser davantage.

## Reproductibilité et incident de sérialisation
Le code original gelé a généré les 48 mondes HELD et enregistré held.json et predictions.json, mais a levé TypeError à la conversion du compteur numpy.int64 de changements de signe en JSON. held.log et replay.log gardent les deux traces originales. Aucun changement de code gelé, de modèle, de prédictions, de données, de critère ou de calcul scientifique. L'adaptateur indépendant serialize_wrapper.py convertit exclusivement les scalaires numpy.generic en valeurs JSON via item(). Les empreintes du preheld et des entrées HELD/prédictions sont vérifiées, l'adaptateur a restitué le résumé. Rejeu : 4/48 mondes réservés (16 états, 48 batteries) identiques à l'octet près, toutes les prédictions des 192 états et le résumé complet identiques à l'octet près. Pas de rejeu intégral brut, pas de qualification de portabilité inter-machine.

### Distribution publique R2

Cette distribution ne contient ni fichier joblib/pickle ni ZIP PREHELD imbriqué. L'archive originale R1, le ZIP PREHELD et le modèle d'origine restent conservés dans les preuves privées historiques. La référence cryptographique du modèle d'origine est d3a353a6b6771771e5f0631f61c1bcdfd3888ed0f791c7703e9e2249b0606ce2 ; le SHA du ZIP PREHELD figure plus haut et PREHELD_SHA256.json conserve le manifeste de gel original. HISTORICAL_R1_SHA256SUMS.txt décrit le corpus historique, et ne doit pas être utilisé comme manifeste d'installation R2. Les archives scientifiques JSON, le registre, les prédictions et le code gelé sont inchangés. Pour reproduire, disposer du monolithe gelé dans le dossier parent et de l'environnement indiqué. Ne jamais charger un joblib téléchargé sans provenance vérifiée. Le script regenerate_models.py recrée localement les 60 modèles à partir des données DEV archivées uniquement, contrôle l'identité des prédictions CAL et vérifie l'empreinte du modèle recréé contre le gel original. Le rejeu charge uniquement ce modèle produit localement. Le modèle a été régénéré à l'octet près dans l'environnement gelé, sans nouvel ajustement des paramètres scientifiques. Depuis le dossier extrait :

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
    sha256sum -c SHA256SUMS_PUBLIC_R2.txt
    python regenerate_models.py
    python serialize_wrapper.py replay
    # Reproduction HELD complète (optionnelle, après vérifications) :
    # python serialize_wrapper.py held

**Recommandation :** enregistrer w_res et w_rep comme mesures de métrologie conditionnelle C8, qualifier résolution et dispersion de façon indépendante et explicite. Enregistrer w_resp sous forme de trajectoire multi-échelle de réponse, sans moyenner trois valeurs, sans les assimiler à une dimension. Aucune des trois extensions multiplicatives n'est validée. La valeur 4 reste inchangée, la théorie et le monolithe sont préservés.

