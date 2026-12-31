# S99-E — Audit indépendant du simulateur Wolff face à l'énumération exacte

Contrôle logiciel du noyau C++ gelé S99-A (SHA-256 40b4884de84fc5b169587532d87c426a34de6994da73fa597589c43154939ac0). Trois topologies minuscules, (D,L)=(2,4),(3,2),(4,2), β=.1,.2,.4. 72 chaînes indépendamment initialisées, 8192 observations chacune (589 824 observations), espace de temps purement Markovien, 2 000 clusters de burn-in, 4 clusters fixes entre observations. Graines extérieures au banc principal. Fixer avant calcul la tolérance 5% pour trois moments et S_kmin max(.01, 5% vérité). Moments absolus et marges t nominales par chaîne; aucune déduction de fréquence population sur la couverture. Aucune extrapolation à de grandes lattices.

**36/36 contrôles de précision préfixés passent**, et 35/36 intervalles t nominaux à 95% (8 chaînes par cellule) contiennent la valeur exacte. 144 assertions structurelles, plus les audits internes incrémentaux à intervalle fixe du noyau. Les 72 empreintes brutes de chaînes et le JSON sont identiques au rejeu complet. La comparaison inclut la convention des liens parallèles de L=2. La référence exacte S99-D est incluse dans l'archive.

|D,L|β|g4 simulé|g4 exact|
|---|---:|---:|---:|
|2,4|.1|26,5950|27,9991|
|2,4|.2|17,2551|17,0768|
|2,4|.4|3,4130|3,4054|
|3,2|.1|65,6863|63,1251|
|3,2|.2|10,7246|10,7154|
|3,2|.4|.136445|.142999|
|4,2|.1|115,9469|116,9132|
|4,2|.2|1,68724|1,66183|
|4,2|.4|.000159142|.000157268|

Les ratios sont descriptifs; la convergence pour les tailles plus grandes doit être examinée dans A. Un test sur Monte Carlo ne mesure pas directement la dynamique temporelle d'une matière réelle. Les moyennes des mêmes observables constituent ici une définition statistique physique (pas de fusion de dimensions). Aucun monolithe modifié.

Rejouer depuis ce dossier avec g++, NumPy, SciPy et Python :
```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python validate_kernel.py EXACT_D_RESULTS.json
```

**Contrôle de la version finale A :** le noyau a reçu un cast signé explicite avant son gel de campagne. Rejouer avec `python validate_kernel.py EXACT_D_RESULTS.json ising_final.cpp` reproduit les 72 empreintes de flux et tous les résultats à l'identique; seule la provenance du code diffère. Source finale A SHA d2f4ad6c64721c5a48785e4c3257e4a750230258702b6a979efef84606d05a5e. Les deux sources et le protocole additionnel sont conservés.
