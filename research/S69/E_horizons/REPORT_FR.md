# S69-E — orientations temporelles prospectives, acquisition et représentation (résultat réservé)

**0/4 critères confirmatoires satisfaits.** Le monolithe V3.2.5 R3 est intact (e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc). Le gain moyen de la mesure complémentaire va dans la direction souhaitée mais n'est pas confirmé après incertitude et multiplicité. L'ajout de la batterie de 29 champs dégrade les deux modèles. Rien ne justifie une nouvelle version ni une nouvelle classe physique.

## Protocole réellement exécuté

Deux familles synthétiques nouvelles, rotation stochastique amortie et ressort non linéaire à commutation, avec paramètres tirés indépendamment par trajectoire. 48 trajectoires DEV et 48 réservées (24 de chaque famille par phase). Les cibles sont les moyennes FUTURES d'une combinaison des coordonnées latentes, sur 4,8/9,6/19,2 s. Les fenêtres observées se terminent exactement au cutoff (192 slots) et couvrent 4,8/9,6/19,2 s. Aucun overlap entre passé et cible; les neuf cellules couvrent les deux directions entre court, intermédiaire et long. Ce sont neuf tâches prédictives temporelles, non neuf expérimentations causales. Un label de groupe n'est jamais utilisé comme caractéristique.

Comparaisons à coût égal de deux mesures par slot, A+A2 (même projection mais erreurs indépendantes) et A+B (autre projection latente, erreurs indépendantes conditionnellement au monde). La moyenne AB utilise exactement les deux lectures; le modèle reçoit un flux mélangé au lieu de deux. Les deux bras acquièrent 384 lectures au total et utilisent 2W lectures par fenêtre. Les comparaisons entre W n'ont donc PAS le même nombre de lectures effectivement exploitées, même si le budget acquis est commun. A seul (une lecture par slot) est un comparateur descriptif à budget inférieur.

Les 29 champs F3 sont extraits à m=5, tau=2 et dt=.1. Les catégories restent séparées, les champs non estimables sont masqués (imputation train-only pour le prédicteur, jamais interprétés comme zéro physique); pas de moyenne entre classes. Les contrastes comparent deux mesures du même champ avec échelle DEV commune, et sont des fonctions déterministes de mesures déjà acquises. Toutes les tailles, graines, modèles et critères ont été scellés avant HELD. 432 batteries par phase, 864 au total; 126 modèles gelés, 6 048 valeurs prédites par phase. Les deux tests de construction des caractéristiques ignorant le suffixe passent, et 288/288 cibles recalculées depuis les trajectoires brutes sont exactement égales. Le gel modèle DEV précède le premier calcul HELD.

## Résultats confirmatoires

MAE moyenne sur les neuf orientations puis sur les trajectoires indépendantes. Delta positif signifie amélioration. Bootstrap stratifié par famille, 4 000 tirages; p-valeurs de signes appariés selon le protocole, Holm sur quatre comparaisons, 9 999 tirages. La randomisation des signes suppose une symétrie/échangeabilité pertinente des différences sous le nul; le bootstrap reste un résumé empirique à n=48, pas une preuve universelle.

| Modèle | Comparateur→candidate | MAE base | MAE candidate | Gain relatif | IC95% delta | p Holm | Porte |
|---|---|---:|---:|---:|---|---:|---|
| Ridge | AA2→AB | 1,4988 | 1,4187 | +5,35% | [−0,0975 ; +0,2526] | .5607 | non |
| ExtraTrees | AA2→AB | 1,2629 | 1,1376 | +9,92% | [−0,0021 ; +0,2598] | .1528 | non |
| Ridge | AB→AB+29 | 1,4187 | 1,7717 | −24,89% | [−0,5049 ; −0,2027] | 1 | non |
| ExtraTrees | AB→AB+29 | 1,1376 | 1,2009 | −5,57% | [−0,1342 ; +0,0110] | 1 | non |

L'amélioration complémentaire a un signe favorable dans les deux familles pour les deux algorithmes (delta Ridge +.0352 et +.1251; ET +.0124 et +.2383), mais aucune porte n'est remplie. Il ne faut pas attribuer cet effet au TLog. Les comparateurs à fenêtres et capacités préfixées ne sont pas oracles; l'expérience ne préjuge pas d'une information conditionnelle à un autre support, d'un capteur réellement disponible ni d'une acquisition causale.

## Les orientations (descriptif, aucune sélection après HELD)

Chaque couple W→H utilise ses propres modèles DEV préfixés. MAE réservée AB simple, AB+29, AA2 simple. La grille physique des fenêtres est en secondes.

| W→H | AA2 Ridge | AB Ridge | AB+29 Ridge | AA2 ET | AB ET | AB+29 ET |
|---|---:|---:|---:|---:|---:|---:|
|4,8→4,8|1,378|1,039|1,492|1,260|0,956|1,047|
|4,8→9,6|1,789|1,579|2,108|1,336|1,087|1,251|
|4,8→19,2|1,688|1,598|2,055|1,382|1,367|1,391|
|9,6→4,8|1,347|1,215|1,563|1,153|0,940|1,089|
|9,6→9,6|1,614|1,638|1,960|1,168|1,067|1,148|
|9,6→19,2|1,643|1,646|1,872|1,450|1,384|1,344|
|19,2→4,8|1,162|1,033|1,296|1,157|0,942|1,048|
|19,2→9,6|1,361|1,461|1,765|1,159|1,187|1,155|
|19,2→19,2|1,507|1,559|1,835|1,300|1,311|1,337|

Le bénéfice de la mesure complémentaire n'est pas stable de cellule en cellule; par exemple, les deux modèles sont moins bons AB qu'AA2 à 19,2→19,2 s. Inversement, 19,2→4,8 s montre des gains locaux. Les cases médianes et inverses sont conservées, sans prendre le minimum de chaque ligne comme choix prospectif. La comparaison brute des MAE entre cibles de différents horizons peut changer avec la dispersion intrinsèque des cibles; aucune conclusion de supériorité des fenêtres n'est basée uniquement sur ces valeurs.

## Ajout/retrait C4, contradictions et moyenne

| Représentation (même acquisition AB sauf A/AA2) | Ridge MAE | ET MAE |
|---|---:|---:|
| A seule (budget inférieur) | 1,4264 | 1,2500 |
| A+A2 simple | 1,4988 | 1,2629 |
| AB simple (séparés) | 1,4187 | 1,1376 |
| AB moyenne temporellement appariée | 1,3335 | 1,2429 |
| AB simple + C1–C3 | 1,6257 | 1,1890 |
| AB simple + 29 | 1,7717 | 1,2009 |
| AB simple + 29 + contrastes | 1,8150 | 1,1755 |

L'ajout de C4 dégrade les deux modèles ici; les contrastes aident localement ET relativement à la représentation 29, mais pas Ridge, et ne battent pas le modèle AB simple. La moyenne des deux observations est un mélange de capteurs à budget égal, PAS une moyenne de valeurs hétérogènes d'estimateurs, ni un filtrage par blocs. Ridge profite du mélange; ET profite des mesures séparées. Cette contradiction de résultats suggère seulement une interaction représentation/modèle, sans information supplémentaire acquise. Les résultats secondaires ne reçoivent pas de promotion confirmatoire après observation.

**Couverture F3** (comptages de champs, pas d'unités indépendantes): W48 C1 1007/1008, C2 720/720, C3 720/864, C4 1033/1584; W96 C1 1005/1008, C2 720/720, C3 864/864, C4 1441/1584; W192 C1 1008/1008, C2 720/720, C3 864/864, C4 1440/1584. L'inégalité de qualification entre supports peut modifier l'utilité du vecteur; les masques sont exploités comme données instrumentales, non comme preuve de nouvelles phases.

**Décision** : conserver l'intégralité des résultats négatifs et des cas locaux. Pas d'adoption de représentation, aucun seuil universel, absence de preuve causale. Ne pas multiplier les variantes pour chercher un gain post-hoc sur cette réserve. Une éventuelle étude indépendante devrait isoler une relation prospective spécifique, des références instrumentales réelles et un budget préfixé; la complémentarité physique est distincte de la transformation des 29 champs.

## Rejeu
Un second calcul complet (nouveau processus, mêmes graines, reconstruction de tous les modèles, sans charger le joblib original) est identique à l'octet sur les 7 fichiers scientifiques : DEV et HELD bruts, champs, prédictions et résumé HELD. Ce rejeu vérifie la reproductibilité numérique locale, sans constituer une réplication indépendante. Les résultats publics ne contiennent aucun modèle pickle/joblib; le fichier modèle gelé reste uniquement dans le checkpoint de développement privé. Le monolithe est à obtenir séparément à son empreinte gelée.
