# Qualification exacte multi-question : propriété du contrat fini, non loi du monde

Le contrôle indépendant ne dépend ni des estimateurs, ni d'un modèle appris. Il porte sur l'opération logique que pourrait intégrer l'outil : garder des hypothèses compatibles L, l'ensemble exact E inconnu et celles non réfutées U.

Soit q une application de la même collection d'hypothèses vers des réponses. L ⊆ E ⊆ U implique q(L) ⊆ q(E) ⊆ q(U). Par conséquent, q(U) singleton et L non vide certifient exactement la réponse conditionnelle ; deux réponses dans q(L) prouvent une ambiguïté ; U vide réfute le catalogue ; un singleton supérieur sans témoin inférieur ne prouve pas l'existence. Sous raffinement à E fixe, L ne peut que croître et U décroître : une réponse unique, une ambiguïté prouvée ou une réfutation déjà certifiée persistent. Une acquisition réelle peut au contraire modifier E et invalider la persistance ; elle ne doit pas réutiliser un témoin incompatible.

Pour des questions q1 et q2, la projection jointe q12(E) est incluse dans q1(E) × q2(E), mais l'inclusion peut être stricte. On doit donc préserver le lien entre réponses du même candidat. Le produit des marges ne décrit pas les combinaisons réellement possibles. Par exemple deux lignes seulement (0,0) et (1,1) admettent quatre couples par marginalisation, alors que les couples (0,1) et (1,0) sont impossibles.

Pour deux mécanismes, leurs supports de lecture jointe A et B sont distinguables sans erreur sur le catalogue si et seulement si A ∩ B = ∅. Si un point appartient aux deux, aucune règle ne peut donner deux étiquettes à cette même observation. Si A et B sont disjoints, la règle qui renvoie A sur A et B sur B et s'abstient ailleurs est constructive. Il est possible que chaque lecture marginale se recouvre tout en ayant des supports joints disjoints : A={(0,0)}, B={(0,1),(1,0)}. Cela ne justifie pas de remplacer les dépendances par une hypothèse d'indépendance.

## Calcul exhaustif gelé

- 65 536 configurations, 196 608 questions, 393 216 transitions de raffinement.
- 22 400 uniques conditionnels avant résolution complète, 19 520 singletons supérieurs sans témoin ; 72 544 contrôles de persistance.
- Dans 18 112 configurations, le produit des projections de E contient au moins un couple impossible.
- 225 paires de supports binaires joints, 50 séparables, dont 18 malgré le recouvrement des deux marges.
- Un témoin hors contrat montre qu'une borne U déclarée à tort peut donner un certificat erroné : la validité mathématique interne ne contrôle pas une hypothèse physique ou instrumentale non déclarée.
- Deux calculs indépendants à partir du même script gelé donnent un JSON identique à l'octet près.

Cette preuve soutient les fonctions C8–C10 de qualification (identifiabilité, métrologie et acquisition) et les interactions signées entre questions, sans modifier les 29 estimateurs ou supposer une référence universelle. Les tests sont des énumérations finies, non des réplications physiques indépendantes.
