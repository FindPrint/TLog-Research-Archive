# S86-D — Acquisition complémentaire, observabilité et nuls nommés

## Résultat général

Sur de nouvelles familles de commandes (chirp et impulsions), le canal complémentaire signé réduit les erreurs de 240/480 à 33/480. Ce résultat reproduit une propriété conditionnelle d'identifiabilité du modèle synthétique, mais **ne valide pas une alerte de régime** : le seuil C7 couvrant les deux modèles nuls n'émet aucun dépassement sur les 480 vrais signaux. L'observation supplémentaire a réellement changé l'information disponible; les mots/classes appliqués aux mêmes mesures n'auraient pas cet effet.

## Contrat expérimental

- 240 mondes DEV issus de sinus/créneaux, 240 mondes HELD issus de chirp/impulsions (12 mondes indépendants par paire famille × D, D de 1 à 10). Deux labels opposés par monde, appariés; les deux décisions ne sont pas traitées comme deux mondes indépendants.
- D désigne le nombre de coordonnées latentes du modèle, pas une dimension fractale estimée, ni le nombre de points, ni le plongement m. La mesure de cette dimension et la référence 4 ne sont pas testées par ce mécanisme.
- La coordonnée signée est proportionnelle à une commande u, avec bruit AR, et son signe dépend du label y. La mesure de référence de magnitude, bruit et nuisance est identique entre y ±; la mesure redondante est une seconde lecture affine et bruitée de ce même signal. Le canal complémentaire mesure au contraire la coordonnée signée avec bruit propre. Le contrôle u est connu comme entrée du protocole, pas comme acquisition gratuite inconnue.
- Chaque bras reçoit deux mesures à n instants, de durée égale 1. Les trois densités 32, 64, 128 sont simulées séparément avec bruits appariés dans chaque densité, non des sous-échantillons d'une même trajectoire continue. Le score combiné utilise 448 acquisitions pour chaque bras, et choisit le score de corrélation signée de plus grande magnitude, sans apprendre sur la réserve. Les trois densités ne sont donc pas trois dimensions physiques ni trois durées différentes.
- Le gel préheld précède l'ouverture des graines HELD; publication privée et relecture SHA256 confirmées avant feu vert. Le monolithe V3.3.0 candidate conserve son empreinte.

## Décisions et interactions

| Bras | n=32 (erreur) | n=64 | n=128 | Trois densités combinées |
|---|---:|---:|---:|---:|
| Redondant | 50,00 % | 50,00 % | 50,00 % | 50,00 % |
| Complémentaire | 8,54 % | 11,67 % | 6,04 % | 6,875 % (33/480) |

Gain absolu des trois densités : 43,125 points de pourcentage, IC95 bootstrap par monde [40,000;45,833] points (20 000 rééchantillonnages), franchissant le critère préétabli de 10 points et borne inférieure positive. Le taux complémentaire sur chaque dimension D est compris entre 0 % et 10,42 %; sur les deux familles réservées, 4,58 % chirp et 9,17 % impulsions. Cette variation ne constitue pas une loi de D.

L'invariance de l'observation redondante est exacte pour 240/240 mondes, dans les trois densités. Toute règle ne voyant que ces observations identiques reçoit strictement la même entrée pour deux labels contraires, et ne peut mieux réussir que 50 % sur cette population équilibrée. Le témoin de mesure à cadence paire montre parallèlement que deux trajectoires ±sin(πt/2) sont identiques sur 33 instants pairs de 0 à 64; elles deviennent distinctes avec 33 instants incluant les positions impaires intérieures, même durée et même coût. Il s'agit d'un contre-exemple mathématique construit, et non d'une preuve de performance d'un instrument réel.

## C7 : modèle nul, pas une alerte automatique

Les seuils sont obtenus sur 480 mondes CAL par modèle nul, max de corrélation absolue à travers trois densités. AR indépendant et phase aléatoire (décalage circulaire de u plus bruit) sont nommés, et leurs seuils sont traités séparément; l'union prend le seuil le plus élevé. La réserve HELD contient 480 mondes indépendants par nul.

| Nul réservé | Complément seuil AR seul | Complément seuil union | Redondant seuil union |
|---|---:|---:|---:|
| AR indépendant | 73/480 (15,21 %) | 0/480 | 40/480 (8,33 %) |
| Phase aléatoire | 138/480 (28,75 %) | 0/480 | 62/480 (12,92 %) |

Les deux portes de FPR complémentaire (Wilson supérieur ≤10 %) passent; la borne Wilson à 0/480 est 0,794 %. **Mais la puissance empirique de l'union complémentaire est nulle : 0/480 vrais signaux dépassent le seuil.** Le bras redondant en dépasse 128/480 et n'en classe correctement que 64. Un contrôle des fausses alertes obtenu en refusant tout n'est pas une validation du détecteur. Le score signé résout une tâche de classification contrôlée, distincte de ce test de rejet de nul. Le transfert d'un seul nul AR aux nouvelles commandes n'est pas correctement calibré. Les intervalles Wilson concernent ces mondes simulés, non une population d'instruments réels.

## C8 : qualification de l'instrument et abstention

Une transformation affine de gain positif connu ou une inversion de signe connue se corrige exactement (correlation après correction vérifiée numériquement). La porte contractuelle refuse 480/480 orientations explicitement inconnues et 480/480 grilles déclarées incomplètes. Une inversion **non déclarée**, en revanche, est admise 480/480 et donne 447/480 erreurs (93,125 %). Il ne s'agit pas d'une détection automatique de la corruption physique.

L'ordre de confiance a été gelé sur DEV (quantiles de score absolu) sans optimisation HELD.

| Bras | Couverture (%) | Risque (%) | Borne oracle (%) |
|---|---:|---:|---:|
| Complément | 100,00 | 6,875 | 6,875 |
| Complément | 89,79 | 4,64 | 0 |
| Complément | 81,04 | 2,57 | 0 |
| Complément | 55,63 | 0,75 | 0 |
| Redondant | 99,58 | 50,00 | 49,79 |
| Redondant | 87,08 | 50,00 | 42,58 |
| Redondant | 79,58 | 50,00 | 37,17 |
| Redondant | 56,67 | 50,00 | 11,76 |

La borne oracle est max(0,k−C)/k pour k décisions conservées et C décisions initialement correctes. C'est une limite théorique optimiste; dans l'alias exact, une sélection observant la même mesure et sa confiance conserve ou rejette les deux labels ensemble, de sorte que le risque de 50 % persiste, même quand la borne combinatoire baisse. La borne oracle seule est donc insuffisante pour identifier la faisabilité effective de l'abstention.

## Diagnostic des 29 champs, familles historiques et H8

Chaque moteur gelé est exécuté sur 40 courbes de 64 points par phase (10 D × 2 labels × 2 bras), soit 80 batteries HELD et 80 DEV. Les champs non estimables restent absents. L'ordre temporel et le pas synthétique sont déclarés, pas certifiés comme horloge physique.

| Moteur | Champs réservés au total | Numériques disponibles | Catégories | Non estimables | Paires redondantes égales | Paires complémentaires différentes |
|---|---:|---:|---:|---:|---:|---:|
| Natif | 1160 | 1036 | 40 | 84 | 290/290 | 241/290 |
| F3 | 1160 | 1045 | 40 | 75 | 290/290 | 246/290 |

Les différences sont des comparaisons exactes de valeur, et peuvent inclure un changement de disponibilité. Elles n'établissent pas la pertinence des 29 champs pour la classification ni une supériorité sur le score simple. Les valeurs identiques suite à une observation redondante sont compatibles avec le théorème de l'alias. Les champs disponibles par famille historique C1–C4 sont consignés dans results.json, sans renommer ces familles en axes H8 ni fabriquer une agrégation unidimensionnelle.

Concernant les axes candidats H8 : C1–C6 ne reçoivent pas de verdict physique sur ce banc contrôlé (aucune mesure indépendante du confinement, de la criticité, du chaos, etc.). C7 identifie explicitement les nuls et leur manque de puissance sous l'union; C8 distingue les déclarations vérifiables (orientation/grille), l'identifiabilité exacte, et les biais invisibles. Ces contrats sont transversaux et ne forment pas une chaîne de régimes. Le modèle de D étant connu, on peut tester la dépendance à D de l'erreur, pas conclure que d estimé vaut D ni déplacer la référence 4.

## Bilan

- Gain complémentaire confirmé dans ce modèle construit et dans deux familles de commandes nouvelles, à budget et durée égaux.
- Deux nuls complémentaires contrôlés ensemble, mais sans puissance; aucun détecteur de rupture ou de régime adopté.
- Qualifier l'orientation instrumentale, le support, les nuls et l'observabilité reste essentiel. Disposer d'un canal réellement indépendant peut lever l'alias, mais une mauvaise orientation inconnue peut ruiner ce gain.
- Piste à suivre : poursuivre sur une source réelle indépendante où les modalités captent effectivement des informations différentes, avec calibration de leur orientation et budgets égaux. Ne pas transférer un succès sur construction synthétique à une loi physique universelle ni ajouter une règle au monolithe avant réplication.

Les 79 contrôles d'intégrité, d'arithmétique et de rejeu passent. Le seuil gelé et les résultats DEV, ainsi que la réserve HELD, sont reproduits exactement à l'octet près dans l'environnement de calcul. La preuve publique n'inclut ni données privées ni modèle modifié; la totalité des observations synthétiques peut être régénérée.
