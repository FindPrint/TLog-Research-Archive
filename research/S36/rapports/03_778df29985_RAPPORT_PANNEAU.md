# S36 — panneau apparié d’observation à un facteur, sans réajustement

Deux latents indépendants (nouvelles graines 360308/360408), même perturbation P par graine, mêmes réalisations de bruit. La base et les quatre variations ne changent qu’un facteur, à l’exception de la dépendance déterministe entre nombre de points et durée/cadence: baseline intervalle2 n128 durée256; durée384 à intervalle2 n192; cadence intervalle1 à durée256 n256; quantification .035 seule; augmentation du bruit σ=.018→.09 seule. Le budget diffère pour les deux premières variantes par nécessité de découpler durée et cadence moyenne. Ce panneau est descriptif et ne rentre dans aucune validation prédictive à budget égal. Les valeurs T_log changent aussi mathématiquement avec n, pas automatiquement avec la physique.

40 batteries / 40 références, 40 axes uniques / 40 orientations, 1088/1160 valeurs, ancres [40, 40, 40, 2]. Les 32 paires d’écarts par rapport à la base (8 lignes par variante: 2 graines ×2 flux ×2 phases) ne sont pas 32 unités indépendantes. Les différences signées par estimateur, ancres, T_log sont dans paired_deltas.json; support et chronologie explicitement conservés.

|Variante|Médiane abs ΔC1|Médiane abs ΔC2|Médiane abs ΔC3|Médiane abs ΔC4|Médiane abs ΔT_log|
|---|---:|---:|---:|---:|---:|
|duration|0.022041 (8/8)|0.185528 (8/8)|0.383677 (8/8)|NA (0/8)|1.190336 (8/8)|
|cadence|0.054650 (8/8)|0.119995 (8/8)|0.638772 (8/8)|NA (0/8)|0.916573 (8/8)|
|resolution|0.001221 (8/8)|0.048780 (8/8)|0.281210 (8/8)|NA (0/8)|0.323961 (8/8)|
|noise|0.025138 (8/8)|0.344441 (8/8)|0.372370 (8/8)|NA (0/8)|0.209996 (8/8)|

C4 n’est comparée dans aucune des huit lignes par facteur car la base ou la variante est non estimable (2/40 valeurs disponibles au total). Les variations les plus marquées diffèrent entre ancres, ce qui est précisément le motif d’une qualification du support et de la non-invariance instrumentale des signatures. Aucun effet universel ou hiérarchie physique de facteurs n’est inféré de deux graines. Aucun modèle ni loi n’a été ajusté.

Rejeu : {'axis_direct': 2, 'generation_byte_exact': {'data.npz': True, 'groups.json': True}, 'native_direct': 4, 'no_fit': True, 'support_direct': 4}. Vérification du monolithe avant import et échantillons directs sans cache. Les panneaux F2 du principal ne sont pas recalculés dans ce complément.
