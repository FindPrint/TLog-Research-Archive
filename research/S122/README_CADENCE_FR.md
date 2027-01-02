# S122 — Théorème conditionnel de cadence
 
Pour le modèle de copie orientée présenté dans README_JOINT_FR.md, une application de P+ tire X'∼p indépendamment du couple initial. Au deuxième pas, X'' est indépendant et Y'' copie X' ou tire suivant p, donc le couple a la loi pi=p×p indépendamment du départ. P+²=Π, où chaque ligne de Π est pi. Le même raisonnement vaut pour P-; toutes les puissances ≥2 valent Π.

Une acquisition stationnaire à dates entières croissantes (t_i) suit la loi pi(z_0)∏P^(t_{i+1}-t_i)[z_i,z_{i+1}]. Si tous les écarts valent au moins 2, cette loi est le produit pi et signe +/− est non identifiable pour le couple complet. Si au moins un écart est 1, K≥2 et r>0, alors une paire adjacente stationnaire est différente par son orientation; l'égalité des lois complètes impliquerait l'égalité de cette marginale, impossible. Cela n'implique pas que l'on peut identifier avec certitude à partir d'un échantillon fini.

Par exemple N=4 et durée=6 dans les deux cas: dates (0,2,4,6) suppriment toute information sur le signe, tandis que dates (0,1,3,6) conservent la dépendance d'une paire adjacente; les autres couples sont indépendants par Π. Le risque optimal à priors égaux est 1/2 pour le premier calendrier et (1−TV(J+,J−))/2 pour le deuxième, avec J±(i,j)=pi_i P±(i,j). 
   
36 groupes de paramètres rationnels, 972 calendriers, 34 932 assertions, deux résultats byte-identiques. Il s'agit d'une extension pré-déclarée après le premier banc exact, pas d'une validation physique ni d'une justification d'une cadence universelle. Aucun calibrage de D ou de 4 implicite.
