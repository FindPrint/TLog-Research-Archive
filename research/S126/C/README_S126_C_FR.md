# S126-C — Monte-Carlo causal conditionnel : choisir une acquisition ne prouve pas la causalité

**Conclusion : ni le Monte-Carlo ni les 29 estimateurs ne remplacent une intervention réellement qualifiée.** Dans un catalogue fini et déclaré, une réponse conjointe entrée–sortie permet d'identifier des directions que l'observation ne distingue pas. Mais une erreur de déclaration peut produire une fausse attribution unique même avec une vérification exacte. Aucun résultat physique universel ni modification V3.6.3.

## 1. Expérience

60 groupes indépendants, dont 24 DEV, 24 HELD et 12 réservés aux stress. 9 mondes par groupe, 540 mondes. Deux trajectoires X et Y, opérateurs sortants absents, instantanés ou retardés d'un tick ; coefficients signés rho, |rho|<1. Les exogènes sont construits pour reproduire une observation commune, avec dépendance entre exogènes autorisée. Cette construction rend l'alias exact mais ne prétend pas établir l'équivalence dans une famille imposant des exogènes indépendants. Les trajectoires simultanées sont bien définies par le produit des couplages inférieur à un en module, les retards ayant une condition initiale. Chaque groupe contient donc neuf hypothèses causales compatibles avec le même flux observé.

Une intervention chirurgicale sur X ou Y fixe toute la trajectoire source à l'observation de base plus une perturbation δ randomisée indépendamment du fond. Les différences réponse−contrôle appariées sur la cible sont 0, rho δ(t) ou rho δ(t−1). Il ne s'agit pas d'un vrai contrefactuel mesuré chez un système réel : le témoin apparié est simulé. Le sens de l'intervention, sa cadence et son niveau sont déclarés.

Les quatre acquisitions ont un coût identique (64 couples contrôle/intervention chacune, deux acquisitions distinctes = 128 couples). La cadence est 2 : seuls les temps impairs sont reçus. Une perturbation constante par paire (PAIR) rend δ(t)=δ(t−1) aux temps reçus ; instantané et retard deviennent indistinguables. Une perturbation à chaque tick (VAR) lève cette ambiguïté si les deux régresseurs sont distincts. Les contrastes 24/40/64 conservent des échelles de support différentes, sans prétendre prédire une intervention future. L'exécution coûte le même nombre de couples, mais les coûts de planification, de mise en place et de qualification du repère ne sont pas évalués.

12 960 demandes sémantiques de batteries F3 (V3.6.3), 2 544 calculs réellement uniques et 375 840 slots de champs par déduplication exacte. Chacun des 29 champs de la cible de contrôle et de la réponse est conservé ; les familles C2/C3/C5/C6 et différences signées sont traitées sans moyenne d'ancres.

## 2. Planification d'acquisition : minimax exact, MC et témoins fixes

Les résultats ci-dessous sont ceux du gel primaire. La vérification finale des 6 politiques admissibles utilise toujours le catalogue complet, et non l'échantillon MC. Le Monte-Carlo ne sert ici qu'à approximer le maximum d'ambiguïté d'une action ; aucun poids de vérité physique ni distribution de mécanismes n'est inféré du tirage.

| Politique (2 actions de même coût) | Nominal : uniques corrects /108 | VAR bruité : uniques corrects /108 |
|---|---:|---:|
| Exact minimax sur boîtes | 108 | 12 |
| MC4 | 53 | 22 |
| MC16 | 95 | 20 |
| Fixe PAIR | 12 | 12 |
| Fixe VAR | 108 | 108 |
| Aléatoire | 25 | 27 |

Les 216 états HELD qualifiés sont tous préservés par chacune de ces six politiques : aucune fausse unicité sous les hypothèses et bornes correctes. Aucun état nul vrai n'est exclu par ces méthodes. Les nombres de mondes appariés ne sont pas des groupes indépendants : 12 groupes dans chacun des deux contextes.

**Mécanisme du résultat :** la qualification utilise des ensembles de boîtes d'erreur autour de chaque prédiction. Une réponse observée élimine une hypothèse lorsque sa distance maximale dépasse la borne eps. En nominal, la pire cardinalité d'une acquisition PAIR vaut 6, contre 3 pour VAR. Avec borne VAR=.55 (PAIR=.06), PAIR reste à 6 ; VAR monte à 6 dans 9/12 groupes et à 9 dans 3/12. Le minimax pessimiste choisit donc PAIR souvent, tandis que, pour les 64 réalisations de bruit uniformément tirées, VAR révèle effectivement le tout. Le choix exact optimise la protection contre tous les bruits bornés, pas l'espérance d'efficacité sous la loi particulière simulée. Le fixe VAR gagne ici, et non MC ou adaptatif. La loi du bruit n'est pas qualifiée physiquement, donc ce résultat ne justifie pas une politique universelle.

### Contrôle secondaire, après gel : graine indépendamment du mécanisme latent

Le code primaire utilisait un numéro de monde dans la graine MC/ALÉATOIRE. Ce n'est pas un prédicteur mais c'est un identifiant latent qui ne serait pas disponible en exploitation. Le stress séparé remplace cette graine par une graine commune groupe/politique, indépendante du monde ; premier choix identique pour les neuf contre-factuels. Résultats nominal : MC4 34/108, MC16 90/108, aléatoire 16/108. Résultats VAR bruité : MC4 14/108, MC16 26/108, aléatoire 31/108. Les méthodes déterministes inchangées dominent toujours dans ce banc. Les ensembles exacts et la vérité conservée restent corrects sous les hypothèses. Ce stress exploratoire ne remplace pas les résultats pré-gelés.

## 3. Ce qui empêche la certification universelle

- **Sens caché inversé :** on mesure le maillon inverse en conservant le nom déclaré. Exact et fixe VAR rendent chacun 24/36 fausses unicités (12 sont correctes car les deux maillons coïncident). MC4/16 font moins de fausses unicités en partie parce qu'ils laissent davantage d'ambiguïté, pas parce qu'ils détectent le biais caché. Le stress à graine commune donne 10/36 et 20/36 fausses unicités.
- **Retard2 hors du catalogue :** l'exact laisse 20/36 ensembles vides et 16/36 correctes uniques (états dont aucun vrai maillon n'est retardé). Un ensemble vide réfute l'applicabilité des déclarations/catalogue, pas forcément la possibilité physique.
- **Intervention invalide déclarée :** C8 refuse les 36 mondes, avant attribution. Le fait que les données synthétiques existent ne les rend pas admissibles.
- **Catalogue incomplet :** retirer les retards dans le catalogue puis utiliser les acquisitions VAR exclut silencieusement 60/108 états de chaque contexte (aucun faux unique ici car l'écart est visible). Échantillonner quatre hypothèses pour vérifier au lieu du catalogue complet perd 65/108 et 66/108 vérités respectivement, même en contextes qualifiés. Témoin post-hoc particulièrement éclairant : retirer les retards après une observation PAIR, qui est intrinsèquement aliasée, donne 60/108 fausses unicités dans chaque contexte, soit 120/216. L'ensemble restreint semble cohérent, mais ne contient pas la bonne explication.

Le nul C7 est exclu ici uniquement par une erreur bornée en condition de mesure valide, pas par une p-valeur universelle. C8 refuse une qualification manquante ; il ne peut pas détecter tout biais caché. C9 doit vérifier les bornes, l'axe, les unités et les références indépendamment ; C10 doit choisir l'acquisition susceptible d'aider, dans un budget et un catalogue déclarés. Ces classes restent des rôles candidats et non des mécanismes physiques démontrés.

## 4. Les 29 estimateurs face à la réponse conjointe

Classification exploratoire supervisée du maillon sortant (0/instantané/retard), groupes distincts TRAIN18/CAL6/refit DEV24, puis HELD24. 432 lignes HELD (deux actions VAR par monde, 18 lignes par groupe) sont appariées ; bootstrap groupé. Brier multiclasse = somme des carrés sur trois classes, plus bas meilleur.

| Représentation | LR HELD | ET HELD |
|---|---:|---:|
| DIRECT (réponse conjointe δ/cible) | 0,394283 | 0,000264 |
| OBS29 (contrôle seul) | 0,666667 | 0,666667 |
| RESP29 (contrôle + réponse) | 0,682078 | 0,427151 |
| DIRECT+29 | 0,580553 | 0,000298 |
| DIRECT+29+signes | 0,637842 | 0,000258 |

OBS29 est strictement à la borne équilibrée 2/3 (prédictions identiques des neuf hypothèses dans chaque groupe/action), comme le requiert l'alias observationnel. RESP29 contient une information de réponse pour ET, mais ne représente pas explicitement la relation à δ demandée par l'intervention. DIRECT exploite cette relation et sépare bien les classes avec ET. C'est précisément un choix d'axe/cible/contrôle/flux, pas une supériorité universelle d'une classe d'estimateurs. L'étiquette de contrôle, l'orientation et la qualification de δ sont des hypothèses qui doivent être observées indépendamment. Les résultats de DIRECT et du catalogue ne sont pas des comparateurs d'observation seule.

**0/4 portes primaires franchies.** Les 15 sous-ensembles de familles et les 29 individus furent également mesurés. CAL choisit InformationD1 pour LR (HELD 0,381188) et C2 pour ET (0,000139), gains locaux sans confirmation multiplicité/groupe ni adoption. Les nouvelles signatures ne produisent pas d'avantage conjoint au-delà des relations directes. La causalité ne peut être déduite d'une dimension, des signes ni du simple volume d'échantillonnage.

## 5. Limites et suite

Le signe de rho est positif dans le contexte nominal et négatif dans le contexte à bruit VAR élevé ; ces facteurs ne sont pas croisés. La comparaison des résultats entre contextes ne sépare donc pas les effets du signe et du bruit. Le stress secondaire vérifie néanmoins que refléter simultanément toutes les prédictions et les réponses laisse exactement inchangé l'ensemble compatible (invariance algébrique de l'erreur absolue). Le contraste de politiques à l'intérieur de chaque contexte conserve le coût égal. Une validation suivante devrait croiser indépendamment signe, bruit, amplitude, cadence et retard, puis sur de vraies interventions et des repères indépendants. Le système actuel n'est pas adapté à des causalités non linéaires ou des confusions non déclarées sans étendre le catalogue.

Aucun seuil4, nouvelle classe physique, verdict causal automatique ou adoption MC n'est proposé. Cette campagne montre une différence entre le mécanisme déclaré, l'observation équivalente, l'intervention et la qualification ; elle ne prétend pas résoudre l'identifiabilité hors catalogue.

## 6. Rejeu

Protocole gelé, 427 385 assertions d'audit (120 batteries réellement réexécutées, 3 480 champs), contrôle d'entrée pour constante/trou/série courte. Mesures, modèles et audit rejoués exactement (processus 4→2 pour mesures, 3→2 pour analyse). Les deux stress secondaires sont explicitement séparés du gel.

    python run.py --core /chemin/TLog_V3_6_3_Universel_Candidate.py --output evidence_rejeu.json --workers 2
    cmp evidence.json evidence_rejeu.json
    python analyze.py --evidence evidence_rejeu.json --output results_rejeu.json --workers 2
    cmp results.json results_rejeu.json
    python audit.py --core /chemin/TLog_V3_6_3_Universel_Candidate.py --evidence evidence_rejeu.json --results results_rejeu.json --output audit_rejeu.json
    cmp audit.json audit_rejeu.json
    python describe.py --evidence evidence.json --results results.json --output summary.json
    python stress_policy.py --evidence evidence.json --output stress_policy.json
    python plot.py --summary summary.json --directory .

Données exclusivement synthétiques. Le fichier evidence.json conserve toutes les réponses appariées, 29 champs avec statuts, ensembles et scores de planification. Sa taille est importante, disponible dans le ZIP public. La version privée ajoute le noyau gelé, les journaux et rejeux.
