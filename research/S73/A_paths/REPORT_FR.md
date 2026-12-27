# S73-A — acquisition complémentaire et chemins continus non linéaires
**Campagne synthétique prospective, aucune modification du monolithe.** V3.2.5 exacte e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Protocole/code et faisabilité DEV gelés avant TRAIN/CAL. 238 entrées de développement scellées, FIT.json exact f32f3ba5c678187ca9cb5f32c27191dd8277255a8df8b2ac76266f47f00e965e; checkpoint privé confirmé par relecture octet à octet AVANT création HELD. Aucun réglage après réserve. Pas d'expérience matérielle ni prétention de phase universelle.

## 1. Design indépendant, vérité et budget
443 groupes indépendants (120 TRAIN,118 CAL,205 HELD), 498 trajectoires dont 55 groupes à deux branches alias. Sept familles : oscillateur harmonique stable de faible amplitude, même dynamique avec dérive instrumentale, Duffing à doubles puits, potentiel quartique confinant, force oscillante, force potentielle/commande à activation retardée avec alias exact du passé, et pendule amorti réservé hors TRAIN/CAL. Le pendule a été inclus dans le DEV de faisabilité (rôle distinct), donc **transfert de famille hors ajustement**, pas une famille inconnue de la conception. L'essai DEV initial sans activation retardée ne fournissait aucun passage futur dans trois familles et trop d'états déjà au-dessus; cette faiblesse du design a été corrigée AVANT gel, sans utiliser TRAIN/CAL/HELD. Résultats DEV finaux archivés.
Les familles sont des équations différentielles x'=v, v'=-γv−V'(x)+g(t)z(t), intégrées RK4 dt=.01. Vérité de D : premier x≥1 futur à cette grille numérique, pas certificat de trajectoire continue exacte. C : |v|≥.8 avant première entrée D dans fenêtre future, défini seulement si D se produit; pas une classe physique ni une nécessité par continuité de x. Les cas déjà au-dessus de D à cutoff sont non à risque, exclus explicitement. Absence de passage avant horizon est une censure à droite, pas absence éternelle de transition. Délai restreint normalisé si aucune entrée avant horizon =1. 
Trois durées passées/futures 1.28/2.56/5.12 (h64/128/256 mesures base aux slots pairs, dt .01 et cadence .02), neuf croisements. Chaque modèle reçoit exactement 2h observations scalaires de même durée et coût unitaire supposé égal :
- REDUNDANT : base x + deuxième mesure x indépendamment bruitée au même slot, fusion simple moyenne.
- INTERLEAVED : base x + h mesures x aux slots impairs intercalés, fusion simple séquence chronologique complète.
- INDEPENDENT : base x + h mesures d'une **commande/force potentielle z** déclarée, pas nécessairement force mécanique appliquée (g=0 pendant préfixe alias). Les flux restent séparés et ne sont pas additionnés en unités hétérogènes.
Il s'agit d'un modèle de coût d'acquisition abstrait, pas prix réel d'un capteur. Le capteur z donne accès à une information différente, ce n'est ni une contradiction calculée à partir de x ni une preuve de causalité dans un domaine extérieur. Dans les paires alias, les préfixes x bruités et redondants/intercalés sont exactement identiques; commande z opposée, inactive jusqu'au cutoff, peut expliquer des futurs différents. 

F3 m6/tau2 sur quatre flux uniques par h/trajectoire; 5976 batteries et 173304 champs. Le registre 29 numérique/catégoriel et état de qualification conservé, trois alias numériques retirés pour modèle ALL25, catégorie et masks à part, pas d'agrégation des ancres. H4 historique 7/5/6/11; H5 hypothétique selon **S71-C** (5/4/7/3/10): C1 curve, C2 géométrie CorrelationD2/InformationD1/TwoNN/LB, C3 complexité (PCA95/LocalPCA/Graph/MFA/LZ76/Visibility/Fisher), C4 témoins MaxLyapunov/PermutationEntropy/SampleEn, C5 DFA/spectral/Hurst/RS/multifractal. C5 est un groupe de qualification, jamais régime. Cette cartographie diffère de celle de B-R1 et des autres bancs; aucune réassignation du registre. 23 variantes par arme, tous ajouts/retraits de groupes, mêmes poids numériques globaux 1. Régression df6 par sortie, intercept libre, standardisation TRAIN seule, dispersion faible refusée. Modèles de score limités à cette représentation. Les sorties waypoint/délai secondaires, assignées indépendamment, censures maintenues. 621 fits multi-sortie (23×3×9), 428490 sorties HELD (621×230×3), non indépendantes entre horizons/modèles.

## 2. Résultat principal : l'observation complémentaire, pas la multiplication des estimateurs
Sur 205 HELD groupes, 230 trajectoires. 226 à risque aux trois horizons; quatre déjà au-dessus du seuil (refus). 25/59/69 passages selon horizon, parmi eux 24/53/61 avec waypoint C (donc 1/6/8 chemins D sans C). Ce sont propriétés de ces équations et seuils; la voie C n'est pas mécaniquement imposée par x franchissant D. Les paires et répétitions temporelles ne sont pas des groupes indépendants. Passage primaire Brier moyen sur neuf grilles, moyenne branches puis groupe, censure exclue. 

| Acquisition | Simple | +masques/catégorie | +25 numériques uniques | H4 | H5 |
|---|---:|---:|---:|---:|---:|
| Redondante | .152668 | .152668 | .151047 | .151064 | .151119 |
| Intercalée | .142822 | .142822 | .141617 | .141631 | .141686 |
| Commande indépendante | **.067798** | .067798 | .068861 | .068875 | .068831 |

| Duel gelé | Gain absolu Brier | IC95 groupe | Holm | Gain pendule transfert | Porte finale |
|---|---:|---|---:|---:|---|
| Commande SIMPLE / REDUNDANT SIMPLE | **+.084870** | [.077938,.091673] | 2.16e−23 | +.149924 | échec |
| Intercalé SIMPLE / REDUNDANT SIMPLE | +.009846 | [.007012,.012905] | .00003813 | +.016432 | échec |
| Commande ALL25 / Commande META | −.001062 | [−.001314,−.000804] | ≈1 | −.002281 | échec |
| Commande ALL25 / REDUNDANT ALL25 | +.082186 | [.075377,.088738] | 8.37e−23 | +.145921 | échec |

**L'acquisition complémentaire a un gain local fort à budget égal**, plus de 55% de réduction relative de Brier simple, IC positif, avantage dans chacune des 7 familles y compris transfert pendule. Le même gain est retrouvé avec les 29 champs dédupliqués, mais ces champs n'apportent pas de gain propre au-delà des masques dans l'arme indépendante (dégradation). H4/H5 diffèrent de seulement ~.000044 pour commande et inversent le sens dans les deux autres armes. Le gain ne démontre donc ni une nouvelle classe ni un apport spécifique TLog/contradictions. Les 4 portes finales restent en échec car FPR précision ci-dessous; l'intercalé manque également de peu le minimum .01. Les 23 variantes et tous les horizons restent disponibles, sans sélection a posteriori. 
Résultats secondaires au passé long/futur long, délai restreint MAE simple redondant .28175, intercalé .27527, indépendant .15430; Brier waypoint conditionnel .11135/.09602/.08710 sur 69 passages (61 waypoint positive); puissance limitée pour chemins sans C, pas de seuil adopté.

## 3. Calibration globale et limites
CAL 78 groupes nuls indépendants; score maximal de passage sur neuf grilles et branches, rang inclusif p≥1/79, alpha .05. HELD : 40 stables,40 dérive instrumentale,69 groupes avec passage vrai à horizon long; quatre groupes hors risque. 
| Acquisition simple | FPR stable | FPR dérive | Power |
|---|---:|---:|---:|
| Redondante | 2/40 | 0/40 | 65/69 |
| Intercalée | 3/40 | 0/40 | 67/69 |
| Commande indépendante | **1/40** | **0/40** | **69/69** |

Pour indépendant, 1/40 ⇒ taux 2.5%, borne Wilson supérieure .12882 > .10 préfixée. 0/40 ⇒ borne .08762. Tous modèles principaux échouent la précision FPR, malgré pouvoir élevé. **Aucune adoption d'une règle d'alerte**; un gain de score est une autre propriété que la certification des faux positifs. Si l'utilisateur veut poursuivre, conserver le gain comme hypothèse et répéter sur davantage de groupes nuls, sans ajuster le seuil sur cette réserve. Les observations simulées avec dérive n'engendrent pas d'alerte ici; pas de généralisation à toute dérive.

## 4. Témoins d'alias et information nouvelle
Tous les 25 groupes alias HELD ont deux branches x-passé identiques et commande différente. À long horizon les 25/25 paires ont des cibles de passage opposées. Toute règle sur x seul doit donner même score aux deux branches : Brier moyen ≥.25 (étude équilibrée, pas borne universelle sur tous cas). Les 225 paires par grille/arm x-seul ont prédictions identiques exactement, tous modèles. Le bras indépendant peut les distinguer (différence de score maximale .998, dépend de commande). Brier moyen sur ces 25 groupes alias, mêmes acquisitions :
| Futur | Redondant SIMPLE | Intercalé SIMPLE | Indépendant SIMPLE |
|---|---:|---:|---:|
| 64 | .231407 | .216192 | .132228 |
| 128 | .265427 | .257006 | .028567 |
| 256 | .264721 | .258614 | .023753 |

Au futur64 seules 15/25 paires sont opposées; la borne .25 ne s'applique pas à toutes les paires sur ce court horizon. Aux deux autres, les 25 sont opposées. L'acquisition z révèle une commande déjà mesurée avant activation; ce n'est pas une force appliquée avant cutoff, ce qui est essentiel à l'interprétation. Le résultat illustre l'identifiabilité sous information complémentaire et ne preuve pas que n'importe quel capteur tiers résout un problème réel.

## 5. Intégrité, rejeu et reproduction
Source/protocole et fit scellés, DEV/CAL séparés du HELD, backup durable avant HELD confirmé. Audit indépendant : 31 432 assertions, 7470 empreintes de trajectoire/observations/flux, 5976 contrôles de cible, 55 paires alias, 621 métriques de score, 81 contrôles de capacité égale, df passage 5.999999999999898 à 6.000000000000106. Les 443 groupes et 5976 batteries sont vérifiés par audit indépendant des labels, budget 2h, hashes de trajectoire/observation et valeurs d'acquisition. Préfixes réels numériques archivés, trajectoires futures/latent et observation complète régénérables depuis graines, paramètres et SHA. Les 29 valeurs/status/types et warnings conservés; support détaillé peut être régénéré avec source exacte. L'avertissement Mean of empty slice pendant évaluation concerne les groupes où waypoint est entièrement censuré; les résultats non estimables restent null dans JSON (aucun zéro imputé). Deux rejeux de groupes identiques octet à octet, pas de nouvelles réalisations.
Pour reproduire, pointer TLOG_SOURCE vers la V3.2.5 exacte, fixer OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, MKL_NUM_THREADS=1. Générer les groupes du protocole avec python run.py group ROLE FAMILLE INDEX DOSSIER (train/cal), python run.py fit avant création held puis vérifier FIT_FROZEN; held rôle2, python run.py evaluate, python audit.py. Tous fichiers de fit et prédictions JSON sans pickle. Aucun changement des textes théoriques, du code ni de la taxonomie. 
