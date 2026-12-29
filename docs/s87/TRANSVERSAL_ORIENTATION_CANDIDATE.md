# Note théorique candidate S87 — orientation, pseudotemps et observabilité

Cette note est distincte du texte TLog original et de H8. Elle ne change ni la référence 4, ni les classes, ni le monolithe. Elle énonce une condition testable reliant coupe transversale, géométrie et dynamique.

## 1. Une propriété est-elle identifiable sans chronologie ?

Soit P une loi de trajectoires X(t) et O(P) l'ensemble des lois marginales des observations aux instants déclarés, sans appariement entre sujets. Une propriété θ(P) n'est identifiable par cette observation que si

    O(P) = O(Q)  implique  θ(P) = θ(Q).

Ainsi le support d'un nuage et certaines de ses dimensions sont des propriétés transversales potentiellement estimables. En revanche, les probabilités de transition, l'orientation temporelle, le temps de retour et certains indices de chaos ne sont pas en général déterminés par les marges. Dans S87-C, deux mécanismes ont exactement les mêmes lois marginales uniformes mais des transitions différentes; deux mesures appariées réduisent le risque optimal de 1/2 à 1/20. Le résultat est conditionnel au modèle et au protocole d'observation, non une loi clinique.

## 2. Un pseudotemps n'est pas l'horloge

Si des instantanés occupent une courbe injective sans branchement, si une observation indépendante identifie une origine a, et si la distance intrinsèque est suffisamment résolue, on peut définir un ordre par la coordonnée

    s(x; a) = dist_intrinsèque(a, x).

Dans le cas idéal d'une courbe simple à une dimension, cette distance croît avec la longueur d'arc depuis a. Elle fixe un ordre, mais non sa vitesse. Si une loi indépendante qualifie v(s)>0 (longueur par unité de temps), une durée peut alors être obtenue :

    Δt(s1,s2) = ∫[s1,s2] ds/v(s).

Sans v, une reparamétrisation monotone du temps laisse le support géométrique inchangé. Une boucle, des replis, des branches ou un contexte caché peuvent rendre s non injectif ou ambigu. Les mesures de S87-C illustrent ce phénomène : le graphe et la distance euclidienne retrouvent presque parfaitement l'ordre sur les familles ouvertes ancrées, mais ni le graphe ni la distance ne distinguent correctement l'ordre sur les replis et les boucles. Le graphe ne bat pas significativement la distance simple. Une couverture numérique de 100 % n'est donc pas une garantie d'observabilité temporelle.

## 3. Compatibilité avec TLog et les huit axes

- d_geom sur une coupe entre sujets est un estimand géométrique déclaré, non une dimension spatiale de l'organisme.
- D_dyn, taux de transition, mémoire, chaos et criticité dynamique nécessitent des observables ou des hypothèses d'identification indépendantes. Le fait qu'un score change de signe autour de 4 ne remplace pas ces observations.
- C1–C6 restent des axes candidats, non une chaîne imposée. Une propriété statique descriptive ne suffit pas à attribuer une classe de dynamique. C7 doit utiliser des modèles nuls compatibles avec le plan d'observation; C8 doit distinguer support estimable, orientation identifiée, durée calibrée, dynamique non identifiable.
- Le logarithme peut décrire un changement d'échelle physique déclaré. Une coordonnée de pseudotemps ne peut pas être substituée à une taille physique ou à un temps sans justification et étalonnage séparés. On conserve T_log=(d−4) ln(n) dans son statut hypothétique.

## 4. Règle opérationnelle proposée, pas encore adoptée

Qualifier séparément : coupe non ordonnée, instantanés répétés et appariés, ordre géométrique ancré, durée et cadence connues, puis flux complémentaire. Tester les mêmes décisions à budget égal contre des modèles simples; si le système présente des alias connus, s'abstenir ou demander une mesure complémentaire. Vérifier hors cohorte des gains avant toute intégration logicielle. L'intérêt transversal consiste précisément à déterminer quelles propriétés de l'état restent accessibles **sans** chronologie, et quelle information supplémentaire est indispensable à la dynamique.
