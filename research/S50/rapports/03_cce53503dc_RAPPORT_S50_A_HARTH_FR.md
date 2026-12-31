# S50-A/B — Audit exploratoire HARTH : regroupements, C4 et rang des contrastes

**Aucun nouveau sujet ni nouvelle réserve.** Les 7 participants DEV et 15 participants HELD de S49 sont réutilisés, résultats déjà connus. Cette réanalyse ne modifie ni les critères S49 ni son verdict. Les données brutes et la vidéo ne sont pas réauditées. Le monolithe universel reste V3.0.1, inchangé.

## 1 — Reproduction indépendante de la note fournie

Les 15 scores archivés sont reproduits exactement, écart maximal 0.0. Les six modèles historiques réentraînés donnent un écart maximal de prédiction 1.55e-15. Registre 29 champs, 72 colonnes physiques, 140 colonnes parents après encodage des deux capteurs.

| Résumé C4 | DEV, zéros exacts | HELD, zéros exacts |
|---|---:|---:|
| S49 indicatrices incluses | 159/162 | 343/354 |
| Numérique seulement | 0/162 | 0/354 |

Les affirmations numériques de la note utilisateur sont reproduites aux précisions publiées, y compris les variantes m4, les fréquences 23/99, 98/99 et 94/99, ainsi que les 6/20 graines et la médiane numérique 17/20.

Le zéro n’est pas un état nul physique. Les six indicatrices par capteur dominent fréquemment la médiane (10 valeurs numériques et 6 indicatrices par capteur). Environ 97 % des trois contrastes avec C4 correspondent simplement aux trois autres médianes.

| Représentation | Ridge MAE | ExtraTrees graine 4903 MAE |
|---|---:|---:|
| Base physique | 0.137445 | 0.121609 |
| Base + 29 champs | 0.125517 | 0.116287 |
| Parents + 4 médianes | 0.122527 | 0.115614 |
| Parents + 6 contrastes | 0.121079 | 0.113687 |
| Parents + 6 contrastes, m4=0 | 0.120857 | 0.113688 |
| Parents + 6 contrastes, m4 numérique | 0.122521 | 0.111442 |
| Parents + 3 contrastes indépendants C12/C13/C14 | 0.121976 | 0.114549 |
| 6 contrastes seuls | 0.191246 | 0.164921 |
| Base physique + 6 contrastes, sans 29 champs | 0.137504 | 0.119737 |

Gain apparié du modèle avec six contrastes face aux parents (bootstrap descriptif 10 000 personnes avec remise, graine 4904) :
- ridge : 0.004438, IC [0.001620, 0.007525], 10/15 personnes améliorées.
- trees : 0.002600, IC [-0.001131, 0.006875], 8/15 personnes améliorées.

## 2 — Test de rang et pénalité de Ridge

Rang DEV 3, HELD 3. Les six contrastes sont déterminés par trois relations indépendantes. Après centrage et réduction des six colonnes, la projection orthonormée SVD fondée sur DEV conserve la métrique de pénalité de Ridge : MAE 6 colonnes 0.121079, MAE 3 coordonnées 0.121079, écart de prédiction maximal 1.04e-14. La base naïve à trois différences restandardisées donne un autre résultat car elle change la pénalisation. Ce contrôle démontre une équivalence numérique et géométrique, pas une preuve physique.
Les six contrastes étant une fonction déterministe des champs parents et de paramètres appris sur DEV, ils ne fournissent aucune observation indépendante supplémentaire. Les résultats sur des arbres peuvent refléter des découpages différents et la graine, pas une augmentation de l’information mutuelle conditionnelle.

## 3 — Comparaison à des regroupements témoins

Les tailles de classe et les repères manquants/catégoriels restent inchangés ; tous les modèles partent des mêmes colonnes parents. La variante primitive maintient SpectralBeta/SpectralR2/SpectralDimension/SpectralDimensionBruteInfo/SpectralRegime ensemble en C4 et force les paires DFA_Dim/Hurst et MultifractalDeltaAlpha/SingularityFmax ensemble. Ces familles n’épuisent pas les dépendances, notamment celles du plongement. La contrainte de temps a fixé avant calcul primitif 99 partitions à la graine 4903 et les 12 premières partitions à 20 graines ; le tableau précise ce dénominateur. La correction du regroupement de MFA_Dim est documentée avant l’exécution des témoins primitifs. Les témoins ne sont pas échangeables au sens statistique, leurs fréquences sont uniquement descriptives.

| Famille | Modèle | MAE C1–C4 | Médiane témoins | Témoins ≤ C1–C4 |
|---|---|---:|---:|---:|
| random | Ridge | 0.121079 | 0.123500 | 23/99 |
| random | ExtraTrees 4903 | 0.113687 | 0.110798 | 98/99 |
| random | ExtraTrees moyenne 20 graines | 0.115945 | 0.114363 | 94/99 |
| primitive | Ridge | 0.121079 | 0.122982 | 29/99 |
| primitive | ExtraTrees 4903 | 0.113687 | 0.110585 | 95/99 |
| primitive | ExtraTrees moyenne 20 graines | 0.115945 | 0.113810 | 12/12 |

Sur les graines 4903–4922, les contrastes S49 battent les parents dans 6/20 cas. Moyenne parents 0.113198, contrastes historiques 0.115945, m4 numérique 0.114329. La version numérique bat S49 sur 17/20 graines. Les graines ne sont pas des sujets supplémentaires.

## 4 — Ablations des 11 champs C4, disponibilité et contribution du résumé

Tous les résultats sont exploratoires, graine 4903 pour ExtraTrees. Colonnes : champ seul ajouté à la base, champ retiré des parents, masque de disponibilité seul ajouté à la base, champ supprimé de la médiane numérique C4 mais conservé dans les parents. Aucun tri post hoc des champs et aucune adoption individuelle.

| Champ | + champ Ridge / ET | − champ parents Ridge / ET | + masque Ridge / ET | − champ résumé C4 numérique Ridge / ET |
|---|---:|---:|---:|---:|
| Hurst | 0.132083 / 0.118674 | 0.125892 / 0.111832 | 0.137445 / 0.120550 | 0.122594 / 0.111696 |
| HurstRS_Raw | 0.139098 / 0.118108 | 0.125271 / 0.112058 | 0.137445 / 0.120550 | 0.122502 / 0.111389 |
| MaxLyapunov | 0.136195 / 0.118304 | 0.126683 / 0.112319 | 0.137445 / 0.120550 | 0.122909 / 0.111714 |
| MultifractalDeltaAlpha | 0.137123 / 0.119287 | 0.124900 / 0.112143 | 0.137445 / 0.120550 | 0.122646 / 0.111836 |
| SampleEn | 0.136903 / 0.117309 | 0.126119 / 0.112386 | 0.137445 / 0.120550 | 0.122145 / 0.111843 |
| SingularityFmax | 0.134645 / 0.117910 | 0.127439 / 0.112213 | 0.137445 / 0.120550 | 0.122239 / 0.111622 |
| SpectralBeta | 0.143390 / 0.119207 | 0.125259 / 0.111196 | 0.137445 / 0.120550 | 0.122506 / 0.110979 |
| SpectralDimension | 0.137685 / 0.120924 | 0.123620 / 0.110014 | 0.137380 / 0.120924 | 0.122502 / 0.111613 |
| SpectralDimensionBruteInfo | 0.143390 / 0.118190 | 0.125259 / 0.108363 | 0.137445 / 0.120550 | 0.122604 / 0.111176 |
| SpectralR2 | 0.137767 / 0.118199 | 0.123115 / 0.110815 | 0.137445 / 0.120550 | 0.122538 / 0.111548 |
| SpectralRegime | 0.137498 / 0.119661 | 0.128860 / 0.115022 | 0.137445 / 0.120550 | 0.122521 / 0.111442 |

Base physique + toutes disponibilités C4 : Ridge 0.137380, ET 0.117240. Base physique + C4 brute : Ridge 0.136396, ET 0.117496.
Le contrôle de disponibilité C4 seul est légèrement meilleur qu’une vraie C4 sous ExtraTrees à la graine 4903. Même les deux masques constants (par capteur) de Hurst, HurstRS_Raw et MaxLyapunov donnent une MAE ET 0,120550 au lieu de 0,121609 baseline, alors que Ridge ne change pas. L’ajout de colonnes constantes peut modifier le mécanisme aléatoire de sélection des caractéristiques, sans information nouvelle.
Les contributions peuvent être redondantes et les ablations dépendre de l’encodage. Les résultats individuels ne constituent pas une validation de causalité ni une recherche confirmatoire d’un nouveau mécanisme.

## 5 — Conclusion et suite

La pathologie de la médiane historique est confirmée, mais la remplacer par une médiane numérique n’est pas une garantie d’amélioration stable. La géométrie de pénalisation explique pourquoi un résumé déterministe peut améliorer Ridge. Les regroupements témoins et la sensibilité aux graines empêchent d’attribuer en toute rigueur le gain au découpage théorique C1–C4. Il faut une nouvelle réserve indépendante et des règles gelées pour vérifier toute représentation candidate ; les capteurs ou échelles supplémentaires doivent être comparés à coût d’acquisition égal. Aucun changement du monolithe et aucune adoption rétroactive.

## 6 — Reproductibilité et périmètre

Rejeu du noyau et des ablations à l’octet près : True. 99 partitions de chaque famille régénérées et agrégats recalculés exactement ; trois partitions par famille réentraînées avec les graines prévues, écarts documentés dans verification.json. Les 198 partitions sont conservées ; seules les 6 partitions prévues ont été réentraînées une deuxième fois. L’analyse ne charge aucun modèle sérialisé.
Les données individuelles dérivées de S49 restent privées, les sorties agrégées, protocole, code et empreintes sont séparés. Aucun résultat n’est annoncé sur une source nouvelle.
