# Contrôles croisés S120 — périmètre

V3.6.0 a été relu à l'octet près et reste gelé (4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a). Les campagnes B, C et D utilisent effectivement cette version. Les contrôles croisés ne transforment pas une simulation en validation physique indépendante.

B : relecture complète des rejeux synthétiques, 60 alias de flux exacts, 240 comparaisons de vues exactes, trois familles d'identités. L'audit B distinct reconstruit aussi la récurrence et recalcule 522 champs et les 174 tests corrigés.

C : 9 216 lignes de décisions, 3 072 décomptes de réponses, 384 groupes de bilans recalculés par la racine depuis les enregistrements de décision, coût = calcul + acquisition et respect des plafonds, état vrai et bornes contrôlés. L'audit indépendant du volet C vérifie aussi les intervalles et leurs projections ; les cas de biais caché ne sont pas masqués.

D : recomposition des 300 moyennes de paires à partir des matrices synthétiques, 60 MAE logarithmiques sur les deux tailles réservées et 18 scores moyens pour les références fixes. Vérification d'empreinte des matrices, qualification spectrale empirique 2/15 ; aucun score de données réelles. L'audit D recalcule en outre les comptes de rencontres depuis les coordonnées et vérifie le noyau par quadrature indépendante.

Pour cette relecture, le premier script R0 de la racine comparait par erreur les cinq tailles, incluant les trois tailles DEV, avec une métrique publiée sur les deux tailles HELD. R1 corrige cette lecture dans le *contre-audit seulement* ; aucune donnée ni valeur de score de D n'a été modifiée. R0 conservé. Deux jeux de résultats R1 identiques. Les trois ZIP des volets B–D ont passé les contrôles CRC, chemins et manifestes.

A : la suite indépendante de 153 385 assertions, construite par un autre relecteur, a été rejouée sur R0 puis R1, et les 17 contrôles supplémentaires de clarté des contrats R1 ont réussi. Les détails se trouvent dans le dossier `review_A`. La vérification logique de toutes les combinaisons n'établit pas la vérité de leurs prémisses. Les preuves mathématiques de la racine ne changent pas le registre ni la théorie.

Distinguer : vérification des octets, exécution reproductible, validation des algorithmes sous hypothèses, validation empirique indépendante et universalité physique. Seuls les trois premiers niveaux sont établis par S120.
