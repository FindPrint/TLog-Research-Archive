# S73 — Observabilité des transitions, acquisition et référence

**En bref :** l'acquisition complémentaire peut lever une ambiguïté démontrée, mais cela ne valide pas automatiquement une nouvelle règle d'alerte, les 29 champs, une cinquième classe ni la référence universelle 4. La phase de mesure doit précéder l'interprétation. V3.2.5 et les deux textes théoriques restent intacts ; les cinq bancs sont des expériences séparées.

Les rôles originaux C1 saturation, C2 criticité, C3 divergence, C4 nul/référence sont préservés. Le schéma alternatif saturation/criticité/complexité/chaos + nul/qualification est une hypothèse d'encodage. Le nul est une couche de preuve, non un état physique ; chaos et divergence sont distincts. Les H5 de A et B ne sont pas la même partition ; aucune méta-analyse H5 commune. Les cibles de chaque générateur ont une définition indépendante des champs. Les gains de score ne sont pas des conclusions causales. Les moyennes employées pour résumer les erreurs et rééchantillonnages groupés ne sont pas des moyennes entre ancres dimensionnelles.

## M — preuve analytique d'un alias de fréquence

Deux oscillateurs périodiques bornés de pulsations 1 et 3, avec phases opposées, ont les mêmes positions aux instants kπ/2. Une deuxième mesure au même instant ne lève pas l'alias, même avec un meilleur instrument. À bruit gaussien de SD1, phase conditionnellement connue, les 32 lectures redondantes conduisent à l'erreur optimale 50 %. Les 32 lectures intercalées (16 originales et 16 intermédiaires) donnent 0,2338867 %, le bras position + vitesse avec calibration commune (v/3) 2,9673 %. Le contrôle sans alias montre que répéter réduit bien l'erreur de 2,275 % à 0,2339 %. Le nombre de lectures n'est donc ni l'information effective ni un coût matériel. À phase inconnue, la loi marginale redondante demeure aliasée ; les chiffres intercalés/vitesse sont les risques conditionnels connus, non une affirmation sur un estimateur de phase inconnue. 25 conditions, 250 vérifications analytiques indépendantes, rejeu exact. L'ancien calcul R0 avec normalisation par pulsation (dépendante de la classe) est conservé et exclu de la comparaison admissible ; R1 commun fixé, aucun jeu HELD consommé.

## A — dynamiques continues et passage futur, mesure de commande

443 groupes (120 TRAIN,118 CAL,205 HELD), 498 trajectoires, 5976 batteries/173304 champs. Les sept familles sont synthétiques (harmonique, dérive instrumentale, Duffing, quartique, force oscillante, commande à activation retardée, pendule amorti absent TRAIN/CAL). La faisabilité DEV99 a modifié la conception AVANT gel ; le pendule était présent dans ce DEV de faisabilité, ce n'est donc pas une famille inconnue du concepteur. C et D ici sont des seuils opérationnels vitesse et position, non la criticité/divergence physique TLog. 226/230 trajectoires à risque, 25/59/69 passages à court/intermédiaire/long horizon; 24/53/61 avec waypoint, 1/6/8 sans. Non-passage à l'horizon censuré à droite.

| Acquisition | Simple Brier | +25 numériques uniques | H4 | H5 |
|---|---:|---:|---:|---:|
| Redondant | .152668 | .151047 | .151064 | .151119 |
| Intercalé | .142822 | .141617 | .141631 | .141686 |
| Commande complémentaire | .067798 | .068861 | .068875 | .068831 |

Gain primaire simple +.084870, IC [.077938,.091673], Holm 2.16e−23, gain pendule +.149924 ; intercalé +.009846 reste sous marge .01. Ajout propre des champs en complémentaire −.001062. Deux bras alias ont préfixes x identiques, 15/25 paires opposées à h64 et 25/25 à h128/h256; les 225 couples grille/groupe ont les prédictions x seules exactement identiques. Au long horizon Brier alias red .26472, intercalé .25861, complément .02375. La commande z avant activation n'est pas la force mécanique appliquée. Le budget est même nombre de lectures ; les spans à l'intérieur de la fenêtre diffèrent d'un pas pour intercalé. Les 69 groupes avec passage vrai sont détectés par le score max, 0/40 nuls de dérive, 1/40 stables, borne Wilson .12881659>.10. **0/4 portes finales** malgré gain de score. Pas de certification d'alerte ni de gain TLog. Max groupe ne localise pas forcément la branche porteuse. Paires à deux trajectoires pèsent double dans fit, poids groupe égal à l'évaluation. 31 432 contrôles du banc, audit indépendant 28 334 assertions; deux replays groupe exacts. 

## C — référence et formes normales de Landau

x'=a x−b x^(2p+1), b>0; seuil a=0 connu indépendamment de la dimension effective. Pour p=1,2,3 l'amplitude d'équilibre varie selon 1/(2p) ; p n'est pas une dimension spatiale (D spatial non défini). Un potentiel sextique de premier ordre a coexistence et spinodales à des valeurs distinctes : preuve analytique, pas simulation d'hystérésis. 24 DEV, 48 HELD indépendants, 1728 batteries de 29 champs, 145152 identités de mise à l'échelle, 56 preuves rationnelles. Le protocole mentionnait p1,p2 pour le fit de seuil alors que les trois p étaient effectivement dans DEV ; déviation conservée et aucun transfert p3 absent du fit revendiqué.

Deux signes ±a ont des mesures y identiques par construction sous un gain synthétique g=xcrit/x_a. À coût de 256 lectures : redondant 48/96 erreurs, y + log(g) 1/96 erreurs, gain .48958 IC [.46875,.50000] ; la mesure directe (contrôle positif, seulement 128 lectures) 2/96. Ce succès repose sur le modèle paramétrique connu p et l'information manquante précisément contenue dans le gain observé ; ce n'est ni un détecteur universel ni une validation TLog.

| Voie/estimand | r2 erreurs/96 | r4 | r8 | libre DEV | a=0 près de 4 /48 |
|---|---:|---:|---:|---:|---:|
| Native TwoNN |50|5|46|6|4|
| Native LB |0|0|48|0|9|
| F3 TwoNN |48|48|48|28|0|
| F3 LB |48|1|48|0|7|

2/4 portes locales r4 (native TwoNN, F3 LB) ; les deux restantes échouent, référence commune non démontrée. Toutes ces quatre routes sont estimables aux conditions principales. Les orientations du seuil ont été apprises, non imposées par le signe théorique. À durée fixée, n128→64 change 62/144 signes F3 LB autour de 4 ; à n128 constant, changer durée8→4 en modifie 23/144. Les bruits sont différents par condition, pas preuve causale d'un seul facteur. Les manipulations arithmétiques d/r/n/w ne simulent pas de nouvelles observations. 

## D — données physiques UCI994, pilote non humain

Données expérimentales [UCI994](https://doi.org/10.24432/C58S4T), CC BY 4.0 et source exacte archivée, huit essais d'une turbine (6 DEV,2 HELD). Recherche de nouveauté dans le registre public sans match exact; ne garantit pas tous les travaux non publics. Source distillation 28 essais inaccessible, non utilisée. 432 batteries, 12 528 champs, 144 modèles, 18 persistance, 1944 prédictions. Égalité des 256 lectures scalaires, puissance seule ou 128 puissance+128 tension ; commande distincte mais pas indépendance statistique. Cibles puissance future, aucun futur en prédicteurs. Cadence non parfaitement uniforme, analyses d'indices, pas d'exposants physiques en secondes. 53 batteries tension refusées sur prévol constant.

Persistance bat 141/144 cellules. Cas local descriptif Ridge P256 fenêtre256 horizon128 : simple 127.365 W, persistance 105.139 W, +29 79.028 W, C123 90.975, C4 99.678. Gain propre face persistance 24.83% sur deux essais favorables, ET +29 204.45 W ne confirme pas. Comparaison acquisition simple PV128 vs P256 : Ridge 3/9 gains en moyenne, 2/9 sur les deux essais, ET 0/9. Les deux réserves sur un appareil ne démontrent pas la robustesse. 5/5 sorties scientifiques exactes au rejeu (workers2→1), 6202 contrôles du banc, audit indépendant 9329 assertions. Aucun changement logiciel ni certification causale.

## B — neuf orientations, 29 champs et regroupements

24 DEV,32 HELD, 4 familles sur tore latent D2/D4 (rotations isométriques et cartes hyperboliques) ; nouveaux paramètres et graines réservés, bruit plus élevé. L'exposant analytique concerne le tore continu, pas la périodicité asymptotique d'une grille finie. Un relèvement qui diverge par tours peut être exactement identique modulo. D n'est pas la dimension de la projection. Cible prospectivement indépendante du score : signe de la moyenne future de y caché, pas transition ni chaos. 504 batteries originales,216 permutations DEV R1,32 HELD ; les 216 R0 pré-correction sont conservées. La permutation initiale changeait aussi le statut ordre/temps ; R1, AVANT réserve, a recalculé toutes les mêmes permutations avec contrat ordered_time/dt1, valeurs numériques identiques, seulement le statut MaxLyapunov varie. 29 champs, toutes ablations individuelles L2, C1–C4 et 11 familles typées (ET limité aux groupes), H5 alternatif C4*=MaxLyapunov seul, C5*=reste C4. A et B ne sont pas un même H5.

4708 ajustements DEV (97 variantes, régression logistique pénalisée L2 libellée Ridge dans fichiers et ET 3 graines), 150656 prédictions réservées. 9/9 horizons estimables, futurs positifs 10/32,11/32,13/32 ; même effectif par durée passée. Comparaisons groupées sur les neuf orientations, pas neuf réplicats indépendants. Capacités nominales identiques par famille, pas capacité effective nécessairement égale.

| Acquisition | Simple L2 / ET | 29 bruts | 29 qualifiés par permutation |
|---|---:|---:|---:|
| Redondante | .38375/.23385 | .40062/.25158 | .37984/.24828 |
| Complémentaire | .44139/.23849 | .43990/.25692 | .43614/.24886 |

**0/4 portes** : gain complémentaire −.057646 (L2) et −.004642 (ET) ; ajout 29 dans le bras complémentaire +.001492 et −.018430. Aucun gain robuste, la constante moyenne DEV Brier .24277. 24 champs null calibrables, 75/768 dépassements stricts (9.77%) ; cellules corrélées, permutation insuffisante pour garantir FPR à 5%. La couverture DEV80 est in-sample, non garantie. Contrôles 486 cellules d/r/n/w, trois valeurs n et trois références 2/4/8, à d fixe n>1 ne change pas le signe.

Résultats auxiliaires, descriptifs et distincts du futur : reconnaissance rotation/hyperbolicité à n128, red simple .32893/.13759 → 29 bruts .02420/.04492, comp .35221/.20257 → .14244/.05141 ; C3 enrichi .01342/.03973 (red), C4*=MaxLyapunov seul .26412/.12645. Complexité opérationnelle (une/deux paires de phases) comp simple .31387/.25065 → 29 .10730/.18338. Les familles peuvent reconnaître localement une structure ou un mécanisme sans certifier sa dynamique future ; aucun test confirmatoire de la nouvelle taxonomie. La séparation de chaos, divergence et complexité est scientifiquement utile mais ces encodages ne prouvent pas une nouvelle classe physique.

4/4 groupes froids exacts, 5/5 sorties de scores exactes; aucun refit indépendant intégral revendiqué. Modèle réellement gelé et relu avant HELD, pickle en sauvegarde privée seulement. Dans l'archive publique code+digests numériques par modèle, données synthétiques et l'intégralité des prédictions sans pickle. Audit indépendant R1 28 364 assertions/25 056 égalités ; audit B HELD 50 547 assertions et les 4 708 cellules de score indépendamment recalculées.

## Décision et suite scientifique

Les résultats S73 sont **différenciés**. M démontre une impossibilité exacte due à l'observation ; A et C montrent comment une mesure supplémentaire distincte peut lever un alias à coût scalaire constant. A échoue à la porte de précision des fausses alertes ; C réussit dans le cas conçu mais r4 2/4 seulement. B et D ne reproduisent pas un avantage général. B montre une piste locale de classification des mécanismes sans pouvoir prospectif. D donne un gain descriptif sous Ridge à une cellule, pas confirmé. Rien ne démontre une référence universelle 4 ni une nouvelle classe.

Trois hypothèses doivent donc rester séparées : (1) structure identifiable sous un contrat observationnel donné, (2) régime physique via observable et seuil indépendants, (3) prévision prospective avec calibration à l'échelle et comparaison à coût égaux. La prochaine expérience décisive devrait privilégier les conditions où l'identification des mécanismes réussit alors que leur futur reste incertain, la réplication de A sur plus de nuls indépendants (sans retoucher sa réserve ni ses seuils), ainsi qu'une validation des gains locaux C et D dans des mécanismes et appareils distincts. L'ordre des états ne peut être inféré d'une seule dimension. Conserver V3.2.5 unique et les textes intacts.

## Intégrité
Provenance : [périmètre](S73_SCOPE_FR.md), [preuves et téléchargement](ASSETS.md), [audit indépendant](V_review/REPORT_FR.md). Les protocoles, modèles et hashes ont été gelés avant les réserves. Les checkpoints privés antérieurs à HELD ont été relus exactement. Matériel empirique D non humain, licence CC BY 4.0 et source officielle. Code, rapports, diagnostics, prédictions et fichiers de preuve dans les archives séparées, sans données humaines/privées ni pickle exécutable dans le public. L'outil unique actuel est exactement celui de S72 : `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`, théorie/sections/registre vérifiés et `--selftest-unified` tout réussi. Aucun changement de version ou d'interprétation théorique incorporé.
