# S88-C — Cycles, orientation, repères, branches et interactions simultanées
**5/6 critères statistiques/opérationnels franchis et 1/1 témoin structurel ; la détection de branche reste non qualifiée.** Tous les groupes sont synthétiques. Les résultats n'établissent aucune loi biologique, aucun régime physique, aucune nouvelle classe de TLog. Le moteur V3.3.0 est resté intact.

## 1. Observations à coût égal
La géométrie est un cycle de phase θ dans un support d'observation D=1..10, projeté sur un repère affine inconnu, avec orientation latente ±, vitesse variable, et bruit. Il ne faut pas confondre le nombre de canaux D et la dimension intrinsèque de ce cercle. Le support géométrique et la loi dynamique sont distincts. Le cycle HELD échange l'instrument, le bruit (.035→.065), la loi de vitesse et ajoute une seconde harmonique de taille .13. Il y a 120 cycles DEV, 120 HELD et 80 nuls CAL/80 nuls HELD. Les quatre plans consomment exactement 12D mesures scalaires chacun, y compris les repères acquis.
- RED : répéter le point cible 12 fois.
- ANC : quatre repères de phase connus mesurés deux fois, puis quatre répétitions cible. Le contrat de repère constitue une information expérimentale exogène, pas une étiquette de la cible ni une observation gratuite.
- LONG : douze mesures ordonnées successives, sans repère absolu.
- HYB : huit mesures de repères, quatre observations longitudinales. 
Le plan ANC n'a aucun sens de parcours identifiable, et le plan LONG sans repère ne connaît pas l'orientation absolue. Le sens de parcours HYB est qualifié seulement si la borne de vitesse/cadence est déclarée et strictement sous l'aliasing de phase. L'observabilité de la durée d'un cycle complet n'est pas évaluée par un modèle dans ce banc : la période moyenne vraie est archivée comme caractéristique de simulation, pas prédiction. Les 29 champs F3 ne sont pas calculés : 12 points irrégulièrement espacés en phase, en dessous du seuil 40 du moteur. C'est une abstention de protocole, non 29 mesures manquantes traitées comme zéro.
 
Le banc définit une déformation branchée (rayon ×1,42 et composante indépendante si D≥3). Dans le script R1 gelé, cette déformation est **active à tous les points cible d'un groupe**, standards non branchés ; le protocole disait « à mi-acquisition », mais aucune transition temporelle de branche à mi-série n'est effectivement simulée. Il s'agit donc de détecter une branche active, pas de dater son apparition ni une boucle/hystérèse de transition. Aucun résultat n'a été recalculé après découverte de cette imprécision rédactionnelle. La géométrie fermée et les deux sens possibles sont construits explicitement, non une découverte de topologie statistique à partir de données inconnues.

## 2. Phase et sens, comparaison gelée
MAE angulaire absolue circulaire, unité radian, sur les 108/120 groupes de rang au moins 2. 12 groupes D1 restent refusés. Les erreurs sont calculées sur le même support de comparaison, sans attribuer des succès aux abstentions.
| Méthode | MAE HELD (rad) |
|---|---:|
| RED simple atan2 | 1,56988 |
| RED PCA | 1,54666 |
| RED Ridge | 1,49102 |
| LONG simple | 1,74724 |
| LONG PCA | 1,66462 |
| LONG Ridge | 1,46643 |
| ANC graphe du repère le plus proche (quantification) | 0,39301 |
| ANC atan2 des coordonnées reconstruites | 0,06521 |

G1 : gain contre meilleur RED = 1,42581 rad, IC95 [1,25586 ; 1,59756], PASS. G2 : gain contre le comparateur à repère discret = .32780 rad, IC95 [.28406 ; .37251], PASS.
L'angle excellent n'est pas produit par le détecteur de classes : c'est la possibilité de mesurer les standards indépendants, au prix de huit acquisitions, qui rend le repère identifiable. Le graphe « nearest » n'est pas une estimation de topologie complexe, seulement la base simple de classification à quatre repères. Les transformations non linéaires sont limitées et les standards appartiennent au même instrument ; hors de ces conditions, le succès n'est pas garanti.

Sur 72 groupes qualifiés à la fois en cadence et en rang, HYB donne 0 erreur d'orientation, LONG PCA 39/72. G3 : gain d'erreur 0,54167, IC95 [0,43056 ; 0,65278], PASS. 48 groupes ne sont pas qualifiés pour une orientation absolue HYB (D1 ou cadence sans borne). Le signe PCA est conventionnel et arbitraire sans orientation extérieure ; ce comparateur sert ici à démontrer le besoin d'un repère, non à prétendre battre toutes méthodes longitudinales possibles. La phase et le sens ne sont pas la durée ; un cycle peut conserver son trajet et changer fortement de vitesse.

## 3. Contradiction de branche et C7/C8
C7 teste un nul nommé : absence de déformation branchée d'un cycle. Calibration sur 80 groupes nuls DEV à cycle elliptique, score de distance au rayon unitaire plus résidu orthogonal, rang empirique conservateur. HELD change à la fois les harmoniques, la vitesse et le bruit.
- Branches : 54/54 détectées parmi groupes de rang qualifié.
- Nuls : **43/80 fausses alertes**, soit 53,75 %, Wilson95 [42,90 % ; 64,25 %]. 
G4 FAIL (borne haute cible ≤12 %). Cette puissance apparente ne compense pas la mauvaise calibration : aucune adoption de ce détecteur de branche. Il n'est pas établi lequel des changements HELD cause les fausses alertes, puisqu'ils changent simultanément. Une absence de branche ne signifie pas absence de non-linéarité.
C8 empêche une prétention d'orientation quand D1 ou cadence non bornée (G7). Le score ne peut pas distinguer un vrai accroissement radial d'un simple gain instrumental identique en D2. C'est un contre-exemple d'identification indépendant de la qualité du classifieur.

## 4. Axes, contrôles, flux, cibles simultanés
Sous-banc distinct, 768 DEV + 768 HELD (256 groupes pour chaque famille : parity, simple, null). A est un axe binaire orienté, U une commande, F un flux. Les trois facteurs couvrent exactement les huit cellules de vérité ; leurs mesures sont bruitées indépendamment, la cible Y a 5 % de bruit de label. Les modèles apprennent séparément dans chaque famille expérimentale, donc n'ont pas à identifier quelle loi de famille est active : cette hypothèse reste un contrôle, non un classement universel. On compare termes individuels, toutes les paires, puis les trois facteurs simultanés ; aucun ordre causal des classes n'est inféré.
| Famille | Brier individuel | Brier paires | Brier triplet | Erreurs paires→triplet |
|---|---:|---:|---:|---:|
| Parité à trois facteurs | .25007 | .25108 | .04980 | 86→8 |
| Relation simple | .03923 | .04092 | .04090 | 9→9 |
| Nul | .24680 | .25101 | .25113 | 122→121 |

G5 : gain triplet/paires sur parité .20128 (IC95 [.18379 ; .21626]), PASS. G6 : pertes relatives au modèle de base, +.00167 (loi simple) et +.00433 (nul), sous la marge descriptive .02, PASS. G6 n'est pas une preuve statistique de non-infériorité. La réponse à l'interaction est structurelle : dans le cas sans bruit et avec les trois facteurs indépendants équilibrés, Y=A·U·F n'est pas décodable par une paire prise seule, alors que la conjonction suffit. Cette observation est spécifique à la construction. L'interaction d'ordre trois a une signification prédictive, non causalité universelle. Elle ne crée pas d'information supplémentaire à partir des mêmes trois mesures ; elle représente une structure réellement conjointe.

## 5. Témoins exacts et limites de structure
G7 passe : 
1. Même phase initiale, sens opposés donnent même photo.
2. Déformation radiale physique de 42 % et gain instrumental de 42 % donnent exactement les mêmes deux mesures rationnelles.
3. Aux instants entiers, phases modulaires de pas +1 et −7 sur modulo 8 sont identiques ; vitesses et sens sont distincts.
4. Cause commune C : corrélation marginale .25 entre A et Y ; conditionnelle à C, corrélation 0 dans chaque strate (32 combinaisons complètes).
5. Collider C=A+Y : A et Y indépendants dans les quatre combinaisons marginales, condition C=0 induit anticorrélation −1.
La porte d'abstention C8 confirme les conditions de rang et de cadence déclarées. Les observations seules n'autorisent ni orientation physique de la phase sans ancrage, ni mécanisme causal, ni preuve automatique d'une classe de dynamique.
 
## 6. Reproductibilité
Les 400 groupes de cycle, leur budget total 109 056 scalaires sur quatre plans, les 1 536 groupes simultanés et la réserve CAL sont archivés. Le pré-gel R1 renforce uniquement les témoins analytiques : même fit DEV à l'octet, version initiale préservée. Aucun ajustement de modèle après HELD. La réserve a été générée après vérification indépendante du préheld. L'audit séparé reconstitue les coordonnées via équations normales au lieu de pseudo-inverse SVD (216 scores ancres, écart maximal 1,33×10⁻¹⁵), 80 rangs nuls et 2 304 probabilités du banc simultané (écart max 2,22×10⁻¹⁶), les scores de phase et d'orientation. Rejeu exact des huit résultats scientifiques.
 
**Conclusion :** pour un instrument agnostique au domaine, distinguer le support de la géométrie et la direction de l'observation, déclarer les repères, conserver le coût et le rôle de chaque mesure. La structure des interactions simultanées est une piste forte dans ce banc, mais la calibration des nuls doit résister aux nouvelles familles. Un graphe de classes peut conserver plusieurs états simultanés, sans chaîne imposée. Les limites de la branche et du contexte caché justifient de ne pas la transformer en nouvelle classe physique validée ni modifier le monolithe sur ces seules expériences.
