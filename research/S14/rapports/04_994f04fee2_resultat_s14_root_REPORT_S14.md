# TLog V2.5 – F25-S14 : loupe native des quatre classes et observabilité
**Campagne mixte : exploration native avant/après seuil, test prospectif apparié des lacunes, pilote physique FIUMARGDB.** 22 décembre 2026.
Le monolithe S13 et le noyau original sont conservés octet par octet, ainsi que les deux textes théoriques embarqués. L'empreinte du TLog.txt externe historique n'a toujours pas été résolue. Rien n'est adopté ni publié sur la base d'une sélection après résultats.
## 1. Loupe native synthétique – quatre classes
Neuf trajectoires 512 points : contraction a<1, neutralité a=1 (pas la criticité thermodynamique), expansion a>1, témoin IID, trois transitions instrumentées à t=256, Lorenz et son IAAFT. La contraction, neutralité, expansion et témoins de bruit/chaos ne sont PAS des labels automatiquement égaux aux classes théoriques C1/C2/C3/C4. C4 demeure référence de robustesse, non classe de vérité du chaos.
270 orientations brutes avec seuil global/local et 19 substituts lisses par orientation; réexécution complète exacte : True. Pour chaque cas on conserve toutes les colonnes contrôle→cible et l'inverse, en distinguant axe trié et chronologie. 270 scores bornés S11 et 270 diagnostics non pondérés au même seuil native enregistrés. Deux vues sont séparées : référence fixe 256 et seuil global détecté, 128 points par côté si disponibles, 40 minimum.
| Cas | Vérité : transition | Seuil natif temporel | Verdict natif exploratoire | p empirique |
|---|---:|---:|---|---:|
| CRIT_DIV | 256 | 472 | NON | 0.8 |
| CRIT_neutre | aucune | 358 | SOLIDE | 0.05 |
| DIV_instable | aucune | 472 | NON | 0.5 |
| NULL_Lorenz | aucune | 60 | NON | 0.8 |
| NULL_Lorenz_IAAFT | aucune | 459 | NON | 0.65 |
| NULL_iid | aucune | 48 | NON | 1.0 |
| SAT_CRIT | 256 | 276 | FRAGILE | 0.05 |
| SAT_DIV | 256 | 457 | SOLIDE | 0.05 |
| SAT_stable | aucune | 112 | NON | 0.95 |

Le seuil optimal de séparation peut être très différent du changement réel et un processus neutre sans rupture reçoit un verdict SOLIDE historique. SAT→DIV : 457 au lieu de 256. SAT→CRIT : 276. CRIT→DIV : 472. Les valeurs historiques SOLIDE/FRAGILE n'ont pas valeur de confirmation (p plancher .05, 19 nuls, nombreux tests). Pas d'alerte prospectivement datée.
**Voie 1 (F1)**, toutes 36 phases, 1044 champs bruts, 141/144 diagnostics disponibles. F1 label sur les 18 phases fixes : {'criticité': 1, 'saturation': 17}; sur 18 phases centrées sur seuil exploratoire : {'divergence': 3, 'saturation': 15}. F1 n'est pas une classification physique.
| Cas | Côté | F1 | T_log | C1 plancher | C2 soutien | C3 LB | C4 d spectral qualifié | C4 témoin Hurst |
|---|---|---|---:|---:|---:|---:|---:|---:|
| SAT_stable | fixed_pre | saturation | -11.9612 | 1.9163 | 2.3736 | 5.9903 | N/A | 0.0837 |
| SAT_stable | fixed_post | saturation | -12.1407 | 1.8430 | 2.2582 | 5.9433 | N/A | 0.9900 |
| CRIT_neutre | fixed_pre | saturation | -12.0359 | 1.6162 | 2.0363 | 3.5473 | 1.7172 | 0.4237 |
| CRIT_neutre | fixed_post | saturation | -10.8383 | 1.6458 | 2.0721 | 2.9020 | 1.6905 | 0.3542 |
| DIV_instable | fixed_pre | saturation | -9.9807 | 1.0759 | 4.1213 | 1.2633 | N/A | 0.9683 |
| DIV_instable | fixed_post | criticité | -0.7345 | 1.0755 | 12.3766 | 1.2603 | N/A | 0.9738 |
| NULL_iid | fixed_pre | saturation | -11.9970 | 2.0190 | 2.3995 | 7.1051 | N/A | 0.5841 |
| NULL_iid | fixed_post | saturation | -11.7766 | 2.0247 | 2.3123 | 6.5910 | N/A | 0.5242 |
| SAT_CRIT | fixed_pre | saturation | -10.7754 | 1.8626 | 2.2480 | 5.1619 | N/A | 0.1374 |
| SAT_CRIT | fixed_post | saturation | -10.8013 | 1.4678 | 2.3655 | 3.3159 | 1.7392 | 0.5594 |
| CRIT_DIV | fixed_pre | saturation | -12.6718 | 1.5942 | 2.4716 | 4.3132 | 1.4330 | 0.5038 |
| CRIT_DIV | fixed_post | saturation | -11.1328 | 1.0768 | 2.6650 | 1.3231 | N/A | 0.9765 |
| SAT_DIV | fixed_pre | saturation | -11.9136 | 1.9526 | 2.4481 | 5.8971 | N/A | 0.0474 |
| SAT_DIV | fixed_post | saturation | -10.4367 | 1.7628 | 2.3334 | 4.1817 | N/A | 0.2372 |
| NULL_Lorenz | fixed_pre | saturation | -10.1865 | 1.7073 | 1.7346 | 2.0664 | N/A | 0.2927 |
| NULL_Lorenz | fixed_post | saturation | -7.8842 | 1.9900 | 1.7463 | 2.5113 | 1.7663 | 0.0100 |
| NULL_Lorenz_IAAFT | fixed_pre | saturation | -10.1490 | 1.7868 | 2.0452 | 2.7341 | 1.5164 | 0.2132 |
| NULL_Lorenz_IAAFT | fixed_post | saturation | -12.3068 | 1.7216 | 1.6626 | 3.6215 | N/A | 0.2784 |

**Voie 2 (F2)** : 36/36 phases sauvegardées avec toutes les étapes natives et stress=True, budgets exploratoires B=3 (bootstrap, IAAFT, permutation), 3 répétitions seulement; aucune significativité, p min .25. Les sorties sont comparées aux batteries calculées séparément dans la loupe F1 : 36/36 identiques. L'appel aux budgets historiques 80/99/49 et l'appel scan B19 ont été interrompus pour coût, sans fichier de phase complète persistant. Les journaux et amendements sont conservés. Ce n'est pas un rejeu complet aux budgets de production.
Nuages natifs bruts/standardisés : 36 planifiés, {'N/A_n_lt_50': 6, 'executed': 30}, changement de verdict ref4 par standardisation 0. Une méthode géométrique ne constitue pas une preuve de dynamique.
### Les douze axes entre classes, données temporelles réelles du banc
243 fenêtres glissantes (96 échantillons, pas 16), 29 champs chacune, 108 orientations C1 plancher/C2 soutien/C3 LB/C4 Hurst-témoin. Les C2/C3 sont les agrégats natifs spécifiés, C4 Hurst est un témoin, pas d_null. {'FRAGILE': 13, 'NON': 93, 'SOLIDE': 2} (exploratoire, tests multiples). La dimension C4 spectrale qualifiée est disponible 82/243, aucune trajectoire entière ne la possède; 54 orientations C4 dimension déclarées indisponibles sans compaction. Les coordonnées des fenêtres sont fin de support et centre distincts. Les scores ne prouvent pas de causalité.
## 2. Expérience prospective des observations manquantes
120 trajectoires indépendantes (40 apprentissage, 20 calibration et 60 familles réservées), chacune vue complète et trois masques appariés, 480 vues, 648 appels natifs. Masque partagé 6 lacunes ponctuelles, bloc de 38, MNAR 29 grands |A|. Seul le plus long segment contigu commun ≥64 est utilisé pour la variante segmentaire; pas de remplissage, pas de compaction. La version stricte reste N/A en cas de trou. L'oracle complet a un coût d'information supérieur et n'est pas une comparaison de déploiement équitable.
Segment disponible en réserve : 60/60 bloc, 32/60 ponctuel, 7/60 MNAR. Comparateur simple Brier 0,154056; robuste 0,164555; robuste + toutes classes 0,195574, Δ+0,031019 IC95% [+0,005227,+0,056318]. Critères prospectifs échoués, risque robuste24/74=32,43% toutes classes37/83=44,58%, couverture distincte; à rang égal 35/90→40/90. C4 indirect .205911. 8/29 ajouts légèrement meilleurs que robuste seul (non sélectionnés), 16/29 retraits meilleurs que le profil intégral; 79 modèles par budget, 158 au total, même n/logn pour d et T. Résultats complets et graines scellées conservés. 120 checkpoints, 480 vues, fits/seuils/scores/metrics exacts et mutation des labels réservés sans changement des scores. Batteries non recalculées dans ce rejeu cache.
## 3. Ising classique — enumeration exacte
Réseau périodique L=4, 65536 configurations exactes, 129 températures, 7 observables physiques, 56 orientations natives. Tc thermodynamique 2.269185, maximum Cv sur grille 2.444185, maximum chi_absM 2.794185. Seuil collectif 2.312935, verdict NON (p=0.45), seuil local 2.112935. Ce modèle de taille finie n'a pas de vraie singularité et le seuil ne définit pas un nouveau régime.
F1/batteries/ancres/quatre tests sur 21 profils full/pre/post; 14 phases Voie2 B19 avec stress sauvegardées. Aucun résultat d'un calcul inachevé n'est imputé. Référence : Onsager DOI 10.1103/PhysRev.65.117.
## 4. Ising quantique — TFIM exact
10 scénarios, 1 290 lignes, L6/8/10/12 et quenches, 476 orientations dont 392 évaluables (84 stationnaires indisponibles), 64/64 flux physiques batterie complète full, 1 856 champs dont 1 429 non nuls, 1 377 numériques; 208 diagnostics résolus. Pré 10 flux, post 7 L6 et 46 fenêtres L6/L12, 24 axes de classes dont 12 évaluables; C4 dimension non imputée. 4/4 gardes stationnaires/quasi-constantes exactes. Seuils collectifs de balayages 0,785→0,871 alors que g critique thermodynamique=1; frontières temporelles tardives sur quenches ne prouvent pas DQPT. Voie2 stricte partielle (L6 Mx 3 appels dont un support insuffisant, témoins ciblés), stress non réalisé dans ce banc quantique; tous les non tests conservés dans le dossier quantique. Contrôle résidu, norme et énergie indépendant; 476/476 inversions de paires et 392 maxima réextraits exacts, double calcul L6 203/203 champs exact. Aucun nouveau régime physique confirmé.
## 5. Données physiques indépendantes — FIUMARGDB
30 sujets, 361 136 lignes d'origine, capteur inertiel et orientation optique de référence. DOI 10.3390/s23083786. Les horodatages sont des lignes hôtes communes, pas preuve de synchronisme matériel. La qualité optique n'est jamais fournie au score. La gate S14 stricte a échoué : 4/48 fenêtres d'apprentissage jointement admissibles (<10) ; aucun ajustement ni résultat prédictif strict. Le pilote séparé S14B a été gelé sur 129 lignes adjacentes et contraintes temporelles préspécifiées, sans lacune compactée; seuil RMS optique 10° heuristique d'erreur future, pas décision clinique.
Fit22, cal17, réserves48/37 scoreables/24 jointement valides. 12 sujets réservés. Couverture opérationnelle sur 48 : référence25/48, profil natif19/48; erreurs fortes parmi références disponibles 4/16 vs 1/10, 9 références manquantes parmi acceptations dans chaque cas. À rang égal 18/48, 3/10 vs 1/9 références valides; intervalle bootstrap sujets de différence de risque [-.50,+.0103] croise zéro. Corrélation rang +.285 vs −.072, erreur RMS log plus mauvaise 2.990 vs 2.134. C4 seul rho .004. À n=129, d/Tlog mêmes décisions de rang; base+classes ou +T tiennent les mêmes décisions. En intégrant le pire/meilleur cas des références absentes, risque opérationnel possible référence [16%,52%], profil natif [5,26%,52,63%]; l'intervalle d'incertitude interdit de revendiquer un risque contrôlé. Aucune validation générale ni adoption. Archive officielle disponible par script fetch, empreintes Git et SHA conservées ; pas de redistribution des 6 ZIP (licence de données pas distinctement documentée).
## 6. Décision
Ne pas confondre les quatre classes de la théorie avec quatre labels physiques universels. L'observable de surface est sensible au choix d'axe et de seuil, les témoins C4 indépendants de sa dimension spectrale sont utiles pour qualifier ce que l'on peut calculer, et le test prospectif apparié montre que plus d'estimateurs ne résout pas les lacunes. Le pilote physique suggère une hypothèse de tri par fiabilité, insuffisante pour un seuil opérationnel. Conserver tout, pas de nouvelles classes ni règles adoptées; réplication externe plus ample, critères d'acceptation et couverture égale, références optiques manquantes auditables.
