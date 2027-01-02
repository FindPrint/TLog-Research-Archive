# S129-F — Vérification externe rétrospective, Ising 4D et zéros de Lee–Yang

Source : J. J. Ruiz-Lorenzo, « Revisiting the Lee-Yang singularities in the
four-dimensional Ising model: a tribute to the memory of Ralph Kenna »,
*Condensed Matter Physics* 27 (2024), 33604,
[DOI 10.5488/cmp.27.33604](https://doi.org/10.5488/cmp.27.33604),
[PDF de l'éditeur](https://cmpj2.icmp.lviv.ua/index.php/cmpj/article/download/83/76/167),
tableau 2. L'éditeur indique [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) et copyright J. J. Ruiz-Lorenzo 2024.
Le CSV est une transcription des 28 valeurs numériques et de leurs
incertitudes marginales, avec conversion des parenthèses en unités
absolues. Les valeurs ont été contrôlées visuellement sur le tableau
de l'éditeur. Aucun article/PDF ou échantillon brut redistribué.

## Résultats
Les quatre racines h_j sont ajustées séparément à L=8,12,16,24,32 et
extrapolées à L=48,64. Les tailles et valeurs étaient accessibles avant
la définition du protocole: **rejeu rétrospectif, pas réserve prospective**.
L'agrégation ci-dessous est seulement descriptive des écarts de prédiction
de chaque racine, pas une moyenne des ancres ou des dimensions.

| Forme | MAE en log, ajustement non pondéré | MAE en log, pondération par incertitude marginale |
|---|---:|---:|
| Canonique L^-3 | .081726 | .095899 |
| L^-3 (ln L)^-1/4 | .014789 | .016263 |
| Puissance libre | .012951 | .015770 |
| L^-3 (ln L)^-θ, θ libre | .003379 | .003544 |
| L^-3 (ln L)^-1/4 exp(c/ln L) | .004734 | .004674 |

L'ajustement logarithmique à exposant libre réduit descriptivement la
MAE de la puissance libre d'environ 74% (non pondéré) et 78% (pondéré).
Les exposants libres non pondérés sont .172, .213, .224, .240, à comparer
à .25 dans la prédiction asymptotique. Les quatre racines ne sont pas
quatre expériences indépendantes et ces écarts ne permettent pas de
calculer une preuve statistique de supériorité : covariance et répliques
originales non disponibles. La comparaison est cohérente avec la
discussion des corrections sous-dominantes dans l'article.
La valeur fixe .25 ne bat pas la puissance libre sur la MAE agrégée ;
le choix du modèle reste dépendant de la plage et de la précision.

## Portée pour TLog
Le logarithme marginal améliore la description de ces observables
**à la dimension spatiale 4 spécifiée**, où le terme original
TLog(D=4,b) est nul. La source primaire qualifie l'effet via le modèle
Ising/φ⁴, pas via les estimateurs d'une série scalaire. Cet exemple
indépendant du moteur montre pourquoi il faut séparer la partie canonique
du flot marginal et mesurer les deux à des échelles physiques. Il
ne peut pas identifier une référence universelle, car D n'est pas
varié ici. Les données sont des simulations scientifiques publiées,
pas des mesures de laboratoire.

## Reproduction
`sha256sum -c GEL.sha256`
`python analyze.py replay.json comparison_replay.png`
176 assertions, incluant une seconde résolution des moindres carrés
par équations normales ; JSON et PNG rejoués à l'identique.
