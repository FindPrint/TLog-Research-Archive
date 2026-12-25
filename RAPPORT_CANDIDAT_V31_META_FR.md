# V3.1.0 candidate : qualification déterministe du support D1
Le seul changement adopté comme **candidat technique** est un enrichissement de métadonnées et de la suite logicielle. Ce n'est pas une correction arbitraire de l'estimation D1 elle-même. Une pente d'entropie presque nulle dans un échantillon fini peut résulter de l'arrondi, alors que les entropies sont mathématiquement égales sur les échelles explorées. L'égalité des produits des effectifs c^c, calculée en exposants premiers, permet de signaler ce cas exactement. Les preuves originales S50 et S51-A restent inchangées.

- SHA parent V3.0.1 : b7b772cbad8f68dec6f6cea23a675117759b92fedacded211bfd1636ae209e2c.
- SHA candidate : d147db35c3ae44609d1c4682f2b4e6dade9c9ac4eb30ce4386dd6f1b9473369f.
- Manifestes, sections, textes théoriques, registre de 29 champs et compatibilité legacy vérifiés. Sections modifiées uniquement pour version, métadonnées, manifeste et interface/tests ; les sept routines numériques contrôlées par l'audit indépendant sont textuellement identiques.
- 101/101 auto-tests, les 95 anciens restent verts et 6 nouveaux.
- 120 nouveaux cas (24 graines, cinq vues appariées), 816/816 assertions d'intégration : 29 valeurs exactes, préflight, formule, support et oracle produit entier.
- 232/232 contrôles indépendants de valeur brute D1 et préflight sur les panneaux A/A2, 218/218 support, 204/204 oracle des entropies positives et 216/216 intégration observation_support_metadata, sept fonctions textuellement inchangées. Les axes et prédictions ne sont pas déclarés scientifiquement améliorés.
- Une commande CLI binaire a produit une sortie Voie 1 identique au parent excepté l'identifiant de version ; les 28 autres champs de support sont identiques. D1 brute 3,931839875499605e-16, pente mathématique de grille exactement zéro, huit échelles retenues. Toute interprétation de régime reste inchangée.
- La sauvegarde Library a été relue intégralement à l'octet près.

Le statut nouveau est inclus dans les métadonnées distinctes du statut historique AVAILABLE_POINT. Il ne force ni zéro physique, ni abstention opérationnelle, ni suppression du champ. L'insuffisance de calibration de toutes les grandeurs et les résultats négatifs physiques imposent de ne pas adopter un nouveau détecteur. V3.1.0 peut être l'outil courant unique pour les utilisateurs souhaitant ce diagnostic, V3.0.1 est son parent historique intact. Le passage public est conditionné au contrôle indépendant du dépôt.
