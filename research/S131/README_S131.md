# S131 — Identifier le mécanisme avant d'interpréter la tension

**Statut :** campagne exploratoire de recherche, protocoles synthétiques gelés avant les réserves. La V3.6.5 candidate, la théorie originale et le registre des 29 estimateurs sont conservés à l'octet près. Ce travail étudie des conditions de validité et des limites ; il ne certifie ni une dimension critique universelle ni une causalité observée, et ne constitue pas un instrument clinique.

## Résumé

La référence conditionnelle $R_q=(q+1)a-\beta$ peut expliquer des variations de loi d'échelle dans une famille de transport ; elle ne remplace pas la référence 4 historique. Il faut distinguer la géométrie $D$, l'exposant de transport $a$, l'excitation spectrale $\beta$, l'ordre du moment $q$ et les supports. La procédure d'observation peut rester agnostique au domaine, même si la loi physique est conditionnelle.

![Synthèse de trois résultats](visuals/S131_synthese.png)

### A — Transport, excitation et modèle de réponse

432 groupes synthétiques, 22 464 lectures. Le moment cumulé d'ordre 1 est ajusté en amplitude seulement sur quatre tailles précoces ; la référence du modèle conditionnel vient de trois acquisitions G/K/W (géométrie, dispersion, excitation) distinctes de la réponse Q. Quatre tailles ultérieures et de nouveaux a/β restent réservés.

| Support réservé | Réf. 4 fixe | Forme libre | Modèle spectral renseigné |
|---|---:|---:|---:|
| Pur | .84490 | .00858 | .00604 |
| Coupure finie | .81646 | .16539 | .00583 |
| Deux bandes | 1.01304 | .19042 | .00839 |

MAE en logarithme de moment. Le modèle à bande déclarée bénéficie d'informations indépendantes supplémentaires : les comparaisons ne constituent pas un duel à coût de mesure égal. Sur les 54 cas purs réservés, l'IC 98,33 % du gain sur la forme libre est [.000773,.004444] ; 108/108 couvertures des intervalles déclarés pur/deux bandes et 72/72 signes certifiés sans erreur, 36 abstentions. Coupure finie ou support inconnu : refus de 108/108 signes. Coupure cachée : 18/36 signes faux. Excitation/dispersion cassées mais non déclarées : 54/54 refus. Un gain caché sur la réponse rend la forme libre plus prédictive du signal reçu (.05659 contre .69331) mais moins fidèle à la réponse latente (1.00561 contre .26018). Ce résultat synthétique distingue prédiction du capteur et prédiction du système.

[Rapport et protocole A](A/README_S131_A_FR.md). 16 620 assertions de l'auteur, 1 152 intégrales indépendantes (erreur max 1,56e−15), 360 LP ; audit croisé racine 8 465 assertions, 48 perturbations des résultats réservés sans effet sur l'ajustement.

### B — Réponse des 29 estimateurs, CSD et cascades

72 groupes appariés, six générateurs non AR2, 144 mondes (DEV/CAL/HELD/TRANSFER distincts), 1 044 batteries F3 V3.6.5 effectives sur 1 296 demandes, 37 584 slots. Fenêtres de 48/80/96 observations et décisions 95/159/223 avant perturbation programmée à 224. 49 représentations, 98 ajustements ; tous les estimateurs individuels et 15 combinaisons de familles C2/C3/C5/C6, C1/C4 mesures directes, signes d'écarts et motifs de cascade. Nuls appariés, seuils CAL et prétraitement DEV. Ne pas interpréter les labels de mécanismes comme diagnostics physiques.

| HELD | BASE | BASE + 29 |
|---|---:|---:|
| Régression logistique | 7/18 détectés, 2/54 FA | 11/18, 2/54 FA |
| ExtraTrees | 10/18, 1/54 FA | 11/18, 1/54 FA |

0/4 portes conjointes après multiplicité ; ET cascade 13/18 mais 6/54 FA. Les dégradations en transfert sont conservées. L'orientation cohérente de plusieurs estimateurs n'est pas une causalité : 14 552 oppositions observées côté événements contre 13 845 dans les nuls. Gain LR surtout local aux familles retour cubique et Hénon-type. Le carré du lag-1 et la dispersion répondent à la volatilité dans 3/3 cas réservés, sans qu'un modèle global la détecte ; c'est une piste de mécanisme, pas une sélection confirmatoire. 
Dans $\dot x=-\lambda x-\beta x^3$, le temps de retour infinitésimal passe de 1,667 à 3,333 lorsque λ passe de .6 à .3 ; mais si β augmente de .08 à 8, le temps de demi-retour à amplitude .75 passe de 1,110 à .286. Une petite perturbation et une grande perturbation peuvent donc produire des conclusions opposées sur la récupération, sans contradiction mathématique.

[Rapport B](B/README_S131_B_FR.md). 99 265 assertions + 182 contrôles structurels. Rejeux exacts. Audit croisé : 9 451 contrôles (fenêtres, alias, statistiques directes, seuils et décisions).

### C — Acquisition, Monte-Carlo, causalité conditionnelle

SCM synthétique $y=a x+b c x^2$ avec gain instrumental et interventions déclarées. R0 pré-gelé conservé, mais son score de pire chevauchement était erroné aux frontières flottantes : deux réapplications de δ produisaient une perte d'intersection d'un ULP, donnant un maximum 0 plutôt que 28 pour O. Aucun verdict d'adoption sur R0. R1 corrigé en arithmétique rationnelle (contre-audit Decimal), nouveau gel et nouvelle réserve indépendante. 1 152 mondes par volet, 576 HELD R1, questions a, b, gain, nul et conjointes. Les ensembles U (non exclus), L (compatibilité conditionnelle) et K (inclusion forte) ne sont pas des probabilités ni une identification physique garantie.

| Politique R1 | Conjoint correct / 576 | Coût déclaré moyen |
|---|---:|---:|
| Fixe initial | 121 | 540 |
| Paire complémentaire M,N | 207 | 360 |
| MC8 | 222 | 716,36 |
| Greedy exact local | 222 | 714,34 |

Aucune fausse certification nominale dans ces comparaisons HELD. MC8 − fixe initial +17,53 points, IC [13,54 ; 21,88] ; MC8 − greedy = 0, IC [−1,04 ; 1,04]. Comparaison secondaire avec la paire +2,60 points (IC95 non ajusté [1,04 ; 4,34]) et coût presque double, la paire résout davantage trois questions partielles (234 contre 222). Ajouter G à la paire : 97 certificats précédemment corrects perdus, 11 gagnés, net −86 ; le nouvel intervalle trop large peut rendre K vide, bien que U ne s'élargisse pas. Sous gain caché, MC8 24/72 fausses réponses conjointes et greedy 32/72 ; hors catalogue, 4/72 fausses pour les adaptatifs et la paire. UNKNOWN déclaré bloque. Calibration 32/32 HELD couverte, stress seulement 4/16. Ce ne sont pas des mesures d'un coût matériel ni des inférences causales observationnelles.

[Rapport C](C/README_FR.md). R0 670 898 assertions, R1 612 678 assertions, 32 appels V3.6.5 par volet ; audit croisé 102 133 contrôles.

### D — Données réelles (à finaliser)

Source [DANDI 001790, version 0.260921.2038](https://dandiarchive.org/dandiset/001790/0.260921.2038), CC BY 4.0 ; [Bressan et al.](https://doi.org/10.1177/0271678X261492627). 50 NWB vérifiés aux SHA officiels, 62 077 840 octets. 1 séance pilote exclue avant gel, 30 TRAIN sur 10 donneurs, 18 HELD sur 7 donneurs, 1 HELD refusée pour phases manquantes. Signal BFI LSCI 10 Hz, trois phases d'entrée et cible distincte à 30 minutes : changement log de puissance vasomotrice dans .2–.4 Hz par rapport à baseline. Même caméra et ROI agrégé, référence commune à la cible ; phase future non utilisée comme feature. Pas de récupération suivie continûment entre phases ni de validation dans un autre laboratoire ; allocation expérimentale non contrôlée selon l'article, pas de causalité. Cartes spatiales aux timestamps ambigus, non utilisées. 432 batteries F3, 12 528 slots.

| MAE agrégée à poids égal des donneurs HELD | Ridge | ExtraTrees |
|---|---:|---:|
| BASE physique | .35894 | .33860 |
| BASE + 29 | .48657 | .40344 |

Comparateurs directs : zéro changement .42836, persistance .38893, ratio Stim .53738. Dégradation +29 de 35,55 % et 19,15 %. Aucune famille ne bat BASE conjointement. PermutationEntropy seule améliore localement les deux (-6,45 % et -1,33 %), sans porte de 10 % ni contrôle de multiplicité sur les 29 entrants. 10 donneurs TRAIN face à 1 456 colonnes UNION (72 BASE) : risque de redondance, observations non indépendantes dans les donneurs. Les changements moyens par condition réservée sont descriptifs seulement. Aucune preuve clinique ni R=4. [Rapport D](D/README_S131_D_FR.md).

1 230 assertions de l'auteur ; 327 contrôles croisés racine (50 SHA, FFT indépendante de la cible, 73 scores agrégés, quatre réajustements indépendants BASE/UNION). Seuls les résultats agrégés et manifestes de provenance sont redistribués ; pas de données individuelles dans les archives.

### E — C1–C10 : distinguer les rôles

144 requêtes sur 576 vues du monolithe, banc de catalogue fini à 16 états × 9 stress. En nominal la cible et le contrôle redondant ne donnent que deux singletons corrects sur 16 ; l'ajout d'un flux complémentaire en donne 16/16 conditionnellement. Une largeur de ±9 laisse 82 candidats au total, aucun singleton. Transfert caché : 14 faux singletons legacy et 2 hors catalogue. Transfert déclaré : la voie C9 de qualification conserve 16/16 vraies hypothèses, 44 candidats, tous unresolved ; la voie historique legacy peut néanmoins retourner 14 faux singletons ou une acquisition C10 déjà qualifiée.

Ce n'est pas une erreur de calcul des ensembles : C9 s'applique à son contrat, pas aux projections historiques. Deux sorties locales MC/C10 peuvent être lues de travers même lorsque les avertissements généraux sont présents. Le témoin H05/H02 dans des catalogues compatibles avec **le même flux et les mêmes nuls** montre la nécessité de déclarer l'ensemble conditionnant chaque sortie. Préconisation pour une éventuelle version future : rapporter explicitement portée legacy/uncertainty, concordance ou conflit de qualification, sans modifier silencieusement les sorties historiques ; n'étendre les projections MC/C10 à C9 que sous contrat opt-in et après contrôle.

C7 : nul IID échangeable déclaré 196 rangs, non échangeable 0 rang, axe discordant 8/8 refus, permutation AR non valide 187 rangs conditionnels non certifiés. Holm joint contrôlé sur 112 familles numériques de deux rôles. C1/C4 direct_measures reste déclaratif et sans vérification indépendante de disponibilité ; prudence prospective. C8, C9, C10 ont donc des fonctions complémentaires, pas des classes physiques successives.

[Rapport E](E/README_FR.md). 23 473 assertions indépendantes + 112 Holm, trois routes CLI et quatre fichiers principaux + deux diagnostics rejoués exactement ; R0 de parité types JSON conservé et documenté. V3.6.5 intacte.

### F — Contre-exemple exact à l'identification du mécanisme par le retour

120 représentations rationnelles de taux et masses spectrales, trois signatures distinctes. À ν=(D+β)/a fixé, le retour entier $P(t)=\sum_j W_j e^{-r_jt}$ est identique pour les 40 représentations de ce ν, sous la normalisation et le support en taux déclarés. Ainsi pour q=1 et ν=2, (D,a,β)=(1,1,1), (4,2,0), (6,3,0), (10,6,2) ont la même réponse spectrale et R₁=1,4,6,10. Mesurer deux paramètres distincts indépendamment permet de distinguer les trois dans ce catalogue. Une connaissance de la somme D+β ne vaut pas deux mesures. L'identification de la référence n'est pas une conséquence du retour seul. 252/600 signes opposés à D−4, 156/600 désaccords où un seul est nul, 192/600 coïncidents. 9 180 assertions exactes. Contre-audit F/C séparé : 142 540 assertions, y compris recalcul rationnel des mises à jour U/L/K, budgets, alias et témoin de frontière.

[Preuve et banc F](F/README_FR.md).

## Conclusions de gouvernance

Ne pas intégrer une calibration universelle de D ou R=4 ni promouvoir un réseau causal. Conserver les 29 mesures individuelles, les classes C1–C8 et les rôles candidats C9/C10, la chronologie, les signes et les non-estimables. Les meilleures acquisitions sont conditionnelles à la question, aux limites du catalogue et au support, non une moyenne générale. Pas de nouvelle version logicielle sans correction ciblée et vérifiée ; V3.6.5 demeure le monolithe unique.

Le dépôt public conserve les protocoles, scripts, rapports et preuves synthétiques sélectionnées, l'ensemble des preuves calculées publiables en ZIP, et les résultats réels agrégés/manifestes de source. Les données individuelles et brutes externes ne sont pas redistribuées. Les archives privées contiennent les preuves synthétiques complémentaires mais pas les données tierces individuelles. Les contrôles de logiciel ne constituent pas une validation empirique générale.
