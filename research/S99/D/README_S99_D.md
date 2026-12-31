# S99-D — Métrologie exacte d'un couplage fini

Cinq petites topologies périodiques (D,L)=(2,2),(2,3),(2,4),(3,2),(4,2), six β fixés (0, 0,025, 0,1, 0,2, 0,4, 0,6). États énumérés jusqu'à 65 536, énergie −somme des liens positifs, liens parallèles de L=2 conservés. 305 assertions et rejeu JSON exact. Ces lattices ne constituent pas des observations expérimentales indépendantes ni une classification de phases.

Les moyennes sont ici des moments d'une même observable physique, non une moyenne inter-estimateurs. S0=<M²>/V, Smin moyenne des facteurs de structure dans les D directions (symétrie spatiale déclarée), U=1−<M⁴>/(3<M²>²), ξ_L=√(S0/Smin−1)/(2 sin(π/L)), g4=3 U(L/ξ_L)^D, lorsque la valeur est estimable. À β=0, S0=Smin=1, U=2/(3V), ξ=0, g4 est indéfini; il serait incorrect de remplacer ξ par un plancher. Le signe de T_log pour D fixé ne renseigne pas sur la qualité de cette mesure.

## Épreuve métrologique

7 680 ensembles de tirages IID *exacts* de la distribution de Boltzmann (64 par condition × 120 conditions). Ils sont indépendants au sens de la simulation, sans autocorrélation de chaîne. On mesure séparément l'estimabilité et la sensibilité du rapport g4. Garde descriptive préétablie : les deux demi-ensembles doivent fournir une valeur positive et s'écarter de ≤25% de la valeur sur l'ensemble complet. Elle ne prétend pas certifier l'identifiabilité.

|n|β=0: g4 disponible erronément|β=0: passe garde|β faible .025/.10: disponibles|β faible retenues|β≥.2: retenues|
|---:|---:|---:|---:|---:|---:|
|32|120/320|1/320|445/640|60/640|397/960|
|128|123/320|13/320|507/640|109/640|568/960|
|512|148/320|9/320|589/640|224/640|754/960|
|2048|151/320|17/320|633/640|361/640|833/960|

À n=2048, la disponibilité apparente augmente jusqu'à 47,2% au nul β=0, et même la garde de cohérence laisse 5,3% de fausses disponibilités. Le fait que plusieurs estimations positives s'accordent n'identifie pas une vraie longueur de corrélation : la petite différence S0/Smin−1 est du même ordre que l'erreur échantillonnale. À β faible, l'erreur relative médiane des médianes par cellule est encore 21,9% sur les valeurs disponibles, 19,3% sur celles retenues (la garde sélectionne seulement 56,4% des ensembles). À β≥.2, médiane descriptive des médianes par cellule =5,5% sur les valeurs disponibles et retenues à n2048. Aucune conclusion universelle sur la distribution des erreurs.

Exemple exact D2 : β=.2, g4=11,03 (L2),14,91 (L3),17,08 (L4); β=.6, g4=.522,.377,.277. Même dimension, évolution d'échelle opposée selon le contrôle β. À D4 L2, g4 passe de 3103,53 (β=.025) à 1,66 (β=.2) puis 1,63e−7 (β=.6) alors que TLog spatial est nul; ce ne sont pas des tailles critiques ni des lois asymptotiques, mais des contre-exemples exacts sur la dépendance au contrôle. Augmenter le nombre de mesures ne change pas la vérité d'ensemble, mais modifie T_log(n,D) à D≠4.

La bonne suite est une qualification C8 de la résolution du rapport S0/Smin et des moments à partir de groupes réellement indépendants, pas un poids libre w ni un déplacement de 4. C7 peut calibrer un nul β=0 dans ce cas modèle. La même garde n'est pas déclarée universelle.

Reproduction : NumPy, Python; `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python exact_ising.py`. Résultats et rejeu exacts dans l'archive.
