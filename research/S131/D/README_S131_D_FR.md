# S131-D — perturbation visuelle et réponse vasculaire ultérieure : données expérimentales réelles
**Aucune adoption générale des 29 : le comparateur classique demeure meilleur en agrégé.** Une seule ancre, l'entropie de permutation, améliore localement les deux modèles dans cette réserve de sept animaux, de 6,45 % et 1,33 %, sans franchir le critère de 10 % ni constituer une sélection confirmatoire. Aucun mécanisme causal critique, aucune référence 4, aucune validation médicale.

## Source et qualification
Tang, Rockwell (2026), *Visual gamma stimulation causes prolonged enhancement of low-frequency blood flow oscillations across superficial cortical regions in mice*, Version 0.260921.2038, DANDI Archive, [DOI 10.48324/dandi.001790/0.260921.2038](https://doi.org/10.48324/dandi.001790/0.260921.2038), [archive figée](https://dandiarchive.org/dandiset/001790/0.260921.2038). Licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ; provenance et attribution conservées, pas de données individuelles/animales ni de NWB redistribués dans les archives publique et privée. Source primaire : Bressan et al. (2026), [DOI 10.1177/0271678X261492627](https://doi.org/10.1177/0271678X261492627), article dans Journal of Cerebral Blood Flow & Metabolism, données LSCI de souris adultes éveillées.

18 sujets animaux, 50 sessions (18 stimulus visuel 40 Hz et 32 lumière constante). Protocole source 1 h de stimulus, phase avant, pendant, 0 min et 30 min après arrêt. L'article documente des enregistrements à 10 Hz et comparaison de lumière d'intensité moyenne similaire, mais **allocation non contrôlée**, études répétées dans certains animaux, horaires non contrôlés. L'article précise l'absence d'électrophysiologie simultanée. La réponse de débit sanguin local est un indice optique BFI en unités arbitraires, non une mesure volumique indépendante calibrée ni un taux de relaxation mécanique. Aucune intervention sur des animaux dans ce travail : analyse rétrospective des sources existantes.

L'acquisition primaire DANDI des 50 NWB (62 077 840 octets) est vérifiée par SHA-256 officiels. Premier sujet entier pilote de lecture de format, exclu. Les 17 autres sujets sont séparés par classement de hash prédéclaré des identifiants (10 TRAIN, 7 HELD), toutes leurs sessions inclues, pas de remplacement. Protocole et sélection gelés avant le téléchargement des 49 réserves. Aucune utilisation des séries anciennes S130 ni du moteur de régression S130.

Le candidat DANDI 000961, simultané optique/électrique, ne présentait aucun asset valide ni version publiée ; 001528, photométrie stimulation, n'offrait pas de version publiée au moment de l'inventaire et représentait 68 GB ; non utilisé. Le banc 001790 est compact et figé, mais n'offre pas de capteur indépendant de sortie, ni validation externe de laboratoire. Cette limite demeure un **NO-GO explicite** pour une validation indépendante de mécanisme ou d'acquisition multimodale.

## Contrats d'observation et de temps
Les quatre BFI sont distinctement nommées Baseline, Stim, 0 Min et 30 Min ; pas de 0,1 s, unité a.u., timestamps locaux en secondes, minimum 2 000 points finis en fin de phase ; aucune interpolation/imputation brute ni concaténation d'axes locaux. Label issu uniquement de la description de session (40Hz/0Hz), sujet conforme à l'identifiant de fichier. Une session HELD sans Stim (et sans 0 Min) est refusée, pas de réajustement. 48 sessions qualifiées : 30 TRAIN, 18 HELD. Le support et la finitude de la cible future sont qualifiés a posteriori (pas de prédiction prospective stricte).

Les fichiers contiennent en plus des cartes enregistrées de BFI et VOA (73×73). Dans 14 sessions, quatre cartes ont timestamps [0,10,70,100] déclarés en secondes ; 34 sessions ont cinq cartes ajoutant 1500 ; une session a trois cartes [0,100,1500]. Cela ne correspond pas aux durées nominales en minutes de l'étude sans clarification de la convention de métadonnées. Pas d'accord spatial physique ou temporel indépendant ; aucune carte n'est interprétée comme série chronologique des pixels ou utilisée pour prédire. Spatial reste un axe possible, mais ambiguïté déclarée et non résolue. Les images et BFI proviennent du même appareil, même si lieux et périodes diffèrent.

La cible Y est le logarithme du ratio de puissances spectrales 30Min/Baseline dans la bande 0,2–0,4 Hz publiée, mesurées sur 2 000 valeurs de fin de phase. Périodogramme Hann, signal centré, log naturel. Ce n'est pas la mesure VOA de la publication (qui utilise magnitude CWT et modèles mixtes), ni une reproduction exacte de ses gains. Prédicteurs sur les trois phases antérieures seulement : Baseline, Stim, 0Min. La cible future est temporellement disjointe, mais partage le dénominateur de référence baseline avec les prédicteurs ; le signal provient du même capteur. Le modèle peut donc bénéficier de la référence commune sans démontrer un mécanisme nouveau.

Coût scalaire de disponibilité identique entre variantes : 3×2 000 = 6 000 lectures BFI plus condition déclarée ; matériel/durée physique/latence ne sont pas évalués. Les batteries utilisent des suffixes emboîtés 128, 256 et 512 points (12,8, 25,6 et 51,2 s nominaux), sur ces trois phases. Ce sont 9 batteries par session, non 9 acquisitions indépendantes. Les comparateurs classiques utilisent toute l'étendue disponible et aucune donnée de la phase 30Min en entrée.

## Résultats et ablations
Unité de score : erreur absolue moyenne par donneur, chaque donneur pondéré également y compris au fit (poids 1/n_sessions). TRAIN dix donneurs, 20 sessions contrôle et 10 stimulation, six donneurs couvrant les deux ; HELD sept donneurs, 12 contrôle et six stimulation, quatre donneurs couvrant les deux. Les fenêtres et sessions répétées ne sont pas des observations indépendantes. Pas d'IC artificiellement précis, pas de modèle médical.

V3.6.5 gelée, 432 batteries / 12 528 slots (11 681 numériques disponibles, 432 catégories, 415 non estimables). BASE : niveau moyen, écart-type, autocorrélation lag1, pente, log-puissance bande, fréquence de pic, fraction de puissance et différences signées à Baseline, condition déclarée. UNION ajoute les 29 entrées avec statuts/missingness, différences signées numériques ; pas de moyenne inter-estimateurs. Typage, centrage et traitement des caractéristiques ajustés sur TRAIN uniquement, signal brut jamais imputé. 35 configurations (BASE, UNION, quatre familles et les 29 ajouts individuels) × deux modèles = 70 fits descriptifs. Ridge α10, ET 128 arbres feuille min2, seed131. BASE encode 72 colonnes, UNION 1 456 pour seulement dix donneurs d'apprentissage, une source possible d'instabilité et de redondance, non une attribution causale de la perte.

| Méthode | MAE log ratio, Ridge | MAE log ratio, ExtraTrees |
|---|---:|---:|
| Zéro (absence de changement) |0,42836|0,42836|
| Persistance 0Min vs Baseline |0,38893|0,38893|
| Stim vs Baseline |0,53738|0,53738|
| BASE |0,35894|0,33860|
| BASE+29 |0,48657|0,40344|
| BASE+C2 |0,45478|0,41173|
| BASE+C3 |0,45978|0,36331|
| BASE+C5 |0,45536|0,34694|
| BASE+C6 |0,50726|0,40260|

La porte primaire +29 (gain ≥10 % face au BASE et meilleur comparateur direct sur les deux modèles) échoue : MAE augmente de 35,55 % et 19,15 %. Aucun ajout de famille n'améliore les deux. C5 est la famille la plus proche du BASE pour ExtraTrees, mais dégrade Ridge. Parmi 29 ajouts individuels, seule PermutationEntropy améliore simultanément les deux BASE (0,33581 et 0,33410, baisse 6,45 % et 1,33 %). LocalPCA améliore ExtraTrees (0,30731), mais dégrade Ridge (0,44934). HurstRS_Raw améliore Ridge (0,33544), mais dégrade ExtraTrees (0,35919). Aucune sélection par ces résultats, multiplicité non contrôlée pour les 29 comparaisons. CSV joint contient tous les résultats, pas seulement les favorables. La faiblesse des améliorations individuelles n'invalide pas le rôle métrologique d'un champ ; elle indique que leurs ajouts au même modèle et même support ne donnent pas une supériorité robuste établie.

Le changement Y observé par condition : TRAIN contrôle +0,0381, 40Hz +0,1661 ; HELD contrôle −0,2432 (7 donneurs), 40Hz +0,2134 (4 donneurs). C'est une différence descriptive de moyennes par donneur, non estimation d'effet causal apparié, ni une réplication du résultat CWT publié, ni preuve de traitement. Les groupes ne sont pas entièrement appariés, l'allocation n'est pas randomisée. Le retour tardif n'est pas nécessairement un ralentissement critique : le changement d'oscillation, l'arousal, le contexte et le transport pourraient intervenir.

## Rejeu, portée et recommandations
Cette étude réelle soutient une séparation entre réponse locale, durée d'observation, instrument et contrôle expérimental. Une validation indépendante demanderait un autre laboratoire et une observable non dérivée du même BFI, avec horloge physique et calibration instrumentale explicitement reliées. Des cartes cohérentes temporellement et spatialement, un capteur différent, et des perturbations indépendantes soutiendraient mieux le test d'acquisition. Aucun déplacement de référence 4, aucune modification V3.6.5.

Python et h5py, NumPy/SciPy/scikit-learn, un fil de calcul. Rejeu depuis le dossier :
- python fetch_source.py --dest DATA --digests source_digests.json
- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --data DATA --core /chemin/TLog_V3_6_5_Universel_Candidate.py --output results.json --detail LOCAL_NOT_FOR_REDISTRIBUTION.json
- python audit.py --data DATA --result results.json --detail LOCAL_NOT_FOR_REDISTRIBUTION.json --output audit.json

Les résultats agrégés, le détail local et l'audit ont été rejoués à l'octet près. L'audit indépendant (1 230 assertions) recalcule SHA, groupes, supports, bande de Fourier Hann par FFT directe, cible et erreurs groupées. Voir audit et empreintes du rejeu. Les archives ne contiennent que code, provenance et agrégats ; les traces, NWB, données par animal/session et prédictions détaillées restent hors archives.
