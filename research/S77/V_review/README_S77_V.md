# S77-V — Audit transversal indépendant

L'audit ne fait appel à aucun module de S77-A/B/C/D et n'importe pas le monolithe. Il reconstitue les données, caractéristiques, décisions et statistiques depuis les fichiers sérialisés, selon le périmètre explicité ci-dessous. Aucun ajustement sur HELD, aucune modification du monolithe, aucune nouvelle réserve consommée. L'intégrité des archives ne démontre pas la validité d'une théorie physique.

## Rejouer l'audit

Créer un dossier et y extraire chacune des archives publiques S77-A, B, C, D dans les sous-dossiers a, b, c, d respectivement; conserver chaque archive ZIP originale dans son propre sous-dossier. Extraire cette archive d'audit dans v au même niveau. Depuis ce dossier, avec Python 3 et NumPy (SciPy pour D), exécuter :

    python v/review_a.py
    python v/review_b.py
    python v/review_c.py
    python v/review_d.py
    python v/verify_archives.py

Les scripts produisent des fichiers JSON d'audit. Les comparaisons numériques utilisent des tolérances explicites et les décisions/catégories sont vérifiées exactement. Il ne s'agit pas de rejeux d'environnements différents ni d'une validation indépendante de la statistique intrinsèque des estimateurs du monolithe. Tous les groupes sont synthétiques. Les totaux d'assertions comptent des cellules ou opérations de vérification, et non des réplications physiques indépendantes.

## S77-C

Reconstruction analytique des puissances de trois matrices et des observations bruitées, des 7 680 lignes, des deux tests nommés, des distances, des décisions, des intervalles Wilson et des six portes. Les résultats concordent (578 153 vérifications scalaires). Le contrôle DIR permet une opposition partielle au nul S concernant T, mais ne permet pas d'attribuer toutes les dynamiques (S/U alias exact); la décision de modèle est donc refusée. G1, G4 et G6 sont structurelles/analytiques; G5 est un contre-exemple de mauvaise déclaration construit volontairement; seules G2/G3 évaluent des performances statistiques locales sous hypothèses entièrement connues. Les données U ne démontrent pas un chaos (instabilité linéaire distincte); T est stable asymptotiquement malgré amplification transitoire. Les tests ne constituent pas une découverte universelle de C1–C8.

## S77-D

Reconstruction indépendante de q, K, susceptibilités, taux de relaxation, tirages de toutes les trajectoires OU et réponses aux impulsions. Les probabilités sont recalculées par factorisation de Cholesky. Les scores, intervalles et les six portes concordent (137 727 vérifications): seule G1 est franchie (identité structurelle de l'équilibre). Gain du modèle probabiliste perturbé +0,00972 de Brier; inférieur à +0,02 requis. Deux modes gaussiens projetés, pas un champ complet ni une simulation de criticité quartique. Les taux sont tous positifs, donc les trajectoires OU sont physiquement contractantes dans leur réponse déterministe. Les estimations TwoNN/LB sont les valeurs sérialisées, pas des estimateurs recalculés par une implémentation nouvelle. La stabilité à travers les huit contrôles d'observation est calculée sur 144 vues de mécanisme, nichées dans 72 groupes appariés; les 144 vues ne sont pas des groupes indépendants.

## S77-B

Les 464 876 vérifications incluent les 207 ajustements sérialisés (binaires et continus) sont vérifiés par les équations normales Ridge sur DEV seulement. Les clés, index de caractéristiques, pondérations, familles, 16 partitions placebo, références et paramètres de normalisation sont contrôlés indépendamment. Les prédictions HELD, chaque score par horizon/axe, intervalles et Holm, les six cibles finies issues des trajectoires jumelles et 105 entrées d'atlas factoriel sont reproduits. 0/6 portes binaires; 0/3 sur le protocole continu supplémentaire distinct. Expansion terminale h64 et h128: aucun positif dans DEV ni HELD. Une discrimination binaire est non estimable même si la perte numérique est obtenue; l'extension continue n'est pas une réparation rétroactive du critère. Le gain continu reste une hypothèse non confirmée. Les contrastes conditionnés aux valeurs disponibles peuvent souffrir de sélection; ils sont descriptifs.

## S77-A

338 714 vérifications, dont les 396 modèles sérialisés et toutes les prédictions HELD, cibles finies, scores et portes (0/5). Le rapport R0 a échoué après le calcul des portes par KeyError: 192, causé par le rebouclage du nom de variable de largeur de fenêtre. R1 change exactement une seule ligne de la lecture descriptive de MaxLyapunov, en sélectionnant la fenêtre 96. Les empreintes du bank HELD et des prédictions R0 ont été vérifiées à l’identique; tous les calculs inférentiels ont été reproduits indépendamment. Le journal R0 est conservé. Aucun modèle ni protocole modifié. L'étiquette de retour, d'échappement ou d'expansion finie n'est pas une preuve de régimes universels. Le critère C1 à h16 n'a pas de positif en DEV; h64 est rare (3/48 DEV et 1/48 HELD). La sélection C8 est réalisée à couverture égale sur le lot, et non à seuil opérationnel prospectif fixé. Les valeurs de métrique doivent être lues avec ces limites explicites.

## Conclusion

La séparation physique entre confinement/retour/amplification, stabilité asymptotique et relaxation est utile. Une intervention et une mesure complémentaire peuvent être nécessaires pour l'identification, mais leur bénéfice n'est pas automatique. Les nulls et la qualité d'observation doivent rester des axes transversaux; l'absence d'une mesure discriminante doit conduire à l'abstention. Aucun de ces résultats ne démontre un seuil universel à 4, une loi TLog physique générale ni une hiérarchie C1–C8 universelle.
