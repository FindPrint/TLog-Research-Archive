# S72-B — transitions, voies optionnelles et ordre prospectif
**Résultats prospectifs synthétiques, monolithe V3.2.5 inchangé.** Source e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Protocole/code gelés avant TRAIN/CAL, 296 entrées développement et FIT.json SHA 3468889b59781b3f4a36a38eaa45cc2bbc35c5604ce59c0fc96414486d0252d2 scellés avant HELD. Le root a confirmé le checkpoint durable privé (relecture octet à octet, dont les dix partitions du fit), **puis seulement** la réserve HELD a été créée. Aucun nouveau réglage après réserve. Source et données synthétiques, pas expérience physique, aucune causalité attribuée ni réaffectation de classe.

## 1. Cibles et mesures
516 groupes indépendants (162 TRAIN,134 CAL dont 78 contrôles nuls,220 HELD), 608 trajectoires dont 92 groupes à deux branches appariées; 1824 batteries F3 ×29 = 52 896 objets de champ qualifiés. Chaque trajectoire 16 blocs de 32, cutoff256, trois fenêtres passées 64/128/256 et trois fenêtres futures 64/128/256 (les neuf associations, pas seulement les tailles égales). Les noeuds S,K,C,H,D sont des identifiants de scénarios synthétiques; ni H ni D ne sont identiques à un diagnostic de chaos/divergence physique. D demeure distinct, C5-nul est une qualification, jamais un 6e noeud physique.
Mécanismes : constant et dérive d'observation sans transition vraie, voie avant, bypass C, voie inverse (recul autorisé), boucle, sortie K dépendant de provenance, deux familles de paires alias avec contexte masqué ou déclaré. Les capteurs donnent un signal bruité et un tag imparfait (pas l'état oracle). Les cibles viennent uniquement de la trajectoire latente indépendante. On prédit un changement, entrée C/H/D, H ou D atteint sans C, boucle, recul entre rangs S/K/C/H, ordres C→H, C→D et passage K→D sans C. L'ordre et post-K→D sont censurés si les entrées requises n'ont pas lieu. Première destination/absence de transition et délai restreint secondaire (pas de temps infini imputé).

## 2. Le waypoint C après K n'est pas une nécessité générale
Sur 260 trajectoires HELD (220 groupes, dont paires corrélées), oracle du dernier K avant première entrée D future : présence ou absence de C entre K et D. Le dernier K peut être dans le passé observé ou le futur avant D. Si aucun K ou D qualifié, question censurée.

| Horizon futur | K→D sans C | K→C→D | Censuré / indéterminable dans la fenêtre | D sans entrée C future préalable | H sans entrée C future préalable |
|---|---:|---:|---:|---:|---:|
| 64 | 4 | 0 | 256 | 4 | 55 |
| 128 | 10 | 4 | 246 | 14 | 76 |
| 256 | 53 | 14 | 193 | 62 | 86 |

À long horizon, les 53 chemins post-K→D sans C proviennent de BYPASS 13, HIDDEN_ALIAS 20, CONTEXT_ALIAS 20; les 14 via C de FORWARD. Ce comptage est une propriété des chemins **construits**; ils constituent des contre-exemples au postulat d'une voie nécessaire, non des fréquences physiques universelles. La proportion des chemins définis varie énormément avec horizon; 193/260 sont encore censurés pour cette question à long terme. La cible ordre des deux entrées futures C,D (autre définition) est censurée 260/260 aux deux horizons courts et 255/260 au long; C,H censurée 260/255/224. Le code émet donc des warnings de moyenne vide pour ces cellules, sorties nulles conservées, jamais des zéros. Aucune affirmation d'efficacité sur ces rares ordres. Le délai restreint premier changement est censuré 110,86,86 trajectoires, respectivement.

## 3. Comparaison à budget identique
Les modèles reçoivent la même observation par horizon mais représentent différemment les historiques. AXES = résumés simples et présence/dernière étiquette; ORDINAL ajoute rang, variations signées et reculs (D séparé). PAIR code les arêtes dirigées des tags; TRIPLE code les chemins de taille3 et interactions avec contexte déclaré; le mécanisme est une régression sur des caractéristiques non linéaires d'historiques, PAS un graphe causal ni un simulateur exact de dynamique. EMPIRICAL comptes de transition/futur conditionnés au dernier tag, PERSISTENCE aucun changement. 145 variantes par grille dont 143 ajustées (1287 fits multi-sortie), 1305 grilles-modèles en prédiction, 260×18 sorties par modèle-grille. Ridge à df3 par sortie qualifiée, intercept libre. Audit des huit principaux modèles : df entre 2.9999999999958 et 3.0000000000055. Ainsi seule capacité pénalisée approximative égale, pas mêmes espaces fonctionnels. H4 et H5 ont exactement les mêmes 25 numériques après exclusion de trois alias, masques/catégorie séparés, même somme quadratique de pondération numérique 1. H5 fixé selon S71-C; C5 reste témoin, jamais un état latent. Tous les champs individuels/groupes typés ajoutés/retirés, résultat descriptif par axe/grille conservé. 
Brier moyen = moyenne des 11 axes définis, puis trajectoire, branches puis groupe, neuf grilles; les axes redondants pondèrent certaines notions plus d'une fois, scores par axe distincts. La première destination (one-hot, normalisée) et MAE du délai restreint secondaires sont résumés **par trajectoire**; ils ne sont pas les statistiques primaires groupées. Censure des axes binaires exclue de leur score, jamais imputée comme zéro. Les scores Ridge écrêtés ne sont pas des probabilités universellement calibrées.

| Représentation | Brier primaire (plus petit meilleur) |
|---|---:|
| PERSISTENCE | .226145 |
| EMPIRICAL | .145010 |
| AXES | .133631 |
| ORDINAL | .134112 |
| PAIR | .138971 |
| TRIPLE | .144595 |
| TRIPLE + masques/catégorie | .144695 |
| TRIPLE + 29 (numériques dédupliqués) | .144718 |
| H4 avec TRIPLE | .144721 |
| H5 avec TRIPLE | .144716 |

| Duel préfixé | Gain absolu Brier (comparateur − candidat) | IC95 groupe | Holm | Porte |
|---|---:|---|---:|---|
| PAIR vs ORDINAL | −.004859 | [−.005769,−.003977] | 1 | échec |
| TRIPLE vs PAIR | −.005624 | [−.006491,−.004764] | 1 | échec |
| TRIPLE+29 vs TRIPLE_META | −.00002347 | [−.00003588,−.00001039] | 1 | échec |
| H5 vs H4 | +.000004891 | [+.000002164,+.000007638] | .00000136149 | échec |

0/4 portes conjonctives. L'avantage H5 est statistiquement détectable dans ce banc, **négligeable en pratique** relativement au seuil préfixé .005, donc pas adoption. Les p de signe et IC par familles ne constituent pas preuve causale. Les relations de taille2/3 sont plus riches mais à données limitées peuvent dégrader la généralisation; hypothèse de mémoire non démontrée par ces scores. AXES/ORDINAL simples restent meilleurs dans ce duel. Aucune conclusion générale qu'une mémoire d'ordre supérieur soit inutile.

## 4. Contrôles nuls et contexte
Max du score changement sur 9 grilles et branches, calibration inclusive sur 78 groupes CAL des deux nuls, résolution 1/79, alpha .05. Sur HELD, 134 groupes avec changement vrai dans horizon max et 80 groupes nuls des deux familles (40 chacune). Six autres groupes n'ont pas de changement dans cet horizon; on n'a pas amalgamé absence de passage et stationnarité.
| Modèle | FPR constant | FPR dérive sans transition | Pouvoir |
|---|---:|---:|---:|
| Persistance/comptes empiriques | 0/40 | 0/40 | 0/134 |
| AXES | 5/40 | 0/40 | 37/134 |
| ORDINAL | 3/40 | 0/40 | 31/134 |
| PAIR | 2/40 | 0/40 | 36/134 |
| TRIPLE | 1/40 | 0/40 | 26/134 |
| TRIPLE+29/H4/H5 | 1/40 | 0/40 | 38/134 |

Tous critères globaux échouent (puissance ≥.5 et précision FPR). 1/40 a borne Wilson haute .12882 >.10; même les taux ponctuels ≤5% ne certifient pas 5%. Pas de nouveau détecteur. La dérive d'observation dans ce contexte spécifique n'engendre pas d'alerte, ne prouve pas une robustesse universelle.

Dans HIDDEN_ALIAS, les 20 paires HELD ont exactement mêmes observations/tags passés, sorties différentes; **les 145 modèles ×9 grilles ont les prédictions des deux branches exactement identiques** (y compris masques identiques; absences identiques). Sur cible binaire opposée et définie des deux côtés, minimum Brier moyen .25 et exactitude de classification au plus .5, par algèbre. Ce n'est pas la borne sur tous les axes/masques qui peuvent coïncider. Dans CONTEXT_ALIAS, ajouter un bit contexte connu améliore TRIPLE (Brier descriptif .11674 vs .14242 masqué); cette information supplémentaire n'est pas un gain à budget d'information égal et ne prouve pas le mécanisme causal dans des données naturelles. Le contexte masqué ne reçoit pas les interactions du contexte. L'objectif pertinent est d'acquérir l'observation qui distingue les futurs et non de multiplier les contradictions dérivées du même préfixe.

## 5. Intégrité et reproductibilité
Audit indépendant 39 064 assertions, 516 identités disjointes, 27 360 contrôles de cibles à partir des indices de transition (calcul indépendant), 92 alias appariés dans tous splits, 2610 métriques Brier/NLL, 27 modèles-grilles de capacité égale, vérification globale des rangs. Deux rejeux de groupes identiques octet à octet (TRAIN forward0, HELD context19). Rejeux = mêmes graines, pas nouveaux groupes. Fit et partitions reconstruisibles à l'identique.
Reproduction depuis dossier d'étude avec TLOG_SOURCE pointant source exacte et OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, MKL_NUM_THREADS=1. Générer les tuples role/family/group du protocole : python run.py group ROLE FAMILLE GROUPE train/cal/held; python run.py fit avant créer HELD (refuse HELD existant); python run.py evaluate puis python audit.py. Les manifestes et partitions fournissent le fit exact et prédictions; script reconstruct.py recompose les JSON canoniques et vérifie SHA. Comparer chaque manifeste individuel; ne pas présenter ce banc construit comme observation matérielle. Conserver la théorie initiale, tester séparément transitions effectives K→D et K→C→D dans des familles à vérité indépendante et davantage de passages observés, puis comparer la valeur de contexte supplémentaire à budget d'acquisition égal.
