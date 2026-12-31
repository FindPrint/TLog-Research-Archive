# F25-S18 — Épreuve de falsification de l'information relationnelle
**TLog V2.5.0 expérimental — TagPrint / Zackary Drasse-Ménard**

Le parent S17 (SHA256 1a945e00c888c445f2c8654b9ec8664287243b2f385943845e95d961ab7bd8d2), le noyau natif et les textes théoriques embarqués sont gelés. Toute validation d'un nouveau score ou niveau d'information est séparée de la validation des quatre classes de la théorie.

## A. Test exact conditionnel de l'ordre quatre et limites d'identifiabilité
La question statistique est précise : la loi **observée** jointe de quatre variables binaires nécessite-t-elle un terme loglinéaire d'ordre quatre, au-delà de toutes ses marginales triples ? Ceci est distinct de la question physique : cette relation provient-elle d'une interaction directe du système latent plutôt que de capteurs, de facteurs cachés ou de sélection ? L'information mathématique contenue dans une loi observée ne désigne pas par elle-même son origine.

L'inférence exacte conditionnelle de tables de contingence loglinéaires est un cadre établi, pas une nouvelle théorie inventée ici : P. Diaconis et B. Sturmfels, *Algebraic Algorithms for Sampling from Conditional Distributions*, Ann. Statist. 26 (1998), 363–397, https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Diaconis/Diaconis8.pdf; A. Agresti, *A Survey of Exact Inference for Contingency Tables*, Statist. Sci. 7 (1992), 131–153, https://alanagresti.com/articles/agresti_1992.pdf. Application ici à la fibre unidimensionnelle particulière d'un tableau 2×2×2×2.

Pour une table c de 16 comptes, indice binaire 0000…1111, v_i=(-1)^{popcount(i)}. Les tables partageant exactement toutes les marges de trois dimensions sont c+t v, t entier entre −min_{v_i=+1}c_i et +min_{v_i=−1}c_i. Sous une loi multinomiale loglinéaire sans interaction d'ordre quatre, le terme de vraisemblance dépendant des paramètres reste constant sur cette fibre. Les poids conditionnels sont proportionnels à 1/∏_i(c_i+t v_i)! (normalisation en log). P-valeur bilatérale par ordre de probabilité, somme des poids de tables au plus aussi probables que c. Pas de tirage de substitut ni d'ajustement des paramètres pour la p-valeur; seuil fixé à .02. Une fibre à une seule table ne fournit aucun rejet; une table vide est indisponible. Les hypothèses restent des observations iid conjointes complètes, binning gelé et mécanisme d'éligibilité adéquat. Aucun p-value valide garantie sur des copies corrélées, sélection MNAR ou loi latente non directement observée.

### Protocole prospectif
Huit familles de lois loglinéaires non uniformes à champs et couplages randomisés, quatre développement, quatre réservées; nouvelles familles/graines par rapport à S17. Référence avec termes pair/triplet, alternatives faibles et fortes par modification de parité quatre qui conserve exactement les marges propres. Budget nominal 64,128,256,512,1024,2048,4096, 128 blocs indépendants par famille dev et 256 par famille held. Les répétitions de quatre observations par grappe sont intentionnellement testées comme mauvaise pseudo-réplication, puis une observation par grappe choisie avant lecture des valeurs. Les masques MCAR retirent 25% des enregistrements indépendamment, on reporte le nombre réellement complet. Le scénario MNAR conserve 90% des parités positives et 40% des négatives, ce qui peut fabriquer un ordre quatre observé. Flips indépendants 10%/20%, mélange latent de deux produits Bernoulli, projection maximum d'entropie Q3 de ce mélange (null observé adéquat), et gain/artefact instrument de provenance opposée mais loi observée identique à l'alternative. Ces derniers ne sont pas tous des H0 statistiques : ils sont des contrôles d'origine/mécanisme, pour lesquels un rejet observé peut être correct statistiquement et faux s'il est attribué au système latent.

Comparateur brut : amplitude absolue de la parité empirique avec seuil gelé maximum des quantiles supérieurs 98% de chaque famille et null admissible de développement, par budget nominal, dépassement strict. Le calibrage de l'exact conditionnel ne dépend pas des paramètres appris. Critère primaire p≤.02, budget nominal 2048: borne supérieure unilatérale Clopper–Pearson 99% (Bonferroni pour cinq scénarios nuls admissibles, confidence familiale 95%) ≤5% pour chacun des cinq scénarios sur 1024 blocs réservés par scénario; borne inférieure CP95 de puissance ≥60% pour alternative forte propre. Le critère couvre exclusivement le H0 statistique observé, pas une indication universelle de physique. Les taux par famille et tous les échecs sont conservés.

Comparaison prédictive supplémentaire : ajuster Q3 et Q4 sur mêmes comptes train + 0,5 par cellule, sélection adaptative **uniquement** par test exact sur train; test indépendant à budget identique, comparaison du log-loss en bits/observation, 64 blocs par famille et six conditions, n128/512/2048. Gel préalable : gain adaptatif vs Q3 avec IC95 inférieur >0 sur forte propre n2048 et pas de perte moyenne supérieure à .005 bit sur paire/triplet n2048. Ne pas confondre la p-valeur conditionnelle et la log-loss. Les deux dimensions sont mesurées séparément.

### Résultat primaire — succès statistique dans le domaine admissible
À budget nominal 2048, 1024 blocs par scénario (quatre familles entièrement réservées ×256) :
| H0 observé admissible | Rejets /1024 | Borne supérieure CP99% |
|---|---:|---:|
| Pair clean | 13 | 2,34% |
| Triplet clean | 21 | 3,33% |
| Triplet MCAR | 20 | 3,21% |
| Triplet un par grappe | 3 | 0,98% |
| Mixture projetée Q3 | 15 | 2,60% |

Les cinq critères de fausse alerte sont satisfaits. Alternative forte propre : **1024/1024 rejets**, borne inférieure CP95% 99,71%, donc critère de puissance satisfait. Le comparateur par parité absolue calibré dev déclenche 646/1024 alertes sur le mélange projeté Q3 réservé, malgré aucune interaction d'ordre4 loglinéaire, contre seulement 15/1024 pour le test conditionnel. Le test exact tient compte des marges triples, ce que la parité absolue ne fait pas.

**Limite concrète:** triplet inchangé avec quatre copies de chaque observation, traité à tort comme IID, 222/1024 rejets (21,68%); avec une observation indépendante par grappe, 3/1024. MCAR 25% donne en moyenne 1534,93 observations complètes à budget nominal 2048; la sélection d'un par grappe donne 512, jamais 2048 indépendants.

### Frontière de détection — échantillon, bruit, dépendance
Pourcentage de blocs held dépassant p≤.02, 1024 blocs par scénario et budget. Les familles sont celles du banc et pas une population universelle.
| Budget nominal | Faible propre | Forte propre | Forte flip10% | Forte flip20% | Forte un par grappe |
|---:|---:|---:|---:|---:|---:|
| 64 | 8,6% | 79,5% | 8,2% | 0,8% | 0,2% |
| 128 | 26,6% | 99,5% | 30,4% | 2,5% | 19,5% |
| 256 | 60,7% | 100% | 63,7% | 5,5% | 78,4% |
| 512 | 92,4% | 100% | 94,9% | 12,4% | 99,5% |
| 1024 | 99,9% | 100% | 99,9% | 27,2% | 100% |
| 2048 | 100% | 100% | 100% | 59,9% | 100% |
| 4096 | 100% | 100% | 100% | 91,6% | 100% |

Ces résultats bornent un domaine expérimental, et non une taille minimale universelle. L'ordre quatre fort ici est plus marqué que dans S17 (lois génératrices nouvelles, plus proches de l'uniforme), donc ne pas attribuer toute différence au nouveau test. L'interaction faible exige davantage de données; le bruit indépendant par canal atténue fortement l'ordre quatre; la répétition n'ajoute aucune observation indépendante.

### Faux mécanismes, vrai désaccord observé
À n2048 : 1024/1024 rejets sous sélection MNAR dépendant de la parité d'un triplet latent, 852/1024 sous mélange de deux composantes conditionnellement indépendantes, et 1024/1024 pour un canal de mesure transformant Q3 en loi observée forte Q4. Le mélange projeté sur Q3 avec mêmes marges triples est admissible et donne 15/1024, contrairement au mélange original. Les lois observées de ces mécanismes peuvent réellement acquérir un terme d'ordre4 statistique; ces rejets ne sont pas automatiquement des fausses alertes *statistiques*. Ce seraient de fausses attributions à la dynamique physique si un opérateur les interprétait comme preuve d'un couplage direct latent. Les 56 paires par famille et budget, physique vs artefact, sont exactement les mêmes comptes observés; 56 paires de contrôle de grappe sont également vérifiées. Une méthode qui ne reçoit que ces observations ne peut pas distinguer l'origine même en augmentant n. Cela interdit l'adoption d'un détecteur de mécanisme latent sur seules ces données.

### Valeur prédictive complémentaire
À budget train/test indépendant n2048, 256 blocs held par condition :
| Condition | NLL Q3 (bits/obs) | NLL Q4 systématique | NLL conditionnel adaptatif | Gain adaptatif vs Q3 |
|---|---:|---:|---:|---:|
| Pair | 3,957026 | 3,957363 | 3,957050 | −0,0000245 |
| Triplet | 3,947881 | 3,948273 | 3,947919 | −0,0000373 |
| Forte propre | 3,948599 | 3,767271 | 3,767271 | +0,181329 |
| Faible propre | 3,948780 | 3,924832 | 3,924832 | +0,023949 |
| Forte flip10 | 3,978415 | 3,951604 | 3,951604 | +0,026811 |
| Forte flip20 | 3,992435 | 3,990149 | 3,991041 | +0,001393 |

Forte propre IC95% descriptif à familles fixées [+0,179566;+0,183082]. Les critères complémentaires gelés satisfaits (borne gain>0; petit surcoût null inférieur à .005). Sélection par test train, **pas par log-loss held**. Le gain démontre la valeur prédictive sur loi synthétique observée du terme ordre4 dans cette situation, pas la valeur du T_log natif ni d'une nouvelle classe fondamentale.

### Audit
Fonction autonome expérimentale `s18_exact4(counts,alpha=.02)`. 16 comptes dans l'ordre binaire 0000…1111, entrée complète et appariée; renvoie taille fibre, p-valeur, rejet statistique, parité observée et conditionnelle; aucune causalité déduite. Référence arithmétique rationnelle brute sur 32 tables à supports 16/32/64/128, conservation exacte de toutes marges à trois coordonnées, erreur max p 8,88e−15. 896 tables comparées à l'implémentation du banc, trois entrées invalides rejetées, table vide indisponible. Le test exact conditionnel relève de l'inférence classique (cité ci-dessus) et n'est pas une invention du projet.
L'écart KL(P||Q3) moyen des quatre familles réservées confirme la distinction de loi : triplet et mélange projeté ≈0 à l'erreur numérique, mélange latent .004629 bit, sélection MNAR .101953 bit, alternative forte propre .182176, forte flip10 .027599, forte flip20 .002687, artefact de mesure alias .182176 exactement comme l'alternative. L'ordre4 observé de l'artefact n'est pas une erreur mathématique du test. **Le test exact ne peut pas interpréter cette information comme provenant du latent.** Rejeu complet des neuf fichiers (lois, comptes, p-valeurs, scores, contrôles et CLI) identique à l'octet.

## B. Banc indépendant avec registre natif, bruit et manque de mesures
1 792 banques indépendantes, familles de développement et de test distinctes, ordre k3 ou k4 connu du protocole (pas découvert). Nulls log-linéaires randomisés, bruit, gains communs, mélanges de lois par segments et données manquantes. Comparateurs exact conditionnel de la plus haute interaction (k3/k4), résidu IPF, moment brut et modèle simple appris; même budget par comparaison. Seuils gelés par maximum de calibration strict, critère de borne CP95 globale <=5% et CP97,5% par famille. Les résultats ne sont pas comparables à la p-valeur .02 directe du banc A car seuil de décision et difficulté de la génération diffèrent.

### Banque complète de référence, réserves 512 négatives / 256 positives
| Méthode | Fausses alertes | Détections | Borne CP95 FPR |
|---|---:|---:|---:|
| Moment brut | 4/512 | 5/256 | 1,779% |
| Exact conditionnel | 0/512 | 15/256 | .5834% |
| Résidu MaxEnt IPF | 0/512 | 6/256 | .5834% |
| Modèle simple | 1/512 | 17/256 | contrôle passe |

Les quatre méthodes passent leurs propres critères de type-I global et par famille dans ce banc, mais puissance très faible. Exact vs moment brut améliore de 3,906 points de TPR, IC97,5% [0;+7,8125], donc contraste de supériorité préétabli échoue. 913/1792 tables à fibre singleton, résolution insuffisante pour la majorité; IPF non convergent 4 cas (status N/A et pas d'alerte). Détections exactes et IPF toutes en k3, aucune en k4. Les seuils finis de calibration conservateurs et la rareté d'observations jointes intactes réduisent la puissance. Cela ne contredit pas le succès de A sur lois et budgets admissibles plus puissants.

### Sous-banc natif à budget égal
432 cas prévus; seulement 178 batteries natives sur produit analogique conjoint d'un segment intact ≥64 (53 train, 74 cal, 51 test), 157/208 test explicitement N/A. Aucune compression des trous ni imputation de classe C4; 15 combinaisons, 29 ajouts et retraits, C4 indirecte et 79 modèles. Le produit est déterministe à partir de flux appariés; ne pas interpréter l'ordre synthétique comme temps physique.
| Méthode | FP /160 | TP /48 | Critère type-I par famille |
|---|---:|---:|---|
| Exact conditionnel | 0 | 7 | passe |
| IPF | 0 | 4 | passe |
| Moment brut | 44 | 19 | échec |
| Simple à même budget | 3 | 5 | échec |
| Simple + 29 champs | 3 | 5 | échec |
| C4 indirecte | 2 | 4 | échec |
| Natif seul | 9 | 0 | échec |

Exact et IPF seuls parmi 79 méthodes satisfont les critères (CP95 global 1,855%, chaque famille 0/80, CP97,5% upper 4,506%); simple et toutes classes ont CP95 global 4,774% mais bornes familiales 8,741 et 6,769%, échec. C4 indirecte borne par famille 6,769%, échec. Aucun contraste principal d'adoption satisfait. Aucun gain opérationnel du registre natif établi dans ces réserves. La disponibilité de la dimension spectrale C4 est 0/51 profils test calculables; témoins distincts. Les autres fenêtres non admissibles restent dans le dénominateur.

Rejeu-cache réussi : 1 792 signaux, masques, tables exactes/IPF et vérités régénérés, tous ajustements/seuils/scores/métriques identiques, mutation des labels held sans effet, segments continus vérifiés, 178 batteries relues et non recalculées. Échec conservé sans retouche.

## C. Falsification quantique calée sur les archives Rydberg et nouvelle source Sycamore
### C1 — nuls réalistes de transfert et limites de lissage
Rydberg S17 est un référentiel historique, non nouvelle acquisition : DOI https://doi.org/10.1038/s41467-025-55947-2. À partir de tables sources, oracles maxent d'ordre2/3 et alternatives d'ordre3/4 avec moments inférieurs exactement conservés (Lagrange). Huit gabarits DEV et douze HELD à alpha distinct, 128/128 tirages synthétiques à égale consommation, chaque gabarit est une loi de référence, pas une nouvelle expérience quantique. Choix développement pseudo .1 et mélange K4, seuils calibrés sur 160+160 nuls fresh. Les scores de gain log-loss sont distincts du test exact A.
- Null q2 : 13/288 alertes (4,51%), intervalle Wilson95 Monte Carlo [2,66%;7,57%].
- Null q3 : 9/288 (3,13%), [1,65%;5,83%].
- Alt3 : 255/288 (88,54%); alt4 : 122/288 (42,36%).
Le taux empirique est bas sur ces nuls, mais leurs bornes supérieures dépassent 5% ; **ne pas revendiquer la même garantie stricte que A**. Puissance d'ordre4 limitée au budget 128. Stress mélange de blocs (96 cas) : taux de signal apparent 3,125%, mais le mélange n'est pas garanti null d'ordre inférieur; pas un FPR. Gain moyen négatif sur pooling et stratification, supports stratifiés différents. Rejeu des 1 536 tirages et des 64 vérifications exact; pas de nouveau tir physique dans cette partie.

### C2 — Données réelles dérivées de Google Sycamore, nouveau corpus
Source primaire Google Quantum AI, *Suppressing quantum errors by scaling a surface code logical qubit*, Nature 614 (2023), données CC BY 4.0 DOI https://doi.org/10.5281/zenodo.6804040. Nouvelle source dérivée publique : jeu de développement https://huggingface.co/datasets/openssi-dev/frontierai4s-surface-code-decoding. Le dépôt repackagé est distingué de l'archive primaire. Archive publique development complète 77 424 105 octets, SHA LFS/manifest exact, membres, géométrie des circuits, identifiants opaques de tirs vérifiés; pas de job ID et pas de vérification indépendante de l'origine de chaque événement. Pas de données privées du challenge, grader ou labels utilisés. Tentatives source Willow 1,28GB Range 501, archive Zenodo Sycamore 403, VarQEC reconstructions d'états non qualifiées, GHZ déjà historique, toutes documentées. L'archive dérivée volumineuse n'est pas dupliquée dans le monolithe : révision/hashes, sélection exacte et preuve de récupération intégrées.

Les événements de détecteurs sont **des bits dérivés conjoints par tir**, pas des états ou mesures brutes de qubits. 22 conditions réellement lues, 22×1 024 = 22 528 identifiants sélectionnés distincts, quatre groupes distance3 (2 patches×X/Z), géométrie physique des six détecteurs appariée, un panneau spatial et un panneau deux tours. R05 train, r07 développement pour choix du lissage et mixture (pseudo .1, K2), r09/r13/r21 12 conditions held distinctes. Deux budgets 128 et 1024, 24 panneaux par budget, observations communes aux panneaux non IID indépendantes en elles-mêmes. Aucune assertion d'indépendance des jobs ou de vérité d'une nouvelle phase. NLL en nats/tir, moyenne des deux panneaux puis égal-condition. Données brutes communes aux méthodes.

| Budget | Gain 1→2 | Gain 2→3 | Gain 3→4 |
|---|---:|---:|---:|
| 128 | +.04219 (9/12) | −.04391 (0/12) | −.01405 (1/12) |
| 1024 | +.06340 (12/12) | −.00384 (1/12) | −.01076 (0/12) |

Au budget128, mélange K2 choisi dev meilleur que k4 +.04565 (11/12); quand les colonnes sont permutées, gains négatifs −.03702/−.03451/−.02427 à budget128. Au budget1024 mixture K2 vs k4 −.00299 (6/12), full held cohérent. L'ordre paire présente un gain descriptif sur ce corpus réel nouveau; les ordres ajoutés 3/4 ne transfèrent pas. Aucun résultat de décodage logique ou d'intrication revendiqué.

Native par fréquence d'événements sur 24 cycles authentiques (X/Z r25), deux voies1 calculées, 13/28 champs numériques chacune et 5/8 tests disponibles, voies2 2/2 longueur insuffisante, C4 dimension spectrale N/A; jamais pseudo-ordre de tir. 22 membres et 22 528 IDs vérifiés; 336 modèles rejoués exactement. Pas de nouvelle mesure en laboratoire, mais nouveau corpus public indépendant des Rydberg S17.

### C3 — projection complémentaire exacte sur quatre détecteurs
Prédéfini avant résultats de C2: quatre premières coordonnées des deux panneaux physiques préfixés; marginalisation des comptes 64→16, aucun choix de site d'après le résultat. 24 tables held pour chaque budget. p-value **nominale** sous hypothèse de tirs IID non vérifiée, Bonferroni .02/24. À n128, 23/24 fibres singleton, 0 rejet; à n1024, 2/24 singleton, 0 rejet. Q4–Q3 gain moyen logloss −.0063345 puis −.0004123 bits/tir, le gate exact appliqué **seulement au train** choisit Q3 pour tous 24/24 modèles aux deux budgets, donc adaptive = Q3. Deux exports exacts au rejeu. Ce complément sur les mêmes données ne constitue pas une confirmation d'absence de structure ni une preuve de validité des p-values en matériel quantique. Il révèle l'effet des tables rares et la limite de pouvoir identifier ordre4 avec ce support.

## D. Transfert réel multicapteurs indépendant de BROAD
### D1 — FIU : impossibilité de validation stricte
FIUMARGDB, Sensors 2023 23(8), 3786, DOI https://doi.org/10.3390/s23083786, https://www.mdpi.com/1424-8220/23/8/3786. 30 participants déjà examinés dans S14, nouvelle question de transfert inter-source sans réajustement du modèle BROAD S17. Les différences de repères et d'orientation relative initiale rendent nécessaire une adaptation de contrat explicite fondée uniquement sur capteurs startup; les cibles angulaires relatives ne sont pas identiques à l'orientation ENU absolue S17. Modèles et seuils historiques gelés. 90 fenêtres intentionnelles, 14/90 scores passés admissibles, 13/90 références optiques/timing admissibles séparément, **0 futur conjoint estimateur/référence conforme** au contrat strict de durée et espacement. Aucun risque, AUROC ou efficacité de transfert stricte estimable. Ne pas supprimer les 76 indisponibilités du dénominateur. Échec conservé.

Compatibilité séparée choisie après audit de cadence, avant labels, seuil max gap explicitement relâché à 150ms (pas de réajustement des 14 scores passés). Calcul futur avec timestamps réels, propagation explicite, pas d'imputation de vérité. Six futurs filtre possibles, 39/90 référence timestamp/tracking admissible séparément, seulement **deux labels joints sur deux participants** (un >10°). Référence base opérationnelle accepte 9/90, deux références connues, une faute, sept manquantes. Rétrospectif k7 : une référence connue, zéro faute observée, intervalle pire/meilleur cas pour risque de [0;85,7%]. Aucun résultat confirmatoire. Le problème est l'identifiabilité/qualité du contrat de mesure, pas une preuve d'échec physique du modèle.

### D2 — nouveau corpus réel Sassari, pilote partiel
Caruso et al., *Orientation Estimation Through Magneto-Inertial Sensor Fusion: A Heuristic Approach for Suboptimal Parameters Tuning*, IEEE Sensors J., DOI https://doi.org/10.1109/JSEN.2020.3024806 ; révision release v5.0, dépôt auteur https://github.com/marcocaruso/mimu_optical_dataset_caruso_sassari. Six IMU sur la même planche synchronisée Vicon, trois mouvements/vitesses communes à 100Hz. La magnitude magnétique en unités arbitraires ne permet pas l'application intégrale du contrat BROAD en microtesla. Utiliser seulement sous-modèles gelés compatibles avec sous-ensembles gyro/acc/innovation, direction magnétique TRIAD et cible d'orientation relative, sans refit. 72/72 fenêtres et références, mais trois trajectoires communes ×6 capteurs ×4 segments, **pas 72 expériences indépendantes ni 18 acquisitions distinctes**. 31/72 erreurs >10°.
| Sous-modèle gelé compatible | Spearman | RMSE log | Fautes à couverture rétrospective k36 | Décisions opérationnelles |
|---|---:|---:|---:|---:|
| gyro + acc | .8643 | .5449 | 3/36 | 0/24 |
| gyro + acc + innovation | .8846 | .8982 | 0/36 | 9/50 |
| innovation seule | .9358 | voir rapport | 0/36 | 4/43 |

Signal descriptif de meilleur classement après ajout de l'innovation, mais RMSE plus mauvaise et couvertures opérationnelles très différentes, trois mouvements liés. L'évaluation ne teste pas le pipeline complet, n'établit pas de gain décisionnel ou d'information propre à TLog. C'est un pilote réel nouveau, avec contrat partiel explicitement différent.

Précisions physiques : 56 batteries natives FIU (14 passés ×4 flux), aucun mag amplitude calibré pour Sassari. F1/F2 FIU trial01 ancre35 saturation / pas de plateau, trial04 N/A grille sans remplacement (B9, stress off). Le transfert absolu BROAD→FIU est inéligible en raison des repères. Contrat relatif adaptatif avant scores, pas de réapprentissage; les 28 modèles S17 du fichier SHA65fbc5…d sont appliqués à l'identique. Les trois sources MAT Sassari et documentation officielle taille/SHA vérifiés; seules tranches utilisées FIU ≈2,02 Mo et Sassari ≈2,3 Mo embarquées. Dépôt FIU GPLv3 sans licence séparée des données vérifiée, redistribution publique non autorisée dans cette campagne. Orientation optique relative et pas de calibration à partir d'elle côté score. Rejeu FIU passé 14/14 exact + échec futur strict reproduit; 16 sorties scores/labels/compat/Sassari byte-identiques, parité série/fork d'un essai; les autres fenêtres natives et scores sont archivés, non second recalcul complet. Sassari innovation seule RMSElog .6134, pas un nouveau modèle TLog. Correction technique de sérialisation index sans effet scientifique documentée.

Audit QEC source : archive dérivée SHA0e9ce836eb1b142c6f96ec088d32031759ff54ae0913884567a6b3c291f06e2b, repo https://huggingface.co/datasets/openssi-dev/frontierai4s-surface-code-decoding révision 8f5690c64c6d64f60b1a4819739124e8024fd2e1, 44 membres rehash, 22 lignes/sélections conjointes et deux profils natifs réextraits identiques; qec_selected.npz exact inclus. Archive complète historique dérivée exclue du monolithe, récupération pin et empreinte incluses. Aucun accès aux archives privées d'évaluation du challenge. Replay null 64 modèles exacts + 1536 tirages et 96 blocs, audit des marges inférieures max erreur 1,835e−7; QEC 336 modèles exacts. Les 1792 checkpoints de B sont archivés sans doublon dans ZIP déterministe (2,6 Mio), 1792 CRC/SHA vérifiés, seconde fabrication et restauration en dossier vide exactes. Instructions de restauration sûres intégrées.

## E. Décision et recommandation
Le test exact conditionnel est **retenu comme référence statistique expérimentale** dans son domaine admissible de quatre mesures binaires conjointes IID, pas comme nouvelle règle de TLog, ni détecteur de mécanismes. Son succès pré-gelé montre l'intérêt de conditionner l'information sur les relations inférieures avec contrôle des erreurs. La frontière est quantitative : effectif réellement indépendant, quantité conjointe de points, bruit et mécanisme de sélection. La classe null théorique ne doit pas être assimilée au nul de loglinéarité ni à une absence de structure.

Les réserves réalistes du registre natif ne satisfont pas les critères d'adoption de contribution supplémentaire; les données réelles QEC n'améliorent pas ordre3/4 malgré valeur des paires, FIU ne permet pas la validation stricte, Sassari reste pilote partiel avec trois mouvements communs, aucune conclusion universelle. Une variation de paramètre ou du type de mesure ne prouve pas une nouvelle classe. L'audit protège la distinction entre information observée et origine latente. Ne pas ajuster à nouveau ces mêmes réserves.

Prochaine priorité : un instrument de **qualification préalable de la mesure** qui indique le contrat valide (alignement, support, identité du canal, effectif indépendant, sélection/censure, granularité et vérité disponible), l'information conjointe accessible et la possibilité d'abstention. Une validation empirique nouvelle de ce contrat à travers dispositifs ou sessions effectivement indépendants, et une comparaison avec la référence exacte sur des nuls réalistes, est plus informative qu'une nouvelle augmentation du nombre d'estimateurs. Les quatre classes de votre théorie restent inchangées.
