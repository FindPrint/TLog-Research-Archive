# S124-C — Acquérir un repère, une répétition, ou une information complémentaire ?

**Verdict : aucune des deux portes d'adoption alternatives ne passe.** À coût d'acquisition égal, on retrouve la transition entre répétition utile à petite échelle et repère utile à longue échelle observée en S123-D. Mais la valeur dépend de l'estimand, de la covariance des bruits, de la synchronisation et de la validité de l'instrument. Le catalogue adaptatif et son approximation Monte-Carlo ne surpassent pas le comparateur fort préétabli. La référence instrumentale inversée fait échouer toutes les politiques qui lui donnent confiance ; le simple répétat résiste mieux à ce défaut précis. Aucun changement dans V3.6.1 ni loi physique universelle.

## 1. Résultat algébrique : le repère n'est pas automatiquement plus informatif

Le flux observé est X=P+I+e, P=S+C, où S est intrinsèque, C est mouvement collectif réel, I mouvement de l'instrument. La cible absolue P et la cible relative S sont déclarées séparément. Un repère stationnaire A=I+a mesure la nuisance instrumentale ; un repère co-mobile B=C+I+b mesure une autre combinaison.

Pour des erreurs de localisation centrées indépendantes, variances v_X (cible) et v_A (repère), nuisance instrumentale de variance v_I, deux acquisitions au même instant de référence (une mesure cible de base et une additionnelle), et cible P :

- répétition : MSE(Xbar−P)=v_I+v_X/2 ;
- cible et repère stationnaire : MSE(X−A−P)=v_X+v_A ;
- le repère est donc strictement préférable si v_I>v_X/2+v_A.

Si l'instrument est stationnaire, de variance égale aux deux dates et autocorrélation r au décalage, le repère déphasé coûte 2v_I(1−r) d'erreur supplémentaire. Il est préférable à la répétition seulement si v_I>0 et r>[1+(v_X/2+v_A)/v_I]/2. Ce complément est démontré par covariance exacte sur 80 cas, 240 contrôles rationnels (8/80 strictement favorables au repère décalé). Quand un repère est décalé mais de meilleure précision, il peut être utile, selon le délai et le signal ; il ne faut pas considérer tout désalignement comme sans effet. Ces inégalités sont des conditions *du modèle*, pas des diagnostics de marché, de membrane, ni des règles automatiques de C9.

À coût 3, répéter deux fois donne v_I+v_X/3. Acquérir deux repères équiprécis de corrélation de bruit ρ donne v_X+v_A(1+ρ)/2. Exemple v_I=4, v_X=v_A=1 : 4,333 pour trois cibles ; 1,5 pour cible + deux repères indépendants ; 2 avec deux références de bruit identique (ρ=1). La source d'information commune I reste nécessaire ; les deux repères n'augmentent pas le rang, ils peuvent réduire (ou pas) l'erreur du même estimand. Les 216 combinaisons rationnelles du banc principal (864 assertions) incluent 45 victoires strictes du repère au coût 2, 144 avantages stricts de la paire indépendante sur la paire corrélée, 60 victoires du repère double corrélé sur le triple répétat. Ces proportions sont des dénombrements d'une grille choisie, **pas** des probabilités physiques.

Soustraire B pour viser P efface aussi C : MSE de soustraction pour P = v_X+v_B+v_C, dans le modèle indépendant centré. Pour viser S, B est au contraire le bon repère. On ne doit pas considérer la lecture relative comme la vérité absolue. Une covariance empirique ne permet pas automatiquement d'attribuer C ou I à un mécanisme causal.

## 2. Banc gelé, sélection en ligne et comparaison à coût égal

240 groupes HELD nouveaux, chacun observé aux trois échelles h=1,4,16, deux questions, dix politiques : 14 400 décisions. Quatre contextes de 60 groupes (nominal, transfert, attrition, orientation/biais de repère cachés), chacun 20 groupes par régime latent contrôlé. Calibration totalement séparée : 480 observations par régime et par échelle, trois régimes, 4 320 observations DEV entièrement instrumentées avec vérité P et S qualifiée par construction du banc. Covariances estimées en DEV, mélange gaussien conditionné sur un indice de régime (cue bruité) dont les proportions sont aussi estimées en DEV. Les mondes HELD n'ont pas étiquette de régime accessible à la politique : l'acquisition ne reçoit que l'échelle, le cue, la calibration et les valeurs déjà achetées. Cette calibration idéale, avec une observation indépendante qualifiée de la cible, est une exigence du banc ; ne pas supposer qu'elle est disponible sur les données réelles.

Un paquet correspond ici à une **observation scalaire**, non du temps GPU, un instrument physique entier ou un prix monétaire. Les trois tentatives sont obligatoires, X0 étant la première. Les échecs coûtent toujours un paquet et n'entrent pas dans la prédiction. Toutes politiques utilisent le même estimateur final (moyenne conditionnelle du mélange appris DEV) sur les paquets réellement acquis. Elles se distinguent par leur choix d'acquisition :

- Répéter T1,T2 ; deux stationnaires indépendants A1/A2, corrélés A1/A_cor ; co-mobiles B1/B2 ; combinaison simple T1+A1 pour P, T1+B1 pour S (mixte).
- Catalogue fixe : meilleure continuation de deux paquets selon MSE linéaire de covariance DEV+cue, en prenant X0 en compte sans en voir sa valeur. 28 paires évaluées.
- Glouton : 8 alternatives puis 7 ; 15 évaluations.
- Catalogue adaptatif : toutes 28 paires après X0, puis 7 secondes acquisitions après la première effectivement obtenue ; 35 évaluations. Minimise une approximation linéaire de variance conditionnelle ; **pas** un optimum global de toutes politiques adaptatives ou de toute inférence non linéaire.
- MC12 : mêmes 35 évaluations, mais moments de catalogue approximés par 12 tirages de catégories par étape. Modèle d'inférence conditionnel final exact commun, sans MC. Les 12 tirages n'ont pas coût d'instrument, mais coût numérique additionnel non assimilé aux 35 évaluations.
- Rétrospective F : le repère postérieur disponible dans une lecture non causale de l'événement (après la fin de la fenêtre) est offert avec 44 évaluations dans un menu distinct. Aucune politique prospective ne peut acheter F. Ce n'est pas une intervention causale ni une prévision opérationnelle.

Les h sont des échelles de durée simulées, non des unités biologiques homologues aux h de S123-D. Le transfert change variances et corrélations de référence retardée sans les déclarer au modèle. L'attrition dépend de h/régime latent. Le dernier stress inverse le sens des références et décale le repère stationnaire sans metadata. Le protocole et les résultats négatifs sont conservés. Deux problèmes **pré-sortie** corrigés sans aucun score HELD émis/consulté (voir TECHNICAL_NOTE_FR.md).

## 3. Résultats HELD nominales

MSE directionnelle (plus petit = meilleur). Valeurs macro moyennées sur les échelles, pas des répétitions physiquement indépendantes ; bootstrap par groupe ci-dessous.

| Question / échelle | répétat | réf. ind. | réf. corr. | co-mobile | mixte | catalogue fixe | glouton | adapt. exact | MC12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P / 1 | .356 | .526 | .522 | .540 | .434 | .356 | .356 | .356 | .356 |
| P / 4 | .654 | .666 | .744 | 1.055 | .442 | .432 | .442 | .482 | .577 |
| P / 16 | 10.499 | 1.494 | 1.565 | 5.484 | 1.124 | 1.242 | 1.218 | 1.232 | 1.256 |
| P / tous | 3.836 | .895 | .944 | 2.360 | .666 | .677 | .672 | .690 | .730 |
| S / 1 | .362 | .514 | .507 | .509 | .411 | .362 | .362 | .362 | .362 |
| S / 4 | 1.311 | 1.129 | 1.195 | .835 | .800 | .800 | .905 | .831 | .898 |
| S / 16 | 10.909 | 7.296 | 6.825 | 1.263 | 1.216 | 1.162 | 1.084 | 1.139 | 1.080 |
| S / tous | 4.194 | 2.980 | 2.842 | .869 | .809 | .775 | .784 | .777 | .780 |

La combinaison sémantique simple pour P reconnaît qu'il faut supprimer I mais pas C ; pour S, le repère souhaitable peut être co-mobile. Aux petites échelles, le catalogue exact (fixe ou adaptatif) choisit le double répétat 60/60 fois pour les deux cibles. À h16 le catalogue fixe choisit T2+A1 (37/60), A1+A2 (23/60) pour P ; T1+B1/B2 invariablement pour S (60/60). Les plans évoluent donc même sans MC et sans consulter la vérité réservée.

Comparaisons préfixées, gain = MSE(base)−MSE(candidat), intervalle bootstrap de groupes à 95 % (2 500 tirages appariés, 60 groupes indépendants par contexte, les trois échelles sont regroupées par groupe ; IC descriptifs non simultanés sur toute grille) :

| Porte | Question | Gain | Gain relatif | IC95 du gain |
|---|---|---:|---:|---|
| adaptation vs fixe | P | −.01315 | −1,94 % | [−.10701, +.07850] |
| adaptation vs fixe | S | −.00256 | −.33 % | [−.05461, +.04594] |
| MC12 vs adaptation exacte | P | −.03951 | −5,73 % | [−.10150, −.00054] |
| MC12 vs adaptation exacte | S | −.00259 | −.33 % | [−.04320, +.03821] |

Ni G1 ni G2 ne passe (+5 %, IC strictement positif dans les deux estimands ; MC ne doit pas accroître les évaluations). Le menu rétrospectif F n'est **jamais choisi** sur la grille puisque des repères synchrones existent dans le modèle prévisionnel ; les résultats sont identiques au catalogue adaptatif causal, avec plus d'évaluations. Ce résultat n'établit pas qu'un futur repère n'est jamais utile dans toute autre acquisition.

## 4. Épreuves d'échec : transfert, attrition, orientation

Agrégation des trois échelles et des 60 groupes de chaque contexte, toutes prédictions y compris replis. Les intervalles nominaux sont moyenne ±1,96 écart-type conditionnel du mélange ; ils ne sont pas des quantiles exacts du mélange, aucune couverture à 95 % garantie. Le signe s'abstient si l'intervalle contient zéro. Le décompte de faux signes concerne uniquement les signes effectivement produits. Scores descriptifs de l'adaptatif catalogue et répétat :

| Cible/contexte | MSE adapt. | MSE rép. | Couverture intervalle adapt. | Faux signes adapt. | Tentatives repère/packet échouées |
|---|---:|---:|---:|---:|---:|
| P nominal | .690 | 3.836 | 94,4 % | 0 | 0 |
| P transfert | 1.186 | 3.810 | 89,4 % | 0 | 0 |
| P attrition | 2.739 | 3.130 | 92,8 % | 1 | 70 |
| P orientation cachée | 26.866 | 3.105 | 67,2 % | 14 | 0 |
| S nominal | .777 | 4.194 | 95,0 % | 0 | 0 |
| S transfert | .882 | 4.066 | 92,8 % | 1 | 0 |
| S attrition | 2.667 | 3.524 | 95,0 % | 0 | 64 |
| S orientation cachée | 37.362 | 3.970 | 60,6 % | 28 | 0 |

Ici le repère défectueux demeure disponible et peut même donner une valeur plausible dans le support marginal. C'est une **fausse qualification physique** non détectée par la seule résolution. Les politiques qui utilisent ce modèle peuvent être confiantes et erronées. Sous attrition la réduction de risque anticipée ne vaut pas si la mesure échoue et les repliements sont comptés ; par exemple glouton S nominal .784 mais attrition 1.783 vs adaptatif 2.667. Pas de correction rétroactive des résultats ni de prétendue politique idéale sélectionnée sur HELD. Toutes les comparaisons, plans par échelle et statuts individuels sont conservés dans le registre synthétique.

## 5. Causal, non causal, mouvement réel sacrifié

Une intervention **connue dans le générateur**, do(I=0), préserve les mêmes S,C et la même erreur de localisation cible. La contre-observation exacte serait X_do=P+e. La soustraction d'un repère stationnaire ne la reproduit qu'à a près : X−A−X_do=−a ; celle d'un repère co-mobile ajoute −C−b. Le diagnostic agrégé des mondes nominaux h16 (n=60) donne MSE de soustraction vers X_do : A stationnaire .811, B co-mobile 10.391 ; second moment de C=8.773. Vers P réel, MSE de X_do=.947, A soustrait=2.119, B soustrait=10.528. L'instrument stationnaire enlève la nuisance prévue, mais ajoute sa propre erreur ; ôter la dynamique collective supprime une composante physique authentique lorsqu'on mesure P. Il ne s'agit ni d'observer ces interventions sur un phénomène réel, ni d'attribuer C et I par causalité observationnelle. Ce diagnostic de soustraction est une comparaison de mondes latents simulés à repères posés comme disponibles, **pas** une politique sous attrition ; les tentatives et mesures manquantes sont traitées séparément dans les scores.

## 6. Intégration : aucune modification

Conserver l'hypothèse C8 (identifiabilité), C9 (validité du repère, orientation et variances) et C10 (choix d'acquisition) comme rôles candidats conditionnels. Quand le référentiel est caché, une meilleure précision numérique ne garantit aucune amélioration. Le plus utile est de mesurer quel est le déplacement visé, documenter son repère, vérifier sa synchronisation et comparer une acquisition à coût comparable, sans automatiser la soustraction ni l'agrégation des 29 estimateurs. Ce volet est un banc autonome de politique de mesure et ne ré-exécute pas le monolithe. V3.6.1 conservée inchangée ; aucune référence 4 démontrée.

## 7. Reproduction et audit

Python 3, NumPy, SciPy ; calibration et réserves sont régénérables sans données externes. Aucun enregistrement humain ou trajectoire originale n'est archivé.

```sh
OPENBLAS_NUM_THREADS=1 python s124_c.py /tmp/s124_c_result.json /tmp/s124_c_rows.json
cmp results.json /tmp/s124_c_result.json
python audit.py results.json /tmp/s124_c_rows.json /tmp/s124_c_audit.json
cmp audit.json /tmp/s124_c_audit.json
python lag_risk.py /tmp/s124_c_lag.json
cmp lag_results.json /tmp/s124_c_lag.json
sha256sum -c SHA256SUMS.txt
```

Audit indépendant (sans importer le code du calcul) : 199 205 assertions, vérification des registres, compteurs de tentatives et de futures observations, plans exacts, MSE sur tous les individus, couverture et faux signes, 48 comparaisons appariées bootstrap, vérification des deux portes. Rejeu byte-exact de résultats, registres et audit. Rapports structurés et agrégats publics, registre synthétique dans sauvegarde privée.
