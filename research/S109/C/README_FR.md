# S109-C — Crossover de mémoire et covariance : le rôle de l’acquisition

## Problème et protocole

Ce banc contrôlé examine **le caractère identifiable d’un changement latent lorsque le dispositif peut produire la même observation**. Il ne prouve pas une loi physique et ne reproduit pas les trajectoires réelles du volet S109-B. Aucune donnée humaine.

Les 72 mondes indépendants sont divisés en 16 DEV, 24 CAL et 32 HELD, avec trois bras appariés par monde (N intact, P changement latent, I changement d’instrument). Deux séries gaussiennes AR(1) ont initialement une variance théorique unitaire et une faible covariance d’innovations. Dans P, les mémoires marginales changent en sens opposés, l’intensité de dépendance augmente. Le signe de covariance et l’orientation des changements sont tirés indépendamment au niveau du monde, avant calcul, pour ne pas imposer une classe d’estimateur croissante.

Soit (x_t=A_0x_{t-1}+L_0e_t) le niveau latent intact (A diagonal, L triangulaire inversible). Le dispositif adverse I reconstruit idéalement (e_t=L_0^{-1}(x_t-A_0x_{t-1})), puis produit (y_t=A_1y_{t-1}+L_1e_t) après le seuil. Ce y est exactement l'observable du bras P. Pour empêcher les arrondis de trahir artificiellement l’alias, le générateur réutilise le tableau de P comme observation temporelle I; il ne prétend pas avoir construit le capteur physique. Aucun traitement déterministe des deux séries temporelles ne peut distinguer P de I sur les mêmes données. Pour des classes équilibrées, même une probabilité quelconque p commune à la paire donne une erreur de Brier conditionnelle ([p^2+(1-p)^2]/2=0,25+(p-0,5)^2).

Un second échantillonnage transversal, indépendant des innovations temporelles, mesure des paires de variables provenant de la loi gaussienne stationnaire du contexte physique. Sa covariance normalisée est exactement (ho\sqrt{(1-a_X^2)(1-a_Y^2)}/(1-a_Xa_Y)). Il est intact dans I mais change dans P. Les échantillons transversaux postérieurs proviennent de la loi stationnaire après transition, pas de la relaxation transitoire. Il s'agit d'un plan d'acquisition idéal avec une mesure indépendante du contexte, non d'une garantie d'observabilité sur tout système.

À chaque échelle de 96, 128, 192 valeurs et aux échéances 0, 64, 192 après l’origine du changement, le budget est le même : TIME utilise n mesures de chacun des deux flux temporels; MIX utilise n mesures du premier flux temporel et n/2 paires simultanées indépendantes, sans ordre temporel. Ce comptage ne certifie pas un coût instrumental réel. Les fenêtres sont exclusivement rétrospectives; certaines englobent encore le préfixe. Les premières traversées de seuil ne constituent ni des prédictions antérieures au changement ni une causalité.

## Instruments et évaluation

- La batterie F3 de V3.4.6 est utilisée sans modification. Les 29 champs, leur type, unité, classe H8 et statut sont gardés individuellement. Les 29 nombres historiques issus de lignes transversales sont archivés mais **exclus des modèles** : un calcul de Takens sur l’ordre arbitraire d’un tableau n’est pas une chronologie.
- BASE : statistiques simples par rôle et par fenêtre (moyenne, écart-type, étendue, corrélations de paires; lag-1/lag-2 si axe temporel seulement). PLUS ajoute les 29 champs temporels avec masques et catégories. SIGN ajoute variations signées et interactions entre familles des variations standardisées, sans moyenne inter-ancres. Une dispersion DEV non résolue n’est jamais changée en échelle plancher. Les descripteurs directs de C1 et C4 ne sont pas des certificats de confinement asymptotique ou de criticité.
- Deux comparateurs LR/ExtraTrees entraînés sur DEV exclusivement, Brier sur les paires P/I réservées. Comparaisons par monde indépendant avec bootstrap 5 000 (IC simultanés 99,1667 % pour six comparaisons). Amélioration minimale préspécifiée 5 % et borne inférieure strictement positive pour chaque modèle. Le stress trois-bras P/N/I est secondaire et n'est pas la même prévalence.
- C7 : nuls adverses N et I en DEV définissent les distributions des différences. CAL mesure le maximum de chaque monde parmi N/I, sur tous les champs numériques et fenêtres qualifiés. Avec 24 mondes CAL, p ≤ .05 équivaut à dépasser strictement le maximum CAL (p minimal 1/25). Ce contrôle par échangeabilité se limite à ce générateur; pas de sens causal, pas de contrôle universel des faux positifs. Catégories hors statistique C7 numérique.
- C8 : ordre, unité de la cadence, absence ou résolution non suffisante et disponibilité des champs restent explicites. Les signes des champs transversaux historiques sont dans l’atlas mais ne sont pas des estimations dynamiques qualifiées.

## Résultats réservés

7 776 demandes, 3 888 batteries F3 uniques par réutilisation exacte des observations (225 504 emplacements demandés pour les 29 champs, 112 752 calculs uniques de champs). Les valeurs historiques sont conservées, y compris les indisponibilités. À chaque échéance postérieure, 8 352 emplacements sont demandés par rôle et 32 mondes × 3 bras × 3 tailles × 29 champs. X rend 8 077 puis 8 121 valeurs disponibles, Y 8 091 puis 8 107; U/V 7 584 chacun aux deux échéances, mais **aucune des 29 valeurs de U/V n’est consommée par le modèle ou qualifiée temporellement**. 

| Acquisition / représentation | Brier LR (P/I) | Brier ExtraTrees (P/I) | Brier LR (stress P/N/I) | Brier ET (stress) |
|---|---:|---:|---:|---:|
| TIME BASE | .250000 | .250000 | .250000 | .250000 |
| TIME +29 | .250000 | .250000 | .250000 | .250000 |
| TIME +29 + SIGN | .250000 | .250000 | .250000 | .250000 |
| MIX BASE | .268403 | .111100 | .268446 | .110015 |
| MIX +29 | .273234 | .176237 | .276064 | .174285 |
| MIX +29 + SIGN | .271387 | .215361 | .272852 | .212262 |

Les six modèles TIME retrouvent exactement la limite théorique .25, quelle que soit la façon de représenter les observations. Le budget identique mais avec la mesure transversale complémentaire permet un gain de 55,56 % à ExtraTrees pour BASE (différence absolue .138900, IC [ .126158, .150723 ]). LR se détériore de 7,36 % (IC de différence [−.041099,.004412]). **Une seule comparaison sur six satisfait le seuil individuel; aucune comparaison ne réussit conjointement les deux modèles.** Ajouter les 29 champs à BASE détériore les deux modèles, SIGN détériore davantage ExtraTrees; aucun gain supplémentaire généralisable n’est établi. Les résultats négatifs restent en place.

### Diagnostic secondaire, explicitement exploratoire après consultation du test

La covariance change en intensité mais son orientation est tirée aléatoirement. LR sur les corrélations signées ne peut représenter simplement cette inversion. Pour comprendre ce défaut, sans changer les comparateurs ni seuils primaires, un script supplémentaire examine **une seule** mesure physique directe : différence de valeur absolue de corrélation des paires transversales, entre les échéances 0 et 192 à la fenêtre macro 192 (aucune sélection de fenêtre sur score). Le seuil à mi-distance des médianes DEV est .184189; 59/64 décisions HELD sont correctes, Brier des décisions dures .078125; la régression logistique univariée donne .170308. Dans les 32 paires réservées, P est au-dessus de I pour ce score (ce nombre n’est pas une AUC globale). Il s'agit d'une **explication exploratoire**, postérieure au résultat primaire. Elle ne transforme pas les deux modèles préenregistrés en succès confirmatoire. La valeur absolue d'une corrélation du même type n’est pas une moyenne des 29 ancres; le signe reste archivé à côté. Ce contrôle suggère de comparer la direction au contexte, ainsi que l'intensité, plutôt que d'imposer un signe global à l'ensemble des changements.

### C7, C8, oppositions et séquence

| Vue | Coordonnées qualifiées DEV / prévues | N/I mondes faussement signalés /32 | P signalés /32 | Borne sup. FP unilatérale 95 % |
|---|---:|---:|---:|---:|
| TIME | 392/408 | 2 | 2 | .183943 |
| MIX | 239/246 | 1 | 1 | .139849 |

Le maximum des nuls adverses est conservateur et détecte très peu de vrais changements. Les franchissements de TIME sont C6 positif à +64 et C3 négatif à +192; MIX conserve C3 négatif à +192. **P et I ont exactement les mêmes premiers franchissements**, donc aucune cascade spécifique au changement latent n’est démontrée. Une seule famille de nuls contrôlés n'autorise pas à prétendre un risque universel; avec 32 mondes les bornes supérieures restent larges.

L’atlas contient 2 016 clés champ/rôle/échelle/échéance/bras numériques et 72 clés de transitions catégorielles, 35 692 clés d’opposition orientées entre familles (pas des tests indépendants). Par exemple, Hurst↑ et DFA_Dim↓ sont simultanés dans 27/32 mondes du bras P et du bras I (X, +64, fenêtre 128), mais Hurst = 2 − DFA_Dim dans F3. L’opposition ne crée pas ici une information supplémentaire; son orientation inverse à d’autres échéances n’est pas une preuve de retour physique. Des oppositions entre DFA_Dim et LZ76_Witness, MaxLyapunov, PCAIntrinsic95 ou SampleEn apparaissent aussi dans 23/32 mondes P et I (X, +192, fenêtre 128), sans permettre de séparer les deux mécanismes. Tous les résultats de l’atlas sont descriptifs, et les champs issus de lignes U/V ne possèdent pas la qualification temporelle.

**Conclusion :** si P et I produisent les mêmes acquisitions, la complémentarité des estimateurs calculés sur ces acquisitions ne lève pas l’alias. Une mesure transversale indépendante peut le lever même sans chronologie (ici le mécanisme direct explique l’essentiel), mais le gain prédictif du pipeline complet n’est pas confirmé et l’atlas signé ne prouve aucune causalité. Ne pas adopter de module nouveau ou déplacer la référence 4 à partir de ce banc.

## Reproductibilité

Les graines, critères et générateur ont été scellés avant toute mesure DEV. R1 complétait la sortie secondaire et le résumé des premiers franchissements prescrits, avant CAL/HELD et avant lecture de résultats DEV. R0 reste disponible. Aucun seuil ni résultat réservé n'a été ajusté. 
Le rejeu DEV complet jobs=2 vs jobs=1 est bit-identique. L’audit indépendant des sorties (sans import moteur ou générateur), comprend 607 441 assertions portant sur les observations, l’égalité P/I, les soutiens, les statistiques simples, les scores, les rangs C7 et l’atlas de signes. Ce n’est pas une nouvelle campagne indépendante. Le rejeu HELD complet avec une autre configuration n’est pas exécuté; le calcul des observations et la qualification ont été audités sur toutes les partitions.

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. Au besoin définir TLOG_V346 comme chemin vers le monolithe original V3.4.6 (SHA 1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb).
```
sha256sum -c GEL.sha256
python study.py --split DEV --jobs 2
python study.py --split CAL --jobs 3
python study.py --split HELD --jobs 3
python study.py --analyze
python audit.py
python study.py --split DEV --jobs 1 --suffix _replay
cmp DEV.json.gz DEV_replay.json.gz
python direction_exploratory.py
```
Les sorties JSON.GZ contiennent les données synthétiques complètes et les 29 champs typés, y compris les groupes réservés, et le diagnostic exploratoire a un statut distinct. Aucun résultat physique ni clinique.
