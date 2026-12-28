# S77-C — Exciter et observer : identifiabilité de la réponse dynamique

Protocole analytique/synthétique fixé avant réserve. Deux coordonnées, trois systèmes linéaires discrets connus : S=diag(.85,.85), U=diag(.85,1.06), T=[[.85,.8],[0,.85]]. S et T sont asymptotiquement stables (rayon spectral .85), U instable dans une direction cachée. T peut présenter une expansion tangentielle transitoire (norme euclidienne de A^k) malgré sa stabilité asymptotique. Aucun de ces systèmes linéaires ne justifie un diagnostic de chaos déterministe. Les réponses physiques du modèle sont exactement A^t e_i, pour t=1..16, indépendamment du capteur.

Chaque vue comporte deux paires de trajectoires, signes ±δ, δ=.5, état initial 0 hors impulsion; observation d'une coordonnée, bruit gaussien indépendant σ=.2. Chaque paire reçoit un canal, 16 pas, 32 valeurs, deux paires = 64 lectures et quatre impulsions, même budget. Le contraste central divisé par 2δ estimate la réponse linéaire, variance σ²/(2δ²) connue. Les mêmes erreurs sont appariées entre vues et vérités; 512 groupes indépendants appariés, et non 7 680 groupes. Les vérités sont S/U/T; cinq vues par groupe et vérité :
- REP : réplique e1→x deux fois; même loi exacte dans les trois systèmes.
- DIR : e1→x + e2→x, active direction complémentaire mais manque le mode instable U, alias exact S/U.
- OBS : e1→x + e1→y, change capteur sans changer excitation : alias exact dans les trois.
- JOINT : e2→x + e2→y, excite le mode caché et observe deux coordonnées; aucun alias entre ces trois mécanismes. Deux paires expérimentales, pas deux canaux déduits des mêmes lectures.
- MISDECLARED : e2→x + e2→x réellement; analysée comme JOINT avec la deuxième mesure faussement déclarée y, exemple de calibration/provenance erronée. Pas de vérité instrumentale fournie au classifieur; C8 sait le plan déclaré seulement.

C7 : deux nuls nommés H_S vs H_U, H_S vs H_T dans le modèle normal simple, statisticien dispose des trois réponses modèles déclarées, pas du vrai label. Tester la différence de réponse sur chaque contraste normalisé, rejet unilatéral au quantile 0.975 (Bonferroni deux tests à alpha=.05 global). Contraste de norme nulle = non estimable (pas de p-valeur). Une attribution au mécanisme U ou T demande le plan observable C8, puis rejet C7 et classification par vraisemblance gaussienne maximale entre trois templates; non-rejet associé à S est une décision modèle local, pas preuve du nul. C8 vérifie le minimum des trois distances de Mahalanobis des templates déclarés >=4 (précision de conception), sinon refuse classification complète; C7 peut toujours fournir un résultat partiel qualifié de la question détectable. C8 ne garantit pas la véracité de la calibration.

512 groupes appariés indépendants, RNG [77041021,gid] ; deux paires × signes ×16 bruits. Pas de fit ni de seuil choisi sur la réserve. Wilson 95% individuel, confusions et refus par groupe séparés. Critères fixés :
G1 témoins analytiques exacts REP/OBS tous les modèles et DIR S/U identiques; JOINT distingue les trois, capacité >=4.
G2 JOINT couverture=1 et sous S faux rejet C7 union Wilson supérieur <=.10; sous U/T rejet propre Wilson inférieur >=.80.
G3 JOINT classification vraie de chaque mécanisme Wilson inférieur >=.90.
G4 REP/DIR/OBS refus C8 de la classification complète dans 100%, même si C7 partiel DIR permet de distinguer T.
G5 MISDECLARED sous U sensibilité U <=.2 (contre-exemple de calibration, non critère de performance).
G6 T: rayon spectral <1 mais expansion maximale norme A^t>1 à horizon fini (contrôle structurel) ; U: instable; S contraction monotone.
Les critères G1/G4/G5/G6 établissent des propriétés ou contre-exemples construits, pas une efficacité scientifique générale. Aucun ajout monolithe. Les coûts matériels, intervention et étalonnage réels ne sont pas estimés; égalité du nombre de lectures et impulsions dans cette simulation. Les vérités correspondent à des modèles exacts, pas à des données expérimentales.
