# TLog S45 — C4 conditionnelle, relations et sécurité numérique

## 1. Mandat

S45 fait suite aux résultats S44 du 24 décembre 2026 : 29 champs utiles sur quatre familles particulières, pas d'avantage propre établi des contrastes ; réplication directionnelle C4 brute sur deux sources réelles, sans validation confirmatoire. Le but est de distinguer des **informations réellement complémentaires**, des différences construites, des effets instrumentaux et des défauts de mesure. La formule historique et les quatre classes C1 saturation, C2 criticité, C3 divergence, C4 nul/référence sont préservées comme structure théorique ; elles ne sont pas supposées être une taxonomie confirmée pour chaque domaine.

Les deux candidats S44 (V2.6 Universel et V7 Blackbox) et les sept versions antérieures sont gelés. Le travail de recherche reste séparé des deux outils. Après restauration de l'archive S44 à partir de ses deux parties et contrôle SHA-256, le fichier unique exact, de 578 526 090 octets, a été retrouvé. Le protocole global et les sources ont été scellés avant les réserves. Les tests logiciels, le risque de décision, les mécanismes physiques et l'information au sens statistique sont des objets différents.

## 2. Contrat mathématique — C4, valeur et disponibilité

Le mini-banc R0 comprend six distributions binaires de probabilité rationnelle exacte, sans donnée externe ni estimateur de dimension. X est une représentation d'information déjà disponible, Y l'étiquette connue pour ce calcul théorique, M la disponibilité de la valeur de C4, O la valeur observée ou le code manquant. Par la règle de chaîne, I(Y;M,O|X) = I(Y;M|X) + I(Y;O|X,M). Tout contraste D=g(X,M,O) calculé déterministement n'apporte pas d'information supplémentaire conditionnellement à X,M,O ; un classificateur fini peut néanmoins bénéficier d'une représentation plus adaptée de l'information déjà présente. Cette propriété ne dit pas que les relations entre des **mesures** distinctes sont inutiles.

| Loi exacte | I(Y;M\|X), bits | I(Y;O\|X,M), bits | Placebo conditionnel, gain | Placebo privilégié, gain |
|---|---:|---:|---:|---:|
| Redondance | 0 | 0 | 0 | 0 |
| Indépendance conditionnelle | 0 | 0 | 0 | 0 |
| Mesure complémentaire | 0 | 0,236114 | 0 | 0,236114 |
| Synergie XOR | 0 | 1 | 0 | 1 |
| Statut informatif | 0,531004 | 0 | 0 | 0 |
| Disponibilité dépendante de X | 0 | 0,106070 | 0 | 0,106070 |

Les probabilités sont rationnelles et les entropies évaluées en flottants (tolérance scellée 1e−12). Les six cas vérifient exactement la somme des probabilités, les identités d'information à la tolérance prévue et l'absence d'apport des contrastes à profil complet. Le rejeu JSON est identique à l'octet près. Le vrai donneur oracle P(O|X,M) est indépendant de Y conditionnellement à X,M ; il ne contient donc pas l'information supplémentaire de la vraie valeur. Le placebo privilégié P(O|X,M,Y), qui connaît l'étiquette, réintroduit par construction l'information supplémentaire : **un comparateur ainsi construit ne représente pas un contrôle opérationnel**. C'est pourquoi les nouveaux tests appariés restent sans vérité réservée.

Le statut manquant peut apporter de l'information sur Y même si les valeurs elles-mêmes n'en apportent aucune : c'est un résultat mathématique de cette loi, pas une preuve que les échecs de C4 instrumentale ont cette propriété dans la nature. Un placebo approximatif par voisinage n'est pas un véritable knockoff échangeable ni une preuve exacte d'indépendance conditionnelle. Il faut le qualifier en tant que comparateur empirique.

## 3. Références et portée

Voir REFERENCES_METHODOLOGIQUES_FR.md pour Strobl et al. sur l'importance conditionnelle, Candès et al. sur l'échangeabilité des Model-X knockoffs, Williams–Beer sur la décomposition redondance/synergie, Phipson–Smyth sur la résolution finie des permutations. Aucun de ces travaux ne valide la loi T_log ni ses quatre classes. Ils fournissent des contrôles méthodologiques à comparer.

## 4. Outil universel V2.6.1 candidate — correction ciblée terminée

Source autonome, SHA-256 `7357aebb361c8d5f1c2c0c31ac6ee44e0fdfb3b137f1cdb3dac2be8680b29e92`, 1 018 531 octets. Les deux textes théoriques, registre, quatre classes et legacy 07B sont inchangés. Les sections modifiées sont explicitement identifiées et vérifiables. Aucun banc de recherche incorporé ; seulement cinq assertions de sécurité logicielle ajoutées aux contrôles rapides existants.

Le défaut reproduit dans S44 était la sensibilité du helper direct Levina–Bickel à la valeur absolue des distances lors d'un changement d'unités. La correction utilise une qualification relative à la résolution numérique, et une normalisation dans les cas d'échelle extrême sans modifier le parcours ordinaire. Voir le diff, le registre des cas et la garde dans la branche universal.

| Contrôle numérique gelé | V2.6 | V2.6.1 |
|---|---:|---:|
| Invariance d'échelle / oracle de réserve, 736 cellules | 288/736 | 736/736 |
| Stress préfixés (support, doublons, étendue) | 20/27 | 27/27 |
| API cloud LB (6 cas) | 4/6 | 6/6 |
| Rejeu historique S44, 64 nuages (non confirmatoire) | 47/64 | 64/64 |
| Batterie temporelle ordinaire (24×29) | — | 696/696 identiques |
| Tests logiciels CLI complets + rapides | 49+21 | 49+26 |

Erreur relative maximale métamorphique 7,40e−11 et oracle longdouble 5,82e−15 ; 32/32 estimations ordinaires identiques. Le contrôle de l'étendue non représentable est conservateur : le parent renvoyait une valeur finie pour certains voisins locaux pourtant au sein d'une étendue globale non représentable, la candidate refuse. Il ne s'agit pas d'une preuve que cette valeur parent était physiquement fausse. Rejeu construction et résultats 4/4 exacts, historique S44 rejoué deux fois identique, 36/36 empreintes conformes, CLI native 49/49 (298,301 s sous charge), rapide 26/26 et parité de ce contrôle séparé.

Audit indépendant : 216/216 transformations principales invariantes contre 134/216 parent, 24/24 dimensions à échelle de base, 348/348 cellules exactes (232 ordinaires, 116 gardées), 20/20 cas dégénérés exigés en abstention. Deux textes, registre, legacy et `--verify` préservés. Cas de stress offset 2^30 hors tolérance stricte pour 24/24 dans les deux versions ; la quantification de la donnée est irréversible. **Limite ouverte** : dans deux quasi-simplexes à bruit 1e−12, la dimension estimée demeure de 1,63 à 1,98×10^12 sur les deux versions malgré l'ambiante 32 (divergence du modèle local lorsque les distances sont presque égales). Le simplex exact et à bruit epsilon s'abstiennent. Nous ne plafonnons pas la valeur après inspection de la réserve. Une qualification de l'hypothèse d'échantillonnage et du voisinage sur nouvelles réserves reste nécessaire. PCA95 directe ×1e−12 renvoie encore None aux deux versions. L'invariance de toute l'API nuage ou de tous les 29 estimateurs n'est pas revendiquée. La décision de qualification physique reste NOT_ESTABLISHED en l'absence de référence indépendante.

Un second stress indépendant **post-hoc**, explicitement séparé de la réserve gelée, garde les 128 points uniformes du nuage puis ajoute un point très éloigné. Sans ajout d≈2,05 ; avec point à 1e13, le parent d≈2,04969 conserve 129 voisinages éligibles, la candidate d≈3,21486 n'en conserve que 23/129. À 1e14 et au-delà, elle s'abstient. Cette garde relative globale peut donc dégrader le support local dans un nuage multiscalaire hétérogène. Ce n'est ni une preuve d'erreur physique du parent, ni une qualification du candidat sur toutes les géométries. Le témoin et son rejeu exact sont conservés ; aucun seuil n'est retouché sur ces données. La future correction doit examiner une qualification de résolution propre aux voisinages et son taux de support, pas seulement la taille globale.

**Statut :** correction ciblée d'invariance démontrée, mais compromis de qualification local/global et limites de modèle identifiés ; candidate maintenue séparée, non adoptée universellement.

## 5. Blackbox V7.1 candidate — convention des rangs et sécurité d'échelle

Source autonome, 55 176 octets, SHA-256 `942aa3a1cd36bc2860f5a9dcb48c8a1cbc8e457fd184acd50555f734cfac03f4`. Aucun ancien monolithe écrasé ; les moteurs non portés à V7 ne sont pas restaurés automatiquement. L'outil expose 29 champs, C1–C4, carte multiscalaire et qualification des nuls. La convention nouvelle est explicitement transmise dans le champ additif rank_policy. La non-anticipation chronologique n'est pas une causalité physique démontrée.

Pour un score standardisé observé t≥0, la candidate utilise le seuil de comparaison max(0, t−10⁻¹² max(1,t)), puis p=(1+nombre de scores nuls supérieurs ou égaux à ce seuil)/(B+1). Ce seuil est monotone et ne dépasse pas t. Pour le même panel, les p-valeurs sont donc conservatrices par rapport au rang arithmétique sans tolérance. maxT conserve p_maxT≥p_raw et la résolution finie. Cela ne garantit pas l'échangeabilité des substituts, ne transforme pas un modèle nul approximatif en test exact, et ne garantit pas le contrôle fort des erreurs dans toutes configurations partielles. La tolérance n'est pas une relation d'équivalence transitive.

25/25 contrôles directs et 5/5 refus invalides réussis. Sur le mini-panel de S44, deux rangs TwoNN deviennent 6/7 au lieu de 5/7, maxT inchangé. Sur les 66 panels de rang (7+24+64×20 positions), 1 311 positions observées, 14 421 assertions réussies, 20 906 statistiques corrélées ; 930 p brutes, 50 p_maxT, 933 enregistrements distincts modifiés à la hausse et 5 p globaux modifiés, zéro changement de décision globale à 0,05 dans ce banc. Sur les 48 panels nuls de 20 positions, aucune violation de super-uniformité aux niveaux examinés. Ces positions ne sont pas des séries indépendantes. Les valeurs standardisées des panels sont identiques.

Quatre helpers privés ciblés, garde et normalisation sûre : 384/384 invariances d'unité contre 240/384, 36/36 refus invalides, 16/16 batteries complètes et chemins causaux et matrices de caractéristiques identiques. Le second panel utilise les types S44 avec graines distinctes, donc pas un transfert de famille. Aucun NaN/NaN ne compte comme succès. D'autres helpers bruts restent sensibles aux très grandes et petites unités.

Revue indépendante : 5/5 rangs ordinaires identiques, 4 quasi-égalités conservatrices; 28 différences p vers le haut, aucune vers le bas sur 28 panels ; 22 416 p publiques par moteur conformes au plancher, 1 626/1 626 corrections Bonferroni exactes, p_maxT≥p_raw. Les 16/16 contrôles de préfixe et 24/24 de lacunes passent, 348/348 cellules de batterie en parité, 12/12 transformations de la batterie. Les helpers directs passent 40/60→50/60, Sevcik et Hurst 12/12, mais Higuchi 8/12 et SampleEn 6/12 dans l'API brute. Une vraie rupture simulée de sinus ne rejette toujours pas au B20 (p robuste 0,095238). La sécurité du calcul ne démontre pas la puissance de décision.

Le rapport d'audit indépendant des deux outils est terminé séparément : 7/7 fichiers rejoués à l'octet près (6 principaux plus un stress post-hoc), 32/32 empreintes vérifiées. Il distingue les critères confirmatoires de correction numérique des cas nouveaux hors gel.

Banc temporel B20 complet sur 64 séries (32 témoins et 32 changements simulés à mi-support). Sur 192/192 panels, conservatisme, plancher, maxT, ensembles et scores conservent les contrats ; 64/64 parités natives. 86 p-valeurs brutes/maxT changent, zéro changement du rejet global robuste. **V7 et V7.1 identiques en décision** : 9/32 rejets sur les témoins (bruit blanc 1/8, AR 0/8, marche 0/8, sinus fixe 8/8), 17/32 changements (niveau 7/8, variance 4/8, AR changé 2/8, amplitude sinus 4/8). Le sinus fixe est qualifié PERIODIC_CANDIDATE mais chaque nul donne p_global=1/21 malgré une erreur spectrale maximale de 0,0289 à 0,0771, sous la limite 0,25. Le modèle nul approximatif de ce banc n'est donc pas une référence suffisante pour reconnaître la constance d'une oscillation à fenêtre non entière. Rejeter ce nul n'est pas détecter une rupture. Pas de gain scientifique propre à la correction. Contrôle du chemin public _joint : 6 540 comparaisons p appariées (31 modifiées vers le haut, plancher respecté), 756 orientations par cas; B9 insuffisant sans p global, B20 saut d’amplitude du sinus de contrôle p_global 4/21 non rejet. CLI native 9/9, 62/62 contrats S44 réussis (JSON/HTML, lacunes, préfixes, axes). Rejeux 10/10 fichiers exacts et 192/192 panels relus exactement. Un diagnostic secondaire post-hoc conserve le défaut de raccord: sur 8/8 sinusoïdes fixes, le saut fin→début dépasse le plus grand saut interne; 160/160 rotations injectent un saut supérieur à celui de l’original (rapport saut circulaire/maximal intérieur 3,184 à 4,056). Cela explique une inadéquation possible de ce nul, pas une cause unique. Cas frontière B19 p strict 0,05→p conservateur 0,10. Ne pas calibrer une correction sur ces mêmes séries réservées. Manifeste Blackbox 124/124 empreintes, sélection publique 110 preuves sans journaux.

## 6. Relations d'ordre supérieur — gains locaux et contrôle d'erreur non transféré

Le banc relationnel S45-R utilise 960 groupes indépendants CAL et 1 920 groupes HELD de quatre familles génératrices entièrement nouvelles, 512 lignes FIT et 512 TEST par groupe, vérités logit conditionnel de degré 1 à 5. Contexte et cinq entrées binaires, coefficients variables par groupe ; pas seulement des parités pures. Cinq vues appariées (propre, quantification, flips de 12 %, désalignement, contexte caché) donnent 9 600 vues, pas 9 600 unités indépendantes. Les 33 600 axes orientés, 10 240 masques et 51 200 transitions d'ajout/retrait restent descriptifs. Protocole et calibrations scellés avant HELD ; neuf maxima CAL non estimables sur 4 800 vues ont entraîné un amendement **avant réserve** : dénominateur conservé, NA compté sous rang conservateur, NA HELD sans p. Les versions des scripts et gel initial sont conservés.

Les modèles logistiques ridge jusqu'au degré 5 et la table conditionnelle saturée lissée représentent des baselines adaptées à ces alternatives. Le test du score max emboîté (degrés 2→5) est calibré séparément avec rang empirique transféré, et avec un oracle conditionnel de 199 tirages connaissant la vraie loi (non déployable). 24/40 contrastes prédictifs préfixés satisfont correction Holm et gain moyen >0,01 nat, mais **0/20 critères d'adoption** du contrôle de surestimation et gain conjoint passent hors familles.

| Réserve degré 5 | Résultat |
|---|---|
| Propre | log-loss ridge précédent 0,6176 → complet 0,5565 ; gain 0,0611 [0,0573;0,0652] nat/ligne ; placebo apparié 0,6168 |
| Quantification | 0/384 ordres 5 identifiés, gain 0,0005 |
| Flips 12 % | empirique 2/384 ordres 5, gain 0,0011 |
| Désalignement | 1/384 ordres 5 |
| Contexte caché | gains prédictifs possibles, interprétation du degré latent non garantie |

Sur les vues propres, test empirique 265/384 reconnaissances exactement degré 5, mais dans la famille E on observe 12/96 surestimations au premier nul vrai ; seulement 2/16 strates propres franchissent la borne de risque. Même oracle, 74/384 reconnaissances exactes degré 5 (puissance limitée). La valeur prédictive relative ne suffit donc pas à inférer l'ordre latent ni un régime.

En particulier, le témoin analytique de contexte caché montre que X1,X2,X3,Y sont indépendants conditionnellement à un contexte binaire C équiprobable (chacune égale C avec probabilité 4/5), mais que marginaliser C crée un contraste logit de degré 3 de −0,23293675685 (produit exact des odds alternés 1082146816/6975757441). C'est une interaction statistique observée sans interaction X→Y sous-jacente dans cette construction. Les identités algébriques et les témoins exacts de marges sont documentés séparément. Aucun gain spécifique à TLog ne découle des améliorations de modèles standards de degré élevé, aucune nouvelle classe fondamentale physique n'est établie.

Les 55 NA h=5 sont conservés. 38 345 p oracle et 38 345 p empiriques vérifiées sur leurs grilles; 19 200 portes recalculées, 7 630 655 réplications nulles oracle. Audit de 900 gradients, écart max 4,61e−14. Dans le contrôle natif ciblé, 56 batteries et 56 replays, 812 comparaisons de champs identiques (728 valeurs comparables, 84 NA des deux côtés), 28 profils d'ancres identiques, 476 marges d'ordre ≤5 identiques (119 par paire) et 168 axes orientés par paire identiques. Pourtant le moment conjoint à six variables vaut ±0,25 ou ±0,375 selon l'appariement, distance de variation totale 0,25–0,375, avantage oracle log-loss 0,0334–0,0797 nat/ligne. C'est une preuve que les résumés marginalisés ne peuvent reconstruire l'appariement absent. Les 32/32 groupes rejoués, 4/4 sorties analytiques, témoin analytique et contrôle natif exacts à l'octet. Manifeste 2 924/2 924 empreintes dont 2 880 shards privés ; sélection publique 42 pièces et agrégats complets par groupe.

## 7. Loupe native F1/F2 avant, après, gain et lacune

Banc descriptif additionnel V2.6 gelée, trois trajectoires latentes (sinus bruité, AR(1), logistique chaotique) ; fenêtres de 128 points avant/après, deux perturbations appliquées à **la même** fenêtre après (gain 1,8 + décalage 2, ou mesure centrale rendue manquante). 12 profils, 348 cellules des 29 champs, 12 appels F1 et 12 F2 (B_boot=40, B_IAAFT=39, B_perm=39, stress activés, 4 diagnostics lorsqu'applicables). Les 9 contrastes de profils décrivent les champs dans les deux sens, avec valeur manquante laissée explicitement ; SpectralRegime reste nominal. Le petit nombre de séries ne donne aucune inférence générale. Après deux calculs séquentiels, l'ordonnancement seul a été parallélisé à trois processus jobs=1 ; le code scientifique gèle les mêmes fonctions et graines.

| Famille | F1 avant/après/gain | F2 avant/après/gain | Porte C4 avant/après/gain |
|---|---|---|---|
| Sinus bruité | saturation / saturation / saturation | saturation / saturation / saturation | non-power-law ×3 |
| AR(1) | saturation ×3 | pas de plateau ×3 | non-power-law / PASS / PASS |
| Logistique chaotique | saturation ×3 | saturation / indéterminé / indéterminé | non-power-law ×3 |

Tous les verdicts physiques restent NOT_ESTABLISHED. Les trois gains instrumentaux conservent les 29 champs à la tolérance numérique relative/absolue 1e−9 (absences et catégories comprises), tandis que chaque lacune donne 0/29 champs estimables et un refus non_estimable_gap en F1/F2. Les absences ne sont ni un zéro statistique ni une stabilité. Le passage AR(1) non-power-law vers PASS entre deux fenêtres d'une même trajectoire, sans intervention latente, montre que la qualification C4 dépend aussi de l'échantillon. La logistique est un système dont la classification historique de F1 n'identifie pas directement la dynamique chaotique. Une sortie F2 indéterminée est conservée comme telle.

Le rejeu sine_gain est exact en tant qu'objet JSON strict, SHA-256 de la fiche d'origine 4072b898bf364df02b5a119babe43d9195c069601f6d24fd7376eaf213c7821e. Les 12 profils et le tableau de différences sont présents. Ces opérations ne qualifient pas la criticité ni un gain physique. Le banc complète les atlas et tests conditionnels, et l'invariance d'un gain uniforme ne s'étend pas à un changement de gain à l'intérieur d'une fenêtre.

## 8. Réplication réelle indépendante — EMG, plateformes et transfert externe

Le corpus principal est Katmah et al., [PhysioNet v1.0.0 DOI 10.13026/r0ea-7161](https://doi.org/10.13026/r0ea-7161), sous CC BY 4.0. 58 personnes structurellement éligibles, 29 DEV et 29 HELD par hash, 111 essais appariés aux deux vitesses (0,5 et 1 m/s), aucune vitesse ni étiquette en entrée. La référence est la mesure de plateforme de force du pied, synchronisée, jamais donnée au modèle. L'entrée est l'enveloppe EMG MAV de trois muscles droits, 128 observations à 10 Hz sur 12,8 s, mêmes données pour tous les modèles. C'est une **réplication analogique de la tâche de cadence**, pas une réplication du capteur IMU ni un diagnostic médical. Le volume IMU 3,7 Go n'a pas été téléchargé.

160 modèles (80 variantes ×2 algorithmes) gelés sur 53/53 fenêtres de 29 personnes, puis 58 fenêtres théoriques réservées ouvertes. Deux essais de la même personne sans colonne Fz droite sont refusés sans remplacement ; 28 personnes et 56/58 fenêtres qualifiées en réserve. 327 batteries natives au total. 106 fichiers DEV et 116 HELD vérifiés avec le manifeste du producteur. Réplication primaire : gain relatif ≥5 %, tests Holm sur huit comparaisons, au moins 25 groupes, amélioration stricte de ≥70 % contre masque ; vraie C4 comparée au simple, aux autres classes, au masque et à un placebo donneur DEV sans vérité. Le groupement par personne et non par fenêtre est l'unité des métriques.

| Comparateur, MAE cycles/min (agrégée par personne) | Ridge | ExtraTrees |
|---|---:|---:|
| Simple | 2,8846 | 2,4286 |
| Simple + valeurs C4/masques | 3,2340 | 2,4937 |
| Simple+C1–C3+masques C4 | 3,0173 | 2,53369 |
| Simple+C1–C3+C4 complète | 3,2332 | 2,53334 |

Ridge simple se dégrade de +12,11 %, ExtraTrees de +2,68 %. Au-delà de C1–C3/masques, Ridge se dégrade de 7,15 %, ExtraTrees amélioration négligeable ~0,014 %. Face au placebo, vrai C4 gain 1,43 % Ridge mais dégradation 2,62 % ExtraTrees. Holm p=1,0 pour les huit comparaisons, tous les IC traversent zéro, 0/96 contrastes exploratoires gain BH q<0,05. **Gate NON.** Le signal favorable précédent sur IMU n'est pas retrouvé sur ce domaine ressemblant mais différent. Aucun effet de classe physique ou bénéfice médical déduit. Rejeux : 4/4 profils natifs exacts et 2/2 résumé/prédictions à l’octet près. Remplacer arbitrairement les cibles HELD ne modifie ni choix des donneurs placebo ni matrices de caractéristiques.

### Transfert entièrement externe Tai Chi

Wayne et al., [PhysioNet Tai Chi, Physiological Complexity, and Healthy Aging – Gait v1.0.2](https://doi.org/10.13026/gq9q-rr81), licence Open Data Commons Attribution v1.0, corpus 87 adultes de 50–79 ans. Sélection structurée visite initiale/master dual-task à partir du manifeste, 83 candidats, 1 pilote exclu, 82 réservés, 164/164 fichiers réservés vérifiés SHA producteur. Deux références invalides, 80 personnes qualifiées, aucune substitution de personne. La voie commune est le tibialis anterior droit, 128 points d'enveloppe EMG à 10 Hz, avec la référence footswitch indépendante et cycles/min. Toute la chaîne (douze modèles, normalisation, médianes, donneurs) provient uniquement de Katmah DEV, sans réentraînement ou calibration Tai Chi. Huit caractéristiques simples de forme indépendantes de l'amplitude; l'acquisition et la population diffèrent, transfert analogique distinct du premier corpus, pas pool. Un amendement de lecture de rebonds a été effectué sur le seul pilote exclu avant réserve ; le code antérieur est conservé et son hash vérifiable, ni vérité HELD ni performance n'ont conduit à ce changement.

| Comparateur, MAE cycles/min | Ridge | ExtraTrees |
|---|---:|---:|
| Simple | 3,0397 | 2,7453 |
| Simple + C4 | 3,5369 | 2,7704 |
| Simple+C1–C3+masques C4 | 3,2341 | 2,68315 |
| Simple+C1–C3+C4 complète | 3,8755 | 2,77997 |

Simple+C4 se dégrade +16,36 % pour Ridge (IC du gain absolu [−0,8482;−0,1353]), +0,91 % pour ExtraTrees. Gain conditionnel valeurs C4 par rapport à masque : dégradation Ridge +19,83 % (IC du gain [−0,9671;−0,3292]), ExtraTrees +3,61 %. Le placebo DEV fait mieux que vrai C4 pour les deux modèles. Holm p=1,0 pour les huit tests unilatéraux de supériorité; **gate NON**. Ces deux nouvelles sources portent le total de 108 personnes qualifiées réservées (28 + 80), comptées séparément, et elles ne confirment pas la transférabilité du gain antérieur IMU sur EMG. Cela ne prouve pas que C4 est sans information dans tout autre contexte ou tâche, ni que le résultat IMU initial était faux. L'exposition des entrées et la cible restent non cliniques.

La sélection publique est expurgée des résultats individuels et de l'identifiant du pilote. Les protocoles originaux gelés demeurent intacts dans l'archive privée. Les copies publiques et les empreintes sont cartographiées, le script de préparation de rejeu refuse d'écraser les originaux. Les sources primaires demeurent accessibles selon leur licence.

Rejeu du volet réel complet : 6/6 profils natifs, 4/4 sorties analytiques et prédictions exactes à l'octet près. Invariance au remplacement de la vérité dans matrices et donneurs placebo (les deux corpus). 386/386 fichiers sources vérifiés (222 Katmah, 164 Tai Chi), 109 fenêtres Katmah qualifiées cumulées et 327 batteries, 80 batteries mono-canal Tai Chi réservées. 160 modèles + 12 modèles transfert gelés; seize tests de supériorité Holm p=1.0. 279/279 empreintes de branche et 45 fichiers de sélection publique (dont variantes expurgées); 13/13 manifestes du protocole public régénérés et vérifiés, aucun pseudonyme littéral du pilote dans la sélection.

## 9. C4 conditionnelle — nouveaux générateurs synthétiques, non-confirmation

Le banc utilise 96 groupes FIT et 48 CAL issus de quatre familles DEV, 96 HELD issus de quatre autres générateurs (bistabilité cubique, carte Ricker, hétéroscédasticité GARCH sous stress, compression jumelle), quatre mondes appariés N/P/I/PI par groupe, deux fenêtres disjointes de 112 points par voie. A seul 224 points; A+B 448 points. Tous les modèles d'une même voie ont les mêmes observations ; ne pas comparer les deux budgets comme équivalents en information. La vérité P (intervention latente) ou I (intervention instrumentale) n'entre pas dans les prédicteurs. 806 modèles gelés avant le premier des 96 groupes réservés (403 par vue), sans avertissements d'entraînement. Donneurs FIT uniquement, appariement sur covariables/masques observables, exclusion du groupe propre ; relecture statique indépendante avant HELD sans fuite identifiée. Le GARCH positif fort peut dépasser la condition de stationnarité, traité comme stress, pas comme variance stationnaire constante.

Les identités de construction sont vérifiées sur 960 profils HELD : DFA/Hurst à 1e−12 dans 960/960, SpectralBeta/SpectralDimensionBruteInfo exact 960/960, dimension spectrale qualifiée exacte 149/149 quand disponible (autres indisponibles). Les 24/24 paires de compression P/I sont strictement identiques sur A, distinctes sur B ; changer de représentation ne peut lever cette égalité de données. Les statistiques simples, valeurs natives, masques, placebos, contrastes, projections d'interaction et ablations sont gardés distincts. Les contrastes sont NA si l'échelle de développement n'est pas qualifiée.

| Modèle AB, 192 décisions P/I | NLL, nats | Erreurs forcées |
|---|---:|---:|
| Ridge simple | 0,540484 | 45 |
| Ridge simple + C1–3 | 0,608622 | 45 |
| Ridge + C1–3 et masque C4 | 0,603635 | 45 |
| Ridge + C1–3, masque et placebo C4 | 0,594595 | 44 |
| Ridge + 29 (vraie C4) | 0,615565 | 41 |
| Ridge + C1–3 et C4 dédupliquée | 0,613129 | 41 |
| ExtraTrees simple | 0,360083 | 25 |
| ExtraTrees + 29 | 0,411925 | 30 |

Le petit gain d'exactitude forcée de Ridge (45→41 erreurs) est accompagné d'une dégradation de ses probabilités et non confirmé dans l'autre famille de modèle. Les quatre contrastes primaires AB (gain NLL positif favorable) échouent : full vs C1–3 −0,00694 [-0,04006;+0,02580]; vs masque C4 −0,01193 [-0,04360;+0,01952]; vs placebo −0,02097 [-0,06729;+0,02820]; dédup vs masque −0,00949 [-0,03984;+0,02139]. Tous Holm p=1,0 (8191 permutations signées). Critère ≥0,02 nat, IC bas positif, Holm et toutes 4 familles favorables : **0/4 confirmés**. Un classement meilleur ne suffit pas à démontrer des probabilités améliorées.

La validation utilise le groupe latent et non les 4 mondes ou les nombreuses comparaisons. Les modèles ExtraTrees secondaires sont scellés; aucune sélection sur HELD. Les conclusions restent limitées à ces générateurs. Par construction, la calibration conformale issue de familles DEV n'est pas assurée échangeable hors familles, sa couverture HELD reste descriptive.

A : 679 contrastes secondaires, dont 70 résultats significatifs après Holm à deux côtés (16 gains directionnels et 54 dégradations), mais aucun ne franchit conjointement taille d'effet, IC, Holm et toutes les familles. Le meilleur gain positif est le maintien de LZ76_Witness (complet vs retrait) +0,02738 nat, favorable seulement dans 3/4 familles ; maintien Petrosian +0,01105 nat, couples inverses ajoutant Sevcik/Katz à C4 ≤0,00545 nat. Rien ne démontre l'apport spécifique de C4. AB : 675 contrastes, zéro Holm significatif et zéro adoption. La correction utilise la famille secondaire globale A+AB (1 354 comparaisons), 65 535 permutations pour permettre une résolution <0,05/1 354 ; l'amendement a été gelé prospectivement avant les scores, quatre tests primaires inchangés.

Atlas : 1 896 batteries natives distinctes, 2 400 références de fenêtres, 623 616 orientations de champs dont 503 418 différences numériques qualifiées, 25 984 axes dont 22 000 calculables. Atlas ancres/champs 311 808 orientations avant/après (245 018 différences de contraste qualifiées), 12 992 axes dont 10 690 calculables. Panel C4 gate 40 : 32 NON_APPLICABLE_NON_POWERLAW, 8 PASS. Les absences ne sont pas imputées en observations. Les 5/24 interventions GARCH positives fortes sortent de la stationnarité, conservées en stress hétéroscédastique, pas réinterprétées après coup.

12/12 groupes sélectionnés rejoués exactement, 11/11 sorties analytiques et atlas bit-identiques. 307/307 empreintes conformes, sélection publique synthétique de 296 fichiers sans modèles sérialisés ni journaux.

**Conclusion du volet :** sur des familles totalement nouvelles, aucune information conditionnelle C4 positive confirmée par les critères scellés, ni par les secondaires. Les gains locaux de prédiction S44 ne se transfèrent pas automatiquement; cela ne démontre pas l'inexistence d'un effet spécifique dans d'autres domaines.

## 10. Conclusion scientifique et suite proposée

1. **Ne pas déclarer de classe C5 ou C6** au vu de relations d'ordre élevé ou de résidus. Un mécanisme latent, un contexte omis, un artefact de synchronisation et une combinaison algébrique peuvent donner des manifestations observées différentes. Les contre-exemples exacts, avec ou sans appariement multivarié, sont des limites d'identifiabilité, non preuve d'une nouvelle loi.
2. **C4 brute n'est pas un détecteur universel.** Deux résultats directionnels IMU précédents sont conservés comme pistes, mais ni le transfert synthétique hors familles (0/4), ni les deux nouvelles sources EMG (16/16 tests de supériorité négatifs) ne montrent un apport propre confirmé. Les valeurs individuelles et les masques de disponibilité restent des témoins séparés ; ne pas confondre le statut et la mesure.
3. **Garder V2.6.1 et V7.1 comme candidates techniques autonomes, les anciennes références intactes.** Les corrections locales sont mieux testées; l'API brute dans certains cas extrêmes et les hypothèses des estimateurs continuent de limiter l'interprétation. L'invariance d'unité n'est pas l'estimabilité universelle.
4. **Priorité S46 proposée : le contrat du nul et de l'instrument**, avant toute nouvelle recherche de seuil favorable. Comparer les nuls périodiques tenant compte de la phase, durée et raccord, sous bruit et cadence variables (oscillateurs sans changement, modulations lisses, ruptures réelles) avec réserves indépendantes. Conserver comme témoins les nuls historiques qui échouent. Mesurer globalement fausses alertes, puissance, dates de confirmation et abstention, distinguer non-rejet d'un nul et absence de changement. Ne pas estimer un seuil universel a posteriori sur S45.
5. **Résolution locale et géométries hétérogènes.** Construire de nouvelles familles indépendantes de nuages multiscalaires, mélanges, quasi-simplexes, grilles, densités variées et outliers contrôlés. Comparer la stabilité des rapports de distances localement, le nombre de voisinages qualifiés et le biais à vérité connue ; ne pas corriger par un plafond arbitraire ni éliminer les points rares pour rendre le résultat favorable. Maintenir un registre explicite des défauts du modèle statistique, pas seulement des unités.
6. **Réplication spécifique IMU**, si une source indépendante assez large est disponible, sans obtenir une conclusion favorable en changeant d'instrument ou de cible post-hoc. Les résultats S43/S44 concernent l'IMU, les données S45 sont une extension EMG plus difficile. Pour valider l'apport de C4, réserver des participants et des sources indépendantes, inclure le placebo sans étiquette, appliquer un protocole dimensionné par groupes et rapporter le risque même si aucun signal n'est retrouvé. Explorer la complémentarité physique–instrumentale lorsque la référence externe existe réellement.

L'objectif reste la recherche d'information que des observations et méthodes usuelles ne résolvent pas, non la défense inconditionnelle de T_log. Toutes les conditions testées sont interprétées comme telles, et les éventuelles affirmations positives restent falsifiables.
