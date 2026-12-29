# S89-D — Fondements multi-échelle, référence et signatures dynamiques
## 1. Périmètre et gel
Ce banc distingue trois objets : dimension spatiale **déclarée** D (coordonnées), dimension géométrique estimée d sur un nuage d'observation indépendant, et échelle physique déclarée en rapport b=L/L₀. Ni nombre de points n ni plongement m ne sont appelés D. Les modèles de flot et de support dynamique sont synthétiques, à mécanismes imposés et graines nouvelles; ils ne prouvent aucune loi physique universelle. Le bloc DEV (18 mondes dimension-réplication, 54 groupes-mécanismes, cinq tailles) et les ajustements ont été gelés avant que la réserve ne soit obtenue. L'archive préheld `8f24762d7c6489ba1689c77a6959006609e2e29993735a24ac27080d3cb77062` a été incluse dans la sauvegarde privée CD et vérifiée à l'octet près à distance avant GO. La réserve comporte 30 mondes dimension-réplication, 90 groupes-mécanismes, 450 observations finales, et cinq nouvelles tailles 1,5;3;6;12;24 (DEV 1,25;2;4;8;16). D=2,4,7,10 est absent de DEV. V3.3.0 demeure inchangée.

## 2. Tension logarithmique : identité conditionnelle et variation de dimension
Posons t=ln(b), d_eff(t)=3+0,8t. Alors

```
T_r(1,b) = intégrale de (d_eff(t)−r) dt
         = (3−r)t+0,4t².
```

La procédure `scale_tension` gelée vérifie l'identité sur sept échelles, à partir des observables positifs q(b)=exp(3t+0,4t²) et de référence b^r. Les cinq références donnent, à t=3 : r2 +6,6; r3 +3,6; r4 +0,6; r5 −2,4; r8 −11,4. Le passage de d_eff=4 a lieu à t=1,25, mais la tension cumulée r4 ne s'annule à nouveau qu'à t=2,5. À ce point, q a pourtant crû d'un facteur e^10 ≈ 22 026,47. **T=0 ou T<0 est compatible avec un observable croissant, car il s'agit d'un écart de croissance relative.** La formule originale pour d constant est un cas particulier de l'intégration en échelle; le logarithme est justifié sous la condition de composition d'échelles, non par une nouvelle validation physique. Les cinq contrôles numériques à tolérance 1e−12 et le témoin de compensation passent.

## 3. Flots déclarés et indépendance de D
Les mécanismes scalaires dits quartique (r=4) et sextique (r=3) sont des formes normales déclarées, **pas** une simulation microscopique de ces Hamiltoniens. Pour un second observable v, le modèle couplé déclare :

```
du/dt = [(r−D)−γv] u − a u²
dv/dt = −λ v
t = ln(b).
```

a=0,25, λ=0,4, γ=0 ou 0,7, u0 et v0 prescrits indépendamment. Le prédicteur connaît ces paramètres lorsqu'il est qualifié comme mécanisme déclaré; il reçoit les valeurs initiales, et ne mesure pas gratuitement le futur v. L'intégration exacte à quadrature déterministe fournit un observable T_obs=−ln(u/u0) bruité par un terme N(0,0,025²). Des comparateurs omettent γ, substituent à D l'estimation LB venant d'un nuage indépendant de 512 points, ou imposent une même référence à tous les modèles. Le paramètre r est ajusté uniquement sur DEV; aucun résultat HELD ne change les paramètres. Le test examine des tailles non utilisées, mais le générateur est lui-même logarithmique : le succès du modèle correct sur tailles réservées est un contrôle de cohérence, non une démonstration que toute réalité obéit à ce flot.

| Mécanisme | r déclaré | r calibré D | r calibré en remplaçant D par LB | r scalaire sans couplage |
|---|---:|---:|---:|---:|
| Quartique | 4 | 4,000829 | 3,249833 | 4,000829 |
| Sextique | 3 | 3,002634 | 2,319300 | 3,002634 |
| Couplé | 4 | 3,997872 | 3,280438 | 3,622897 |

Le r scalaire commun sur les trois familles est 3,535217. Le couplage omis fait donc glisser le seuil calibré de 4 à environ 3,62 sans que la dimension spatiale ait changé, et l'estimation géométrique biaisée conduit également à un seuil différent. Cela explique pourquoi une calibration réussie seule ne garantit pas qu'elle représente la référence physique.

### RMSE des observations finales réservées (log-ratio)
| Représentation | Quartique | Sextique | Couplé |
|---|---:|---:|---:|
| r=2 fixé | 3,64770 | 1,88207 | 3,69235 |
| r=3 fixé | 1,77354 | 0,02407 | 1,79910 |
| r=4 fixé | 0,02520 | 1,77937 | 0,02496 |
| r=5 fixé | 1,66005 | 3,41991 | 1,69424 |
| r=8 fixé | 5,72284 | 7,34850 | 5,90515 |
| r calibré et log | 0,02537 | 0,02475 | 0,02490 |
| r calibré, taille linéaire | 5,84364 | 6,83669 | 5,97517 |
| r calibré, taille puissance 0,5 | 2,65888 | 3,16815 | 2,76777 |
| r calibré, taille saturante | 2,92696 | 3,52451 | 3,07018 |
| LB au lieu de D | 1,07563 | 1,18281 | 1,10501 |
| Modèle scalaire sans interaction | 0,02537 | 0,02475 | 0,22760 |
| r scalaire commun | 0,80989 | 0,96809 | 0,28148 |
| Transfert r scalaire quartique | 0,02537 | 1,78079 | 0,68166 |

Les quatre représentations de taille sont contraintes à la même échelle à b=2; les trois alternatives sont chacune recalibrées sur DEV, respectant le même nombre de paramètres. Les 9/9 duels log contre linéaire/racine/saturation franchissent la porte d'amélioration de RMSE ≥5 % avec borne inférieure positive du gain MSE bootstrap par groupe. Les comparaisons ne sont pas corrigées pour multiplicité : les 20 000 tirages et leurs intervalles par famille sont descriptifs pour ce générateur et ces groupes. Le modèle log ne bat pas la référence correcte imposée : chez le sextique r3 fixe fait même mieux que le r calibré. Le transfert de référence quartique est mal adapté au sextique et au nouveau couplage omis. L'erreur du modèle sans interaction sur le couplé est neuf fois supérieure, malgré sa liberté d'ajuster r.

La référence 4 demeure pertinente **conditionnellement** au mécanisme quartique/couplé déclaré; r3 l'est au sextique. À D=r et γ=0, le terme dimensionnel constant (D−r)ln(b) s'annule, alors que la solution du flot donne T_obs sans bruit=ln(1+a u0 ln(b))>0 pour b>1. Ce contre-exemple mathématique suffit à montrer que TLog constant ne modélise pas seul un couplage marginal. Ce n'est pas une mesure d'énergie ni de chaos.

## 4. Métrologie indépendante
Les 30 nuages uniformes réservés sont indépendants des données de flot; les deux tailles de support sont des préfixes de 256 et 512 points. Tous les estimateurs sont disponibles sur ces cas ordinaires. La différence n'est pas une simple constante :

| Estimand | MAE n256 | MAE n512 |
|---|---:|---:|
| Levina–Bickel natif | 0,80054 | 0,69850 |
| TwoNN natif | 0,73929 | 0,63781 |

Pour D=4, LB n256 donne en moyenne 3,68164, n512 3,76964; TwoNN n512 donne 3,97458. Pour D=10, LB n512 donne 8,14879, TwoNN 8,56418. Les incertitudes et biais de support suffisent à faire changer l'écart à la référence 4 indépendamment du flot. Aucun plafond artificiel n'a été appliqué. L'introduction d'une d géométrique bruitée dans une équation de D physique n'est pas autorisée sans calibration indépendante de ce pont.

## 5. Même support, dynamismes différents : séparation des signatures et non tautologie
Dans le modèle idéal en produit de D cercles (tore), la marginale observable tourne dans un sens ou dans l'autre ou s'étend par l'application x→kx mod1. Les trois mécanismes préservent le support uniforme idéal; l'algorithme ne construit que la marginale, ce qui ne démontre ni dimension spatiale observée ni chaos D-dimensionnel. L'entier modulaire premier évite l'arrêt artificiel du doublement en float64. Les tailles nominales D représentent ici seulement les groupes de graines de la marginale du modèle produit. La référence 4 et les d géométriques ne sont pas des variables du classificateur.

Le DEV contient 36 trajectoires à 64 points (six dimensions de groupe × deux réplications × trois mécanismes). La réserve contient 60 trajectoires à 64 points : nouvelles vitesses de rotation 0,137 et 0,223 (DEV 0,161803), et expansion k=3 au lieu de k=2. Les 29 champs sont calculés réellement par les deux backends de V3.3.0, avec ordre et pas déclarés; le champ catégoriel regime spectral est exclu du classificateur, les valeurs absentes sont imputées par moyenne DEV avec indicatrices séparées, et les colonnes insuffisamment variables sont omises selon le seuil gelé. Le modèle de classification est un centroïde euclidien dans les coordonnées standardisées DEV, sans prétention de métrique universelle. Le comparateur simple utilise concentration circulaire des incréments, direction moyenne et corrélation lag1; les deux modèles joints ajoutent les champs séparés sans fabriquer une dimension moyenne.

| Modèle | DEV | HELD | Gain HELD vs simple | IC95 par groupe |
|---|---:|---:|---:|---:|
| Simple | 36/36 | 54/60 (90,0 %) | — | — |
| Natif 29 + masques | 31/36 | 42/60 (70,0 %) | −20,0 pp | [−28,33; −11,67] |
| F3 29 + masques | 31/36 | 39/60 (65,0 %) | −25,0 pp | [−40,00; −10,00] |
| Simple + natif | 36/36 | 50/60 (83,33 %) | −6,67 pp | [−16,67; +3,33] |
| Simple + F3 | 36/36 | 60/60 (100,0 %) | +10,0 pp | [+3,33; +16,67] |

Un seul des quatre duels de signatures passe les portes fixées (+5 points minimum et borne inférieure positive). Le simple confond six expansions nouvelles avec des rotations (mais distingue toutes les rotations signées); les champs natifs/F3 seuls identifient 20/20 expansions mais confondent largement les signes des rotations. Leur combinaison ne donne une complémentarité robuste que dans F3 sur cette réserve construite. Ce résultat local porte sur une représentation utile à un modèle, pas sur un supplément d'information indépendant, puisque tous les champs sont transformations de la même trajectoire. Il faudrait répliquer sur d'autres mécanismes avec rotations non rigides, perturbations, cadences, et données indépendantes avant d'adopter une règle. Les quatre intervalles bootstrap ne sont pas corrigés pour multiplicité et reposent sur seulement 20 groupes D-réplication appariés; aucune conclusion universelle.

## 6. Interprétation C1–C8 et suite
- D spatiale déclarée, d géométrique, réponse dynamique, signe de croissance relative et témoins de qualité relèvent de contrats distincts. Aucune chaîne linéaire de classes n'est imposée.
- Les six axes dynamiques candidats C1–C6 restent des hypothèses; les rotations et expansion constituent des mécanismes contrôlés, non une attribution automatique de régime physique. C7/C8 exigent des nuls et un support adaptés pour interpréter les signatures, non testés ici comme système global d'alertes.
- L'identité intégrale logarithmique peut formuler une tension multi-échelle conditionnelle; r doit être identifié indépendamment du biais d'instrument et du nombre de couplages. Les preuves synthétiques font précisément ressortir l'erreur d'une référence unique ou d'une dimension géométrique substituée sans validation.
- Retenir comme piste la complémentarité locale F3 + observables directes, sans mettre en production. Tester trois comparateurs au moins : simple déclaré, joint avec F3, joint natif, sur de nouvelles familles entièrement réservées et des observables physiques indépendantes. L'instrument universel reste une procédure de qualification, pas une loi physique démontrée.


Les 129 contrôles d'intégrité, d'arithmétique, de périmètre et de reproduction ont passé. Les quatre fichiers JSON (paramètres de flot, paramètres de signatures, résultats DEV, résultats HELD) ont été reproduits à l'octet près. Le graphique est un résumé descriptif des résultats réservés et n'ajoute pas une observation indépendante.
