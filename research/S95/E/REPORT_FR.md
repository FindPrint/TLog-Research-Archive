# S95-E — Bornes d'identifiabilité sous quantification connue (audit mathématique)
   
Pour une réponse centrale normalisée \(R=(Y(+h)-Y(-h))/(2hr_y)\), si les seules erreurs sont des arrondis au plus proche de pas documenté \(q>0\), sans saturation, et si \(h,r_y>0\) sont exacts, la contribution de cet arrondi à l'erreur absolue est au plus \(q/(2hr_y)\). C'est une borne d'erreur conditionnelle, pas un coefficient à appliquer à TLog. Elle ne couvre pas les biais, les dérives, le bruit additionnel, le décalage temporel, ni l'erreur sur la référence. Elle ne garantit pas une dérivée de population. Une telle borne peut servir C8 sans changer le sens ni le seuil de TLog.

## Contre-exemple vérifié exactement
À \(u=-2,-1,0,1,2\), les réponses affines vraies \(u\) et \(0,8u\) arrondies au pas 1 produisent toutes deux [-2,-1,0,1,2]. Toute fonction déterministe de ces observations, y compris q/IQR, est égale dans les deux cas. La pente observée est 1, mais les erreurs sont respectivement 0 et 0,2 : le seuil d'erreur 0,15 de S94 les sépare. Répéter la même acquisition déterministe ne résout pas l'alias.

## Identifiabilité sous hypothèse affine déclarée
Si la loi latente est exactement \(a+\beta u\), pour chaque mesure \(y_i\) on sait seulement que \(y_i-q/2\le a+\beta u_i\le y_i+q/2\). Les paires \(u_j>u_i\) imposent les bornes \((y_j-y_i-q)/(u_j-u_i)\le\beta\le(y_j-y_i+q)/(u_j-u_i)\). Leur intersection est l'ensemble fermé conservateur des pentes compatibles : les intervalles admissibles d'intercept ont une intersection si et seulement si chaque borne basse est au plus chaque borne haute. Les égalités aux seuils peuvent dépendre de la règle d'arrondi. Ici l'intervalle est [0,75 ; 1,25], qui contient les deux pentes. Il ne s'agit pas d'une identification exacte sans hypothèse affine.

## Acquisition complémentaire
Au même niveau u=2, répéter la même lecture au pas 1 reproduit la valeur 2 pour les deux états. Si un second opérateur de mesure possède un seuil déplacé de -q/4, déclaré et exact, sa lecture corrigée de l'offset donne 2,25 et 1,25 : les deux états deviennent distincts avec le même nombre de lectures. Ce n'est pas un post-traitement des valeurs déjà enregistrées. C'est un exemple mathématique construit, pas une preuve de gain universel ni un conseil de calibration d'un dispositif particulier.

## Vérification
Le script standard Python (arithmétique Fraction exacte) contrôle 2 244 combinaisons affine/offset/pas, 29 180 assertions ; deux rejeux produisent le même fichier results.json SHA-256 e3fc0c3eb7f3453dc73acea508b8809a872b27c801ab5fadb4b2066e9adf9201. Aucun échantillon réel, ni donnée individuelle, ni estimateur de dimension ajouté. Aucune réserve des bancs A/B/C ouverte. 
