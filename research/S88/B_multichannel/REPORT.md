# S88-B — Microscopes multicanaux réels : acquisition simultanée nominale, chronologie, cible et contrôle

## Périmètre et provenance
La banque RPE1 de Leger et al. [arXiv:2502.02182](https://arxiv.org/abs/2502.02182) était la première candidate : vrais tracks complets, brightfield/H2B et référence FUCCI. Les deux API Zenodo 14987478/14987364 ont retourné HTTP403; la page publique 14987364 ne liste que modèles. LFCT (Zenodo 20186357) retourne aussi HTTP403, et Dryad [D1RP49](https://datadryad.org/dataset/doi:10.5068/D1RP49) exige connexion : pas de contournement. Le CTC [conditions officielles](https://celltrackingchallenge.net/datasets/) est accessible mais exige permission pour utilisation scientifique publique hors challenge; aucun résultat CTC ni copie de ses annotations n'entre dans cette campagne.

Alternative réellement acquise : **CALIPERS**, [BioImage Archive S-BIAD3686](https://doi.org/10.6019/S-BIAD3686), licence CC BY 4.0 confirmée par API officielle, publication [Nature Communications](https://doi.org/10.1038/s41467-026-76144-9), Di Sante et al. La configuration FUCCI multiplexée est expliquée dans [Bioimage analysis for multiplexed FUCCI acquisitions](https://pmc.ncbi.nlm.nih.gov/articles/PMC13079876/) : sources structurales et reporters fluorescents peuvent subir un chevauchement spectral; il ne s'agit pas d'instruments physiquement indépendants sans mesure de l'optique. Crédits aux auteurs et déposants du BioImage Archive. Les noms de canaux sont ceux des en-têtes ND2; leur identité exacte peut dépendre du panneau (structure/fonction). Les deux canaux 638 et 446 sont traités comme **reporters mesurés retenus**, pas comme étiquettes de phase de cellule validées, puisque les masques/tracks/labels RPE1 originaux n'ont pas été accessibles.

Gel DEV avant toute image de réserve : SHA-256 pré-HELD privé `df51628b5cff304e4b7a076f77c8b342c81fb3c24ab2adb84e23367753efec34`, relu à l'octet distant. 70 modèles Ridge multi-sorties sérialisés DEV, aucun refit HELD. Monolithe V3.3.0 candidat exact `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3` intact.

## Contrat explicite axe / flux / cible / contrôle
- **Axes :** ligne spatiale X de 128 pixels, bande centrale Y fixe de 256 lignes, grille 8×8 fixée par métadonnées et non par cible; temps T réel des trames ND2 (pas de normalisation sur durée totale). Les 12 premiers frames fournissent 4 repères passés t=7..10; K=1,2,4,8 fenêtres chronologiques en indices. Les tailles physiques de pixels et pas temporels diffèrent éventuellement entre acquisitions; comparaisons locales de coût, pas échelle universelle.
- **Flux :** canaux structure/fonction 546 et 477, nativement mesurés au même indice de trame; acquisition séquentielle des canaux matériellement possible, pas preuve de simultanéité physique exacte.
- **Cibles indépendantes du code de mesure :** intensités des reporters 638 et 446 sur ROI native 32×32 au repère et à la prochaine trame; log(1+moyenne ADC) par canal. Aucune image FUCCI ni intensité cible ne sert de prédicteur, de positionnement, de sélection ou de calibration de l'entrée. Les patchs ne sont pas des cellules segmentées ou suivies; mouvement ou fond restent dans la mesure. **Le résultat ne peut donc pas établir un stade de cycle cellulaire.**
- **Contrôles :** mono-canal, deux vrais canaux, duplicat, permutation jointe uniquement du passé (dernier repère conservé), médiane DEV. Aucun contrôle biologique interventionnel déclaré pour ces fichiers; ne pas appeler traitement/causalité la présence de plusieurs signaux. Budget deux scalaires (vrai instantané deux canaux même pixel vs deux temps du premier canal et copie), ou 128 scalaires répartis sur K frames et sur un/deux canaux. Le même nombre de scalaires n'est pas une équivalence de phototoxicité ou d'énergie d'imagerie.
- **F3 :** 29 champs spatiaux individuels sur K1 n64/128, statuts/contrats conservés localement; MaxLyapunov physiquement temporel exclu des prédicteurs sur x (non admissible). Les autres grandeurs décrivent le profil spatial, ni chaos ni D physique. K≤8 en temps est explicitement insuffisant pour batterie F3 min40. H4, H8 projection C2–C6 et groupes typés pondèrent le modèle sans moyenner des dimensions; C7 nuls/permutations et C8 observabilité restent transversaux. Représentation PCA95 de 1..10 retards spatiaux, pas dimension des cellules ni référence 4.

## Acquisition exacte bornée
HTTP Range du miroir officiel BIA. Pour chaque plage : réponse 206, Content-Range, longueur et taille totale vérifiés, ETag stable et SHA-256 local, comparaison de la manifestation à la relecture. Le format ND2 uncompressed uint16 entrelacé 4 canaux est contrôlé par bibliothèque nd2 0.12.1; 256 lignes contiguës par frame à offset déterminé par ImageDataSeq. Les pixels sont réellement acquis, pas interpolation ou génération; **pas de hash de fichier entier revendiqué**, puisque l'on ne récupère pas le fichier entier. Débit insuffisant pour frames entières; première frame0 DEV était arrivée en cache avant interruption, la sélection de bande est donc fondée sur le coût et les métadonnées avant toute lecture de valeur. Vérification indépendante de l'extraction de stripe contre décodage ND2 complet de frame0 DEV : 147 456 valeurs exactes. Toutes les coordonnées centrales sont aussi comparées à un décodage binaire int.from_bytes. Les plages, pixels et tableaux locaux ne seront pas propagés au dépôt.

## Critères et portée
Ridge alpha=10 fixé, médiane/IQR entrée DEV, cibles standardisées DEV séparément, coefficients multi-sorties pour chaque tâche/configuration. Test MAE log ADC et RMSE par reporter, agrégées **par acquisition**. Une porte descriptive exige les deux fichiers HELD admissibles (≥128 fenêtres chacun), gain MAE ≥0,05 log ADC ET ≥5% sur **les deux cibles dans les deux acquisitions**, et battre médiane DEV. Une acquisition DEV, deux fichiers HELD au maximum, pas preuve de réplicats biologiques indépendants; aucun bootstrap par patch ni p-value pseudo-répliquée. Les fenêtres d'une acquisition sont corrélées. Une porte franchie ne valide pas physique, causalité ni généralité; aucune adoption automatique.

### Limite préalable observée après ouverture de la réserve
Le premier fichier HELD Main2 Panel a a retourné au parseur nd2 0.12.1 une erreur explicite `NotImplementedError: unsupported loop_type=0` pendant lecture de la métadonnée d'expérience. Aucun pixel ni reporter de ce fichier n'a été décodé; la source reste NON_ESTIMABLE, pas d'interprétation biologique de cette erreur logicielle. Le protocole gelé n'a pas été modifié, aucun décodeur alternatif ni fichier de remplacement n'a été choisi, aucune communication extérieure effectuée. Le second fichier HELD2 Sup4 est soumis au même contrat. Même s'il est admissible, les portes demandant **les deux** acquisitions ne peuvent pas passer. Un calcul sur la seconde acquisition seule serait un transfert descriptif limité.

Le second fichier Sup4 a franchi le contrat technique : 61 frames, 4 canaux, image 2720×2720, uint16, 12 premières trames réellement acquises. Mais le metadata TimeLoop indique **5 secondes** entre frames, contre **30 minutes** en DEV (rapport 360). Pas de repère temporel physique commun; la prochaine trame cible n'a donc ni même horizon, ni même durée biologique, et le transfert est un test indiciel d'instrument volontairement stressé, non une prédiction physique commune. Le pixel DEV est 0,169617 µm, Sup4 0,06771 µm : une ligne de 128 pixels couvre environ 21,7 µm vs 8,67 µm, une ROI 32 pixels environ 5,43 µm vs 2,17 µm. Les comparaisons à budget scalaire égal restent appariées à l'intérieur d'une acquisition, mais l'observation spatiale transférée n'est pas calibrée à même échelle. Aucun ajustement de durée ou d'échelle après lecture des résultats.

## Bilan scientifique gelé
**0/24 portes franchies** : les 24 duels n'ont pas les deux acquisitions requises, même si 70 modèles gelés produisent chacun deux sorties pour le second fichier. Aucun résultat n'est requalifié après coup. Sup4 donne 256 fenêtres (64 tuiles ×4 repères, corrélées), pas 256 réplicats indépendants.

### MAE indicielle de Sup4 (descriptif uniquement)
Chaque cellule donne (reporter 638, reporter 446), unités log ADC. Ces deux quantités restent distinctes.

| Acquisition / modèle | Courant 638 | Courant 446 | Prochaine trame 638 | Prochaine trame 446 |
|---|---:|---:|---:|---:|
|B2/pair/simple|0.57953|1.58345|0.60874|1.60104|
|B2/one/simple|0.53959|1.40485|0.53654|1.42669|
|B2/dup/simple|0.55395|1.42818|0.55418|1.44981|
|1/one/simple|0.49946|1.39424|0.49790|1.45657|
|1/pair/simple|0.41392|1.51909|0.41972|1.61305|
|1/dup/simple|0.49857|1.40651|0.49622|1.45542|
|2/pair/simple|0.42116|1.47841|0.41568|1.56783|
|4/pair/simple|0.46204|1.46519|0.45807|1.57708|
|4/pair_shuffle/simple|0.46212|1.48507|0.48507|1.58470|
|4/one/simple|0.51446|1.43684|0.51247|1.50286|
|4/dup/simple|0.48286|1.39310|0.47555|1.45531|
|8/pair/simple|0.57201|1.47618|0.54578|1.57338|
|8/pair_shuffle/simple|0.51003|1.45260|0.48391|1.58353|
|1/pair/qualified|0.41398|1.53920|0.42118|1.64009|
|1/pair/H4|0.41074|1.53665|0.41710|1.63761|
|1/pair/H8_projection|0.41392|1.54452|0.42167|1.64275|
|1/pair/typed|0.40944|1.53723|0.41569|1.63794|
|Médiane DEV seule|0.63996|1.66586|0.64023|1.68804|

**Contradiction informative, sans traduction de régime :** au même budget 128 et instantané, deuxième canal réduit MAE du reporter 638 courant de 0,4995 à 0,4139, mais augmente celle du reporter 446 de 1,3942 à 1,5191. À l'indice futur, 0,4979→0,4197 et 1,4566→1,6131. La complémentarité dépend de la cible. L'instantané budget2 paire se dégrade par rapport aux deux instants mono pour les deux cibles. K4 chronologique vs permutation jointe (dernier repère conservé) donne gains courants très faibles (0,4620 vs 0,4621; 1,4652 vs 1,4851) et futurs modestes (0,4581 vs 0,4851; 1,5771 vs 1,5847). Ces différences locales ne sont ni significativité inferentielle ni causalité biologique. Les descripteurs F3 et familles H8/H4/typées n'améliorent pas simultanément les deux reporters sur cette acquisition. La médiane DEV est un contrôle de prévalence/centre de distribution, pas un étalon physique.

### Contrats numériques
Vues enregistrées des 29 champs sur Sup4 : {'AVAILABLE_CATEGORY': 1280, 'AVAILABLE_POINT': 33199, 'NON_ESTIMABLE': 2641}. Les copies du duplicat ne sont pas de nouvelles acquisitions: 3 batteries spatiales calculées par fenêtre (768), 5 batteries logiquement présentes avec copies (1280). Le MaxLyapunov temporel n'est pas un observable physique sur le profil spatial et sa valeur numérique est exclue du modèle. Aucun calcul de batterie temporelle K≤8, et aucun estimateur sur budget2.
La PCA95 de retards est un nombre de composantes de la représentation x. Histos agrégés : m4 {'1': 1, '2': 11, '3': 12, '4': 232}; m8 {'2': 2, '3': 8, '4': 2, '5': 4, '6': 11, '7': 43, '8': 186}; m10 {'10': 148, '3': 7, '4': 3, '5': 2, '6': 3, '7': 8, '8': 14, '9': 71}. Cette mesure change avec le choix du plongement, pas un D physique ni une référence 4.

## Intégrité
DEV 15 plages /123 105 280 octets, HELD non estimable 2 plages /1 105 920 octets de métadonnées, HELD2 16 plages /70 529 024 octets; total 33 SHA-256 de plages et 194 740 224 octets relus. Plages reçues et ETag stables, pas de prétendue vérification des fichiers entiers. 3072+3072 contrôles directs d'entiers et 147456 valeurs indépendamment décodées dans la trame complète DEV, conformes. Décodeur rejeté Main2 sans substitut ni pixel.

## Rejeu et publication
Rejeu des 70 modèles depuis champs extraits contrôlés et résultats agrégés avec les coefficients gelés : coefficients et agrégats strictement identiques à l'octet (2/2 fichiers). Cela ne signifie pas une nouvelle acquisition ou un second calcul exhaustif de toutes les batteries raw. Les 24 trames partielles effectivement acquises, les pixels individuels, les tableaux bruts et dérivés individuels restent **locaux**, ainsi que toutes les mesures de patch. Le dépôt public peut contenir seulement ces scores agrégés, code, manifeste de plages sans octets et attribution CC BY; la sauvegarde privée ne contient en plus que coefficients et gel agrégé, aucun extrait pixel/CSV ou mesure humaine individuelle. Les résultats permettent de privilégier une métrologie nominalement commune entre acquisitions et une cible indépendante qualifiée; ne pas extrapoler aux régimes C1–C8, à la phase cellulaire, à la référence 4 ou à une prédiction temporelle universelle.
