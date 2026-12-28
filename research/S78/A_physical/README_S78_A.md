# S78-A — Rejeu d'acquisitions physiques : choix de l'excitation et de la mesure

## Conclusion
**Faisabilité locale positive pour la complémentarité de capteurs, pas de validation générale de TLog ni de la stratégie conjointe.** Sur la réserve, le changement de capteur seul donne le meilleur Brier des quatre plans pour les trois supports avec le comparateur classique et avec les 29 champs. Au support principal de 62,5 ms, les champs TLog améliorent ce comparateur. Aux supports court et long, les 29 champs le dégradent. Les deux réserves sont des configurations de la même structure, et non deux structures indépendantes. Aucun résultat n'autorise l'adoption d'une nouvelle formule ou classe.

## Source, cible et indépendance
Le banc Suwała–Jankowski SMART'11 ([source officielle](https://info.ippt.gov.pl/~ljank/index.php?id=benchmark.html)) fournit des acquisitions physiques historiques par marteau modal et accéléromètres. Les six configurations portent une ou deux masses nodales supplémentaires. Le benchmark original suppose notamment le nombre de masses connu ; notre classification binaire du nombre de masses est une nouvelle tâche auxiliaire de faisabilité, pas une reproduction du problème inverse officiel (masses précises inconnues).

- Développement : M1, M3, M2-M5, M3-M4 ; réserve : M4 et M3-M5. Répartition décidée sur les identifiants de configurations, après lecture du format M1 mais avant calculs sur les deux réserves.
- 72 événements (12 impacts/configuration) au total, 24 événements réservés ; 216 traces de réponse au total, 72 réservées. Les trois canaux associés à chaque entrée/répétition ont des vecteurs de force et de temps exactement identiques (48/48 DEV, 24/24 HELD). Ils ne sont donc pas des réplications indépendantes de l'excitation. On n'infère pas une synchronisation matérielle au-delà des métadonnées et de cette identité.
- 216/216 traces qualifiées, 16 384 lignes par fichier (durée d'acquisition ~0,25 s), horloge nominale 65 536 Hz, ordre strict et déviation max 6,015625 ns due à la représentation décimale. Déplacement dérivé exclu.
- Force et accélération réellement mesurées. Impacts archivés, non intervention nouvelle par ce programme. Les amplitudes ne sont pas contrôlées prospectivement au même niveau : normalisation par impulsion absolue estimée et budgets équilibrés ne garantissent pas l'absence d'un effet de force. Pas de causalité attribuée.
- R0 a refusé les 144 traces DEV, le seuil de 6 ns étant dépassé de 0,015625 ns. Avant toute ouverture de la réserve et avant toute estimation utile, R0a fixe 8 ns (0,0524 % du pas), conserve la monotonie stricte et le nombre de lignes, corrige le statut LB selon la valeur exacte produite et rend l'audit des refus robuste. L'ancienne version, le refus, la différence de code et le journal original expurgé du chemin local figurent dans le ZIP. Pas de correction après HELD.

## Plans comparés à budget égal
Deux événements distincts (indices de répétition différents), une trace d'accélération et une trace de force par événement, mêmes longueurs de support ; répétition REP (mêmes positions), EXC (autre point d'impact, même point de réponse), SENS (même point d'impact, autre point de réponse), JOINT (autres points d'impact et de réponse). L'indexation factorielle fait 432 portefeuilles par configuration et par plan, avec mêmes marges de traces et donc mêmes distributions de force, réponse, cadence, nombre de points et durée au niveau de chaque plan. Les deux acquisitions ne sont ni fusionnées en série ni moyennées. Les portefeuilles se recouvrent : 864 vues réservées par plan, mais **seulement deux configurations** et 24 impacts sous-jacents. Pas de p-valeur ni d'intervalle pseudo-répliqué.

Les supports post-impact bruts sont 2 048, 4 096 et 8 192 points (31,25, 62,5 et 125 ms). Le pic de force est choisi dans les 512 premiers points, origine fixée dans chaque acquisition ; les variables de force de qualité ne sont pas des entrées du classificateur. Le comparateur physique utilise RMS/pic/rapport de fenêtre, asymétrie, changements de signe, corrélation lag-1, contenu fréquentiel et positions de l'excitation/réponse, à partir du signal accélération normalisé par impulsion. Il ne prétend pas identifier une fréquence propre ou un amortissement modal exact avec ces durées. Les champs F3 s57_qualified_battery utilisent une décimation FIR 16:1 appliquée à chaque support isolé (128/256/512 points à 4096 Hz), sans suffixe futur. Aucun horizon de prédiction du futur : les trois durées sont des supports d'analyse pour une cible structurelle rétrospective.

Régression logistique L2 fixe, une masse statistique par configuration en DEV, entraînée en regroupant les quatre plans (sans fournir l'identité du plan ni la configuration comme variables), avec paramètres de mise à l'échelle, traitement des absences et coefficients gelés et exportés en JSON. Les entrées conservent le rôle de chaque première/seconde acquisition. Le contrôle de qualité observé inclut les statuts F3 et les supports : 648 batteries, 18 792 cellules, dont 17 496 points numériques disponibles, 648 catégories et 648 SpectralDimension non estimables (tous les supports). Le champ catégoriel est séparé, pas chiffré comme une dimension ; une non-estimabilité ne devient pas un zéro dans les sorties. Les modèles +29 incluent ces champs avec masque/omission de la dispersion insuffisante selon le DEV, pas une dimension moyenne.

## Résultats Brier (plus petit est préférable)
Moyenne équilibrée des deux configurations réservées. Les 76 modèles ont été gelés, 262 656 probabilités obtenues. Les sous-ensembles C1–C4 désignent le registre historique, pas des classes physiques démontrées.

### Support 2048 points

| Représentation | REP | EXC | SENS | JOINT |
|---|---:|---:|---:|---:|
| BASE | 0.211830 | 0.190214 | 0.169902 | 0.182954 |
| ALL29 | 0.303278 | 0.282268 | 0.245281 | 0.257565 |
| C1 | 0.212781 | 0.189143 | 0.175404 | 0.185914 |
| C2 | 0.227926 | 0.205103 | 0.180745 | 0.195583 |
| C3 | 0.294702 | 0.279766 | 0.242526 | 0.251662 |
| C4 | 0.211378 | 0.196592 | 0.176669 | 0.183493 |

### Support 4096 points

| Représentation | REP | EXC | SENS | JOINT |
|---|---:|---:|---:|---:|
| BASE | 0.199698 | 0.198855 | 0.172403 | 0.179046 |
| ALL29 | 0.169186 | 0.153493 | 0.141737 | 0.147505 |
| C1 | 0.193596 | 0.190783 | 0.171631 | 0.181967 |
| C2 | 0.211523 | 0.208518 | 0.183135 | 0.192507 |
| C3 | 0.186869 | 0.182595 | 0.149284 | 0.153325 |
| C4 | 0.170054 | 0.158569 | 0.150656 | 0.146207 |

### Support 8192 points

| Représentation | REP | EXC | SENS | JOINT |
|---|---:|---:|---:|---:|
| BASE | 0.230964 | 0.213039 | 0.190659 | 0.203704 |
| ALL29 | 0.241006 | 0.229315 | 0.196116 | 0.207106 |
| C1 | 0.219490 | 0.206176 | 0.183244 | 0.196976 |
| C2 | 0.225768 | 0.207275 | 0.182539 | 0.197604 |
| C3 | 0.244618 | 0.229161 | 0.200761 | 0.215471 |
| C4 | 0.276003 | 0.254061 | 0.228166 | 0.235821 |

Au support préétabli principal (4096 points), le gain SENS de +29 est 17,79 % (.172403 → .141737), avec un faible gain sur M4 (.037371 → .035711) et un gain local plus important sur M3-M5 (.307434 → .247763). La variante JOINT passe .179046 → .147505, mais se dégrade sur M4 (.038470 → .044217) et s'améliore sur M3-M5 (.319622 → .250793). Le changement conjoint n'est donc pas supérieur au changement de capteur seul. Les 29 champs sur SENS se dégradent à 2048 (.169902 → .245281) et 8192 (.190659 → .196116). Le gain dépend du support.

Les ablations individuelles préétablies au support principal donnent notamment SpectralR2 seul .133092 sur JOINT (contre .147505 avec tous les champs), et .141379 sur SENS (contre .141737). GraphDimension seul sur SENS .144450. Ces classements sont **descriptifs**, ils ne constituent pas une sélection confirmée ni une preuve de contribution indépendante. Les 29 ajouts et les 29 retraits sont tous conservés dans results.json ; aucune sélection post-réserve adoptée.

## C1–C8 et limites
- Les blocs historiques C1/C2/C3/C4 restent distincts (C2/C3/C5/C6 du H8 proposé, sous réserve d'une validation des estimands). Les noms des familles et les champs typés (support, statut, qualification, quantité, unités, dépendances) sont conservés. Le confinement à long terme (H8 C1) n'est pas identifiable sur ces réponses courtes. Le rapport de RMS d'une demi-fenêtre à l'autre est un simple témoin de réponse/atténuation (H8 C4), ni relaxation critique ni preuve de criticité.
- C7 : enveloppe de répétabilité nommée (même configuration, même position d'excitation et de réponse, réplications distinctes) avec quantile empirique 95 % DEV par champ conventionnel. Au support principal : au moins un dépassement sur 13/36 paires M3-M5, 2/36 paires M4 ; ce sont des comparaisons recouvrantes, 12 seuils locaux, pas une taille globale calibrée et pas une détection de changement physique. Une seule harmonisation de force ne dissipe pas les autres effets instrumentaux.
- C8 : qualification individuelle d'une trace, vérification des empreintes/horloge/force, budget égal, mais impossibilité de déduire une supériorité générale avec deux configurations de la même structure. Pas de prétention que les estimations de MaxLyapunov locaux sont des preuves de chaos, ni que les dimensions fractales sont les dimensions physiques. Référence 4 non testée sur ce banc, cible différente et sans vérité de criticité.
- Aucun modèle ou seuil modifié après HELD. Aucune adoption, aucune revendication statistique de généralisation. Aucun changement du monolithe V3.2.5 ou des textes théoriques.

## Contrôles et reproduction
Avant HELD, les paramètres effectifs et le protocole ont été archivés et relus dans la sauvegarde privée ; l'empreinte interne du ZIP pré-réserve est fd7d658f24b3eeea6142063d870507219eb31cda48419a8ba044051a50b9d47b, l'empreinte FIT.json est 506f6c6e6946db8b35c764d98e26e29ab6060298493d18eb0afca4388daca1a0. 3 fichiers de résultats reconstruits à l'octet près, 36 batteries d'une sélection fixe de 12 traces recalculées à l'identique avec un worker au lieu de deux. Audit local indépendant des fonctions de score : 285 080 contrôles logiques/scalaires, 262 656 probabilités reconstruites, toutes les archives et 216 empreintes de membres d'origine vérifiées. Ces contrôles ne sont pas autant d'expériences physiques. Revue externe de la campagne encore séparée.

Le ZIP publie les sorties dérivées et scripts, pas les fichiers bruts d'origine dont aucune licence de redistribution explicite n'a été trouvée. On peut télécharger les six archives officielles par les URL documentées, vérifier leurs empreintes, puis utiliser l'environnement Linux Python/libarchive et versions consignées dans summary.json. Voir SOURCE_FR.md. Le monolithe gelé est disponible séparément : https://github.com/FindPrint/TLog-Research-Archive/releases/download/v3.2.5-candidate/TLog_V3_2_5_Universel_Candidate.py (SHA-256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc).

Commande de reproduction strictement dans un nouveau dossier : `bash reproduce.sh /chemin/vers/TLog_V3_2_5_Universel_Candidate.py dossier_neuf`. Les comparaisons exactes sont propres à l'environnement ; toute différence arrête le rejeu au lieu de remplacer une empreinte. Les fichiers existants restent protégés du remplacement. Sans accès aux archives brutes, `python s78a.py replay` et `python audit_s78a.py` permettent les rejeux des résultats dérivés et la vérification des scores indépendamment du monolithe.
