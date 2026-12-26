# Audit indépendant de TLog V4.4.2 — 26 décembre 2026

## Décision

Conserver V3.1.0 candidate comme référence gelée et V4.4.2 comme candidate exploratoire distincte. Aucun changement des fichiers fournis, du monolithe de référence, de la théorie ou des dépôts public/privé. Cet audit est exploratoire et n'a consommé aucune réserve S55. Tous les témoins sont synthétiques.

## Provenance

| Fichier | Octets | SHA-256 |
|---|---:|---|
| old.py (V3.1.0) | 1239572 | d147db35c3ae44609d1c4682f2b4e6dade9c9ac4eb30ce4386dd6f1b9473369f |
| new.py (V4.4.2 fournie) | 1495359 | 357faf54220aa23e2df7cd39c7d0b8450417b5480a92149329f1bc4ac7e8b98e |
| theory.txt (TLog(7).txt) | 18077 | e9f95f91a23fe678b8c83ac40baf27389bedd2bd047a94bca2dcf0e1a7367290 |

Référence publique : https://github.com/FindPrint/TLog-Research-Archive/blob/90e45bd3b74649842509571bc870d135a5379005/TLog_V3_1_0_Universel_Candidate.py

Les deux textes théoriques intégrés sont inchangés. Le texte fourni est identique en mots au texte original embarqué (espacement/sauts de ligne ignorés) mais non à la version clarifiée V2.4. Cette dernière précise que haute dimension ne signifie pas chaos et que log(n) change mécaniquement avec taille. Conserver les deux, sans transformer la clarification en modification silencieuse de la théorie de l'auteur.

## Comparaison technique

V3.1.0 : 23 889 lignes, 583 définitions de fonctions AST, 29 champs, F1/F2/F3 et qualification de support. V4.4.2 : 29 563 lignes (dernière sans retour à ligne), 695 définitions, 13 des 16 sections historiques identiques. Changements : section 03 plafond D2=600 (au lieu de 400 pour la batterie), section 05 plafond explicite dans Voie 2, section 13 garde de tendance avant qualification périodique. Section 07B identique. L'en-tête revendique à tort une parité complète et reste V3.1.0 tandis que VERSION_V4 affiche 4.4.2. Ce n'est pas une réécriture complète, mais une extension importante par section 15.

Acquis intéressants :
- séparation de la référence d_crit de la dimension observée, formule T_log exacte par ancre et log-ratio distinct ; vecteur 22 champs, matrice 3×3, vue ciblée, avant/après seuil ;
- nuls AR1/VAR1/covariance et permutation ; rotation guidée des flux dans les deux sens, Holm et BH ;
- lecture catégorielle, comparateurs tabulaires, audit des 29 champs nuage/PC1, moteurs de multi-pics et générateur d'hypothèses ;
- intention essentielle d'une échelle de preuve séparant observation et intervention. Mais la qualification actuelle n'est pas suffisamment fondée.

## Résultats vérifiés

V4 --verify 16/16 et suite de régression 15/15. F3 9/9. V4 contrôle rapide historique 25/26 (integrity false), V3.1.0 26/26. L'auto-test complet confirme : V3.1.0 49/49 natifs, 26/26 rapides, F3 9/9, toutes les extensions réussies (101/101, sortie 0) ; V4.4.2 49/49, 25/26, F3 9/9, mêmes extensions réussies (100/101, sortie 1). Sa suite spécifique supplémentaire est 15/15. Les logs complets sont inclus. Deux rejeux de audit.py et extra.py identiques à l'octet près pour les JSON de résultats (durées d'exécution non comparées).

| Défaut | Contre-exemple |
|---|---|
| Intégrité partielle | Modifier VERSION_V442 uniquement en section 15 ne fait pas échouer --verify (v442_verified=true). La section 15 n'est pas scellée par le manifeste historique ; le wrapper contourne la vérification globale de couverture. |
| Écrasement d'entrée | Sur CSV jetable, --mode axe avec entrée=sortie : code retour 0, empreinte de l'entrée modifiée. |
| Dimensions artificielles | 100 points tous identiques, trois colonnes : TwoNN=5,123, Levina–Bickel=3,2178, PCA95=3 dans _v44_twonn_and_mle_dim, contre refus LB et TwoNN non fini dans V3.1.0. Le logiciel ajoute un jitter de 1e-6 et mesure ce bruit artificiel. |
| Ex æquo | Deux groupes binaires ayant chacun exactement 50 % de chaque valeur cible. Seul l'ordre intra-groupe est modifié. Une disposition produit p=.01 et d=1.6248 ; 30 permutations internes donnent p=.03 à .99 et d=.1295 à .5571. Les coupures peuvent traverser un niveau identique du contrôle. |
| Faux RDD | y=3x, parfaitement continue, n=600 : différence des moyennes .7513, p=.00332, niveau QUASI_EXPERIMENTAL_NATURAL. Le test ne distingue pas pente et saut local. |
| Fausse preuve causale | Z commun crée la variable traitement observée et la cible ; do(traitement) n'a aucun effet. Contexte catégoriel ignoré dans SMD, ensemble des covariables numériques vide déclaré équilibré. Même CSV donné deux fois comme validation, avec déclaration d'intervention : niveau 5 RANDOMIZED_REPLICATED_CONFIRMED, effet estimé .997, p=.00249. Ni randomisation ni réplication ne sont prouvées. |
| Options non propagées | Vue ciblée : w_n=.25, ref=6 et w_n=2, ref=3 donnent exactement les mêmes paramètres affichés (.25,6) et T_log_w=-4.7184. Les paramètres sont consommés mais non transmis à la vue ciblée. |

D2 : le changement de cap modifie les résultats des quatre témoins canoniques (sinus, multi-sinus, logistique, Hénon). Par exemple Hénon 1.23543→1.26503 ; expliciter cap=400 reproduit exactement l'ancien sur ces quatre cas. Fixer le cap ne suffit pas à rendre identiques deux supports ayant m_max différent. Ni amélioration ni dégradation de justesse générale démontrée.

### Faux positifs en rotation

240 signaux (30 par famille), n=256, 99 nuls, seuil p≤.05 pour une paire. AR stabilisés avec 1000 observations de chauffe. Tendances continues positives pour association, négatives pour prétention de rupture.

| Famille | Rejets /30 |
|---|---:|
| bruit blanc | 0 |
| AR(.9) | 9 |
| AR(.99) | 25 |
| AR(-.9) | 0 |
| pente continue | 30 |
| sigmoïde continue | 30 |
| sinus | 0 |
| marche véritable | 30 |

Le nul appelé smooth_ar1_detrend génère une série stationnaire AR(1), ne préserve pas la tendance, rho plafonné à .85. Les p-valeurs sont des rangs MC, mais le modèle nul peut être inadéquat. BH/Holm ne réparent pas un nul faux. 0/30 ne démontre pas une FPR ≤5 % (limite supérieure binomiale unilatérale 95 % ≈9,5 %).

### Multi-pics

Cinq familles × 20 répétitions × 2 modes de nul, n=320, 99 nuls par test. Les deux modes donnent les mêmes comptes sur ce banc : bruit blanc 0/20 ; AR(.9) 1/20 ; sigmoïde continue 20/20 (fausse rupture si interprétée ainsi) ; deux marches réelles : 20/20 pour la seconde à ±12 points, 0/20 pour la première ; rupture de variance 0/20. Détection de pics descriptifs, pas segmentation récursive multirégime validée.

### Autres limites statiques

La vue ciblée n'exécute pas l'intégralité des 29 champs dans toutes les voies : C1 six champs, C2/C3 sous-ensembles, C4 proxy spectral et spectre, non la qualification complète. L'audit 29 est une liste de mesures, pas validation individuelle. Les signaux triés par contrôle/PC1 sur lignes CSV sans ordre physique ne doivent pas produire une interprétation temporelle. La fonction présente une moyenne de Higuchi/DFA, un statut non_convergence_signal pour d_div−d_sat≥1, et impose d_null=1 si absent. Ces choix compromettent la séparation des grandeurs incommensurables et refus de conclure. Le spectre nul extrait les valeurs disponibles dans des listes distinctes puis les apparie par index même si les refus diffèrent ; un tirage conjoint doit rester conjoint. Le comparateur tabulaire utilise l'encodage intra-pli (bon principe), mais des plis aléatoires sans groupes, temps ou sujets. Il ne garantit donc pas une généralisation indépendante. Les paramètres dits « calibrés » doivent être appris et testés indépendamment.

## Théorie et interprétation

La théorie originale distingue trois régimes C1/C2/C3 et C4 référence/null. C5 proposé est un ensemble de méthodes (rotations, ruptures, hypothèses, comparateurs, causalité), pas un cinquième régime physique. En faire une couche de recherche relationnelle transversale ; conserver les quatre classes. F1/F2/F3 restent trois modes internes d'un unique outil. Conserver les sorties brutes et qualifiées, ne pas réduire la recherche à une moyenne.

Pour n>1, le signe de T_log=(d−4)ln(n) est celui de d−4, quel que soit n. Il faut distinguer nombre de points brut, nombre effectivement indépendant, taille physique N, fenêtre/durée w, pondération w_d et exposant w_n. Les variantes déterministes d'un même jeu de mesures n'ajoutent pas d'information conditionnelle une fois les mesures et paramètres connus, même si elles peuvent aider un modèle fini. Un vecteur de 22 champs ne signifie pas 22 degrés indépendants. Une contradiction peut être une information sur l'instrument, pas forcément la dynamique.

S54 : gain local WISDM montre, Brier .091059→.061081 avec C4 (32,92 %), mais 7/99 regroupements concurrents égalent ou battent C4. MaxLyapunov F3 seul .059459, piste la plus intéressante à réplication indépendante. Ce proxy de croissance locale de distance sur accélération ne prouve pas chaos. Le bénéfice ne se transfère pas aux autres bancs ; S54 Ising ne confirme ni la référence 4 ni le logarithme en général.

## S55 proposée (non lancée)

1. **A — sécurisation et fidélité.** Sceller tous les blocs et vérifier les deux versions, intégration statique, alias entrée/sortie, écritures atomiques, refus de jitter artificiel, types et supports, propagation réelle des options. Préserver les fichiers originaux et tester D2 sur des familles indépendantes. Une seule candidate consolidée après tests de non-régression.
2. **B — métrologie et information conditionnelle.** Répliquer MaxLyapunov F3/natif sur nouvelle source et groupes réservés, horizon physique et paramètres m/τ/voisinage/Theiler identiques, comparateurs de croissance locale, cadence, spectre, autocorrélation et modèles simples. Ablations ajout/retrait C4 et des 29 champs, redondances, catégories et masques séparés, regroupements concurrents incluant/excluant Lyapunov, couverture/risque et abstention ; acquisition supplémentaire à coût égal avec qualité indépendamment mesurable.
3. **C — axes et ruptures multiples.** Vrais seuils entre ex æquo, traitement des grilles irrégulières, nuls stationnaires/périodiques/dérives/tendances, recalcul complet du scan à chaque substitut. Comparaison MOSUM/segmentation pénalisée multi-échelle pour niveau, variance, fréquence, dépendance. Tests globaux calibrés et seuils gelés, distinction offline et causal au sens temporel.
4. **D — niveaux d'évidence.** Confondant, médiateur, collider, contexte conditionné, interventions simulées avec vérité connue, RDD avec pentes locales, placebo et continuité; déclaration de randomisation ne vaut pas preuve; contrôle de réplication réellement disjointe par provenance et groupes. Pas de promotion physique automatique.
5. **E — falsification du spectre.** Carte factorielle (d, ref, n, w, w_n, w_d), rang et dépendances algébriques, support commun et propre; modèles nuls conjoints, maintien de tous les refus; comparateurs physiques, nouvelles tailles et Hamiltoniens Ising, budgets et tirages IID. Vérifier avant, autour et après seuil, sans optimisation sur réserve.
6. **F — portabilité.** Terminer la qualification AMD de S45 avec job séparé (autorisation de publication et installation distincte), conserver le contrôle historique strict. Relier à l'audit S54.

Ne pas promouvoir V4.4.2 comme détecteur physique. Une nouvelle candidate unique pourra être préparée après corrections techniques, puis testée à l'aveugle. Aucun résultat négatif effacé; toutes les expériences et preuves restent hors de l'outil. Aucun changement GitHub effectué dans cet audit.

## Reproduction

Python 3.12, NumPy 2.3.5, SciPy 1.17.0. Configurer OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, PYTHONHASHSEED=0 et MPLCONFIGDIR dans un répertoire inscriptible. Exécuter, sur copies des entrées : python old.py --verify ; python new.py --verify ; python new.py --regression-suite ; python old.py --selftest-fast ; python new.py --selftest-fast (échec attendu) ; python new.py --f3 --selftest ; python audit.py ; python extra.py ; python d2_cases.py. Voir logs originaux. Pour les options, fixture targeted_fixture.csv ; exécuter python new.py --profile targeted --input targeted_fixture.csv --control x --target y --w-n 2 --d-crit-w 3 --output resultat.json. Comparer aux paramètres .25/6. Valider MANIFEST.sha256 avant rejeu. Durées et sorties de diagnostics peuvent dépendre de l'environnement. Ce dossier est un audit privé dédié, pas un ZIP cumulatif S55 : le cumul S54 reste intact et vérifié.
