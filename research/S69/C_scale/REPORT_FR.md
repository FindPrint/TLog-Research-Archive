# S69-C — référence, forme d'échelle et instrument d'observation

## Statut

Expériences synthétiques indépendantes de S67-C. Aucun monolithe modifié. Aucun phénomène critique, couplage physique réel, causalité ni nouvelle classe revendiqués. Socle V3.2.5 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Protocole et code principal gelés avant DEV (FREEZE.sha256); modèles DEV et fichier de données scellés avant HELD. Le supplément de poids est un contrôle algébrique séparé, sans consommation de réserve. Nombres flottants calculés avec BLAS mono-thread. 5/5 fichiers scientifiques identiques lors du rejeu indépendant complet.

## A — récupération de la loi lorsque celle-ci est effectivement présente

Quatre mondes génératifs entièrement construits, y=0,3+0,2(D-r*)f(L/L0)+epsilon, epsilon gaussien indépendant SD=0,08. L/L0 est explicitement une longueur sans unité déclarée, D dimension du modèle. Formes normalisées à 8, référence connue par construction. DEV 336 groupes; HELD 560 nouveaux groupes (5 tailles jamais vues, dont 32 et 48 hors du domaine DEV 3–24). Pour chaque monde 32 modèles imposés de 2 paramètres (formes × références), un D seul, quatre références estimées de 3 paramètres séparés. Au total 148 modèles; un monde par réponse, aucun choix a posteriori. La formulation du protocole « quatre critères » désigne les quatre mondes, chacun évalué sur les trois sous-critères explicités.

| Monde vrai | Choix DEV | RMSE HELD | D seul | Meilleur concurrent faux DEV / RMSE | Référence estimée libre DEV |
|---|---|---:|---:|---|---:|
| logarithme, r=4 | log,4 | 0,08233 | 0,22961 | saturation,4 / 0,09153 | 4,1664 |
| linéaire, r=2 | linear,2 | 0,09438 | 1,35552 | linear,3 / 0,46350 | 2,0435 |
| racine, r=6 | sqrt,6 | 0,07997 | 0,44912 | log,6 / 0,15357 | 6,1445 |
| saturation, r=3 | sat,3 | 0,07726 | 0,21188 | log,3 / 0,08668 | 2,9048 |

4/4 sélections et 12/12 sous-critères. Cela vérifie que le protocole possède un pouvoir de discrimination sur des lois suffisamment séparées, quand D et L sont connus et que le mécanisme est effectivement fourni par la génération. Ce n'est pas une validation de la loi TLog dans la nature. Une loi concurrente de même capacité gagne lorsqu'elle est le mécanisme choisi. La référence estimée libre a un degré de liberté de plus et n'est pas comptée dans le duel à capacité égale. Les erreurs par taille sont archivées; 5 tailles ne constituent pas un échantillon de domaines physiques indépendants.

## B — observation imparfaite, même processus, changement d'instrument

84 trajectoires OU stationnaires synthétiques (36 DEV,48 HELD), D2..7, L6/12 DEV et L8/24 HELD. Le processus latent est exactement simulé par transition OU discrète; L n'agit pas sur sa dynamique, mais sur la réponse indépendante construite y du monde logarithmique. Une projection orthonormale conserve le vrai sous-espace D; le scalaire n'en observe qu'une coordonnée. Plongements m3/6/12 avec tau=1 pas de temps, donc le retard physique change si la cadence change. Le plongement d'un processus stochastique peut avoir une géométrie de support réellement différente de D latent. Il serait erroné d'appeler toutes ces dimensions des erreurs d'estimation de la même quantité.

5 acquisitions emboîtées, durée w en unités du temps OU, dt=1/cadence; aucune duplication. 20 vues/groupes (5 acquisitions × 4 géométries), 1 680 vues, donc **84 unités indépendantes seulement**. Les 5 acquisitions sont: (w,cadence,n)=(16,16,256),(16,8,128),(16,4,64),(8,8,64),(32,8,256). Dans les plongements, nombre de vecteurs n-m+1 distinct de n. Le paramètre n_formula du vrai appel spectrum est L déclaré, pas n ni nombre de vecteurs. Les champs géométriques et statuts sont archivés.

| Changement seul ou explicitement couplé, sur 48 groupes HELD | Signes changés LB | TwoNN | PCA95 |
|---|---:|---:|---:|
| cadence ×2, durée identique | 2 | 11 | 0 |
| cadence ÷2, durée identique | 10 | 10 | 0 |
| durée ×2, cadence identique | 2 | 6 | 4 |
| durée ×2 et cadence ÷2, n identique | 17 | 14 | 0 |
| m6→3, acquisition identique | 48 | 47 | 27 |
| m6→12, acquisition identique | 0 | 0 | 45 |

Ici « signe changé » distingue −, strictement zéro et + par rapport à 4; pas une décision de régime, ni une fréquence de phases. Sur D=4 physique (8 groupes réservés, 5 acquisitions), T spatial est exactement zéro. Or les 40 Levina–Bickel directs sont négatifs relativement à 4; en plongement m12 38/40 sont positifs. Les 40 PCA95 directs égalent 4; en plongement m3 le score est toujours inférieur à 4. Cela caractérise l'instrument et le support, pas le changement de système.

0/60 duels de 2 paramètres avec d_hat LB, d_hat×log(L), d_hat×log(n) atteignent le gain exploratoire préfixé de 10% sur D vrai seul (20 vues répétées, 3 variantes, non indépendantes). RMSE D seul 0,1377, D et taille physique sous la loi vraie 0,1025; meilleur d_hat direct 0,2364. Référence constante ajustée sur DEV 0,420099, RMSE HELD 0,457776 (calcul de contrôle sur les groupes uniques sans réajustement). Le bruit OU n'encode pas directement y; connaître la dimension physique D par construction est un contrôle oracle, pas un comparateur équitable à information d'entrée égale. Ces résultats montrent la perte d'identifiabilité via l'observation et non une impossibilité universelle d'inférer D. Comparateur scalaire moyen également conservé. Pas de seuil appris ni de détecteur.

## C — algèbre et poids

Pour n>1 et r fixés:
- T_r=(d-r)ln(n). T_r/ln(n)=d-r. Passer de n à L/L0>1, à d fixe, ne change aucun signe (17 280/17 280 cellules HELD vérifiées; celles-ci sont des transformations répétées, non des groupes).
- T_r(2n)-T_r(n)=(d-r)ln 2, T_r(n/2)-T_r(n)=−(d-r)ln 2, si n/2>1. Multiplier n par 2 ne multiplie donc pas le score par 2. Choisir r→2r change T de −r ln n; choisir d→2d le change de +d ln n. Les cellules r=2,4,8 et ×2/÷2 sont archivées.
- Le rang de [d ln n, ln n] vaut 2, et reste 2 après ajout de T. En effet T est la combinaison 1×(d ln n)−r×ln n; erreur numérique 1,78e−15. À n fixe, les T_r centrés pour toutes références sont collinéaires rang 1 (sauf d constant, rang 0). Un intercept absorbe le décalage de référence lorsque n fixe. Sans interaction d ln n et ln n séparées, imposer une référence et une forme peut contraindre utilement un modèle; cela ne crée pas une observation.
- Si C=f(X,Dcal) est déterministe, conditionner sur X,Dcal fixe C et I(Y;C|X,Dcal)=0 (hypothèse: variables définies et paramètres/masques disponibles; extension à la formulation générale par distributions conditionnelles). Attention au cas de contexte d'acquisition, calibration ou masques non inclus dans X,Dcal: on ne peut alors invoquer l'identité. L'égalité n'exclut pas un avantage de représentation ou de régularisation d'un modèle limité.
- T_ref_powered=(d-r)[ln(n)]^w_n, différent d'une simple multiplication du score. w_n=.5,1,2 ne change pas le signe pour ln n positive. Le poids w_d est un vecteur normalisé, différent de la fenêtre temporelle w. Les 135 appels réels spectrum sur 3 nuages, 3 références, 3 w_n et 5 poids dimension ont vérifié l'oracle numérique et l'égalité sous multiplication uniforme (27/27 triplets). Une variation relative du poids modifie la combinaison descriptive, pas les données mesurées. PCA95 n'est pas une dimension locale; cette combinaison n'a pas de justification physique automatique.
- 30 240 contrôles des différences n ×2/÷2 sur les champs disponibles, erreur max 1,60e−14. n=1 renvoie None conformément au contrat d'API (bien que la formule formelle donne zéro). Pas de modification.

## Conclusion

L'intérêt d'une référence se teste contre des références alternatives et des mécanismes concurrents, à capacité égale et tailles réservées. Le candidat sait faire de telles comparaisons, mais leur interprétation n'est pas universelle. Le cas favorable logarithmique est ici entièrement imposé par construction. La réalité physique doit fournir une mesure indépendante de la quantité d'échelle, de son unité, de la dimension et du mécanisme. Le banc OU reproduit exactement la fragilité du signe vis-à-vis de l'instrument. Préserver n, L, w, dt, m, tau, poids et définition de d, plutôt que masquer leur différence. Pas d'adoption.

## Reproduction

Déposer le monolithe exact à part, variable SOURCE. Depuis ce dossier :
```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c FREEZE.sha256
sha256sum -c FREEZE_WEIGHT.sha256
python run.py --source "$SOURCE" --out replay --stage DEV
python run.py --source "$SOURCE" --out replay --stage HELD
python weights.py "$SOURCE" replay/WEIGHTS.json
python summarize.py replay
for f in DEV.json DEV.sha256 HELD.json WEIGHTS.json SUMMARY.json; do cmp "primary/$f" "replay/$f"; done
```
Le monolithe n'est pas dupliqué dans le ZIP. Les données brutes sont régénérables par les graines, les scores, paramètres, modèles, résultats et facteurs complets sont archivés. Dépendances et versions dans ENV.json.
