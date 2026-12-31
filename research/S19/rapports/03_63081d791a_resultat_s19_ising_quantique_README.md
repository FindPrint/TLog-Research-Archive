# S19 — Observabilité quantique Ising, mesures à budget égal

## Banc synthétique indépendant
Protocole protocol.json pré-spécifié. TFIM ouvert H=−ΣJ ZZ−gΣX−h Z_j avec perturbation longitudinale localisée. 240 états fondamentaux par diagonalisation exacte creuse, 60/size L6,8 DEV, L10,12 HELD, J/g/h et position perturbée différents; plages HELD élargies. Vérités physiques h, côté de site, premier gap complet (non sectorisé), entropie demi-chaîne. Résidu max 3.114e−12. Pas étiquette universelle de phase. 80 systèmes DEV fit et 40 validation pour choisir canal, puis refit tout DEV 120 et 120 HELD. Pas recalibration held.

Mesures simulent vrais échantillons Born mono-site sur même état, non shots conjoints. Première mesure Z central gauche 1024 bits, seconde 1024 bits à canal choisi X/Z, site parmi quatre positions relatives, redondance même Z indépendante, random canal non redondant avec identifiant. U et V indépendants; variantes appariées utilisent mêmes uniformes pour réduire variance des comparaisons, sans prétention de mesure simultanée de bases incompatibles. Ridge degré2 alpha1 identique; choix canal par validation DEV et fixé avant HELD. Baseline first-only 1024 est descriptive hors budget, autres politiques 2048 bits.

| cible | canal DEV choisi | perte HELD redondant | complément ciblé | random |
|---|---|---:|---:|---:|
| h signé MAE | X central gauche | .25308 | .20120 | .21837 |
| côté erreur classification | Z quartile droit | .55000 | .04167 | .48333 |
| gap MAE | X central gauche | .19772 | .13175 | .20053 |
| entropie MAE | X central gauche | .04220 | .02397 | .04093 |

Gains appariés vs redondance IC bootstrap conditionnel aux systèmes (2000 rééchantillonnages stratifiés L): h [.02993,.07295], côté [.41667,.60833], gap [.04372,.08971], entropie [.01437,.02228]. Pas extrapolation vers appareils réels, pas seuil Tlog ni preuve universelle. Le random possède un identifiant de canal (modèle légèrement plus flexible), donc le gain ciblé ne provient pas d'omettre cette info au random.

Ablation inverse post-résultat déclarée dans reverse_ablation_protocol.txt: garder le même canal DEV choisi, comparer 1024 canal seul, 2048 répétés canal choisi ou 1024 Z +1024 choisi. Perte 2048 répétition choisi vs complément: h .46989/.20120, côté .30000/.04167, gap .13938/.13175, entropie .03772/.02397. La paire complémentaire bat ici le meilleur canal choisi répété seul; résultat conditionnel à la tâche et modèle, non règle générale.

## Pipeline natif indépendant
Sweep g uniforme .6–1.6, 81 points L6/L10, h=.35, J=1; huit flux synchrones X/Z quatre positions, même état à chaque g. g est réglage physique, non temps, aucune causalité par tri du contrôle. 112/112 orientations natives global maxsep (56/size), profils conservés, 16 batteries 29 champs (28 numériques + catégorie), 427/448 numériques disponibles, 64/64 diagnostics descriptifs le long de g, 16 voie1; C4 dimension spectrale indisponible partout, pas zéro. 427 suppressions natives de champs avec recalcul exact de l'agrégation _anchor_from_battery (pas recalcul estimations géométriques). Deux voie2 XcenterL L6/L10, B=3/3/3, stress désactivé, verdicts indéterminés; pas IC ni falsification robuste. Tlog V1 négatif de ~−13 à−9.73, pas verdict physique. Le code natif provient du préfixe exact du monolithe parent gelé jusqu'au bloc payload, aucune modification. Les scans et le modèle Ridge sont deux analyses distinctes; aucun ajout de profil natif n'est revendiqué pour la prédiction.

## Données quantiques réelles nouvelles dans nos analyses
Jerbi et al., Power and limitations of learning quantum dynamics incoherently, Phys. Rev. Research 8,023141 (2026), https://doi.org/10.1103/s5xy-lk91 , https://arxiv.org/abs/2303.12834. Article décrit implémentation 16 qubits sur ibmq_kolkata. Jeu PennyLane d'états évolués et shadows, documentation https://pennylane.ai/demos/tutorial_learning_dynamics_incoherently . Source HDF5 https://datasets.cloud.pennylane.ai/datasets/h5/other/LearningDynamicsIncoherently/LearningDynamicsIncoherently_LearningDynamicsIncoherently.h5 téléchargée, 145806890 octets, SHA256 d91ded4f0b962db9a9343113b2216759e2a4df4ca8bbdc300aa08e53b37ef154. Deux préparations/états, chacun 280500×16 matrices alignées shadow_bases codes0/1/2 et shadow_meas bits0/1. Recettes PennyLane 0=X,1=Y,2=Z. Même ligne = appariement des 16 résultats et recettes. Pas de job IDs/runs individuels, pas d'indépendance temporelle présumée. HDF5 lu en mode r, seulement matrices numériques et métadonnées H (pas chargement d'objets tiers). Licence dépôt/logiciel Apache2 mais licence spécifique payload données non certifiée; **pas de redistribution HDF5**, uniquement agrégats, indices, référence SHA, scripts et résultats dérivés. Pas de nouvelle acquisition effectuée par nous.

### Tâche réelle primaire: observation supplémentaire et transfert hors état
Shadow_protocol.json fixé avant scores. Cible bit site15 conditionné recette2, baseline site7 (bit + recette), extra candidat parmi 14 autres sites (bit + recette). Même tir expérimental aligné, 2 bits observés pour politiques extra, baseline1. Redondance empirique MI(train) site8; proximité géométrique site6; random fixe moyenne des 14 sites (pas duplication du même bit ni répétition indépendante inventée). Jeffreys .5 conditionnel 36 catégories; 4096 train état0, 4096 dev choix, 4096 within état0 (non nouveau run), 4096 held état1. Partitions sans remplacement dans état, identifiants lignes conservés. Pas ajustement held ni prédiction de h latent.

| split | ciblé site5 | redondant site8 | proche site6 | random | baseline1bit |
|---|---:|---:|---:|---:|---:|
| DEV |.32490|.32769|.32771|.32752|.32435|
| within état0 |.32990|.33056|.32775|.33133|.32842|
| HELD état1 |2.03035|1.97868|1.88049|1.97270|2.00446|

NLL nats/tir. Pas gain primaire même within contre baseline; ciblé pire hors état. Prévalence cible .09424 train, .09863 DEV, .09985 within, .79517 HELD: décalage de distribution massif, ne pas l'attribuer à une cause unique. Prédiction bit d'une seule base, ni observabilité de l'état complet ni entanglement.

### Complément réel énergie, post-résultat distinct
energy_protocol.json déclaré après résultat négatif primaire, avant calcul. Vérité de référence = énergie empirique du même output state évaluée sur 50000 autres shadow rows, pas état ground ni exact thermodynamique. H fourni contient 15 ZZ adjacents coefficient1 et 16 X coefficients donnés. Références énergie état0 +.89088 ±SE blocs .05224, état1 −.58924 ±.05542. 24 DEV+24 within blocs état0, 48 HELD état1, 4096 rows disjoints/bloc, hors mêmes lignes primaire; pas indépendance inter-run. Baseline8 ZZ alternés ×64 produits (1024 bits), extra1024 bits: redondance mêmes 8 ZZ, Xall 16 X×64, ZZremaining 7 ZZ+1 répété, 10 politiques random fixes à budget exact. Appariement même baseline et même pool de lignes, chaque policy utilise des rows distinctes sans réutilisation, sélection par recette compatible. **2048 bits retenus** par policy, non coût d'exécution hardware réel (shadow déjà mesuré sur tous qubits et autres recettes rejetées). Terme non observé fixé à zéro, biais explicite. Choix DEV entre Xall et ZZremaining : Xall. Référence indépendante par état, utilisée seulement évaluation, aucun choix sur état1.

| split | Xall ciblé | redondance | ZZremaining | random moyenne |
|---|---:|---:|---:|---:|
| DEV |.33257|.53997|.53270|.54210|
| within état0 |.30803|.48786|.50729|.57316|
| HELD état1 |.39614|.18770|.40944|.80548|

MAE énergie empirique. Complémentarité X utile localement contre redondance, mais redondance seule meilleure hors état. Diagnostic énergie des termes omis: état0 redondance +.54189 vs Xall +.16711; état1 redondance +.08503 vs Xall +.31283. Le changement de contributions manquantes et leurs annulations explique une partie du changement de classement; plus de canaux ne garantit pas plus petite erreur d'un résumé scalaire. Ni nouveau détecteur, ni inférence d'interaction physique directe. Les blocs sont conditionnels aux deux acquisitions/préparations seulement.

Vues spatiales réelles de moyenne par fil (16 positions, trois recettes, deux états): 6 tentatives natives insuffisantes min20/40, 0 champ disponible, quatre diagnostics non exécutés, pas de padding ni pseudo-chronologie des index tirs.

## Reproductibilité
Python3.12, NumPy/SciPy/sklearn, h5py3.16.0 installé pour HDF5, BLAS monofil. Depuis S19/ising_quantique avec ../frozen.py exact (frozen.sha256), scripts simulate.py, models.py, native.py, reverse_ablation.py, audit.py. Pour corpus réel récupérer l'URL HDF5 épinglée ci-dessus, vérifier SHA, exécuter real.py, real_native.py, energy.py, energy_bias_audit.py. Les données simulées et agrégats expérimentaux inclus; HDF5 non dupliqué. Les lignes sources exactes primaire et références énergie SHA indices reproductibles par seed. Les énergies stockées donnent comptes de termes retenus par bloc/politique et budget; audit vérifie 1248 policies et toutes pertes comptées. Audit PASS 240 états, 112 orientations, 427 ablations, 40 pertes held recalculées et 42 scores réels depuis tables. Rejeu complet en cours puis état final ci-dessous.

État final: 10/10 artefacts principaux recalculés intégralement et SHA-256 identiques, incluant simulation physique brute, mesures simulées, prédictions, native complet et axes, HDF5 real agrégats, énergie et garde real_native (replay_check.log). Les deux diagnostics supplémentaires reverse_ablation et energy_bias_audit recalculés SHA-identiques. Aucune modification du fichier gelé. Manifest explicite de fichiers à intégrer, **exclut shadow.h5 et headers bruts**, source URL et hash regenerable.sha256, données synthétiques et comptes expérimentaux dérivés inclus. Pas de nouvelle expérience collectée ni nouveau résultat de phase.
