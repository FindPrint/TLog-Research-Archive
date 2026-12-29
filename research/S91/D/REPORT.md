# S91-D — Dimension, deux couplages mesurés et falsification hors modèle

## Périmètre et gel
Banc mathématique entièrement synthétique, sans mesure physique externe. Q4, S3 et M5 imposent les références 4, 3 et 5 dans des formes normales réduites, pas des Hamiltoniens observés. La réserve D=2,4,6,8,10 et b=1,5;3;6;12;24 n'a été consultée qu'après sauvegarde privée et relecture exacte du gel DEV (299 048 octets, SHA-256 a877f10f502f9345efc024f8e1dabd158d0281550fe2e0e6f9bf111327df8ac0). V3.3.2 reste inchangée.

## 1. Deux canaux auxiliaires et contrat déclaré
du/dt = [(r−D) − γv + ηz + κvz − h − χ(t)v]u − au², avec t = ln(b), b = L/L₀ et a=0,20.

Les canaux v,z évoluent sous interactions avec u et entre eux. Leur bruit et leur canal de mesure sont distincts du canal u cible; leurs états ne sont pas supposés statistiquement indépendants. Les mesures v,z sont positives et bruitées sur 65 positions du chemin d'échelle; le test principal utilise les 33 positions imbriquées. La vraie valeur cible −ln(u_final/u_initial) n'entre pas dans les prédicteurs. La disponibilité des deux flux le long du chemin est un contrat de prédiction conditionnelle, pas une anticipation causale d'un futur non mesuré.

Les 45 mondes-familles DEV (5 D × 3 réplications × trois familles) fournissent 225 réponses à cinq tailles. La réserve a 90 mondes-familles et 450 réponses, dont trois nouveaux mécanismes transférés depuis Q4 : terme produit vz, crossover de γ selon l'échelle, et offset de dérive caché h=0,6. Les trois autres familles ont également une nouvelle évolution des flux auxiliaires. Tous les ajustements r,γ,η, alternatives de taille, réduction de canaux, Ridge flexible et candidat produit sont estimés uniquement sur DEV; les références fixes réajustent seulement leurs coefficients de couplage sur DEV.

Les portes demandent un gain de RMSE ≥5 % et la borne inférieure positive du gain MSE bootstrap par monde (20 000 tirages). Les 15 mondes/famille sont l'unité d'incertitude, pas les positions individuelles. Il s'agit d'intervalles descriptifs sans correction de multiplicité.

## 2. Références calibrées

| Mécanisme DEV | r déclaré | r ajusté | γ ajusté | η ajusté |
|---|---:|---:|---:|---:|
| Q4 | 4 | 3,99814 | 0,63803 | 0,44054 |
| S3 | 3 | 2,98870 | 0,44324 | 0,65770 |
| M5 | 5 | 5,00942 | 0,76389 | 0,34638 |

La référence unique sur trois familles donne r=3,53239, γ≈0, η≈0,58437 : elle absorbe les différences de mécanisme. En remplaçant D par d LB estimé indépendamment, le r ajusté devient 3,65396 / 1,81963 / 4,44542 et les coefficients se déforment. Cette déformation n'est pas une nouvelle constante physique.

### RMSE réservées des trois mécanismes connus
| Modèle | Q4 | S3 | M5 |
|---|---:|---:|---:|
| r2 fixe | 1,26773 | 0,49416 | 2,32038 |
| r3 fixe | 0,43474 | 0,02594 | 0,70268 |
| r4 fixe | 0,02243 | 0,49868 | 0,31276 |
| r5 fixe | 0,48779 | 1,65135 | 0,02117 |
| r8 fixe | 4,90159 | 6,22795 | 3,12655 |
| Log dual, r calibré | 0,02245 | 0,02582 | 0,02123 |
| Seulement v | 0,17738 | 0,26572 | 0,12266 |
| Seulement z | 0,23066 | 0,16505 | 0,34726 |
| Scalaire (ni v ni z) | 0,27736 | 0,26891 | 0,40942 |
| Candidat dual + produit appris DEV | 0,02312 | 0,02585 | 0,02134 |
| LB substitué à D | 1,17750 | 1,30493 | 1,03578 |
| Référence commune | 0,22451 | 1,24256 | 1,54981 |
| Ridge flexible observable | 0,72227 | 0,79833 | 0,96178 |

Les références correctement déclarées et calibrées sont indiscernables aux portes de gain. Le r4 n'est pas adapté à S3 et M5. Les quatre alternatives de loi de taille (linéaire, racine, saturante, quadratique; même ancrage à b=2) sont dépassées dans chacune des familles. Le succès est attendu car le générateur est log-échelle. Il n'est pas une preuve de l'universalité de TLog.

## 3. Falsification hors famille, malgré la victoire relative
| Nouveau mécanisme Q4 (r=4 réel inchangé) | Q4 dual transféré | Dual + produit DEV | Contrôle structurel déclaré | Ridge transférée |
|---|---:|---:|---:|---:|
| Produit vz | 0,43684 | 0,43668 | 0,02854 | 1,27965 |
| Crossover de couplage | 0,24365 | 0,24307 | 0,02668 | 0,93974 |
| Offset caché | 1,08969 | 1,08903 | 0,02730 | 0,70541 |

Les contrôles structurels sont des **oracles déclarés** : ils transfèrent les mêmes paramètres r,γ,η mais injectent le terme générateur nouveau avec coefficient connu (produit 0,65, crossover 0,55, offset 0,6). Ils ne sont ni appris ni sélectionnés à l'aveugle et ne démontrent pas que le pipeline peut découvrir ces interactions.

Les quatre comparaisons de taille continuent pourtant de favoriser le mauvais modèle log transféré sur chacune des trois nouvelles familles (24/24 portes de taille sur les six familles). Une victoire relative n'indique donc pas une bonne spécification. Dans l'offset caché, r2 fixe avec ses coefficients ajustés DEV donne 0,59151, meilleure que r4 fixe 1,09015; Ridge 0,70541. La référence vraie reste 4. Un meilleur classement parmi mauvais modèles ne permet pas de déplacer le seuil ni d'annoncer une découverte.

Le design normalisé des trois colonnes de dérive t, −∫v et +∫z possède rang 3 sur chacune des six familles et un nombre de condition de 7,80 à 10,89. Ce rang complet local n'exclut pas l'absence d'une interaction ou une variable non modélisée. Les trois nouvelles familles montrent effectivement un défaut structurel malgré ce rang. Les comparaisons globales restent descriptives et ne valident pas une loi universelle.

## 4. Témoins exacts et non-identifiabilité
- Référence compensée : D=3, (r,h)=(4,0,6) et (3,−0,4) donnent tous deux r−D−h=2/5. Même équation et mêmes conditions initiales, même u. Le flux seul ne distingue pas r et h même avec D connu. Un offset négatif est une possibilité mathématique signée, pas une mesure physique observée.
- Colinéarité : si v=z, (γ,η)=(7/10,1/5) et (6/5,7/10) donnent le même effet net −v/2. Les coefficients individuels nécessitent une intervention différenciée.
- Perturbations opposées, même réponse : pour γ=3/5, η=2/5, augmenter Δv=2/3 ou diminuer Δz=−1 produit Δdérive=−2/5. Augmenter simultanément v de 2/3 et z de 1 annule exactement la dérive. Une contradiction ne suffit pas à attribuer le mécanisme; absence de changement ne signifie pas absence d'interactions.
- Dimension variable : d_eff(t)=3+0,8t autour de r4 donne tension intégrée −t+0,4t². Sur t=0,1,2,3, le calcul scale_tension du moteur donne signes locaux −0,6,+0,2,+1 et cumul +0,6. Il mesure une croissance relative, non un confinement physique.

Ces contre-exemples C8 sont exacts. C7/C8 servent de conditions d'observabilité; aucun enchaînement H8 ni aucune classe physique n'en découle automatiquement.

## 5. Sensibilités ×2/÷2 et distinction n/D/b/w
Sur d=5,25 et n=256, T_log autour de 4 vaut 6,93147; n÷2 donne 6,06504, n×2 donne 7,79791. L'incrément ±(d−4)ln2=0,86643 est mécanique sans changement du système. Le signe reste positif. Changer l'effectif ne revient pas à changer la taille physique b.

| Géométrie (15 nuages réservés indépendants) | LB MAE | TwoNN MAE |
|---|---:|---:|
| 128 points uniques | 1,02679 | 1,02947 |
| 256 points uniques | 0,87204 | 0,78826 |
| 512 points uniques | 0,76076 | 0,62169 |
| 512 lignes issues de 256 points dupliqués | 15/15 NON ESTIMABLE | 15/15 NON ESTIMABLE |
| 512 lignes issues de 128 points répétés 4 fois | 15/15 NON ESTIMABLE | 15/15 NON ESTIMABLE |

Les copies ne sont pas comptées comme observations supplémentaires. Le support unique est connu par construction, ce n'est pas un n_eff statistique universel. À D4 LB n512 donne 3,85678 et TwoNN 3,87580; à D10 LB 8,29208 et TwoNN 8,64461. La substitution d'une d géométrique doit être justifiée indépendamment.

| Mécanisme | 17 positions (34 mesures v,z) | 33 (66) | 65 (130) | Demi-fenêtre (33 + nouvelle u_mid) |
|---|---:|---:|---:|---:|
| Q4 | 0,02306 | 0,02245 | 0,02266 | 0,02901 |
| S3 | 0,02601 | 0,02582 | 0,02575 | 0,02539 |
| M5 | 0,02228 | 0,02123 | 0,02141 | 0,02865 |
| Produit | 0,43762 | 0,43684 | 0,43705 | 0,18603 |
| Crossover | 0,24319 | 0,24365 | 0,24353 | 0,16631 |
| Offset caché | 1,08846 | 1,08969 | 1,09002 | 0,56174 |

Les trois densités de mesure sont imbriquées dans le même chemin d'échelle. Augmenter n à b fixé ne résout pas le défaut structurel. La demi-fenêtre w=ln(b)/2 change le chemin, l'initiale et le coût u; ce n'est pas un duel à coût égal. À nombre de positions fixé, doubler effectivement b de 3 à 6,12,24 accroît l'erreur de l'offset caché de 0,62678 à 0,98390,1,31869,1,66653; le crossover de 0,06012 à 0,20096,0,31313,0,39254. La croissance cumulative de l'erreur de modèle appartient au rapport d'échelle déclaré, non au ln(n) d'un effectif.

## 6. Conclusion
La véritable priorité n'est pas une nouvelle classe ou une nouvelle référence, mais les conditions indépendantes permettant d'identifier r et les interactions. Il faut des interventions différenciées et des mesures de termes jusque-là cachés, puis des données physiques réellement indépendantes. La référence 4 reste conditionnelle; l'augmentation du nombre de mesures ne répare ni le modèle manquant ni la non-identifiabilité. Aucun changement moteur ni adoption générale justifiés. Le modèle H8 reste distinct et non linéaire.

Bilan des portes descriptives : 76/111 comparaisons passent, dont 24/24 alternatives de taille. Cela ne compense pas les échecs de transfert des trois nouvelles familles.

## Intégrité et rejeu
Les 258 contrôles d'audit indépendants passent. Les cinq fichiers JSON (ajustements, résultats et données synthétiques DEV; résultats et données synthétiques HELD) sont reproduits à l'octet près par régénération complète, y compris les nuages et leurs doubles, les chemins d'ODE, les données bruitées, les régressions et les comparaisons figées. Le graphique est une représentation descriptive, pas une nouvelle source d'information. Le jeu synthétique et le générateur sont intégralement disponibles dans l'archive; aucun fichier privé ni monolithe modifié n'y est joint.
