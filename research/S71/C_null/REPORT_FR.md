# S71-C — Comparaison des quatre classes historiques et d'une partition à cinq groupes
**Campagne synthétique prospective, archive de récupération** (cf. RECOVERY.md). Les deux textes théoriques et la V3.2.5 exacte SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc restent inchangés. Protocole et acquisition gelés avant réserve, coefficients/calibration également gelés AVANT HELD, preuves d'empreintes conservées. Un incident cloud après les résultats initiaux a imposé la répétition des mêmes graines. Les 357 entrées développement/calibration/nuls et le fit sont reproduits avec leurs empreintes originales exactes; 27 groupes de résultats imprimés sont identiques exactement après reconstruction HELD. Aucune nouvelle réserve, aucune archive initiale prétendue restaurée octet à octet.

## 1. Hypothèse et métrologie
537 réalisations indépendantes : 144 TRAIN, 96 CAL, 117 références nulles distinctes, 180 HELD dont 20 Hénon jamais présents dans TRAIN/CAL. 1611 batteries F3, 46 719 objets des 29 champs (trois tailles du passé 64/128/256, m6/tau2, cutoff512; trois tailles futures, les neuf croisements). Les 180 groupes HELD sont les unités indépendantes, pas les fenêtres répétées. Les 9 familles génératrices : périodique, quasi périodique, logistique r=4, tent pente1.91, IID, AR(.8), croissance exponentielle déterministe, logistique franchissant r=3 puis Hénon réservé. Quatre labels multivariés indépendants des estimateurs : map chaotique connue (Hénon accompagné d'un témoin tangent fini positif), processus stochastique générateur, croissance exponentielle construite, bifurcation paramétrique r=3 dans la fenêtre future. Ce ne sont pas les régimes physiques de TLog et le dernier label n'est pas un détecteur universel de criticité. Sur HELD, 60 chaos, 40 processus stochastiques, 20 croissances, 6/11/20 bifurcations selon horizon futur. La croissance exponentielle positive non bornée ne constitue pas le chaos.

| Partition candidate (hypothèse uniquement) | Champs assignés, sans modification |
|---|---|
| C1 géométrie de courbe | Higuchi, Katz, Petrosian, Sevcik, BoxCounting |
| C2 géométrie du nuage | CorrelationD2, InformationD1, TwoNN, LevinaBickel |
| C3 complexité | PCAIntrinsic95, LocalPCA, GraphDimension, MFA_Dim, LZ76_Witness, VisibilityGraph, FisherInfo |
| C4 témoins sensibles au chaos | MaxLyapunov, PermutationEntropy, SampleEn |
| C5 références/témoins de qualification | DFA_Dim, SpectralBeta, SpectralR2, SpectralDimension, SpectralDimensionBruteInfo, SpectralRegime, Hurst, HurstRS_Raw, MultifractalDeltaAlpha, SingularityFmax |

La partition historique 7/5/6/11 est conservée. La proposition 5/4/7/3/10 est une représentation candidate, NON une taxonomie des régimes; C5 n'est ni un régime ni le modèle nul lui-même. C3 complexité n'implique pas un continuum universel entre criticité/divergence. Les méthodes sont de quantités différentes, F3 D2 pente finie et non plateau natif. Les trois valeurs numériques algébriquement redondantes sont dédupliquées (Hurst, dimension spectrale brute/conditionnelle), catégorie et masques à part. 25 valeurs uniques identiques dans les deux partitions; la différence est une pondération de bloc dans un Ridge (norme quadratique totale des poids numériques =1 pour 4,5, all25 et pseudo), PAS de nouvelle information. 143 variantes ×9 horizons = 1287 fits multi-label gelés avant HELD, 926640 prédictions de scores HELD (180×4×1287, dépendantes par groupe). Tous les sous-ensembles des partitions (15 et 31), 29 ajouts/retraits de valeurs (catégorie à part, masques fixés), alias en analyse de sensibilité, 16 pseudo-partitions de chaque taille et même capacité. Critères exacts dans protocol.md, numéros de graines et fit dans frozen_fit.json. Les scores Ridge tronqués [0,1] n'ont pas la garantie d'une calibration probabiliste universelle.

## 2. Résultats principaux : avantage local mais seuil d'adoption non atteint
| Méthode | Brier moyenne sur 4 labels et 9 associations temporelles |
|---|---:|
| Simple | .04719849 |
| Base simple + masques/catégorie | .04570156 |
| 25 numériques distincts non groupés | .02332197 |
| 28 numériques avec alias | .02418849 |
| Quatre classes historiques | .02344359 |
| Cinq groupes candidats | **.02105176** |

Gain groupé cinq vs quatre .00239182 (IC95 [.00199123,.00281580], Holm p bootstrap approximative .0015) soit environ 10,2% relatif. Cinq vs all25 .00227021 (IC [.00188358,.00267047], Holm .0015). Cinq vs simple .02614673 (IC [.02203668,.03045524], Holm .0015). Les cinq groupes battent **16/16** pseudo-partitions de tailles/capacité identiques, contre 12/16 pour les quatre historiques. Ce résultat local mérite une réplication indépendante; il ne résulte pas de nouvelles mesures, seulement d'un changement de représentation/pondération. Les deux gains absolus essentiels (.00239, .00227) demeurent sous le minimum .005 fixé avant réserve. La significativité seule n'autorise pas adoption. Les effets peuvent dépendre de ce générateur, de ces labels et de la pénalité Ridge. Critère global de précision FPR ci-dessous non satisfait. **Aucune adoption d'une nouvelle classe ni modification de monolithe.**

## 3. Chaos ≠ bruit ≠ divergence
Chaque variante est calibrée sur 24 groupes CAL stochastiques (IID/AR), maximum des neuf scores temporels de chaos, rang inclusif au seuil .05, résolution ≥1/25. Les 40 stochastiques HELD et 60 chaotiques sont de nouveaux groupes; Hénon est réservé par famille. Couverture = score fini, et non garantie de validité de chaque champ.
| Variante | Fausses alertes IID/AR | Chaos détecté | Brier 4 labels |
|---|---:|---:|---:|
| Simple | 0/40 | 53/60 | .04719849 |
| all25 | 1/40 | 60/60 | .02332197 |
| 4 historique | 1/40 | 60/60 | .02344359 |
| 5 candidat complet | 1/40 | 60/60 | .02105176 |
| C4 historique (avec base) | 1/40 | 60/60 | .02241230 |
| C4 chaos candidate (avec base) | **0/40** | **60/60** | .01863744 |
| C3 historique (avec base) | **0/40** | **60/60** | .02830162 |
| C3 complexité candidat (avec base) | 0/40 | 54/60 | .03649129 |
| C5 qualification candidate (avec base) | 1/40 | 51/60 | .04210726 |

1/40 ⇒ taux 2,5%, borne Wilson supérieure .12882 > .10; complet 5 échoue précision. 0/40 ⇒ borne .08762, passe la porte locale. 60/60 ⇒ borne basse .93983. Aucun de ces modèles ne déclenche sur périodique/quasipériodique/croissance/switch dans ce banc, mais n20/famille seulement. C4 candidate avec **base commune** et trois valeurs a un résultat local très prometteur, incluant 20/20 Hénon. Son Brier est également inférieur à celui du modèle simple dans ce banc. Cependant, C3 historique avec base obtient les mêmes 0/40 et 60/60; un modèle simple déjà 53/60 et 0/40. La sélection du meilleur parmi les nombreux sous-modèles sur HELD serait post hoc; on ne promeut aucun modèle ou classe à partir de ce tableau. C5 ne se présente pas comme une classe de chaos, sa capacité de prédiction est secondaire, comme la qualification et l'abstention.

La pente MaxLyapunov F3 est positive pour **40/40 valeurs disponibles IID, 40/40 AR, 40/40 croissance exponentielle, 40/40 quasipériodique, 40/40 switch**, ainsi que les 40/40 disponibles de chaque map chaotique. Les 60 vues par famille viennent de 20 groupes et trois tailles; 20 absences restent des absences (périodique 60/60 absentes). Témoins analytiques/tangents : logistic r4 dérivée moyenne log absolu .68849–.69647, tent .64710, Hénon tangent fini .39870–.44735; croissance exponentielle construite .00218–.00787 mais pas chaos. Il est donc faux d'interpréter le signe de la pente locale comme preuve du chaos; le gain composite C4 vient de la représentation d'un ensemble et de sa base, non du signe seul.

## 4. Nuls appariés en taille et géométrie instrumentale
117 références distinctes, 39/famille (périodique, IID, AR); chacune vue aux mêmes 3 tailles et F3 m/tau. Les 29 champs mesurés, catégorie et disponibilité séparées. 1620 comparaisons groupe×taille×nul, **46 980 objets de rang**. p inclusif leave-one-out médiane absolue, résolution ≥1/40, valeurs absentes refusées, pas de p extrapolée. Comparaisons sous nul non générateur = contraste descriptif, PAS taux de faux positifs. Paramètres d'observation appariés en distribution, pas tous les supports internes égaux. Nuls non générateurs ne peuvent pas établir une loi du système. Exemples sur 20 HELD/groupes ×3 fenêtres (vues corrélées):
- IID vs IID, MaxLyapunov 0/40 rejet et 20 absences; PermEntropy 3/60; SampleEn 1/60.
- AR vs AR, MaxLyapunov 0/40; PermEntropy 1/60; SampleEn 0/60.
- Logistic vs IID, MaxLyapunov 40/40; PermEntropy 60/60; SampleEn 60/60, pourtant SpectralBeta 0/60.
- Hénon vs AR, MaxLyapunov 40/40; PermEntropy 60/60; SampleEn 40/60; TwoNN et LevinaBickel 60/60.
- Sinus vs sinus, SampleEn 6/60 et 4/60 TwoNN/LB; les nuls qualifiés ne sont pas automatiquement un feu vert global.
Les valeurs sont individuelles, non corrigées sur l'ensemble des 29 et 3 nuls; elles ne constituent pas des découvertes confirmatoires. Le test global opératoire ci-dessus est calibré séparément. Une éviction de champ faute de support ne se transforme ni en zéro ni en régime. Les rangs et leurs dénominateurs sont intégralement conservés.

## 5. Reproductibilité
Les fichiers du fit et du manifeste développement originaux sont identiques après récupération, mêmes graines. 27 groupes de résultats originaux effectivement imprimés sont identiques à ceux de la reconstruction, pas de hash original HELD disponible. Code et protocole exacts. Le script audit.py vérifie séparément les 537 identités, labels, poids et Brier, rangs CAL, contrôle préfixe sous remplacement suffixe, et les identités algébriques. Audit : 6444 labels, 315 contrôles de capacité égale, 1287 Brier, 360 produits scalaires indépendants, 25740 rangs CAL, six comparaisons préfixe/suffixe exactes. Les deux identités algébriques sont exactes 1611/1611 chacune. Deux rejeux sur mêmes graines TRAIN et HELD, octet à octet. Rapports JSON, manifeste, environnement et données synthétiques brutes fournis.
Pour rejouer, pointer TLOG_SOURCE vers la source V3.2.5 exacte, régler OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, MKL_NUM_THREADS=1. python run.py design ROLE, exécuter python run.py group ROLE FAMILLE INDEX DOSSIER pour les rôles 0→train, 1→cal, 3→null; python run.py fit (refuse HELD existant); vérifier les hashes du gel, créer held rôle2, python run.py evaluate; python audit.py et python compare_recovery.py. Chaque ZIP de partition a son manifeste propre. L'objectif est d'expliquer la contribution d'une partition candidate, non de modifier la théorie. Prochaine étape : réplication indépendante sur des systèmes de chaos/noise plus difficiles, autre méthode de pénalisation et taille physique; garder une classe NUL d'évaluation plutôt qu'une nouvelle classe de régime sans preuve.
