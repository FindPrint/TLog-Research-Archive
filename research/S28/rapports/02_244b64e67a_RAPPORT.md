# S28 — Support contractuel par estimateur et comparaison multicapteur à budget égal
Moteur V2.5.3 gelé SHA fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2; aucune modification. 24 groupes développement (quatre familles), 36 groupes réservés (six autres familles), six graines par famille. Modèles continus synthétiques, ODE, SDE ou processus filtrés, vérité d'intervention instrumentale imposée et non régime physique/chaos. 120 cas (60 paires sans/avec défaut) issus de 60 unités; aucune indépendance inventée entre capteurs, vues, estimations ou les deux variantes d'un latent. Même quantité acquise : 513 mesures par capteur A et B. A pas .10; B dense-court pas .05, sparse-long pas .20, ou irrégulier (même 513, même nominal durée, ancres paires conservées et jitter ±.025 sur points impairs). Les coordonnées d'intersection sont prises réellement, 257 à pas régulier, sans interpolation. Aucun rééchantillonnage de la série irrégulière n'est présenté comme temps physique pour la batterie brute : elle est une séquence ordinale descriptive. Count-control choisit 257 points sur chaque acquisition entière, sans aligner; coïncidence structurelle avec intersection dans le cas irrégulier, comptée explicitement. 
   
À n brut fixé, cadence et durée restent liées pour dense/sparse (pas de factorisation causale universelle). A dans dense-court et B dans sparse-long conservent leur cadence en passant à common mais réduisent durée/points; A dans sparse-long et B dans dense-court conservent durée mais réduisent fréquence/points. L'irrégulier conserve durée/n à acquisition entière mais change grille. Comparaisons par capteur/scénario dans paired_support_*; moins de points n'est pas confondu avec appariement exact. Les conditions de mesure sont identiques entre les deux labels d'un groupe (gain, dérive modérée, bruit, quantification, grille), défaut dev gain-step/soft-clip; held offset local/hard-clip différent. L'écart entre méthodes n'est pas une preuve de mécanisme physique; un changement de support/mask peut être un signal instrumentaire utile mais pas une causalité.
 
## Contrat associé aux 29 champs
Tous champs calculés nativement, y compris NA et catégories, plus ancres. Résolution numérique déclarée identique par groupe pour les deux capteurs; cela ne garantit pas la même résolution en unité latente après gain inconnu. Les supports metadata contiennent n entrée, empreinte de coordonnées, régularité, résolution, et n_eff indépendant NULL. Pas d'invention de n effectif. Les signatures de géométrie connues incluent:
- Input entier Katz/Sevcik/Fisher/LZ; Higuchi échelles effectivement positives; Petrosian indices différences non nulles (empreinte); Box échelles; permutation templates; DFA et Hurst via échelles/blocs calculables; RS indices des blocs admissibles; SampleEn préfixe cap400 et tailles des templates.
- VisibilityGraph sélection des indices à cap220; InformationD1 paramètres AMI/embedding et échelles retenues; PCAIntrinsic95 embedding complet. Même géométrie n'implique pas égalité des valeurs/erreurs ni indépendance.
- Spectre bins véritablement sélectionnés par conditions natives (nombre de points vérifié contre spectral_beta_detail). Disponibilité SpectralDimension seulement pour domaine spectral natif β/R², ne pas dire C4 PASS; porte complète non exécutée. 
- CorrelationD2, TwoNN, LevinaBickel, LocalPCA, GraphDimension, MFA, MaxLyapunov et multifractal α/fmax : voisinages/membres/retention/plateaux pas totalement vérifiés, donc UNKNOWN strict malgré géométrie d'entrée/embedding connue où applicable. Nombre de lignes embedding, caps, m/tau conservés, ne pas les assimiler au n indépendant. La stricte comparabilité masque également valeur absente d'un capteur. 
   
Toutes représentations utilisent mêmes observations acquises; simple référence = corrélations et résidus affine sur coordonnées effectivement communes, stats robustes/multisegments dans les deux directions, aucun latent ni label comme entrée. Deux scans natifs orientés A contrôle→B cible et inverse sur valeurs, pas ordre chronologique/causalité. Raw/count/common = simple + 29 paires d'estimateurs de représentation; common_mask = mêmes valeurs + indicateurs contrat; strict = même masque mais valeurs des paires non comparables exclus du modèle; mask_only = simple + indicateurs sans estimations. Standardisation robuste/NA et catégorie dev uniquement, ridge λ=.3, seuil .5 fixé, risque à moitié de couverture rétrospectif. 

## dev : disponibilité comparabilité strict
| Champ | Sans défaut : matched/diff/unknown/comparable | Défaut : idem |
|---|---|---|
|BoxCounting|24/0/0/24|24/0/0/24|
|CorrelationD2|0/0/24/0|0/0/24/0|
|DFA_Dim|24/0/0/24|24/0/0/24|
|FisherInfo|24/0/0/24|24/0/0/24|
|GraphDimension|0/0/24/0|0/0/24/0|
|Higuchi|24/0/0/24|24/0/0/24|
|Hurst|24/0/0/24|24/0/0/24|
|HurstRS_Raw|24/0/0/24|24/0/0/24|
|InformationD1|5/19/0/5|8/16/0/8|
|Katz|24/0/0/24|24/0/0/24|
|LZ76_Witness|24/0/0/24|24/0/0/24|
|LevinaBickel|0/0/24/0|0/0/24/0|
|LocalPCA|0/0/24/0|0/0/24/0|
|MFA_Dim|0/0/24/0|0/0/24/0|
|MaxLyapunov|0/0/24/0|0/0/24/0|
|MultifractalDeltaAlpha|0/0/24/0|0/0/24/0|
|PCAIntrinsic95|5/19/0/5|8/16/0/8|
|PermutationEntropy|24/0/0/24|24/0/0/24|
|Petrosian|0/24/0/0|0/24/0/0|
|SampleEn|24/0/0/24|24/0/0/24|
|Sevcik|24/0/0/24|24/0/0/24|
|SingularityFmax|0/0/24/0|0/0/24/0|
|SpectralBeta|19/5/0/19|19/5/0/19|
|SpectralDimension|19/5/0/5|19/5/0/5|
|SpectralDimensionBruteInfo|19/5/0/19|19/5/0/19|
|SpectralR2|19/5/0/19|19/5/0/19|
|SpectralRegime|19/5/0/19|19/5/0/19|
|TwoNN|0/0/24/0|0/0/24/0|
|VisibilityGraph|24/0/0/24|24/0/0/24|

## dev : résultats à seuil fixé et même budget
| Modèle | NLL | Brier | Erreurs | FP | TP | Moitié erreurs/retenus | Paires rang correct |
|---|---:|---:|---:|---:|---:|---:|---:|
|common|0.473166|0.147123|5|2|21|0/24|20|
|common_mask|0.468698|0.144964|5|2|21|0/24|20|
|count|0.492887|0.156247|6|2|20|0/24|23|
|mask_only|0.600129|0.206355|15|5|14|4/24|18|
|raw|0.434240|0.130341|4|0|20|0/24|24|
|simple|0.606895|0.209634|15|5|14|5/24|19|
|simple_axes|0.534467|0.175356|10|3|17|3/24|19|
|strict|0.515947|0.166787|7|2|19|1/24|20|

Contrastes primaires : {"common__raw": {"CI95": [0.007829714467325371, 0.07258771899727659], "Holm": 0.029777886258237733, "delta": 0.03892689346835514, "gate": false, "p_random_sign": 0.029777886258237733}, "strict__common": {"CI95": [0.023754172554393573, 0.06563612710211647], "Holm": 0.000732243104710764, "delta": 0.042780768162733164, "gate": false, "p_random_sign": 0.000244081034903588}, "strict__common_mask": {"CI95": [0.030353482009937188, 0.06633537205982837], "Holm": 0.000732243104710764, "delta": 0.047249303180118274, "gate": false, "p_random_sign": 0.000244081034903588}}

Contrastes secondaires : {"common__count": {"CI95": [-0.03561040050140217, -0.0041476017824587565], "delta": -0.01972044141440163, "gate": false, "p_random_sign": 0.022699536246033682}, "common__simple": {"CI95": [-0.16113878632803902, -0.10369980369423241], "delta": -0.13372874090819878, "gate": true, "p_random_sign": 0.000244081034903588}, "common_mask__common": {"CI95": [-0.012891483301080173, 0.0037485302803844972], "delta": -0.0044685350173851125, "gate": false, "p_random_sign": 0.3212106419331218}, "count__raw": {"CI95": [0.0270961730286023, 0.09142678627306713], "delta": 0.05864733488275677, "gate": false, "p_random_sign": 0.001464486209421528}, "mask_only__simple": {"CI95": [-0.02012349609157795, 0.006232010476324402], "delta": -0.006766452068030651, "gate": false, "p_random_sign": 0.3475713937027093}, "raw__simple": {"CI95": [-0.1991776506817646, -0.1481186476508993], "delta": -0.17265563437655387, "gate": true, "p_random_sign": 0.000244081034903588}, "simple_axes__simple": {"CI95": [-0.10730889161028428, -0.036504655725970205], "delta": -0.07242779665028577, "gate": true, "p_random_sign": 0.000732243104710764}, "strict__simple": {"CI95": [-0.11408751258501054, -0.06589962844097964], "delta": -0.09094797274546562, "gate": true, "p_random_sign": 0.000244081034903588}}
## held : disponibilité comparabilité strict
| Champ | Sans défaut : matched/diff/unknown/comparable | Défaut : idem |
|---|---|---|
|BoxCounting|36/0/0/36|36/0/0/36|
|CorrelationD2|0/0/36/0|0/0/36/0|
|DFA_Dim|36/0/0/36|36/0/0/36|
|FisherInfo|36/0/0/36|36/0/0/36|
|GraphDimension|0/0/36/0|0/0/36/0|
|Higuchi|36/0/0/36|36/0/0/36|
|Hurst|36/0/0/36|36/0/0/36|
|HurstRS_Raw|36/0/0/36|28/8/0/28|
|InformationD1|8/28/0/8|7/29/0/7|
|Katz|36/0/0/36|36/0/0/36|
|LZ76_Witness|36/0/0/36|36/0/0/36|
|LevinaBickel|0/0/36/0|0/0/36/0|
|LocalPCA|0/0/36/0|0/0/36/0|
|MFA_Dim|0/0/36/0|0/0/36/0|
|MaxLyapunov|0/0/36/0|0/0/36/0|
|MultifractalDeltaAlpha|0/0/36/0|0/0/36/0|
|PCAIntrinsic95|8/28/0/8|7/29/0/7|
|PermutationEntropy|36/0/0/36|36/0/0/36|
|Petrosian|0/36/0/0|0/36/0/0|
|SampleEn|36/0/0/36|36/0/0/36|
|Sevcik|36/0/0/36|36/0/0/36|
|SingularityFmax|0/0/36/0|0/0/36/0|
|SpectralBeta|31/5/0/31|31/5/0/31|
|SpectralDimension|31/5/0/15|31/5/0/16|
|SpectralDimensionBruteInfo|31/5/0/31|31/5/0/31|
|SpectralR2|31/5/0/31|31/5/0/31|
|SpectralRegime|31/5/0/31|31/5/0/31|
|TwoNN|0/0/36/0|0/0/36/0|
|VisibilityGraph|36/0/0/36|36/0/0/36|

## held : résultats à seuil fixé et même budget
| Modèle | NLL | Brier | Erreurs | FP | TP | Moitié erreurs/retenus | Paires rang correct |
|---|---:|---:|---:|---:|---:|---:|---:|
|common|0.600825|0.188043|21|1|16|6/36|33|
|common_mask|0.608390|0.188732|20|1|17|6/36|34|
|count|0.763523|0.240552|23|2|15|11/36|33|
|mask_only|0.672791|0.225606|20|3|19|12/36|31|
|raw|0.541470|0.179114|18|1|19|7/36|35|
|simple|0.663425|0.223507|20|4|20|12/36|29|
|simple_axes|0.575249|0.191148|19|2|19|9/36|35|
|strict|0.593963|0.184079|19|1|18|6/36|34|

Contrastes primaires : {"common__raw": {"CI95": [-0.015877746583844547, 0.1653118111425628], "Holm": 0.697827678789358, "delta": 0.05935451727884508, "gate": false, "p_random_sign": 0.23260922626311936}, "strict__common": {"CI95": [-0.04522832528372642, 0.024657520186664464], "Holm": 0.9519160361239931, "delta": -0.00686179362803499, "gate": false, "p_random_sign": 0.7146692701977057}, "strict__common_mask": {"CI95": [-0.05514924092672988, 0.02103445157032622], "Holm": 0.9519160361239931, "delta": -0.014427170153049396, "gate": false, "p_random_sign": 0.47595801806199656}}

Contrastes secondaires : {"common__count": {"CI95": [-0.31708317439421047, -0.015021791068614503], "delta": -0.16269815796656067, "gate": true, "p_random_sign": 0.03636807420063461}, "common__simple": {"CI95": [-0.17362690348002627, 0.0610734947348115], "delta": -0.06260049519209793, "gate": false, "p_random_sign": 0.3143763729558213}, "common_mask__common": {"CI95": [-0.004513762538365523, 0.021603923486040087], "delta": 0.007565376525014404, "gate": false, "p_random_sign": 0.31193556260678545}, "count__raw": {"CI95": [0.1187403205919607, 0.3463583812245143], "delta": 0.22205267524540578, "gate": false, "p_random_sign": 0.000732243104710764}, "mask_only__simple": {"CI95": [-0.004535878537374816, 0.024729196619064232], "delta": 0.009365504786261107, "gate": false, "p_random_sign": 0.260678545277032}, "raw__simple": {"CI95": [-0.20675832112237957, -0.039118552466390205], "delta": -0.12195501247094304, "gate": true, "p_random_sign": 0.005857944837686112}, "simple_axes__simple": {"CI95": [-0.15816895651888313, -0.03228293470124505], "delta": -0.0881766823544361, "gate": true, "p_random_sign": 0.001464486209421528}, "strict__simple": {"CI95": [-0.17031806344290296, 0.041791957713206616], "delta": -0.0694622888201329, "gate": false, "p_random_sign": 0.23724676592628752}}

## Ablations et conclusion
Les 15 ensembles non vides de classes, 29 ajouts, 29 retraits sont calculés sur common et strict, plus C4 témoin sans dimension physique et C4 spectral seul, et C123+ chaque. Ensemble vide = simple; modèles stricts restreints aux masques des champs sélectionnés pour éviter un raccourci par masque d'un champ retiré. Aucun tri post-test des modèles. Les contrastes add/drop et classes sont exploratoires multiples, pas une adoption. Les trois primaires sont fixés avant held (common−raw, strict−common, strict−common+mask), gain minimum NLL .02 et IC95 apparié groupe borne supérieure<0; randomisation signée et Holm3 également rapportées. Les erreurs, risques, comparaisons par grille/famille/défaut, scores et disponibilité de toutes les variantes dans result.json. La stricte qualification peut réduire quantité d'information; aucune promesse de meilleure prédiction a priori. Ne pas assimiler différences de mesures à stabilité ou attracteur, ni qualification à vérité. 
   
## Reproductibilité et audit
Brutes synthétiques, clocks, mesures et SHA; métadonnées individuelles du support; contrôles d'intersections, masques, résidus simples, scans orientés et 29 slots. Diagnostics quatre tests natifs sur représentant i0 de chaque famille/chaque mesure, distincts des modèles. Rejeu python replay.py ../../S26/architecture/TLog_V2_5_3_Pipeline_Universel.py 2 [--full] (i0 par défaut); extent effectivement exécutée dans replay.log. Pack raw_latent_observations.npz sans doublons de représentations; toutes vues reconstructibles et SHA de 60 checkpoints. Pas de modification moteur ou adoption. 

## Verdict réservé chiffré et limites d'identifiabilité
- Les trois portes principales échouent. NLL moyen simple .663425; raw29 .541470 (18 erreurs/72, FP1, TP19/36), count257 .763523 (23), common257 exact .600825 (21), common+indicateurs .608390 (20), strict .593963 (19), mask-only .672791 (20), simple+deux axes orientés .575249 (19). À moitié de couverture : 12,7,11,6,6,6,12,9 erreurs respectivement. Ces chiffres sont internes au banc synthétique, pas une performance d'un détecteur de fiabilité universel.
- Common vs raw : ΔNLL +.059355 (IC95[-.01588,.16531]); strict vs common −.006862 (IC[-.04523,.02466]); strict vs common+mask −.014427 (IC[-.05515,.02103]). Aucune ne satisfait le gain préfixé .02 et l'intervalle. Holm3 non significatifs. L'exclusion des paires à support inconnu/différent ne démontre pas une valeur supplémentaire, malgré une qualification interprétable.
- Comparaison secondaire au **même n257** : common−count −.162698 (IC[-.31708,-.01502], p sign-random=.03637), ce qui suggère une utilité de l'appariement exact plutôt que la seule réduction du nombre de mesures. Elle n'est pas un contraste primaire corrigé pour multiplicité; raw513 reste numériquement meilleur. Count−raw +.222053. Raw−simple −.121955 (IC[-.20676,-.03912]); simple+axes−simple −.088177 (IC[-.15817,-.03228]), secondaires; aucune causalité d'un axe de valeurs. Mask-only−simple +.009366, IC traverse zéro, aucun raccourci de manque démontré. Common-mask−common +.007565 aussi incertain.
- Strict qualifie en moyenne16.31/29 enregistrements sans défaut,16.06 avec défaut; Petrosian0/72 malgré même n/coordonnées/résolution (signes non nuls retenus différents), D1/PCA15/72 (AMI/embedding), bins spectraux62/72, dimension spectrale31/72, RS36/36 sans défaut et28/36 avec défaut. Fixed-input/contiguous SampleEn/Visibility36/36 chaque label. Les9 champs à soutien effectif inconnu restent exclus, sans prétendre qu'ils sont intrinsèquement mauvais. Une qualification strictement géométrique n'est pas une estimation d'indépendance ni d'incertitude.
- C4 témoin seul common (avec simple) .585560, spectral physique seul .661167; les variantes C123+ chacun et strict correspondantes sont conservées, pas une sélection post-test. 14/154 ablations franchissent le seuil numérique descriptif, aucune correction multiple ni adoption. 
- Audit post-collection de visibilité de l'intervention uniquement (observability.json, non utilisé dans les modèles) : 4/4 paires dev sparse-long/gain-step ont exactement les mêmes mesures B sur le support commun, car tout changement est hors intersection; labels conservés, aucune distinction possible sur ce sous-support. En held, 36/36 interventions modifient effectivement B brut et au moins un point commun, toutefois sparse-long/local-offset médiane 77 points modifiés communs vs179 bruts (90 count-control). Count/common coïncident structurellement pour l'irrégulier (16 cas dev et24 held, deux labels), leurs modèles peuvent différer par apprentissage sur autres grilles. Appariement exact peut enlever une information pertinente située hors intersection, et une comparaison à même nombre de points ne garantit pas même visibilité. Ce constat limite l'interprétation des performances common. 
- La résolution numérique commune n'est pas identique à une calibration en unité physique latente; aucun n_eff indépendant n'a été inventé. Contrôle exact-copy : 20 signatures de géométrie matched,9 unknown, même valeur n'est pas une preuve de sélection interne identique; coordonnées décalées refusées. Trous, séries courtes et constantes donnent 29 NA côté batterie.
- Référence contractuelle documentaire : registre S27/support_contract/registry.json vérifié, empreinte dans prior_registry.sha256; nouvelle géométrie tracée au niveau des observations sans modifier le code natif. 

## Rejeu effectivement terminé
60/60 groupes et 540/540 batteries (15 660 slots) audités structurellement, 3 480 masques reproduits, 240/240 axes natifs orientés et résidus simples recalculés exactement, 360 tableaux bruts sauvegardés et comparés, 60 checkpoints reconstruits byte-identiques. Recalcul natif complet sélectionné i=0 de chaque famille : 10/10 exacts, soit90 batteries et leurs métadonnées de support, 40 orientations, et la totalité des90 batteries de quatre diagnostics prévus (360 sorties, exactement rejouées). Les 50 autres groupes n'ont pas subi un deuxième recalcul natif complet; --full disponible. Ajustements développement, scores, NLL/IC/contrastes et agrégats régénérés byte-identiques. PREHELD 14/14 intact, paramètres/fit figés, pas de réajustement après lecture held. 
