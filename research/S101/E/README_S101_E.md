# S101-E — Contrat de résolution conditionnelle sur trois échelles
## Théorème élémentaire et plan d'expérience
Pour u>0 sur un axe physique déclaré, L0<L1<L2, on définit t=ln(L1/L0)/ln(L2/L0). À extrémités fixes r=u0/u2>1, la courbure séparatrice entre la puissance de L et la loi marginale à inverse affine en ln L est
J(t)=ln(1+t(r−1))−t ln r.
On a J(0)=J(1)=0, J''(t)=−(r−1)^2/[1+t(r−1)]²<0, donc maximum unique lorsque
t*=1/ln r−1/(r−1).
D'où L1*=L0(L2/L0)^t*. Le ratio r doit être nominal ou acquis sur un lot de référence indépendant avant la validation; si r=1 ces formes sont indiscernables. Le résultat ne porte que sur deux familles et suppose la même observable et ses unités, pas un mélange d'estimateurs. Il ne dérive ni 4 ni une loi physique.
| Rapport nominal des extrémités r | t optimal | J optimal | Erreur log uniforme ε strictement inférieure (condition suffisante J>4ε) |
|---:|---:|---:|---:|
|1,05|0,49593|0,00029755|0,00007439|
|1,10|0,49206|0,00113536|0,00028384|
|1,50|0,46630|0,02050349|0,00512587|
|2,00|0,44270|0,05966010|0,01491503|
|4,00|0,38801|0,23407615|0,05851904|
|8,00|0,33804|0,51087386|0,12771846|
Une variation faible des extrémités demande une précision extrêmement forte. Le choix optimal de la troisième taille aide surtout quand la variation est importante.
## Contrat par intervalles déclarés
Lorsque les erreurs sont des **bornes véritables** et non des intervalles statistiques marginaux, la monotonie de la moyenne géométrique (puissance) et de la moyenne harmonique (marginale) sur leurs extrémités positives fournit des bornes d'interpolation exactes. L'intersection avec l'intervalle de la mesure intermédiaire définit POWER_ONLY, MARGINAL_ONLY, AMBIGUOUS, NEITHER ou INVALID. Le statut ne prétend pas certifier un mécanisme physique. Les formules en log sont invariantes à un changement commun d'unité de l'observable dans l'arithmétique exacte; le garde numérique est séparé et conservateur. Des mesures non positives, des échelles non ordonnées ou des incertitudes non déclarées ne sont pas autorisées dans le calcul.
Démonstration de sûreté conditionnelle : la vraie paire d'extrémités appartient au rectangle déclaré, la prédiction monotone du modèle vrai appartient donc à son intervalle d'image. La valeur intermédiaire vraie appartient également à l'intervalle déclaré, donc les deux intervalles ont au moins un point commun. Il est impossible, sous ces hypothèses, de rejeter la forme correcte. La tolérance arithmétique conservatrice élargit seulement l'intersection testée.
## Épreuve gelée
450 cellules de 64 groupes (28 800 évaluations, 14 400 avec bornes réellement valides et 14 400 stress avec biais non déclaré). Les 9 600 cas nominaux se répartissent entre les deux formes; la troisième forme intermédiaire sert de contre-exemple.
| Famille vraie | Nominal : ONLY correct | Ambigus | Rejet de la forme vraie |
|---|---:|---:|---:|
|Puissance|2 272|2 528|0|
|Marginale|2 294|2 506|0|
|Total|4 566|5 034|0|
Lorsque J>4ε, les 3 712 cas nominaux correspondants sont tous correctement séparés, sans ambiguïté. Cela confirme le témoin conditionnel, pas une estimation physique de ε. Sous biais caché, 4 508/9 600 décisions sont faussement exclusives en faveur de la forme concurrente (2 266 et 2 242). Pour la troisième forme, 268/4 800 cas valides sont ONLY pour une forme approchante, 2 769 ambigus, 1 763 excluent les deux formes. Une compatibilité unique avec deux modèles examinés n'exclut donc pas une troisième loi.
## Données historiques
Les triplets critiques des campagnes S99 et S100-A sont tous ambigus pour chaque observable séparément : 16/16 g4, 16/16 U, 16/16 ξ/L par campagne. Ces intervalles sont des enveloppes d'IC marginaux, pas des bornes certifiées ni une validation jointe; le résultat est diagnostique. Le contrôle de convergence L20 de S100 demeure refusé. L'absence de résolution n'est pas absence d'effet.
## Reproduction
8 848 assertions, comparaisons indépendantes en Decimal 80 chiffres et contrôles d'intersection ; RESULTS.json et REPLAY.json octet-identiques. Le protocole est gelé avant les tirages. Données synthétiques et agrégats synthétiques S99/S100 seulement. Aucun code de V3.4.2 modifié : un éventuel contrat de mesure optionnel dans C8 nécessitera des intervalles déclarés et qualifiés, pas des écarts inventés à partir de n ou d.
