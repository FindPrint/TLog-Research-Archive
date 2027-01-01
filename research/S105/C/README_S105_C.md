# S105-C — Quelle mesure manque-t-il ? Acquisition finie et nuls conditionnels

**Statut : expérimentation sur catalogue synthétique déclaré, non incorporée au monolithe.**  
V3.4.6, la théorie historique, les 29 estimateurs et la référence 4 ne sont pas modifiés. Cette étude isole une propriété de C7 (validité du nul) et de C8 (identifiabilité et qualification de l'instrument) sans attribuer de signification physique aux codes simulés.

## 1. Protocole et indépendance

Le protocole et le script ont été scellés avant l'exécution réservée (`GEL.sha256`). La graine C8 est 105311 ; la graine C7 est 105321. Aucun ajustement sur les résultats réservés. Aucun recours aux mondes S104 : le nouveau catalogue comprend deux bits cibles, un contexte, une polarité et un gain ; l'expérience C7 utilise désormais trois strates et cinq endpoints avec une allocation 1/2/3. Les décisions sont synthétiques et les critères sont propres à ce protocole. L'audit indépendant vérifie les ensembles de candidats, la programmation dynamique et les probabilités de rang. Deux exécutions complètes produisent le même fichier de résultats à l'octet près.

## 2. C8 : acquisition à coût égal sur un catalogue de 32 hypothèses

État caché $h=(a,b,c,p,g)$, avec $a,b,c\in\{0,1\}$, $p\in\{-1,+1\}$, $g\in\{1,2\}$. La cible est la paire $(a,b)$ (code $2a+b$), les trois autres coordonnées sont des nuisances, **et aucune moyenne inter-ancres n'est calculée**. Sept fonctions d'observation sont entièrement déclarées dans le code `responses`. Une lecture initiale partagée est suivie de deux acquisitions distinctes ; les six choix possibles sont A–F. La lecture est un entier, assorti d'un rayon de résolution déclaré de 1. L'exemple n'est pas un modèle physiologique.

Pour chaque lecture $y$ au canal $j$, l'ensemble admissible évolue par intersection :
$$
S' = \{ h\in S : |y-f_j(h)|\leq 1\}.
$$
La décision exige un unique **état cible**, non une hypothèse nuisance unique. Un ensemble vide vaut incohérence du contrat ; un ensemble avec plusieurs cibles vaut abstention. Ni l'un ni l'autre n'est transformé en régime.

Cinq stratégies comparées sur les mêmes mondes au sein de chaque bras :

- **Fixe** : paire déterminée avant les tirages par minimisation du pire nombre de cibles restantes, puis de sa moyenne sur les branches ; aucune adaptation aux résultats réservés.
- **Aléatoire** : paire parmi 15, choisie sans tenir compte du signal.
- **Contexte simple** : lecture de contexte D si celui-ci n'est pas déclaré, puis A/B si le contexte devient unique, sinon F. Si déclaré : A/B puis F.
- **Gloutonne** : optimisation à un pas, répétée.
- **Minimax deux pas** : optimisation globale de l'ambiguïté cible maximale accessible avec deux acquisitions ; règle fixe de départage sur scores moyens de branches (pas une probabilité posteriori).

Avec $T(S)=\{2a+b:h\in S\}$ et $\mathcal Y_j(S)$ les réponses admissibles, la récurrence minimax est :
$$
V_0(S)=|T(S)|,\qquad
V_q(S,J)=\min_{j\in J}\max_{y\in\mathcal Y_j(S)} V_{q-1}(S'_{j,y},J\setminus\{j\}).
$$
Cette garantie est une optimisation de cardinalité au pire cas dans le **catalogue et le support déclarés**. Elle ne garantit pas une meilleure exactitude moyenne qu'un autre objectif, ne détecte pas forcément un biais caché et ne constitue pas une borne universelle hors catalogue.

### Résultats réservés

14 400 mondes (2 400 par bras), 72 000 décisions comparées. En régime nominal dur, les erreurs de chaque lecture sont uniformément dans {-1,0,+1} ; toutes les stratégies conservent exactement la vraie hypothèse.

| Contexte inconnu, bruit borné | Décisions uniques correctes / 2 400 | Erreurs uniques | Abstentions ambiguës |
|---|---:|---:|---:|
| Fixe D/F | 1 395 (58,13 %) | 0 | 1 005 |
| Aléatoire | 965 (40,21 %) | 0 | 1 435 |
| Contexte simple | 621 (25,88 %) | 0 | 1 779 |
| Gloutonne | 1 680 (70,00 %) | 0 | 720 |
| Minimax deux pas | 1 621 (67,54 %) | 0 | 779 |

Le minimax améliore la règle fixe de 9,42 points, mais perd 2,46 points face au glouton : le critère réservé exigeant un gain de 2 points sur celui-ci échoue. Avec contexte correctement déclaré, le minimax obtient 2 187/2 400 (91,13 %) et le fixe/glouton 2 136/2 400 (89,00 %). L'exactitude moyenne n'est donc pas l'objectif théorique du minimax. Un contexte déclaré est une information supplémentaire de conception, non facturée ici : seules les comparaisons au sein d'un même bras sont à coût identique.

### Limite exacte de l'acquisition

Deux hypothèses distinctes $(0,0,0,-1,1)$ et $(1,1,1,-1,1)$ ont le même triplet de réponses centrales (1,1,-1) pour la lecture initiale et A/B. Les distributions des rapports sont elles aussi égales avec le bruit commun en loi. À probabilités a priori égales, tout classificateur exclusivement fondé sur ces trois lectures a une erreur moyenne minimale de 1/2 ; aucune transformation déterministe de ces lectures ne rétablit l'information manquante. C'est un résultat conditionnel de non-identifiabilité, pas une preuve que les vues C–F échouent aussi.

Le calcul exact des arbres montre que pour la lecture initiale 1, même la meilleure politique à deux pas doit garder jusqu'à **3 cibles** dans certaines branches admissibles. Les lectures initiales extrêmes -3, -2, 4, 5 permettent, chacune, une résolution au pire cas unique. L'audit indépendant en ensembles Python confirme ces valeurs, indépendamment de la représentation par masques du programme principal.

### Résolution probabiliste et contrat faux

Dans le bras probabiliste, chaque lecture potentielle (sept) sort du rayon de 1 avec probabilité .004 ; la borne d'union donne une couverture simultanée d'au moins 97,2 %, y compris pour la sélection adaptative. Ce n'est pas un intervalle conditionnel de confiance d'une décision retenue. Sur 2 400 mondes, 2 345 respectent tous les rayons, 2 374 conservent l'hypothèse vraie et 2 384 conservent la cible avec le minimax (99,33 %). Il rend néanmoins cinq décisions uniques fausses ; la borne probabiliste n'implique pas risque retenu nul.

| Contrat erroné (nouveaux bras distincts) | Minimax correct | Minimax faux exclusif | Risque parmi décisions retenues | Fixe faux exclusif |
|---|---:|---:|---:|---:|
| Contexte imposé opposé | 62 | 941 | 93,82 % | 1 081 |
| Gain instrumental non déclaré (3) après lecture initiale | 1 038 | 161 | 13,43 % | 0 |
| Biais caché +3 sur A, −3 sur B | 848 | 311 | 26,83 % | 0 |

Dans ces perturbations spécifiques, la paire fixe D/F échappe au changement de gain et au biais A/B par construction, sans que cela en fasse une stratégie universelle. Le contexte incorrect détruit la couverture pour toutes les méthodes ; déclarer ce contexte inconnu plutôt qu'imposer sa valeur conserve le vrai contexte lorsqu'il est dans le catalogue et le bruit est borné. La couverture simultanée nominale devient sans objet dès que le vrai modèle, la réponse ou la résolution sortent de la famille déclarée.

**Portes C8 : 3/5 réussies.** Inclusion vraie nominale, gain contre fixe et couverture probabiliste réussissent ; gain contre glouton et absence de décisions fausses sous erreurs cachées échouent. Pas de promotion générale.

## 3. C7 : contrôle du nul selon le mécanisme d'assignation

Trois strates de cinq unités. Exactement 1, 2 et 3 traitements, soit 500 assignations. Le comparateur non conditionné considère 5 005 assignations à six traitements et quinze unités. Cinq endpoints corrélés par facteur intra-strate et moyenne stratum-spécifique. La statistique est l'écart de moyennes, centré et divisé par son écart-type sur le support d'assignations, puis pris en valeur absolue. Centrage indispensable ici parce que le plan fixe une proportion différente selon strate. Le maximum sur les cinq endpoints est calculé **pour chaque assignation**. Une p-valeur est la fraction de maxima au moins aussi extrêmes (égalité incluse, avec tolérance numérique conservatrice 1e−12).

Le test est exact (en loi) sous un nul aigu global où tous les résultats potentiels sont égaux pour chaque calendrier d'assignations, et l'assignation conditionnelle est uniforme sur les 500 possibilités. Le rang de la statistique de maximum est alors uniforme au plus, avec égalités conservatrices ; le niveau ne dépasse pas floor(0,05×500)/500=0,05. Ce résultat ne valide pas un nul appris, une stationnarité ou une causalité déduite d'une série non expérimentale.

| 400 mondes par bras | Conditionné maxT, rejet d'au moins un vrai nul | Non conditionné, maxT | Conditionné sans correction |
|---|---:|---:|---:|
| Nul aigu global / uniforme | 21/400 (5,25 %) | 10/400 (2,50 %) | 68/400 (17,00 %) |
| Nul aigu global / sélection non uniforme cachée | 103/400 (25,75 %) | 96/400 (24,00 %) | 224/400 (56,00 %) |
| Deux endpoints nuls aigus, trois effets additifs / uniforme | 8/400 (2,00 %) | 4/400 (1,00 %) | 30/400 (7,50 %) |

IC95 Wilson descriptifs du maxT conditionné : 3,46–7,89 % (nominal global), 21,71–30,27 % (sélection cachée), 1,02–3,90 % (nuls partiels). L'échantillon nominal a un taux ponctuel supérieur à 5 %, compatible avec la borne de taille exacte ; ce n'est pas une preuve empirique que le taux inconnu est inférieur à 5 %. La porte empirique préspecifiée est 7,5 %. Le comparateur non conditionné est conservateur sur ce banc nominal, bien qu'il utilise un support incorrect ; il n'est pas automatiquement anticonservateur dans chaque expérience.

**Vérification exacte :** taille maximale calculée sur les 500 assignations de chacun des 400 calendriers nominaux = 5 %. Pour 400 calendriers supplémentaires avec deux endpoints nuls aigus, le test de maximum des deux endpoints nuls a également une taille maximale de 5 %. Lorsque les endpoints nuls sont des nuls *aigus individuels* (leurs calendriers de résultats sont fixes pour toute assignation), le maxT de l'ensemble des endpoints domine, point par point et pour les mêmes statistiques, le maxT du sous-ensemble des endpoints nuls ; donc le risque de rejet d'au moins un vrai nul ne dépasse pas celui de ce sous-ensemble. Cette propriété ne vaut pas automatiquement pour tout nul composé, toute statistique où le traitement des endpoints est joint/adaptatif, ni pour des hypothèses de distribution inconnues. Elle ne démontre donc pas un contrôle fort général de l'outil.

Dans le bras partiel, le rejet de chacun des trois faux nuls intervient respectivement 78, 114 et 175 fois sur 400. Une détection faible ne prouve pas l'absence d'effet.

**Portes C7 : 3/3 quantitatives réussies** et contre-exemple caché conservé. La validité est strictement conditionnée à l'assignation connue ; pas d'adoption automatique comme nul des 29 estimateurs.

## 4. Audit indépendant

`audit.py` reconstruit les codes synthétiques par une expression distincte, les ensembles par énumération (sans bitmask), l'arbre minimax par récurrence exhaustive, et les rangs exacts avec carrés de scores rationnels sur huit calendriers entiers. Il vérifie notamment 51 840 chemins admissibles conservant le vrai modèle, 28 476 ensembles terminaux, 20 000 p-valeurs ajustées exactes et 8 000 comparaisons de dominance. Total : **108 595 assertions réussies**. Les deux exécutions complètes ont produit le même SHA-256 du JSON :
`1855d2c0ab32dff172b4d0761b74074bcce44b0bee9642538a3a00fe7dd3ec4f`.

## 5. Rejouer

Python 3 et NumPy (voir `environment.txt`). Aucune donnée individuelle ou externe, aucun moteur supplémentaire. Le ZIP contient le protocole, le script, la sortie et l'audit.

```sh
sha256sum -c SHA256SUMS.txt
sha256sum -c GEL.sha256
sha256sum -c AUDIT_GEL.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --output replay_check.json
cmp result.json replay_check.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit.py
```

**Conclusion :** une acquisition adaptative peut améliorer le coût de résolution sous certaines hypothèses ; elle n'est pas supérieure par définition et n'est pas une garantie contre une instrumentation fausse. La règle de C8 doit expliciter ce qu'elle distingue, ce qu'elle ne peut pas distinguer et les conditions de son support. La règle de C7 doit exposer l'assignation ou l'échangeabilité, et l'étendue exacte du contrôle de multiplicité. Rien ne justifie une loi universelle de régime ou une nouvelle version du monolithe.
