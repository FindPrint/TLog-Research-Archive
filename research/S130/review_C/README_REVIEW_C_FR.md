# Contre-audit S130-C indépendant (ciblé)

**132 534 assertions réussies.** Code original intact, aucune publication. Auditer avec `python review.py` depuis ce dossier en conservant la structure s130. Ce contrôle n'est pas un nouveau calcul confirmatoire des simulations.

## Contrôles

- 48 groupes distincts, 768 états, 9 politiques (36 groupes hors CAL): 5 184 décisions, 14 144 actualisations, 6 912 quadruplets de lectures reconstruits indépendamment depuis les graines. Les quatre lectures équilibrent exactement les bras ±1, bruit par lecture séparé; le contraste est leur demi-différence. Les états passifs sont identiques au sein du groupe. Les réponses, comparaisons et incertitudes concernent le SCM déclaré, non une attribution physique à partir du signal passif.
- U = intersection des possibilités; L = intersection exacte; K = contenance complète des observations dans boîtes exactes, K⊆L⊆U à chaque actualisation. Les cinq projections sont recomptées séparément : direction, boucle, récupération, orientation et joint. Une boucle est une projection déterministe du motif, non une cinquième dimension d'information indépendante. La réponse conditionnelle exige l'unicité projetée, L/K non vides et catalogue complet déclaré. UNKNOWN demeure possible dans les 432 décisions catalogue incomplet, ce qui bloque toute réponse. Aucun alias n'est supprimé par MC.
- 5 184 budgets, chemins, réponses et comptes de calcul indépendamment vérifiés. Chaque décision respecte trois actions distinctes / douze lectures / sept unités. Toutes les stratégies fixes, aléatoires, et les comptes de chemin sont contrôlés. 4 200 scores et 524 choix de planification recalculés sur un état ciblé par groupe et toutes les stratégies adaptatives; le rééchantillonnage MC reprend les graines groupe/étape, non l'état.
- Test adversarial de la sélection : huit contextes (dont stress) × neuf politiques; modifier la vérité fournie au planificateur ne change ni trace, ni chemin, ni coût, ni réponses, ni nombre d'évaluations (360 checks). Empoisonner toutes les observations non acquises ne change pas le chemin ni la trace ni la réponse (216 checks). Le latent ne sert qu'à la comptabilité de justesse finale.
- 16 appels supplémentaires à l'API réelle V3.6.4, un contexte par famille avec deux graines et tirages MC1 et MC8. Les trois ensembles concordent avec le calcul indépendant (K vide pour contrat incomplet), MC n'élague pas, causalité non établie. Le constructeur de requête de l'auteur est réutilisé seulement pour former le schéma de l'API, pas pour établir les ensembles attendus.
- Triple rejeu auteur (evidence, summary, audit) relu, identique octet par octet.

## Scores et signification

| Méthode | Joint correct sur HELD/384 | Faux joint HELD | Coût acquisition moyen |
|---|---:|---:|---:|
| FIX_MAIN |31|0|6|
| EXACT |47|0|6|
| MC8 |51|0|6,03|
| MC8_DUP |58|0|6,04|

Les 81 tableaux de scores/contextes, les cinq questions, les 3 intervalles bootstrap par groupes stratifiés et les portes sont reproduits. MC8–FIX_MAIN +5,21 pp, IC [1,82;8,59] ; EXACT–FIX_MAIN +4,17 pp, IC [2,60;4,69] ; MC8–EXACT +1,04 pp, IC [−1,30;4,17]. Deux portes sur trois, pas de supériorité MC vs exact. MC8_DUP est exploratoire avec surpondération de candidats lors du tirage, pas une preuve d'une distribution latente. EXACT est un **score glouton exhaustif sur le catalogue courant**, pas un optimum global sur l'arbre de décisions. L'égalité est une limite de lectures/coût conventionnel; les coûts réels de planification, instrumentation et interventions ne sont pas mesurés comme un budget global.

Le gain est expliqué localement par la possibilité d'utiliser XT/YT à résolution fine pour porter information de récupération et direction quand l'arête existe. En contexte wide, la largeur des observations T dépasse celle des boîtes de modèle : même si L subsiste, K est impossible sur T. L'observation passive ne sépare jamais les motifs. Dans le modèle de nuls directionnels, un contraste retardé nul ne donne ni orientation ni récupération, et le budget disponible limite la résolution conjointe. Aucun résultat des 29 estimateurs n'est comparé ici et les 333 abstentions MC8/384 ne sont pas des prédictions correctes.

## Stress et calibration

- Orientation inversée non déclarée : MC8 6 faux joints/48, EXACT et FIX_MAIN 5/48.
- Dépendance interventionnelle d'exogènes cachée : 8/48 faux joints chacun pour les trois. Des interventions randomisées sous un autre mécanisme de nuisance ne permettent pas d'attribuer causalement sans hypothèse d'invariance.
- Récupération hors catalogue .5 : aucune vérité dans le catalogue, aucune réponse jointe pour ces trois politiques; ce n'est pas une garantie de détection d'état hors catalogue quelconque.
- CAL rang12/12, α=.1, couverture 12/12 CAL, 22/24 HELD, 2/12 stress. Les maximums groupés ont été recomptés. Les contextes HELD ne sont pas assurés échangeables avec CAL nominal; la fréquence observée n'est pas une garantie conformale universelle. Cette enveloppe statistique n'est pas promue en K déterministe.

La validité du SCM, de l'instrument et du catalogue reste une hypothèse; un certificat conditionnel produit avec de fausses déclarations peut se tromper. Aucune loi de la référence 4, ni causalité automatique, ni adoption C9/C10. Les données et lectures sont entièrement synthétiques.

## Archives contrôlées

- Public 605 694 octets, SHA256 db21362920cbc7f2e5f8d4b1f60b2438ef86d96a5583c130df835253b510b4f0, 12 membres (11 entrées manifeste public).
- Privé 1 512 364 octets, SHA256 0471dc6b1ff0195f97f5fafaef1e1cf89d0ee2858679091fb1437f3225f47613, 17 membres (manifeste public 11, privé 4).
- CRC, noms sans parcours, manifestes imbriqués et concordance exacte archives/répertoire public. Le code V3.6.4 gelé et trois rejeux sont dans le privé uniquement. Toutes les données sont générées par simulation; aucun fichier individuel réel n'est présent.

Résultats `review.json`, script `review.py` et manifeste local.
