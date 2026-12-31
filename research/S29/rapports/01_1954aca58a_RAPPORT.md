# S29 — Information commune, privée et fusion à budget d'acquisition fixe
Moteur V2.5.4 gelé SHA 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67, sans modification. 27 groupes dev (3 familles) et36 réserve (4 autres familles), neuf configurations mode×localisation par famille. Chaque groupe a deux observations appariées sans/avec perturbation latente, même bruit/gain/résolution/artéfact, une seule unité indépendante. Étiquettes de générateur, non réalité physique/chaos; ODE et Euler SDE synthétiques. Pas de prétention de découverte d'un régime physique. 
   
**Budget exact :** 256 points A+256 B, 512 mesures acquises, 128 points et mêmes horodatages communs par capteur; A-private128 avant, B-private128 après, sans intersection privée. Common-only et private-only/mixed_half utilisent exactement256 mesures, tandis que combined et naive utilisent512 identiques. Common-private ne demande aucune observation supplémentaire; différence de représentation/complexité de features assumée, comparaison à budget égal et non égal nombre de features. Les paires communes sont alignées par coordonnées réelles, jamais interpolation, et les parties privées disjointes ne sont pas associées par position de ligne. Native battery sur ordre original (temps irrégulier/lacuna = index descriptif, pas une chronologie régulière). Axes temps physique→signal et inverse par panneau, A→B et inverse seulement sur support commun synchronisé; aucune implication de causalité. Les modèles connaissent la configuration complémentaire vs duplicative, cadence/durée/gaps/résolution déclarées, jamais l'événement, composante, nuisance partagée ni son emplacement.
   
Duplicate observe q1 deux fois avec bruits indépendants; complementary A=q1,B=q2; common-mode observe q1 deux fois mais artéfact commun indépendant du vrai événement. L'événement compact n'affecte que q1/q2/les deux et reste dans la fenêtre centrale du panneau choisi; dev enveloppe positive, held transitoire signe-changeant différent. Certaines configurations masquent intégralement un événement, contre-exemples d'identifiabilité, retenus. Un signal partagé peut être artefact; un signal privé peut être seul informatif; on ne suppose pas a priori que la fusion est meilleure. Tous 29 champs natifs/ancres conservés, NA explicites. C4 dimension spectrale et témoin distincts, aucune qualification C4 globale pour batterie descriptive. Cache d'entrées x identiques à résolution fixée au sein du groupe seulement, légitime pour API native sans dt; metadata d'horodatage différente conservée.
   
Simple : stats par capteur, et corrélation/résidus affine dans les deux directions sur commun seulement. Native ajoute les 29 champs par représentation, valeurs et différences descriptives entre capteurs (différence privée ne représente pas une relation simultanée). Combined concatène panneaux commun+privé; naive fusionne signatures des suites complètes sans découpage (mais ne concatène pas deux capteurs comme une fausse série temporelle). Contrôle naive+common-simple dispose aussi du comparateur aligné; mixed_half à256 points vérifie effet quantité/sélection. Les paramètres ridge λ=.3, normalisation robuste, catégories et handling des manquants appris dev uniquement. Seuil .5, couverture moitié confiance rétrospective, pas de seuil ajusté en réserve.

## dev: visibilité réelle et résultats
| Representation invisible | Groupes |
|---|---:|
|common|20/27|
|private|15/27|
|mixed|8/27|
|whole|8/27|

| Modèle | NLL | Brier | Erreurs | FP | TP | Erreurs/retenus moitié | Paires rang correct | Ties |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|naive_plus_common_simple|0.613977|0.211742|13|6|20|4/27|19|8|
|native_combined|0.581586|0.195974|10|5|22|2/27|19|8|
|native_combined_axes|0.581295|0.195837|10|5|22|2/27|19|8|
|native_common|0.647415|0.228195|21|10|16|8/27|7|20|
|native_mixed|0.622158|0.215174|13|9|23|3/27|19|8|
|native_naive|0.630039|0.218957|18|11|20|3/27|19|8|
|native_private|0.633648|0.220635|16|8|19|4/27|12|15|
|simple_combined|0.655416|0.231649|18|8|17|8/27|18|8|
|simple_combined_axes|0.654819|0.231357|19|8|16|8/27|18|8|
|simple_common|0.672291|0.240013|25|9|11|11/27|6|20|
|simple_mixed|0.682738|0.244812|22|11|16|11/27|19|8|
|simple_naive|0.682781|0.244836|23|11|15|11/27|19|8|
|simple_private|0.679408|0.243158|22|13|18|9/27|12|15|

Contraste primaire combined contre naive : {"CI95": [-0.07949375034953159, -0.021363054449801324], "delta": -0.04845229178154185, "gate": true, "p_random_sign": 0.003417134488650232}

Contrastes secondaires : {"native_combined__naive_plus_common_simple": {"CI95": [-0.05985780462451853, -0.008413734494170414], "delta": -0.03239056090957298, "gate": true, "p_random_sign": 0.018794239687576274}, "native_combined__native_common": {"CI95": [-0.09746079858676714, -0.03698127864013055], "delta": -0.06582821179991215, "gate": true, "p_random_sign": 0.000244081034903588}, "native_combined__native_private": {"CI95": [-0.09982791483260865, -0.016331768617410758], "delta": -0.05206199648368329, "gate": true, "p_random_sign": 0.00732243104710764}, "native_combined__simple_combined": {"CI95": [-0.10097567618111113, -0.048495608328965864], "delta": -0.07383001366439604, "gate": true, "p_random_sign": 0.000244081034903588}, "native_combined_axes__native_combined": {"CI95": [-0.0005068888926830976, -7.320467595546688e-05], "delta": -0.000291271505960584, "gate": false, "p_random_sign": 0.014888943129118867}, "native_common__native_mixed": {"CI95": [-0.014226593738885672, 0.06291950775301816], "delta": 0.025256269529556855, "gate": false, "p_random_sign": 0.21088601415670002}, "native_common__native_private": {"CI95": [-0.04938976118903308, 0.06798205131269866], "delta": 0.013766215316228847, "gate": false, "p_random_sign": 0.6458384183548939}, "native_naive__simple_naive": {"CI95": [-0.0810949410012757, -0.02810130976225061], "delta": -0.052742550495098586, "gate": true, "p_random_sign": 0.000244081034903588}, "native_private__native_mixed": {"CI95": [-0.029094442426251966, 0.05571959993415938], "delta": 0.011490054213328002, "gate": false, "p_random_sign": 0.5911642665364901}, "simple_combined__simple_naive": {"CI95": [-0.0568858181314389, -0.006659101805095166], "delta": -0.02736482861224441, "gate": true, "p_random_sign": 0.00732243104710764}, "simple_combined_axes__simple_combined": {"CI95": [-0.0012549465879171978, 8.04252760005066e-06], "delta": -0.0005973690024769085, "gate": false, "p_random_sign": 0.07029533805223334}}
## held: visibilité réelle et résultats
| Representation invisible | Groupes |
|---|---:|
|common|26/36|
|private|21/36|
|mixed|11/36|
|whole|11/36|

| Modèle | NLL | Brier | Erreurs | FP | TP | Erreurs/retenus moitié | Paires rang correct | Ties |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|naive_plus_common_simple|0.851010|0.300387|38|10|8|19/36|14|11|
|native_combined|0.869465|0.302459|34|8|10|16/36|13|11|
|native_combined_axes|0.870166|0.302975|34|8|10|17/36|13|11|
|native_common|0.815091|0.283596|35|12|13|17/36|7|26|
|native_mixed|0.731184|0.267543|33|11|14|18/36|12|11|
|native_naive|0.755168|0.278471|39|9|6|18/36|13|11|
|native_private|0.735606|0.269375|37|9|8|18/36|6|21|
|simple_combined|0.808545|0.283545|35|10|11|17/36|17|11|
|simple_combined_axes|0.817119|0.285211|35|9|10|18/36|19|11|
|simple_common|0.789519|0.280668|37|17|16|18/36|7|26|
|simple_mixed|0.712282|0.259139|36|16|16|18/36|16|11|
|simple_naive|0.711454|0.258703|36|17|17|18/36|17|11|
|simple_private|0.708272|0.257206|36|12|12|18/36|10|21|

Contraste primaire combined contre naive : {"CI95": [0.02637459111057109, 0.22195418688891846], "delta": 0.11429711032167478, "gate": false, "p_random_sign": 0.025140346595069564}

Contrastes secondaires : {"native_combined__naive_plus_common_simple": {"CI95": [-0.023943649533018835, 0.06669529277475655], "delta": 0.01845494094344152, "gate": false, "p_random_sign": 0.4449597266292409}, "native_combined__native_common": {"CI95": [0.02178349227665218, 0.09097431149633137], "delta": 0.05437417474304871, "gate": false, "p_random_sign": 0.002928972418843056}, "native_combined__native_private": {"CI95": [0.047018481359202995, 0.24265372942143346], "delta": 0.13385890828107957, "gate": false, "p_random_sign": 0.001952648279228704}, "native_combined__simple_combined": {"CI95": [0.033629714910384544, 0.094059633277534], "delta": 0.060920102894416815, "gate": false, "p_random_sign": 0.000244081034903588}, "native_combined_axes__native_combined": {"CI95": [-0.004118108976604613, 0.004966933815141939], "delta": 0.0007005007459049057, "gate": false, "p_random_sign": 0.792042958262143}, "native_common__native_mixed": {"CI95": [0.0020009148982824323, 0.1827120759700275], "delta": 0.08390715143212374, "gate": false, "p_random_sign": 0.08786917256529167}, "native_common__native_private": {"CI95": [-0.0030843814916373734, 0.18127824693183234], "delta": 0.07948473353803087, "gate": false, "p_random_sign": 0.1117891139858433}, "native_naive__simple_naive": {"CI95": [0.02036581798935612, 0.06680976445702311], "delta": 0.043713892804065776, "gate": false, "p_random_sign": 0.000488162069807176}, "native_private__native_mixed": {"CI95": [-0.014545336014614923, 0.0249957851030699], "delta": 0.004422417894092876, "gate": false, "p_random_sign": 0.6714669270197705}, "simple_combined__simple_naive": {"CI95": [0.026297406189649077, 0.18631540124849205], "delta": 0.09709090023132373, "gate": false, "p_random_sign": 0.00732243104710764}, "simple_combined_axes__simple_combined": {"CI95": [0.0031689131516543087, 0.01564100317651526], "delta": 0.008574317191654511, "gate": false, "p_random_sign": 0.001464486209421528}}

Test primaire : gain NLL moyen par groupe ≥.02, borne supérieure IC95 bootstrap apparié <0, p randomisation signes (4096, secondaire), pas de nouveau seuil. Tous les scores et métriques par mode/localisation/composante/visibilité conservés. Le test à même budget d'acquisition n'implique pas même nombre de paramètres. Les 15 ensembles non vides de classes, ensemble vide simple, 29 ajouts/retraits sur combined et naive, C4 témoin/spectral séparés, sont exploratoires multiples sans sélection ni adoption. Les différences de visibilité sont un audit de vérité instrumentale, jamais des features. 
  
## F1/F2 panneaux pré/pendant/après
Six groupes held pré-définis par configuration, intérieur famille0, extérieur première famille au panneau privé régulier (critère uniquement géométrique, pas scores). Capteur A pour intérieur et A-private, B pour B-private. Pré0..40, autour44..84, post87..127 (41 points chacun), seuil vrai de l'intervention injectée, non un seuil appris par les données. Analyse des deux labels avec mêmes graines, cache des panneaux identiques; si non-uniforme NA, pas de compression. F1 voie1 et F2 voie2_series natifs avec B_boot/B_iaaft/B_perm=5, stress=False: budget réduit descriptif, faible puissance, aucune conclusion de détection précoce ni de régime latent. Les quatre diagnostics natifs sont calculés sur i0 de chaque famille, pas sur toutes vues. 
   
## Rejeu
Sources, vérités de simulation, observations et clocks sauvegardés; hashes et audit des budgets/intersection, 29 champs, résidus simples et scans orientés. Rejeu python replay.py ../../S28/architecture/TLog_V2_5_4_Pipeline_Universel.py 3 [--full] (i0 par famille par défaut), python f1f2.py ../../S28/architecture/TLog_V2_5_4_Pipeline_Universel.py 2. Étendue native effectivement rejouée dans logs. Aucun code moteur ou théorie modifiés, aucune adoption.

## Verdict réservé et limite d'information
- Primary à **budget 512 identique** : native-combined NLL .869465 contre native-naive .755168, Δ +.114297 (IC95[+.026375,+.221954], p randomisation signes=.02514). La porte de gain est nettement échouée; fusion segmentée dégrade le NLL sur ce banc même si erreurs34/72 contre39/72 et sélection moitié16/36 contre18/36. Ce sont critères différents, pas supériorité générale. Combined contre contrôle plus fort naive+common-simple .851010 : Δ +.018455 IC[-.023944,.066695], aucun gain. Simple-combined .808545 vs simple-naive .711454, dégradation aussi. L'ajout des axes au combined natif ne gagne pas, +.000701.
- Même nombre **256 utilisées** : native-common .815091, native-private .735606, native-mixed .731184. Private−mixed +.004422 IC[-.01455,.024996], non concluant; common−mixed +.083907 IC[.0020,.18271], secondaire. Le simple privé .708272, simple mixed .712282, simple naive .711454 et tous modèles dépassent même le NLL constant équilibré ln2=.693147 (référence mathématique, pas un modèle ajusté). L'architecture ne démontre pas une prédiction universelle et aucune des150 ablations descriptives ne passe la porte numérique.
- Visibilité physique effective après quantification : en held, 26/36 paires identiques sur support commun seul,21/36 sur support privé seul,11/36 sur whole et11/36 sur mixed_half. Donc information d'intervention observable commun10 + privé15 =25/36 pour union (panneaux disjoints et intervention compactée); mixed conserve la même visibilité25/36 au nombre utilisé256. 11 paires complètes sont exactement indistinguables. Vérification des **163 modèles** : chaque paire invisible à la représentation du modèle a exactement la même probabilité dans les deux labels, donc au moins une erreur par paire sous seuil déterministe. Dans whole, paires invisibles duplicate4/12, complémentaire3/12, common_mode4/12; localisations inside2/12, A-private4/12, B-private5/12. Cela ne prouve pas la supériorité d'une topologie en général. La représentation combinée conserve l'information potentiellement observable, mais ne la convertit pas en meilleur modèle ici. Ne pas assimiler disponibilité d'information et estimabilité robuste.
- Un événement « latent » est une modification compacte du signal multivarié généré, non une modification intégrée des équations de l'ODE; pas de prétention nouvelle physique. Commun signifie coordonnées communes, non identité du contenu physique (capteurs complémentaires observent q1 et q2). Shared artifact est identique dans les deux labels et sa cause non révélée au modèle; on teste la détection d'un événement supplémentaire, pas l'identification générale d'une cause physique vs instrumentale.
- F1/F2 : 6 groupes réservés sélectionnés selon règle, 36 panneaux pré/autour/post, deux labels, 34 exécutés et 2 NA nonuniformes (cas duplicate/A-private sans candidat régulier parmi familles prévues), 20 paires natives uniques mises en cache. F1 saturation34/34; F2 27 « pas de plateau »,5 « indéterminé (porte C4) »,2 « indéterminé ». Autour événement common-mode, statut passe de blocage C4 à pas de plateau, pas de distinction de régime validée. Événements invisibles sur certains capteurs conservés jusque F1/F2. Fenêtres41 et budget B5 de chaque nul/bootstrap réduits, aucune puissance élevée ni annonce d'alerte. Repères vrais préfixés, non seuils appris.
- Audit intégrité : 63 groupes, 672 batteries natives uniques sur 1008 références de batteries (29 232 slots référencés; 19 488 calculés uniques, cache sans indépendance); 2268 axes natifs exacts recalculés en audit; 86 batteries diagnostics (i0 par famille), 344 champs diagnostics; 567 tableaux bruts exacts (latents propres/événement, horodatages, capteurs par labels), 63 checkpoints reconstituables à l'octet. Reprise runtime seulement3→6 workers réservée après20 checkpoints SHA vérifiés, aucun code/critère modifié.

## Rejeu final effectivement exécuté
Rejeu structural complet des 63 groupes (hashes bruts et représentations, budgets/intersections, 2268 scans et simples), régénération complète indépendante du pack brut; ajustements dev, scores et agrégats byte-identiques. Recalcul natif sélectionné i0 de chacune des7 familles, 7/7 exacts, incluant toutes86 batteries diagnostics prévues. Les56 autres groupes n'ont pas subi un deuxième recalcul natif complet; replay.py --full disponible. Première des6 familles/configurations de F1/F2 recalculée nativement (6 panneaux référencés,4 paires uniques) et identique. Les5 autres groupes F1/F2 n'ont pas été recalculés une seconde fois, résultats complets archivés. Commande réellement exécutée : python replay_selected.py ../../S28/architecture/TLog_V2_5_4_Pipeline_Universel.py 5 ; audit.py dev/held, pack_raw.py et visibility_audit.py séparément. PREHELD toutes empreintes valides, aucun réajustement.
