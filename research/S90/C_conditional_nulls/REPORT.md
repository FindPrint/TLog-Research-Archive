# S90-C — Calibration conditionnelle temporelle et abstention avant erreur
**4/8 portes statistiques ou opérationnelles franchies (G2,G5,G6,G7), quatre échouent (G1,G3,G4,G8), un témoin structurel G9 réussi.** La qualification des nuls et l'abstention prospective ne sont pas adoptées comme universelles. V3.3.1 reste intacte (SHA d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c). Données exclusivement synthétiques.

## 1. C7 – Contrat de nuls temporels
Six familles : iid blanc, AR(1), périodique à période déclarée, variance changeante à sigma déclaré, contexte Z exogène changeant, AR non linéaire stationnaire. Un nul signifie absence de changement de loi **résiduelle conditionnelle**, pas signal constant ni absence de mémoire. 384 DEV et 768 CAL nuls, 768 HELD nuls (128 par famille), 1 152 HELD ruptures (384 de chacun des trois types). Groupes indépendants, mêmes lois de paramètres nul CAL et HELD, conditions d'échangeabilité limitées à ce modèle déclaré. Acquisition X et contrôle, 160 points par flux. Un détecteur rétrospectif teste neuf statistiques (mean, variance, lag1) à trois frontières ; max global après échelle robuste DEV, calibration sur groupes CAL indépendants. Le test ne peut pas être présenté comme alerte avant observation de la seconde partie temporelle.
 
Transformations FAMILY : résidu sin/cos estimé sur préfixe pour périodique (période connue), division par sigma déclaré pour hétéro, retrait du contexte exogène par beta appris DEV = 1,703381 (vrai coefficient du générateur 1,7), autres bruts. RAW_FAMILY conserve le signal brut et calibre par famille ; RAW_POOL brut et pool global ; IID_WRONG calibré sur seul nul blanc, incorrect pour d'autres familles ; SIMPLE modèle mean central au même contrat FAMILY ; ADAPT_NAIVE classe depuis le préfixe, applique cette transformation et seuils de la famille déclarée, sans recalibration de la sélection ; ADAPT_CAL calibre par sélection effective sur CAL. Aucune famille réelle, ni label de rupture, n'est fourni au classifieur adaptatif HELD. Les contrôles et l'axe de période sont déclarés. Les groupes CAL sont 128 par famille déclarée, 119 à 142 par classe adaptative. Rang p min 1/129 pour famille déclarée. Pas de multiplication de p-values sur des cellules dépendantes ; une seule décision max globale par groupe. Contrat par famille est hypothétique et n'est pas démontré pour des processus réels.

## 2. Résultats C7
Taux moyens sur familles réservées (mêmes effectifs), exprimés en pourcentage.
| Méthode | Faux positifs sous nul | Saut moyen | Variance | Dépendance |
|---|---:|---:|---:|---:|
| FAMILY | 5,08 | 91,41 | 72,92 | 66,15 |
| RAW_FAMILY | 4,17 | 51,56 | 56,25 | 45,83 |
| RAW_POOL | 4,82 | 29,69 | 38,02 | 32,55 |
| IID_WRONG | 13,28 | 45,57 | 54,17 | 41,67 |
| SIMPLE | 4,69 | 94,01 | 2,86 | 36,72 |
| ADAPT_NAIVE | 5,47 | 91,93 | 73,96 | 67,45 |
| ADAPT_CAL | 5,21 | 91,41 | 73,44 | 66,15 |

La méthode FAMILY augmente la puissance par rapport au modèle simple (surtout variance et dépendance) et au signal brut calibré. Les ruptures sont programmées observables et relativement fortes (changement moyen 1,35, innovations variance ×4 via amplitude ×2, lag .82). Elle ne démontre pas de seuil physique de régime.
Le contexte est le contre-exemple le plus parlant : 85/128 fausses alertes avec IID_WRONG, 30/128 avec brut pool, 10/128 avec brut famille, **6/128** après retrait du contexte déclaré. Mais la correction n'est pas suffisante à elle seule :
| Famille | FAMILY faux positifs | Wilson95 haut | ADAPT_CAL faux positifs |
|---|---:|---:|---:|
| iid | 4/128 | .078 | 2/128 |
| ar | 9/128 | .128 | 11/128 |
| period | 13/128 | .166 | 13/128 |
| hetero | 5/128 | .088 | 5/128 |
| context | 6/128 | .098 | 6/128 |
| nonlinear | 2/128 | .055 | 3/128 |
G1 échoue (chaque borne haute devait être ≤.12). G2 passe (chaque type ≥.55). G3 échoue : sur contexte/période/hétéro, FAMILY 24/384 faux rejets contre RAW_POOL 34/384, soit amélioration .0260 et non .05, malgré puissance supérieure. G4 échoue : ADAPT_CAL (40/768) réduit légèrement les faux positifs face à ADAPT_NAIVE (42/768), couverture 100 %, mais périodique encore .166 > .15. G5 passe : gains forts variance/dépendance face au SIMPLE à perte moyenne limitée. Les bornes sont point par point, pas des intervalles simultanés garantissant le taux d'erreur du programme de recherche entier. Aucun ajustement post-HELD de seuil, transformations ou sélection. L'échec de la borne Wilson peut refléter fluctuation finie de CAL/HELD ; il ne démontre pas à lui seul que la condition d'échangeabilité construite était fausse.
 
Le script compare avec et sans contrôle par ablations RAW et FAMILY sur les mêmes groupes et le même coût, mais ne génère pas un troisième test empirique distinct avec contrôle indisponible. Le stress masqué exact de G9 montre l'ambiguïté : une vraie marche de niveau et un contexte exogène caché peuvent générer les mêmes observations ; le mécanisme n'est pas identifiable par le seul signal. Ce témoin est analytique, pas une estimation d'efficacité sous occultation réelle.

## 3. C8 – Acquisition complémentaire contre redondance
TRAIN et CAL 256 groupes propres chacun ; HELD 1 024 groupes, 128 par huit environnements. Étude appariée de deux plans de coût 128 mesures (2 flux x 64 points, aucune observation de futur, y compris essais manquants). SIMPLE ne reçoit qu'un canal X sans crédit de coût supplémentaire ; RED X + réplication R ; COMP X + mesure indépendante Q de contexte. La mesure complémentaire est une information physique simulée supplémentaire, pas une transformation du même X. Dans le modèle générateur propre, Y dépend du produit latent S*C ; avec S seul, l'autre facteur est inaccessible. Les groupes de contrôle rare et clean suivent cette loi ; le flip caché inverse la règle cible et bias inverse uniquement capteurs X et R. Les autres stresses sont corruption de Q : amplitude×4, manque de 8 points, horloge décalée de 4, copie affine exacte. La décision se fait avec le préfixe uniquement. La cible n'est jamais l'entrée du classifieur.
| Environnement | Brier RED | Brier COMP | Erreurs COMP |
|---|---:|---:|---:|
| clean | .28281 | .06029 | 7/128 |
| rare | .30781 | .04408 | 5/128 |
| hidden_flip | .26046 | .81152 | 124/128 |
| bias | .28432 | .83209 | 125/128 |
| shift | .29795 | .03086 | 4/128 |
| missing | .27375 | .04063 | 5/128 |
| unaligned | .27453 | .04666 | 5/128 |
| affine | .29945 | .52082 | 67/128 |

Les scores des stresses sont les prédictions brutes, **pas des décisions autorisées**. G6 sur clean : gain .22252 de Brier (IC95 groupé [.18250 ; .26116]), seuil .05, PASS. SIMPLE clean .25579 ; COMP est aussi meilleur que cette base. G7 passe : garde cible-aveugle reconnaît 512/512 stresses déclarés et garde 128/128 clean. La garde est stricte sur support, continuité et copies affines exactes ; elle ne qualifie pas une dimension physique ni une causalité. Le renversement caché et le biais sensoriel de signe sont acceptés, car rien dans leurs entrées ne franchit les seuils déclarés. Le plan complémentaire est efficace sous sa **condition d'instrument valide et mécanisme stable** ; lorsque cette condition casse, l'information complémentaire donne une mauvaise confiance.

## 4. Abstention : le résultat essentiel
Seuils de confiance |p−.5| gelés sur CAL pour couvertures visées .5/.75/.9, même règle appliquée sans réajustement HELD. Le risque est le taux d'erreurs parmi acceptés. La borne oracle après vérité vaut max(0,k−correct_total)/k pour k détenus ; elle est théorique, non un détecteur.
À cible .75 couverture (COMP+garde) :
| Environnement | k/128 (couverture) | Risque retenu | Borne oracle au k observé |
|---|---:|---:|---:|
| clean | 89 (69,53 %) | 4,49 % | 0 |
| rare | 78 (60,94 %) | 0 % | 0 |
| hidden_flip | 88 (68,75 %) | 97,73 % | 95,45 % |
| bias | 99 (77,34 %) | 97,98 % | 96,97 % |
| 4 stresses déclarés | 0/512 | non estimable | non estimable |

Sur le mélange principal préspécifié de quatre environnements (512 groupes), COMP compte 261 erreurs et seulement 251 prédictions correctes. G8 vise couverture ≥75 % et risque ≤10 %. Le seuil gelé garde 354/512 (69,14 %), risque 187/354 = **52,82 %**, borne oracle minimale 103/354 = **29,10 %**. Même en sélectionnant parfaitement les erreurs, à couverture cible 75 % (384/512), il resterait 133 erreurs, soit **34,64 %**. Il est mathématiquement impossible d'obtenir l'objectif avec ces prédictions initiales. À cette couverture effective, le gain recherché exige d'améliorer la prédiction ou d'obtenir une observation indépendante sur le changement de mécanisme, non un score d'abstention plus confiant. Pour les deux autres seuils COMP : couverture .498, risque .510 ; couverture .840, risque .521. RED à seuil CAL .75 couvre .912 mais risque .512 ; SIMPLE .75 couvre .75 et risque .495. Ces couvertures diffèrent, donc ne pas comparer ces trois valeurs comme des duels à couverture exactement égale. Toutes les courbes sont archivées, aucune qualification globale adoptée.
 
La limite de l'oracle explique pourquoi la garde d'observation peut réussir (512/512 refus manifestes) sans résoudre la connaissance insuffisante avant erreur. Le statut NON_ESTIMABLE protège les déclarations hors contrat ; il ne détecte pas une inversion invisible.

## 5. Panel 29 champs : rôle complémentaire non automatique
384 batteries PREHELD (64 TRAIN +64 CAL ×3 flux) et 384 HELD (16 groupes/environnement ×8 ×3), 22 272 enregistrements de champs. Chaque champ conserve statut, unité, support ; les masques et catégories sont séparés, aucune moyenne inter-dimensions. La batterie individuelle d'un canal dont l'horloge régulière est décalée ne suffit pas à qualifier l'alignement entre flux. Le panel est descriptif, y compris prédictions non qualifiées sur stress ; aucun score ne devient verdict d'adoption.
| Plan | Base | +29 |
|---|---:|---:|
| RED | .27437 | .37490 |
| COMP | .28733 | .27758 |
Le +29 est entraîné sur sous-panel TRAIN 64 groupes, la base sur 256 groupes entiers ; cette comparaison n'isole **pas** l'effet propre des champs à taille d'entraînement égale. CAL panel conservée mais aucun seuil propre aux +29 n'est ajusté. Une petite amélioration COMP descriptive ne vaut donc pas preuve de valeur générale de ces champs, et RED se dégrade. Les plans partagent le même nombre d'acquisitions, pas les mêmes représentations ni le même effectif d'entraînement. 

## 6. Témoin structurel, audit, conclusion
G9 : quatre certificats exacts (context nul et marche physique identiques, inversion de vérité sur mêmes X, borne oracle arithmétique, permutation temporelle mêmes marginales mais autocorrélation distincte). La condition d'identifiabilité est prioritaire, non une nouvelle classe de régime.
La réserve est générée après sauvegarde privée pré-gel relue intégralement. Aucun refit après HELD. Les modèles et données synthétiques complets sont fournis. Voir AUDIT.json et REPLAY.md. Ni système biologique, ni observation physique indépendante dans ce banc.
 
**Recommandation :** augmenter la précision des nuls conditionnels et reconnaître séparément mécanisme, contexte, cadence, instrument et observabilité. Conserver C7 comme test conditionnel explicitement nommé et C8 comme garde de support, jamais comme garantie universelle. Une mesure complémentaire indépendante peut rendre une structure identifiée sur un support particulier ; elle n'annule pas tout effet de changement de mécanisme ou biais partagé. Le résultat du flip montre précisément pourquoi aucun réarrangement des 29 champs, ni aucune confiance interne, ne crée l'information absente.

**Précisions sur la portée :** la rédaction pré-gel disait « variance ×2 », alors que le script gelé multiplie l'écart-type des innovations par 2 (variance ×4). Les résultats concernent donc ce changement plus marqué ; aucune correction ou seconde réserve après lecture. Les 96 pas stationnaires initiaux de C7 sont une phase de génération latente non acquise, aucun préfixe mesuré n'est jeté. Les plans C8 sont appariés à partir de trois canaux synthétiques produits ensemble (192 valeurs générées par groupe) ; chaque stratégie ne reçoit et ne comptabilise que deux canaux (128 acquisitions hypothétiques). Il ne s'agit pas d'une expérience instrumentale réelle réalisée sous un budget physique.

**Contrôles finaux :** 12/12 fichiers scientifiques reproduits exactement à l'octet, jobs 2→1. Audit indépendant : 13 440 rangs C7 HELD, 3 072 calibrations C7, 3 072 probabilités C8 et 256 de panel (écart max 3,33×10⁻¹⁶), 2 048 qualifications, 135 records risque/couverture et un duel bootstrap, 22 272 champs. Intégrité du préheld inchangée.
