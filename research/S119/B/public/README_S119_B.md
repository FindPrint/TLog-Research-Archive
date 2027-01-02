# S119-B — Réseau des 29 estimateurs : dépendance algébrique, complémentarité et cascade

Ce banc est synthétique. Il caractérise des relations observées entre mesures, des délais déclarés et des mécanismes alternatifs sous intervention ; aucune causalité physique réelle n'est certifiée. Les 29 estimateurs historiques sont toujours conservés ; il ne s'agit pas d'en créer de nouveaux. La candidate V3.6.0 R2 est utilisée intacte (identifiant SHA256 dans le JSON).

## Contrat et témoins

32 groupes indépendants (16 DEV, 16 HELD), signal de 384 acquisitions, deux flux X et Y, contrôle indépendant Z prenant deux signes. Les changements se produisent dans un générateur AR(1), avec changement de corrélation et d'amplitude du conducteur à t=192. L'autre flux répond avec un délai de 48 échantillons, un couplage de signe variable via Z et du bruit. Les mondes D et R ont une direction physique opposée. H et I ont les mêmes observations que D mais proviennent respectivement d'une cause cachée (copie du conducteur latent) ou d'un effet de capteur pur. N est une paire stationnaire indépendante. L'écriture du protocole mentionne une coquille « V=X? » : il n'existe pas de flux V supplémentaire ; le script définit explicitement les deux flux et le bruit de réponse. Cette précision n'affecte aucun calcul ni le protocole gelé.

Les comparaisons se font à 48, 96 et 192 observations de part et d'autre de t=192, et sur huit blocs de 48 pour la première traverse descriptive de chaque champ. Les flux sont ordonnés temporellement, avec cadence déclarée. Nous n'interprétons pas une juxtaposition de mesures transversales comme une série temporelle. Les effets et les cibles sont connus par construction, non injectés dans les caractéristiques. Les retards testés sont fixés à 0,16,32,48,64 ; aucune valeur future ne sert à estimer une relation orientée. La analyse de l'effet conditionnel dispose du contrôle Z, mais ne prétend pas rendre identifiable un mécanisme caché à elle seule.

Les quatre familles C2/C3/C5/C6 sont testées dans tous leurs sous-ensembles non vides et chaque estimateur individuellement, avec valeurs pré/post/delta par flux et multi-échelle. Le BASE inclut les pentes conditionnelles, la dispersion/lag1/amplitude, les retards déclarés et l'orientation inverse. La variante retenue est sélectionnée sur quatre groupes CAL dans DEV, réapprise sur les 16 groupes DEV complets et évaluée sur les 16 groupes HELD, jamais sélectionnée sur HELD. La variante DEPENDENCY_PRUNED ne retire que des valeurs algébriquement redondantes dont les identités sont effectivement vérifiées ; leurs masques d'admissibilité sont conservés. Elle ne supprime pas un champ au motif qu'il partage une famille ou une source de calcul.


## Résultats — contrat de dépendance et réponses opposées

160 mondes, 4 480 demandes sémantiques de batteries de 29 champs (129 920 slots), 1 536 batteries distinctes effectivement calculées par cache d'entrées exactement identiques. Les 64 comparaisons D/H et D/I vérifient l'identité des profils observés sur toutes les échelles, tous les champs et blocs. Les 32 témoins d'intervention appariée vérifient la réponse de la structure déclarée.

Les identités déjà décrites dans le registre historique F3 et la loupe S46 sont vérifiées indépendamment sur les batteries nouvelles :

| Relation | Disponibilité conjointe et conformité | Résidu absolu maximal |
|---|---:|---:|
| Hurst = 2 − DFA_Dim | 1 536/1 536 | 0 |
| SpectralDimensionBruteInfo = (5 − SpectralBeta)/2 | 1 536/1 536 | 0 |
| SpectralDimension = SpectralDimensionBruteInfo (si qualifiée) | 85/85, 1 451 non conjointement disponibles | 0 |

Une disponibilité conditionnelle n'est pas une nouvelle dimension ; le masque de qualification peut toutefois être informatif. HurstRS_Raw reste distinct : il ne bénéficie pas de la même identité vérifiée. Le registre et la loupe existent déjà ; le test porte sur leur validité numérique sur ces groupes et leur valeur en prédiction, pas sur une nouvelle fonctionnalité.

Nous comptons ensuite les paires de champs simultanément au-delà de leur seuil individuel DEV-NULL dans chaque fenêtre et flux. L'opposition de signe entre une paire dérivée et sa source, lorsque l'identité est vérifiée, est mécaniquement compatible avec celle-ci. D'autres paires peuvent partager un fit, une entrée ou un bruit commun ; ne pas qualifier les autres oppositions d'indépendantes sur cette seule base.

| Monde | Paires co-traversées | Oppositions | Liées aux identités vérifiées | Non expliquées par ces seules identités |
|---|---:|---:|---:|---:|
| D | 3261 | 1494 | 80 | 1414 |
| R | 3313 | 1554 | 70 | 1484 |
| H | 3261 | 1494 | 80 | 1414 |
| I | 3261 | 1494 | 80 | 1414 |
| N | 272 | 136 | 13 | 123 |


Dans D, 80 des 1 494 oppositions (5,35 %) sont directement reliées aux identités algébriques examinées. Le reste mérite étude, mais n'est pas démontré complémentaire ou causal. H/I ont exactement les mêmes oppositions que D ; et le nul stationnaire N présente 136 oppositions. Le seuil individuel descriptif n'est pas une porte opérationnelle de réseau avec correction de multiplicité.

## Retard conditionnel et cascade

Sur HELD, les 16/16 groupes D et 16/16 groupes R localisent le retard observable véritable de 48 et sa direction observable. Les deux autres mécanismes H/I reproduisent ces mêmes scores, même quand le modèle latent ne possède aucun effet physique direct de X sur Y. Chez D, la pente médiane conditionnelle via XZ est 0,9055, avec pentes opposées −0,9069 et +0,8953 par contexte ; l'agrégation sans contexte ne donne que 0,0303, et permuter Z donne 0,0474. Dans le nul, conditionner sur un collisionneur produit une pente médiane −0,5040 contre −0,0057 sans conditionnement. La causalité doit donc être une question distincte, soumise à des hypothèses et, si possible, une perturbation qualifiée. Le témoin de do(X) et l'action de capteur sont définis au niveau du générateur, et leurs résultats ne peuvent être appliqués automatiquement à des données observationnelles.

Pour une cascade, chaque champ est comparé au dernier bloc pré-changement, puis on repère son premier dépassement au-delà du seuil DEV-NULL sur les quatre blocs suivants. Une seule première traverse sur un seul canal est insuffisante pour obtenir un délai orienté entre X et Y.

| Monde | Paires de mêmes champs avec deux traversées / 464 | X avant Y | Y avant X | Égalité | Lag +1 bloc | Lag −1 bloc |
|---|---:|---:|---:|---:|---:|---:|
| D | 49 | 22 | 14 | 13 | 9 | 5 |
| H | 49 | 22 | 14 | 13 | 9 | 5 |
| I | 49 | 22 | 14 | 13 | 9 | 5 |
| N | 13 | 9 | 1 | 3 | 2 | 1 |
| R | 49 | 18 | 16 | 15 | 8 | 7 |


D : 49/464 paires complètes, seulement neuf au véritable retard +48 et cinq au retard inversé −48. R : sept au véritable retard −48 et huit au mauvais signe +48. H et I dupliquent D, et N produit des faux retards descriptifs. Un graphe global de premières traversées ne suffit donc pas à reconstruire un ordre causal. Les 29×29 arêtes orientées possibles entre champs X et Y sont rassemblées en comptages descriptifs, sans pondération d'importance, confirmation ou test de causalité. Le JSON conserve les comptages par monde, échelle et flux ; aucune chaîne obligatoire n'est imposée.

## Valeur prédictive conditionnelle et réduction des dépendances

Brier sur HELD, plus bas est meilleur. Les variantes sont sélectionnées CAL uniquement ; BASE et BASE+29 et DEPENDENCY_PRUNED sont toujours comparés sur HELD avec le candidat CAL. Les nombres de la réserve sont conservés sans sélection ultérieure.

| Cible | Modèle | BASE | BASE+29 | Dependency-pruned | Sélection DEV : Brier HELD |
|---|---|---:|---:|---:|---:|
| OBS_XY | ET | 0.000091 | 0.000349 | 0.000268 | C3 : 0.000123 |
| OBS_XY | LR | 0.008925 | 0.003506 | 0.003572 | C2+C6 : 0.002314 |
| OBS_YX | ET | 0.000518 | 0.000378 | 0.000611 | C2+C3 : 0.000353 |
| OBS_YX | LR | 0.001862 | 0.000361 | 0.000354 | C2+C5+C6 : 0.000347 |
| PHYS_XY | ET | 0.133343 | 0.133372 | 0.133363 | C3 : 0.133347 |
| PHYS_XY | LR | 0.138680 | 0.143626 | 0.142471 | C5+C6 : 0.141919 |
| PHYS_YX | ET | 0.000518 | 0.000378 | 0.000611 | C2+C3 : 0.000353 |
| PHYS_YX | LR | 0.001862 | 0.000361 | 0.000354 | C2+C5+C6 : 0.000347 |


Le champ dérivé n'apporte pas une information conditionnelle indépendante de son parent si la relation est exacte : il peut néanmoins modifier la géométrie de régularisation d'un prédicteur fini. La différence entre +29 et une représentation sans ces valeurs redondantes, tout en gardant les masques, ne fournit ici aucune supériorité prédictive stable. Pour la cible X→Y physique, D/H/I ont trois observations identiques mais une seule positive. Le Brier minimal sur ce triplet, pondéré parmi les cinq mondes, est (2/3)/5 = 2/15 ≈0,13333. ET BASE atteint pratiquement cette limite (0,13334), tandis que l'orientation observable est très bien prédite. Y→X physique/observable sont identiques par construction pour R seul : ne pas convertir ces bonnes performances en résultat causal générale, car le catalogue n'inclut pas une copie instrumentale du mécanisme inverse R.

La combinaison de mesures peut améliorer certains prédicteurs, mais la vraie information supplémentaire exige une acquisition qui rompe les alias. La prochaine étape utile serait une intervention instrumentale calibrée ou un témoin indépendant du conducteur/retour, avec coût et support déclarés. La dépendance algébrique peut être qualifiée pour améliorer l'audit, pas pour supprimer automatiquement les 29 entrées ou les fusionner en une moyenne.

## Reproduction

Le script prend la candidate R2 et le helper S116-D gelés, empreintes exactes dans le JSON :

```sh
python run.py --core TLog_V3_6_0_Universel_Candidate.py --s116-code /chemin/S116/D/run.py --output replay.json
cmp result.json replay.json
```

Aucune donnée tierce, aucun changement des monolithes, aucun verdict causal réel ni validation de la référence 4.

Deux exécutions intégrales indépendantes ont produit les mêmes octets : agrégats JSON et dérivés privés comparés sans écart. Le cache des batteries est reconstruit dans chaque exécution.
