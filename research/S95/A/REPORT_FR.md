# S95-A — multiflux, signatures signées et identifiabilité

## Périmètre et gel

Monolithe V3.4.1 intact; SHA-256 38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2.
Le gel DEV/CAL, code, seuil et modèles régénérables a été copié dans le dépôt privé avant ouverture de HELD. Aucun résultat physique réel ou causal n’est certifié. 24 DEV, 32 CAL, 48 HELD mondes, 5 états par monde, 4 canaux (U contrôle, Y cible, R redondant, C complémentaire), 5 fenêtres par canal dont trois disjointes et trois imbriquées (micro commun).
Au total 104 mondes, 520 états, 10 400 vues F3 rangées par rôle et fenêtre (cache exact de calculs dupliqués à l’intérieur d’un monde), 301 600 entrées d’estimateur. HELD : 240 états, 4 800 vues et 139 200 entrées. Le contrôle natif est limité à 24 batteries fixées avant HELD, 696 entrées.
L’ensemble de 29 champs est conservé; C1/C4 n’ont pas d’entrées historiques dédiées et ne sont pas supposées identifiées. Les modèles C7 et C8 restent des qualifications transversales.
La cible est la présence d’un délai dans la dynamique, par opposition à un délai de lecture instrumental ou au nul sans délai. Classification au cutoff 192, pas de prévision avant le changement. Les vues RED/COMP coûtent le même nombre de slots (576), l’axe n’ajoute pas un capteur.

## Prédiction sur réserve

| Vue | Modèle | SIMPLE | SIMPLE + 29 | SIGNED | TRANSVERSE |
|---|---|---:|---:|---:|---:|
| RED | LR | 0.43625 | 0.27183 | 0.32851 | 0.24425 |
| RED | ET | 0.20536 | 0.21252 | 0.23546 | 0.20658 |
| COMP | LR | 0.26000 | 0.16143 | 0.22596 | 0.09635 |
| COMP | ET | 0.07059 | 0.11306 | 0.14954 | 0.05755 |

Nombre de contrastes prédéclarés franchissant le seuil d’amélioration (Brier ≥0,01 et IC 99 % positif) : **11/24**. Tous les contrastes sont publiés ci-dessous. Pas de revendication confirmatoire globale en présence de plusieurs comparaisons.

| Comparateur → candidat | Gain | IC99% | Porte |
|---|---:|---:|---|
| RED / SIMPLE / LR → RED / SIMPLE_29 / LR | 0.16441 | [0.14125; 0.18802] | oui |
| RED / SIMPLE_29 / LR → RED / SIGNED / LR | -0.05667 | [-0.08552; -0.02554] | non |
| RED / TRANSVERSE / LR → RED / SIGNED / LR | -0.08426 | [-0.09855; -0.07022] | non |
| RED / SIMPLE / LR → RED / SIGNED / LR | 0.10774 | [0.08097; 0.13385] | oui |
| COMP / SIMPLE / LR → COMP / SIMPLE_29 / LR | 0.09857 | [0.03704; 0.15540] | oui |
| COMP / SIMPLE_29 / LR → COMP / SIGNED / LR | -0.06454 | [-0.09662; -0.02888] | non |
| COMP / TRANSVERSE / LR → COMP / SIGNED / LR | -0.12961 | [-0.17178; -0.08910] | non |
| COMP / SIMPLE / LR → COMP / SIGNED / LR | 0.03404 | [-0.03404; 0.09854] | non |
| RED / SIMPLE / LR → COMP / SIMPLE / LR | 0.17624 | [0.12287; 0.23407] | oui |
| RED / SIMPLE_29 / LR → COMP / SIMPLE_29 / LR | 0.11041 | [0.05469; 0.16386] | oui |
| RED / SIGNED / LR → COMP / SIGNED / LR | 0.10255 | [0.06397; 0.14272] | oui |
| RED / TRANSVERSE / LR → COMP / TRANSVERSE / LR | 0.14790 | [0.13076; 0.16527] | oui |
| RED / SIMPLE / ET → RED / SIMPLE_29 / ET | -0.00716 | [-0.00820; -0.00612] | non |
| RED / SIMPLE_29 / ET → RED / SIGNED / ET | -0.02295 | [-0.02859; -0.01773] | non |
| RED / TRANSVERSE / ET → RED / SIGNED / ET | -0.02888 | [-0.03482; -0.02302] | non |
| RED / SIMPLE / ET → RED / SIGNED / ET | -0.03010 | [-0.03599; -0.02458] | non |
| COMP / SIMPLE / ET → COMP / SIMPLE_29 / ET | -0.04247 | [-0.05092; -0.03428] | non |
| COMP / SIMPLE_29 / ET → COMP / SIGNED / ET | -0.03648 | [-0.04455; -0.02813] | non |
| COMP / TRANSVERSE / ET → COMP / SIGNED / ET | -0.09199 | [-0.10629; -0.07823] | non |
| COMP / SIMPLE / ET → COMP / SIGNED / ET | -0.07895 | [-0.08889; -0.06861] | non |
| RED / SIMPLE / ET → COMP / SIMPLE / ET | 0.13477 | [0.11759; 0.14986] | oui |
| RED / SIMPLE_29 / ET → COMP / SIMPLE_29 / ET | 0.09946 | [0.08297; 0.11479] | oui |
| RED / SIGNED / ET → COMP / SIGNED / ET | 0.08593 | [0.07243; 0.09811] | oui |
| RED / TRANSVERSE / ET → COMP / TRANSVERSE / ET | 0.14904 | [0.14296; 0.15520] | oui |

Les huit comparaisons RED→COMP (quatre configurations, deux modèles) franchissent leur porte. La lecture transversale complémentaire a le plus faible Brier pour chaque modèle, sans chronologie explicite. Cela indique la valeur du multiensemble de tuples joints sur ces mécanismes, pas une reconstruction du temps. Les signatures signées n’améliorent aucune comparaison par rapport à SIMPLE + 29; leur intérêt descriptif demeure distinct d’un gain prédictif. Dans le cas LR, +29 améliore SIMPLE sur les deux vues, tandis que ExtraTrees ne confirme pas ce gain.

Les 96 paires PHYS/SENSOR appariées ont exactement la même observation RED (U/Y/R), ses 29 champs et toutes ses probabilités (8 modèles; 768 égalités exactes). Ce n’est pas un échec de réglage : la lecture redondante ne permet pas de distinguer ces deux mécanismes. C est une mesure de l’état interne distincte par construction; sa présence n’est pas une preuve universelle d’identifiabilité.

## Chronologie et transversal

Reversal et permutation conjointe préservent exactement les caractéristiques sans temps (même multiensemble de tuples, tri canonique). Le test des modèles SIMPLE figés utilise les données réellement réordonnées; aucun ancien champ 29 n’est réinjecté dans ces vues. Les changements de Brier ne prouvent pas une influence causale.

| Modèle | Ordonné | Renversé | Permuté |
|---|---:|---:|---:|
| COMP / SIMPLE / ET | 0.07059 | 0.14206 | 0.11045 |
| COMP / SIMPLE / LR | 0.26000 | 0.31466 | 0.46952 |
| RED / SIMPLE / ET | 0.20536 | 0.20577 | 0.20798 |
| RED / SIMPLE / LR | 0.43625 | 0.39017 | 0.39018 |

### Chemins descriptifs

Les retards sont estimés sur le support complet par le maximum absolu de corrélation sur −30…+30; le signe de la corrélation est conservé. Les deux flèches d’un chemin ne constituent pas un test causal. Pour chaque état, le tableau compte les mondes où les deux chemins U→C et C→Y retiennent des retards >0; les valeurs complètes par lag et monde restent dans RESULTS.json.

| État | deux retards positifs | mondes |
|---|---:|---:|
| NULL | 0 | 48 |
| PHYS_POS | 48 | 48 |
| PHYS_NEG | 48 | 48 |
| SENSOR_POS | 0 | 48 |
| SENSOR_NEG | 0 | 48 |

## Contrôle global C7 et qualification C8

C7 : 146/168 composantes éligibles sur DEV; max global (pas 168 tests isolés), seuil CAL 8.947912, faux 2/48 (borne supérieure Wilson 95 % 13.9759%), couverture des NULL 48/48; détections alternatives 6/192 (estimables 192/192). Porte : **non réussie**. Le nul a lui aussi une amplitude changeante, sans propagation retardée. La calibration n’est pas transportable par hypothèse aux nouvelles familles HELD; la porte évalue ce transfert, pas un p-value universel.
C8 : 480 cas propres (deux vues de chaque état) disponibles dans s57 et 1920 corruptions déclarées refusées (lacune, valeur manquante, horloge différente, timestamp dupliqué). Le min_common_valid=192 est une condition de support et non une puissance statistique. Les alias RED sont conservés malgré support propre.

## Natif, F3 et métrologie

Contrôle compagnon préfixé : 12 batteries DEV et 12 HELD sur mondes 0 et 1, PHYS_POS, U/Y/C, MICRO/MACRO. F3 et natif restent deux méthodes; cela n’autorise pas une convergence forcée ni une moyenne. Les médianes d’écart ci-dessous agrègent *uniquement* des écarts du même estimateur sur ces 24 témoins, jamais des ancres. Catégories non arithmétiques.

| Champ | support F3/24 | support natif/24 | support commun numérique | médiane écart absolu |
|---|---:|---:|---:|---:|
| BoxCounting | 24 | 24 | 24 | 0.00000 |
| CorrelationD2 | 24 | 7 | 7 | 0.20158 |
| DFA_Dim | 24 | 24 | 24 | 0.01808 |
| FisherInfo | 24 | 24 | 24 | 0.00000 |
| GraphDimension | 24 | 24 | 24 | 0.14455 |
| Higuchi | 24 | 24 | 24 | 0.00118 |
| Hurst | 24 | 24 | 24 | 0.01808 |
| HurstRS_Raw | 24 | 24 | 24 | 0.01043 |
| InformationD1 | 24 | 24 | 24 | 2.76858 |
| Katz | 24 | 24 | 24 | 0.00000 |
| LZ76_Witness | 24 | 24 | 24 | 0.00000 |
| LevinaBickel | 24 | 24 | 24 | 1.04598 |
| LocalPCA | 24 | 24 | 24 | 1.75000 |
| MFA_Dim | 18 | 23 | 18 | 0.00000 |
| MaxLyapunov | 12 | 23 | 12 | 0.01201 |
| MultifractalDeltaAlpha | 24 | 24 | 24 | 0.00000 |
| PCAIntrinsic95 | 24 | 24 | 24 | 2.00637 |
| PermutationEntropy | 24 | 24 | 24 | 0.00000 |
| Petrosian | 24 | 24 | 24 | 0.00000 |
| SampleEn | 24 | 24 | 24 | 0.00980 |
| Sevcik | 24 | 24 | 24 | 0.00000 |
| SingularityFmax | 24 | 24 | 24 | 0.00000 |
| SpectralBeta | 24 | 24 | 24 | 0.35169 |
| SpectralDimension | 0 | 3 | 0 | — |
| SpectralDimensionBruteInfo | 24 | 24 | 24 | 0.17584 |
| SpectralR2 | 24 | 24 | 24 | 0.11306 |
| SpectralRegime | 24 | 24 | 0 | — |
| TwoNN | 24 | 24 | 24 | 0.85750 |
| VisibilityGraph | 24 | 24 | 24 | 0.00134 |

Concrètement, InformationD1 natif repose sur la grille d’occupation et l’entropie des cellules tandis que F3 utilise des probabilités de voisinage à rayon variable (avec Theiler). Les écarts observés ne sont donc pas des répliques d’un même calcul au sens flottant; ils doivent être qualifiés séparément sur des géométries de référence. Le nom commun ne suffit pas à les rendre interchangeables.

## Atlas de signes exploratoire (hors gel, aucun test d’hypothèse)

320 strates (famille, état, source/destination parmi 4 rôles ordonnés, séquentiel/imbriqué) × 28² chemins de champ = 250,880 cases orientées. Le 29e champ SpectralRegime est catégoriel et conservé dans les batteries sans arithmétique. Chaque case compte les neuf combinaisons signe×signe, et les cas indisponibles, sur les mondes de la strate. Les variations sont calculées dans le même estimateur avant d’en retenir le signe. Aucun poids, moyenne entre estimateurs, sélection des meilleures cases, test causal ou prétendue découverte. L’horizon imbriqué est une comparaison d’échelle, pas une avance temporelle. Ce complément est explicitement descriptif et ne change aucune comparaison prédéclarée.

À titre de contrôle de comptage seulement, les cases séquentielles contiennent 1128874 occurrences de signes opposés et 1115354 de signes non nuls concordants; 477956 sans support commun. Ces occurrences sont répétées et corrélées (mêmes mondes, rôles, estimateurs); aucune fréquence physique ou analyse indépendante n’en est déduite.

## Conclusion scientifique

La structure des chemins dépend de la dynamique, de ce que mesure réellement chaque capteur et du support d’observation. Les comparaisons contre le nul et la complémentarité contrôlée servent à distinguer la quantité d’information de sa représentation. Les signatures dérivées des mêmes données n’apportent pas une acquisition indépendante. Les résultats numériques ci-dessus ne valident ni les huit classes comme loi, ni le seuil 4, ni une chaîne universelle entre classes. Les résultats négatifs sont conservés intégralement. L’expérience ne prétend pas tirer des relations temporelles d’une observation transversale sans axe temporel.

## Reproductibilité

Rejeu : 4 mondes réservés complets recalculés à l’identique; modèles et toutes probabilités CAL/HELD, scores et contrastes exacts. Les contrôles compagnons (NATIVE_DEV, NATIVE_HELD, C8 et atlas) ont également été rejoués et comparés octet par octet dans COMPANION_REPLAY.sha256. Les fichiers DEV/CAL/HELD bruts, statuts, code, protocole et manifestes sont fournis. Voir REPLAY_FR.md; aucune donnée individuelle, modèle pickle ou archive privée imbriquée. Les tests de support C8 ne démontrent pas le comportement sur d’autres appareils.
