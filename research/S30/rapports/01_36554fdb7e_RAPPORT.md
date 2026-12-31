# S30 — Choix adaptatif de la prochaine acquisition, budget exact
Moteur V2.5.4 gelé SHA 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67; aucune modification. 20 groupes dev (4 familles ×5 scénarios),30 groupes held PRÉVUS (6 autres familles ×5), quatre mondes par groupe: ni physique ni instrument, physique seulement, instrument seulement, les deux. 200 mondes prévus, 50 unités indépendantes prévues; les quatre mondes et tous candidats d'un latent sont appariés. Interventions compactes sur signal latent multivarié et mesure, pas une découverte de phase physique ni preuve de chaos. Scénarios matched (physique/instrument base identiques), orthogonal, outside (support plus long nécessaire), fast (échantillonnage), weak (signal faible). Formes dev→held changées, générateurs distincts, mêmes nuisances réalisations au sein d'un quartet.
   
Budget **exact 128 mesures base + 128 nouvelles brutes =256** par politique et cas, quelle que soit décision. Six options: duplicate même instrument avec artefact commun et bruit frais; indépendant A même projection sans artefact; orthogonal B indépendant; dense-court A; long-sparse A; précision-paires A (64 coordonnées avec2 lectures chacune, moyenne64 points, résolution numérique demi-step). Cette dernière conserve128 lectures et non128 points agrégés, distinction explicite. Hypothèse de coût unitaire par lecture/configuration disponible, non équivalence coût matériel réel, énergie, capteur, temps d'installation ou durée physique. Tous candidats simulés offline pour comparer, une seule action est autorisée par politique; aucune lecture des candidats dans ses features. Gain/offset/bruit/quantification mesurés synthétiquement, artefact partagé seulement base/duplicate; indépendant est un capteur mesurant projection bruitée, pas oracle de la vérité.
   
Les 29 champs natifs et ancres sont conservés base et chaque candidat, catégories et NA. Cache uniquement arrays identiques + résolution au sein d'un groupe; dépendance conservée. Les axes sont time→signal et inverse sur horodatages connus et A↔acquis seulement sur coordonnées communes exactes, aucune interprétation causale. Contradictions = ré-expression déterministe de champs standardisés dev, médianes intra-classe, résidus signés/abs, ancres natives et écarts standardisés entre ancres descriptifs. On ne les assimile pas à des dimensions physiques équivalentes ou à une preuve indépendante. Les ancres sont recalculées avec champs retirés à None à chaque ablation (pas de réintroduction d'un champ omis via ancre). C4 dimension spectrale disponible seulement domaine spectral natif; C4 PASS global non calculé dans batterie principale. 
   
**Gel apprentissage:** quatre folds laissant une famille dev entière à part. Décoders base/action simples ajustés sur autres familles, pertes action et posterior base OOF sur famille dev réservée. Les politiques apprennent seulement ces pertes OOF à partir de features base et incertitude postérieure OOF. Après ajustement dev complet, modèles décodage simples/natifs et politiques gelés, aucune réoptimisation held. Toutes politiques primaires comparées utilisent mêmes décodeurs simples par action; décodeurs natifs en secondaire sur les mêmes choix, pas confusion de sélection et estimation. Fixe meilleur choix dev OOF, aléatoire fixé par groupe (pas label), simple désaccord pré/post + posterior incertitude, raw29+axes, contradiction/class/anchors. Les 15 sous-ensembles non vides de classes, 29 ajouts/retraits, classes/ancres/residual-only et C4 séparé sans sélection multiple après held. Ridge multiclasse λ.3 et ridge politique λ1, paramètres/échelles médianes-IQR et catégories dev uniquement. Pas de ré-estimation sur held.


## Dev OOF (NLL moyenne vraie étiquette par action)
{"duplicate": 1.3233138147210588, "independent_A": 1.2465362834286025, "orthogonal_B": 1.3557738176697454, "dense_short": 1.346086928657409, "long_sparse": 1.3144002651417286, "precision_pairs": 1.271738630670404}
Fixe choisi: independent_A

## Cohorte réserve: {"absent_families": ["forced_jerk"], "adoption_allowed": false, "complete": false, "eligible_groups": 25, "eligible_worlds": 100, "families_eligible": ["Chen", "Rayleigh", "matern_cascade", "shot_noise", "stochastic_Hopf"], "families_planned": ["Rayleigh", "Chen", "forced_jerk", "stochastic_Hopf", "shot_noise", "matern_cascade"], "invalid_groups": 5, "invalid_worlds": 20, "planned_groups": 30, "planned_worlds": 120}
Résultats conditionnels aux trajectoires générables; aucun remplacement ni ajustement. Pas de validation complète six familles en cas de famille absente.

## Held: NLL, erreurs, coût et choix
| Politique | NLL | Brier (4 classes) | Erreurs/100 | Moitié retenue erreurs/50 | Choix actions |
|---|---:|---:|---:|---:|---|
|C4_spectral|1.437222|0.769231|70|35|{"dense_short":8,"duplicate":10,"independent_A":12,"long_sparse":12,"orthogonal_B":22,"precision_pairs":36}|
|C4_witness|1.450819|0.769784|69|36|{"dense_short":4,"duplicate":15,"independent_A":26,"long_sparse":12,"orthogonal_B":15,"precision_pairs":28}|
|anchor_only|1.412337|0.759703|69|35|{"dense_short":35,"duplicate":5,"independent_A":17,"long_sparse":12,"orthogonal_B":4,"precision_pairs":27}|
|class_only|1.423042|0.764024|69|33|{"dense_short":27,"duplicate":3,"independent_A":22,"long_sparse":12,"orthogonal_B":2,"precision_pairs":34}|
|contr_only|1.414707|0.760068|67|34|{"dense_short":40,"duplicate":4,"independent_A":15,"long_sparse":10,"orthogonal_B":4,"precision_pairs":27}|
|contradiction|1.406946|0.756094|68|34|{"dense_short":42,"duplicate":0,"independent_A":15,"long_sparse":10,"orthogonal_B":4,"precision_pairs":29}|
|fixed:dense_short|1.403306|0.755883|70|33|{"dense_short":100,"duplicate":0,"independent_A":0,"long_sparse":0,"orthogonal_B":0,"precision_pairs":0}|
|fixed:duplicate|1.558307|0.810671|74|37|{"dense_short":0,"duplicate":100,"independent_A":0,"long_sparse":0,"orthogonal_B":0,"precision_pairs":0}|
|fixed:independent_A|1.540995|0.782104|70|35|{"dense_short":0,"duplicate":0,"independent_A":100,"long_sparse":0,"orthogonal_B":0,"precision_pairs":0}|
|fixed:long_sparse|1.556767|0.797920|68|35|{"dense_short":0,"duplicate":0,"independent_A":0,"long_sparse":100,"orthogonal_B":0,"precision_pairs":0}|
|fixed:orthogonal_B|1.470357|0.785547|75|37|{"dense_short":0,"duplicate":0,"independent_A":0,"long_sparse":0,"orthogonal_B":100,"precision_pairs":0}|
|fixed:precision_pairs|1.520561|0.773453|67|35|{"dense_short":0,"duplicate":0,"independent_A":0,"long_sparse":0,"orthogonal_B":0,"precision_pairs":100}|
|fixed_best|1.540995|0.782104|70|35|{"dense_short":0,"duplicate":0,"independent_A":100,"long_sparse":0,"orthogonal_B":0,"precision_pairs":0}|
|oracle_retrospective|1.172596|0.642311|50|24|{"dense_short":11,"duplicate":20,"independent_A":12,"long_sparse":17,"orthogonal_B":14,"precision_pairs":26}|
|random|1.524791|0.789828|70|34|{"dense_short":8,"duplicate":16,"independent_A":8,"long_sparse":24,"orthogonal_B":16,"precision_pairs":28}|
|raw|1.405953|0.756621|69|35|{"dense_short":26,"duplicate":0,"independent_A":18,"long_sparse":12,"orthogonal_B":15,"precision_pairs":29}|
|simple|1.432664|0.767007|68|35|{"dense_short":4,"duplicate":12,"independent_A":16,"long_sparse":12,"orthogonal_B":20,"precision_pairs":36}|
|simple_axes|1.437277|0.769381|70|35|{"dense_short":8,"duplicate":8,"independent_A":12,"long_sparse":12,"orthogonal_B":24,"precision_pairs":36}|

Primaires, contradiction vs chaque comparateur, ΔNLL et IC95 apparié par latent, randomisation de signes B4096 Holm3 : {"fixed_best": {"CI95": [-0.285978536490871, -0.010033668869949317], "Holm": 0.10837197949719306, "delta": -0.13404882338042592, "gate": true, "p_sign": 0.051257017329753476}, "raw": {"CI95": [-0.006061164149393024, 0.008796423478992227], "Holm": 0.8042470100073225, "delta": 0.0009928402206291465, "gate": false, "p_sign": 0.8042470100073225}, "simple": {"CI95": [-0.051652801768596456, -0.003625629210842748], "Holm": 0.10837197949719306, "delta": -0.025718576668926376, "gate": true, "p_sign": 0.03612399316573102}}

Secondary native decoders sur mêmes choix : {"contradiction": {"NLL": 1.4278005547072832, "Brier": 0.7651201167688568, "errors": 70, "equal_bad": 34}, "fixed_best": {"NLL": 1.5090028996136209, "Brier": 0.7826734326975359, "errors": 70, "equal_bad": 33}, "random": {"NLL": 1.546660181268703, "Brier": 0.8094655078115364, "errors": 70, "equal_bad": 36}, "raw": {"NLL": 1.4278698417538442, "Brier": 0.7672310830092387, "errors": 68, "equal_bad": 33}, "simple": {"NLL": 1.4817262888256417, "Brier": 0.7907937289998107, "errors": 71, "equal_bad": 36}}

## Visibilité effective de l'intervention (diagnostique, non feature)
| Scénario | Action | P visible sans I | I visible sans P | P/I distincts |
|---|---|---:|---:|---:|
|fast|base|5/5|5/5|5/5|
|fast|dense_short|5/5|0/5|5/5|
|fast|duplicate|5/5|5/5|5/5|
|fast|independent_A|5/5|0/5|5/5|
|fast|long_sparse|5/5|0/5|5/5|
|fast|orthogonal_B|0/5|0/5|0/5|
|fast|precision_pairs|5/5|0/5|5/5|
|matched|base|5/5|5/5|0/5|
|matched|dense_short|5/5|0/5|5/5|
|matched|duplicate|5/5|5/5|0/5|
|matched|independent_A|5/5|0/5|5/5|
|matched|long_sparse|5/5|0/5|5/5|
|matched|orthogonal_B|5/5|0/5|5/5|
|matched|precision_pairs|5/5|0/5|5/5|
|orthogonal|base|0/5|5/5|5/5|
|orthogonal|dense_short|0/5|0/5|0/5|
|orthogonal|duplicate|0/5|5/5|5/5|
|orthogonal|independent_A|0/5|0/5|0/5|
|orthogonal|long_sparse|0/5|0/5|0/5|
|orthogonal|orthogonal_B|5/5|0/5|5/5|
|orthogonal|precision_pairs|0/5|0/5|0/5|
|outside|base|0/5|5/5|5/5|
|outside|dense_short|0/5|0/5|0/5|
|outside|duplicate|0/5|5/5|5/5|
|outside|independent_A|0/5|0/5|0/5|
|outside|long_sparse|5/5|0/5|5/5|
|outside|orthogonal_B|0/5|0/5|0/5|
|outside|precision_pairs|0/5|0/5|0/5|
|weak|base|5/5|5/5|5/5|
|weak|dense_short|5/5|0/5|5/5|
|weak|duplicate|5/5|5/5|5/5|
|weak|independent_A|5/5|0/5|5/5|
|weak|long_sparse|5/5|0/5|5/5|
|weak|orthogonal_B|5/5|0/5|5/5|
|weak|precision_pairs|5/5|0/5|5/5|

Les interventions sur même projection peuvent être confondues en base; mêmes valeurs imposent même score/choix de politique déterministe. Acquisition indépendante peut donner nouvelle information mais ne garantit pas décodage robuste. Oracle rétrospectif choisit min vraie perte held (utilise vérité), uniquement borne de potentiel, jamais politique réalisable. Les scores de confiance ne sont pas une probabilité physique calibrée universellement. Tous cas/scénarios/mondes conservés, aucune sélection après résultats.
   
F1/F2 : 5 groupes held f0, action diagnostique prédéfinie par scénario (pas oracle déployé ni action de politique), fenêtres41 pre strictement avant support événement et around, post strictement après, NA si hors support; quatre mondes, même graines et cache. F2 B_boot/B_iaaft/B_perm=5, stress=False, réduit, pas validation de criticité ni annonce d'alerte. Les quatre diagnostics natifs sur i0 seulement, pas toutes bases/actions. 
   
## Audit
Hashes de sources, protocoles v0 et final, import technique initial corrigé avant fit/held; PREHELD complet, aucun changement moteur. Audit raw/axes/coûts, OOF split, scores, choix sans candidat, données/observations exactes et checkpoints. Rejeu selected python replay_selected.py ../../S28/architecture/TLog_V2_5_4_Pipeline_Universel.py 4, replay.py --full option complète; audit.py dev/held, policy_audit.py, pack_raw.py séparément. Étendue native réellement recalculée dans logs. Aucune adoption.

## Résultats décisifs et statut de la confirmation
- Réserve **incomplète**, 25/30 groupes valides (100/120 mondes), 5/30 invalides (20 mondes indisponibles), famille forced_jerk entièrement absente. Le solveur original n'a produit aucun point aux temps demandés après burn-in; erreur « Required step size is less than spacing between numbers », échecs et nombres nfev archivés individuellement. Pas de graine de remplacement, ni changement de solver/équations. Le plan à six familles n'est pas exécuté intégralement, toute analyse held est **conditionnelle à éligibilité** et aucune adoption permise quel que soit le résultat. Les observations indisponibles ne sont pas comptées comme succès ni falsification de l'instrument.
- Contradiction NLL 1.406946 contre fixe-dev independent_A 1.540995, Δ−.134049 IC95[-.285979,-.010034] (porte numérique conditionnelle satisfaite); contre simple 1.432664, Δ−.025719 IC[-.051653,-.003626] (porte numérique conditionnelle satisfaite); contre raw 1.405953, Δ+.000993 IC[-.006061,.008796] (échec). Holm (.10837,.10837,.80425) aucun contraste significatif à .05 après correction. Contradictions ne montrent pas d'information propre au-delà des champs bruts dans ce transfert partiel. Erreurs contradiction68/100 vs raw69, simple68, fixe70; moitié confidence34/50 vs raw35, simple35, fixe35. Tous NLL de politiques déployables dépassent la référence constante équilibrée ln4=1.386294. Le meilleur fixe held dense_short 1.403306 n'avait PAS été choisi dev (choix OOF independent_A) ; interdiction de le substituer après coup. Random 1.524791. Oracle rétrospectif 1.172596, 50/100 erreurs, non déployable. Décodeur natif secondaire à mêmes actions contradiction NLL1.427801, pas gain. 3/75 ablations franchissent gate numérique exploratoire, aucune sélection multiple.
- Spécificité acquisition: politique contradiction ne sélectionne **aucun** orthogonal_B sur20 cas orthogonal, bien que physique invisible A; raw2/20, simple4/20. Elle choisit long_sparse8/20 dans outside, dense_short12/20 dans fast, precision_pairs4/20 dans weak. Globalement dense42, precision29, indépendantA15, long10, orthogonal4, duplicate0 sur100. Gains NLL vs certains comparateurs ne prouvent donc pas choix mécanistique fiable. Les scénarios sont artificiels et égalité de coût simulée seulement. 
- Audit politique sans lecture candidate : 90 politiques déployables (82 ajustées, fixe, aléatoire et6 fixes), 9000 choix/scores/coûts reproduits en supprimant toutes acquisitions candidates avant construction des features de politique; les scores sélectionnés sont ceux du décodeur action correspondant. 450 vérifications de même choix pour 5 groupes matched P/I base identiques ×90 politiques. Base seule ne peut distinguer ces mécanismes dans ce cas; action même choix obligatoire, nouvelles données indépendantes peuvent lever ambiguïté. Les labels interviennent uniquement dans OOF dev et l'évaluation après choix. 
- F1/F2 : 5 scénarios, 60 panneaux (4 mondes×3 phases),48 exécutés,12 NA hors support (outside post4, weak pre/post8);17 paires natives uniques, cache identique. F1 saturation48/48; F2 34 pas de plateau,12 indéterminé porte C4,2 indéterminé. F1/F2 à 41 points, B5 réduits, ni preuve de régime ni alerte prospective.
- Audit brut : 45 groupes+180 mondes éligibles dev/held (20+25), 639 batteries natives uniques, 36 540 slots référencés (28 batteries×29 par groupe, cache), 4 680 scans axes exacts,144 batteries diagnostics (i0 par famille éligible),1665 tableaux bruts exacts,45 checkpoints reconstruction byte-identique. OOF:4 folds,15 dev groupes apprentissage et5 validation chacun, disjoints, chaque dev groupe en réserve une fois; aucun held dans les folds.
- Échecs techniques conservés : import sys manquant avant fit, protocole F1/F2 clarifié avant held avec v0 exact, échec solveur held initial, échec wrapper v0 sur métadonnée sol.y liste vide, correctif metadata-only et ordre de planification sans remplacer aucune graine. INITIAL_ARCHIVED_SHA256 pointe vers véritables archives initiales, GEL final et PREHELD vérifiables; aucune empreinte initiale active ne vise un nom modifié. Le script collect_resilient.py permet de conserver invalidités et achever groupes indépendants, audit_resilient.py vérifie union disjointe des graines valides/invalides couvrant plan. Aucune adoption.

## Étendue finale du rejeu
Reconstruction/audit des 45 groupes éligibles et toutes vues, 4 680 axes natifs recalculés exactement, 45 checkpoints reconstitués byte-identiques, données brutes NPZ exactes. Ajustements OOF/fits, scores, décisions, métriques/IC et agrégats byte-identiques. Recalcul natif sélectionné i0 (premier groupe valide) de chaque famille éligible : 9/9 groupes exacts, incluant les 144 batteries diagnostics prévues et leurs 576 slots. Les 36 autres groupes valides n'ont pas été recalculés une deuxième fois nativement; les 5 invalides n'ont ni score ni donnée simulée substituée. F1/F2 premier scénario sélectionné recalculé exactement (12 références,4 paires uniques); quatre autres groupes F1/F2 archivés mais non recalculés une seconde fois. 
Commande réellement effectuée : python replay_resilient.py ../../S28/architecture/TLog_V2_5_4_Pipeline_Universel.py 6, plus audit.py dev et audit_resilient.py held, policy_audit.py, pack_raw.py séparément. Pour recalcul natif exhaustif des **45 valides**, python replay_eligible_full.py ../../S28/architecture/TLog_V2_5_4_Pipeline_Universel.py 6 ; le replay.py historique de cohorte complète s'arrête légitimement devant les cinq invalides et ne doit pas les faire disparaître. Pour refaire toutes les tentatives réservées sans remplacement, collect_resilient.py à checkpoints conservés recommence uniquement les invalides/manquants. F1/F2 intégral : f1f2.py. 
