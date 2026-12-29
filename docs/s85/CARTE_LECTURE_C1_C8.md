# Carte de lecture C1–C8 : linéarité, non-linéarité et coexistence

**Proposition opératoire, non nouvelle théorie validée.** Cette carte accompagne H8 candidate, ne modifie ni H4 ni les textes originaux. Une classe est un ensemble d'hypothèses mesurables, pas une étiquette exclusive. Le même système peut être reconnu selon plusieurs axes, changer d'axe avec l'échelle, ou rester indéterminable.

Trois propriétés distinctes à renseigner pour un système observé :

- **Dynamique d'état** : une évolution est-elle compatible avec un opérateur affine/linéaire sur le support déclaré, ou exige-t-elle des termes non linéaires ?
- **Réponse** : sous perturbations réellement déclarées, les lois de superposition, d'échelle, de retour et de mémoire tiennent-elles sur l'intervalle étudié ?
- **Observation** : la transduction, la reconstruction, le filtrage, la cadence, la résolution, les supports ou les masques peuvent-ils créer ou effacer une structure ?

Le caractère *mixte* signifie dépendance au contexte, à l'échelle ou à une composante, plutôt qu'un état universel intermédiaire. Un résidu de modèle linéaire n'est pas, seul, une preuve d'une dynamique non linéaire.

| Axe H8 | Témoins compatibles avec linéaire | Témoins de formes non linéaires, sous conditions | Limite à conserver |
|---|---|---|---|
| C1 Confinement | amortissement/stabilité linéaire, réponse bornée | bassin d'attraction, bornes dynamiques, fuite et retour | Un capteur comprimé peut afficher une saturation même si l'état croît. |
| C2 Saturation-rugosité | rugosité d'une série linéaire stochastique, spectre | rugosité et ordre non linéaires, changements de forme | Rugosité ≠ dimension physique, ≠ saturation dynamique. |
| C3 Criticité-transition | franchissement d'un seuil déclaré ou changement spectral | bifurcation, hystérésis, transition discontinue | Une dimension proche de 4 ou un seuil statistique ne certifie pas la transition. |
| C4 Criticité-ralentissement | temps de retour, autocorrélation, réponse linéarisée proche d'une instabilité | ralentissement dépendant d'état, mémoire et réponse conditionnelle | Le ralentissement peut aussi provenir de l'instrument ou du changement de cadence. |
| C5 Complexité | nombreux modes linéaires, sous-espaces, corrélations complexes | couplages et interactions, multi-échelles, géométrie non linéaire | La complexité élevée n'impose ni instabilité ni chaos. |
| C6 Chaos | croissance finie possible dans un système linéaire ou non normal | étirement/repliement, sensibilité et invariants dynamiques sous hypothèses | Bruit ou exponentiel transitoire ne suffisent pas ; chaos et confinement peuvent coexister. |
| C7 Nuls | modèles linéaires, surrogates préservant les observables déclarées | modèles nuls non linéaires appropriés, monotones, conditionnels, instrumentaux | Rejet du nul ≠ preuve de mécanisme ni causalité. Contrôle global préfixé. |
| C8 Observabilité | support, cadence, rang, mesure indépendante, domaine valide | transformation de capteur, alias, interactions non identifiables | Déclarer refus, hors support et incertitude ; ne pas forcer une valeur ou une classe. |

## Organisation expérimentale

Conserver les 29 champs typés, leurs disponibilités et leur provenance, en évitant d'ajouter ou de moyenner des unités incompatibles. Regrouper par familles d'estimands, non par simple proximité numérique. Faire varier individuellement et conjointement le système, les perturbations et le capteur; expliciter le nombre total de mesures, la cadence et les supports d'ajustement. À chaque origine, les horizons micro/méso/macro désignent des supports mesurés, pas une échelle absolue universelle. Les neuf orientations doivent distinguer constat rétrospectif et véritable prédiction.

Une structure trouvée sans labels sur le développement doit être gelée avant évaluation sur des groupes indépendants, avec un témoin de stabilité des clusters, des partitions concurrentes appariées et une comparaison aux mesures simples. Les labels ne servent pas à créer la partition. Une relation simultanée ou un produit commutatif n'est pas une orientation causale; une boucle physiquement signée exige un protocole capable d'identifier ses chemins.

TLog original et l'hypothèse 4 restent inchangés. Une forme linéaire, logarithmique ou puissance observée sur un rapport d'échelles ne mesure pas automatiquement D, et ne justifie pas de déplacer la référence. La calibration de D par flot physique exige une interaction, un axe de rapport d'échelles, un couplage positif brut et des ancres indépendantes admissibles.

Voir les résultats S85 indépendants pour les tests effectifs. Cette carte n'est pas un algorithme de verdict automatique.
