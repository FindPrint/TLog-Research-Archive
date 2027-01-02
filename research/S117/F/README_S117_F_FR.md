# S117-F — Pourquoi TwoNN et Levina–Bickel dépassent-ils m ?

## Verdict

**Il s'agit d'abord d'un conflit métrologique : le voisinage de l'observation ne respecte pas toujours le modèle statistique qui permet d'interpréter ces valeurs comme des dimensions.** Un dépassement peut devenir un témoin utile de régularité ou d'altération de l'acquisition, mais **n'est pas une dimension géométrique physique supérieure à m**. Une dimension estimée supérieure à m peut aussi résulter de la dispersion ou du biais d'échantillon fini, même sur un support aléatoire authentiquement m-dimensionnel. Il ne faut donc ni écrêter la valeur ni transformer automatiquement le conflit en verdict de régime ou en classe dynamique.

Résultats : sur un cercle constructivement unidimensionnel, de rang affine 2, dans R⁶, F3 TwoNN retourne **108,0894** comme valeur disponible. Une droite de rang 1 dans R² donne F3 Levina–Bickel (k=10, Theiler=8) **4,45850**. Cela ne témoigne nullement d'une nouvelle dimension physique. Sur deux ensembles indépendants de nouvelles géométries, certains **profils continus** ou diagnostics de rapports sont prédictifs localement ; ajouter seulement l'indicateur de dépassement (et disponibilité) ne satisfait **aucun des huit critères** prospectifs du deuxième ensemble. C8 doit donc distinguer le support observé, les valeurs numériques, la validité du modèle local, l'instrument, et la qualification physique. Les données brutes synthétiques et leurs calculs sont reproductibles ; aucune nouvelle donnée extérieure n'est nécessaire à ces contre-exemples.

## 1. Protocole gelé et périmètre

- Monolithe V3.5.1 Candidate inchangé, SHA-256 d221539f811ad866bb6b75ebd41e17f7b725100894f22bf4ce515369561723f5. Appels aux fonctions cloud natives et F3 ; calcul indépendant des statistiques de rapports. Pas de changement de garde, ni de moyenne entre estimateurs.
- S115 avait trouvé 64 TwoNN et un Levina–Bickel au-dessus de m=6 parmi 111 batteries F3 uniques (voir S115 rapport, volet D). S116 ajoute le contrat C8 de compatibilité avec l'espace de plongement, sans modifier les valeurs. Ici, nouveaux contrôles géométriques et nouvelles dynamiques indépendants ; aucune réutilisation de la réserve S115.
- Protocole principal (SHA-256 0b33d08fc678c6f9075e37fb9a7136be40637cddf3c146efa64399538c589b51) figé avant calcul : droite à espacements alternés, cercle, carré plan, nuages i.i.d. de dimension ambiante entière, trajectoire scalaire linéaire/sinusoïdale/retour/dynamique logistique/gaussienne indépendante. Variation de l'acquisition : régularité, légères irrégularités, densité non uniforme, quantification, permutations, longueur, m, retard τ, exclusion de Theiler, k=3/10. Comparaison des mêmes points en métrique native et F3. Les cellules de sensibilité ne sont pas des réplications indépendantes. Les alias exacts de modes de temps pour logistique et bruit i.i.d. sont déclarés et n'augmentent pas le nombre de groupes indépendants.
- Le support générateur est connu : droite et cercle continus D=1, plan/anneau d'épaisseur strictement positive D=2 ; nuage uniforme complet D=m. Un ensemble fini de points n'est pas lui-même une variété de dimension positive : D désigne ici le support générateur. Le rang affine numérique du nuage, m, et D sont trois objets distincts. Le cercle a rang affine 2 sans être de dimension intrinsèque 2. La quantification perturbe le support représenté ; D pré-instrument demeure connu, mais la dimension du support observé n'est pas certifiée. En séries à cadence irrégulière, l'embedding par indice ne dispose pas nécessairement d'un retard physique constant, et les coordonnées reconstruites peuvent quitter la variété du système générateur. Le temps est donc un contrat, pas une correction automatique.
- Premier banc : 3 344 cellules backend, 9 264 cellules estimateur (TwoNN ou une des deux valeurs k de LB), 17 554 assertions. Second banc d'isolement du signe de conflit, spécifié après les premiers résultats mais avant de créer de nouvelles graines indépendantes (flag_protocol.json) : 768 cellules backend, 3 072 assertions. Vérification analytique indépendante : 128 assertions. Les deux ensembles de mondes prédictifs sont disjoints. Au total, 20 754 contrôles et 4 112 cellules backend, sans compter les rejeux. Les cinq sorties calculées (résultats/cellules principales, résultats/cellules du drapeau, audit analytique) sont identiques à l'octet près entre deux exécutions. Les résultats ne testent aucun seuil physique R=4.

## 2. Formule et mécanisme exact

Le modèle local usuel suppose un échantillonnage approximativement homogène en volume d-dimensionnel. Pour des points de Poisson homogènes, les différences successives de volumes des boules sont exponentielles indépendantes ; poser v=log(r₂/r₁) donne :

    P(v > x) = exp(−d x), pour x ≥ 0 ; E[v] = 1/d.

En effet, les premier et deuxième volumes incrémentaux V₁ et V₂ sont des exponentielles indépendantes de même taux, et r₂^d/r₁^d = 1 + V₂/V₁ ; la probabilité V₂ > (exp(d x)−1)V₁ vaut exp(−d x). Cette relation concerne le modèle local, pas toutes les suites, grilles ou géométries. TwoNN ajuste, après sélection des rapports positifs résolus, une droite sans constante entre v_triés et les rangs transformés y=−log(1−F) :

    d̂_TwoNN = somme(v y) / somme(v²).

Si les rapports radiaux sont proches de 1, les logarithmes sont petits : pour v=ε c avec c fixe, le numérateur est de l'ordre de ε et le dénominateur de ε². La pente peut donc être arbitrairement grande sans nouvelle dimension. Les égalités exactes de rayons sont exclues de la régression : le passage d'une égalité exacte à une très petite différence peut modifier brutalement l'ensemble des rapports retenus. Ties, rayon de résolution, troncature et résidus de représentation doivent être exposés.

**Contre-exemple constructif indépendant du hasard :** points sur une droite, écarts alternés 1 et 1+ε. Pour tout point intérieur, r₂/r₁=1+ε. Les deux extrémités possèdent des rapports plus élevés, exclus par les règles de troncature du banc. Pour ε>0, la pente résultante vaut exactement la moyenne des rangs transformés retenus divisée par log(1+ε). Elle diverge quand ε tend vers zéro alors que D=1, rang=1. Dans le banc, elle ne constitue qu'un diagnostic contrefactuel lorsque les gardes la refusent.

| ε, m=2 | TwoNN natif brut diagnostique | disponible natif | F3 brut diagnostique W=0 | disponible F3 |
|---:|---:|---:|---:|---:|
| 0 | non estimable (égalités) | non | ≈1,19×10¹⁴ (résidus float) | non |
| 10⁻⁴ | 7393,86 | non | 8292,71 | non |
| 0,01 | 74,3039 | non | 83,3369 | non |
| 0,05 | 15,1536 | non | 16,9958 | oui |
| 0,20 | 4,05519 | oui | 4,54817 | oui |
| 0,50 | 1,82346 | oui | 2,04513 | oui |

Les valeurs diagnostiques non offertes par le monolithe sont explicitement séparées de ses sorties disponibles. Le contrôle analytique compare les pentes aux formules idéales pour ε≥10⁻⁴ : erreur relative maximale 3,56×10⁻¹¹. Dès ce cas simple, les deux gardes de validité diffèrent.

### Levina–Bickel : un mécanisme voisin, mais une autre opération

Noter a_i=(1/(k−1)) somme_{j<k} log(r_{ik}/r_{ij}). Le natif utilise la médiane des 1/a_i admissibles ; F3 utilise l'inverse de leur moyenne (k−1 divisé par la moyenne des sommes de log-rapports admissibles). Ce ne sont pas le même agrégateur. Le code écarte les voisins/rayons dégénérés et applique une garde heuristique de conflit dans les cas très sévères. Il ne borne pas toutes les sorties à m. De petits a_i correspondent à une étroite couronne de distances, pas nécessairement un volume à forte dimension.

Sous le modèle de Poisson homogène local, conditionnellement au rayon extérieur, les k−1 log-rapports non ordonnés ont loi exponentielle de taux d. Leur somme S suit Gamma(k−1,taux d). L'estimateur local (k−1)/S possède, pour k>2, espérance d(k−1)/(k−2), supérieure à d. C'est un biais d'inversion avec petit k ; la médiane native et l'inverse de la moyenne F3 ont des lois distinctes, et les voisinages observés ne sont pas indépendants. Ce raisonnement n'établit pas une correction universelle de l'agrégation actuelle.

**Contre-exemple Theiler :** droite parfaitement uniforme, exclusion |i−j|≤W. Pour un point intérieur et k=2l, les rayons prennent deux fois W+1,...,W+l, à une échelle commune près. L'estimateur local vaut

    d̂ = (2l−1) / [2 somme_{q=1}^{l−1} ln((W+l)/(W+q))]
       ~ (2l−1) W / [l(l−1)] pour W grand et l fixé.

Pour k=3, il vaut 1/ln((W+2)/(W+1)) ; l'exclusion crée une cavité radiale autour du point. Cela n'est pas le voisinage non conditionné du processus de Poisson. Les bords du segment fini modifient la formule agrégée ; nous les avons intégrés exactement dans un calcul indépendant sur distances entières, sans approximation asymptotique. Écart absolu maximum 3,02×10⁻¹⁴. Exemple pour m=2 et k=10, mêmes points :
- W=0 F3 : 1,34411 disponible ;
- W=8 F3 : 4,45850 disponible ;
- W=8 et k=3 : 8,98026 diagnostique, refus de la garde.
Une exclusion temporelle reste scientifiquement pertinente si l'ordre temporel est réel et l'objectif l'exige. Elle doit cependant être qualifiée et ses effets ne doivent pas être assimilés à une dimension supérieure.

## 3. D'où vient le conflit dans V3.5.1 ?

Fonctions auditées sans modifier le monolithe : two_nn_points_detail, levina_bickel_cloud_detail, f3_twonn_dimension, s47_f3_levina_bickel_detail, f3_pairwise_distances_with_theiler. Le natif utilise les distances sur les coordonnées données, sans exclusion Theiler dans ces fonctions ; F3 standardise séparément les colonnes, écarte les colonnes non résolues, puis applique une exclusion par indice et un sous-échantillonnage déterministe si n>420. Pour un nuage non ordonné, une exclusion par indice n'a pas de signification physique. Les deux contrats sont donc différents, même sur les mêmes coordonnées et même m.

- Natif TwoNN : seuil de résolution du premier rayon, rejet des égalités, troncature des 10 % hauts, garde de concentration du dénominateur, puis règle de conflit sévère d̂>4m et médiane(v)<log(2)/(4m).
- F3 TwoNN : garde du nombre de rapports et de médiane(v)×m<0,05 ; régression sur rangs centraux. Ce dernier filtre n'impose pas d̂≤m ni même d̂≤4m. Le rapport diagnostique peut être enregistré même quand la fonction scalaire renvoie NaN, mais ce n'est pas une sortie estimable.
- LB natif/F3 : gardes de positivité et des cas extrêmes de quasi-équidistance ; disponibles et valeurs brutes avant garde restent distinctes.

**Témoin fort :** cercle d=1, rang affine 2, m=6, 144 points, gigue angulaire 10⁻⁴ d'un pas, aucune quantification, W=0. Après la standardisation des colonnes F3, 144 rapports positifs, aucune égalité exacte, log-rapport médian 0,00886098 ; médiane×m=0,0531659 dépasse le seuil 0,05. Numérateur=1,0031003 et dénominateur=0,00928028 donnent **108,0894**. La géométrie génératrice ne change pas. Il ne s'agit pas uniquement d'une erreur d'arrondi machine : la quasi-équidistance provient du placement régulier sur le cercle et de la métrique anisotrope induite par standardisation. Ce cas est sélectionné **pour illustrer le contre-exemple** (et non pour noter une réserve prédictive).

### Effets des acquisitions et de la résolution

Nuages ligne/cercle/plan non quantifiés, 120 cellules pour chaque W/backend : nombre de sorties disponibles au-dessus de m (nombre disponible entre parenthèses).

| Mesure | Natif W=0 | F3 W=0 | F3 W=2 | F3 W=8 |
|---|---:|---:|---:|---:|
| TwoNN | 18 (47) | 42 (71) | 56 (78) | 63 (72) |
| Levina–Bickel k=10 | 14 (120) | 13 (120) | 45 (120) | 57 (120) |

Quantifier les mêmes 120 nuages à pas d'observation 0,01 donne les dépassements TwoNN 55, 46, 76, 93, respectivement (sur 96, 83, 117, 107 disponibles). La quantification est un changement de représentation, pas une nouvelle dimension ; ses égalités et quasi-égalités modifient la sélection. Les cellules répétées ne sont pas des unités statistiques indépendantes.

Sur de véritables supports uniformes d=m, 32 nuages natifs donnent 5/32 dépassements TwoNN, 21/32 LB k=3 et 3/32 LB k=10. Ainsi, même un estimateur à modèle approximativement valide et d=m peut dépasser strictement m ; sans incertitude calibrée on ne doit pas transformer ce dépassement en faute binaire.

### Permutation de l'ordre sur les mêmes points

Huit paires de cercles, 144 points : natif invariant exactement ; F3 W=0 invariant à une tolérance relative/absolue 10⁻¹⁰. Avec W=8, permutation seule fait changer la valeur F3 dans 8/8 paires et basculer l'indicateur m pour TwoNN dans 7/8 et pour LB k=3 dans 8/8. Huit paires de 512 points : natif toujours exactement invariant ; F3 W=0 change 8/8 valeurs, avec basculement TwoNN dans 8/8. Ici le sous-échantillonnage déterministe de points selon l'ordre introduit une différence de l'ensemble mesuré, même sans Theiler. Le modèle ne doit pas confondre effet d'index, ordre d'acquisition déclaré et changement de système.

## 4. Ce phénomène apporte-t-il réellement de l'information utile ?

Banc neuf : 96 mondes indépendants, 48 DEV / 48 HELD, chacun crée quatre acquisitions appariées : cercle 1D ou anneau 2D (épaisseur variable), angle quasi-régulier ou i.i.d. trié. Tous ont un plongement affine dans R⁶ ; aucune sélection sur les groupes HELD. Deux cibles séparées : type de support et acquisition. Modèles logistique et ExtraTrees fixes, transformateurs appris sur DEV seulement. BASE = statistiques géométriques simples (rang, rang effectif, distances usuelles relatives, variation de pas, duplications). BASE_EST ajoute valeurs continues, valeurs brutes diagnostiques et drapeaux ; BASE_RATIO ajoute statistiques de rapports logarithmiques (dont les termes de régression). Plus petit Brier meilleur. Critère fixé à ≥5 % de réduction relative du Brier et IC apparié de groupe à 98,75 % excluant le zéro pour les deux modèles d'un backend-cible. Intervalles simultanés conservateurs par couple de modèles, pas une preuve de niveau d'erreur global sur toutes les analyses. On ne fixe pas le nombre de colonnes ajouté : il s'agit ici d'un test incrémental, pas du duel S114 à budget strict.

| Tâche / backend | Modèle | BASE | +EST | +RATIO | +RATIO+EST |
|---|---|---:|---:|---:|---:|
| Géométrie/natif | Logistique | .07369 | .02638 | .03477 | .01602 |
| Géométrie/natif | ExtraTrees | .04199 | .01135 | .00988 | .01015 |
| Géométrie/F3 | Logistique | .09991 | .05543 | .08700 | .05087 |
| Géométrie/F3 | ExtraTrees | .05658 | .03975 | .04031 | .04041 |
| Acquisition/natif | Logistique | .02391 | .01778 | .01165 | .01108 |
| Acquisition/natif | ExtraTrees | .03085 | .02770 | .01192 | .01454 |
| Acquisition/F3 | Logistique | .00641 | .00599 | .00248 | .00322 |
| Acquisition/F3 | ExtraTrees | .01815 | .00540 | .00449 | .00429 |

Le paquet EST a un gain local conjoint validé **uniquement** pour la tâche de géométrie native (réduction de Brier 64,2 % / 73,0 %, gains absolus IC respectivement [0,0312 ; 0,0669] et [0,0140 ; 0,0508]). Il ne passe pas conjointement en F3, ni pour l'acquisition. Les statistiques de rapports donnent un gain conjoint pour l'acquisition dans chacun des deux moteurs, et pour la géométrie native ; cela indique que la distribution des voisinages décrit la morphologie ou l'instrument au-delà de simples mesures de distance. Ce n'est ni un gain hors ces familles synthétiques ni un renseignement physique indépendant. Pour le jeu donné et le protocole, l'estimateur et ses gardes sont une fonction déterministe des rapports, des rayons et du support ; ajouter leur sortie à des statistiques de voisinages peut aider un classificateur imparfait par représentation, mais n'ajoute pas d'information conditionnelle à la connaissance **complète** de ces objets. Les résumés RATIO ici ne sont pas une représentation exhaustive, notamment pour la médiane native des inverses.

### Isolement du dépassement sur d'autres mondes jamais consultés

Une limite du premier test est que le paquet EST mélange les valeurs et leurs drapeaux. Pour le lever, second plan gelé après ce constat mais avant de générer **96 autres mondes** indépendants (48 DEV /48 HELD), avec mêmes modèles/paramètres et seulement les drapeaux bruts et disponibles + disponibilité. Aucun nouveau seuil. Sur les 48 mondes HELD :
- cercles à espacement quasi-régulier : 48/48 TwoNN>6 disponibles dans les deux moteurs ;
- mêmes familles à échantillonnage angulaire irrégulier : 0/48 ;
- anneaux quasi-réguliers : 5/48 natif, 29/48 F3 ;
- anneaux irréguliers : 0/48 ; LB k=10 ne dépasse dans aucun des 192 cas de chaque backend.

Le drapeau seul est donc un **témoin conditionnel de l'acquisition dans ces mondes**. Mais **0/8** comparaisons BASE+FLAG satisfont chacune le critère marginal préfixé, et par conséquent 0/4 critères conjoints ; 0/8 comparaisons après BASE+RATIO le satisfont aussi. Exemple géométrie native logistique .05711→.03976, mais IC du gain [−.0074 ; .0447] traverse zéro. Les rapports continus contiennent davantage de structure, et le passage brutal à un seul signe ne suffit pas. Les résultats du premier banc et du second demeurent séparés.

## 5. Recommandation pour C8 (pas de modification dans ce banc)

1. Garder d̂ brute diagnostique et d̂ disponible séparément, état non-estimable et garde de validité ; ne pas remplacer un conflit par zéro, m ou une moyenne d'estimateurs.
2. Conserver v=log(r₂/r₁), quantiles et fraction de rapports retenus/égaux ; pour LB, log-rapports positifs et fraction de voisinages dégénérés, k et métrique. Exposer n effectif, m effectivement construit, rang affine numérique (distinct de D), résolution de l'observation, ordre, support, τ, W et politique de sous-échantillonnage. Les ratios sans dimension ne valent pas validation universelle ; l'instrument peut modifier la distribution.
3. Étudier avant intégration l'effet des perturbations d'ordre, de cadence, de k, de W, de résolution et de rang sur **les mêmes points**. Pour un flux non ordonné, ne pas sélectionner un W par indice comme si l'ordre était physique. Si un ordre physique existe, tester la sensibilité au W déclaré et son impact sur le modèle local. Un W choisi sur une réserve après les résultats n'est pas une calibration.
4. Utiliser des diagnostics continus avant le drapeau. Comparer à des mesures simples et à des comparateurs de voisinages, en gelant une nouvelle tâche et des groupes indépendants. Une éventuelle qualification du témoin de régularité de l'échantillonnage ne certifie ni le mécanisme dynamique, ni une dimension physique (qui peut dépasser m dans un système latent non observable), ni la référence 4. Si D physique dépasse m, la projection seule ne permet généralement pas de récupérer cette grandeur sans hypothèses ou mesures indépendantes.

L'idée scientifique à retenir : un conflit entre la dimension estimée et le support de l'observation peut être une information **sur l'échec du modèle de mesure et sur l'organisation de l'acquisition**, distincte de la dimension physique. Ce potentiel demande une calibration conditionnelle expérimentale ; le banc ne justifie aucune promotion logicielle ni nouveau verdict C1–C8.

## Sources et rejeu

- Facco, d'Errico, Rodriguez et Laio, *Estimating the intrinsic dimension of datasets by a minimal neighborhood information*, Scientific Reports 7, 12140 (2017), [DOI 10.1038/s41598-017-11873-y](https://doi.org/10.1038/s41598-017-11873-y). Modèle de proximité local, régression de quantiles ; ici gardes spécifiques de V3.5.1.
- Levina et Bickel, *Maximum Likelihood Estimation of Intrinsic Dimension*, NeurIPS 17 (2004), [article original](https://papers.nips.cc/paper_files/paper/2004/hash/74934548253bcab8490ebd74afed7031-Abstract.html). Approximation de Poisson et vraisemblance locale.
- S115 : README_S115.md, volet D ; S116 : README_S116_E.md et monolithe V3.5.1 gelé. Les scripts S117-F ne modifient pas cet instrument.

Depuis le répertoire public, définir TLOG_V351 au chemin du monolithe gelé (si non résolu automatiquement). Exécuter python study.py, python flag_study.py, puis python analytic_audit.py. Les fichiers de protocole et leurs empreintes précèdent les calculs. Les valeurs disponibles, refus, brutes diagnostiques, numérateurs/dénominateurs, comptes de voisinage et résumés de valeurs sont dans cells.json.gz et flag_cells.json.gz ; résultats agrégés JSON séparés. Les deux calculs synthétiques ont fait l'objet de rejeux exacts avec gzip déterministe et JSON trié.
