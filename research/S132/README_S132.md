# S132 — Atlas des références critiques conditionnelles

**Statut :** recherche exploratoire, avec résultats algébriques, simulations pré-gelées, audit de logiciel et données physiques réelles qualifiées séparément. Aucune universalité physique de 4, de R variable ou des 29 estimateurs n'est établie. La formule originale TLog=(d−4)ln(n), les 29 estimateurs historiques et C1–C8 sont préservés. C9–C10 restent des rôles candidats de qualification.

![Atlas théorique et coût d'acquisition synthétique](visuals/S132_atlas.png)

## A — Référence déduite du couplage

Pour une action gaussienne à dispersion isotrope |k|^a et un terme scalaire local φ^p (p>2), le comptage dimensionnel donne le degré canonique $y_p=pa/2-(p-2)D/2$. La tension opposée au flot canonique est

**R_RG=pa/(p−2), T_RG=(p−2)/2·(D−R_RG)ln(b)**,

où b est un rapport intrinsèque de longueurs, non le nombre d'observations. Pour a=2 et p=4 la structure de la formule originale est obtenue exactement. En a=2 : p=3 donne R=6, p=6 donne R=3, p=8 donne R=8/3. p impair n'implique pas une action scalaire réelle bornée ; les modèles cubiques et les multicriticités ont leurs hypothèses spécialisées. Une interaction sextique exige la qualification des couplages d'ordre inférieur ; le terme quartique peut être pertinent. Pour m axes quartiques et D−m axes quadratiques, la référence spatiale de φ⁴ devient 4+m/2.

Atlas 2 070 cas rationnels, 955 références non entières incluant opérateurs à dérivées h ; 502 désaccords du signe vs D_eff−4, 264 oppositions strictes. Dans le sous-ensemble h=0 : 690 cas, 375 références non entières, 149 désaccords et 73 opposés. L'IR gaussien lui-même peut diverger en faible dimension ; la dimension critique supérieure est distincte d'une dimension critique inférieure. Une marginalité canonique n'impose aucun logarithme du flot complet : dans l'EDO testée, le signe du coefficient quadratique peut induire décroissance logarithmique, constance, ou pôle (108 évaluations, 102 finies, 6 pôles). 
Simulation 1 734 groupes/55 488 lectures. Acquisitions G/K/F distinctes de la mesure Y, tailles et paramètres réservés, comparateurs à budget de lecture déclaré égal.

| MAE absolue de pente Y reçue | HELD iso (240) | HELD aniso (174) |
|---|---:|---:|
| Canonique renseigné | .01501 | .01475 |
| Référence 4 fixe | 3.60296 | 2.00126 |
| R libre unique DEV | 3.51623 | 1.72166 |

414/414 couvertures du degré canonique, 400 signes corrects, 14 abstentions. Une anomalie de champ cachée donne 16 erreurs parmi les signes bruts mais la mesure F incompatible provoque le refus canonique 240/240. Une dérivée cachée cause 22 faux signes parmi 238, même avec F ; Y contredit alors le modèle dans 240 cas. Une dérivée déclarée restaure la couverture. Un gain caché sur Y crée 240 contradictions sans modifier le degré physique latent. Trois portes conditionnelles passent, mais les hypothèses du générateur sont spécifiées. 55 420 assertions, 1 032 LP, 1 440 poison Y, 4 sorties exactes au rejeu. Audit croisé racine 70 403 contrôles Decimal et rationnels.

[Rapport A](A/README_S132_A_FR.md) ; sources primaires [multicritical hypercubic](https://arxiv.org/abs/2104.03118), [Ising/percolation à longue portée](https://arxiv.org/abs/1204.1180), [points de Lifshitz](https://arxiv.org/abs/cond-mat/0308483).

## B — Les 29 estimateurs, références non-4 et criticité rare

Processus gaussien stationnaire synthétique à covariance scalaire fondée sur un spectre radial, retour idéal P(t)~Γ(r+1)t^(-r), r=D/a. Le moment d'ordre 1 est marginal pour r=2, donc référence radiale D_c=2a et dimension spectrale d_s=4, pas dimension d'immersion universelle. D=1 à 10 et 3,5/4,5/5,5/6,5 ; a varie et de nouvelles valeurs sont réservées. 242 flux, 226 groupes, 726 demandes/702 F3, 21 054 slots ; 48 représentations/96 fits. CSD/direct fort, 29 individuels, 15 combinaisons des familles historiques, signes micro/méso/macro. C1/C4 proxys directs distincts. HELD Brier (somme/3) LR BASE .14886→+29 .15030 ; ET .14540→.14621. 0/3 portes conjointes, signes supplémentaires pas meilleurs. Les quatre cas critiques marginaux sur 56 ne sont prédits comme marginaux par aucun modèle appris principal. Le comparateur de vraisemblance gaussienne correctement spécifié, à mêmes 128 points, en reconnaît 3/4 avec classes équiprobables (balanced accuracy .627 vs .456/.423 pour BASE LR/ET). Post-résultat, pondérer PHYS par les proportions DEV réduit le Brier à .10111 HELD/.11496 TRANSFER mais efface la classe rare (0/4). C'est une alerte précise contre l'optimisation du score global ; pas une adoption confirmatoire.

Diagnostic exploratoire supplémentaire : tous les 63 sous-ensembles signés des six rôles C1–C6, 126 fits, choix exclusivement CAL. C1+C4 donne LR .14694 et ET .14212 vs six rôles .15342 et .15113. Le gain local ne démontre pas une meilleure reconnaissance de la marginalité. Sous nul marginal apparié, 292 montées et 288 baisses sans changement du paramètre. Huit paires d'alias exacts : quatre de même ratio et références radiales distinctes, quatre d'erreur instrumentale cachée avec labels différents ; aucune méthode sur le même signal ne peut distinguer ces alias. 98 cellules exactes de retour/980 contrôles, 50 007 assertions, neuf preuves reproduites à l'octet près. Audit croisé racine 3 302 contrôles, 5 120 points de quadrature indépendante de covariance, six réévaluations de vraisemblance réservées.

[Rapport B](B/README_S132_B_FR.md).

## C — Même référence, mécanismes différents et acquisition complémentaire

Catalogue synthétique 36 états, RG quartique vs réponse spectrale (R=2,5/4/4,5/5,5), 64 groupes et 2 304 mondes. Les paramètres auxiliaires D+A+B+Q ne départagent aucun mécanisme ; D+S identifie R dans 36/36 **états de ce catalogue** mais le mécanisme seulement 14/36. D+A+B+Q+S conserve quatre paires inter-mécanismes indiscernables au profil exact. Une réponse idéale à une variation d'amplitude H les sépare conditionnellement, sans démonstration de causalité observationnelle. D+S+H rend uniques les cinq réponses projetées (pas nécessairement chaque ligne latente). Qualification rationnelle U/L/K, catalogue ouvert et métadonnées distincts. Budget max 16 lectures et 1 200 unités incluant planification.

| Politique HELD | Questions conjointes correctes/1152 | Coût moyen |
|---|---:|---:|
| Fixe DASH | 82 | 800 |
| Fixe DSH | 136 | 620 |
| MC8 | 242 | 874,75 |
| Greedy exact local | 227 | 1 036,8 |

Toutes réponses certifiées nominales correctes ; les abstentions restent majoritaires. MC8−DASH +13,89 points, IC98,75 [11,55;16,41]. Greedy−DASH +12,59 [9,72;15,45]. Les priorités spécifiques REF/MECH ne passent pas, 2/4 portes. MC8 vs greedy +1,30 point en analyse secondaire (IC95 non ajusté [.087;2,691]). Une mesure supplémentaire H peut détruire K si elle est large : U ne s'élargit pas mais le certificat conjoint peut devenir impossible. Sous gain H caché, MC8 6/144 faux certificats ; hors catalogue 1/144. Calibration 32/32 HELD, 4/16 stress. Le plan gelé contraint à quatre acquisitions, aucune règle STOP ; une acquisition O à score non positif est choisie 396/1152 fois par MC8 plus tard dans le plan. Ne pas assimiler cette convention à un bénéfice du MC et tester ultérieurement l'arrêt optimal. 849 800 assertions, 32 appels V3.6.5, quatre replays byte-exacts, contre-audit ciblé 8 684 assertions.

[Rapport C](C/README_FR.md).

## D — Données physiques : géométrie et transport près d'une paroi

[Fares et al., PNAS 2024](https://doi.org/10.1073/pnas.2411956121), huit trajectoires holographiques XYZ, dépôt auteur MIT commit ede81a40caa03d8af578c29dbbc6048f0641d382. Un pilote exclu, trois dates DEV/trois HELD, sept trajectoires/1 803 957 positions. Cadence déclarée 50/100/200 Hz selon noms et code, timestamps individuels absents. Pas de reconstruction de temps, de changement de phase daté ni de validation externe ; les axes sont mesurés par le même dispositif. Sept retards .02–1.28 s, demi-largeur de boîte .08 µm, calibrage 40 % et évaluation 60 % disjoints au sein de chaque trajectoire (pas apprentissage transféré de DEV vers HELD). Les paires de déplacements chevauchent, pas d'IC IID.

R0 refuse les quatre DEV avec zéros de padding. Trois dates HELD : zéro des neuf vues satisfait la condition asymptotique de petite boîte. MAE de probabilité : gaussien de boîte finie XY .06549/XYZ .02125 contre puissance R4 .23138/.19429 ; en Z, puissance libre .16010 vs gaussien .19214. Il s'agit d'un résultat descriptif de transport fini, pas de test de TLog à 4. R1 exploratoire distinct conserve R0 et enlève seulement 315 802 lignes terminales XYZ exactement nulles documentées comme padding ; 4/4 DEV restaurées, mais toujours 0/9 vues HELD qualifiées asymptotiques, résultats HELD inchangés. Une seule vue DEV franchit la garde. Pas de comparaison prédictive forcée des 29 faute d'endpoint indépendant et de suffisamment de groupes. 22 R0 + 42 R1 assertions ; rejeux exacts. Audit croisé : 93 contrôles brut local, SHA des 8 sources, padding et score agrégé indépendant ; aucune trace ou sortie individuelle redistribuée.

[Rapport D](D/README_D.md) et [provenance](D/SOURCES.md). NO-GO pour référence physique non-4 confirmatoire ; progrès dans le contrat de résolution.

### D2 — À la demande de pousser le cas physique plus loin (rétrospectif)

Même source déjà consultée : 5 demi-largeurs 10/20/40/80/160 nm, 7 retards, 3 projections, 735 cellules sur sept trajectoires. Résolution spatiale nominale rapportée ≈20 nm, aucune incertitude de déplacement par axe indépendamment qualifiée ; r≥40 nm simple écran. Huit blocs contigus et paires aux extrémités disjointes, dispersion descriptive. HELD 21/315 cellules franchissent les trois écrans petit-box, comptage ≥20 et largeur ≥40 nm, un seul profil long XY à 40 nm sur 45 franchit l'écran plateau. DEV 51/420 et 2/60 profils. Les pentes XY moyennes aux demi-largeurs 40/80/160 nm sont 1,0523/.9254/.6035, les pentes XYZ 1,2946/1,0932/.6582 et Z .2980/.1962/.0604. Les mêmes trajectoires donnent donc des pentes apparentes très différentes suivant la mesure, sans changement nécessaire du mécanisme. Aucun profil XYZ HELD ne satisfait toutes les conditions à quatre lags.

Le comparateur empirique à chaque lag du préfixe (coût/degrés de liberté supérieurs à celui du calibrage à un seul lag) obtient une MAE agrégée .006871 contre .058310 produit gaussien, .058309 covariance complète et .058370 dérive, gain sur 14/15 cellules HELD. Même instrument, calibrage local, pas de validation externe. La correction de covariance change au plus 0,0000192 par cellule, l'ajout de dérive au plus .000308. Cela suggère d'étudier la loi de transport dépendante de l'échelle, plutôt que d'imputer tous les écarts aux corrélations linéaires. Les causes physiques et instrumentales restent non séparées.

Moments fractionnaires q=0,1/2,1,2 : contributions estimées aux trois bandes dyadiques .16–1.28 s par trapèzes aux extrémités. Pour D=3 brownien idéal et q=1/2, le rapport de bandes vaut 1 ; **aucun profil XYZ HELD n'est qualifié**, donc aucun verdict physique de marginalité. Pas de choix de q après calcul des ratios. R0 quadrature 16/24, 38 avertissements ; R1 32/48 et bornes standardisées ±9, aucun avertissement, différence MAE max 3,35e−15 et gardes identiques. 1 491 assertions par version, 360 moments, 541 contrôles croisés indépendants de taux, non-chevauchement et écrans. Rejeux exacts. [Rapport D2](D2/README_D2.md).

## E — Candidate logicielle V3.6.6 : provenance et conflit explicites

Correction ciblée issue du témoin S131-E : l'ensemble historique non exclu et l'ensemble possible du contrat C9 peuvent différer, mais MC/C10 historiques continuaient à exposer des résultats calculés seulement sur le premier. Le nouveau bloc opt-in de sortie decision_scope_alignment, activé exclusivement quand le contrat d'incertitude est demandé, expose les ensembles comparés, les différences, les inconnus, la complétude du catalogue et la qualification de décision. Les sorties MC, class_mc et le menu C10 portent une annotation explicite de leur ensemble de conditionnement historique. Les anciens résultats, décisions et valeurs restent intacts. Les qualifications d'observation C9 par coordonnée sont globales au catalogue ; les vues sources et le fait que la vue courante l'ait effectivement examinée sont signalés séparément (correction R1 après contre-revue R0, conservée).

Sur 576 vues S131, 62 conflits de portée, 98 inconnus communs, 64 catalogues de complétude non établie, 352 concordances conditionnelles non certifiées. 182 parités actives avec l'ancien moteur après retrait exclusif des nouvelles clés, 144 parités inactives exactes, 1 260 qualifications C10 et 1 260 provenances contrôlées. Nouvelles sorties ne calculent ni probabilités physiques ni causalité et n'imposent pas une nouvelle décision ; pas de nouveau moteur, ni nouvelle route. La formule canonique R=pa/(p−2) n'est volontairement pas incorporée, car sa sémantique mécanistique doit encore être qualifiée auprès de données réelles et distinguée de R_q.

**V3.6.6 candidate logique/logicielle :** 1 203 848 octets, SHA-256 6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca ; parent V3.6.5 a5dcc2ec…12ce4 conservé. 25 sections, 20 inchangées, théorie historique et registre des 29 exacts. 393/393 complets, 344/344 unifiés, 11 nouveaux ; 6 057 assertions externes, 3 679 régressions S130, rejeux exacts ; audit croisé de l'entrée CLI 84 assertions, uniquement 24 clés ajoutées dans le témoin, parité inactive exacte. R0 archivée à part, R1 qualifié, un job GitHub CI ajouté sans modification des jobs historiques et du verrou de dépendances, vérification locale standalone 344/344.

[Guide V3.6.6](E/README_FR.md) et [source autonome](E/TLog_V3_6_6_Universel_Candidate.py). Logiciel candidat, pas promotion scientifique.

## F — Théorème conditionnel : le lien entre moments de retour et couplage

Opérateur séparable anisotrope E(k)=Σ c_i|k_i|^(a_i), poids ∏|k_i|^(β_i), β_i>−1 ; H=Σ1/a_i, B=Σβ_i/a_i. Le retour continu non coupé vaut C t^(−H−B). Le moment q≥0 est marginal si H=q+1−B. Le comptage canonique d'une interaction φ^p sous la même dilatation anisotrope donne H_RG=p/(p−2). Les deux frontières coïncident exactement si **q=2/(p−2)+B**. Sans pondération et avec a=2, p=3/4/6/8 donne les couples (R,q)=(6,2),(4,1),(3,1/2),(8/3,1/3). Ce n'est pas une identité des mécanismes physiques ni une justification de la substitution d'un estimateur fractal à D. L'exposant cinétique statique et celui du retour dynamique doivent être mesurés et comparés indépendamment. Un gap positif rend tous les moments finis.

6 000 comparaisons exactes des orientations de tensions : 4 420 identiques, 1 134 opposées, 446 avec un seul nul. q de concordance admissible dans 827/1000 profils, négatif dans 173. 15 444 assertions, 80 intégrales indépendantes de chaleur et 180 moments, rejeu exact. Audit croisé F 59 420 assertions et quadratures alternatives : aucune erreur bloquante.

[Preuve et banc F](F/README_FR.md).

## G — Rapprochement avec les expériences de tricriticité

Cinq notices primaires de mesures physiques : FeCl₂ (magnétisation et corrections logarithmiques rapportées), hélium 3/4 (pression osmotique/susceptibilité, ralentissement de séparation, épaisseur de film). Les mesures de susceptibilité admettent selon les auteurs une ambiguïté log vs faible puissance. TLog n'a pas été testé par ces études ; les données brutes n'ont pas été qualifiées. Ne pas compter le rapport doctoral et la publication du même dispositif comme réplications indépendantes. Proposition de protocole prospectif, incluant dispersion, paramètres d'ordre, contrôle externe, réponse et dimension. [Rapport G](G/README_FR.md). 

## Conclusions

Le progrès est de **déduire** la référence dans un modèle supposé puis de vérifier l'applicabilité du modèle, plutôt que de calibrer D ou R sur l'événement recherché. L'universalité éventuelle peut concerner la procédure et une forme de tension conditionnelle, pas nécessairement la valeur 4 ni l'équivalence physique des signes entre mécanismes. Les calculs exacts et les études primaires rapprochent d'une hypothèse physique testable ; seules des observations indépendantes, réservées et comparables permettront de la confronter au réel. La V3.6.6 candidate corrige un problème logiciel séparé de cette théorie, pas une loi physique.

D2 est une extension rétrospective autorisée ensuite, sans nouvelle réserve et distincte de D.

Publication : preuves originales synthétiques, code, manifestes, provenance publique et agrégats physiques. Pas de redistribution de trajectoires tierces ni d'enregistrements individuels, y compris dans la sauvegarde privée. Les anciens fichiers et versions restent vérifiables. Les assertions se recouvrent et ne sont pas des échantillons indépendants.
