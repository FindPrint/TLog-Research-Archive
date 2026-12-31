# S100-D — Pourquoi un meilleur ajustement logarithmique ne suffit pas
## Résultat exact, conditionnel
Pour les trois échelles L0<L1<L2, noter t=ln(L1/L0)/ln(L2/L0). Une loi de puissance de L prévoit, à extrémités fixées, u1=G, la moyenne géométrique pondérée. Un flot marginal de type Bernoulli tel que 1/u est affine en ln L prévoit u1=H, la moyenne harmonique pondérée. Leur contraste de courbure en log est J=ln(G/H), non négatif, strictement positif si les extrémités diffèrent. Ce calcul ne moyennise pas les ancres : G et H sont des modèles de prédiction d'une seule observable sur un axe déclaré. Pour t=1/2, J=ln cosh[ln(u0/u2)/2]. La différence devient quadratiquement petite lorsque le changement relatif est faible.
Si chaque log-mesure est à une erreur déterministe uniforme au plus ε de la valeur idéale, une séparation uniforme des deux régions de courbure est garantie lorsque J>4ε. Ce seuil est suffisant dans cette expérience d'extrémités fixées, pas une p-valeur et pas une estimation de l'erreur réelle. Une puissance et un flot marginal peuvent s'accorder exactement à deux extrémités, tant que le décroissement est admissible. Aucune unicité face à toutes les formes alternatives n'est prouvée.
| Rapport u0/u2 | J milieu log | ε suffisant strictement inférieur |
|---:|---:|---:|
|1,1|0,001135|0,000284|
|1,2|0,004149|0,001037|
|1,5|0,020411|0,005103|
|2|0,058892|0,014723|
|3|0,143841|0,035960|
|4|0,223144|0,055786|
## Application historique et prospective
Les 16 triplets possibles de tailles critiques S99 (4 par D) et les 16 triplets S100-A primaire sont tous évalués sans sélection, après gel. Dans les deux campagnes, les 16/16 enveloppes de J du couplage g4 calculées à partir des intervalles marginaux de mesure contiennent zéro. Il ne s'agit pas d'une CI jointe, et la lecture n'est pas une validation prédictive hors échantillon : elle utilise les deux extrémités mesurées. Cette qualification révèle plutôt que la résolution actuelle doit être considérée lors de l'interprétation du duel.
- S99 D4 L=(4,6,10), J marginal prévu à extrémités fixées 0,019969. J observé 0,104421 ; enveloppe [−0,031158;0,256989].
- S100 D4 L=(12,16,18), J marginal prévu 0,000851, puissance J=0. J observé 0,000290 ; enveloppe [−0,140822;0,135794]. Le point est compatible avec les deux formes à cette résolution. Dans ce cas, une séparation uniforme idéale selon le théorème suffisant exigerait ε<0,000213 en unité log.
Pour chaque triplet qualifié, J_g4 = J_U − D J_(ξ/L), identité obtenue en appliquant le contraste signé à ln g4=ln(3U)−D ln(ξ/L). Les trois observables ne sont donc pas trois validations indépendantes. Il est important de les conserver distinctes et de ne pas interpréter le rapport algébrique comme une causalité.
## Reproductibilité
6555 assertions déterministes, et les deux exécutions du fichier RESULTS.json sont identiques. Sources S99/A/aggregate.csv et S100/A/aggregate.csv, toutes deux disponibles dans leurs archives publiques. Le code figurant dans ce paquet n'est pas une modification du monolithe. La référence 4 demeure une hypothèse (ni ce résultat analytique ni le duel d'interpolation ne la déduisent). 

## Deuxième taille réservée, extension distincte
Le tableau concaténé de 17 cellules ajoute l'extension prospective D4 L20 aux 16 cellules du protocole principal. Ses six triplets supplémentaires sont tous refusés par la règle gelée (cellule L20 non qualifiée : deux ESS_E sous 30). Ni le point g4 plus faible ni l'intervalle descriptif ne sont utilisés pour confirmer le modèle marginal. Le résultat primaire reste intact. EXTENSION et son rejeu sont identiques. L'origine des 17 lignes est S100-A aggregate.csv puis extension_D4_L20/aggregate_HELD.csv.
