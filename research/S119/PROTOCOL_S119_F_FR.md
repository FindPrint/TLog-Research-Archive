# S119-F — Certificats partiels par question (banc mathématique, protocole)
Objectif distinct de l'évaluation d'algorithmes S119-A : spécifier le statut d'une projection logique quand la vérification du catalogue n'est pas terminée. Ne pas modifier V3.6.0, qui s'abstient lorsque le support est incomplet.

Soit H un ensemble fini déclaré. Une procédure prudente produit un ensemble L de candidats déjà vérifiés compatibles, et U de tous les candidats non réfutés. La vérité *dans le catalogue et sous les hypothèses de mesure* est E, avec L ⊆ E ⊆ U. Une question q est une fonction de H vers des réponses déclarées (catégories, orientations, mécanismes). Le banc énumère toutes les fonctions à trois étiquettes sur H de taille cinq, toutes les paires L ⊆ U, et tous les E intermédiaires. Chaque résultat est comparé à l'énumération exhaustive des possibilités et non à un score statistique :
- U vide : catalogue réfuté conditionnellement ;
- projection q(L) contient ≥2 labels : ambiguïté déjà démontrée ;
- L non vide et projection q(U) singleton : réponse unique conditionnelle, même si L ≠ U ;
- L vide, U non vide : compatibilité non démontrée ; aucun certificat de réponse, même si q(U) singleton ;
- sinon : q est indéterminée, un raffinement/acquisition peut être utile.

Ces cinq statuts ne sont pas des classes physiques. Les résultats sont comptés séparément par question, pas moyennés. Les enveloppes sont supposées valides ; les cas de faux calibrage ou d'enveloppes non sûres constituent des contre-exemples hors contrat. Coût et causalité ne sont pas inférés de l'identité. Deux rejeux exactement identiques, aucun accès à des données tierces ni à une réserve S118. Ce banc exhaustif n'est pas une expérience stochastique et ne requiert pas de DEV/HELD.
