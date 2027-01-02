# Rejouer S120

Le ZIP public contient les scripts et les témoins synthétiques générés, ainsi que les résultats. Les dossiers `private` conservés dans ce ZIP désignent la zone de calcul des simulations originalement isolée ; ces fichiers sont exclusivement synthétiques et ne contiennent aucune donnée personnelle ou tierce. Les relectures et les replays privés supplémentaires sont conservés dans la sauvegarde distincte. Les rapports locaux précisent les arguments et dépendances. Pour utiliser les batteries, récupérer le monolithe gelé V3.6.0 depuis la Release S117 ; contrôler le SHA-256 `4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a`. Les cas S120-A se testent avec la nouvelle candidate, pas une version modifiée du parent.

À partir de la racine de l'archive publique, les contrôles mathématiques sont autonomes :
```sh
python finite_question_audit.py finite_questions_replayed.json
cmp finite_questions.json finite_questions_replayed.json
OPENBLAS_NUM_THREADS=1 python scale_crossings.py scale_crossings_replayed.json
cmp scale_crossings.json scale_crossings_replayed.json
```

Le script `independent_review.py` utilise l'arborescence de travail originale (dossiers `s120/{A,B,C,D,root}` et monolithe S117 distinct) et les replays complets archivés en privé. Il peut être rejoué en reconstituant les fichiers avec les commandes de chaque volet. Les rapports et les empreintes de ces résultats figurent dans l'archive publique ; aucune dépendance à une clé GitHub ou à un dossier de données humaines. Le graphique de synthèse utilise les résultats archivés et ne réentraîne aucun modèle.

Les contrôles GitHub gardent les suites historiques séparées de la candidate. Un nombre de tests élevé ne signifie pas un nombre équivalent de systèmes physiques indépendants. Les erreurs de harness et de qualification de quadrature restent visibles dans les rapports.
