# S101-CX/CX-R1 — Test complémentaire 4D
Deux protocoles gelés séparément avant l'agrégat BX. CX : ancre L6 R0, CAL L7 BX, réserve L12 BX; L9 déjà consulté reste diagnostic. CX-R1 : deux points L6/L9 déjà vus servent seulement au développement; deux modèles interpolent exactement ces deux points, puis test sans réajustement L7 (interpolation) et L12 (extrapolation). Les résultats R0 restent inchangés.
- L7 passe la qualification de cellule et de paire L6 (Δξ/L +.002214, IC95 [−.00879,.01366]); L12 échoue ESS minimal 7.809 (<30), Rhat1.1377 (>1.10), et différence de ξ/L +.03466 IC [ .02087,.04801]. L9 avait déjà échoué la paire (Δξ/L −.01117). Donc **aucun duel HELD nouveau admissible**.
- En R1, X/L² L7 observé .344346, puissance .340860, logpower .340786. Erreurs log .010175 et .010392 ; IC gain puissance−log [−.000613,.000662]. A L12 refusé, valeur .478758 contre prédictions .336857/.337176, MAE .35154/.35059. Garder descriptive uniquement. Pas de preuve que ce contraste provient d'un régime : support et convergence non qualifiés.
- Sur les trois observables direct, fluctuation et ratio, les deux types de loi sont réalisables dans les boîtes d'IC marginaux des tailles 6,7,9. Sur 6,9,12, les deux types sont incompatibles avec les boîtes pour réponse directe et fluctuation; réalisables pour le ratio. La boîte est le produit des marges d'IC95, non un IC joint ni une borne déterministe certifiée. Une incompatibilité des boîtes pour un point refusé ne démontre rien sur le modèle physique.
- CX garde les calculs des modèles à plateau, puissance libre, logpower libre, Bernoulli et réciproque signée en diagnostic dans RESULTS.json. La réserve non qualifiée interdit de choisir un modèle gagnant, même si ses erreurs sont inférieures.
- Aucun changement de référence R, monolithe, théorie; D=4 seule ne sépare pas R et s. Les nouvelles tailles et les pilotes n'établissent pas l'identité d'état RG complet.
Rejeu depuis le dossier C/extension_D4, avec C/analyze.py et B (dont extension_D4) en place :
```sh
OPENBLAS_NUM_THREADS=1 python analyze_extension.py ../../B ../../B/extension_D4 REPLAY.json
cmp RESULTS.json REPLAY.json
OPENBLAS_NUM_THREADS=1 python alias_r1.py ../../B ../../B/extension_D4 R1_REPLAY.json
cmp R1_RESULTS.json R1_REPLAY.json
python audit_extension.py RESULTS.json R1_RESULTS.json
```
Les deux rejeux sont exacts à l'octet; 134 assertions d'audit indépendantes réussies. Les données simulées sources se trouvent dans le lot B/BX, non dupliquées ici.
