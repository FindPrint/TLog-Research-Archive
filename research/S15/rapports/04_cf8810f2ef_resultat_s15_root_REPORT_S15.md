# F25-S15 — Cartographie multiscalaire des contradictions et de l'information résiduelle
**TLog V2.5.0 expérimental — TagPrint / Zackary Drasse-Ménard**

## Question scientifique
Une contradiction n'est pas un régime physique en soi. On teste si le désaccord conditionnel entre observations contient une information utile sur la dynamique ou sur la fiabilité de la mesure. Les résultats négatifs sont conservés, sans réajuster les seuils après consultation des réserves. L'interprétation n'est pas la même lorsque l'on compare deux grandeurs physiquement homogènes, deux indicateurs hétérogènes ou une ancre et ses constituants.

La nouvelle couche est une **description relationnelle**, pas une cinquième classe. C1 saturation, C2 criticité, C3 divergence et C4 null restent les quatre classes théoriques. Les ancres historiques effectivement calculées sont C1 plancher, C2 soutien HL, C3 primaire Levina–Bickel et C4 dimension spectrale qualifiée. Les témoins C4, dont Hurst, sont distincts de cette dimension, et ne constituent pas en eux-mêmes une preuve de chaos ni d'attracteur étrange.

### Limite d'identifiabilité et information
Si R = f(X) est un profil des contradictions déterministe à partir du registre brut X et de paramètres gelés, alors R ne crée pas d'information indépendante sur la vérité Y conditionnellement à X complet. Il peut néanmoins représenter l'information sous une forme plus exploitable par un modèle fini, et renseigner sur la perte d'information d'un **résumé** A(X). Pour des contrastes simples r_ij = z_i − z_j, r_ij = −r_ji et r_ij + r_jk + r_ki = 0. Un nouveau contraste dérivé de ces seules différences ne prouve pas une interaction physique irréductible. Les résidus directionnels calibrés dans cette campagne ne sont pas nécessairement antisymétriques, parce que les deux modèles conditionnels sont distincts; cette asymétrie n'établit pas la causalité. Il faut confronter les profils à des vérités indépendantes, des interventions et des contrôles nuls. Pour des mesures complètement identiques et des vérités opposées, aucune décision fondée seulement sur ces mesures ne peut résoudre l'ambiguïté.

## A. Carte exhaustive synthétique — nouveaux calculs
Protocole et code gelés avant calcul. 32 trajectoires de 512 points: 16 développement, 16 réservées, deux par mécanisme dans chaque lot. Régime stable AR, racine unitaire (neutre, pas un système critique universel), instabilité AR, IID (témoin nul, non équivalent à toute la classe C4), stable→instable, stable→neutre, saut de gain instrumental, ajout de bruit. Innovations gaussiennes développement et Student t5 de variance appariée réservées; aucune séparation instrumentale par ajustement postérieur. Deux tailles (64,128), cinq fenêtres par trajectoire et taille (avant éloigné, avant proche, pendant, après proche, après éloigné). 320 fenêtres fixes + 30 sélectionnées rétrospectivement autour de seuils natifs admissibles = **350** profils. Les seuils de vérité viennent de la génération, les seuils détectés natifs sont conservés séparément. 64 scans natifs time→signal et sens inverse, 19 substituts; la p-valeur minimale est 0,05, pas de preuve confirmatoire sur plusieurs scans.

9 529/10 150 champs disponibles (le registre contient 28 numériques et SpectralRegime catégoriel); 1 383/1 400 diagnostics disponibles. Seulement 103/350 ancres C4 spectrales qualifiées, donc ne pas confondre C4 manquante avec une valeur zéro. Voie 1 équivalente calculée depuis la batterie (346 saturation, 3 divergence, 1 criticité): les sorties F1 ne constituent pas une vérité physique. Quatre voies 2 natives (n64, B=3/3/3, stress activé, p minimale 0,25) sur témoins de développement, aucune n'obtient un plateau. Les autres voies 2 approfondies ne sont pas revendiquées. Aucun seuil ref4 n'est adopté comme régime physique.

### Relations orientées
33 champs: 29 estimateurs/champs + 4 ancres. 406 paires estimateur-estimateur (812 orientations), 116 estimateur-ancre (232 orientations) et 6 ancre-ancre (12 orientations), soit 1 056 modèles directionnels par longueur. Calibrage indépendant par longueur sur développement: médiane et dispersion robustes; régression Theil-Sen pour les valeurs numériques; surprise probabiliste catégorielle sans coder SpectralRegime comme dimension ordinale. Les cas non estimables restent N/A. Une ancre est réellement recalculée sans l'estimateur comparé, dans les deux sens, pas une simple soustraction entre mesures incompatibles. Les résidus signés sont conservés, mais le seuil |z|≥3 est descriptif, non une significativité corrigée. Les fenêtres ne sont pas des réplications indépendantes.

Sur 178 profils réservés, 187 968 relations prévues, 159 947 résidus/surprises disponibles, 153 560 résidus signés calibrés, 9 517 dépassements descriptifs. Les résidus catégorie-cible sont des surprises, sans signe. Les 12 orientations d'ancres et les interactions 3/4 ancres conservent les supports manquants. Les interactions de profils testées dans la branche fiabilité ne sont pas assimilées aux seuls comptes d'alertes simultanées.

### Résultats avant/pendant/après
Fraction de dépassements parmi les relations signées disponibles, fenêtres n128 des témoins réservés (deux trajectoires par mécanisme; descriptif uniquement):

| Mécanisme | Avant éloigné | Avant proche | Pendant | Après proche | Après éloigné |
|---|---:|---:|---:|---:|---:|
| Stable | 3,82% | 2,16% | 1,02% | 0,24% | 0,90% |
| Stable→instable | 0,36% | 0,48% | 10,26% | 16,83% | 16,57% |
| Stable→neutre | 0,54% | 2,22% | 13,13% | 5,77% | 5,54% |
| Gain de mesure | 0,24% | 4,01% | 8,62% | 0,66% | 0,42% |
| Bruit de mesure | 0,30% | 0,48% | 8,33% | 0,36% | 0,36% |
| Instable inchangé | 14,03% | 21,29% | 25,97% | 30,48% | 32,50% |
| Neutre inchangé | 4,97% | 4,87% | 7,36% | 6,08% | 15,08% |
| IID | 3,29% | 0,84% | 2,46% | 1,62% | 2,81% |

**Hypothèse intéressante:** la persistance peut être plus discriminante que le pic de contradiction. **Contre-exemple:** une dynamique instable sans changement de paramètre produit des désaccords persistants; donc ils n'impliquent pas une rupture. Sur n64 la forme change sensiblement (gain ou bruit de mesure autour du seuil ≈1,93/1,98%, stable→instable 3,36% puis 9,10/13,02%). Pas de seuil opérationnel adopté; besoin de réplicats et comparaison égale avec profils bruts.

### Ablation native (160 fenêtres fixes réservées)
C1: retirer Higuchi change 80 ancres, DFA_Dim 58, Sevcik 22. C2: retirer InformationD1 ou TwoNN change les 160; retirer VisibilityGraph change 158. C3 primaire: retirer LevinaBickel invalide 160/160; C4 spectrale: retirer SpectralDimension invalide les 44 valeurs disponibles. Une ancre singleton ne fournit pas un témoin indépendant de sa propre entrée. Les autres témoins peuvent être utiles sans modifier l'ancre primaire. Toutes les suppressions, y compris sans effet, sont conservées. Les ajouts et combinaisons sur mêmes données sont évalués par la branche fiabilité.

### Inversion de signe
160 appariements de même centre entre n64/n128. Trois inversions de signe, toutes dues à d traversant 4; aucune due à ln(n)>0 seul. Décomposition
Delta T = (d_b−d_a) ln(n_b) + (d_a−4) ln(n_b/n_a),
erreur numérique maximale 1,4211e−14. À n fixe, T est une transformation affine strictement croissante de d. À n variable, l'amplitude et le classement entre observations peuvent changer, sans ajouter une mesure indépendante à (d,n).

## B. Ising classique
Banc exact de bandes infinies à largeur périodique finie (matrice de transfert), sans problème de mélange MCMC. Les bandes finies ne présentent pas la singularité du modèle thermodynamique 2D. Largeurs 3–6, deux grilles, 1 032 points physiques, six flux. Pics Cv largeur 3→6 = 2,16836, 2,20938, 2,23398, 2,24219, comparés au Tc∞ connu ≈2,269185. Erreur absolue moyenne held des pics Cv ≈0,03134; seuil natif global ≈0,40860, local ≈0,21839 (correction densité local ≈0,19529). Les seuils triés par une variable non monotone correspondent à plusieurs températures; ne pas les interpréter comme des ruptures temporelles.

784 scans orientés, 864 fenêtres prévues, 648 effectivement calculées, 216 N/A (bord, non compacté). C4 dimension spectrale 0/648; témoins distincts. C2 peut atteindre 548,7 sur des courbes analytiques lisses; ce n'est pas une dimension physique. Sur 24 profils de référence Tc en réserve grille uniforme, 24/24 présentent un désaccord directionnel des ancres disponibles (C1–C3), 21/24 selon les profils de classes. Sur grille densifiée 24/24 et 22/24. Aucun contraste complet des quatre ancres physiques n'est disponible. La persistance directionnelle commune grille 196/336 (58,33%), entre échelles 95/132 (71,97%). Les ancres LOO natives sont recalculées et vérifiées 2592/2592; retirer TwoNN entraîne C2 N/A sur 283/648 et changement sur 365/648. 31/68 calibrages de profils seulement sont valides. Tous les autres sont N/A, sans imputation.

## C. Ising quantique
Simulation Hamiltonien transverse à bords ouverts; g=1 point critique thermodynamique, chaînes finies lisses. 774 lignes physiques, six balayages L6/L8 dev, L10/L12 held uniformes et recalculés sur grille déformée, sept flux. 252 scans orientés, six multivariés, 141 fenêtres uniques dont 135 physiques et six contrôles. 2 648/3 780 champs numériques, 440/540 diagnostics, C4 native 0/135 ; profil C4 séparé disponible 66/90 fenêtres physiques held et 34/45 dev. La voie 1 donne Tlog +52,409 et +52,658 sur Mx n40 centré g=1 aux L6/L12; les deux voies 2 strictes (B3, stress off) concluent aucun plateau. Valeurs décrivant un balayage et non une divergence physique.

Le maximum absolu médian des différences de profils held vaut 1,77. À g=1 sur Mx, avant en n40 = 8,191, centre =1,052; en n24 avant=1,262 et centre=0,967; en n64 avant=3,587 et centre=1,947. La contradiction apparente ne persiste pas avec la fenêtre. 48 paires uniformes/déformées: différence absolue médiane 0,6901, extrêmes signés −7,186/+7,493. Au même intervalle physique mais nombres de points différents, C2 varie de 1,6679 en médiane absolue (max10,053) alors que C1 et C3 varient de ≈0,00555/0,00671. Quenches appariées, variation C2 absolue médiane 0,9653 à durée fixée et 0,6869 à n fixe; 16/16 fenêtres stationnaires correctement non estimables. Ni anomalie quantique nouvelle, ni DQPT, ni intrication démontrée.

Rejeu principal natif quantique: 141/141 fenêtres identiques, empreintes axes/mapping/plan inchangées. Contrastes signés par classe ≠ véritables scans natifs; complément roulant séparé.
Complément roulant : 138/138 fenêtres (22 réutilisées, 116 nouvelles), 144 scans de classes global/local véritables, 36/72 ancres natives calculables et 72/72 profils exploratoires calculables sans imputation, scaler principal gelé. 222/672 diagnostics sur trajectoires d'estimateurs. Contrôles et roulant audités, non rejoués indépendamment.

## D. Test indépendant de l'information sur la fiabilité
96 cas synthétiques indépendants, 36 apprentissage, 12 calibration, 48 test hors familles, 24 défauts A instrumentaux en test. Observations A/B appariées, trois époques, 624 appels natifs incluant huit paires d'ambiguïté, n64/96 équilibrés. La cible est un défaut instrumental injecté, pas l'instabilité du système. Contrastes par classe, résidus leave-one-field-out du profil robuste (distinct des ancres natives), direction, persistance et interactions de trois classes; même budget de données. 81 modèles : références simples, profil brut, contradictions, toutes 15 combinaisons de classes, 29 ajouts et 29 retraits, C4 indirecte et comparaison d/T avec log n contrôlé.

| Variante | Brier (plus bas = mieux) | Décisions à seuil gelé | Erreurs à seuil gelé | Erreurs sur 24 décisions à couverture égale rétrospective |
|---|---:|---:|---:|---:|
| Référence simple | 0,25226 | 19 | 6 | 8 |
| Référence + profil brut complet | 0,40864 | 24 | 12 | 12 |
| Référence + contradictions | 0,40387 | 34 | 16 | 12 |
| Référence + profil + contradictions | 0,43207 | 29 | 15 | 13 |
| C4 indirecte | 0,40466 | 26 | 12 | 10 |

Delta Brier combiné−base +0,17981, IC97,5% [+0,04058 ; +0,33042]. Delta combiné−profil brut +0,02344, IC97,5% [−0,05512 ; +0,10910]. Aucun des deux critères principaux d'adoption satisfait. Les deux références ont des difficultés en transfert; le banc ne valide aucune nouvelle règle de décision. Distinguer information descriptive et amélioration prédictive.

d seul (avec log n) Brier 0,25031; T avec mêmes covariables 0,23978, interaction explicite d×log n 0,25358 : exploratoire, aucune adoption. Les huit paires aux observations conjointes exactement identiques mais vérités opposées donnent des scores identiques pour tous les modèles : erreur minimale 50% sur ce banc ambigu pour une décision binaire déterministe. Ce résultat impose l'abstention ou une information complémentaire, pas un meilleur ajustement de la même mesure.
Sur 29 ajouts individuels, neuf réduisent localement Brier vs base (meilleur Sevcik −0,02487); 18 retraits améliorent vs combiné (meilleur GraphDimension −0,04003), comparaisons multiples exploratoires, sans confirmation ni sélection post-hoc. C1 seule avec référence/contradictions : Brier 0,26453, 8 erreurs/24 couverture rétrospective égale. Rejeu cache 104 cas, 624 profils préservés, 81 ajustements, seuils, scores, métriques et contrôles de vérité/absence de fuite identiques. La batterie n'est pas recalculée lors de ce rejeu cache.

## E. Reproductibilité et décision
Cartographie synthétique : seconde exécution native complète 8/8 fichiers (brutes, axes, profils, calibrages, résidus, résumé, persistance, Tlog) identiques à l'octet; 4/4 F2 natifs à faible budget eux aussi reproduits à l'octet. Audit séparé : 350 profils et tous les retraits singleton, 187 968 orientations avec leur sens inverse, 16 profils recalculés directement avec F1 native, deux cas de scans natifs recalculés, cinq fichiers de cartographie + données régénérées exacts. La vérification d'empreintes est indépendante de la seule comparaison textuelle de rapports.

Ising classique : huit voies1/2, budget 9/9/9, stress non exécuté; voie1 5 saturation / 3 divergence, voie2 7 pas de plateau / 1 indéterminé. Deux doublons de partition de calcul concordent exactement. Rejeu physique exact, 784 scans recalculés, 4/4 sorties de reprise identiques, 4/4 dérivés exacts; une seule batterie classique recalculée durant ce rejeu (les 647 autres relues depuis checkpoints documentés). Quantum principal 141/141 exact; roulant et contrôles audités seulement. Fiabilité : rejeu cache exact. Pas de validation externe ou de données d'acquisition nouvelles dans S15.

### Verdict
1. La carte des contradictions apporte une **lecture supplémentaire des profils**, en particulier leur localisation et leur persistance autour de seuils connus.
2. Ce banc ne démontre pas que cette représentation améliore la décision, ni que les contradictions observées constituent une nouvelle classe. On préserve les quatre classes et les échecs.
3. L'écart entre mesures peut être causé par un changement réel, une nuisance instrumentale, un changement de grille, une limite d'estimation ou une dynamique inchangée. La distinction requiert des interventions ou des témoins indépendants.
4. La prochaine expérience recommandée est un banc apparié, à budget identique, avec une signature de **persistance et transport du désaccord** gelée avant test : même trajectoire, gain/bruit instrumentaux temporaires et durables, vraies transitions temporaires et durables, absence de transition avec dérive lente, et mesure indépendante de référence. Comparaison au profil brut et à un détecteur de rupture simple. Répliquer ensuite sur tailles/grilles de même support physique et données réelles munies d'une référence indépendante. Ne pas transformer les cartes exploratoires actuelles en seuil de détection.
5. Aucun changement du noyau ni des textes théoriques embarqués; monolithe cumulatif, version précédente restaurable exactement.

**Complément de rejeu classique final:** les huit voies 1/2 sérielles ont finalement toutes terminé; sortie sérielle identique octet pour octet à la fusion, dont 4/4 W6 rejoués exactement. Preuve `classique/F1F2_FINAL_REPLAY.json`.
