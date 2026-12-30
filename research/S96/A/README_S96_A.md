# S96-A — Sens de parcours : information transversale, temporelle et acquisition complémentaire

**Statut : expérimentation synthétique séparée, V3.4.2 gelée.** Aucune nouvelle loi, aucun déplacement de 4, aucun changement du monolithe.

## Question et protocole

Deux parcours opposés ont exactement le même ensemble multivarié de positions et de lectures redondantes (144 couples). Nous demandons si le temps ou une mesure de courant directionnel complémentaire distingue le sens du transport. Les 144 couples des deux vues représentent un budget égal de 288 valeurs. Le courant complémentaire est une observable différente, définie par la génératrice indépendamment des valeurs X,R; il porte par construction une modulation signée. HIDDEN représente une orientation de mesure cachée, qui inverse l'un des courants et restaure l'alias transversal exact. Il ne s'agit pas d'une expérience réelle, ni d'une revendication de causalité.

64 mondes indépendants au sens de la génératrice (16 DEV, 16 CAL, 32 HELD), formes distinctes entre développement/confirmation. Deux sens, trois vues, 384 profils; six batteries par ordre et profil, soit 4608 batteries logiques, dont 2304 réservées (cache pour entrées exactes). 29 entrées, valeurs/status exportés, 48/96/144 échantillons. Une permutation commune détruit l'ordre tout en maintenant les paires. Le témoin de dispersion des estimateurs sur une permutation n'est **pas** interprété comme une vraie dynamique temporelle. Le comparateur transversal est invariant exactement aux permutations (tri canonique uniquement pour arithmétique, jamais interprété comme une chronologie). Apprentissage sur DEV sans ajustement à CAL ou HELD; deux modèles (LR et ExtraTrees). Les contrastes d'estimateurs sont du même champ sur deux fenêtres, signs conservés; pas de dimension moyenne. C2/C3/C5/C6 testées sans remplacement du registre, C1/C4 nécessiteraient leurs observables indépendantes ; C7/C8 étudiées ici via témoins exacts de non-identifiabilité, et non via une calibration probabiliste opérationnelle complète.

## Résultats réservés

| Vue / représentation | Brier LR | Brier ET |
| --- | ---: | ---: |
| R transversal | 0.25000 | 0.25000 |
| C transversal | 0.06747 | 0.06796 |
| R ordonné simple | 0.30741 | 0.27030 |
| C ordonné simple | 0.13800 | 0.08963 |
| C +29 | 0.15494 | 0.12637 |
| C +29 + signes | 0.16005 | 0.12247 |
| HIDDEN transversal | 0.25000 | 0.25000 |
| C permuté +29 | 0.11799 | 0.19706 |

2/8 portes préfixées franchies, les deux du complément transversal. Gain LR .182534 [IC99% .149119,.213783], ET .182044 [.157306,.205965]. Les 29 estimateurs ajoutés au simple ordonné dégradent les deux modèles, au-delà de zéro d'IC99%; les signes n'améliorent pas significativement. Le modèle ordonné redondant ne se transfère pas aux deux nouvelles familles. Les quatre groupes C2/C3/C5/C6 n'améliorent pas non plus le meilleur comparateur transversal sur C. Résultats détaillés des 54 combinaisons et deux partitions CAL/HELD dans results.json; le seuil de succès n'est pas un contrôle simultané de la multiplicité.

64 paires de profils distincts (deux sens) sont identiques transversalement pour R et HIDDEN, et aussi sur les caractéristiques PERM29. Toute décision déterministe fondée uniquement sur cette information a au moins 50% d'erreurs sur une distribution de paires équilibrée; Brier ≥.25. Ce témoin exact est indépendant de la qualité du modèle. L'acquisition d'une observable nouvelle conditionnée par le sens peut rompre l'alias, mais une orientation instrumentale cachée peut le recréer. Cette dernière limite est aussi importante que le gain. Les deux états et toutes les mesures sont entièrement synthétiques.

## Rejeu

Le fichier gelé run.py utilise le chemin relatif `../../s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py` à partir de `s96/A/`. Recréer cette petite arborescence, y placer le monolithe (SHA fixé et vérifié dans le code), extraire cette archive dans `s96/A`. Python, NumPy, scipy (indirect via sklearn/monolithe), scikit-learn. Vérification : `sha256sum -c GEL.sha256; sha256sum -c PREHELD.sha256`. Rejeu `python run.py replay --workers 2` (version avec 1 worker possible, sans garantie de portabilité bit à bit) ; `python audit.py`. Les fichiers replay_* sont produits sans écraser les résultats gelés. Le rapport de vérification monolithe est conservé. La campagne S96 originale n'a pas été modifiée lors du rejeu.
