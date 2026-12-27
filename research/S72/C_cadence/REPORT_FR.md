# S72-C — La cadence peut effacer ou inverser une orientation, et une relation à trois variables peut échapper aux paires

## Résultat et périmètre

Campagne synthétique gelée avant DEV et réserve. Monolithe V3.2.5 inchangé, SHA-256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Aucune modification de théorie, aucun nouveau régime ni cause physique identifiée. Le résultat exact est une propriété des lois d'observation : **même dynamique sous-jacente, autre cadence, autre orientation observée ; même distribution par paire, information conditionnelle à trois observations différente.** Aucun des quatre critères de gain opérationnel préfixés ne passe. 

Quantités : 36 DEV et 48 HELD groupes directionnels ; 32 DEV et 40 HELD groupes mémoire ; 156 groupes uniques, 1 116 batteries F3 (29 champs, 25 numériques hors alias dans les bras primaires, catégorie et masques séparés) sur les acquisitions primaires. 12 paires alias à part : 12 batteries d'observables distinctes mais 24 futurs/chemins latent. 1 872 contrôles de support avec vues répétés ; ce ne sont pas 1 872 groupes indépendants. 33 cellules de scores, 1 518 contrôles T_log à d fixé et 36 cellules descriptives cadence/phase/budget/famille (dont des doublons annoncés à s3). Aucune information future en entrée des modèles de mémoire.

## 1. Contre-exemple analytique d'orientation

Les trois matrices stochastiques ont la distribution stationnaire uniforme. P+ et sa transposée P− sont des réverses temporels ; P0 est la matrice uniforme IID. En numérateurs entiers :

```text
P+ = [2 3 1; 1 2 3; 3 1 2] / 6
P− = [2 1 3; 3 2 1; 1 3 2] / 6
P±² = [10 13 13; 13 10 13; 13 13 10] / 36
P+³ = [72 69 75; 75 72 69; 69 75 72] / 216
P−³ = (P+³)^T
```

Pour le flux orienté J=P(transition +1)−P(transition −1) dans la convention cyclique, la valeur P+ est +1/3 à Δ, **0 à 2Δ**, −1/36 à 3Δ. P− a les signes opposés. Le phénomène vient de la puissance de la matrice, pas d'une inversion de la dynamique latente. A 2Δ, P+² et P−² sont exactement égales, ainsi toutes les distributions jointes des trajectoires échantillonnées à cette cadence sont les mêmes avec initiale stationnaire. Pour discrimination binaire à priorités égales, toute règle a erreur population ≥1/2. Aucun estimateur, y compris T_log ou les 29 champs, ne peut lever cette ambiguïté sur ces seules observations. Pourtant P² diffère de P0 : pas de flux orienté ne veut pas dire absence de dépendance temporelle.

Les 12 témoins appariés construisent les mêmes états à 2Δ sous P±; les états intermédiaires sont tirés conditionnellement au passage de l'un à l'autre par (P(a,z)P(z,b)/(P²)(a,b)), et effectivement différents. Appliquer COUNT, COUNT_MASK et FULL aux deux entrées observées identiques donne exactement les mêmes probabilités par paire, et 12/24 erreurs binaires forcées pour chaque méthode. L'identifiabilité peut être rétablie par des observations intermédiaires à Δ ou une information de mécanisme supplémentaire, pas par une combinaison avec plus d'estimateurs de la même trajectoire repliée.

## 2. Épreuve directionnelle tenue à part

Table principale : 48 HELD, n=128 à chaque cadence, phase0. Brier multiclasses (somme des carrés), sélection si probabilité max>=.9 (pas une garantie de calibration). Les modèles sont appris sur DEV. COUNT_MASK inclut les mêmes masques/catégorie de base que FULL. L'oracle connaît les noyaux mais pas le sens latent individuel ; score secondaire.

| Cadence | COUNT Brier (erreurs) | COUNT_MASK Brier | FULL Brier (erreurs) | Oracle Brier (sélection) |
|---|---:|---:|---:|---:|
| Δ | .07497 (0/48) | .08554 | .13978 (5/48) | .00097 (47/48, 0 erreur) |
| 2Δ | .74595 (27/48) | .75944 | 1.00759 (29/48) | .59387 (0/48) |
| 3Δ | .86187 (38/48) | .87670 | 1.06407 (31/48) | .68656 (0/48) |

Le budget de 128 est identique, mais la durée diffère. FULL à 2Δ sélectionne 25/48 avec 56% d'erreurs parmi ses décisions; à 3Δ, 19/48 sélectionnées avec 78,95% d'erreurs. L'oracle s'abstient à ces deux cadences dans la vue primaire : il respecte l'indétermination 2Δ et le rapport signal/bruit faible à 3Δ. Ce constat ne dit pas qu'un effectif théoriquement infini ne pourrait pas reconnaître la différence à 3Δ : contrairement à 2Δ, les noyaux sont distincts.

Secondaire: mêmes 48 trajectoires, tous offsets 0..s−1, budget n128 puis durée commune 384 ticks (n384/192/128, donc budgets différents). À n128, phase0, P+ moyenne empirique +.3450, +.0049, +.0177 pour s1/2/3 ; P− −.3292,+.0084,+.0251. À s3, le petit flux théorique −1/36 de P+ n'est pas confirmé à phase0; phases 1 et 2 donnent −.0408,−.0423 (P− +.0295,−.0025). C'est précisément pourquoi une décision sur un signe empirique à une phase unique est fragile. Ne pas pooler les phases comme observations indépendantes. Avec durée commune et s1, oracle 48/48 décisions correctes sur n384; s2 n192 peut sélectionner P0 (pas un sens orienté), 6 sélections parmi 96 vues phase apparentes dont 1 erreur, et **zéro orientation P± sélectionnée**; s3 répète n128 et les mêmes supports que le budget commun. Les effets de cadence et de durée sont exposés séparément.

## 3. Contre-exemple de mémoire : paires indépendantes, triplets dépendants

Générateur par blocs indépendants (A,B,A xor B) où A et B sont bits équitables, avec une phase initiale uniforme sur trois positions. Le mélange par phase rend le processus stationnaire; tout couple de positions distinctes est indépendant (au sein du bloc A,B,C sont pairwise indépendants, entre blocs aussi). Pour trois positions consécutives, l'une des trois phases donne parité paire de manière certaine, deux autres donnent probabilité 1/2. Donc P(parité paire)=2/3, contre 1/2 IID. La phase ne contient qu'une information finie ; le débit d'entropie asymptotique du processus vaut 2/3 bit/pas. Cela ne prouve pas un chaos déterministe. Le témoin exact énumère 768 états (3 phases × 256 choix des bits de quatre blocs), chaque couple des 3 positions compte 192 occurrences de chacun des 4 mots, et parité paire 512/768. À cadence ≥2, trois slots échantillonnés ne peuvent provenir du même bloc : les triplets de cette observation sont indépendants; plus généralement un bloc observé à ces cadences ne fournit que deux bits au maximum, dont la loi est uniforme indépendante, de sorte que la trajectoire sous-échantillonnée a même loi IID (conditionnellement à chaque phase). Il y a donc une impossibilité théorique supplémentaire de différencier ces deux mécanismes à ces cadences, sous hypothèses déclarées.

Les 20 groupes HELD parité présentent un taux global empirique de triplets pairs .667025, les 20 IID .504648 (descriptif sur trajectoires, groupés). Sur les quatre origines prévues à cadence1, l'identité XOR prédit le bit suivant dans 55/80 cas parité contre 35/80 IID. À cadence2, 45/80 et 39/80 ; à cadence3, 31/80 et 47/80. Aucune sélection d'origine après observation.

Le comparateur oracle conditionnel connaît le mécanisme et utilise P(suivant=xor des deux précédents)=2/3 pour parité à s1, .5 sinon. C'est l'oracle marginal donné seulement les deux bits, pas l'optimal si une histoire plus longue révèle la phase; il sert de borne informative, pas une caractéristique des modèles. Sur la parité HELD s1, Brier .21528 contre .25 d'un oracle sans mémoire (gain .03472). Mais les modèles pooled DEV des deux mécanismes ne parviennent pas à exploiter ce signal sur la réserve.

| Modèle prospectif | Brier global s1 | Brier parité s1 | Brier IID s1 |
|---|---:|---:|---:|
| FIRST (dernier bit) | .24793 | .25085 | .24501 |
| HISTORY (2 derniers + xor) | .26260 | .26371 | .26149 |
| SIMPLE_MASK (histoire + stats + masques/catégorie) | .28826 | .29131 | .28521 |
| FULL (+25 numériques distincts) | .34547 | .35780 | .33313 |
| Oracle conditionnel | .23264 | .21528 | .25000 |

La mémoire existe analytiquement, mais son apprentissage et sa généralisation restent non démontrés avec ces effectifs, mélange de mécanismes et caractéristiques. Ne pas transformer le succès oracle en succès du pipeline. Les vues 2Δ/3Δ restent compatibles avec la limite d'identifiabilité; elles ne sont pas un gain caché des estimateurs.

## 4. Portes préfixées et verdict

| Comparaison | Gain Brier | IC95% groupe | p Holm | Stress IID gain | Verdict |
|---|---:|---|---:|---:|---|
| FULL vs COUNT_MASK Δ | −.054239 | [−.120206,+.003748] | .941758 | N/A | FAIL |
| FULL vs COUNT_MASK 3Δ | −.187371 | [−.372345,−.003870] | 1 | N/A | FAIL |
| HISTORY vs FIRST, parité Δ | −.012852 | [−.039050,+.014065] | 1 | −.016483 | FAIL |
| FULL vs SIMPLE_MASK, parité Δ | −.066492 | [−.126405,−.009352] | 1 | −.047914 | FAIL |

0/4. Le critère exigeait gain absolu ≥.01, borne basse IC95>0, Holm<.05, couverture ≥90%, et stress IID non dégradé au-delà .02 sur mémoire. Bootstrap et test signe par groupe indépendant (48 en direction, 20 parité primaire), jamais par fenêtres. Tous ces résultats et dégradations sont préservés. Les témoins exacts ne sont pas des portes de performance.

Les 1 518 variations T_log à d fixé de n128 vers n64/n256, refs2/4/8, vérifient l'identité (d−r)ln(q) et zéro changement de signe. Elles ne sont **pas** une ré-estimation de d sur les fenêtres de durée commune (seconde analyse de cadence uniquement en compte brut, faute d'exiger des batteries supplémentaires dans le protocole). F3 est une batterie descriptive ; la dimension d'un alphabet fini ou sa qualification dans un plongement n'est pas une propriété physique de causalité. Les champs manquants et catégorie sont conservés.

## 5. Correction numérique secondaire, traçabilité stricte

Après calcul primaire gelé, l'assertion des témoins alias basée sur l'oracle flottant a échoué à cause de différences d'arrondi de l'ordre 1,24e−14 entre deux évaluations de la même puissance P². Ce défaut concernait une assertion numérique de **l'oracle secondaire**, pas les modèles, critères ou résultats primaires. Le script original est conservé intact avec empreinte de gel pré-DEV; les fichiers HELD.json et RESULTS.json sont verrouillés après leur première génération (ORIGINAL_HELD.sha256). Une correction séparée post-HELD (SUPPLEMENT_POST_HELD.sha256) recalcule les likelihoods à numérateurs entiers communs 6^(s(n−1)), normalisés en fractions exactes: P+²/P−² ont maintenant posterior rationnel identique pour tout compte, sans modifier de seuil ni introduire un epsilon arbitraire. Les 576 cellules oracle des vues HELD ont différence maximale 1,349e−14, 7 changements d'argmax dus à égalité exacte, **0 changement de décision au seuil .9 et 0 changement d'orientation sélectionnée**. Toutes prédictions/portes primaires et leur fichier de résultats restent intacts. Le témoin 12 paires utilise ce correctif et conserve postérieurs rationnels. Les résultats flottants originaux restent archivés comme tels.

Audit séparé: 156 identités uniques, 1 872 supports, 1 116 batteries, 33 scores Brier/NLL, 4 gains/CI/sign/Holm, 12 alias exacts, 1 518 facteurs. Les deux jeux de résultats, primaires et supplément secondaire, sont reproductibles via replay.py sans modifier le script initial ou relancer son assertion flottante défectueuse. Le rerun produit les mêmes fichiers DEV, FIT et HELD, puis le supplément explicitement post-HELD. La qualification de direction n'est pas un apprentissage causal. Aucun résultat n'autorise de réécrire la théorie ou de fusionner dans le monolithe.

## Recommandation

Le meilleur prochain test n'est pas d'optimiser le seuil de nos 29 champs sur cette réserve, mais d'étudier le **contrat de mesure nécessaire** : acquisition à cadence plus fine, phase de mesure contrôlée, compteur de transitions ou estimation d'interactions de triplets avec contexte. Si les observations ont exactement même loi, aucun calcul supplémentaire de ces seules observations ne crée l'information absente. Identifier le point où une orientation devient indéterminable est lui-même un résultat exploitable. Une éventuelle nouvelle stratégie de mémoire doit être gelée et testée sur nouvelles familles/trajectoires, avec gains d'acquisition et de calcul séparés.

Rejeu complet terminé : 8/8 fichiers EXACT, DEV, FIT, DEV_SEAL, HELD, RESULTS, ALIAS et ORACLE_EXACT identiques octet par octet, détails dans REPLAY.json. Écart documentaire pré-gelé : la phrase « 9 cellules secondaires » du protocole est un compte textuel incorrect ; l'algorithme gelé parcourt les 12 vues (2 modes × (1+2+3 offsets)) par trajectoire, soit 36 cellules de résultats (3 familles) et 576 lignes oracle HELD. L'analyse conserve les 12 vues, sans sélection. 
