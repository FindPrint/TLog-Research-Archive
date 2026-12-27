# S74-D — Audit de la théorie, des estimands et de l'hypothèse H7

**Statut :** audit méthodologique, mathématique et logiciel statique; aucune adoption, aucun changement des originaux, aucune consultation des réserves S74-A/B/C. Les propositions ci-dessous constituent une variante de recherche autonome. Les calculs analytiques n'utilisent pas de données expérimentales et ne démontrent pas une supériorité empirique.

## 1. Périmètre et provenance

Le contrat des 29 champs est celui du monolithe V3.2.5 candidat, SHA-256 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`. Les noms, classes, supports, gardes, normalisations, types, unités et sources communes proviennent d'une lecture statique de ses constantes `V25_BATTERY_CLASSES`, `_OBS_SUPPORT_REGISTRY`, `_V26_TYPED_FIELDS` et des fonctions natives/F3. Le SHA des deux textes historiques publics figure dans `H7_REGISTRY.json`.

Le nouveau texte C1–C5 de l'utilisateur a été vérifié dans sa version originale privée : 19 291 octets, SHA-256 `e1c81f78a41a885ac3017ca0d9d1a2ab8b8a3bcd1d7bc49afcf25e8b0d60d0bb`. La projection de lecture antérieure, SHA-256 `fa87334e4489d8fe0fec270eb7a049b6caf85634e55cbc4a8b6ebd4ecf12e73a`, a 19 290 octets; le contenu coïncide après retrait du saut terminal. L'empreinte de projection ne représente donc pas l'empreinte originale. Le texte privé n'est ni reproduit ni inclus dans le ZIP de recherche. Le rapport décrit uniquement ses distinctions conceptuelles.

## 2. Verdict sur H4, H5 et H7

**Le déplacement de la complexité vers une notion distincte du chaos est une amélioration conceptuelle.** Le texte historique originaire associait hautes dimensions et divergence/chaos; le texte V2.4 contenait déjà une réserve importante sur ce lien. H5 approfondit la séparation de ces notions et propose un modèle nul transversal. Il maintient néanmoins des liens entre dimension 4, état énergétique et régimes qui ne découlent pas de la seule formule ni des estimateurs; ils restent des hypothèses de domaine à falsifier.

La référence C5 de H5 représente des expériences nulles, et non une coordonnée universelle de dimension. Elle ne fournit pas d'estimand dimensionnel commun. Lui attribuer ensuite un `d_null` dans un vecteur de dimensions exige de définir *quel* estimateur et son support, et de montrer que ce nul a effectivement la même grandeur. Il ne faut pas assigner un zéro aux nuls, ni moyenner les signatures d'entropie, de croissance et de géométrie.

### Correspondance littérale des champs actuellement exécutables

| H4 opérationnel | H5 littéral harmonisé | H7 littéral à sept rubriques | Champs natifs |
|---|---|---|---:|
| C1 | C1 saturation | H7-2 saturation/rugosité | 7 |
| C2 | C2 criticité | H7-3 géométrie/transition | 5 |
| C3 | C3 complexité | H7-5 complexité | 6 |
| C4 | C4 chaos-témoins | H7-6 chaos-témoins | 11 |
| Aucun | — | H7-1 confinement | 0 |
| Aucun | — | H7-4 ralentissement/réponse | 0 |
| Hors champs | C5 nulls | H7-7 nulls transversaux | 0 |

H5 et H7 « littéral » ne changent **pas** les 29 valeurs. Cela vaut après avoir distingué les exclusions des textes et les champs dérivés ajoutés dans l'outil historique : DANCo absent; Grassberger–Procaccia est une implémentation de D2, non une deuxième preuve; homologie persistante absente; complexité de Kolmogorov remplacée seulement par un témoin LZ76 (pas l'estimand exact). Un renommage des classes sans changement d'ordre, champ, masque, transformation, poids ou modèle produit exactement le même vecteur et les mêmes prédictions. Cette invariance est testée par des vecteurs rationnels avec poids et masques dans les contrôles analytiques. Un écart numérique entre variantes ne peut donc provenir que d'un mécanisme ajouté : prétraitement, sélection, agrégation, pondération, modèle, acquisition ou observables nouveaux. Les variantes H5 antérieures de S73-A et B ne doivent pas être amalgamées avec ce H5 littéral : leurs partitions expérimentales différaient.

### H7 typé proposé, distinct de H7 littéral

Je recommande non pas de forcer sept classes physiques, mais de proposer **sept rubriques d'information opérationnelles**, qui peuvent coexister. Cette autre affectation des champs vise à ne pas attribuer au mot « chaos » une pente spectrale, une entropie ou un exposant de mémoire par simple étiquette.

| Rubrique candidate | Grandeur visée | Champs existants (comptage) | Preuve supplémentaire nécessaire |
|---|---|---:|---|
| H7-1 Confinement / escape | excursion, retour, limite d'un domaine d'état | 0 | bornes physiques, unité, référentiel, horizons, censure |
| H7-2 Saturation / rugosité | géométrie de courbe et signatures conditionnelles | 7 | échelles, résolution, norme de représentation, modèle spectral si applicable |
| H7-3 Géométrie / transition | dimension locale et masse dans un plongement | 4 | support commun, m/tau/Theiler, indépendance des répétitions; contrôle physique séparé du seuil |
| H7-4 Ralentissement / réponse | relaxation, susceptibilité, réponse à contrôle | 0 | horloge, contrôles/interventions, référence dynamique indépendante |
| H7-5 Complexité | motifs, dictionnaire, graphe, sous-espace, mémoire/échelles | 14 | estimand propre, dépendances, comparaison à baselines; pas « dimension unique » |
| H7-6 Chaos | sensibilité exponentielle sous dynamique déclarée | 1 proxy | perturbations, voisins distincts, horizon et horloge, contrôles stochastiques |
| H7-7 Nulls / qualification | invariance, résolution, qualité, modèles nulls | 3 témoins de qualité/trace | hypothèse nulle adaptée, p-résolution, taux de refus et calibration indépendante |

Les zéros de H7-1/H7-4 **signifient des observables manquantes**, jamais un état nul du système. H7-7 est transversal; les 3 champs ici n'épuisent pas les expériences nulles. Les autres 26 champs doivent aussi être qualifiés. Cette partition alternative choisit une affectation principale par commodité de registre, pas une indépendance statistique ni une chaîne d'états.

## 3. Les 29 champs, leur type et le rôle prudent

Le tableau donne l'affectation typée H7 proposée. Les fiches exhaustives machine-lisibles conservent les descriptions natives exactes du support, garde, normalisation, dépendances, type/unité et les différences de route dans `H7_REGISTRY.json`. Les 29 noms ne constituent pas 29 dimensions physiques et la catégorie spectrale n'est pas une valeur numérique.

| Champ | H4→H7 typé | Grandeur effective / vigilance F3 |
|---|---|---|
| Higuchi | C1→2 | pente de longueur de courbe; F3 clip [1,2], natif non clippé |
| Katz | C1→2 | ratio longueur/diamètre, indice dt=1, pas clamp générique |
| Petrosian | C1→2 | changements signe des incréments, n nominal |
| Sevcik | C1→2 | longueur graphe normalisé, amplitude absolue effacée |
| BoxCounting | C1→2 | pente occupation grille, plafond de grille F3 distinct |
| DFA_Dim | C1→2 | proxy 2−H; hypothèses fGn/fBm, F3 invalide refusé |
| PermutationEntropy | C1→5 | entropie ordinale; ties et dépendance des motifs, pas d |
| CorrelationD2 | C2→3 | plateau conditionnel natif; F3 pente mono-échelle proxy, pas alias exact |
| InformationD1 | C2→3 | pente entropie de grille native; pente log masse locale F3 |
| TwoNN | C2→3 | dimension locale conditionnelle, métriques/voisinages différents |
| VisibilityGraph | C2→5 | pente de degrés, clip et règle du graphe, pas d universel |
| FisherInfo | C2→5 | proxy sur histogramme; pas information de Fisher paramétrique |
| LevinaBickel | C3→3 | MLE local conditionnel; agrégation, standardisation et Theiler diffèrent |
| PCAIntrinsic95 | C3→5 | nombre de composantes, natif entier/F3 fractionnaire sur colonnes standardisées |
| LocalPCA | C3→5 | sous-espaces locaux, voisinages et seuil variance |
| GraphDimension | C3→5 | croissance du graphe des voisinages, dépend de sa construction |
| MFA_Dim | C3→5 | nombre de composantes de partitions; pas MFA probabiliste exact |
| LZ76_Witness | C3→5 | dictionnaire chaîne binaire normalisé, pas Kolmogorov |
| SpectralBeta | C4→5 | pente spectrale, bandes et cadence; pas chaos isolé |
| SpectralR2 | C4→7 | qualité du même fit spectral, pas exposant |
| SpectralDimension | C4→2 | (5−β)/2 sous modèle fBm qualifié, plage [1,2] |
| SpectralDimensionBruteInfo | C4→7 | trace algébrique, pas dimension physique hors modèle |
| SpectralRegime | C4→7 | catégorie du même fit spectral, non numérique |
| Hurst | C4→5 | mémoire conditionnelle; H7-4 peut l'utiliser comme témoin, pas relaxation directe |
| HurstRS_Raw | C4→5 | exposant R/S, même série, biais de support |
| SampleEn | C4→5 | entropie échantillon, cap 400 natif /320 F3, nats |
| MaxLyapunov | C4→6 | pente locale de séparation par pas; pas exposant asymptotique automatiquement |
| MultifractalDeltaAlpha | C4→5 | largeur du spectre MFDFA |
| SingularityFmax | C4→5 | maximum du même spectre MFDFA |

**Redondances et dépendances à conserver mais ne pas compter deux fois :** F3 Hurst=2−DFA_Dim; natif même relation lorsque DFA disponible et repli R/S sinon. SpectralDimensionBruteInfo=(5−β)/2; SpectralDimension identique lorsqu'applicable; R² et catégorie du même fit ne sont pas deux confirmations indépendantes. MFDFA largeur et pic partagent le fit. Les familles PCA et rayons locaux partagent des plongements, centres et voisinages; leurs sorties ne sont pas nécessairement algébriquement égales, mais ne sont pas des répétitions indépendantes. Les fenêtres recouvrantes, paires et sous-échantillons n'estiment pas automatiquement n_eff. Les ratios de rayons sont conditionnés par la métrique, l'embedding et la géométrie locale; l'écart native/F3 peut être changement d'estimand, pas contradiction physique.

Ne pas remplacer les refus par zéro. Qualifier à part `AVAILABLE_ZERO`, `AVAILABLE_POINT`, catégorie, prévol refusé, dispersion insuffisante, modèle non applicable, incertitude. Tester ajout et retrait des familles sans promesse d'égalité de capacité effective lorsque la représentation change. Une comparaison de variantes doit publier la cardinalité et dépendance des champs, le budget data/CPU et les transformations.

## 4. T_log, référence 4 et effets tautologiques

Pour r une référence explicitement déclarée et n>1 :
`T(n,d;r) = (d−r) ln n ; sgn(T) = sgn(d−r) ; T/ln n = d−r.`
À n=1, T=0 quel que soit d : c'est une dégénérescence, non criticité. Pour n≤0, le logarithme est hors domaine; 0<n<1 inverserait le signe mais n ne serait pas un nombre de points admissible. À d fixe, doubler n>1 modifie l'amplitude, pas le signe; si n/2≤1, le comparatif n'est pas une fenêtre admissible. À n fixe, aucun gain de classement indépendant de d n'est produit par le logarithme. De plus `|T|≤ε` équivaut à `|d−r|≤ε/ln(n)` : la largeur de la bande dite critique dépend automatiquement de n si on conserve ε. La référence 4 est une hypothèse de géométrie/domaine, et non un effet émergent démontré au seul point où la formule s'annule.

Pour deux observations d,n, référence fixe :
`ΔT = (d₁−d₀) ln(n₁) + (d₀−r)[ln(n₁)−ln(n₀)].`
Un changement de tension peut venir uniquement de taille, et ne vaut pas variation physique. Si r change, ajouter explicitement le terme de changement de référence; ne pas comparer deux références réajustées sur HELD. Une sensibilité symbolique d/2,2d ou r/2,2r est un test algébrique, pas une mesure supplémentaire ni un contrôle causal.

### Exemples de saturation par construction

- F3 Higuchi est explicitement clippé dans [1,2]. À r=4, n>1, son T est toujours négatif lorsque disponible; sa sortie ne peut donc falsifier la saturation par signe. Le natif Higuchi est une pente non clippée; ne pas lui attribuer cette borne logicielle.
- Native DFA_Dim=2−H, H clippé [.01,.99] lorsque disponible : d∈[1.01,1.99]. F3 a son propre contrat de validité d'exposant. Ne pas appliquer T_log à l'exposant H lui-même.
- Sevcik sur le carré unité : L≤√(1+(n−1)^2) et L≥1; la formule 1+ln L/ln(2(n−1)) donne d<2 pour n≥10. Petrosian, avec au plus n−2 changements de signe, donne d<2 pour n≥10. Katz et BoxCounting ne doivent pas recevoir une borne dure [1,2] par simple habitude; examiner formule, résolution et garde.
- SpectralDimension conditionnel avec β∈[1,3] donne d∈[1,2] même si le modèle ne représente pas le système. La valeur brute hors porte ne devient pas dimension.
- D2 natif : garde de plateau d≤2log10(n). Lorsque n<100, toute valeur disponible est strictement <4; n=100 permet au plus égalité. Cette garde choisie limite l'espace des sorties, elle n'établit pas l'état physique. F3 D2 pente mono-échelle n'est pas ce plateau.
- PCA intrinsèque est un compte de composantes borné par le nombre de coordonnées du plongement (fractionnaire en F3). Si m≤4, d ne dépasse pas 4; un comptage de variance n'est toutefois pas la même grandeur que D2. Les dimensionnements locaux estimés peuvent excéder m par bruit/voisins/biais, auquel cas le contrôle de validité s'impose au lieu de déclarer divergence.

Une comparaison des signes entre catégories aux plages incompatibles produit donc des contradictions structurelles triviales; elle n'est pas une preuve de tension entre états. L'information utile est l'écart **conditionnel** à même estimand/référence/support ou la complémentarité entre estimands distincts, pas une distance euclidienne sans unité commune. Le terme « énergie » doit être réservé à une grandeur mesurée/définie avec unités ou à une hypothèse testable séparée.

### Contrat n/w et axes

Documenter n brut, n réellement utilisé par champ, m, τ (en pas et temps), fraction de fenêtres, positions, cadence et w durée physique. Pour des instants uniformes, w=(n−1)Δt. À w fixé augmenter n change Δt (instrument/cadence); à Δt fixé augmenter n change w; varier w à n fixé modifie la cadence. Aucun doublement symbolique de n ou w ne résout ce confondant. Comparer séparément même durée, même cadence, même quantité de données, avec analyse des nuls recalculés sur le même support. À contrôle observé non monotone, trier contrôle→cible ne constitue pas une chronologie ni causalité; les deux orientations peuvent être diagnostiques séparées sans les compter comme preuves indépendantes.

## 5. Contre-exemples analytiques exécutables

`analytic_controls.py` produit 754 assertions (arithmétiques et logiques) sans module TLog, sans calcul sur réserve. Voici les mécanismes, avec limites :

1. **Sensibilité positive et position bornée peuvent coexister.** La carte x↦2x mod1 sur le cercle est uniformément expansive (dérivée 2 localement, facteur n-itérés 2^k, exposant ln2 par itération sur le modèle continu); ses représentants restent dans [0,1). Le témoin rationnel du script illustre la bornitude, pas la preuve de chaos asymptotique d'une grille finie.
2. **Échappement régulier sans sensibilité exponentielle.** x_{t+1}=x_t+1 sur la droite : déplacement non borné, séparation de deux conditions initiales constante, exposant zéro. Les propriétés confinement H7-1 et chaos H7-6 doivent être séparées.
3. **Même géométrie, réponse très différente.** x(t)=exp(−a t), t≥0, a>0 : même ensemble d'états (0,1], même dimension d'état, taux −a, temps de relaxation τ=1/a. L'approche a→0 augmente arbitrairement τ sans besoin de dimension 4. Ce n'est pas, à lui seul, un changement d'ordre thermodynamique.
4. **Préfixe identique, avenir différent.** min(t,63) et t pour t entier ont 64 valeurs initiales exactement identiques; l'un reste borné après cutoff, l'autre croît. En l'absence d'hypothèse de continuation, aucune méthode du préfixe ne peut prouver confinement futur universellement. Même principe sous gain inconnu : x=2^t observé par g=2^{-t} donne 1, identique à la trajectoire constante à gain 1. Cela établit une impossibilité constructive, pas une fréquence réelle de défauts instrumentaux.
5. **Projection ambiguë.** Deux systèmes avec coordonnée observée périodique identique et état caché borné ou croissant sont observationnellement indiscernables. Un nouvel axe contrôle/mesure indépendamment calibré peut lever l'ambiguïté construite, mais n'est pas garanti sur tous les systèmes.

Ces preuves sont des constructions dérivées ici; elles ne nécessitent ni source empirique ni nouvelle affirmation de performance. Elles distinguent propriétés latentes, variables instrumentales et modèles de référence.

## 6. Proposition H7 révisée, sans modifier le texte original

**Pas de chaîne forcée** confinement→rugosité→géométrie→réponse→complexité→chaos→nul. Un système peut être borné, complexe et sensible simultanément; un nul reste une comparaison externe. Une transition est une propriété d'un changement défini par une vérité indépendante, pas une conséquence analytique d'une pente ou du signe d−4.

Afin de préserver la proposition holographique, je recommande un atlas vectoriel de résultats **typés** :
`A(O; C) = (f_j(O), unité_j, estimand_j, support_j, statut_j, IC_j, nul_j) pour j=1…J.`
O est l'observation disponible, `C` le contrat d'acquisition, s le support effectif. Chaque contraste d'estimand comparable conserve son signe et intervalle; aucun intervalle/calibrage n'est inventé pour les valeurs simplement disponibles. Les contrastes hétérogènes passent par un score de nuisance ou une représentation normalisée **calibrée sur développement**, avec preuve par ablation sur réserve; ils ne sont pas des différences de dimension. Exposer séparément désaccord intra-estimand, complémentarité inter-estimand, mesure indéterminable et refus. Les transformations de poids doivent être gelées; aucun réajustement sur réserve. L'objet T_log peut rester une coordonnée dimensionnelle conditionnelle, avec référence et n explicites, non verdict physique global.

### Observables nouvelles (hors batterie actuelle)

- H7-1 : excursion en unité mesurée, sortie d'un domaine D, délai de retour, temps de premier passage et censure; preuve de confinement asymptotique uniquement sous dynamique/contrat et horizons suffisants.
- H7-4 : réponse à perturbation avec horloge physique, taux de relaxation et susceptibilité \(\partial E[Y]/\partial c\), si c contrôle pertinent; comparer au même système latent, supprimer faux effets de gain et cadence, ne pas déduire de l'ACF seule.
- H7-6 : exposant asymptotique lorsque la dynamique ou des perturbations indépendantes sont connues; le témoin Rosenstein actuel reste pente locale par pas. Pour premier passage, pas de substitution d'un label de phase.
- H7-7 : générateurs nuls adaptés à l'hypothèse. Bruit blanc seul ne suffit pas; fBm H=.5 n'est pas bruit blanc stationnaire, IAAFT approximatif cible un nul spectral conditionnel, permutation détruit l'ordre. Contrôler égalité de support et qualité du nul; rejeter un nul nommé ne prouve pas chaos, et ne pas rejeter n'est pas preuve d'identité. Séparer résolution p impossible, support insuffisant, résultat nul qualifié et résultat positif; calibrer max sur axes/échelles et essais indépendants. Les tests de nuls sont une **couche** appliquée à chaque famille.

## 7. Critères d'expérience future et décision

Comparer H4 exact, H5 littéral (contrôle d'identité), H7 littéral (contrôle d'identité), H7 typé (représentation modifiée) puis H7 typé + observables directes (budget instrument déclaré). La référence physique doit être indépendante; quatre cibles distinctes possibles : borne/escape, transition selon paramètre de contrôle, temps de relaxation, sensibilité. Ne pas présumer leur ordre ni imposer que chaque trajectoire soit dans un seul régime. Conserver les labels non estimables et les cas d'alias. Geler signatures, fenêtres, seuils, transformations et baselines avant les familles inconnues; tester le transfert et la calibration aux mêmes budgets. Évaluer information supplémentaire au-delà des comparateurs physiques simples et des champs bruts, retirer puis ajouter les champs, comparer à un contrôle de capacité et de mesure redondante. Le succès d'une représentation ne prouve pas le nombre de classes physiques.

**Décision recommandée :** conserver H4, le nouveau H5 harmonisé comme texte privé de recherche et le registre natif tels quels. H5 clarifie le vocabulaire mais ne suffit pas à changer les résultats. H7 typé est une piste plus informative, parce qu'elle fait apparaître explicitement les observables absentes et sépare dimension, sensibilité et réponse. Il n'est pas justifié de normaliser tous les champs sur 4, de fixer sept états, ni de remodeler maintenant le monolithe. Une future adoption exige preuves indépendantes de chaque estimand, et gain prédictif ou de diagnostic répliqué dans des conditions qualifiées.
