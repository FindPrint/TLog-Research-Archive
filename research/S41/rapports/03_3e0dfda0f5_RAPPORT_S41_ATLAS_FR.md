# S41 – Atlas synthétique des contradictions et de leur opérabilité
Cette campagne ne modifie ni TLog V2.5.4, ni Blackbox original, ni R2. Elle étudie l'information des désaccords sur des supports physiquement comparables. Les axes orientés ne constituent pas des preuves causales. Les modèles sont rétrospectifs autour d'un seuil **connu**; aucune revendication de délai d'alerte.
## Protocole et limitation de ressources
Voir `protocol.json` (plan initial), `PRIORITY.md` (amendement avant inspection des valeurs), `GEL_*.sha256` et `PLAN_REPLAYS.md`. Priorité: 4 familles, 2 graines par famille, 4 développement/4 réservées; 7 mondes par groupe. Deux canaux appariés sur trois fenêtres n=64 [64,128), [96,160), [128,192), total 128 observations uniques par canal et exemple. La génération de tous les mondes est indépendante de l'analyse et conserve les perturbations instrumentales exactement appariées à la cible des perturbations physiques. 
Les quatre catégories de référence sont des **propriétés connues des générateurs**, pas quatre classes de vérité physique universelles: AR contractant, processus à racine unité, dynamique déterministe à sensibilité locale positive vérifiée, IID. Dérive lisse sans saut, gain physique commun et gain instrumental sur une observation seulement. Pour la paire de gains, la première mesure exacte est identique par construction; seule la seconde observation complémentaire peut identifier les deux cas dans ce banc.
## Accélération de calcul isolée et vérification
La fonction `stable_exact` remplace temporairement, dans l'adaptateur de recherche uniquement, la boucle de recherche de la fenêtre stable D2-A2 par les min/max cumulés du même ensemble de fenêtres. Le seuil, le choix de la première fenêtre en cas d'égalité, le contenu de la médiane et les courbes D2 ne changent pas. Parité 261 contrôles primitifs et deux profils natifs/F2 complets de développement exacts avant exploitation; contrôle supplémentaire prévu sur réserve.
## Contrats
* Le registre natif V2.5.4 contient 29 champs (7 C1, 5 C2, 6 C3, 11 C4); catégories spectrales conservées séparément et non utilisées comme valeurs numériques.
* F1 est descriptif; F2 B=3 est une qualification exploratoire, seuils/p-valeurs non confirmatoires; F3 fast est un diagnostic, les axes réordonnés ne sont pas causaux. Séparation de C4 disponible et C4 qualifiée.
* Opposition = deux déviations signées à distance ≥1 MAD standardisée, de sens opposé, selon calibration DEV-pre à au moins 8 fenêtres uniques et quatre groupes. Écart extrême hors support signalé. Pas de suppression des résultats atypiques ni remplissage silencieux des valeurs manquantes.
* Contradictions orientées dans les deux sens archivées, mais une seule orientation entrée dans les résumés de modèles. T_log redondant avec d pour n fixe; relation vérifiée sur chaque profil. Ablations ajout/retrait de toutes les classes et chacun des 29 champs, aucun réajustement à la réserve. 
* Deux comparateurs fixes : régression logistique ridge et arbres extra-aléatoires. Statistiques physiques simples et coefficients/résidus AR linéaire/quadratique, relations entre capteurs; même support que les profils enrichis; aucun accès aux vérités réservées. 

## Atlas natif complet du panneau prioritaire
336 références analytiques (8 groupes ×7 mondes ×3 fenêtres ×2 canaux), correspondant à 272 tableaux uniques. 7 084 champs numériques valides sur 7 616 emplacements numériques (28 ×272), et 272 étiquettes spectrales catégorielles (pas une dimension). Les 168 fenêtres réservées sont classées « saturation » par F1, y compris les simulations à racine unité, expansion locale positive et bruit IID. Le seuil dimensionnel historique de la voie1 ne peut donc pas servir de classificateur universel ici. Les propriétés des générateurs ne constituent pas des valeurs théoriques de dimension 4.
La qualification DEV-pre permet 27 nœuds numériques sur 33 (29 champs +4 ancres), sans renseigner comme faux les six autres. Les six exclus par ce contrat sont C4, CorrelationD2, LocalPCA, MFA_Dim, SpectralDimension et SpectralRegime (cette dernière catégorielle). 54 ancres C4 sont numériques sur 272; un nombre disponible n'est pas une preuve de qualification.
Pour 336 fenêtres et 1 056 comparaisons orientées chacune, 354 816 emplacements de différences signées sont archivés. Extrait de la réserve autour du seuil imposé:

| Monde | Oppositions ancre–estimateur / comparables |
|---|---:|
| AR contractant | 28/1 152 |
| Racine unité | 234/1 128 |
| Expansion locale positive | 160/1 152 |
| IID | 6/1 140 |
| Dérive lisse | 44/1 140 |
| Gain physique commun | 42/1 152 |
| Gain instrumental cible seule | 36/1 152 |

Les paires et fenêtres sont dépendantes ; ces proportions ne sont pas des taux d'erreur indépendants. Le contraste important ici est **des oppositions nettement plus fréquentes dans la racine unité ou la dynamique d'expansion locale, mais un faible écart entre les deux origines de gain**. Ce résultat descriptif est un candidat de structure d'information, pas une nouvelle classe fondamentale. La réserve est seulement quatre groupes.
L'ablation exhaustive des quatre classes produit 8 704 ajouts et 8 704 retraits orientés (32 arêtes montantes ×272 profils et leurs inverses). 7 888 essais chacun d'ajout singleton, retrait individuel et réintroduction des 29 champs. Toggle C4: 0/3 264 changements directs des autres ancres sur comparaisons numériques disponibles, parmi 6 528 emplacements. Le code natif sépare les ancrages; un effet direct nul ne nie pas la théorie d'information relationnelle ni ne prouve l'indépendance physique des instruments.
## Axes orientés rétrospectifs
336 références d'axes (deux orientations ×8 groupes ×7 mondes ×3 fenêtres), 304 contrôles-cibles uniques par version. F3 original: 26 REGIME_CHANGE, 278 NO_EVIDENCE. R2: les 304 sont INCONCLUSIVE dans ce panneau de contrôles observés non uniformes. La distinction du statut de qualification est conservée; il serait abusif de remplacer les 304 par « absence de rupture ». En particulier, trier un signal de contrôle non uniforme n'établit pas une chronologie. Un test univarié à B=60, deux statistiques et une cible a rapport minimum nominal ajusté 2/61=0,0328; aucune correction pour l'intégralité de ces 304 axes n'est revendiquée. Le volet calibration S41 distinct traite le budget de nuls et l'erreur gare de qualification.
Tous les axes R2 ont exactement le sous-statut `UNQUALIFIED_AXIS` et contrôle `NON_MONOTONIC_SORTED`; aucune des 304 non-décisions n'est reclassée en négatif. Les 304 scans natifs maxsep ont rendu leurs profils.
Le témoin d'identifiabilité `identifiability.json` confirme 8/8 cibles entièrement identiques entre deux origines de gain opposées, avec référence seconde identique avant mais distincte après. Une règle qui observe exclusivement cette première mesure doit commettre au moins 8 erreurs parmi les 16 mondes équiprobables appariés. La seconde mesure apporte ici une possibilité de distinction, non une garantie universelle.

## Périmètre exact et sensibilités
Le résultat principal est **complet sur le panneau prioritaire pré-outcomes**, et non sur le plan initial : 272/456 tableaux uniques natifs/F2 et 304/504 axes. Les deux analyses F3 univariées du plan initial, 456/456 profils chacune (912 calculs au total), ont été exécutées; elles sont conservées dans results, le panneau principal en extrait les mêmes hashes. Le changement de forme (plan initial) a donc F3 univarié seulement, pas le pipeline natif complet. Tous les résultats du panneau principal reposent sur 8 groupes latents, dont **4 réservés**, 2 familles développement et 2 familles nouvelles. Aucun modèle n'est adopté.
Rejeu complet F1/F2 non accéléré sur 2 DEV et le premier hash HELD autour : trois sorties exactement identiques. Rejeux échantillonnés supplémentaires : 56 matrices latentes exactes, 2 profils natifs et F2, 4 axes natifs et 2 profils/4 axes F3 par version, mêmes sorties hors temps d'exécution.

Sensibilité pré-définie de budget F2 autour seule (100 F2 enregistrés au checkpoint, 96 autour inclus dans le modèle ; 4 autres uniquement descriptifs). Le modèle ridge simple (1/28 erreur, NLL 0,12968) devient 0/28 avec NLL 0,04668 et IC de l'écart [−0,2350; +0,0271], donc gain non confirmé. Les arbres simples 0/28, NLL 0,30397, deviennent 8/28 et NLL 0,40192 avec le modèle enrichi. Aucun des deux ne satisfait les critères selon cette sensibilité; l'expérience complète est analysée séparément.

## Voie2 et qualification du panneau

272/272 profils F2 uniques exécutés (mode complete); 64 points, B_boot=B_iaaft=B_perm=3, stress étendu non exécuté: insuffisant pour valider une décision à 5 %.
Verdicts hypothèse de référence : {'pas de plateau': 241, 'indéterminé': 19, 'indéterminé (porte C4)': 12}. Plateaux D2 disponibles (existence seule, non qualification inférentielle): 22.
Porte C4 : {'NON_APPLICABLE_NON_POWERLAW': 218, 'PASS': 17, 'FAIL': 12, 'DEGRADED': 25}.

Relation T_log=(d−4) ln n vérifiée sur 336/336 références; n fixe donc pas d’information de classement indépendante de d. Le T_log est conservé dans les sorties mais n’est pas ajouté comme duplicata de d dans les modèles.

Diagnostics natifs, nombre évaluables sur 272 profils uniques : {'autocorr_lag1': 272, 'sample_en_vs_perm': 241, 'spectral_non_flat': 272, 'time_reversal_asymmetry': 272}.

## Validation sur les deux familles indépendantes (réserve)

### Origine trois classes (physique, instrument, aucun saut)
| Modèle fixé | Comparateur / ajout | Perte log (nats) | Erreurs | Alertes sur aucun saut |
|---|---|---:|---:|---:|
| ridge | simple | 0.12968 | 1/28 | 1 |
| ridge | simple+F1+F2 | 0.06202 | 1/28 | 1 |
| ridge | simple+F1+F2+F3_original | 0.06404 | 0/28 | 0 |
| ridge | simple+F1+F2+F3_candidate | 0.06227 | 0/28 | 0 |
| ridge | simple+F1+F2+F3_candidate+contradictions | 0.04991 | 0/28 | 0 |
| ridge | simple+contradictions | 0.02437 | 0/28 | 0 |

ridge: ajout complet vs simple Δlogloss -0.07977, IC bootstrap groupes 95 % [-0.23462;+0.03453], Δerreurs -1, Δalertes -1, grille exploratoire satisfaite: False. Ajout des contradictions après F1/F2/F3 R2 : Δlogloss -0.01236, IC [-0.03227;+0.00748], Δerreurs +0.

| Modèle fixé | Comparateur / ajout | Perte log (nats) | Erreurs | Alertes sur aucun saut |
|---|---|---:|---:|---:|
| trees | simple | 0.30397 | 0/28 | 0 |
| trees | simple+F1+F2 | 0.38220 | 7/28 | 0 |
| trees | simple+F1+F2+F3_original | 0.40873 | 7/28 | 0 |
| trees | simple+F1+F2+F3_candidate | 0.40414 | 8/28 | 0 |
| trees | simple+F1+F2+F3_candidate+contradictions | 0.41935 | 8/28 | 0 |
| trees | simple+contradictions | 0.34134 | 3/28 | 0 |

trees: ajout complet vs simple Δlogloss +0.11539, IC bootstrap groupes 95 % [+0.09381;+0.13881], Δerreurs +8, Δalertes +0, grille exploratoire satisfaite: False. Ajout des contradictions après F1/F2/F3 R2 : Δlogloss +0.01521, IC [-0.00084;+0.03194], Δerreurs +0.

### Origine physique contre instrument uniquement
| Modèle fixé | Comparateur / ajout | Perte log (nats) | Erreurs | Alertes sur aucun saut |
|---|---|---:|---:|---:|
| ridge | simple | 0.06127 | 0/8 | 0 |
| ridge | simple+F1+F2 | 0.09382 | 0/8 | 0 |
| ridge | simple+F1+F2+F3_original | 0.11363 | 1/8 | 0 |
| ridge | simple+F1+F2+F3_candidate | 0.11328 | 1/8 | 0 |
| ridge | simple+F1+F2+F3_candidate+contradictions | 0.19117 | 0/8 | 0 |
| ridge | simple+contradictions | 0.10146 | 0/8 | 0 |

ridge: ajout complet vs simple Δlogloss +0.12990, IC bootstrap groupes 95 % [+0.06240;+0.17284], Δerreurs +0, Δalertes +0, grille exploratoire satisfaite: False. Ajout des contradictions après F1/F2/F3 R2 : Δlogloss +0.07789, IC [+0.01208;+0.14370], Δerreurs -1.

| Modèle fixé | Comparateur / ajout | Perte log (nats) | Erreurs | Alertes sur aucun saut |
|---|---|---:|---:|---:|
| trees | simple | 0.31801 | 0/8 | 0 |
| trees | simple+F1+F2 | 0.39913 | 0/8 | 0 |
| trees | simple+F1+F2+F3_original | 0.41499 | 0/8 | 0 |
| trees | simple+F1+F2+F3_candidate | 0.41951 | 0/8 | 0 |
| trees | simple+F1+F2+F3_candidate+contradictions | 0.44882 | 0/8 | 0 |
| trees | simple+contradictions | 0.43429 | 0/8 | 0 |

trees: ajout complet vs simple Δlogloss +0.13081, IC bootstrap groupes 95 % [+0.10503;+0.15658], Δerreurs +0, Δalertes +0, grille exploratoire satisfaite: False. Ajout des contradictions après F1/F2/F3 R2 : Δlogloss +0.02931, IC [+0.00873;+0.04434], Δerreurs +0.

Les IC sont indicatifs (quatre groupes latents de réserve), non des preuves de généralité. Les erreurs sont évaluées au seuil de décision de classe maximale fixé, les scores probabilistes restent strictement distincts de l’exactitude. Le test préétabli exige des gains convergents des deux algorithmes; aucun choix rétrospectif du meilleur score ne permet l’adoption.

## Ablations de flux et résidus de contradictions

**ridge**
| Variante | Perte log | Erreurs |
|---|---:|---:|
| A | 0.38166 | 5/28 |
| B | 0.65625 | 6/28 |
| simple_both | 0.12968 | 1/28 |
| A_profile | 0.27537 | 4/28 |
| B_profile | 0.72434 | 5/28 |
| AA_profile | 0.25933 | 4/28 |
| BB_profile | 0.78306 | 5/28 |
| both_profile | 0.04779 | 0/28 |
| simple_raw_contradictions | 0.02437 | 0/28 |
| simple_residual_contradictions | 0.07842 | 1/28 |

Ajout résidus après simple : Δlogloss -0.05126, IC [-0.20016;+0.04630].

**trees**
| Variante | Perte log | Erreurs |
|---|---:|---:|
| A | 0.46507 | 8/28 |
| B | 0.48656 | 4/28 |
| simple_both | 0.30397 | 0/28 |
| A_profile | 0.55527 | 8/28 |
| B_profile | 0.56684 | 8/28 |
| AA_profile | 0.53456 | 8/28 |
| BB_profile | 0.57058 | 8/28 |
| both_profile | 0.43566 | 8/28 |
| simple_raw_contradictions | 0.33632 | 2/28 |
| simple_residual_contradictions | 0.37805 | 5/28 |

Ajout résidus après simple : Δlogloss +0.07408, IC [+0.05218;+0.10694].

Résidus calculables : 15120/15120 emplacements. Résidualisation Ridge α=10, cross-fit par groupe DEV, support/centrage sans labels sur DEV, aucune consultation HELD. Ce n’est pas une séparation physique de cause; teste l’information au-delà d’une représentation statistique simple. A/B solo comparables en coût d’observation; ajout B à A coûte davantage, AA/BB sont copies sans nouvelle information et non mesures réellement répétées.

## Sensibilité à la déduplication algébrique
456/528 relations non orientées conservées dans le modèle de sensibilité (atlas brut inchangé). C3=LevinaBickel et C4=SpectralDimension supprimés comme nœuds d’ancre dupliqués, comparaisons de C1/C2 à leurs contributeurs directs exclues.
- ridge, Δlogloss ajout de contradictions dédupliquées après profils : -0.00577, IC [-0.02011;+0.00743], Δerreurs +0.
- trees, Δlogloss ajout de contradictions dédupliquées après profils : +0.00802, IC [-0.01922;+0.02784], Δerreurs +0.

## Analyse secondaire exploratoire des quatre propriétés de générateur
Décidée après le constat F1 toutes saturation; les labels sont propres aux générateurs, pas les quatre classes physiques universelles. Test seulement 16 cas réservés (4 groupes).
- ridge / simple: perte 0.97468, erreurs 3/16.
- ridge / native: perte 0.35994, erreurs 3/16.
- ridge / contradictions: perte 0.33613, erreurs 3/16.
- ridge / simple+native+F2+F3+contradictions: perte 0.13913, erreurs 0/16.
- trees / simple: perte 0.69058, erreurs 2/16.
- trees / native: perte 0.67721, erreurs 4/16.
- trees / contradictions: perte 0.79603, erreurs 2/16.
- trees / simple+native+F2+F3+contradictions: perte 0.51594, erreurs 1/16.

## Décision
Conserver C1–C4 et les trois outils inchangés. L’atlas permet d’objectiver des désaccords fortement dépendants du générateur et du support, et de distinguer une incompatibilité de qualification d’une conclusion négative. Il ne démontre ni une nouvelle phase physique, ni une classe supplémentaire, ni une capacité universelle de distinguer la source d’un gain. Le nombre de groupes, le caractère simulé du banc et les faibles budgets F2 empêchent une adoption confirmatoire. Toute augmentation de complexité doit démontrer un bénéfice indépendant contre les comparateurs physiques et statistiques simples.

**Conclusion spécifique sur la théorie :** les oppositions inter-estimateurs peuvent contenir une structure utile pour reconnaître les propriétés de générateurs construites ici (analyse secondaire), même lorsque F1 renvoie toujours saturation. En revanche, leur ajout à un comparateur physique simple pour distinguer l'origine d'une perturbation n'est pas robuste aux algorithmes, et la qualification sous R2 reste limitante. Cela motive une étude plus ciblée de l'information conditionnelle avec indépendance et support, non une retouche du seuil 4.

## Reproductibilité finale
Les 16 fichiers de synthèse rejoués dans un dossier de travail frais concordent exactement à l'octet près (`priority_results/replay_analysis.json`, SHA-256 archivé et SHA-256 du rejeu par fichier) : sorties F3 filtrées, axes, atlas JSON/NPZ, différences de flux, modèles, ablations, résidus, déduplication et analyse secondaire. Le test `replay_samples.json` complète le rejeu par appels des moteurs natifs eux-mêmes; tous les 272 F2 n'ont pas été recalculés intégralement une seconde fois sans accélération (coût), seuls les profils pré-spécifiés. Toutes les données sont synthétiques, générées ici; aucun jeu externe ou dépense. Vérifier le manifeste SHA-256 pour l'intégrité de chaque fichier livré. Les fichiers de théorie et outils d'origine gardent exactement leurs SHA-256 gelés.
