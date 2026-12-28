# S82-D — Calibration dimensionnelle multi-horizon, observabilité et figures

**Conclusion : 3/6 critères gelés, aucune adoption scientifique.** Un défaut arithmétique de la p-valeur R0 a été détecté après HELD ; le diagnostic R1 ci-dessous corrige uniquement ce calcul et confirme les mêmes décisions. La calibration libre fonctionne très bien lorsque le générateur de données obéit exactement au mécanisme scalaire supposé. Elle ne conserve pas une précision suffisante lorsqu'on change ce mécanisme. Une estimation de dimension courante précise ne garantit ni une prédiction future ni une référence critique universelle. C7 et C8 apportent des diagnostics distincts ; elles ne détectent pas de façon générale un biais non déclaré.

## 1. Données et séparation des axes

Banc exclusivement synthétique : aucun couplage physique réel mesuré, aucun fichier humain, aucune mesure expérimentale. Les coefficients physiques et la dimension sont prescrits dans la simulation. Le temps d'observation est distinct de l'axe de rapport de longueurs b. À chaque temps, un paquet contient huit coordonnées géométriques et six mesures du couplage (b = 1 ; 1,35 ; 1,9 ; 2,7 ; 3,9 ; 5,8). Les sous-flux géométriques et les mesures de u sont indépendants conditionnellement à la dimension et aux paramètres du groupe. L'axe de temps ne sert jamais de dimension spatiale. Le coût comparé est un nombre identique de scalaires, pas un coût physique.

- 60 étalons (12 par D=2 à 6), 128 groupes DEV et 160 groupes CAL ; ajuste les coefficients, les estimateurs et les modèles avant ouverture de la réserve.
- 160 groupes HELD nominaux (stables, ruptures, oscillations, marches en escalier) et 160 groupes HELD de transfert (interaction différente, deux couplages, biais latent, alternance rapide).
- 24 groupes-paires d'alias de futur : 48 objets d'observation, mais seulement 24 historiques distincts. Hors portes prédictives. 72 copies de stress contractuel, non indépendantes des témoins.
- 4 416 vues calculées sur les 368 objets HELD, 29 808 prédictions (modèles entraînés et persistances). Unité statistique = groupe original, pas une mesure, une vue ou une prédiction.
- Les douze vues d'observation par objet = trois fenêtres W (micro 64, méso 128, macro 256), trois budgets n=32,64,128 et une phase alternative n=64 pour chacune. Tolérance et support de géométrie évalués à part.
- 9 couples W vers H (64,128,256 par axe), 18 comparaisons primaires Ridge/ExtraTrees, à budget n=64 identique (896 scalaires par vue). Les deux alternatives exploitent les mêmes observations ; aucune image ni capteur supplémentaire fourni.
- Deux mesures géométriques V3.2.7 gelée utilisées séparément (TwoNN natif et Levina–Bickel natif), sans moyenne inter-ancres. Contrôle de l'identité de pente par la fonction scale_tension du monolithe. Ce volet n'est pas un audit intégral des 29 estimateurs (traités dans un autre volet de S82).

Le modèle nominal est du/dln(b)=c*(d_c−D)*u−a*u², avec c=.72, d_c=3.4 et a=.45 introduits dans la loi génératrice. Le flot observé définit Tobs=−ln(u/u0) ; son incrément normalisé est c(D−d_c)+a fois la moyenne intégrale de u. Le calcul expérimental utilise une moyenne trapézoïdale de u par intervalle, puis agrège les dimensions de flot selon les largeurs de ln(b) et sur les temps échantillonnés. Il n'utilise pas la dimension estimée géométriquement pour calculer le flot. Une moyenne temporelle du même estimateur et une moyenne des dimensions de techniques hétérogènes sont des opérations distinctes. Lors de transitions, le nuage agrégé n'a pas en général une dimension intrinsèque égale à la moyenne des D instantanées ; TwoNN et LB deviennent uniquement des descripteurs. Le score dimensionnel métrologique ne porte donc que sur les fenêtres stables homogènes.

## 2. Calibration et transfert (G1/G2)

Calibrateur libre sur les 60 groupes étalons : c=0,7199846 ; d_c=3,4020677 ; a=0,4538115. IC95 bootstrap stratifié par groupes (1 000/1 000 tirages qualifiés) : c=[0,7194631 ; 0,7205033], d_c=[3,4005435 ; 3,4035830], a=[0,4483257 ; 0,4589175]. Condition de la matrice de régression : 40,1096. La vraie valeur 3,4 est donc retrouvée à 0,0021 près, légèrement en dehors de l'IC (approximations trapézoïdales et erreur d'observation des deux variables possibles causes ; pas d'inférence confirmatoire sur la couverture). L'IC mesure la stabilité sous rééchantillonnage dans ce dispositif, pas l'incertitude de modèle physique. Le meilleur référentiel fixe est 4, sélectionné avant HELD parmi 2,3,4,5,8. Les coefficients c et a des concurrents sont ajustés séparément ; pour certains référentiels fixes les contraintes deviennent actives (a proche de zéro pour 2/3, c=0,05 pour 8), conservés pour transparence.

| Référence | MAE D, 40 stables nominaux (W128,n64) | MAE D moyen, 40 groupes nouvelle interaction |
|---|---:|---:|
| 2 fixe | 1,01413 | 3,66708 |
| 3 fixe | 0,19523 | 1,93916 |
| 4 fixe (DEV) | 0,16385 | 2,58347 |
| 5 fixe | 0,89411 | 4,10511 |
| 8 fixe | 18,03617 | 23,70892 |
| Libre (3,40207) | **0,00250** | 1,88071 |

- **G1 passe** : gain apparié vs meilleur fixe 0,1613501, IC95 [0,1325813 ; 0,1900952]. Bon fonctionnement de l'estimation dans un mécanisme simulé spécifié.
- **G2 échoue** : gain 0,7027596 [0,3899871 ; 1,0259282], mais erreur absolue 1,88071, supérieure au plafond préfigé 0,25. Aucun transfert physique ; les estimations négatives résultant d'extrapolations ne sont pas artificiellement tronquées.
- Sur les 40 mêmes stables, TwoNN brut → calibré : MAE 0,51110 → 0,58238 (dégradation) ; LB brut → calibré : 0,56362 → 0,20301 (amélioration). 40/40 valeurs disponibles pour les deux ; résultats descriptifs secondaires, pas une approbation universelle. Le flot libre est bien plus précis dans le générateur connu, précisément parce que sa relation avec D a été prescrite.
- Un niveau D unique est refusé lors de l'autotest : c et d_c ne seraient pas conjointement identifiables ainsi. La marge d'identification n'est pas une preuve que les étalons d'un domaine réel ont un sens comparable.

![Mesures géométrique et de flot distinctes](visuals/dimension_measurement.png)

## 3. Neuf orientations et prévision (G3)

Gains MAE simple − enrichie (positif favorable), même nombre et support des observations, 160 groupes HELD nominaux. Deux modèles appris seulement sur DEV et 18 tests ajustés par Holm.

| W→H | Ridge | ExtraTrees |
|---|---:|---:|
| 64→64 | −0,00265 | 0,02544 |
| 64→128 | 0,00371 | 0,02244 |
| 64→256 | 0,01172 | 0,04423 |
| 128→64 | −0,05049 | −0,02531 |
| 128→128 | −0,03758 | −0,02355 |
| 128→256 | −0,02397 | −0,01930 |
| 256→64 | 0,03080 | 0,03430 |
| 256→128 | 0,01604 | 0,00405 |
| 256→256 | 0,03407 | −0,00106 |

**G3 échoue : 0/9 duels complets ; 0/18 critères élémentaires (même après correction R1).** Le calcul R0 des p-valeurs comportait un défaut de normalisation (somme des différences permutées comparée à une moyenne observée). Les p-valeurs R0 ne sont pas interprétables ; les p-valeurs corrigées R1 (9 999 permutations signées, mêmes graines) ont un minimum brut de 0,0061 et un minimum Holm de 0,1098. Aucune des 18 améliorations n’atteint la marge préfixée de 0,10. Le verdict négatif reste inchangé ; aucun seuil ni modèle n’a été réajusté. Voir signp_diagnostic_R1.py et signp_diagnostic_R1.json. Les transferts se dégradent fortement dans certaines familles avec Ridge enrichi (pire gain familial −25,772 dans W256→H64), signal de fragilité face à l'extrapolation, jamais de nouveau modèle ajusté après consultation de la réserve. Les comparateurs prédictifs simples utilisent déjà les mêmes valeurs de u et nuage; toute amélioration éventuelle de la représentation ne serait pas une nouvelle acquisition. Les persistances D_flow libre améliorent les versions fixes ou naïves sur les trois diagonales (MAE 0,85939/1,14782/1,17955 respectivement), sans battre le meilleur modèle simple .48664/.64249/.71293.

![Orientations](visuals/orientations_mae.png)

## 4. C7, C8, alias et inversions de signe

C7 utilise le maximum global des douze vues de chaque groupe, seuil CAL q95=.29384077. HELD propre : **13/160 fausses alertes (8,125 %, IC95 Wilson [4,81 % ;13,40 %])**, alors que le seuil prévu est ≤5 % et borne haute ≤10 %. Le mélange de deux couplages donne 39/40 alertes (97,5 %), la nouvelle interaction 28/40 ; un biais latent exactement compatible avec la forme scalaire est seulement signalé dans 3/40 cas. **G4 échoue** malgré le bon résultat local sur les mélanges.

C8 contractuel : 72/72 copies avec lacune, temps dupliqué ou axe non admissible refusées ; 160/160 propres acceptées au stade C8. **G5 passe pour cette propriété documentaire uniquement**. Les 40 groupes à biais latent sont tous admis par C8, 37/40 admis après C7, MAE de D_flow des 37 = 1,25052. Ni la qualification de l'entrée ni la cohérence du modèle de flot ne peuvent garantir que la mesure n'est pas biaisée.

**G6 passe** : 24 paires ont exactement les mêmes observations courantes, 24/24 mêmes features, mais futurs D=2 ou D=6 assignés à l'insu du prédicteur. Les 864 prédictions appariées (18 duels × 2 représentations × 24 paires) sont identiques numériquement ; pour une cible binaire future faible/forte, une décision déterministe commet exactement une erreur par paire. Pour la MAE, la borne minimale pairée est 2 par objet. Cette propriété confirme une absence de fuite vers les données futures et une non-identifiabilité construite ; elle ne valide pas un détecteur physique.

![C7 diagnostic d'adéquation](visuals/C7_support.png)

**Effet du nombre de points (autres analyses descriptives)**. À durée fixe, partir de n64 et prendre n32 produit 80/960 inversions du signe de D_flow−4 ; n128 en produit 52/960, une phase décalée sans changer n en produit 61/960. Changer W par un facteur 2 à n constant entraîne 91/640 inversions. Une même trajectoire physique simulée peut donc changer le signe observé par un changement de support et/ou bruit d'estimation. Dans la famille alternance rapide, la moyenne vraie aux temps acquis reste exactement 4 pour toutes ces vues : 150/360 inversions au total sont dues à la proximité du seuil et au bruit, pas à une variation de la moyenne physique de D. La géométrie LB calibrée change en moyenne absolue de 0,462 (n32), 0,350 (n128), 0,402 (phase B) sur l'ensemble des comparaisons correspondant à ces variantes ; les mesures de géométrie brute restent archivées. Ne jamais interpréter la dimension d'un nuage de régimes mélangés comme un paramètre de contrôle de régime physique.

![Un témoin d'alias choisi par identifiant, pas par le gain](visuals/alias_multiscale.png)

## 5. Intégrité et reproductibilité

Pré-gel du protocole et du code avant DEV. Gel des modèles, IC et seuil C7 avant HELD : archive S82_D_PRE_HELD.zip (1 063 989 octets, SHA-256 104052af9be061133cca0dd599e47f3de0ca45807242384064dc7787662cb36e). Le coordinateur a confirmé la sauvegarde privée et la relecture indépendante à l'octet près avant le GO, sans utilisation ni consultation de HELD. PRE_DEV et PRE_HELD inchangés. Aucun changement au monolithe. Le script de calcul R0, ses fichiers DEV/HELD d’origine et le rapport R0 sont préservés intégralement. Le diagnostic R1 séparé vérifie d’abord la reproduction des p-valeurs R0, puis corrige la normalisation sans toucher aux sorties historiques.

- Autotest : forme fermée, cas marginal, identité de pente scale_tension, douze supports, refus d'entrée et d'identification à niveau D unique.
- Rejeux exacts **2/2** fichiers DEV (fit et modèles), **5/5** fichiers HELD (groupes, features, prédictions, stress, résumé).
- Audit arithmétique séparé : **121 475 assertions réussies**, qui ne constituent pas de groupes statistiques supplémentaires. Le premier script d'audit post-HELD R0 avait terminé ses calculs mais échouait à écrire le JSON parce qu'une variable de boucle d'alias masquait les arguments. Sa version R0 est conservée et le diff R0→R1 ne corrige que le nom de cette variable ; aucune modification scientifique ou des fichiers scellés. 
- Quatre figures scientifiques PNG + SVG générées à partir des résultats, toutes vérifiées visuellement, non utilisées comme entrées de modèle.
- Voir REPLAY.md, environment.json, manifeste, protocole, archives numériques et scripts. L’audit arithmétique des sorties R0 vérifie les scores et Holm à partir des p-valeurs stockées, pas le test de signes lui-même. Cette limite a motivé la reproduction indépendante des p-valeurs et la correction R1.

## 6. Portée

Il est justifié de qualifier indépendamment le flot, son axe physique, les interactions et les instruments, avant une calibration automatique. L’identification de la référence est fiable ici uniquement quand la loi génératrice est favorable et les étalons de D sont connus. La meilleure interprétation d'un désaccord entre deux voies est encore une question conditionnelle à vérifier ; le présent banc ne justifie pas d'intégrer la formule calibrée comme nouvelle voie physique de V3.2.7. Les résultats négatifs, les sorties non admissibles et les limites d'observabilité sont conservés.
