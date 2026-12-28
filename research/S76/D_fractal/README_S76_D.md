# S76-D — Géométrie fractale, expansion et référence 4

## Question et limites

Ce banc indépendant étudie les estimands fractals et la géométrie de l'observation, avec dimensions généralisées connues analytiquement et multiplicateurs tangents mesurés séparément. Il ne simule pas une expérience de laboratoire et ne modifie ni V3.2.5 ni le texte théorique. Il ne prend pas le signe de T_log comme une étiquette de vérité dynamique.

Le processus idéal est une mesure produit sur k copies du Cantor triadique. Chaque coordonnée possède des chiffres ternaires 0 et 2 indépendants, de probabilités 1-p et p. À profondeur ell, les cylindres disjoints sont de longueur 3^(-ell). Les cylindres produits ont probabilités produits et facteur de contraction commun 3^(-ell). Par multiplication des sommes de puissances, et additivité de l'entropie, les dimensions de boîte du support, d'information et de corrélation sont exactement :

    D0 = k ln(2) / ln(3)
    D1 = -k[p ln(p) + (1-p) ln(1-p)] / ln(3)
    D2 = -k ln[p² + (1-p)²] / ln(3).

Sous forte séparation, ces dimensions généralisées coïncident avec leurs formulations usuelles à caractéristique de taille équivalente, dans la limite de résolution. Pour p=.5, elles coïncident. Pour p≠.5, elles restent des estimands distincts, et ne doivent pas être moyennées. Les nuages simulés sont des **approximations à 24 chiffres ternaires**, pas des ensembles fractals infinis : leur support discret à échelle arbitrairement petite a sa propre dimension triviale. On compare uniquement les observations finies aux références de leur modèle générateur idéal.

Un exemple exact, indépendant des calculs HELD : k=10 et p=.8 donne D0=6,3092975357, D1=4,5548591500, D2=3,5104511827. À n=256 et r=4, T_log vaut respectivement +12,8054646076, +3,0767924436 et −2,7146350595 sur la même mesure. Cette contradiction de signe est liée à la définition des dimensions, sans transition du système. Elle ne démontre pas une nouvelle classe de chaos.

## Dynamique et mesure indépendante

La carte symbolique idéale T(x)=3x mod 1 agit par décalage des chiffres ternaires, sauf convention aux extrémités ambiguës de mesure nulle. T^q préserve la mesure Bernoulli produit. Dans chaque branche de la carte ambiante, le multiplicateur tangent vaut 3^q, donc l'exposant par itération est q ln(3), pour q=1,2,4. L'application identité préserve aussi la mesure comme ensemble d'états initiaux, mais sa trajectoire est constante et son multiplicateur vaut 1. Il ne faut pas confondre mesure stationnaire d'ensemble avec support exploré par une trajectoire non ergodique.

Le témoin numérique est entièrement entier : changer un chiffre profond à l'index 15 (0-indexé) donne un écart initial de 2·3^8 au numérateur sur dénominateur 3^24. Après q=1,2,4 décalages, les perturbations restent dans les mêmes branches initiales et le rapport d'écarts vaut exactement 3^q. L'exposant obtenu indépendamment de l'estimateur monolithe est ln(rapport). Les fenêtres approchées sont calculées par décalage de symboles exacts, pas par itération flottante qui pourrait artificiellement effacer la fractale.

Aliasing : les états successifs de T^q et ceux de T échantillonné tous les q pas sont identiques au niveau des états observés. Si q désigne seulement la cadence d'un même processus, la division par le temps physique q redonne ln(3); si T^q est défini par unité de temps physique identique, alors le taux est q ln(3). Sans horloge indépendante, on ne peut pas départager ces deux descriptions. L'expérience étiquette les bases et les conventions, ne prétend pas reconnaître cette différence à partir du seul signal.

D0/D1/D2 ne déterminent pas le multiplicateur tangent. Les cartes puissances de T ont exactement la même dimension généralisée malgré leurs taux distincts. Une projection scalaire, son plongement temporel dans R^m et le support produit k-dimensionnel sont des objets différents. Une vraie dimension d'un nuage IID ne constitue pas à elle seule une preuve de chaos ou de confinement.

## Protocole

- 12 strates, k∈{4,6,8,10} et p∈{.5,.73,.8}; 6 nouveaux groupes indépendants dans chaque, 72 HELD, graines par namespace fixées. Ne pas traiter les vues d'un groupe comme des observations indépendantes.
- Nuages IID 128/256/512 et unité ×2/÷2. Trajectoires symboliques appariées, même flux avec n, durée w en slots, cadence q indépendamment contrôlés lorsque possible; base n256,w512,q2. Sous-échantillonnage à w fixé change nécessairement q; w variable à n fixé aussi.
- Pour une observation scalaire, m=8,tau=2 et variations m×2/÷2, tau×2/÷2. L'estimateur reçoit les vecteurs calculés sur la même fenêtre; leur ordre et la longueur réellement disponibles sont tracés.
- Estimations natives directes TwoNN et Levina–Bickel, diagnostics internes de support conservés. Pas d'assignation universelle de ces deux estimateurs de géométrie locale à D0, D1 ou D2 pour une mesure multifractale.
- Partition connue : compter des cylindres ternaires ell=1..5; D0 d'occupation, D1 Shannon plug-in et D2 par collision non biaisée (probabilité de collision, son logarithme ne l'est pas), puis diviser par ell ln(3). Zéro collision : non estimable. L'occupation et Shannon ne peuvent dépasser ln(n)/(ell ln3). Ne pas forcer la mesure à sa vérité par reconstruction de cellules non observées.
- Batterie native de 29 champs sur 36 séries : sélection fixe k=6/8/10, p=.5/.73/.8, groupe g=0, q1/q4, identité constante et IID non ordonné. Champs numériques, catégorie, refus et support préservés. Pas de certification physique du proxy MaxLyapunov et pas d'agrégat de dimensions.
- r=2,4,8 et n=128/256/512, scores T_log, d−r, (d−r)√n, (d−r)n. À n commun et r fixe, les quatre scores reproduisent mécaniquement le même ordre. On ne calcule pas un score de dimension moyen entre estimands.
- 4 portes descriptives préfixées par estimateur : précision de signe r4 en monofractal IID p=.5; stabilité à n en IID; classement du taux tangent q4>q1 sur un paire à n fixé; stabilité du plongement m/tau. Les seuils et les occurrences d'abstention sont dans protocol.json. Aucune optimisation ou réentraînement HELD.

## Résultats réservés

### Comptage, contrôle et portes

72 groupes, 1 368 vues de géométrie, 2 736 appels TwoNN/Levina–Bickel, 1 080 lignes de partitions, 288 témoins tangents exacts, 36 batteries de 29 champs (1 044 champs, refus compris). Les répétitions de vue sont dépendantes; seules les graines de groupe sont indépendantes. Deux vues du protocole q1_same_n/w_half sont volontairement identiques, de même q4_same_n/w_double. Toutes les observations et les états non estimables sont archivés, pas comptabilisés comme observations indépendantes.

Les huit portes descriptives échouent (0/8, quatre par estimateur). Le faible effectif de 6 par strate ne permet pas une conclusion d'équivalence ou une validation statistique universelle; ces critères sont des tests de faisabilité et falsification descriptive préfixés. La précision à référence 4, la stabilité au changement de support, le classement de taux physiques et la stabilité de plongement ne sont pas établis conjointement.

Les contrôles de structure, d'arithmétique et de recalcul indépendant réussissent 14 061 assertions sans importer le monolithe. Le rejeu intégral avec 3 workers au lieu de 2 reproduit exactement les cinq fichiers scientifiques et le JSON d'audit. Une répétition de mêmes graines ne constitue pas une nouvelle validation scientifique.

### Estimation monofractale, nuages IID de base n=256

| k | D0=D1=D2 (p=.5) | TwoNN médiane (catégorie correcte /6) | Levina–Bickel médiane (catégorie correcte /6) |
|---:|---:|---:|---:|
| 4 | 2,5237 | 2,4817 (6) | 2,8124 (6) |
| 6 | 3,7856 | 4,0802 (4) | 3,5909 (0) |
| 8 | 5,0474 | 4,9213 (5) | 5,2602 (6) |
| 10 | 6,3093 | 5,6832 (6) | 6,6620 (6) |

La catégorie utilise la bande d±0,25 autour de 4, non une nouvelle définition de régime. k=6 correspond à une valeur vraie dans cette bande, ce qui rend le résultat particulièrement sensible à la résolution statistique. Les bons classements loin de 4 ne sont pas une preuve de seuil physique.

### Changer d'observateur sans changer le processus idéal

| Variation autour de r=4 | TwoNN changements de catégorie /72 | Levina–Bickel changements /72 |
|---|---:|---:|
| IID n÷2 | 14 | 4 |
| IID n×2 | 9 | 6 |
| délai scalaire m8→4, tau2 | 51 | 63 |
| délai scalaire m8→16, tau2 | 44 | 24 |
| délai scalaire tau2→1, m8 | 37 | 21 |
| délai scalaire tau2→4, m8 | 33 | 16 |

Tous les groupes de ces comparaisons précises sont comparables; les catégories changent alors que le modèle générateur est inchangé. Pour unité ×2/÷2, aucune différence de valeur ni d'estimabilité dans les vues directes IID et trajectoires. Tester deux puissances de deux ne prouve pas l'invariance sous transformations arbitraires.

Sur un même support de 256 lectures, q1 contre q4, classer le taux tangent plus haut d'après la dimension estimée ne réussit que dans 36/72 cas TwoNN (score de concordance 50 %) et 41/72 Levina–Bickel (56,94 %). Les 72 paires sont disponibles; les quatre transformations de taille positive donnent exactement le même score pour chacun des trois r. Cela ne constitue pas une comparaison de modèles appris. Les q opérations sont un multiplicateur 4 du taux par itération définie du sous-système T^q, mais représentent aussi un facteur de cadence 4 sur le **même** processus T pour les observations de cet exemple. La valeur vraie par slot est alors ln3. Il est impossible d'inférer cette convention de temps à partir de d ou du signe T_log.

### Ce que la partition connue peut (ou non) mesurer

Exemple k=10,p=.8, six nuages IID de 256 points : les dimensions idéales sont exactement (6,3093, 4,5549, 3,5105). Voici les estimations du compte de cylindres, de Shannon plug-in et des collisions, médianes sur groupes estimables à chaque profondeur :

| ell | D0 occupation | D1 plug-in | D2 collision (disponibilité /6) |
|---:|---:|---:|---:|
| 1 | 4,3269 | 3,9122 | 3,4483 (6) |
| 2 | 2,5028 | 2,4912 | 3,4562 (6) |
| 3 | 1,6819 | 1,6817 | 3,1535 (3) |
| 4 | 1,2619 | 1,2619 | non estimable (0) |
| 5 | 1,0095 | 1,0095 | non estimable (0) |

À ell=4, les points sont tous dans des cellules distinctes. La borne d'occupation ln(256)/(4 ln3)=1,26186 est bien inférieure à D0. L'entropie empirique plafonne aussi; les collisions n'ont pas de paire, donc D2 n'est pas estimable. Disposer de la partition **exacte** et de la dimension théorique ne crée pas une résolution statistique inexistante. Ici le score T_log construit avec D0 d'occupation pourrait même changer de signe lorsque la résolution spatiale demandée augmente, sans transition. La mesure D2 peut être assez proche de sa référence à ell=1–2, mais elle concerne l'estimand de corrélation et non D0 ou D1.

### C6 et C8 : sous-ensemble des batteries de 29 champs

Sur les neuf strates fixées à l'avance (k=6/8/10, p=.5/.73/.8, g=0), un proxy MaxLyapunov numérique positif apparaît :

| Vue | Valeurs brutes positives /9 | Médiane brute par pas échantillonné | Qualification |
|---|---:|---:|---|
| q1 | 9 | .225304 | AVAILABLE_LOCAL_DESCRIPTIVE, physique non établie |
| q4 | 9 | .048990 | AVAILABLE_LOCAL_DESCRIPTIVE, physique non établie |
| identité constante | 0 (9 refus) | non estimable | REFUSED_PREFLIGHT |
| nuage IID non ordonné | 9 | .052240 | REFUSED_UNORDERED, physique non établie |

5/9 q4 donnent une valeur brute inférieure à q1 malgré un multiplicateur tangent mathématique plus élevé par itération T^q. La médiane q4 par slot physique déclaré (q=4) est .012247, alors que le taux tangent théorique de T par slot est ln3≈1,098612. Les proxys ne sont donc pas des estimations calibrées des exposants physiques. L'estimation temporelle brute d'une séquence de particules IID sans ordre peut être positive, alors que la métadonnée de qualification refuse précisément cet usage. **Un champ numérique positif n'est pas une preuve de chaos.** Les 9 refus de préflight sur l'identité ne certifient pas l'absence de mécanisme sur un ensemble non exploré; ils attestent seulement de la constance observée et de l'impossibilité d'estimer les champs à partir de cette vue.

Toutes les batteries sont conservées, y compris les champs catégoriels, les supports non qualifiés et les nuls d'observation. Pas d'adoption de C6 ou C8 par ces valeurs descriptives.

## Reproduction

1. Récupérer la source exacte séparée (Python, NumPy et SciPy) et vérifier son SHA :
   curl -fsSL https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/20c6d3056b95e08a12bcb8b653e07e8222ee0ea8/TLog_V3_2_5_Universel_Candidate.py -o monolith.py
   sha256sum -c SOURCE.sha256
2. Vérifier le protocole/code gelés : sha256sum -c FROZEN.sha256.
3. Exécuter dans un dossier neuf :
   OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python run_s76d.py --out replay --workers 2
   OPENBLAS_NUM_THREADS=1 python audit_s76d.py replay
4. Comparer les cinq fichiers à held/ et les empreintes replay_verification.json. Sur le même environnement (voir environment.json), le rejeu workers2→3 est exact. Cela ne certifie pas la portabilité flottante sous une autre architecture.

Le protocole et le code ont été sauvegardés et relus avant toute génération HELD. La seule exécution de développement utilise l'identifiant 99, exclu des réserves 0..5 ; aucun ajustement de seuil ni modèle ajusté. Le calcul d'audit séparé est indépendant de la source et ne réentraîne rien. Les données symboliques brutes sont régénérables par graines (et les entrées scalaires des batteries sont également stockées explicitement).

## Conclusion

La dimension de support, les dimensions pondérées d'information/corrélation et l'expansion dynamique sont trois familles d'estimands distinctes; aucune ne devient une nouvelle phase physique par franchissement de 4. Les identités de taille de T_log sont exactes, et ne génèrent aucune information indépendante à n fixé. C8 apporte la qualification explicite du support et du temps, mais une qualification déclarée n'est pas une intervention physique. C6 recherche une dynamique réellement expansive ou chaotique, que seule une mesure indépendante correctement qualifiée peut établir dans ce modèle. Ce banc ne valide aucun seuil universel, aucun ordre obligatoire des classes et aucune modification du monolithe.
