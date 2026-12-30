# S96-B — Dimensions 1 à 10 : acquisition, alias et qualification
**Conclusion : six duels sur huit valident l'acquisition complémentaire dans ce banc, mais aucun des six duels ne valide l'ajout des estimateurs au comparateur RAW.** Huit portes sur vingt passent ; aucune loi physique universelle n'est établie.

## Banc
150 mondes indépendants appariés, dix dimensions intrinsèques nominales du tore d'état (4 DEV, 3 CAL, 8 HELD par D), deux mécanismes par monde, 600 batteries F3 uniques prévues/évaluées, 17 400 champs. Les 80 mondes HELD (160 décisions) apportent de nouvelles résolutions et une observation monotone non linéaire. Les comparaisons reposent sur les valeurs séparées, statuts et contrastes signés de chaque champ. Les familles historiques de H8 sont conservées ; C1/C4 sont des descripteurs directs (aucune preuve de confinement ou de criticité).
La différence physique est une rotation supplémentaire d'un demi-tour sur la première coordonnée par pas ; aux instants pairs, la carte d'évolution des deux mécanismes est identique modulo 4096. L'observation aux instants impairs sépare le mécanisme pour l'opérateur déclaré. Le tore est une variété intrinsèquement D-dimensionnelle, mais il ne faut pas en déduire que chaque orbite rationnelle finie remplit ce support. Ni chaos, ni universalité de la référence 4 ne sont démontrés.

## Comparaisons réservées
Brier inférieur préférable ; 192 slots scalaires par vue, mêmes bruits et résolutions appariés. 

| Modèle | Répétition paire | Complément impair LR / ET |
|---|---:|---:|
| RAW | .250000 | .002258 / .001247 |
| 29 seuls | .250000 | .319421 / .255312 |
| RAW+29 | .250000 | .002684 / .027318 |
| RAW+29+signes | .250000 | .005667 / .024047 |

Les deux comparateurs RAW et les deux modèles ALL/SIGN obtiennent 0/160 erreurs en complément. Pour tous les modèles redondants, 80/160 erreurs sont irréductibles sous les deux classes équiprobables appariées. La duplication ne peut résoudre l'alias. Les 29 estimateurs seuls ne capturent pas suffisamment la phase relative : les champs sont calculés par flux, et non une mesure directe de l'opérateur couplé. Les gains confirmés proviennent de l'acquisition, pas de la triangulation des 29 champs.
La porte C7 calibrée sur maxima nuls en CAL échoue pour les deux modèles RAW+29 (5/80 et 8/80 faux positifs, 80/80 vrais détectés pour chacun). Les deux portes d'abstention passent en support déclaré, mais en présence d'un décalage instrumental caché, les probabilités de chaque paire sont exactement inversées. Tous les modèles RAW, ALL et SIGN alors erronés sur 160/160, tous retenus. Il faut donc vérifier indépendamment l'opérateur d'acquisition. C8 ne peut certifier une hypothèse non déclarée observable uniquement via son effet.

## Atlas descriptif séparé
2320 comparaisons orientées par dimension et champ, 1000 augmentations, 995 diminutions, 162 égalités, 83 non-comparables ; SpectralRegime : 62 catégories inchangées et 18 changées. 85 franchissements descriptifs du signe autour de 4 sur 1279 comparaisons dimensionnelles disponibles. Ils ne prouvent pas un passage physique : à dimension et support d'état constants, le mécanisme et le protocole déplacent certains estimateurs de part et d'autre de la référence. L'atlas conserve les valeurs signées individuelles et les indisponibilités ; aucune moyenne inter-ancres.
Brier HELD complément par famille LR/ET : C1 .250409/.246356 ; C2 .268028/.257737 ; C3 .252322/.242322 ; C4 .249782/.242205 ; C5 .258484/.238028 ; C6 .283018/.250207. Ce sont des lectures descriptives ; aucun test supplémentaire de supériorité n'a été préfixé pour ces familles.
## Reproduction
Le script gelé est inchangé. Placer ce dossier sous `s96/B`, la source V3.4.2 (SHA-256 950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06) sous `s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py` dans la même racine. Python, NumPy, SciPy et scikit-learn ; environnement désigné dans ENVIRONMENT.json. `python run.py replay` reconstruit HELD, PRED, RESULTS ; `python audit.py` vérifie les trois fichiers et les invariants appariés ; `python atlas.py` régénère l'atlas. Ne pas réexécuter preheld dans le dossier original ; un dossier isolé peut être utilisé pour recréer le gel. Archive synthétique publiable ; aucune donnée personnelle. 
