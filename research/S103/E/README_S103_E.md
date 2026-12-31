# S103-E — Faisabilité multi-échelle exacte
Voir [note mathématique](NOTE_MULTI_ECHELLE_FR.md). Pour une famille à deux paramètres qui devient affine après transformations fixées, l'intersection des intervalles de pente (et d'intercept) est une condition nécessaire et suffisante de compatibilité avec toutes les bornes déclarées. Une famille globale incompatible possède une obstruction à au plus trois mesures (Helly, avec même contrainte de pente). Cette propriété ne s'étend pas à une **union** de familles où l'on peut sélectionner une forme différente localement.

Deux grilles déterministes distinctes, 1 920 groupes chacune à 3/4/5/8/12 points. R0 vérité garantie limitée à une forme (couplage de l'index de génération), R1 croise les trois formes séparément, nouveau seed, avant consultation de R0. Les deux calculs et leurs oracles d'intersection indépendants (Fraction puis coefficients entiers) concordent à l'octet près.

|Contrôle|R0|R1|
|---|---:|---:|
|Tests de forme et plage de pente|17 280|17 280|
|Faisables|3 407|3 717|
|Refus|13 873|13 563|
|Oracle indépendant par sommets|17 280|17 280|
|Équivalence globale/tous triplets|17 280|17 280|
|Invariance affine d'unités|17 280|17 280|
|Monotonie lors d'ajout de points|93 312|93 312|
|Cas vraies formes sous pente admissible conservées|1 324|1 325|
|Recherche d'alias de l'union non convexe|20 000|20 000|
|Chaque triplet accepte une forme, mais aucune forme ne s'accorde globalement|85|78|

Exemple R0, mesures transformées aux échelles i=1,2,3,4 : [17/4,23/4], [7/2,9/2], [−3/4,3/4], [−2,−1]. Pour x=i, x=i², x=1/(i+1), toutes les quatre sélections de trois mesures possèdent une forme compatible. Mais aucune des trois formes n'est compatible avec les quatre mesures simultanément (plage de pente [−20,20]). Les contre-exemples exacts et les groupes compatibles par triplet figurent dans les JSON. La recherche n'est pas une distribution de probabilité physique.

Les deux interprétations sont essentielles : l'ajout de mesures ne peut augmenter la famille admissible lorsque les bornes et la bibliothèque restent fixes; dans des cas ambigus, le nouvel écart peut éliminer des candidats. Mais l'optimisation d'une famille différente pour chaque triplet peut donner l'illusion d'une loi cohérente. C8 doit identifier les paramètres communs et C7 les nuls appropriés. Les formes testées sont des transformations rationnelles synthétiques utilisées comme contre-exemples; aucune assimilation à une classe physique et aucune conclusion sur R=4.

Reproduction : `python exact_affine.py --out RESULTS.json`, `python exact_affine_r0_replay.py --out REPLAY_R0.json`; `python exact_affine_r1.py --out RESULTS_R1.json`, `python exact_affine_r2.py --out RESULTS_R2.json`. Les rejeux utilisent des oracles algébriquement équivalents mais implémentés différemment, pas des figures ajustées. Tous les protocoles sont conservés.
