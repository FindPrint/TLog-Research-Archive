# S97-D — Rejeu local, données individuelles exclues

Les étapes sont décrites dans PROTOCOL_FR.md et SOURCE_FR.md. Ce projet utilise un corpus historique UCI déjà utilisé en S96-C, et un échantillon limité OpenNeuro, sélectionné sans consulter les résultats. Les données brutes, identifiants individuels, prédictions individuelles et fichiers de provenance par personne restent locaux et **ne sont ni publiés ni sauvegardés sur GitHub**. 
Les résultats sont agrégés. Les modèles ne sont pas sérialisés ; ils sont reconstruits avec les sources et le script historique exact. 
Les fenêtres privées permettent le rejeu local ; le rejeu par téléchargement distant n'est pas garanti bit à bit, car le SHA intégral du fichier EEG n'a pas été recalculé et l'objet S3 peut évoluer. L'archive contient un protocole, la recette de téléchargement, la provenance agrégée, le code et, si calculés, résultats et audit.
Le critère pilote ne constitue pas une validation indépendante confirmatoire : peu de sujets réservés, tâche cognitive distincte et acquisition différente. Aucune conclusion clinique, aucune validation de la référence 4.

Le code de S97-D a été figé avant l'accès EEG HELD. La correction préalable à ce gel déclare la provenance d'horloge externe plutôt que la description UCI. Elle ne change pas l'algorithme de mesure, le découpage, les cibles, les comparaisons ni les critères.
