# S121-D — Qualification de trajectoires instrumentales réelles et retour relatif

Le monolithe V3.6.1 gelé (SHA-256 b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732) n'est pas modifié. Le volet se concentre sur la qualification du temps et de l'espace de mesure, puis sur un diagnostic de transport et de retour. Les estimateurs 29 ne sont pas utilisés faute de besoin et de puissance adéquate au niveau de l'unité expérimentale ; aucune adoption logicielle n'est proposée.

## Source 1 : bain granulaire entraîné — NO-GO physique C9

[Archives expérimentales du laboratoire Weeks](https://faculty.college.emory.edu/sites/weeks/data/ellipse2020/), [article Tapia-Ignacio et al., Phys. Rev. E 102, 022902 (2020)](https://doi.org/10.1103/PhysRevE.102.022902), [prépublication et méthodes](https://arxiv.org/html/1910.05887v2). La [page auteur des données](https://faculty.college.emory.edu/sites/weeks/data/) autorise librement leur usage sous condition de citation. Ce dossier ne redistribue néanmoins aucun enregistrement source : il contient les liens, les SHA, les recettes et les résultats agrégés.

Trajectoires expérimentales de particules ellipsoïdales rigides flottant sur un bain de grains magnétiques entraînés. 4 formes et 7 forçages externes (30–66 G, fréquence 10 Hz, composante fixe 33 G), 2 ou 3 films indépendants en tant qu'acquisitions par condition. Il ne s'agit pas d'un processus brownien thermique dans un solvant. La dynamique dépend du bain, des grains, des collisions et des conditions d'entraînement. Les auteurs décrivent une enceinte circulaire de diamètre 132 mm et annoncent une résolution temporelle 1/60 s, une résolution spatiale meilleure que 0,07 mm et une résolution angulaire meilleure que 0,006 rad. Les films proches de la paroi sont exclus par les auteurs.

Les quatre ZIP directs officiels ont répondu HTTP200, 82 membres :

| Fichier | Octets | SHA-256 |
|---|---:|---|
| [alpha1p00.zip](https://faculty.college.emory.edu/sites/weeks/data/ellipse2020/alpha1p00.zip) | 1851418 | f5e070235331aea55198d7e8508fc37a3e5bd61aae04a515aa412c2dc29f0e96 |
| [alpha1p44.zip](https://faculty.college.emory.edu/sites/weeks/data/ellipse2020/alpha1p44.zip) | 1918626 | 4c27887e51489777dfa11b6d019fe872122695cc04a2c33be8f3314e541c9854 |
| [alpha1p48.zip](https://faculty.college.emory.edu/sites/weeks/data/ellipse2020/alpha1p48.zip) | 2083135 | ebc73064bea9ee95f896c46af715b9a630f37d279d8a571bae8fadf491dab351 |
| [alpha2p20.zip](https://faculty.college.emory.edu/sites/weeks/data/ellipse2020/alpha2p20.zip) | 1771070 | 8fe81e0691cb36637df13a26d6e0c1ee03cc3105af56ec9d393cbbe787965498 |

Périmètre structuré avant analyse, 54 DEV / 28 HELD par suffixe maximum. Lors de la qualification initiale des formats et de la géométrie, les étendues brutes avaient été inspectées pour les 82 fichiers (aucune mesure de retour, de transport ou de prédiction n'a été calculée sur HELD). L'audit reproductible formel suivant ne lit **que les 54 DEV**, et 34/54 dépassent par leur simple étendue x ou y le diamètre physique intégral de l'enceinte si l'on interprète les unités comme des millimètres. Ce n'est pas corrigeable par translation d'origine. La notice dit pourtant explicitement « mm ». Une hypothèse de pixels, d'unités arbitraires ou d'un facteur d'échelle est plausible mais non documentée : aucun facteur n'a été choisi pour faire correspondre la théorie. Le fichier auteur [msd.zip](https://faculty.college.emory.edu/sites/weeks/data/ellipse2020/msd.zip) est disponible (31 775 octets, SHA-256 0977b98228d4b30a9dcc0cf2c8f5b860643cbaef62df0508a545c06bed3af47b) ; c'est un résultat dérivé des mêmes expériences, pas une calibration indépendante. Il n'a pas été utilisé pour ajuster les coordonnées ni examiner la réserve scientifique.

**NO-GO absolu pour le rayon physique et MSD en mm².** Le protocole initial et l'amendement éventuel en unités de fichier restent conservés mais aucun n'a été exécuté après le refus. Les 28 dossiers HELD étaient accessibles mais aucune performance/diagnostique de retour/transport n'y a été mesurée. Le contrôle révèle un cas concret C9 : la déclaration d'un étalon ne suffit pas à assurer son applicabilité à une archive numérique.

## Source 2 : véritables gouttelettes colloïdales — restriction DEV avant test

[Archives Hunter, Edmond et Weeks, données des gouttelettes](https://faculty.college.emory.edu/sites/weeks/data/hunter/index.html), [Phys. Rev. Lett. 112, 218302 (2014)](https://doi.org/10.1103/PhysRevLett.112.218302), [méthodes et tables supplémentaires](https://arxiv.org/html/1405.0753v2). Usage avec attribution autorisé par le même laboratoire, aucune donnée brute redistribuée. Aucune donnée humaine.

Les particules de PMMA (petites de rayon 0,532 µm, grosses de rayon 1,08 µm) sont encapsulées en gouttelettes de suspension, observées par microscopie confocale. Seules les grandes particules sont suivies. Deux fractions volumiques nominales 33% (mesure tridimensionnelle de la goutte entière) et 46% (coupe 2D du plan équatorial). Viscosité externe faible 5,7 mPa s ou haute 15,2 mPa s. Rayons 5,35–17,37 µm. Le rayon de chaque goutte est estimé par ses couches de particules externes et le rayon de particule connu ; ce n'est pas une mesure de rayon entièrement indépendante du même système optique. Les auteurs rapportent une incertitude de rayon d'environ 0,05 µm et de MSD d'environ 0,003 µm² : estimations d'incertitude, pas des bornes certaines. Ils documentent des expériences séparées ; pas de preuve d'échantillons indépendants de plusieurs lots ou laboratoires. Les trajectoires déjà corrigées de translation et rotation globale par les auteurs ne permettent pas de reconstituer le mouvement absolu ou de distinguer toute dérive instrumentale.

19 fichiers uniques (gouttelettes) : contrôle a priori par rayon dans les quatre cellules concentration×viscosité ; deuxième plus petit et plus grand dans HELD, les autres dans DEV. Les positions brutes, temps, ID sont documentés, la cadence varie selon la goutte. Restriction de phase 1 : télécharger 11 DEV seulement, les 8 HELD restent absents. Pour chaque DEV : vérifier colonnes, finitude, identifiants/frames entiers, pas de duplicat track-frame, et diamètre maximal de l'enveloppe convexe des points inférieur à 2R + 2,16 µm (tolérance géométrique volontairement généreuse, pas une calibration indépendante). Les 6/6 DEV à 33% 3D passent, mais 2/2 DEV à 46%-basse viscosité échouent (diamètres 22,069 et 28,261 µm contre limites 18,52 et 25,68 µm). La documentation de retrait de translation/rotation ne permet pas d'expliquer indépendamment ces dépassements. Les trois autres DEV 46% passent. 9/11 au total. Les quatre HELD 46% ne sont jamais téléchargés, et **aucune performance multiconcentration/multidimension n'est calculée**.

Phase 2 : avant téléchargement, geler la restriction à 33% 3D (six DEV et quatre HELD, deux par viscosité). Le critère est uniquement la qualification géométrique DEV, non les performances prédictives. Le protocole droplet_R1_protocol.json conserve aussi les lags, rayons de retour, comparateurs et critères d'abstention. Chaque fichier distinct représente une goutte ; toutes ses particules sont dans la même partition et les particules ne comptent pas comme des unités de validation indépendantes. Les quatre HELD proviennent du même laboratoire et même protocole ; il s'agit d'un holdout de gouttes rétrospectif, pas d'une cohorte externe indépendante au sens strict.

## Diagnostic de retour relatif et transport préfixe/suffixe

Pour chaque goutte qualifiée : demi-acquisition définie par le milieu de l'axe entier des frames, sans fenêtre traversant ce point. Un retour est un **déplacement d'extrémité** de même ID à lag exact, de norme ≤ r ; il ne s'agit ni d'un premier passage, ni d'un temps de retour, ni d'une probabilité de récurrence asymptotique. Les rayons sont 0,20/0,40/0,80 µm, lags demandés 10/20/30 s et lags réellement mesurés arrondis au nombre de frames le plus proche et explicitement consignés. Aucun remplissage/compaction de temps, les identités à travers les lacunes restent celles attribuées par les auteurs et sont une source d'incertitude. Au moins 100 paires d'extrémités dans chaque demi-acquisition à chaque lag, contrôle de support, pas 100 unités indépendantes.

Transport descriptif : MSD = <dx²+dy²+dz²>, D_eff=MSD/(6τ), sans assimiler cela à une diffusivité physique constante en milieu confiné. La matrice par composante, la moyenne de déplacement et MSD centrée sont conservées comme sensibilités. La pente log-log du MSD est une mesure de transport sur l'intervalle retenu, pas une dimension spatiale. D_space=3 est une déclaration géométrique liée à l'observation, pas une estimation à partir du mouvement.

Deux prédictions de la fraction de retour suffixe sont comparées, chacune tirée uniquement du préfixe de la même goutte :
- référence gaussienne isotrope et centrée en 3D, paramétrée par MSD préfixe : chi-carré CDF à 3r²/MSD, 3 degrés de liberté ;
- fréquence empirique préfixe directement mesurée au même lag/rayon.

MAE agrégée uniformément sur les lags/rayons puis les **gouttes**, pas sur des millions de paires dépendantes comme si elles étaient indépendantes. La référence gaussienne est simple et volontairement spécifique ; son échec local ne réfute pas tous les modèles classiques, ni ne démontre un nouveau théorème ou une dimension spectrale. Les résultats sont descriptifs, aucune p-valeur ni claim de supériorité générale avec quatre unités réservées.

### Correction strictement technique après revue du premier calcul

Le premier calcul appliquait une garde superflue de nombre de points par trajectoire dans chaque demi-acquisition avant la recherche d'extrémités exactes. Des paires admissibles clairsemées auraient pu être omises. La règle préfixée demande toutes les paires disponibles ; le seuil est donc corrigé à deux points, sans changer split, rayons, lag, métrique ou comparaison. L'ancien script et résultats sont conservés en sauvegarde privée ; le registre droplet_technical_amendment.json garde la raison. Rejeu intégral de la règle corrigée.

## Résultats définitifs — 33% uniquement

La correction de garde n'a finalement eu **aucun impact** : les sorties principales avant/après correction sont identiques à l'octet près. 6/6 gouttes DEV et 4/4 HELD passent les critères physiques déclarés (géométrie relative cohérente, identité de track et frame, temps, support des paires). Aucun nouveau rejet HELD. Les quatre gouttes HELD 46% demeurent absentes.

Au total 935 112 observations de positions (303 276 DEV, 631 836 HELD), 7 800 identifiants de trajectoire intra-goutte (2 725 et 5 075), 2 441 039 paires exactes de lag cumulées (789 806 et 1 651 233), avec réutilisation d'origines et corrélations entre lags/particules ; ces chiffres ne modifient pas l'unité indépendante de décision, qui reste **six gouttes DEV et quatre HELD**.

| Goutte HELD | MAE gaussienne isotrope | MAE fréquence empirique du préfixe |
|---|---:|---:|
| haute viscosité R=7,13 µm | 0,032233 | 0,003628 |
| haute viscosité R=17,37 µm | 0,018052 | 0,002087 |
| basse viscosité R=7,03 µm | 0,034940 | 0,007354 |
| basse viscosité R=17,00 µm | 0,015053 | 0,001682 |
| Macro moyenne égale par goutte | **0,025069** | **0,003688** |

Ici la fréquence empirique préfixe prédit davantage le taux de retour suffixe sur chacune des quatre gouttes. C'est une **prédiction de continuation au sein d'une goutte réservée** après observation de son préfixe, non un modèle appris sur les six autres gouttes. Aucun futur n'est utilisé dans ces prédictions. Le comparateur gaussien ne possède que le MSD d'un préfixe ; le comparateur empirique possède la distribution discrétisée des distances du préfixe au rayon demandé. Le gain ne démontre ni un avantage des 29 estimateurs ni une dimension spectrale ; il montre l'intérêt de conserver une observable de retour au lieu de présumer que le deuxième moment la détermine lors de ce test réel spécifique. L'anisotropie, le confinement et les distributions non gaussiennes sont des explications possibles ; le banc ne les départage pas.

Comparaison descriptive de la viscosité externe, à rayons de goutte proches, sur la partie suffixe et au lag demandé de 30 s (lags réellement utilisés ci-dessous) :

| Paire | Viscosité | R (µm) | lag réel (s) | MSD (µm²) | Retour r=0,8µm |
|---|---|---:|---:|---:|---:|
| petite | 15,2 mPa s | 7,13 | 29,316 | 2,063871 | 0,238822 |
| petite | 5,7 mPa s | 7,03 | 30,580 | 2,742495 | 0,183386 |
| grande | 15,2 mPa s | 17,37 | 29,310 | 3,598449 | 0,122916 |
| grande | 5,7 mPa s | 17,00 | 30,255 | 3,571825 | 0,116735 |

La petite paire montre un MSD plus faible et un retour plus élevé pour haute viscosité ; les deux grandes ont des MSD proches. Ceci est compatible avec une dépendance locale au contexte de confinement, mais les rayons et lags ne sont pas rigoureusement identiques et les gouttes ont des fractions réelles légèrement différentes. Il n'y a qu'une paire de chaque taille : pas d'estimation robuste d'effet causal ni de seuil physique. Aucun test de référence 4.

## Reproductibilité et conservation

Trois sorties reproduites **bit-à-bit** : granular_qualification.json, droplet_qualification.json, droplet_R1_results.json. 121 assertions internes au calcul principal (décomposition variance, MSD positive, séparation unités), et 547 assertions d'un vérificateur distinct qui reconstruit les paires exactes par jointure vectorisée de clés entières ID+frame, recompute compte/MSD/taux de retour et prédictions préfixe, recalcule la MAE macro et vérifie les sources SHA. Correction technique sans différence octet sur les résultats. Le certificat replay_verification.json consigne les résultats. Les détails par goutte, lag réel, demi-acquisition et rayon sont dans le JSON principal, uniquement des agrégats scientifiques, pas une copie de trajectoires.

Télécharger les quatre ZIP granulaires depuis les liens ci-dessus et les fichiers DEV/HELD gouttelettes depuis la page officielle (le registre split liste précisément les noms et la liste R1 les cadence). Conserver les fichiers dans les répertoires private/granular (ou indiquer --raw) et private/droplet_dev, private/droplet_held. La SHA des fichiers est enregistrée dans les JSON ; ne pas télécharger les HELD 46% pour reproduire cette phase. Commandes : python granular_qualify.py --raw CHEMIN, python droplet_qualify.py --raw CHEMIN_DEV, python droplet_R1.py --dev CHEMIN_DEV --held CHEMIN_HELD. Rejouer vers des sorties temporaires et utiliser independent_check.py avec les chemins d'entrée et de rejeu. Aucun raw source dans le ZIP public ou la sauvegarde transportable.

**Bilan S121-D :** qualification physique NO-GO sur un jeu authentique de 82 films malgré des métadonnées de calibration ; qualification locale relative de 10 gouttelettes 3D sur une seconde étude réelle, dont 4 réservées ; une observable de retour utile descriptivement face à une référence gaussienne simple, et aucune confirmation d'un régime, d'une relation universelle ou d'une référence 4. Les nouvelles réserves 46% restent préservées ; avant extension, obtenir une clarification des coordonnées et de la correction de translation/rotation au lieu de corriger silencieusement.
