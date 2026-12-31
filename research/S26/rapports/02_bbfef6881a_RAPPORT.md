# S26 — Référence C4 à longues fenêtres, conditions d'observation et témoins
Moteur V2.5.2 gelé SHA 65d601e7c8f6c4e4eb9bb9cfc47dea0402538b57078fe4cba2764f01c46e2dc7. Aucun changement du moteur/théorie ni adoption. Développement six familles x8 trajectoires, réserve huit autres familles x8 trajectoires, 112 unités indépendantes générées par graines distinctes. Conditions synthétiques et non données physiques. Chaque série nominale est un préfixe emboîté 128/256/512/1024; les mesures appariées ne sont pas des répétitions indépendantes. Périodiques/quasi et ODE (Lorenz/Rössler) ont grille physique 0.05, échantillonnage nominal0.10; cartes discrètes et bruit ont indice d'échantillon, pas un temps physique arbitraire. Les paramètres usuels chaotiques du générateur ne certifient pas un exposant de Lyapunov positif pour chaque trace finie.
 
Porte C4 native complète, cinq bruits internes à5%, quatre tests (invariance affine, cohérence spectrale, interprétabilité, robustesse au bruit), quatre diagnostics historiques distincts. Dimension spectrale physique est disponible seulement si β∈[1,3], R²≥.50; PASS exige tous les tests, DEGRADED signifie un échec, FAIL au moins deux; non-powerlaw non bloquant D2. Dimension brute et témoins (six valeurs plus autres champs spectres/Hurst) conservés, pas une dimension physique. Une marche intégrée à increments Student n'est pas fBm gaussien exact; un AR(1) peut présenter pente apparente compatible sur bande finie. La qualification est une règle interne, pas une preuve de fBm ni classe de chaos. Le témoin SampleEn moteur utilise au maximum 400 premiers points, même lorsqu'on déclare une fenêtre de1024: l'IAAFT conserve marginale sur la fenêtre entière et approxime le spectre, puis SampleEn a le même plafond, ce qui peut limiter l'effet de longueur. Aucun calcul de la probabilité physique à partir de la pente.
 
IAAFT B79 sur chaque longueur nominale, 100 itérations max, test unilatéral SampleEn inférieur à ses substituts p=(1+#≤)/(B+1). Bonferroni quatre longueurs p≤.0125 (minimum réalisable 1/80) par trajectoire; aucun contrôle global entre familles/vues et statistiques supplémentaires. Sur bruit stationnaire blanc/AR/FFT, les alarmes sont un diagnostic d'éventuelle mauvaise calibration du test nul approximatif. Sur déterministe périodique/quasi, intégrés non stationnaires et chaos paramétré, ce n'est pas un calcul de faux positifs d'un détecteur de chaos et ne permet pas de les séparer causalement. Erreurs spectrales et marginales exactes enregistrées. 

## dev — longueurs nominales
| Famille | n | Applicable | PASS | DEGRADED | FAIL | Non powerlaw | p≤.05 | p≤.0125 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ALL | n128/48 | 7 | 4 | 3 | 0 | 41 | 31/48 | 28/48 |
| ALL | n256/48 | 8 | 5 | 3 | 0 | 40 | 31/48 | 28/48 |
| ALL | n512/48 | 8 | 5 | 3 | 0 | 40 | 23/48 | 20/48 |
| ALL | n1024/48 | 8 | 4 | 4 | 0 | 40 | 19/48 | 16/48 |
| Brownian | n128/8 | 7 | 4 | 3 | 0 | 1 | 3/8 | 2/8 |
| Brownian | n256/8 | 8 | 5 | 3 | 0 | 0 | 3/8 | 2/8 |
| Brownian | n512/8 | 8 | 5 | 3 | 0 | 0 | 3/8 | 1/8 |
| Brownian | n1024/8 | 8 | 4 | 4 | 0 | 0 | 1/8 | 0/8 |
| Lorenz | n128/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| Lorenz | n256/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| Lorenz | n512/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| Lorenz | n1024/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| logistic4 | n128/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| logistic4 | n256/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| logistic4 | n512/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| logistic4 | n1024/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| quasi2 | n128/8 | 0 | 0 | 0 | 0 | 8 | 7/8 | 7/8 |
| quasi2 | n256/8 | 0 | 0 | 0 | 0 | 8 | 7/8 | 6/8 |
| quasi2 | n512/8 | 0 | 0 | 0 | 0 | 8 | 3/8 | 2/8 |
| quasi2 | n1024/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| sine | n128/8 | 0 | 0 | 0 | 0 | 8 | 5/8 | 3/8 |
| sine | n256/8 | 0 | 0 | 0 | 0 | 8 | 5/8 | 4/8 |
| sine | n512/8 | 0 | 0 | 0 | 0 | 8 | 1/8 | 1/8 |
| sine | n1024/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| whiteGaussian | n128/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| whiteGaussian | n256/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| whiteGaussian | n512/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| whiteGaussian | n1024/8 | 0 | 0 | 0 | 0 | 8 | 2/8 | 0/8 |

Alertes par trajectoire (au moins une longueur, Bonferroni) : {"ALL": {"CP95_upper": 0.7964988730874926, "hits": 33, "n": 48}, "Brownian": {"CP95_upper": 0.7107591834981906, "hits": 3, "n": 8}, "Lorenz": {"CP95_upper": 1.0, "hits": 8, "n": 8}, "logistic4": {"CP95_upper": 1.0, "hits": 8, "n": 8}, "quasi2": {"CP95_upper": 1.0, "hits": 8, "n": 8}, "sine": {"CP95_upper": 0.9536107360203888, "hits": 6, "n": 8}, "whiteGaussian": {"CP95_upper": 0.3123439780663678, "hits": 0, "n": 8}}
## held — longueurs nominales
| Famille | n | Applicable | PASS | DEGRADED | FAIL | Non powerlaw | p≤.05 | p≤.0125 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ALL | n128/64 | 12 | 8 | 4 | 0 | 52 | 27/64 | 22/64 |
| ALL | n256/64 | 9 | 8 | 1 | 0 | 55 | 33/64 | 30/64 |
| ALL | n512/64 | 8 | 4 | 4 | 0 | 56 | 21/64 | 16/64 |
| ALL | n1024/64 | 13 | 3 | 10 | 0 | 51 | 11/64 | 9/64 |
| AR1 | n128/8 | 4 | 4 | 0 | 0 | 4 | 0/8 | 0/8 |
| AR1 | n256/8 | 1 | 1 | 0 | 0 | 7 | 0/8 | 0/8 |
| AR1 | n512/8 | 0 | 0 | 0 | 0 | 8 | 2/8 | 0/8 |
| AR1 | n1024/8 | 1 | 1 | 0 | 0 | 7 | 1/8 | 0/8 |
| Henon | n128/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| Henon | n256/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| Henon | n512/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| Henon | n1024/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| Rossler | n128/8 | 0 | 0 | 0 | 0 | 8 | 7/8 | 6/8 |
| Rossler | n256/8 | 0 | 0 | 0 | 0 | 8 | 7/8 | 7/8 |
| Rossler | n512/8 | 0 | 0 | 0 | 0 | 8 | 4/8 | 2/8 |
| Rossler | n1024/8 | 4 | 0 | 4 | 0 | 4 | 0/8 | 0/8 |
| integratedStudent | n128/8 | 6 | 3 | 3 | 0 | 2 | 2/8 | 2/8 |
| integratedStudent | n256/8 | 8 | 7 | 1 | 0 | 0 | 1/8 | 0/8 |
| integratedStudent | n512/8 | 8 | 4 | 4 | 0 | 0 | 0/8 | 0/8 |
| integratedStudent | n1024/8 | 8 | 2 | 6 | 0 | 0 | 0/8 | 0/8 |
| quasi3 | n128/8 | 0 | 0 | 0 | 0 | 8 | 3/8 | 2/8 |
| quasi3 | n256/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 7/8 |
| quasi3 | n512/8 | 0 | 0 | 0 | 0 | 8 | 3/8 | 2/8 |
| quasi3 | n1024/8 | 0 | 0 | 0 | 0 | 8 | 1/8 | 1/8 |
| stationaryFFTcolored | n128/8 | 1 | 1 | 0 | 0 | 7 | 0/8 | 0/8 |
| stationaryFFTcolored | n256/8 | 0 | 0 | 0 | 0 | 8 | 1/8 | 0/8 |
| stationaryFFTcolored | n512/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| stationaryFFTcolored | n1024/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| triangle | n128/8 | 1 | 0 | 1 | 0 | 7 | 6/8 | 4/8 |
| triangle | n256/8 | 0 | 0 | 0 | 0 | 8 | 8/8 | 8/8 |
| triangle | n512/8 | 0 | 0 | 0 | 0 | 8 | 4/8 | 4/8 |
| triangle | n1024/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| whiteStudent | n128/8 | 0 | 0 | 0 | 0 | 8 | 1/8 | 0/8 |
| whiteStudent | n256/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| whiteStudent | n512/8 | 0 | 0 | 0 | 0 | 8 | 0/8 | 0/8 |
| whiteStudent | n1024/8 | 0 | 0 | 0 | 0 | 8 | 1/8 | 0/8 |

Alertes par trajectoire (au moins une longueur, Bonferroni) : {"ALL": {"CP95_upper": 0.6238971041182084, "hits": 33, "n": 64}, "AR1": {"CP95_upper": 0.3123439780663678, "hits": 0, "n": 8}, "Henon": {"CP95_upper": 1.0, "hits": 8, "n": 8}, "Rossler": {"CP95_upper": 1.0, "hits": 8, "n": 8}, "integratedStudent": {"CP95_upper": 0.5996893891908329, "hits": 2, "n": 8}, "quasi3": {"CP95_upper": 0.993608849045455, "hits": 7, "n": 8}, "stationaryFFTcolored": {"CP95_upper": 0.3123439780663678, "hits": 0, "n": 8}, "triangle": {"CP95_upper": 1.0, "hits": 8, "n": 8}, "whiteStudent": {"CP95_upper": 0.3123439780663678, "hits": 0, "n": 8}}

## Contrastes appariés réserve

- n128__n1024 : 64 trajectoires, 15 changements de statut; Δ application {'CI95': [-0.09375, 0.125], 'mean': 0.015625, 'n': 64}, Δ qualification {'CI95': [-0.171875, 0.015625], 'mean': -0.078125, 'n': 64}, Δ pente {'CI95': [-1.1240693936891863, -0.47151409633080804], 'mean': -0.7832649955518988, 'n': 64}.
- n512__dense_same_n : 24 trajectoires, 1 changements de statut; Δ application {'CI95': [0.0, 0.125], 'mean': 0.041666666666666664, 'n': 24}, Δ qualification {'CI95': [0.0, 0.125], 'mean': 0.041666666666666664, 'n': 24}, Δ pente {'CI95': [0.9025895917593824, 2.17393488974976], 'mean': 1.5431394497714361, 'n': 24}.
- n512__dense_same_support : 24 trajectoires, 0 changements de statut; Δ application {'CI95': [0.0, 0.0], 'mean': 0.0, 'n': 24}, Δ qualification {'CI95': [0.0, 0.0], 'mean': 0.0, 'n': 24}, Δ pente {'CI95': [0.6747637381212668, 1.7725233630154738], 'mean': 1.2191841636431693, 'n': 24}.
- n512__gain : 64 trajectoires, 4 changements de statut; Δ application {'CI95': [0.0, 0.046875], 'mean': 0.015625, 'n': 64}, Δ qualification {'CI95': [-0.03125, 0.09375], 'mean': 0.03125, 'n': 64}, Δ pente {'CI95': [-0.012335914652502195, 0.0556590636622939], 'mean': 0.02131812132384079, 'n': 64}.
- n512__noise10 : 64 trajectoires, 10 changements de statut; Δ application {'CI95': [0.015625, 0.171875], 'mean': 0.09375, 'n': 64}, Δ qualification {'CI95': [0.0625, 0.21875], 'mean': 0.140625, 'n': 64}, Δ pente {'CI95': [-1.6068871787926984, -0.6001854974629814], 'mean': -1.0586382724218173, 'n': 64}.

Cadence dense n1023 à même support exacte (511×0.10 =1022×0.05) compare nombre de points et grille; n512 dense à même n compare support deux fois plus court, et cadence simultanément, pas une attribution indépendante pure. Vues bruit10%, gain 0.75..1.25 même latent. Leurs IAAFT B19 sont descriptifs, p minimal .05, non intégrés au Bonferroni quatre longueurs. Les changements d'observation ne sont pas des changements de dynamique.
 
## Utilité de référence pour retrouver une perturbation instrumentale connue
Binary nominal vs bruit gaussien ajouté 10% écart-type latent, n512, aucune étiquette de chaos. 96 fenêtres dev (48 groupes),128 réserve (64 groupes), même budget, classe témoin vs qualification conservées séparées. Ridge logistique λ1, transformations et résidualisation ajustées uniquement sur dev. C123 inclut les statistiques simples plus médianes de classes normalisées et ancres; C4 témoin exclut la dimension physique qualifiée (inclut pente,R², Hurst, Hurst R/S, SampleEn, MaxLyap, Δα, fmax), C4 qualifié PASS uniquement; résidu indirect appris sur dev. Seuil .5, sélection moitié confiance rétrospective. Pas de tuning sur réserve.
 
| Modèle | NLL | Brier | Erreurs /128 | Erreurs moitié /64 | Paires classées correctement /64 |
|---|---:|---:|---:|---:|---:|
|C123|0.654385|0.231362|40|22|48|
|C123+C4_indirect|0.655526|0.231902|34|21|46|
|C123+C4_qualified|0.654220|0.231283|41|21|48|
|C123+C4_witness|0.640866|0.224924|33|22|50|
|C4_qualified_only|0.692736|0.249795|60|32|8|
|C4_witness_only|0.658869|0.233154|45|21|53|
|simple|0.693110|0.249981|64|26|50|

Contrastes vs C123 : {"C123+C4_indirect": {"CI95": [-0.0019312788820003098, 0.0046937195615321834], "delta": 0.0011411370253639262, "gate": false}, "C123+C4_qualified": {"CI95": [-0.0006010373587805108, 0.00021997829242197982], "delta": -0.00016539197287457905, "gate": false}, "C123+C4_witness": {"CI95": [-0.02153157446699316, -0.006265657423826376], "delta": -0.013519149381040756, "gate": false}}
PASS disponible en réserve à n512 nominal/bruit : 17

## Gouvernance et rejeu
Toutes les batteries réellement exécutées ont 29 champs natifs, y compris valeurs manquantes et catégories; non exécutées à certaines longueurs signalées séparément. Aucune conversion de NA en zéro brut; imputation/indicateurs de manque uniquement dans modèle statistique explicite. Données brutes synthétiques régénérables via graines et SHA. Rejeu : python replay.py ../../S25/architecture/TLog_V2_5_2_Pipeline_Universel.py 3 ; option --full pour tous les groupes. Le log de rejeu indique étendue native effectivement recalculée, la reconstruction des brutes et agrégats porte sur toutes unités. Aucune F1/F2 additionnelle car hors protocole de qualification C4. Une décision de modification nécessite une validation prospective indépendante, pas une comparaison descriptive. 

## Verdict scientifique chiffré
- Réserve : 12/64 applications à n128 contre13/64 à n1024, différence appariée +1.56 points (IC95%[-9.38,12.50]); PASS 8→3, −7.81 points (IC[-17.19,1.56]). La longueur ne démontre pas l'amélioration de la référence. 15 statuts changés et pente β moyenne −.783 (IC[-1.124,-.472]). AR(1) est PASS4/8 à n128 et1/8 à n1024; FFT stationnaire PASS1/8 à n128, exemple qu'une pente/qualification finie n'identifie pas un vrai fBm. Rössler dimension spectrale disponible4/8 à n1024 mais aucun PASS. La marche intégrée t obtient PASS3,7,4,2 selon longueur; ce n'est pas fBm gaussien exact.
- Le bruit ajouté, bien que dynamique identique, augmente la disponibilité à n512 de8/64 à14/64 et le PASS de4/64 à13/64 (+14.06 points IC[6.25,21.88]); 10 changements de statut. Le gain variable en change4/64. Une qualification accrue n'est donc pas preuve de meilleure réalité physique.
- Support physique exactement égal, cadence deux fois plus fine (24 trajectoires continues réservées) : statut inchangé, mais β moyen +1.219 (IC[.675,1.773]), dimension brute moyenne −.610, témoignant de sensibilité aux conditions de mesure. À n constant et durée différente, β +1.543 et 1 changement de statut. L'effet n/cadence est confondu même à support égal, on ne l'attribue pas uniquement au n.
- Le critère Bonferroni détecte Hénon8/8 et Rössler8/8, mais triangle8/8 et quasi3 7/8 également; 0/24 blancs t, AR1 et FFT stationnaires (borne CP95=.117, ne garantit pas un risque ≤10%); marche t intégrée2/8, non stationnaire. La famille périodique/quasi n'est pas un nul IAAFT garanti. En dev, Lorenz8/8, logistic8/8, quasi2 8/8, sinus6/8, blanc0/8. Ce n'est pas un test de chaos.
- SampleEn n512 et n1024 exactement égales sur **112/112** trajectoires (plafond400), mais p IAAFT diffère sur32/48 dev et50/64 réserve : les substituts supplémentaires utilisent le spectre et les rangs de supports différents. Ne pas confondre nouvelle information sur l'entropie observée avec modification de la calibration du test. Toutes marginales IAAFT exactes 41,472/41,472; médiane des erreurs spectrales relatives réserve n128=.02830, n256=.01636, n512=.00873, n1024=.00435; maxima .13695/.06205/.12578/.07673. L'approximation spectrale persiste malgré marginales exactes.
- Référence instrumentale : C123→+C4 témoins NLL .654385→.640866, Δ−.013519 IC[-.02153,-.00627], inférieur au gain minimal .02. Erreurs40→33/128, risque rétrospectif même couverture22/64 pour les deux. Le qualifié et l'indirect ne passent pas non plus. C4 témoin seul rang correct53/64 paires mais NLL .658869; qualifié seul rang8/64, faible couverture d'information (seulement17/128 PASS). Ne pas choisir après coup un nouveau score. 
- Les trois contrôles court n16, constant et NaN refusent la porte et retournent batterie 29 NA; NaN refusé sans compaction. Spectral court/constant non estimable; appel direct des quatre diagnostics court/constant calcule 2/4 champs malgré inéligibilité à la porte, donc ne pas leur assimiler la qualification. 
- Conclusion : C4 demeure utile comme témoin conditionnel, non comme ancre universelle ou détecteur de chaos. Le support, la grille, la longueur effective des témoins et les perturbations doivent être contractualisés. Ne pas substituer brute à physique, ni assimiler NON_APPLICABLE et FAIL. Aucune règle adoptée.

L'audit structurel a validé 768 vues (336 dev+432 held), 308 batteries (132+176), 48 cadences appariées et 41,472 substituts. Les 112 checkpoints peuvent être reconstitués bit à bit depuis dev.json et held.json par checkpoint_audit.py; checkpoint_hashes.json donne les SHA. Les logs de reprise 2→3 workers et held4 documentent des différences de planification uniquement.

Rejeu effectivement terminé : intégralité des 112 groupes/vues brutes, des 308 batteries qualifiées structurellement et des 41,472 rangs/marginales contrôlés; fit et agrégats/scores exacts. Recalcul natif complet des vues et MC sur i=0 de chacune des 14 familles indépendantes (14/14 exacts, 96 vues inclues). Les 98 autres groupes n'ont pas fait l'objet d'un deuxième recalcul MC natif complet, mais leur résultat est intégralement conservé et régénérable (--full). Aucun rejeu partiel n'est présenté comme complet. 
