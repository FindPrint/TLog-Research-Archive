# S130-E — Contre-audit indépendant de l'extension conditionnelle

Le test utilise le module candidat sans appeler son propre audit.
288 configurations exactes de spectres positifs, dont des écarts de
contrôle relatifs 10^-30, 10^-12, 1/1024 et 3/4 avec intervalles de
mesure et de bruit de différentes largeurs. Le moment de réponse
est obtenu séparément directement de la somme des inverses du
spectre rationnel, et les variances à trois contrôles supposent
un bruit isotrope fixe par construction.

2 023 assertions : toutes les situations valides restent non exclues,
les bornes de R0 et R1 contiennent la vraie valeur. Pour 120 cas,
la borne brute du moment R1 est négative à cause de l'incertitude ;
elle reste visible comme diagnostic, distincte de la borne
physiquement non négative dans le modèle déclaré. Aucune résolution
artificielle par epsilon. Les très petits pas restent traités
exactement, sans division par zéro en float.

Les déclarations de support, horloge et indépendance sont des entrées
et **ne sont pas vérifiées physiquement par le logiciel**. Une
acquisition dont la provenance est mensongère peut donc produire
exactement le même résultat que la situation nominale. Un contrat
de bruit déclaré variable, une entrée future ou une unité
incompatible sont refusés; un moment directement mesuré différent
peut être exclu conditionnellement. La concordance n'est qu'une
condition nécessaire de compatibilité d'intervalles, pas une
identification de la dimension, du régime ou de la cause. Aucune
calibration automatique ou décision clinique/physique certifiée.

Ce contre-audit porte sur la couche optionnelle, ne prétend pas
remplacer les tests intégrés, la vérification SHA ni le rejeu complet
effectué dans le volet E.
