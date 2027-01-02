# Quand deux marcheurs ne mesurent pas le même retour : symétrie, densité et temps renversé

Cette note est une démonstration algébrique indépendante de S120, pas une mesure de dimension dans un système naturel.

Soit P une matrice de transition stochastique finie et π une mesure stationnaire strictement positive, déterminée indépendamment de la question. La chaîne renversée sous cette mesure est P*(i,j)=π_j P(j,i)/π_i. Par stationnarité, P* est stochastique ; pour tout entier t≥0, P*^t(x,y)=π_y P^t(y,x)/π_x.

Deux trajectoires indépendantes issues du même sommet x, une de P et une de P*, ont un indicateur de rencontre à deux temps s,t. Sa moyenne pondérée est exactement

∑_y (π_x/π_y) P^s(x,y) P*^t(x,y)
= ∑_y P^s(x,y) P^t(y,x)
= P^{s+t}(x,x).

Si P est réversible, P*=P et la mesure pondérée de deux trajectoires avant coïncide avec le retour. Sous réversibilité et π uniforme, les poids sont tous 1 : la rencontre brute suffit, ce qui est le cas symétrique utilisé en S120. Sinon, ni les rencontres brutes, ni la seule pondération avec deux trajectoires avant ne garantissent l'identité. Il faut déclarer le noyau, la mesure de référence, le sens du temps, les conditions initiales et l'indépendance des deux trajectoires. On ne peut pas déduire une causalité d'une différence entre les deux sens.

Exemple réversible non uniforme : chaîne paresseuse sur le chemin 4 sommets, départ à une extrémité. Pour s=t=1, rencontre brute 1/2, retour 3/8, rencontre pondérée 3/8. Exemple dirigé : cycle à quatre sommets avec probabilité 7/10 avant, 1/10 arrière, 1/5 immobile. Deux marcheurs avant se rencontrent avec probabilité 27/50, tandis que le retour vaut 9/50. Un marcheur avant et un marcheur renversé donnent exactement 9/50. Ce n'est pas une inversion de signe instrumentale : la définition de l'observable est différente.

**Lien avec w de TLog.** Le poids w(x,y)=π_x/π_y est mesurable ou déclaré via la mesure stationnaire indépendante, jamais un coefficient libre ajusté pour retrouver 4. Il corrige précisément la comparaison dans ce contrat réversible/renversé. Sans mesure stationnaire qualifiée, ce poids ne peut pas être inféré arbitrairement et l’identité de retour reste non qualifiée.

Autre conséquence C9/C10 : si on utilise Y=(π_x/π_y) lorsque deux marches indépendante se rencontrent en y, sinon 0, la variance est ∑(π_x/π_y)^2 P^s(x,y) P*^t(x,y) − P^{s+t}(x,x)^2. Celle d'un indicateur direct du retour est p(1−p). L'identité des moyennes n'implique pas l'égalité des coûts ni des variances. Les poids peuvent amplifier fortement les événements rares. Les temps nuls ou retours certains rendent la comparaison de variance non définie ; ils restent comptés.

## Contrôles exacts

15 chaînes rationnelles (cycles, chemins, étoiles, réseaux pondérés et cycles dirigés, 3 tailles), tous sommets et s,t=0…8, deux rejeux JSON identiques.

- 6 480 identités de retour avant/renversé exactes.
- 5 184 identités pondérées réversibles exactes, dont 1 296 identités brutes lorsque π est uniforme.
- 4 023 écarts bruts au retour ; 1 024 écarts pour la version pondérée **deux avant** en régime non réversible.
- 6 480 variances calculées : 80 rapports non définis, 3 401 égaux, 1 347 supérieurs et 1 652 inférieurs à la variance directe. Le rapport va de 0,301132 à 6. Sur l'étoile à sept sommets, la variance de la paire pondérée est 3/2 contre 1/4 pour le retour direct.
- Aucune qualification de dimension naturelle, aucune mesure de temps de calcul ou de coût physique. Le choix d'acquisition doit respecter ces prémisses ainsi que la disponibilité de π et de P*. Les valeurs exactes ne démontrent pas la validité des prémisses dans des données observées.

Ce résultat prépare les extensions de S120 : la même référence spectrale conditionnelle ne doit pas être transposée d'une observable de retour à une rencontre sans examiner la symétrie, le poids stationnaire et le sens du temps. Les classes C1–C10 restent des questions transversales distinctes.

## Extension : le retour ne conserve pas le sens de circulation

Le retour P^t(x,x)=P*^t(x,x), car le facteur π_x/π_x s'annule sur la diagonale. Les lois de retour, dimensions spectrales dérivées et traces sont donc identiques sous renversement de la chaîne. En revanche, le courant stationnaire orienté J(i,j)=π_iP(i,j)−π_jP(j,i) change exactement de signe sous P*. Il existe ainsi des systèmes qui ont le même retour à toutes les échelles mais des orientations opposées. Une mesure scalaire du retour ne peut identifier le signe du courant ; une observation orientée complémentaire est nécessaire. Ce fait ne distingue pas à lui seul rotation régulière, instabilité ou chaos.

Extension gelée séparément après le premier calcul : 1 360 égalités de diagonale et 450 inversions exactes de courant, dont 32 composantes non nulles. Deux rejeux identiques. Ce n'est pas un échantillon physique indépendant du premier banc, mais une nouvelle identité testée sur les mêmes chaînes exactes.
