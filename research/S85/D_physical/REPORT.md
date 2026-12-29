# S85-D — Réponse expérimentale sous contrôle déclaré : non-linéarité locale, pas une dimension

## Résumé

Dans les données expérimentales Delft Yacht Hydrodynamics (308 mesures, 22 familles de géométrie de carène × 14 nombres de Froude), une représentation puissance et une représentation quadratique battent le comparateur linéaire sur toutes les huit carènes réservées. Deux des trois duels préétablis passent, à paramètres gelés. La représentation logarithmique échoue. Ce résultat montre la valeur d'une réponse non linéaire **sur ce support et ce contrôle**, non l'existence d'une nouvelle classe dynamique, ni la validité de TLog.

## Protocole avant réserve

Les 14 géométries DEV (196 mesures) et 8 géométries HELD (112 mesures) sont séparées par leur identifiant calculé sur les cinq descripteurs géométriques, avant lecture de toute résistance réservée. Les prédictions utilisent une régression Ridge sur cinq descripteurs, une transformation du nombre de Froude normalisé par 0,125 et ses interactions avec chaque descripteur. Les trois modèles linéaire/logarithmique/puissance ont le même nombre de coefficients; le modèle quadratique en a davantage. Alpha=1, standardisation DEV. La valeur de puissance p=5 est sélectionnée par validation leave-one-hull-out DEV, **en bord de grille** : ce n'est pas une estimation précise d'exposant, encore moins de D. Toutes les valeurs DEV sont gelées avant ouverture.

Le critère principal est la MAE moyenne par carène complète (géométrie unité de rééchantillonnage); amélioration relative ≥5 %, borne inférieure de l'IC95 bootstrap des huit carènes >0, test exact de permutation de signes avec Bonferroni p≤0,05 sur trois duels. Bootstrap 20 000 tirages; test de changement de signe à 256 configurations, sous hypothèse de symétrie des écarts appariés. Avec huit carènes issues d'une même étude, ces intervalles ne certifient pas une population indépendante. Les sous-plages de contrôle et l'assistance sont secondaires/exploratoires.

Le manifeste et le ZIP préheld ont été préservés sur la sauvegarde privée avant le feu vert de lecture (SHA256 815d123a4398744b974df83a4c380130bfcf5ffda0bddbd2dc583aac444dffa5). Aucun réglage post-réserve. Le modèle natif/F3 n'est pas modifié.

## Résultats réservés

MAE sur les huit carènes, mêmes observations. Les sous-plages concernent la **valeur du contrôle**, pas des fenêtres temporelles ni micro/méso/macro de taille physique.

| Modèle | Courbe complète (14) | Faible Fn (4) | Intermédiaire (5) | Fort Fn (5) | Avec 4 ancrages, autres 10 |
|---|---:|---:|---:|---:|---:|
| Linéaire | 7,28864 | 4,59236 | 6,26446 | 10,46984 | 11,04142 |
| Logarithmique | 8,62659 | 4,77609 | 8,20299 | 12,13060 | 12,13116 |
| Puissance p=5 | 2,34565 | 1,25038 | 1,43546 | 4,13205 | 3,22768 |
| Quadratique | 3,39364 | 2,35039 | 2,30350 | 5,31838 | 3,82998 |

| Duel vs linéaire | Gain relatif | IC95 gain absolu | p Bonferroni | Carènes améliorées | Porte |
|---|---:|---:|---:|---:|---|
| Logarithme | −18,36 % | [−1,435; −1,225] | 0,0234375 | 0/8 | ÉCHEC |
| Puissance | +67,82 % | [4,736; 5,135] | 0,0234375 | 8/8 | PASSE |
| Quadratique | +53,44 % | [3,697; 4,080] | 0,0234375 | 8/8 | PASSE |

Pour l'assistance, chacun reçoit les mêmes quatre réponses en faible Froude (0,125–0,200) et corrige seulement son biais par la moyenne des résidus sur ces quatre observations. Cette moyenne n'est ni une dimension, ni une moyenne d'ancres hétérogènes. Elle ne démontre pas de gain d'acquisition par rapport à des prédictions sans dépense sur les dix mêmes points; le comparateur est le modèle linéaire avec exactement le même budget. Les niveaux intermédiaires correspondent à Fn=0,225–0,325 et les forts à Fn=0,350–0,450. La puissance reste la meilleure des quatre représentations examinées dans toutes ces plages, mais les erreurs à grand Froude restent plus importantes que les erreurs à bas/intermédiaire Froude.

## Qualification C7/C8 et lien à la théorie

Sur les 14 courbes DEV, V3.3 natif et F3 refusent chacun leurs 406 champs. Sur les huit courbes HELD, chaque moteur refuse 232/232 champs (14 valeurs/forme, seuil minimal de préflight 20 et 40 respectivement). Les deux moteurs ont été exécutés et non remplacés par un constat théorique. Déclarer l'axe temporel serait faux; les 29 champs ne sont pas imputés et ne sont pas concaténés entre carènes pour créer des pseudo-séries. C1–C6 : aucune classification de régimes physiques admissible. C7 : comparaison fixe de représentations et incertitude groupée, pas de nul dynamique qualifié. C8 : abstention explicite de longueur et d'observabilité. Il n'est donc pas possible de comparer H4/H8, TLog, ou une signature d'estimateurs sur des supports qualifiés dans ce jeu.

Froude Fn est un rapport sans dimension de contrôle de l'écoulement, pas une dimension spatiale, un nombre d'observations ou une taille physique d'échelle. La résistance résiduaire mesurée est un observable distinct; aucun ancrage indépendant de D ni couplage physique explicitement mesuré sur plusieurs tailles absolues. Les coefficients de carène ne remplacent pas la dimension physique. L'exposant p=5 est ici un paramètre d'un modèle prédictif, **ni D=5 ni une réfutation de la référence 4**, et la meilleure loi n'est pas identifiée de façon unique, car l'optimum DEV atteint la frontière de grille. La présence de non-linéarité de la réponse n'établit ni non-linéarité dynamique intrinsèque, ni chaos, ni bifurcation, ni relation causale. Ce sont des expériences de contrôle hydrodynamique dans une seule étude, pas des répliques inter-domaines.

## Conclusion et suite

La représentation du contrôle est déterminante même lorsque les 29 champs sont légitimement non estimables. L'utilisateur peut conserver plusieurs lectures de réponse, tester les modèles concurrents hors géométrie, et abstention lorsque les supports sont trop courts. Une vraie validation de D nécessiterait une expérience donnant un axe spatial, plusieurs dimensions/tailles indépendantes, des mesures indépendantes de couplage et un nombre de points suffisant, plutôt qu'une extrapolation de cette étude. Aucun changement du monolithe justifié par ce banc seul. La source est citée et vérifiée sans redistribuer le fichier brut; les 40 contrôles indépendants et les quatre rejouages à l'octet près passent.
