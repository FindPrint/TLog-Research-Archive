# S83-B supplement pré-HELD — contrôle explicite du warmup

Ce document est ajouté après DEV principal mais **avant toute ouverture de
la réserve**. Il ne modifie ni le code, ni les 408 modèles, ni les
344 seuils, ni les 7 portes S83-B (PREHELD gel indépendant).
Il traite une limite de comparabilité : [32,end) donne un nombre égal
de valeurs en sortie (raw/trend/residual), mais la tendance causale
exploite les 32 points d'historique au début de l'acquisition.
Le témoin brut original n'extrait pas de caractéristiques de ces
points d'historique ; on ajoute donc un témoin brut sur [0,end)
recevant l'intégralité des mêmes acquisitions chronologiques. Ce
comparateur dispose de 32 valeurs supplémentaires en entrée des
estimateurs, mais aucune lecture physique supplémentaire par
rapport aux décompositions causales.

Procédure descriptive supplémentaire, sans ajout de porte ni de critère :
1. DEV/CAL négatif déjà enregistrés, aucune nouvelle graine ni accès HELD.
2. Les deux modèles raw_full/simple et raw_full/29 par horizon source
   × horizon cible (18 modèles) sont appris par la même logistique,
   standardisation robuste et politique de masque que S83-B.
3. Les deux seuils primaires méso sont calibrés sur le CAL négatif
   existant, de la même façon. F3 qualifié reçoit le préfixe entier
   [0,end), y compris warmup. Les entrées ne comportent pas de famille,
   vérité ni date de transition. Aucun fit post-HELD.
4. Comparer Brier, FPR/TPR et dérivées existantes à support
   d'acquisition total identique ; appeler ces contrastes
   sensibilité descriptive uniquement (pas de sélection ou adoption).
5. Le supplément est figé et relu avant HELD. Si le contrôle de
   sauvegarde/audit n'est pas possible, il n'est pas exécuté sur HELD,
   et la limite de warmup est déclarée au rapport principal.
