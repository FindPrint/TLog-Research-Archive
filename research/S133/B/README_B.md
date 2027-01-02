# S133-B — transport, retour et marginalité dans un verre colloïdal 3D réel

**Verdict : NO-GO pour une marginalité physique confirmatoire ; test réel conditionnel négatif de la diffusion Brownienne ordinaire.** Nouveau corpus, indépendant des acquisitions Fares S132-D/D2 (pas de réutilisation).

## Sources primaires et qualification avant mesures
- Weeks, Crocker, Levitt, Schofield & Weitz, Science 2000, [doi:10.1126/science.287.5453.627](https://doi.org/10.1126/science.287.5453.627). [Données auteur](https://faculty.college.emory.edu/sites/weeks/data/mono.html), [conditions d'utilisation](https://faculty.college.emory.edu/sites/weeks/data/) : utilisation autorisée avec crédit attribué à l'article. Cinq gzip officiels effectivement téléchargés, CRC et SHA256 vérifiés, aucune ligne de source brute incluse.
- Weeks & Weitz, *Subdiffusion and the cage effect studied near the colloidal glass transition*, Chemical Physics 284 (2002), 361–367, [PDF auteur](https://faculty.college.emory.edu/sites/weeks/lab/papers/chemphys02.pdf), traitement du déplacement à plusieurs retards et caging. Précision nominale de suivi 0,03 µm XY, 0,05 µm Z (p.363), localisation au moins 30 µm de la paroi, PMMA rayon 1,18 µm. Ces valeurs ne sont pas une incertitude individuelle de déplacement ni une calibration indépendante de chaque acquisition.
- Les données source comportent x,y,z (µm), t entier (index de frame), ID. Les délais 10/18/120s sont déclarés par acquisition. Les auteurs préviennent de pertes de trajectoire et d'erreurs de liaison possibles. Contrairement à S132, le lag exact est identifiable par index; aucune image manquante interne n'est compactée.
- Les données sont denses, pas de libre diffusion indépendante isotrope garantie; la publication étudie précisément le ralentissement, le piégeage temporaire et la subdiffusion. Le MSD publié et les coefficients du papier tirés de mêmes trajectoires ne constituent pas une deuxième mesure indépendante de a. Aucun support de D=4.

Autres sources évaluées sans données consommées : [Granik et al. Anomalous diffusion experimental data](https://anomdiffdb.github.io/DB/), MAT x,y pixels et ID seulement, pas d'horodatage/indice explicite et trois parties, donc qualification du lag impossible ; [Boynewicz et al. Dryad](https://doi.org/10.5061/dryad.pvmcvdnz4), cinq séries indépendantes et témoins de bruit de sphère piégée à 750 ns mais portail exige connexion, pas de contournement ; [Vivek et al. PNAS 2017](https://doi.org/10.1073/pnas.1607226113), deux laboratoires et données 2D hard/soft avec cadence et ID, mais même obstacle d'identification du transport dense, non consommées ; [soap films Vivek/Weeks](https://faculty.college.emory.edu/sites/weeks/data/skanda.html), table des résultats de viscosité et diffusivité uniquement, aucune trajectoire ; [Sposini et al.](https://doi.org/10.1038/s42005-022-01079-8), données Browniennes sur demande, aucun contact.

## Protocole
Gel avant téléchargement des cinq gzip de la sélection, `protocol.json`. DEV deux liquides surfondus (φ=0,459 et 0,517), HELD liquide surfondu φ=0,562 et deux verres φ=0,596 et 0,611. Nouvelle acquisition entière = unité; particules corrélées. Exclusion définie avant données : 0,528 (bruit élevé signalé par auteur), 0,617 hors sélection primaire historique et archive différente, vieillissement après agitation hors cible. Les verres dits longuement vieillis peuvent encore dériver; pas de stationnarité physique certifiée.

Pour chaque acquisition, premier 40 % du calendrier de frames = préfixe, suffixe 60 % divisé en 8 blocs contigus. Déplacements inclus uniquement si même identifiant et toutes les frames entre départ/arrivée présentes, stride lag+1 à l'intérieur du segment (pas de partage d'extrémités). Paires de différentes particules et temps restent dépendantes; écarts-types interblocs descriptifs, aucun IC IID. Retards 1,2,4,8,16,32 frames. Boîtes de demi-largeur 0,06/0,1/0,2/0,4 µm. Garde r≥0,10 µm (2× précision nominale du moins bon axe, règle prudente non certifiante), r≤0,5 minimum écart-type axes et ≥20 retours. Un profil complet doit franchir les quatre grands lags. Bandes dyadiques aux bornes 4/8/16/32 fois la cadence réelle déclarée, approximation trapèze à deux points. q=0, 1/2, 1, 2. Sous hypothèses de diffusion Brownienne isotrope a=2 et D=3, q*=1/2 et rapport de bande = 2^(q+1−D/2). L'égalité à 1 est attendue asymptotiquement sous ces hypothèses, non prouvée par la seule géométrie.

Comparateurs : gaussien fini, variance par axe au premier lag du préfixe extrapolée linéairement; gaussien avec variance ∝ k^alpha calibré par pente MSD du préfixe aux grands retards; empirique même retard du préfixe, comparateur flexible coût différent. Évaluation sur suffixe du même groupe; aucun ajustement global DEV→HELD, pas de nouvelle cohorte indépendante. Écran descriptif de proximité à 1 et détails d'implémentation enregistrés avant analyse numérique dans `implementation_note.json`. Correction de sérialisation sans retouche statistique, voir note technique.

## Résultats
5/5 acquisitions éligibles à l'analyse de base, 6 384 650 lignes (1 933 148 DEV; 4 451 502 HELD), 25 824 ID sommés et 1 792 index de durée cumulés par acquisition. Ce ne sont pas 25 824 expériences indépendantes.

| Population | Cellules prévues | Cellules avec paires | ≥20 retours | Petite boîte seule | Les trois gardes | Profils longs complets qualifiés |
|---|---:|---:|---:|---:|---:|---:|
| DEV |48|44|44|10|4|0/8|
| HELD |72|64|64|0|0|0/12|

Le blocage n'est pas le nombre brut de particules ni les retours, mais l'absence de zone petite-boîte compatible avec résolution et durées. Le fractionnement en huit blocs ne permet pas les 32 frames dans toutes les acquisitions : quatre grands retards complets disponibles pour **1/2 DEV et 1/3 HELD seulement**; donc les métriques de bandes ou MAE longuement intégrée ci-dessous concernent un cas dans chaque population, et non trois confirmations HELD. Le JSON conserve les dénominateurs par métrique. Aucun profil principal confirmatoire. Aucun retuning du découpage.

Cas à demi-largeur 0,1 µm (comparer les autres demi-largeurs via JSON) :
| Mesure | DEV, un cas complet | HELD, un cas complet |
|---|---:|---:|
| MAE gaussien Brownien fini |.342788|.498912|
| MAE gaussien puissance alpha |.225522|.172447|
| MAE empirique même lag préfixe |.057168|.013742|
| Pente MSD suffixe |.294378|.154639|
| Pente retour suffixe |.160312|.057332|
| M(q=.5, bande 2)/M(bande 1) |2.6442|2.7322|
| M(q=.5, bande 3)/M(bande 2) |2.4195|2.6958|

Le q=0 donne un écart logarithmique à 1 plus faible que les autres q testés, mais aucun q ne passe une qualification de marginalité. La faible pente MSD et retour est compatible avec le caging décrit dans l'article; le test ne départage pas cause physique, largeur de boîte, sélection FOV et durée finie. Les particules qui quittent la fenêtre de suivi sont moins représentées aux longs lags, une source possible de biais de survie. Les mesures sont sur le même signal, pas un instrument indépendant.

**Leçon pour TLog :** la dimension spatiale mesurée de 3 n'impose pas a=2 dans un verre colloïdal. La relation de marginalité dépend du transport et de la manière de mesurer la densité de retour. Il faudra une mesure de transport indépendante, des répétitions à conditions identiques, des durées suffisantes et un intervalle r séparant résolution et écart-type, avant d'inférer D/a ou un seuil physique. Aucune modification du monolithe, aucune classification artificielle des 29 estimateurs.

Rejeu : `python fetch.py /chemin/data inventory.json` puis (avec l'inventaire officiel figé dans ce dossier) `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analyse.py /chemin/data resultats.json`. NumPy/SciPy. Manifestes et ZIP contiennent code, paramètres et agrégats uniquement.

Précision de vocabulaire : les trois fichiers de φ=.459/.517/.562 sont étiquetés *supercooled liquid; eventually crystallizes* dans le catalogue auteur. Nous reprenons cette classification documentaire, sans réexaminer l'état thermodynamique ni supposer que toutes les fenêtres possèdent le même régime. Le retour mesuré est strictement conditionné à l'ID restant observable dans le champ confocal et au segment de frames continu : la probabilité ainsi estimée peut différer de la probabilité de retour inconditionnelle, surtout quand les excursions longues sortent du champ. La marginalité repose au maximum sur un seul groupe HELD avec quatre longs lags, n'est pas un test inter-cohortes, et le cas ne franchit pas la garde.
