# S43-C — Carte de l'identifiabilité des termes de T_log

## Résumé

378 batteries natives, 27300 cellules factorielles (22810 numériques et 4490 indisponibles). Identité T/log(n)=d−d_c : erreur relative maximum 1.7e-16. Cette égalité n'est pas une preuve de vérité physique. Les résultats étudient une représentation sans établir une nouvelle théorie.
## Témoin instrumental direct
Sur 1 024 mêmes points IID, tau=1, m=3,5,8,12 : LB=3,272; 5,309; 8,015; 11,067. T_log=−5,048; +9,076; +27,833; +48,983. Aucune modification du processus. La différence n'est pas une transition physique. La taille brute n, la taille effective pour la moyenne, la taille géométrique du système et la fenêtre ne sont pas des variables interchangeables. ESS ne doit pas être interprétée comme nombre exact d'états indépendants (en particulier marche aléatoire).

Pour deux instants, si d_c change comme n : ΔT=(d₁−d₀)ln(n₁) − (d_c,1−d_c,0)ln(n₁) + (d₀−d_c,0)ln(n₁/n₀). Le script math_witness vérifie un exemple. Même système et d inchangé : n seule change amplitude. n variable peut inverser le classement de deux valeurs, mais cette information provient uniquement des tailles. À n>1 et référence fixe le signe est exactement celui de d−d_c.

## Fenêtres et cadence : réserve temporelle
Les figures suivantes sont des **descriptions**, pas des taux de détection. Chaque famille a deux trajectoires réservées, six groupes graine×phase pour comparer 3 fenêtres, deux paires de cadence autour de la coupure. La coupure est fictive sur les cinq témoins stationnaires/chaotiques sans changement (la marche aléatoire n'est pas stationnaire).
| Famille | F1 SAT/CRIT/DIV/missing (20 profils) | LB bascules de fenêtre/6 | LB bascules cadence/2 | TwoNN bascules fenêtre/6 | F1 bascules fenêtre/6 | ESS/n médiane |
|---|---|---:|---:|---:|---:|---:|
|ar09|20/0/0/0|6|0|6|0|0.0954259|
|arstep|20/0/0/0|2|1|4|0|0.209123|
|henon|20/0/0/0|0|2|0|0|1|
|logstep|20/0/0/0|2|2|0|0|1|
|sine|20/0/0/0|0|0|0|0|0.102012|
|walk|20/0/0/0|1|0|4|0|0.0409242|
|white|20/0/0/0|0|0|3|0|1|

### Variation d'embedding
Sur mêmes données, un changement parmi les 12 couples (m,tau) a changé la bande descriptive SAT/CRIT/DIV. Les comparaisons ne créditent pas un basculement de disponibilité seul. Les tailles comptées sont des profils corrélés, non des réplications indépendantes.
| Famille | LB (bascule/profils avec ≥1 valeur) | TwoNN |
|---|---:|---:|
|ar09|2/2|2/2|
|arstep|2/2|2/2|
|classical|28/28|28/28|
|henon|2/2|2/2|
|logstep|2/2|2/2|
|quantum|28/28|28/28|
|sine|0/0|0/0|
|walk|1/2|2/2|
|white|2/2|2/2|

Pondération : dans 122/122 profils temporels de réserve avec deux valeurs, le verdict de la résultante native change quand on modifie ses poids dans une grille illustrative sans recalibration. C2 ici proxy D_F1 (pas le plateau F2), C3=LB. Ce test n'est pas une validation des poids d'évidence. Angles fictifs de −θ,0,+θ : θ=30°,60°,90°,120° ; sur 122 triplets le rapport max/min des normes médian est 2.86436. Ces angles ne sont pas utilisés dans la résultante euclidienne native V2.5.4 ; la construction illustre le problème de choix métrique non justifié.

## Ising exact (classique et quantique)
Contrôle connu, mesures simulées par tirage IID de la distribution exacte. La température de transition thermodynamique 2,269185314 et le champ g=1 ne sont pas des singularités de ces petits systèmes. La méthode simple physique exacte est une référence avec davantage d'information (oracle), pas un comparateur à budget d'observation égal. Le comparateur accessible à budget égal est la variation de M² empirique. Les deux répétitions sont appariées à l'intérieur du même système ; seuls 4 systèmes de réserve indépendants. Chaque comparaison à n fixe a nécessairement le même classement d−4 et T_log. Le plus petit |d−4| est un candidat exploratoire pour crit, pas une règle valide.

| Domaine (sites) | n | Minimum abs(d−4) | Max gradient d | Max gradient M² empirique | Référence physique exacte |
|---|---:|---|---|---|---|
|classical (12)|64|2.5|1.9, 2.1|2.1, 2.269185314|2.5|
|classical (12)|128|3.2|1.9, 2.1|2.1, 2.269185314|2.5|
|classical (16)|64|2.5|1.9, 2.1|2.269185314, 2.5|2.5|
|classical (16)|128|3.2|2.1, 2.269185314|2.5, 2.8|2.5|
|quantum (7)|64|1.0|1.0, 1.1|0.9, 1.0|0.8, 0.9|
|quantum (7)|128|1.0|0.8, 0.9|0.9, 1.0|0.8, 0.9|
|quantum (9)|64|1.3|0.8, 0.9|1.0, 1.1|0.9, 1.0|
|quantum (9)|128|1.3|0.6, 0.8|1.0, 1.1|0.9, 1.0|

Axes directionnels contrôle↔ancres (C1 plancher, C2 proxy F1, C3 LB, C4 dimension spectrale qualifiée) : {'NON_ESTIMABLE_MISSING': 12, 'executed': 36}. Les valeurs manquantes ne sont pas compactées, ni imputées. 48 orientations prévues. Trois substituts seulement : la résolution p minimale unilatérale .25 rend toute interprétation significative à 5 % impossible.

## F1/F2 avant/autour/après
Les appels F1 authentiques sont identiques à la reconstruction de la batterie sur les 12 profils. F2 en budget allégé B=3 n'est qu'une loupe descriptive, ni validation ni jugement statistique : {'pas de plateau': 11, 'indéterminé': 1}. C4 portes : {'NON_APPLICABLE_NON_POWERLAW': 10, 'DEGRADED': 1, 'PASS': 1}.
Références C2-support IAAFT descriptives : [2.7928, 1.982, 2.1995, 2.6293, 2.0273, 2.1355, 1.1888, 1.735, 1.8294, 1.7581, 1.9612, 2.6732]. Ce ne sont ni des d_c universelles, ni des estimations de quantile 95 % suffisamment stables avec B=3.

## Conclusion et limites
Ne pas substituer n_eff, nombre de nœuds ou taille de fenêtre sans contrat de mesure. Ne pas déduire de l'égalité T/log(n) que tous les usages de n sont inutiles : conserver ces variables comme covariables distinctes, calibrées conjointement sur tâche indépendante. Ne pas traiter les intervalles voisins de T_c ou g=1 comme preuve d'une phase nouvelle. Ne pas interpréter les directions de flux, les angles ou les changements de poids comme causalité. Il faut comparer des résidus de désaccord par estimateur contre des nuls compatibles et calibrer la famille entière avec une réserve indépendante ; voir banc C4 distinct. Le banc présent ne fournit pas une nouvelle classe C5 ni un gain physique confirmé.

Outil historique non modifié. Les sorties des 29 champs sont conservées y compris anomalies numériques. Le banc n'a pas testé de dispositif physique quantique, ni un thermodynamic scaling collapse, ni de modèle opérationnel de prédiction hors famille. Toutes les comparaisons de support/embedding sont exploratoires et doivent être reproduites sur une réserve plus vaste.

## Vérifications supplémentaires et sensibilité post-hoc

Carte des supports de plongement : 47880 cellules (45820 numériques, 2060 indisponibles), erreur relative maximum de l'identité 1.55e-16. n_vecteurs=n−(m−1)τ ne vaut ni taille physique du système ni nombre d'observations indépendantes. Les 42 références exactes ont été vérifiées indépendamment (matrice de transfert et énergie/mx fermioniques). Les 6 rejeux des 29 champs, ancres et plongements sont strictement identiques.

- classical: F1 {'SAT': 56}; LB 5 valeurs de plongement >1000. Le basculement de bande subsiste dans 28/28 profils après exclusion post-hoc illustrative des extrêmes; TwoNN 0 extrêmes, 28/28 basculements. Cette exclusion n'est ni une correction validée ni un critère d'adoption.
- quantum: F1 {'SAT': 56}; LB 3 valeurs de plongement >1000. Le basculement de bande subsiste dans 28/28 profils après exclusion post-hoc illustrative des extrêmes; TwoNN 0 extrêmes, 28/28 basculements. Cette exclusion n'est ni une correction validée ni un critère d'adoption.

Le libellé natif « SOLIDE » (classical 9 sites, C3→contrôle physique) a p_emp=0.25. Il est purement descriptif et incompatible avec un rejet à 5 % (B=3). Le libellé ne doit donc jamais être interprété comme une preuve statistique.

Trois axes reproduits exactement hors durée de calcul (NON_EVALUABLE, NON et SOLIDE).
