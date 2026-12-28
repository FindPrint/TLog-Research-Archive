# S77-C — Une bonne réponse exige une excitation et une observation pertinentes

## Contre-exemple analytique

Trois systèmes linéaires 2D discrets, exactement connus :
- S = diag(.85,.85) : stable, contraction ;
- U = diag(.85,1.06) : instabilité dans la coordonnée y, cachée du capteur x ;
- T = [[.85,.8],[0,.85]] : stable asymptotiquement mais non normal, amplification transitoire dans la métrique euclidienne. Rayon spectral .85, maximum des normes de A^t sur t=1..64 = 2,19460. Le rayon spectral de U est 1,06. Aucun système linéaire présenté n'est un témoin de chaos déterministe.

La réponse à l'impulsion ±δ e_i est exactement ±δ A^t e_i. Avec le contraste central, la réponse bruitée est estimée sans biais (variance connue σ²/(2δ²)). Si l'on excite e1 et observe x, la loi complète de la réponse est identique dans S,U,T. Le simple ajout d'un capteur y avec excitation e1 conserve cette indiscernabilité. Exciter la direction cachée e2 mais mesurer uniquement x différencie T, pas S/U. Il faut simultanément exciter e2 et observer les deux coordonnées pour distinguer les trois. Ce n'est pas une impossibilité de toute méthode expérimentale : elle concerne le plan d'acquisition déclaré.

Le modèle est construit: templates exacts connus, mêmes coûts comptés (64 lectures, quatre impulsions), pas d'évaluation des coûts matériels ni d'un laboratoire réel. 512 groupes indépendants appariés, 3 vérités ×5 designs = 7 680 vues dépendantes. 2/2 fichiers des résultats reproduits octet pour octet. Gel relu avant toute réserve, commit privé 9100d560c7655c10edadb719d5f991c24bc35acf.

## Critères C7 et C8

Duel de deux contrastes unilatéraux de réponse, alpha/2=.025 (Bonferroni). Lorsque la différence de templates est nulle, test non estimable (ni rejet ni non-rejet calculable). C8 exige distance minimale de Mahalanobis des trois modèles déclarés ≥4. Les trois distances de JOINT sont 21,6204, 24,1305 et 32,3994; les trois distances REP/OBS valent zéro, DIR S/U vaut zéro. Le refus C8 concerne la classification complète; dans DIR, C7 partiel de T reste admissible dans le modèle connu. Ne pas convertir ce test partiel en preuve globale.

## Réserve

| Plan | S correct /512 | U correct /512 | T correct /512 | Refus C8 /512 par vérité |
|---|---:|---:|---:|---:|
| REP | 0 | 0 | 0 | 512 |
| DIR | 0 | 0 | 0 | 512 |
| OBS | 0 | 0 | 0 | 512 |
| JOINT | 512 | 512 | 512 | 0 |
| MISDECLARED | 512 | 0 | 512 | 0 |

Dans JOINT, sous S 23/512 rejets d'au moins un contraste C7 (4,49%; borne Wilson supérieure <.10). Les tests propres sous U et T rejettent chacun 512/512; classement de chaque vérité 512/512 (Wilson inférieur .99255). C7 et classification ne sont pas la même sortie : par exemple S est classé S par maximum de vraisemblance même dans les 23 cas de rejet de l'un des contrastes, selon la règle figée; ce désaccord est conservé dans les lignes brutes sans transformer le rejet en vérité. Dans DIR T propre, 512/512 rejettent H_S vs T, mais la classification complète est refusée car U reste indiscernable de S.

Dans MISDECLARED, le second capteur est en réalité une seconde mesure x, déclaré y. C8 passe selon le plan écrit mais les 512 systèmes véritablement instables U sont classés S. Il ne s'agit pas d'une calibration observée indépendante; c'est un contre-exemple démontrant que la qualification d'un plan déclaré ne garantit pas son implémentation. C'est différent du bruit : même en l'absence de bruit, la mesure est structurellement incapable de voir U.

6/6 contrôles fixés, dont G1/G4/G6 des contrôles construits/structurels et G5 un contre-exemple annoncé; seuls G2/G3 décrivent la performance locale du classifieur dans ce monde où le modèle et les templates sont connus. Aucune preuve universelle de C1/C4/C6, référence4, causalité ou chaos. Le gain provient d'un nouveau plan d'intervention et d'observation, non d'un regroupement des 29 champs. Les portes C7 et C8 restent distinctes.

### Rejouer
    sha256sum -c FROZEN.sha256
    OPENBLAS_NUM_THREADS=1 python s77_c.py --output replay_new
    cmp held/summary.json replay_new/summary.json
    cmp held/decisions.csv replay_new/decisions.csv
Python 3.12, NumPy 2.3.5. Un rejeu est une vérification computationnelle, pas une réplication physique.
