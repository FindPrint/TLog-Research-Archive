# S103-B : quatre familles, quatre/cinq échelles, coût égal
## Objet et hypothèses
Étude conditionnelle d'identifiabilité, pas une preuve de la formule TLog ni de la référence 4. Les 105 candidats positifs, exponentiés depuis une représentation logarithmique, appartiennent à quatre familles discrétisées : puissance, inverse affine logarithmique, fond additif, saturation. Le même candidat doit satisfaire **toutes** les mesures. Le réglage n'est pas recherché par domaine. Les nouvelles réserves DEV/CAL/HELD sont des groupes synthétiques indépendants avec paramètres tirés de la même bibliothèque finie; pas de validation de transfert à des paramètres ou mécanismes inconnus. Les politiques sont fixées avant les résultats. C8 doit qualifier axes et bornes; C7 n'est pas automatiquement calibrée. Le monolithe reste intact.
## Résultat exact
Pour les deux profils prédits y,z et les bornes simultanées absolues e_j, les intervalles des mesures possibles à la coordonnée j s'intersectent exactement quand |y_j-z_j|≤2e_j. Comme les contraintes sont rectangulaires, les profils ont une observation commune sur l'ensemble des échelles acquises ssi cette condition vaut à chacune. La preuve est le vecteur des milieux (égalité autorisée). Même une politique adaptative ne les distingue pas si cette condition vaut sur toutes les échelles disponibles: proposer le même milieu à chaque requête, donc même chemin d'acquisition. Cette impossibilité dépend des bornes et de l'espace des candidats. Maximiser le nombre de paires séparées par plan est un objectif de conception, **pas** un minimax de risque ni une optimisation sur les familles continues. En implémentation, la marge conservatrice de 1e−12 vise uniquement la résolution arithmétique de la petite bibliothèque; la démonstration n'a pas cette marge. La routine est un prototype interne, pas une API d'entrée arbitraire durcie.
## Paires et expérience
3 825 paires inter-familles, dont **87 aliases exacts** (b=0, lambda=0, k=0). À e=.005/.025/.08, 108/141/267 paires restent compatibles avec une même observation même lorsque les neuf échelles sont achetées. Le meilleur plan statique à trois points sépare déjà toutes les paires séparables par les neuf échelles dans cette grille, mais les nouvelles mesures peuvent éliminer des candidats encore compatibles avec une réalisation particulière du bruit (et pas toutes les réalisations possibles).
66 816 décisions : 11 520 DEV/CAL, 55 296 HELD (25 344 nominales au total, 0 exclusion vraie). 413 739 contrôles structurels par calcul complet, 34 560 contrôles DEV/CAL et 124 416 HELD. Les données synthétiques et les sorties n'identifient aucun sujet humain ni aucune donnée privée.
| Échelles acquises | Adaptatif | Statique optimal | Milieu | Coût total |
|---|---:|---:|---:|---:|
|3|272/1152|265/1152|254/1152|4|
|4|283/1152|278/1152|282/1152|5|
|5|301/1152|296/1152|286/1152|6|
Ces comptes sont des familles uniques et correctes sur HELD nominal. Les autres cas sont ambigus. Les gains adaptatifs sur le meilleur plan statique sont +0.61/+0.43/+0.43 points, IC95 exploratoires par groupes respectivement [0;1.22], [−.09;.95], [−.09;1.04]. Aucun avantage adaptatif robuste démontré sur l'optimum statique. Le greedy sans observation rejoint le statique ici. Le comparateur milieu peut acheter des points différents quand le budget augmente (plans non emboîtés): à 4→5 points, 28 décisions gagnées mais 24 perdues. Un vrai ajout à un même ensemble de mesures ne peut agrandir l'ensemble compatible.
## Falsification instrumentale
Sous biais caché construit pour reproduire un autre candidat, l'adaptatif produit 196/211/228 décisions erronées seules sur 1 152, de trois à cinq échelles respectivement. Aucun des cas n'est NEITHER: plus de précision/échelles ne corrige pas le mécanisme de biais. La troisième loi fortement perturbée et les amplitudes volontairement hors grille sont entièrement rejetées dans ce banc, mais ce test de sensibilité ne garantit pas une détection hors modèle en général. R1 examine indépendamment cette limite avec de nouveaux profils, plus proches de la bibliothèque (voir PROTOCOL_R1.md).
## Rejouer
Python 3.11/3.12 et NumPy; depuis ce dossier:
```sh
sha256sum -c PRE_EXECUTION.sha256
python run.py --split DEV_CAL --output REPLAY_DEV_CAL.json
python run.py --split HELD --output REPLAY_HELD.json
cmp DEV_CAL.json REPLAY_DEV_CAL.json
cmp HELD.json REPLAY_HELD.json
python summarize.py
sha256sum -c PRE_R1.sha256
python r1.py R1_REPLAY.json
cmp R1.json R1_REPLAY.json
```
Les proportions sont descriptives sous les hypothèses spécifiées. Les IC bootstrap sont appariés au niveau du groupe, et non au niveau de chaque échelle/mesure répétée. Pas d'adoption dans le monolithe : démonstration mathématique de condition d'alias, gain empirique local faible et forte sensibilité à un biais non déclaré.

## Résultat du contrôle proche R1 (exploratoire séparé)
18 432 décisions, 19 968 assertions. Les profils perturbés ne correspondent exactement à **aucun** des 105 candidats. Le plan adaptatif renvoie pourtant une famille unique compatible dans 187/186/167 cas sur 1 536 à 3/4/5 échelles (statique optimal 177/174/160). À cinq échelles, 880/1536 refus pour l'adaptatif contre 918/1536 pour le meilleur plan statique; ne pas utiliser une unique compatibilité comme certification physique. Ce résultat complète le contre-exemple de biais caché, dans une direction distincte : l'approximation par une famille dans le niveau de résolution peut être légitime sans identité du mécanisme.
Les trois résultats (DEV/CAL, HELD, R1) ont été reproduits bit à bit; les copies de rejeu et empreintes sont conservées.
