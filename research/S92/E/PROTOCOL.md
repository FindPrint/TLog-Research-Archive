# S92-E — audit logiciel de faisabilité, gel antérieur au prototype
Source TLog V3.4.0 R2 SHA e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e.
Aucune modification du monolithe, aucun modèle prédictif ou cascade.
Le prototype externe n'est qu'un orchestrateur expérimental des deux
CLI existantes --s57-multiflux (exact joint support) et --h8 (registre
et 29 champs qualifiés). Aucun nouvel estimateur ni agrégation d'ancres.
Limitations volontaires : timestamps ordonnés déclarés, grille physique
origin/step en secondes décimales, cutoff exclusif en slots de grille,
fenêtres [start,stop) nommées micro/meso/macro; no inferred cadence,
sampler, alignment, interpolation, compaction or time from sample IDs.
La grille est une déclaration de slots attendus; une mesure non acquise
ou manquante reste null dans H8, et le statut distingue absence/valeur
manquante. Les lectures hors grille sont comptées, jamais créditées
comme observations conjointes. L'intersection S57 peut être positive
alors que la grille est incomplète : distinction explicite par fenêtre.
La lecture observationnelle de l'axe déclaré comme rôle n'est pas
le temps physique de la grille. Contrôle/flux/cible explicitement
déclarés, jamais interprétés causalement. Les mises en garde de copies
(portant sur la cible et sur des paires d'alias explicitement déclarées)
n'impliquent pas une preuve de fuite ou d'indépendance.
Préfixe : trier est interdit; les flux déclarés ordonnés sont sélectionnés
avant cutoff temporel, par clés exactes (même parseur du moteur épinglé).
Les valeurs suffixes ne sont pas évaluées; les budgets sont des minima
sur les slots effectivement fournis dans le préfixe, jamais le coût
total physique. La déclaration de l'ordre et de la disponibilité reste
une hypothèse non vérifiée; une valeur future cachée dans un préfixe
est indétectable sans provenance.
C7 externe : ensemble de réalisations explicitement déclaré, rôle,
unités, groupe/horloge et clés et masque fini concordants par rôle sur
le préfixe, y compris lectures hors grille. Si un rôle ou une réalisation
diffère, refuser toute la famille avant les appels H8, sans sélectionner
les seuls nuls avantageux. Pas de génération jointe automatique; aucun
test de relation inter-flux, ni p conjoint. Les p/Holm des appels H8
éligibles ne valent que pour leur famille par rôle, pas pour tous les
rôles. Préserver les qualifications C8 par champ et distinguer support
externe et interne adaptatif. Rapport descriptif, non anonymisé.
Fixtures déterministes CLI: 2 flux avec références externes appariées,
3 avec cadence hétérogène et valeurs manquantes, 4 avec axe/contrôle/
flux/cible explicites et alias affine; test absence/rôle incorrect,
horloge discordante, grille coarser explicite, suffixe valeurs extrêmes
ou invalides non examinées, modèle nul à axe/masque différent, aucune
p conjointe, aucun score ou fit. Rejeu byte-identique. CPU/BLAS 1.
