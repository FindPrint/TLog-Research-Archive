# Valeur conditionnelle d'une observation complémentaire
## Proposition mathématique — distincte d'une validation empirique

Soit une cible binaire Y, et H l'ensemble des observations et du contexte autorisés avant une nouvelle acquisition. Considérons un menu fini Z_1,…,Z_m de mesures supplémentaires de même coût, disponibles dans ce contexte. On suppose ici que les probabilités conditionnelles de la distribution jointe de Y, H et Z_j sont connues. Il ne s'agit pas d'une hypothèse satisfaite automatiquement par le monolithe ou une cohorte finie.

Posons p=E(Y|H), p_j=E(Y|H,Z_j). Le risque de Brier conditionnel minimal avant nouvelle acquisition est p(1-p). Après acquisition j, le risque moyen conditionnel minimal vaut E[p_j(1-p_j)|H]. La réduction vaut exactement

```
G_j(H) = E[(p_j-p)^2 | H] ≥ 0 .
```

Preuve : E[p_j|H]=p par la tour d'espérances ; en développant le carré, p(1-p)−E[p_j(1-p_j)|H]=E[p_j²|H]−p². En particulier, pour une mesure Z_j qui n'est qu'une fonction déterministe de H, p_j=p et G_j=0. Une mesure aléatoire conditionnellement indépendante de Y sachant H donne également zéro. Cette proposition porte sur la vraie loi conditionnelle, non sur un gain estimé parmi des dizaines de transformations. L'absence de gain Brier pour une cible binaire implique que sa probabilité conditionnelle ne change pas, pas que Z_j soit inutile pour toute autre tâche.

Si une politique choisit j après avoir observé H et avant de voir Z_j, le meilleur gain moyen réalisable sous ce modèle et à coût identique est

```
G_adapt = E[max_j G_j(H)] ≥ max_j E[G_j(H)] = G_fixe.
```

La preuve est l'inégalité point par point, suivie de l'espérance. Pour un menu fini, si aucun j ne maximise presque sûrement G_j(H), l'inégalité est stricte. La politique qui réalise la borne doit connaître les gains conditionnels véritables. Une politique apprise, un contexte erroné, des mesures manquantes, une dérive de loi ou un coût de collecte du contexte peuvent faire disparaître ou inverser le gain. Le calcul ne prétend pas que H est une description causalement suffisante, ni que le choix j constitue une intervention sur le système étudié. Si l'acquisition modifie le système ou son résultat, le cadre passif doit être révisé.

### Exemple exact, deux contextes

H vaut A ou B avec probabilité 1/2 ; Y vaut 0 ou 1 avec probabilité 1/2 indépendamment de H. Dans A, Z_1=Y et Z_2 est une pièce indépendante ; dans B, les rôles sont inversés. Avant acquisition, Brier optimal 1/4. Chaque flux fixe mesure parfaitement la cible dans la moitié des cas et n'apporte rien dans l'autre moitié : Brier moyen 1/8. Un choix conditionnel disposant réellement de H avant l'acquisition donne Brier zéro, au même coût d'une mesure. Si les étiquettes A/B du contexte sont inversées en secret, cette même politique donne Brier 1/4, pire que le flux fixe. Ces chiffres sont des conséquences du modèle stipulé, pas des résultats physiques.

### Conséquence pour TLog

Le changement d'un instrument pertinent entre deux régimes est une hypothèse précise ; son intérêt dépend des interactions conditionnelles entre le contexte, la cible et les mesures disponibles. Il ne nécessite ni une moyenne inter-ancres ni un poids libre w dans T_log. Les 29 estimateurs peuvent décrire H, mais une transformation de H seule n'apporte pas une nouvelle acquisition. Leur intérêt éventuel est de rendre ces gains conditionnels plus accessibles à un modèle appris et transférable. C7/C8 doivent qualifier les hypothèses, la disponibilité du contexte et les mesures. Le protocole S111-B teste des politiques apprises avec des données réservées ; il ne démontre pas automatiquement les conditions ci-dessus.

Ce résultat est une application de la décomposition de variance conditionnelle et de la valeur de l'information. Il n'est pas présenté comme un nouveau théorème général original de TLog, ni comme une justification de la référence 4.
