# S91-E H8 interface — gel antérieur à la modification
Parent V3.3.2 ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225.
Créer une section principale 03A immédiatement après le registre historique 03.
C2=7/C3=5/C5=6/C6=11 (familles pilotes H8); C1/C4 mesures déclarées
et non estimable en leur absence, étendue brute et lag1 seulement comme
proxys optionnels; C7 référence statistique par champ, C8 type/support
par champ; H4 intact et affiché séparément.
Le JSON tlog-h8-v1 exige values, axis, axis_kind, axis_unit, value_unit,
order, windows (list {name,start,stop}, micro/meso/macro, slots demi-ouverts),
backend, source. Time exige horloge et pas attendu. Aucune fenêtre ni taille
automatique. cutoff optionnel exclusif; pas d'analyse au-delà. Les séries
irrégulières ou lacunaires restent non qualifiées; aucun compactage.
Chaque fenêtre contient representations.raw, éventuellement trend et residual
sur support commun contigu déterminé par detrend_series; pas de pipeline
parallèle. Le moteur s57 qualifié donne exactement les 29 champs.
C7 nulls optionnel (permutation/IAAFT), hypothèse, B>=1, seed,
max_spectral_relative_error pour IAAFT; jamais génération automatique.
Nulls calculés par fenêtre à partir du brut puis même transformation;
support externe strict égal à l'observé. Tous les champs numériques
inscrits dans la famille Holm globale (y compris refusés, p=1 au calcul
seulement, p publié null si non estimable). p-rang bilatéral avec
plus-un, résolution 2/(B+1), p approximatif pour IAAFT; aucun rejet de
régime/causalité. Pas de p-value catégorielle. Aucune exclusion post hoc.
Référence 4 fixe hypothèse; dimension_reference déclarée peut calculer
Tlog sur dimension et taille explicites, sans inférer dimension des 29.
flow_calibration optionnel réutilise contrat existant et reste isolé,
non chaîné; modèle comparateur déclaré distinct. Pas de promotion.
Tests préfixés: carte 29 et H4, valeurs exactes native/F3, 3 horizons,
prefixe, trous/axes irréguliers/ordres, support commun detrend, C1/C4
déclarations et proxies, C7 famille/résolution/nulls/non estimables,
références séparées, CLI JSON stricte/alias/no-overwrite.
