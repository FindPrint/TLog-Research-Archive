# S75-D — Géométrie, dynamique et référence 4

## Objet

Ce banc falsifie la confusion entre dimension du support mesuré, dimension spatiale déclarée, dimension du plongement et dynamique. Il n'introduit aucune modification de V3.2.5. Les modèles sont des diffusions synthétiques exactement définies, et non des expériences physiques réelles.

- D dimensions physiques déclarées, d coordonnées actives (les autres fixées) : (D,d) = (2,2), (4,2), (4,4), (8,2), (8,4), (8,8).
- Mouvement brownien actif libre, réfléchi sur [0,L]^d et périodique sur le tore plat d-dimensionnel ; même bruit et état initial par groupe.
- À t>0, le processus libre et le processus réfléchi ont chacun une densité absolument continue dans l'espace actif de dimension d ; le tore a intrinsèquement dimension d. La dimension de support du tore est inchangée si on utilise un plongement extrinsèque dans R^(2d). On ne confond pas cette dimension ambiante avec D.
- 72 groupes indépendants réservés, chaque groupe possède des conditions appariées. Une batterie de vues ne constitue pas une batterie de groupes indépendants.
- Deux géométries directes : particules indépendantes (IID) observées simultanément à t=16, trajectoire temporelle corrélée. Puis reconstruction scalaire par plongement de Takens à m et τ fixés. La diffusion stochastique n'est pas un attracteur déterministe ; sa reconstruction scalaire possède une densité de dimension m (hors singularités de mesure) sur l'espace des délais, même lorsque d est plus grand ou plus petit. L'estimateur appliqué à un seul chemin corrélé peut néanmoins être biaisé.
- Variations indépendantes à l'intérieur de la grille : n×2/÷2, w×2/÷2, L×2/÷2 et changement d'unité pur ×2/÷2 ; m et τ×2/÷2 sur la même observation de base. n est un nombre de points, w la durée réelle en unités de temps du modèle, L la longueur caractéristique de l'espace du modèle. Pour les trajectoires, durée constante et n variable impliquent nécessairement une cadence variable. Cette contrainte est tracée, jamais cachée.

## Contre-exemple analytique

On pose dX=dW, générateur 1/2 Δ. Sur [0,L] en condition réfléchissante, le mode cos(πx/L) satisfait la condition de Neumann, de taux de relaxation λ_R = π²/(2L²). Sur le cercle de période L, le mode cos(2πx/L) a taux λ_P=2π²/L². En stationnarité uniforme, l'autocorrélation normalisée vaut exp(−λt). Le mouvement libre vérifie E||X(t)−X(0)||² = d t. Ces résultats découlent de la dérivation seconde des modes et de la covariance brownienne, sans référence à un seuil dimensionnel.

À d=4, T_log=(d−4)ln n est exactement nul pour les trois systèmes, bien que la frontière, la dynamique de retour et la croissance spatiale diffèrent. À d fixé, L×2 divise les taux par quatre et L÷2 les multiplie par quatre ; T_log calculé avec le nombre d'observations n fixé ne varie pas. Cela réfute une lecture universelle du signe comme certifiant ces mécanismes. Ce résultat ne réfute pas une application particulière de la référence 4 à des phénomènes autres que ces diffusions.

Pour tout n>1, T_log et d−r ont même signe ; les scores (d−r)ln n, (d−r)√n et (d−r)n ont exactement le même ordre au sein de paires de même n. Pour n variable, leurs amplitudes changent différemment, et il faut mesurer un avantage hors échantillon plutôt que lui attribuer une information indépendante. Une formule utilisant ln(L/L₀) diffère : elle peut s'annuler ou changer de signe par simple passage de L/L₀=1, et ne doit pas être assimilée à ln n avec n>1. La convention L₀=1 en unités physiques de simulation est seulement illustrative.

## Reproduction

- Consulter `protocol.json` et `FROZEN.sha256`. Le protocole et le code ont été sauvegardés avant les groupes réservés. Aucun modèle ajusté : les seuils, orientations et critères sont fixés, aucun fit à sauvegarder.
- Récupérer la source active exacte : `curl -fL https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/aaee875df4117f7be0525dfcfdc7aae53e3d93ea/TLog_V3_2_5_Universel_Candidate.py -o monolith.py`; `sha256sum -c SOURCE.sha256`.
- Exécution : `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python run_s75d.py --out replay --workers 2`.
- Contrôle indépendant du calcul des résumés (sans recharger le monolithe) : `python audit_s75d.py replay`.
- Les graines par groupe déterminent les trajectoires et les nuages bruts. Les 54 séries utilisées par la batterie de 29 champs sont également conservées explicitement avec leurs sorties qualifiées.

## Résultats réservés

### Compteurs et portes

- 72 groupes, 4 536 vues, 9 072 appels géométriques TwoNN/Levina–Bickel et 54 batteries natives qualifiées (1 566 champs), 54 contrôles séparés de modes physiques avec 8 192 particules indépendantes par contrôle.
- 0/6 portes descriptives préfixées (3 par estimateur) : précision du signe autour de 4 en IID, stabilité sous modifications de l'observation, classement confinement/libre. Ne pas lire ces portes comme des tests statistiques universels. Les 9 072 mesures ne sont pas indépendantes, elles sont appariées dans les 72 groupes.
- 6 036 contrôles de structure et recomputation des résumés réussis. Les 192 configurations de classement apparié concordent exactement pour d−r, T_log, (d−r)√n et (d−r)n. Cela ne compare pas un apprentissage multivarié : même n et même r à l'intérieur de chaque paire, donc classement mécaniquement identique. Aucun effet de formule n'est revendiqué.

### Dimension d=4, n=256 particules IID, reconnaissance de la bande [3,75; 4,25]

| Géométrie | TwoNN | Levina–Bickel |
|---|---:|---:|
| Réfléchissante | 10/24 | 6/24 |
| Périodique | 14/24 | 0/24 |
| Libre | 15/24 | 20/24 |

Toutes les estimations sont disponibles dans ces cellules. La connaissance géométrique de d=4 n'est pas une garantie de précision de l'estimateur à soutien fini. Pour d=2 et d=8, le signe par rapport à 4 est correct dans toutes les cellules IID de base (36/36 puis 12/12 respectivement) pour les deux méthodes et chaque topologie ; cela reflète la séparation plus large des dimensions, sans démontrer une frontière physique.

### Changement d'instrument sans changement du processus

À m=8, τ=2, le délai scalaire périodique présente des médianes de dimension estimée 5,772 (TwoNN) et 5,798 (LB). Avec m=4, τ=2, mêmes valeurs observées, elles deviennent respectivement 3,299 et 3,215 : les catégories autour de 4 changent **72/72** pour chacun. Il s'agit de la géométrie stochastique de l'espace de délai, pas d'un changement de dimension physique. Les catégories sont définies par la bande ±0,25 en d, non par un seuil arbitraire de score.

En nuage direct temporel périodique, doubler la durée w à n fixé modifie la catégorie r4 de TwoNN dans 16/72 groupes. En IID réfléchi, doubler n modifie la catégorie LB de 14/72. En revanche, changer seulement l'unité (facteur 1/2 ou 2 de toutes les coordonnées observées) produit exactement zéro différence de valeur et zéro changement d'estimabilité dans les contrôles directs. L'invariance à ce changement d'unité binaire ne valide pas l'invariance aux observations ni la stabilité dynamique.

### Le classement local dépend de la topologie et du support

À n=256, r=4, score orienté (plus bas = confinement), paires de même D,d,n,w,L :

| Estimateur, support | Réfléchi vs libre | Périodique vs libre |
|---|---:|---:|
| TwoNN IID | 48/72 | 23/72 |
| LB IID | 71/72 | 19/72 |
| TwoNN trajectoire | 26/72 | 24/72 |
| LB trajectoire | 12/72 | 2/72 |

Le très bon classement local 71/72 de LB sur le cas réfléchi IID pourrait résulter de la densité locale, de la frontière du cube et de la taille de voisinage : il ne transfère ni à une autre topologie bornée ni à une observation temporelle corrélée. La vérité d=4 seule est rigoureusement identique entre les systèmes et ne peut classer les paires assorties ; aucune calibration ne doit interpréter automatiquement ces écarts comme une dynamique différente.

### Mesures physiques indépendantes

À d=4, L=1, t=1/8, les valeurs simulées des observables et leurs attentes exactes :

| Système et observable | Simulation | Attente | SE Monte Carlo |
|---|---:|---:|---:|
| Réfléchi, autocorrélation normalisée du mode | 0,536523 | 0,539641 | 0,009564 |
| Périodique, autocorrélation normalisée du mode | 0,081677 | 0,084805 | 0,011097 |
| Libre, déplacement quadratique moyen | 0,497738 | 0,5 | 0,003858 |

Les 54 contrôles montrent un écart maximal 1,821 SE Monte Carlo. Les mesures de modes ne sont pas commensurables avec le déplacement quadratique ; on ne les moyenne pas. Elles vérifient numériquement les références physiques déterminées par le modèle, pas une propriété universelle de TLog. Le facteur 4 des taux de relaxation possède ici une origine spectrale explicite (carré de la fréquence spatiale 2π/L contre π/L), sans aucun rapport démontré avec la dimension critique 4 de TLog. Une coïncidence numérique ne constitue pas une justification.

### Limites

Le banc utilise des diffusions idéalisées et seulement six paires D,d, trois topologies et trois tailles physiques. Il ne couvre pas des fractales non entières ni les points critiques thermodynamiques. Le support de délai stochastique est mathématiquement différent d'un attracteur déterministe ; pas de certification de chaos. Les estimateurs de dimension peuvent être très précis sur d'autres géométries ou tailles. Les références 2,4,8 sont contrôlées séparément dans les sorties, aucune n'est optimisée a posteriori. Les estimations sont descriptives, avec états de qualification et valeurs absentes conservés, sans moyenne des 29 champs.

## Conclusion pour S75

C1 (confinement réel) exige une observable de domaine et des hypothèses dynamiques ; C4 (ralentissement) exige une observable de réponse et une échelle physique ; C8 doit qualifier le support, la géométrie et le type de mesure. Les estimations de d peuvent décrire la géométrie des données, mais ne remplacent pas ces trois informations. S75-D ne recommande aucune modification de la formule originale, aucun seuil alternatif, aucune classification physique nouvelle et aucune modification du monolithe.

### Clarification d'audit externe

Le protocole liste n, w, m et τ dans les contrôles primaires d'instabilité. La porte agrégée `measurement_stability` du programme gelé porte effectivement sur les variations n et w en géométrie directe ; les variations m et τ sont évaluées séparément dans `delay_geometry`. C'est une distinction entre la description du protocole et la portée effective de la porte. Les deux portes d'instabilité échouent déjà sur n/w ; les écarts m/τ (72/72 changements autour de 4 en géométrie de délai périodique pour m8→4) échoueraient également à la limite de 5%. Aucun résultat, seuil ou code gelé n'a été modifié suite à cette clarification.
