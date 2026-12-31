# S34 — Stress abstrait des représentations extrêmes et de l’abstention

## Résumé et qualification
Deux bancs indépendants. Le banc primaire comporte 14 scénarios, trois répétitions par scénario, 18/10/20 groupes développement/calibration/réserve et 32 observations par groupe. Chaque scénario a 1 920 lignes de réserve mais seulement 60 groupes indépendants générés. 336 modèles appris, dont 42 ablations déclarées supplémentaires dans les deux scénarios référence/combiné (21 par scénario); chaque modèle donne trois politiques (sans garde, garde globale, garde par bloc). Le contrôle secondaire comporte 36 modèles appris, soit 372 ajustements au total. Ce sont des caractéristiques abstraites sans calcul du noyau TLog, et non les classes C1–C4. Aucun nouveau score, pondération, classe, seuil ou détecteur adopté.
Les quatre vérités P/I et paires invisibles sont construites avant fit. Les paires d’origine physique/instrumentale sont exactement identiques au niveau de toutes les caractéristiques et masques après génération. Aucune information future, label, amplitude latente ni phase de vérité utilisée dans les caractéristiques ou le fit. En revanche le test d’amplitude latente est une stratification de score, non un détecteur. Les cas appariés et ceux d’un groupe ne sont pas des unités indépendantes. La réserve synthétique est connue du générateur, pas un essai physique réellement aveugle.
Les transformations sont comparées sur budget identique et avec les mêmes entrées. Le modèle simple utilise seulement les sept statistiques directes des trois mesures. Les autres blocs sont transformations et nuisances d’observation simulées, sans signification physique revendiquée. Une nuance de construction : le catalogue contient déjà abs(r−m) deux fois et l’inverse m−r du contraste r−m, invariants entre comparateurs; le test de déduplication élimine les clones supplémentaires explicitement désignés, pas tous les liens algébriques possibles. Les catégories de blocs ne sont pas C1–C4. Les valeurs manquantes ne sont pas des lectures valides. Les supports, échelles et coefficients restent disponibles.

## 1. Représentations : réserve complète (Brier multiclasses /4)
| Scénario | Simple | Brut | Clip±8 | Logsign | Clip+overflow | Δ Brier overflow−clip (IC95% groupes) |
|---|---:|---:|---:|---:|---:|---:|
| combined | 0.18802 | 0.20935 | 0.20544 | 0.15195 | 0.20544 | 0.00000 [0.00000; 0.00000] |
| duplicates | 0.06503 | 0.06371 | 0.06371 | 0.06403 | 0.06371 | 0.00000 [0.00000; 0.00000] |
| mcar | 0.09296 | 0.08216 | 0.08216 | 0.08398 | 0.08216 | 0.00000 [0.00000; 0.00000] |
| noise | 0.15000 | 0.15152 | 0.15152 | 0.15159 | 0.15152 | 0.00000 [-0.00000; 0.00000] |
| reference | 0.06814 | 0.06428 | 0.06428 | 0.06501 | 0.06428 | 0.00000 [0.00000; 0.00000] |
| reference_lost | 0.12079 | 0.12045 | 0.12045 | 0.12274 | 0.12045 | 0.00000 [0.00000; 0.00000] |
| shift | 0.06742 | 0.07000 | 0.07000 | 0.06721 | 0.07000 | 0.00000 [0.00000; 0.00000] |
| sparse_support | 0.06716 | 0.06437 | 0.06437 | 0.06464 | 0.06437 | 0.00000 [0.00000; 0.00000] |
| tail | 0.11115 | 0.10786 | 0.06278 | 0.05836 | 0.06278 | 0.00000 [0.00000; 0.00000] |
| thin_scale | 0.06695 | 0.28034 | 0.23285 | 0.19508 | 0.23285 | 0.00000 [0.00000; 0.00000] |
| unambiguous | 0.04913 | 0.04537 | 0.04537 | 0.04628 | 0.04537 | 0.00000 [0.00000; 0.00000] |
| width128 | 0.07225 | 0.09438 | 0.09438 | 0.08503 | 0.09438 | -0.00000 [-0.00000; 0.00000] |
| width32 | 0.06891 | 0.07205 | 0.07205 | 0.07102 | 0.07205 | 0.00000 [0.00000; 0.00000] |
| width4 | 0.06908 | 0.06508 | 0.06508 | 0.06547 | 0.06508 | 0.00000 [0.00000; 0.00000] |

## 2. Garde et couverture au seuil de confiance gelé
| Scénario | Sans garde: couverture / risque | Globale: couverture / risque | Blocs: couverture / risque | Δ couverture blocs−globale IC95% |
|---|---:|---:|---:|---:|
| combined | 1472/1920 ; 727/1472 | 589/1920 ; 327/589 | 752/1920 ; 408/752 | [0.073; 0.096] |
| duplicates | 849/1920 ; 24/849 | 849/1920 ; 24/849 | 849/1920 ; 24/849 | [0.000; 0.000] |
| mcar | 859/1920 ; 63/859 | 859/1920 ; 63/859 | 859/1920 ; 63/859 | [0.000; 0.000] |
| noise | 940/1920 ; 399/940 | 940/1920 ; 399/940 | 940/1920 ; 399/940 | [0.000; 0.000] |
| reference | 844/1920 ; 20/844 | 844/1920 ; 20/844 | 844/1920 ; 20/844 | [0.000; 0.000] |
| reference_lost | 962/1920 ; 195/962 | 962/1920 ; 195/962 | 962/1920 ; 195/962 | [0.000; 0.000] |
| shift | 773/1920 ; 22/773 | 768/1920 ; 22/768 | 773/1920 ; 22/773 | [0.001; 0.005] |
| sparse_support | 826/1920 ; 18/826 | 826/1920 ; 18/826 | 826/1920 ; 18/826 | [0.000; 0.000] |
| tail | 1079/1920 ; 38/1079 | 344/1920 ; 0/344 | 411/1920 ; 5/411 | [0.028; 0.042] |
| thin_scale | 1237/1920 ; 722/1237 | 10/1920 ; 3/10 | 1237/1920 ; 722/1237 | [0.625; 0.652] |
| unambiguous | 724/1920 ; 10/724 | 724/1920 ; 10/724 | 724/1920 ; 10/724 | [0.000; 0.000] |
| width128 | 860/1920 ; 102/860 | 860/1920 ; 102/860 | 860/1920 ; 102/860 | [0.000; 0.000] |
| width32 | 893/1920 ; 42/893 | 893/1920 ; 42/893 | 893/1920 ; 42/893 | [0.000; 0.000] |
| width4 | 873/1920 ; 28/873 | 873/1920 ; 28/873 | 873/1920 ; 28/873 | [0.000; 0.000] |

## 3. Critères primaires gelés

`summary.json` conserve chaque valeur et résultat négatif.
### combined

Clip et overflow : Brier 0.205440 et 0.205440, 407 et 407 erreurs à 960 choix. Logsign : Brier 0.151951, 310 erreurs. Simple : Brier 0.188022, 397 erreurs. Les critères de supériorité overflow ne passent pas. Les critères du garde par bloc ne passent pas tous.

- block_cover_gain_ge10 : non.
- block_coverage_ge30 : oui.
- block_risk_delta_le05 : oui.
- block_risk_le20 : non.
- brier_gain_ge01 : non.
- extreme_errors_nonincrease : oui.
- half_error_nonincrease : oui.
- upper_ci_negative : non.
### tail

Clip et overflow : Brier 0.062780 et 0.062780, 30 et 30 erreurs à 960 choix. Logsign : Brier 0.058356, 19 erreurs. Simple : Brier 0.111146, 205 erreurs. Les critères de supériorité overflow ne passent pas. Les critères du garde par bloc ne passent pas tous.

- block_cover_gain_ge10 : non.
- block_coverage_ge30 : non.
- block_risk_delta_le05 : oui.
- block_risk_le20 : oui.
- brier_gain_ge01 : non.
- extreme_errors_nonincrease : oui.
- half_error_nonincrease : oui.
- upper_ci_negative : non.

Dans tail, la garde globale accepte 344/1920 et 0 erreur (risque observé seulement); blocs 411/1920 et 5 erreurs. Couverture insuffisante. Dans combined, globale 589/1920 avec 327 erreurs, blocs 752/1920 avec 408 erreurs. Le gain de couverture est 8,49 points, sous le seuil de 10 points et le risque reste 54,3%. Dans thin_scale, la garde globale accepte seulement 10/1920 avec 3 erreurs; le garde local accepte 1237/1920 avec 722 erreurs. La qualification locale n’est donc pas un mécanisme de fiabilité à elle seule. Dans width128, enrichissement en nuisances dégrade le Brier (0,0944 contre simple 0,0723), le nombre de caractéristiques n’est pas synonyme d’information.

## 4. Diagnostic post-score : l’information enregistrée n’est pas nécessairement apprise
L’explication de l’égalité du clip et du débordement est vérifiée après score, sans aucun nouvel ajustement sur ce banc. Le fichier postscore.json contient les nombres de cellules et lignes au-delà de |z|>8 et les coefficients des termes de débordement/flag.
- reference : dépassements train/cal/test = 0/0/0, 0 lignes réservées; coef max overflow 0, flag 0.
- tail : dépassements train/cal/test = 0/0/6421, 1161 lignes réservées; coef max overflow 0, flag 0.
- combined : dépassements train/cal/test = 0/1/3581, 958 lignes réservées; coef max overflow 0, flag 0.
- thin_scale : dépassements train/cal/test = 0/0/1419, 1419 lignes réservées; coef max overflow 0, flag 0.
Le signal brut est conservé par construction, mais des coefficients nuls ne peuvent lui attribuer une signification. Absence de support régional pour un terme non linéaire, même quand la caractéristique globale est qualifiée. La présence d’un seuil franchi à la réserve n’équivaut pas à un défaut physique ni à une mesure fausse. Le simple test OOD par bloc ne répare pas un modèle dont l’apprentissage est extrapolé. Ce constat motive le contrôle secondaire distinct; le résultat principal reste négatif.

## 5. Contrôles d’identifiabilité exacts
Deux valeurs z=9 et z=30 conduisent exactement à clip=8 pour les deux, alors que logsign et le débordement sont différents. Reconstituer z par clip+sign(overflow)*expm1(abs(overflow)) est exact à la tolérance numérique sur les données testées. Ce n’est qu’une propriété de représentation. Dans les scénarios avec ambiguïtés, 480 cas réservés forment 240 paires identiques de vérités opposées. Tous les modèles ont au moins 240 erreurs parmi ces cas, et les décisions sont identiques au sein des paires; refuser deux observations identiques ne résout pas leur origine physique. 7 488 paires exactes sont contrôlées sur les phases. La simulation de multiplicité (indépendance imposée dans ce contrôle uniquement) donne :
| Caractéristiques m | Théorie (1−0,02)^m | Fréquence 100 000 réalisations |
|---:|---:|---:|
|4|0.922368|0.922080|
|32|0.523883|0.522490|
|128|0.075325|0.074800|
Les dépendances réelles entre champs peuvent changer ce comportement, donc pas de généralisation quantitative au moteur. Une garde à union stricte sur de nombreuses colonnes peut néanmoins s’abstenir presque partout sans que chaque colonne soit individuellement problématique.

## 6. Contrôle de mécanisme nouvellement gelé après l’observation du résultat primaire
Ce nouvel essai n’est pas une confirmation du banc primaire. Il est conçu pour isoler une amplitude connue en développement, avec une échelle externe calibrée =1; pas de normalisation apprise sur labels. Une seule observation positive par cas (origine physique ou instrumentale d’un événement déjà détecté), groupes 12/8/20, trois répétitions par scénario. Les deux états sont distincts des quatre états du volet primaire. La condition stable rend l’amplitude séparatrice par construction. Les conditions inversée et identique changent le lien amplitude/étiquettes et empêchent toute généralisation automatique. Toutes valeurs >8, donc le clip constant efface la totalité de la distinction. Les données et paramètres sont conservés.
| Scénario | Représentation | Brier binaire | Logloss | Erreurs/1920 | Acceptées | Erreurs acceptées |
|---|---|---:|---:|---:|---:|---:|
| identical | clip | 0.250000 | 0.693147 | 960 | 1920 | 960 |
| identical | logsign | 0.394336 | 1.153333 | 960 | 940 | 470 |
| identical | overflow | 0.448940 | 1.721179 | 960 | 1070 | 535 |
| identical | raw | 0.498503 | 3.528717 | 960 | 696 | 348 |
| inverted | clip | 0.250000 | 0.693147 | 960 | 1920 | 960 |
| inverted | logsign | 0.767034 | 2.144137 | 1920 | 904 | 904 |
| inverted | overflow | 0.885306 | 3.096937 | 1920 | 896 | 896 |
| inverted | raw | 0.997038 | 7.854091 | 1920 | 909 | 909 |
| stable | clip | 0.250000 | 0.693147 | 960 | 1920 | 960 |
| stable | logsign | 0.017738 | 0.135516 | 0 | 936 | 0 |
| stable | overflow | 0.005083 | 0.062371 | 0 | 938 | 0 |
| stable | raw | 0.000013 | 0.001711 | 0 | 943 | 0 |

- identical: Δ Brier overflow−clip 0.198940, IC95% groupe [0.193536; 0.203891].
- inverted: Δ Brier overflow−clip 0.635306, IC95% groupe [0.632026; 0.638372].
- stable: Δ Brier overflow−clip -0.244917, IC95% groupe [-0.245315; -0.244513].
Les deux critères de mécanisme stable passent, mais le brut fait encore mieux (Brier 0,000013). Relation inversée : brut, logsign et débordement font 1 920 erreurs sur 1 920 et risque accepté 100 %. Identité : tentatives de modèles non calibrés, Brier dégradé et risque accepté 50 %. C’est la preuve conditionnelle qu’un plafonnement peut effacer une information disponible ET que la conservation de cette information ne dit rien de sa signification hors domaine. Cette démonstration ne prouve ni l’utilité du débordement sur Phoenix, ni une propriété physique générale. Les étiquettes des paires identiques font obstacle à toute décision fiable sans une information indépendante.

## 7. Audit, rejouabilité, limites
Audit indépendant primaire : {'models': 336, 'columns': 10278, 'probability': 336, 'decisions': 1008, 'brier': 1008, 'pair_decisions': 25200, 'overflow_inverse': 162}, différence max de probabilité 0. Rejeu du générateur, des cinq fichiers et du journal à l’octet près; contrôle secondaire deux fichiers + journal à l’octet près. Les fichiers GEL.sha256 et GEL_TAIL.sha256 sont gelés avant leurs calculs respectifs. Conserver le rapport, les états de qualification, entrées brutes, probabilités et coefficients. Les résultats exacts sont ceux de cet environnement, l’indépendance n’est garantie qu’entre groupes construits.
Commandes (dans ce dossier) : python stress.py --out replay_test ; python audit.py ; python postscore.py ; python tail_control.py --out tail_replay_test ; python report.py ; sha256sum -c MANIFEST.sha256. Dépendances numpy/scipy/sklearn. Les journaux et les empreintes des reprises sont fournis; les doublons de replay peuvent être régénérés.

**Décision : aucun changement au monolithe V2.5.4.** Une signature extrême doit rester observable, mais son apprentissage demande une couverture développement du régime extrême; sinon la valeur débordante n’est qu’une information descriptive hors domaine. Une garde locale ne doit pas être interprétée comme garantie de fiabilité.
