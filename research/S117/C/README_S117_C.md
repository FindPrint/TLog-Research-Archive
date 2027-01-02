# S117-C — C8, C9, C10 : identifiabilité, métrologie et acquisition conditionnelle

## Verdict

Une séparation **fonctionnelle** de ces trois rôles est utile et testable, mais ils ne sont ni orthogonaux ni trois nouveaux régimes physiques. C8 pose la question à identifier ; C9 qualifie notre modèle d'observation en utilisant une information métrologique indépendante ; C10 choisit et qualifie une mesure supplémentaire compte tenu d'un coût déclaré. Une calibration ou une acquisition ne modifie pas automatiquement le système. Elles modifient les hypothèses compatibles avec ce qui a été observé.

**Ne pas intégrer comme classificateur universel.** Le résultat exact s'applique exclusivement à un catalogue fini déclaré, à des intervalles d'erreur garantis et à l'instrument décrit. La stratégie minimax d'acquisition n'a pas d'avantage général démontré ; l'approche Monte Carlo approximative ne certifie pas l'identification exacte. Le monolithe et la théorie restent inchangés.

## Banc et protocole

Protocole gelé avant exécution : SHA-256 `226d4aa6baa3349b4ca5d5eaea33fe79b801068037157e1ba8da2659906f00ca`. Aucun seuil ajusté après lecture. Le catalogue comporte 108 mondes (deux propriétés latentes, deux offsets instrumentaux, un contexte) :

- propriété grossière p dans {-1,0,1}, détail supplémentaire q dans {-1,1} ;
- offsets instrumentaux b,h dans {-1,0,1} ;
- orientation du contexte c dans {-1,1}.

Deux questions imbriquées sont distinguées : p, puis (p,q). Les variables ne sont pas des estimations de dimension ni des classes biologiques ou physiques. La mesure initiale est y0=p+cq+b+e0. Quatre acquisitions supplémentaires sont comparées, une mesure chacune, même support de bruit et même coût abstrait.

| Acquisition | Observable hors bruit |
|---|---|
| Répétition R | p+cq+b |
| Orientation opposée O | p−cq+b |
| Complément Q | q+h |
| Mélange M | p+hq |

Le bruit de chaque mesure est entier entre -1 et +1. C9 est absent, exact, borné avec un diagnostic indépendant de b, ou secrètement biaisé ; le contexte est déclaré, inconnu, ou secrètement inversé. Deux réserves détournent les hypothèses : la propriété nouvelle p=2 est hors catalogue, ou les opérateurs Q et M changent sans déclaration (+2 et -2). Huit réalisations de bruit par monde, appariées entre scénarios : 7 200 cas, dont 4 320 nominaux. Les bruits répétés ne deviennent pas des mondes indépendants et aucun intervalle statistique ne prétend généraliser au-delà du catalogue.

C8 calcule directement l'ensemble des mondes compatibles avec toutes les observations et les bornes déclarées : pour chaque opérateur O_i, la condition est |O_i(w)−y_i| ≤ ε_i, plus compatibilité avec la calibration et le contexte. L'identifiabilité dépend de la question : l'image de cet ensemble par p ou (p,q) doit être un singleton non vide. Un ensemble vide indique une incompatibilité avec le modèle déclaré, **pas nécessairement** un nouveau mécanisme ; un ensemble multiple impose l'abstention pour la question examinée.

C10 sélectionne une acquisition minimisant le plus grand ensemble cible détaillé restant possible, puis le grossier en départage. En cas d'égalité, R/O/Q/M est l'ordre préfixé. Le coût identique n'est compté que si le premier ensemble est non vide. Les quatre méthodes fixes et la stratégie active reçoivent les mêmes bruits.

## Résultats exacts : rôles distincts, conditionnels et dépendants

Sur chacun des 5 scénarios nominaux, les 864 vérités appartiennent aux ensembles exacts, avant et après **toutes** les acquisitions : 4 320/4 320 dans chaque comparaison. Il s'agit d'un contrôle des hypothèses, non d'une validation empirique d'un système.

| Contexte et calibration | Identifications détaillées correctes sans acquisition | R | O | Q | M | Active |
|---|---:|---:|---:|---:|---:|---:|
| Déclaré, exact | 96 | 219 | **301** | 132 | 142 | 295 |
| Déclaré, borné | 49 | 110 | **155** | 67 | 84 | **155** |
| Déclaré, manquante | 30 | 55 | **89** | 40 | 52 | 80 |
| Inconnu, exact | 0 | 0 | 0 | **29** | 0 | 0 |
| Inconnu, manquante | 0 | 0 | 0 | **10** | 0 | 0 |

Dénominateur : 864 cas par ligne. Toutes les méthodes coûtent une mesure additionnelle sur chacun de ces cas nominaux. Avec calibration exacte et contexte déclaré, le nombre moyen de cibles détaillées compatibles passe de 3,248 à 1,755 avec politique active et 1,748 avec O fixe. La minimisation du pire cas n'est donc pas la maximisation du nombre de décisions correctes. En contexte et calibration inconnus, la politique minimax choisit systématiquement R car les objectifs du pire cas sont trop peu discriminants et le départage est préfixé ; Q obtient 10 décisions utiles mais R aucune. C10 doit exposer l'objectif, les égalités et le support.

### C9 : effet propre de la calibration, mais pas identification garantie

À contexte connu, ajouter la calibration exacte réduit strictement l'ensemble cible détaillé dans 647/864 cas et permet 66 identifications correctes nouvelles **sans aucune mesure dynamique supplémentaire**. La calibration bornée produit respectivement 300/864 et 19/864. À contexte inconnu, la calibration exacte réduit 178/864 ensembles, mais ne produit aucune identification détaillée à elle seule. Déclarer le contexte correctement (à calibration exacte) réduit 864/864 ensembles et permet 96 nouvelles identifications détaillées.

C10 peut aussi réduire l'ambiguïté en l'absence de C9 : lorsque contexte et calibration sont tous deux inconnus, une mesure supplémentaire sélectionnée par la politique active réduit l'ensemble cible dans 76/864 cas, mais ne résout aucun détail de façon unique. Ce n'est pas de la calibration déguisée ; c'est l'ajout d'une observation à l'ensemble inverse de C8. Les effets de C9 et C10 doivent rester traçables.

### C8 : la granularité de la question compte

Avec calibration exacte et contexte inconnu après acquisition active, 263/864 cas identifient p sans identifier (p,q). Même avec calibration et contexte inconnus, 55/864 cas donnent p unique et détail ambigu. Imposer une étiquette détaillée unique détruirait cette distinction.

Deux témoins exacts sont construits par énumération :

1. Mondes A=(-1,-1,-1,-1,-1) et B=(+1,+1,-1,-1,-1) dans l'ordre (p,q,b,h,c). Ils ont tous deux y0=-1 sans bruit, même calibration b=-1 et même contexte c=-1. La mesure répétée R est identique et sa distribution est donc identique. Un instrument parfaitement calibré ne lève pas cette alias.
2. A=(-1,-1,-1,-1,-1) et B=(-1,+1,-1,-1,-1) partagent une réalisation possible de **toutes** les observations (-2,-2,-2,-1,-1) (baseline, R, O, Q, M), avec même calibration et contexte ; chaque bruit requis reste dans [-1,1]. Aucune décision déterministe certifiée sur q à partir de cette réalisation ne peut distinguer ces deux possibilités. Cela reste vrai si l'on connaît parfaitement b et c. C'est la limite intrinsèque de résolution de cette observation finie, pas un défaut de vitesse du calcul inverse.

## Garde C8/C9/C10 sous hypothèses incorrectes

| Scénario caché | Nombre de cas | Singleton détaillé erroné après politique active | Vérité détaillée encore compatible | Modèle incompatible (ensemble vide) |
|---|---:|---:|---:|---:|
| Calibration décalée +1, présentée exacte | 864 | 125 | 242 | 371 |
| Contexte inversé, présenté exact | 864 | 295 | 97 | 0 |
| Mécanisme p=2 hors catalogue | 288 | 106 | 0 | 123 |

La fausse calibration ou le mauvais contexte rendent impossible le **vrai monde complet** dans tous ces cas, mais un mauvais monde peut encore correspondre au bon tuple p,q. Notamment, un contexte erroné n'entraîne aucun ensemble vide après acquisition active : un contrôle par résidu seul ne suffit pas. Dans le transfert instrumental caché de Q et M, les deux capteurs affectés donnent 60 et 78 singletons détaillés faux (sur 864), respectivement. La politique active évite ces capteurs dans ce banc par le score et son départage, pas par une détection démontrée du changement d'instrument. O, R sont les seuls capteurs qu'elle choisit dans ce benchmark. Ne pas conclure que l'adaptation C10 détecte les transferts.

Sans certification du catalogue, l'ensemble exact peut produire une réponse certaine mais fausse : un mécanisme hors catalogue donne encore des aliases avec le catalogue. Une hypothèse non modélisée ne peut pas être éliminée logiquement en examinant uniquement les hypothèses modélisées.

## Approximations Monte Carlo à niveaux emboîtés

Le même ensemble inverse final est approché par un échantillon uniforme sans remise de 8, 32, puis 108 mondes. Les tirages sont emboîtés pour chaque cas : ce sont trois niveaux de résolution du calcul, **pas** un estimateur MLMC sans biais ni des intervalles de confiance physiques. Les erreurs sont évaluées par l'énumération exhaustive. Le monolithe ne doit pas traiter une absence d'échantillon compatible comme une preuve d'incompatibilité.

Sur les cinq scénarios nominaux (4 320 cas) :

| Budget MC | Vérité détaillée dans échantillon compatible | Singletons faux par rapport à l'ensemble exact (fausse certitude) | Singletons erronés dans le jouet | Fausse incompatibilité |
|---|---:|---:|---:|---:|
| 8/108 | 1 279 | 1 311 | 790 | 1 754 |
| 32/108 | 3 215 | 766 | 390 | 350 |
| 108/108 | 4 320 | 0 | 0 | 0 |

Les catégories de fausses certitudes et décisions erronées peuvent se chevaucher, donc elles ne doivent pas être additionnées. Une règle conservatrice, gardant toutes les cibles du catalogue lorsque la recherche est incomplète, conserve les 4 320 vérités nominales à tous les niveaux mais ne certifie **aucune** unicité avant la couverture totale. Au niveau exhaustif elle certifie 530 tuples corrects après politique active. Cette règle est simple ; des majorants certifiés sur les états non explorés pourraient réduire l'abstention sans comparer arbitrairement les graines ou seuils. Aucune extrapolation hors catalogue n'est garantie.

## Recommandation pour l'architecture

- **C8 : identifiabilité de la question et observabilité.** Conserver un ensemble compatible ou un certificat conditionnel, distinguer assemblage grossier/détaillé, résultat vide, ambiguïté et résolution. Avertir explicitement CATALOGUE_NON_CERTIFIE.
- **C9 : métrologie et calibration.** Autoriser seulement une mesure ou une borne indépendante attestée, exposer validité temporelle/spatiale, variables instrumentales, incertitudes et statut du contexte. Ne pas créer un nouveau scalaire par défaut ou étalonner avec la cible elle-même.
- **C10 : acquisition et transférabilité.** Décrire chaque opération, son coût, les ensembles possibles après observation, l'objectif de sélection et les égalités. En cas de transfert non qualifié, garder l'ancien modèle distinct, ne pas le réutiliser silencieusement.
- C8, C9 et C10 sont **interdépendants** : C9 et C10 raffinent l'ensemble d'information de C8. Ils ne sont pas des axes statistiques nécessairement indépendants. La procédure universelle peut préserver ces contrats, mais leur capacité d'identification demeure conditionnée par l'expérience. C1–C6 et les 29 estimateurs sont inchangés ; C7 conserve le rôle des nuls. Aucun rang de classe imposé, aucune référence 4, aucune validation biologique ou physique.

## Vérifications et reproduction

Le script `benchmark.py` donne exactement le même JSON sur deux exécutions. `audit.py`, indépendant du moteur de calcul et sans réutiliser ses caches, reconstruit les 7 200 cas, les inversions et contrôles des 4 acquisitions, la stratégie minimax et le MC à trois niveaux. Les 1 200 assertions sur les comptages et témoins sont réussies. NumPy assure les graines reproductibles et le tableau numérique ; aucun modèle appris.

```sh
python benchmark.py --protocol protocol.json --out replay.json
cmp results.json replay.json
python audit.py protocol.json results.json --out audit.replay.json
cmp audit.json audit.replay.json
sha256sum -c SHA256SUMS
```

Les tirages détaillés sont reproductibles par l'option `--private` ; ils sont synthétiques, pas des données humaines ou des mesures privées.
