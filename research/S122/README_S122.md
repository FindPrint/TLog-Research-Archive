# S122 — Calibration, orientation et acquisition conditionnelle

## Conclusion

S122 sépare quatre questions : la résolution d'une ancre rare, l'identifiabilité de la direction, la validité d'un poids stationnaire et l'apport de comparateurs physiques. Ces tests ne démontrent pas l'universalité de la référence 4 ni une classification physique automatique. Le monolithe V3.6.1 reste **inchangé**, ainsi que les 29 champs et le texte théorique d'origine. C1–C6 restent les descripteurs dynamiques, C7 les nuls, C8 l'observabilité; C9 (calibration) et C10 (acquisition) demeurent rôles candidats expérimentaux, pas deux classes de régime validées.

## Identités exactes — directions, synchronisation et cadence

Dans une chaîne de copie orientée, les deux sens de transmission ont exactement les mêmes lois marginales IID et la même loi conjointe instantanée, ainsi que toutes leurs diagonales de retour. Une statistique de n'importe lequel des flux isolés, donc un estimateur parmi les 29, ne discrimine pas ces lois. Le signal est porté par la **distribution conjointe décalée**. Le gain conditionnel d'identification dépend du codage de capteur : une inversion de label inverse le signe d'une covariance, et deux attributs indépendants peuvent rendre même le processus conjoint observé indistinguable.

La preuve de cadence est plus forte : les deux noyaux valent le noyau stationnaire dès la puissance 2. À N et durée égaux, une grille de pas 2 efface l'orientation même avec les deux flux, alors qu'une grille contenant un intervalle 1 conserve de l'information dans ce modèle. À K=4 uniforme et copie certaine, erreur Bayes d'une seule paire adjacente 1/8 au lieu de 1/2. Le résultat concerne des distributions et non l'égalité numérique de réalisations indépendantes. Deux bancs rationnels pré-déclarés et rejeux exacts : 38 062 + 34 932 assertions. Voir README_JOINT_FR.md et README_CADENCE_FR.md. Ne pas confondre ce modèle canonique avec une mesure universelle de D ni avec une preuve de causalité sans intervention physique.

## A — C9, garder une mesure rare mais réellement résolue

48 groupes indépendants, 384 états, 768 batteries F3 V3.6.1 (22 272 champs); 29 ajouts individuels, 15 combinaisons familiales, valeurs signées X/Y. IQR zéro en DEV pour rare q, vraie constante et variation sous résolution, mais seul q a deux niveaux déclarés et effectivement résolus sur 24 groupes. Un traitement externe calibré au support déclaré, sans epsilon, conserve une information que la garde IQR efface. Seulement six groupes HELD nominaux : Brier régression logistique 0,1002→0,0736 et ExtraTrees 0,0822→0 ; catégorie déclarée LR 0,0559, ET 0. Deux portes nominales passent, porte +29 refuse. Même résultat ExtraTrees avec arbre non standardisé sur q canonique, donc aucune preuve d'une nouvelle formule de calibration.

Sur tous les contextes HELD, le Brier se détériore par rapport à IQR seul. Sous biais caché la règle résolue couvre 48/48 et a 0/48 bonnes réponses, 36 faux positifs ; en cas de mesure manquante ou résolution insuffisante elle refuse honnêtement 48/48 chacun. Le lien nominal capteur-cible est construit dans ce banc, pas une preuve extérieure. **Résolution ≠ validité physique.** Les masques non vus en apprentissage ne certifient pas une prédiction. Aucune promotion dans V3.6.1.

## B — atlas orienté de Markov

Les quatre cellules géométrie×mécanisme ont des retours diagonaux exactement égaux pour P et P* aux horizons 1,2,8,64,256; leurs courants sont −0,125/0/+0,125, et la production entropique nonréversible identique sous changement de signe (ln3)/8. Une réflexion de capteur peut masquer complètement la direction.

192 trajectoires synthétiques et interventions appariées, trois longueurs 64/128/256; 8 784 batteries F3, 254 736 champs typés, dont 577 batteries refusées au précontrôle. 1 152 ajustements de modèles. Sur 32 traces HELD par mécanisme à n=256, Brier direction :
| Vue | Dérive LR / ET | Vortex LR / ET |
|---|---:|---:|
| Forme + puissance | .3492 / .2533 | .3193 / .2534 |
| + 29 | .2808 / .2357 | .4213 / .2707 |
| + signés | .2306 / .2182 | .4895 / .2640 |
| Courant direct + phase | .0281 / .0542 | .0391 / .0430 |

Le gain des 29 et des signés est donc local à la dérive et pas reproduit sur vortex; le comparateur dirigé direct reste meilleur. Sous réflexion cachée, l'orientation déclarée mal calibrée conduit à 0/32 décisions correctes avec ET sur chaque mécanisme. Dans les nuls réversibles, des courants empiriques non nuls apparaissent dans 15/16 dérive et 16/16 vortex à n=256 : un signe échantillonné ne prouve pas un mécanisme de non-équilibre. Les risques de groupe sont estimés sur 16 blocs indépendants (deux géométries × huit blocs), les reflets sont appariés. Le résultat 0,719 apparent de la projection seule sur une réserve finie ne résout pas l'alias exact contre-factuel apparié (chance équilibrée 0,5). Les consultations de forme/fréquence ne sont pas des mesures du temps causal. Aucune admission automatique d'un descripteur ni preuve de la référence 4.

## C — poids stationnaire, inverse, Monte-Carlo, action

64 DEV, 320 HELD, 16 décisions/groupe. Le rapport stationnaire w=π_X/π_Y=q/p est mesurable par calibration indépendante d'une chaîne à deux états, mais n'est pas indépendant de π et ne distingue pas les vitesses de transition à quotient égal. Les 80 intervalles nominalement qualifiés couvrent 80/80, alors que la discrétisation ponctuelle exclut la vérité 13/80; le transfert caché réduit la couverture à 16/40. Les intervalles sont probabilistes sous indépendance/support déclarés; non des garanties physiques déterministes.

Sur 80 groupes nominaux au même plafond de coût déclaré simple 78/80 (773,68 unités), MC 76/80 (1 908,66); 2 portes /4 passent et MC ne surpasse pas simple. Les réponses d'effet supposé restent nominales : si intervention réelle simulée modifie p→3p/4 alors que le catalogue attend p→p/2, toutes les politiques donnent zéro effet correct sur 10 questions ciblées chacune; 9 à 10 faux effets malgré accès variable aux observations. L'implémentation du contrat V3.6.1 est exercée sur trois témoins séparés des ensembles probabilistes de campagne. Causalité NON ÉTABLIE. 126 147 assertions, six rejeux exacts.

## D — réplication de la question physique sur source indépendante, sans mélange

Jahl & Parthasarathy, 2021, Université de l'Oregon, DOI [10.1016/j.bpj.2021.11.020](https://doi.org/10.1016/j.bpj.2021.11.020), suivi projeté de microparticules ellipsoïdales sur vésicules membranaires synthétiques distinct de S121 (Weeks). Métadonnées de cadence contradictoires pour 18/50, refus pré-déclaré : 17 DEV et 15 HELD restent qualifiées, toutes membranes homogènes, 10 384 positions, 29 804 paires décalées corrélées (pas de pseudo-réplication). Projection camera x/y en µm; géodésie et origine de dérive non établies. Les méthodes empiriques de fréquence et les deux gaussiennes apprennent chacune sur le préfixe propre à une trace, puis prédisent la seconde moitié. Le simple comparateur de référence DEV-only ne bénéficie pas de cette adaptation.

| MAE macro (15 GUV réservées) | Retour radial | Signé |
|---|---:|---:|
| DEV-only | .13394 | .12706 |
| Gaussienne isotrope sans moyenne | .07318 | .13474 |
| Gaussienne complète moyenne + covariance | .05444 | .03819 |
| Empirique | .05617 | .03962 |

Pas de supériorité empirique sur la gaussienne complète pour le radial (IC99 du gain [-.00608,.00207]); signé légèrement meilleur pour la complète (IC99 avantage [.000223,.002795]). La médiane du déplacement moyen au carré sur MSD est .545 sur HELD; les pentes MSD apparentes .1–.4s ne qualifient aucune loi de dimension physique. La différence de source est réelle, mais pas une réplication externe de la même géométrie ni une validation clinique. Aucune série brute redistribuée. 3 125 assertions et rejeu exact.

## DX — extension exploratoire demandée après les résultats D

Le volet DX est distinct du protocole primaire D et réutilise une réserve déjà consultée. Ses ablations sont destinées à expliquer les gains locaux, non à les confirmer indépendamment.

| MAE macro (mêmes 15 GUV) | Retour radial | Signé |
|---|---:|---:|
| Isotrope centrée, sans déplacement moyen | .23086 | 0.11752 |
| Anisotropie seule, sans déplacement moyen | .23487 | .11742 |
| Déplacement moyen seul, covariance isotrope centrée | .05267 | .03744 |
| Gaussienne complète | .05444 | .03819 |
| Fréquence empirique | .05617 | .03962 |

La contribution prédictive dominante est la moyenne vectorielle des déplacements dans le référentiel enregistré, pas une signature fractale. Sur .1/.2/.4 s, la part médiane du MSD liée à cette moyenne croît .360/.516/.709, tandis que le cosinus médian direction préfixe/suffixe reste .991/.990/.989. Le contrôle de recouvrement des fenêtres montre une ESS indicative de 51,2%, 31,9% et 17,3% des paires, pas des observations indépendantes. L'ajout d'anisotropie à la moyenne n'a pas de gain robuste et un mélange empirique sélectionné sur DEV (25%) n'améliore pas HELD. Le modèle isotrope initial absorbait la moyenne dans son moment radial non centré, ce qui masquait une partie de sa faiblesse sans prédire l'asymétrie de signe. Dérive physique, déplacement des vésicules et dérive caméra restent non identifiables sans étalon ou mesure complémentaire. Les pentes logarithmiques médianes de norme du déplacement moyen sont .9990/1.0047 (préfixe/suffixe), celles du MSD centré .8573/.9075; ces pentes apparentes ne valident aucun exposant intrinsèque de transport. 5 769 contrôles et rejeu exact. Aucun changement logiciel justifié. Voir le rapport DX pour les contrastes et diagnostics détaillés.

## Décision

Ne pas intégrer C9 sur seules mesures rares, ne pas pondérer automatiquement les ancres par w, ne pas forcer une direction ou une causalité en présence d'alias. Les nuls doivent représenter l'axe et les dépendances pertinentes. La voie utile est une qualification de l'orientation, de l'horloge, des mesures de référence, et des acquisitions complémentaires sous un coût égal et des hypothèses tests. Conserver les 29 valeurs et interactions distinctes. Les résultats sont des tests ciblés et des identités conditionnelles, pas une validation physique universelle.
